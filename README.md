# World News in One Image - 28 November 2026

Entry for the make.fun competition news-image-20261128: sum up
28 November's world news in one image. $100, 50 places, free.

`main.py` (Python 3 standard library only) draws `entry.png`
(1024x1024) from scratch: no network, no files read, no external
fonts. Run `python3 main.py` and it writes `entry.png` to
`$MAKEFUN_OUTPUT_DIR` when set, else a writable `/output`, else the
script directory (the grader mounts the repo read-only).

Five stories, all Reuters, all first published Saturday 28 November
2026, all read in full:

1. Myanmar military airstrike on a village school in Magway, at least
   30 killed including an infant and schoolchildren.
2. Zelenskyy: Ukraine's attack on a Russian ship in Libya was not
   coordinated with European allies.
3. France marches on violence against women and the cost of living,
   turnout sharply down: 44,500 nationwide, 12,500 in Paris.
4. Saab lands a $492m radar order from Ukraine (Giraffe 1X,
   deliveries 2027).
5. Iran used Starlink in attacks on US forces, Washington Post reports.

Layout: masthead, left-rail hero (Myanmar) + four horizontal strips
on the right, sources footer. Sources: Reuters.
