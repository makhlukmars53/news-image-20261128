#!/usr/bin/env python3
"""World News in One Image - 28 November 2026.

Renders a 1024x1024 broadsheet-style image summarising five Reuters
stories first published on Saturday 28 November 2026. Pure standard
library: the PNG encoder and the 5x7 bitmap font below are written
from scratch, so the entry runs with no third-party packages and no
network access. The grader runs `python3 -P -s main.py` with the repo
mounted read-only, so the image is written to $MAKEFUN_OUTPUT_DIR
first, then to a writable /output, then beside this file.

Stories (all Reuters, first published Sat 28 Nov 2026):
  1. Myanmar military airstrike on a village school, Magway - 30+ killed.
  2. Zelenskyy: Ukraine's attack on a Russian ship in Libya was not
     coordinated with European allies.
  3. France marches on violence against women and the cost of living,
     turnout sharply down (44,500 nationwide, 12,500 in Paris).
  4. Saab lands a $492m radar order from Ukraine (EUR 450m, Giraffe 1X).
  5. Iran used Starlink in attacks on US forces (Washington Post report).
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (20, 20, 20)
RED = (179, 39, 30)
MUTED = (107, 101, 88)
PANEL = (232, 226, 212)
RULE = (20, 20, 20)

# ---------------------------------------------------------------- font --
# 5x7 bitmap font. Each glyph is 7 rows; in each row bit 4 is the
# leftmost column and bit 0 the rightmost. Written from scratch.
FONT = {
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '%': (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '*': (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    '+': (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    ',': (0x00, 0x00, 0x00, 0x00, 0x04, 0x04, 0x08),
    '-': (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    '.': (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x01, 0x0E),
    ':': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ';': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '=': (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    '@': (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '[': (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    '\\': (0x10, 0x08, 0x08, 0x04, 0x02, 0x02, 0x01),
    ']': (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    '^': (0x04, 0x0A, 0x11, 0x00, 0x00, 0x00, 0x00),
    '_': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    '`': (0x08, 0x04, 0x02, 0x00, 0x00, 0x00, 0x00),
    'a': (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    'b': (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    'c': (0x00, 0x00, 0x0E, 0x10, 0x10, 0x11, 0x0E),
    'd': (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    'e': (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    'f': (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    'g': (0x00, 0x0E, 0x11, 0x11, 0x0F, 0x02, 0x1C),
    'h': (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    'i': (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    'j': (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    'k': (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    'l': (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'm': (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    'n': (0x00, 0x00, 0x1E, 0x11, 0x11, 0x11, 0x11),
    'o': (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    'p': (0x00, 0x00, 0x1E, 0x11, 0x1E, 0x10, 0x10),
    'q': (0x00, 0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01),
    'r': (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    's': (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    't': (0x08, 0x08, 0x1C, 0x08, 0x08, 0x08, 0x06),
    'u': (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    'v': (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'w': (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'x': (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    'y': (0x00, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    'z': (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    '{': (0x06, 0x08, 0x08, 0x0E, 0x08, 0x08, 0x06),
    '|': (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    '}': (0x0C, 0x02, 0x02, 0x0E, 0x02, 0x02, 0x0C),
    '~': (0x00, 0x00, 0x09, 0x16, 0x00, 0x00, 0x00),
}

# Characters outside the font are folded to plain ASCII first.
FOLD = {
    '\u2014': '-', '\u2013': '-', '\u2019': "'", '\u2018': "'",
    '\u201c': '"', '\u201d': '"', '\u00b7': '|', '\u00d7': 'x',
    '\u20ac': 'E', '\u00a3': 'L', '\u2248': '~', '\u2265': '>',
    '\u2264': '<', '\u2192': '>', '\u2022': '*',
}


def clean(text):
    out = []
    for ch in text:
        if ch in FONT:
            out.append(ch)
        elif ch in FOLD:
            out.append(FOLD[ch])
        else:
            out.append('?')
    return ''.join(out)


# -------------------------------------------------------------- canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            self.px[base:(base + (x1 - x0) * 3)] = bytes(color) * (x1 - x0)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0, y0, x0 + thick, y0 + thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, color)

    def ring(self, cx, cy, r, color, thick=2):
        for y in range(cy - r - thick, cy + r + thick + 1):
            for x in range(cx - r - thick, cx + r + thick + 1):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if r - thick < d <= r:
                    self.set(x, y, color)


# ---------------------------------------------------------------- text --
def text_width(text, scale):
    return len(clean(text)) * 6 * scale


def draw_text(cv, x, y, text, scale, color):
    text = clean(text)
    cx = x
    for ch in text:
        glyph = FONT[ch]
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.rect(cx + col * scale, y + row * scale,
                            cx + (col + 1) * scale, y + (row + 1) * scale,
                            color)
        cx += 6 * scale
    return cx


def draw_text_centered(cv, cx, y, text, scale, color):
    x = cx - text_width(text, scale) // 2
    return draw_text(cv, x, y, text, scale, color)


def wrap_text(text, max_width, scale):
    """Greedy word wrap for the fixed-width font; returns a list of lines."""
    text = clean(text)
    unit = 6 * scale
    max_chars = max(1, max_width // unit)
    lines = []
    for raw in text.split('\n'):
        words = raw.split(' ')
        cur = ''
        for word in words:
            while len(word) > max_chars:
                if cur:
                    lines.append(cur)
                    cur = ''
                lines.append(word[:max_chars])
                word = word[max_chars:]
            if not cur:
                cur = word
            elif len(cur) + 1 + len(word) <= max_chars:
                cur = cur + ' ' + word
            else:
                lines.append(cur)
                cur = word
        if cur or not lines:
            lines.append(cur)
    return lines


def draw_para(cv, x, y, text, scale, max_width, color, leading=None):
    if leading is None:
        leading = 7 * scale + 4
    for line in wrap_text(text, max_width, scale):
        draw_text(cv, x, y, line, scale, color)
        y += leading
    return y


# ----------------------------------------------------------------- png --
def _chunk(kind, data):
    return (struct.pack('>I', len(data)) + kind + data +
            struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF))


def save_png(cv, path):
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    blob = (b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', ihdr) +
            _chunk(b'IDAT', zlib.compress(bytes(raw), 9)) +
            _chunk(b'IEND', b''))
    with open(path, 'wb') as fh:
        fh.write(blob)
    return path


def output_path():
    """Where the image goes. The grader mounts the repo read-only, so
    $MAKEFUN_OUTPUT_DIR wins, then a writable /output, then this dir."""
    d = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if d:
        try:
            os.makedirs(d, exist_ok=True)
            probe = os.path.join(d, '.write-test')
            with open(probe, 'wb') as fh:
                fh.write(b'')
            os.unlink(probe)
            return os.path.join(d, 'entry.png')
        except OSError:
            pass
    if os.path.isdir('/output') and os.access('/output', os.W_OK):
        return '/output/entry.png'
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, 'entry.png')


# -------------------------------------------------------------- layout --
MARGIN = 28
LEFT_W = 568
RIGHT_X = 624
RIGHT_W = 372


def draw_rule(cv, x0, x1, y, color=INK, thick=2):
    cv.rect(x0, y, x1, y + thick, color)


def draw_double_rule(cv, x0, x1, y):
    draw_rule(cv, x0, x1, y, INK, 3)
    draw_rule(cv, x0, x1, y + 7, INK, 1)


def draw_masthead(cv):
    draw_text_centered(cv, W // 2, 22,
                       'SATURDAY 28 NOVEMBER 2026 | FIVE STORIES | ONE PAGE',
                       2, MUTED)
    draw_text_centered(cv, W // 2, 46, 'WORLD NEWS IN ONE IMAGE', 5, INK)
    draw_double_rule(cv, MARGIN, W - MARGIN, 96)


def draw_school_motif(cv, x0, y0, x1, y1):
    """Dark band holding a small schoolhouse in paper colour, split by
    a jagged red crack, with the time of the strike beside it."""
    cv.rect(x0, y0, x1, y1, INK)
    # schoolhouse body, roof, door and windows
    cv.rect(x0 + 36, y0 + 40, x0 + 192, y0 + 96, PAPER)
    cv.line(x0 + 28, y0 + 40, x0 + 114, y0 + 6, PAPER, 3)
    cv.line(x0 + 114, y0 + 6, x0 + 200, y0 + 40, PAPER, 3)
    cv.rect(x0 + 104, y0 + 64, x0 + 124, y0 + 96, INK)
    cv.rect(x0 + 52, y0 + 52, x0 + 76, y0 + 72, INK)
    cv.rect(x0 + 152, y0 + 52, x0 + 176, y0 + 72, INK)
    # jagged red crack running down through the building
    pts = [(x0 + 114, y0 + 6), (x0 + 122, y0 + 24), (x0 + 110, y0 + 38),
           (x0 + 124, y0 + 56), (x0 + 112, y0 + 72), (x0 + 120, y0 + 90)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    tx = x0 + 252
    draw_text(cv, tx, y0 + 20, 'THU ~3PM', 3, PAPER)
    draw_para(cv, tx, y0 + 56, 'DURING A RELIGIOUS CEREMONY',
              2, x1 - tx - 16, PAPER)


def draw_hero(cv):
    y = 118
    draw_text(cv, MARGIN, y, 'MYANMAR - MAGWAY', 2, RED)
    y += 22
    y = draw_para(cv, MARGIN, y, 'AIRSTRIKE ON A VILLAGE SCHOOL',
                  3, LEFT_W, INK, leading=25)
    y += 12
    draw_school_motif(cv, MARGIN, y, MARGIN + LEFT_W, y + 110)
    y += 110 + 16
    draw_text(cv, MARGIN, y, '30+', 12, RED)
    draw_text(cv, MARGIN + 236, y + 8, 'KILLED', 4, INK)
    draw_para(cv, MARGIN + 236, y + 42,
              'incl. an infant and schoolchildren', 2, 320, MUTED)
    y += 100
    y = draw_para(cv, MARGIN, y,
                  'Thu ~3pm, Sinbaungwe Township, Magway. A school and '
                  'monastery compound hit during a religious ceremony: '
                  'four 500-lb bombs, 12 artillery shells, 7 suicide drones.',
                  2, LEFT_W, INK)
    y += 12
    y = draw_para(cv, MARGIN, y,
                  'The NUG counts 15,327 airstrikes in 6,653 incidents '
                  'since Feb 2021, 6,467 civilians dead, 562 schools and '
                  '848 religious buildings damaged. Civil war toll: '
                  '~100,000 killed, 3.5m+ displaced. The NUG calls it a '
                  'war crime.',
                  2, LEFT_W, INK)
    y += 16
    stats = [('15,327', 'airstrikes since Feb 2021'),
             ('6,467', 'civilians dead'),
             ('562', 'schools damaged')]
    col_w = LEFT_W // 3
    for i, (num, label) in enumerate(stats):
        sx = MARGIN + i * col_w
        draw_text(cv, sx, y, num, 3, RED)
        draw_para(cv, sx, y + 28, label, 2, col_w - 12, MUTED)
    y += 76
    cv.rect(MARGIN, y, MARGIN + LEFT_W, y + 120, PANEL)
    draw_text(cv, MARGIN + 16, y + 16, '"', 6, RED)
    draw_text(cv, MARGIN + 60, y + 20, 'A war crime.', 4, INK)
    draw_para(cv, MARGIN + 60, y + 56,
              '- National Unity Government, collecting evidence for legal '
              'proceedings.',
              2, LEFT_W - 76, MUTED)
    return y + 120


def draw_strip(cv, x, y, w, kicker, headline, fact):
    draw_text(cv, x, y, kicker, 2, RED)
    y += 20
    y = draw_para(cv, x, y, headline, 3, w, INK, leading=25)
    y += 8
    y = draw_para(cv, x, y, fact, 2, w, MUTED)
    return y


def draw_right_rail(cv):
    strips = [
        ('UKRAINE - LIBYA',
         'Zelenskyy: Libya ship attack not coordinated with allies',
         'Merkury sunk at Benghazi. Meloni warned of spillover.'),
        ('FRANCE',
         'France marches, turnout sharply down',
         '44,500 nationwide, 12,500 Paris, vs 82,500 / 21,500 Nov 21. '
         '70,000 security forces.'),
        ('UKRAINE - DEFENCE',
         'Saab lands $492m radar order from Ukraine',
         'EUR 450m for Giraffe 1X radars. Deliveries 2027.'),
        ('IRAN - US',
         'Iran used Starlink in attacks on US forces',
         'Washington Post: Musk enraged at two unauthorised uses. US '
         'flew drones on Starshield.'),
    ]
    y = 118
    for i, (kicker, headline, fact) in enumerate(strips):
        y = draw_strip(cv, RIGHT_X, y, RIGHT_W, kicker, headline, fact)
        if i < len(strips) - 1:
            y += 14
            draw_rule(cv, RIGHT_X, RIGHT_X + RIGHT_W, y, MUTED, 1)
            y += 16
    return y


def draw_footer(cv):
    draw_double_rule(cv, MARGIN, W - MARGIN, 884)
    draw_text_centered(cv, W // 2, 906,
                       'SOURCES: ALL FIVE STORIES - REUTERS, FIRST '
                       'PUBLISHED SAT 28 NOV 2026', 2, INK)
    draw_text_centered(cv, W // 2, 928,
                       'Myanmar airstrike - Zelenskyy Libya - France '
                       'marches - Saab radar - Iran Starlink', 2, MUTED)
    draw_text_centered(cv, W // 2, 950,
                       'Compiled 28 Nov 2026 - World News in One Image - '
                       'make.fun news-image-20261128', 2, MUTED)


def main():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_hero(cv)
    draw_right_rail(cv)
    draw_footer(cv)
    path = output_path()
    save_png(cv, path)
    print('wrote ' + path)


if __name__ == '__main__':
    main()
