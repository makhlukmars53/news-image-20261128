#!/usr/bin/env python3
"""World News in One Image - 28 November 2026.

Draws a 1024x1024 PNG from scratch, Python standard library only.
No network, no files read, no external fonts: a 5x7 bitmap font is
embedded below. Run: python3 main.py  ->  entry.png (see output_path).

Layout (new for 28 Nov): slim masthead, LEFT RAIL hero (Myanmar school
strike, stacked vertically) + FOUR horizontal strips on the right
(Zelenskyy/Libya, France marches, Saab radar, Iran Starlink), sources
footer strip. Differs from 27 Nov (header + full-width hero band +
2x2 grid), 26 Nov (header + left hero column + right 2x2 grid),
25 Nov (header + hero + middle 2 + bottom 2), 24 Nov (top row 2 +
bottom row 3), 23 Nov (left column + right stacked), 22 Nov (hero
left column + 2x2 right).

Stories (all Reuters, first published Sat 28 Nov 2026, read in full):
1. Myanmar airstrike on village school in Magway - at least 30 killed
   incl. an infant and schoolchildren; 4x 500-lb bombs, 12 shells,
   7 suicide drones; 15,327 strikes since Feb 2021.
2. Zelenskyy: Ukraine attack on Russian ship in Libya was not
   coordinated with European allies (told Meloni late Fri).
3. France marches, turnout sharply down - 44,500 nationwide incl.
   12,500 Paris, vs 82,500 / 21,500 on Nov 21.
4. Saab lands $492m radar order from Ukraine - EUR 450m, Giraffe 1X,
   deliveries 2027; Gripen E context 16 jets, 24.6bn SEK.
5. Iran used Starlink in attacks on US forces - WaPo report Sat;
   Musk enraged at two unauthorized uses.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

INK = (16, 20, 28)
NAVY = (20, 30, 52)
PAPER = (244, 241, 232)
WHITE = (255, 255, 255)
GOLD = (201, 162, 39)
GOLD_DK = (160, 124, 24)
RED = (176, 42, 42)
GREEN = (31, 122, 74)
BLUE = (28, 68, 128)
GREY = (110, 112, 120)
LIGHT = (226, 222, 210)

# 5x7 bitmap font: each glyph is 5 column bytes, LSB = top row.
FONT = {
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00),
    '!': (0x00, 0x00, 0x5F, 0x00, 0x00),
    '"': (0x00, 0x07, 0x00, 0x07, 0x00),
    '#': (0x14, 0x7F, 0x14, 0x7F, 0x14),
    '$': (0x24, 0x2A, 0x7F, 0x2A, 0x12),
    '%': (0x23, 0x13, 0x08, 0x64, 0x62),
    '&': (0x36, 0x49, 0x55, 0x22, 0x50),
    "'": (0x00, 0x05, 0x03, 0x00, 0x00),
    '(': (0x00, 0x1C, 0x22, 0x41, 0x00),
    ')': (0x00, 0x41, 0x22, 0x1C, 0x00),
    '*': (0x14, 0x08, 0x3E, 0x08, 0x14),
    '+': (0x08, 0x08, 0x3E, 0x08, 0x08),
    ',': (0x00, 0x50, 0x30, 0x00, 0x00),
    '-': (0x08, 0x08, 0x08, 0x08, 0x08),
    '.': (0x00, 0x60, 0x60, 0x00, 0x00),
    '/': (0x20, 0x10, 0x08, 0x04, 0x02),
    '0': (0x3E, 0x51, 0x49, 0x45, 0x3E),
    '1': (0x00, 0x42, 0x7F, 0x40, 0x00),
    '2': (0x42, 0x61, 0x51, 0x49, 0x46),
    '3': (0x21, 0x41, 0x45, 0x4B, 0x31),
    '4': (0x18, 0x14, 0x12, 0x7F, 0x10),
    '5': (0x27, 0x45, 0x45, 0x45, 0x39),
    '6': (0x3C, 0x4A, 0x49, 0x49, 0x30),
    '7': (0x01, 0x71, 0x09, 0x05, 0x03),
    '8': (0x36, 0x49, 0x49, 0x49, 0x36),
    '9': (0x06, 0x49, 0x49, 0x29, 0x1E),
    ':': (0x00, 0x36, 0x36, 0x00, 0x00),
    ';': (0x00, 0x56, 0x36, 0x00, 0x00),
    '<': (0x08, 0x14, 0x22, 0x41, 0x00),
    '=': (0x14, 0x14, 0x14, 0x14, 0x14),
    '>': (0x00, 0x41, 0x22, 0x14, 0x08),
    '?': (0x02, 0x01, 0x51, 0x09, 0x06),
    '@': (0x32, 0x49, 0x79, 0x41, 0x3E),
    'A': (0x7E, 0x11, 0x11, 0x11, 0x7E),
    'B': (0x7F, 0x49, 0x49, 0x49, 0x36),
    'C': (0x3E, 0x41, 0x41, 0x41, 0x22),
    'D': (0x7F, 0x41, 0x41, 0x22, 0x1C),
    'E': (0x7F, 0x49, 0x49, 0x49, 0x41),
    'F': (0x7F, 0x09, 0x09, 0x09, 0x01),
    'G': (0x3E, 0x41, 0x49, 0x49, 0x7A),
    'H': (0x7F, 0x08, 0x08, 0x08, 0x7F),
    'I': (0x00, 0x41, 0x7F, 0x41, 0x00),
    'J': (0x20, 0x40, 0x41, 0x3F, 0x01),
    'K': (0x7F, 0x08, 0x14, 0x22, 0x41),
    'L': (0x7F, 0x40, 0x40, 0x40, 0x40),
    'M': (0x7F, 0x02, 0x0C, 0x02, 0x7F),
    'N': (0x7F, 0x04, 0x08, 0x10, 0x7F),
    'O': (0x3E, 0x41, 0x41, 0x41, 0x3E),
    'P': (0x7F, 0x09, 0x09, 0x09, 0x06),
    'Q': (0x3E, 0x41, 0x51, 0x21, 0x5E),
    'R': (0x7F, 0x09, 0x19, 0x29, 0x46),
    'S': (0x46, 0x49, 0x49, 0x49, 0x31),
    'T': (0x01, 0x01, 0x7F, 0x01, 0x01),
    'U': (0x3F, 0x40, 0x40, 0x40, 0x3F),
    'V': (0x1F, 0x20, 0x40, 0x20, 0x1F),
    'W': (0x3F, 0x40, 0x38, 0x40, 0x3F),
    'X': (0x63, 0x14, 0x08, 0x14, 0x63),
    'Y': (0x07, 0x08, 0x70, 0x08, 0x07),
    'Z': (0x61, 0x51, 0x49, 0x45, 0x43),
    '[': (0x00, 0x7F, 0x41, 0x41, 0x00),
    '\\': (0x02, 0x04, 0x08, 0x10, 0x20),
    ']': (0x00, 0x41, 0x41, 0x7F, 0x00),
    '^': (0x04, 0x02, 0x01, 0x02, 0x04),
    '_': (0x40, 0x40, 0x40, 0x40, 0x40),
    '`': (0x00, 0x01, 0x02, 0x04, 0x00),
    'a': (0x20, 0x54, 0x54, 0x54, 0x78),
    'b': (0x7F, 0x48, 0x44, 0x44, 0x38),
    'c': (0x38, 0x44, 0x44, 0x44, 0x20),
    'd': (0x38, 0x44, 0x44, 0x48, 0x7F),
    'e': (0x38, 0x54, 0x54, 0x54, 0x18),
    'f': (0x08, 0x7E, 0x09, 0x01, 0x02),
    'g': (0x0C, 0x52, 0x52, 0x52, 0x3E),
    'h': (0x7F, 0x08, 0x04, 0x04, 0x78),
    'i': (0x00, 0x44, 0x7D, 0x40, 0x00),
    'j': (0x20, 0x40, 0x44, 0x3D, 0x00),
    'k': (0x7F, 0x10, 0x28, 0x44, 0x00),
    'l': (0x00, 0x41, 0x7F, 0x40, 0x00),
    'm': (0x7C, 0x04, 0x18, 0x04, 0x78),
    'n': (0x7C, 0x08, 0x04, 0x04, 0x78),
    'o': (0x38, 0x44, 0x44, 0x44, 0x38),
    'p': (0x7C, 0x14, 0x14, 0x14, 0x08),
    'q': (0x08, 0x14, 0x14, 0x18, 0x7C),
    'r': (0x7C, 0x08, 0x04, 0x04, 0x08),
    's': (0x48, 0x54, 0x54, 0x54, 0x20),
    't': (0x04, 0x3F, 0x44, 0x40, 0x20),
    'u': (0x3C, 0x40, 0x40, 0x20, 0x7C),
    'v': (0x1C, 0x20, 0x40, 0x20, 0x1C),
    'w': (0x3C, 0x40, 0x30, 0x40, 0x3C),
    'x': (0x44, 0x28, 0x10, 0x28, 0x44),
    'y': (0x0C, 0x50, 0x50, 0x50, 0x3C),
    'z': (0x44, 0x64, 0x54, 0x4C, 0x44),
    '{': (0x00, 0x08, 0x36, 0x41, 0x00),
    '|': (0x00, 0x00, 0x7F, 0x00, 0x00),
    '}': (0x00, 0x41, 0x36, 0x08, 0x00),
    '~': (0x10, 0x08, 0x08, 0x10, 0x08),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill(x0, y0, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, t=2):
        for deg in range(0, 360, 2):
            a = math.radians(deg)
            self.fill(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
                      t, t, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.px(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill for a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), c)

    def text_width(self, s, txt):
        return len(txt) * 6 * s - s if txt else 0

    def text(self, x, y, s, txt, c):
        for ci, ch in enumerate(txt):
            cols = FONT.get(ch, FONT['?'])
            ox = x + ci * 6 * s
            for col, bits in enumerate(cols):
                for row in range(7):
                    if bits & (1 << row):
                        self.fill(ox + col * s, y + row * s, s, s, c)
        return x + self.text_width(s, txt)

    def text_checked(self, x, y, s, txt, c, x0, x1):
        # headline guard: fail loudly instead of overflowing a panel
        w = self.text_width(s, txt)
        if x < x0 or x + w > x1:
            raise ValueError(
                "text overflow: %r x=%d w=%d limit %d..%d" % (txt, x, w, x0, x1))
        return self.text(x, y, s, txt, c)


def write_png(path, cv):
    raw = b"".join(b"\x00" + bytes(cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3])
                   for y in range(cv.h))

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def output_path():
    # The grader mounts the repo read-only at /bot and hands us a
    # writable /output (MAKEFUN_OUTPUT_DIR=/output); writing to the
    # cwd fails there, so honour the env var first, then a writable
    # /output, then the script's own directory for plain local runs.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.png")
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return os.path.join("/output", "entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def draw():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ----
    cv.fill(0, 0, W, 88, INK)
    cv.text(24, 16, 4, "WORLD NEWS IN ONE IMAGE", WHITE)
    cv.text(24, 56, 2, "SATURDAY 28 NOVEMBER 2026", GOLD)
    cv.fill(0, 88, W, 4, GOLD)
    cv.fill(868, 14, 132, 60, GOLD)
    tw = cv.text_width(2, "5 STORIES")
    cv.text(868 + (132 - tw) // 2, 37, 2, "5 STORIES", INK)

    # ---- left rail hero: Myanmar school strike ----
    cv.fill(8, 100, 392, 868, NAVY)
    cv.fill(8, 100, 392, 4, GOLD)
    cv.text(32, 122, 2, "MYANMAR  |  MAGWAY REGION", GOLD)
    cv.text_checked(32, 152, 5, "SCHOOL", WHITE, 32, 376)
    cv.text_checked(32, 194, 5, "STRIKE", WHITE, 32, 376)
    cv.text_checked(32, 236, 5, "KILLS 30", WHITE, 32, 376)
    cv.text(32, 292, 2, "AIRSTRIKE HITS SCHOOL", LIGHT)
    cv.text(32, 316, 2, "DURING CEREMONY", LIGHT)
    # scene: schoolhouse with a broken roof, smoke, red X on the break
    cv.hline(40, 556, 328, LIGHT, 3)
    cv.fill(70, 460, 260, 96, LIGHT)
    cv.poly([(56, 462), (200, 396), (344, 462)], GOLD)
    cv.fill(184, 396, 32, 40, NAVY)
    cv.line(188, 400, 214, 432, RED, 4)
    cv.line(214, 400, 188, 432, RED, 4)
    cv.line(214, 430, 246, 462, RED, 4)
    cv.fill(185, 500, 30, 56, INK)
    cv.fill(100, 480, 36, 30, INK)
    cv.fill(264, 480, 36, 30, INK)
    cv.circle(200, 380, 14, GREY, 3)
    cv.circle(184, 354, 10, GREY, 3)
    cv.circle(218, 346, 12, GREY, 3)
    # stacked stats
    cv.text(32, 620, 5, "30", WHITE)
    cv.text(32, 660, 2, "KILLED, INCL. CHILDREN", LIGHT)
    cv.text(32, 700, 5, "4", WHITE)
    cv.text(32, 740, 2, "500-LB BOMBS DROPPED", LIGHT)
    cv.text(32, 780, 5, "15,327", WHITE)
    cv.text(32, 820, 2, "AIRSTRIKES SINCE 2021", LIGHT)
    cv.text(32, 880, 2, "NUG: WAR CRIME, EVIDENCE", GOLD)
    cv.text(32, 906, 2, "FOR FUTURE TRIALS", GOLD)
    cv.hline(32, 936, 336, LIGHT, 2)
    cv.text(32, 946, 2, "CIVIL WAR: ~100,000 DEAD", LIGHT)

    # ---- four horizontal strips, right side ----
    strips = [
        # y, accent, kicker, headline, body lines, motif
        (100, BLUE, "UKRAINE  |  LIBYA SHIP ATTACK",
         "NOT COORDINATED",
         ["ZELENSKYY TOLD MELONI:", "NO PRIOR COORDINATION",
          "WITH EUROPEAN ALLIES"],
         "ship"),
        (320, RED, "FRANCE  |  COST OF LIVING",
         "TURNOUT DOWN SHARPLY",
         ["44,500 MARCHED NATIONWIDE", "VS 82,500 ON NOV 21",
          "12,500 IN PARIS"],
         "march"),
        (540, GREEN, "SWEDEN  |  DEFENCE",
         "SAAB LANDS $492M ORDER",
         ["GIRAFFE 1X RADARS", "DELIVERIES IN 2027",
          "EUR 450M FROM UKRAINE"],
         "radar"),
        (760, GOLD_DK, "IRAN  |  STARLINK",
         "IRAN USED STARLINK",
         ["WAPO: TWO UNAUTHORIZED", "USES IN ATTACKS ON US",
          "FORCES | MUSK ENRAGED"],
         "sat"),
    ]
    for (py, acc, kick, head, lines, motif) in strips:
        px = 416
        cv.fill(px, py, 600, 208, WHITE)
        cv.fill(px, py, 10, 208, acc)
        cv.fill(px, py, 600, 2, INK)
        cv.text(px + 28, py + 20, 2, kick, acc)
        cv.text_checked(px + 28, py + 48, 3, head, INK, px + 28, px + 430)
        for i, ln in enumerate(lines):
            cv.text(px + 28, py + 104 + i * 26, 2, ln, INK)
        mx = px + 440
        my = py + 36
        if motif == "ship":
            cv.poly([(mx + 10, my + 90), (mx + 130, my + 90),
                     (mx + 118, my + 118), (mx + 22, my + 118)], BLUE)
            cv.vline(mx + 70, my + 30, 60, BLUE, 3)
            cv.poly([(mx + 70, my + 30), (mx + 104, my + 40),
                     (mx + 70, my + 50)], RED)
            cv.hline(mx + 10, my + 130, 120, BLUE, 3)
            cv.hline(mx + 30, my + 142, 80, BLUE, 3)
        elif motif == "march":
            for i in range(3):
                cv.disc(mx + 30 + i * 44, my + 50, 10, RED)
                cv.fill(mx + 22 + i * 44, my + 62, 16, 48, RED)
            cv.hline(mx + 8, my + 120, 124, RED, 4)
            cv.vline(mx + 8, my + 96, 28, RED, 3)
            cv.vline(mx + 132, my + 96, 28, RED, 3)
        elif motif == "radar":
            cv.circle(mx + 70, my + 80, 44, GREEN, 3)
            cv.line(mx + 70, my + 80, mx + 102, my + 48, GREEN, 3)
            cv.disc(mx + 52, my + 64, 4, GREEN)
            cv.disc(mx + 88, my + 96, 4, GREEN)
            cv.hline(mx + 26, my + 124, 88, GREEN, 3)
        elif motif == "sat":
            cv.fill(mx + 54, my + 66, 32, 20, GOLD_DK)
            cv.fill(mx + 10, my + 70, 40, 12, GOLD_DK)
            cv.fill(mx + 90, my + 70, 40, 12, GOLD_DK)
            cv.circle(mx + 70, my + 76, 52, GOLD_DK, 2)
            cv.circle(mx + 70, my + 76, 64, GOLD_DK, 2)

    # ---- sources footer ----
    cv.fill(0, 976, W, 48, INK)
    cv.text(24, 992, 2,
            "SOURCES: REUTERS  |  ALL STORIES FIRST PUBLISHED SAT 28 NOV 2026",
            GOLD)
    cv.text(880, 992, 2, "MAKE.FUN", WHITE)

    return cv


if __name__ == "__main__":
    cv = draw()
    out = output_path()
    write_png(out, cv)
    print("wrote %s 1024x1024" % out)
