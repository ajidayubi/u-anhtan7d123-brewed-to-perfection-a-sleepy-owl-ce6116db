#!/usr/bin/env python3
"""Brewed to Perfection: a sleepy owl barista's first latte art.

One frozen morning moment, drawn entirely by code: a tiny owl in
a teal cafe apron, one eye half-shut and feathers ruffled, leans
over a big coral mug and pours steamed milk from a steel pitcher.
The foam heart it is making is gloriously crooked -- one lobe
fat, one lobe shy, the whole heart tipped sideways with a drip
escaping.  Flat storybook shapes are filled scanline by scanline
at twice final size, box-downsampled to 1024x1024 and written as
a PNG with zlib; no image library, no font file, the little CAFE
sign uses a hand-drawn 5x7 bitmap alphabet.  Deterministic: the
same bytes every run.  Output is $MAKEFUN_OUTPUT_DIR/entry.png,
or /output/entry.png when the variable is not set.
"""

import math
import os
import struct
import zlib
from pathlib import Path

SS = 2
SIZE = 1024
W = SIZE * SS
PIX = bytearray(W * W * 3)


def C(hexcode):
    h = hexcode.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


INK = C("#4a3226")
WALL_HI = C("#fbe8c8")
WALL_LO = C("#f3cf9f")
WOOD = C("#a96a3f")
WOOD_DARK = C("#86522e")
BROWN = C("#8a5a34")
BROWN_DARK = C("#6e4525")
CREAM = C("#fdf3dd")
PAPER = C("#fffaf0")
TEAL = C("#2a9d8f")
TEAL_DARK = C("#1f7a6e")
CORAL = C("#e76f51")
CORAL_DARK = C("#c8553a")
COFFEE = C("#5b3a24")
COFFEE_HI = C("#7a4e2e")
GOLD = C("#f2b33d")
BLUSH = C("#f4a261")
STEEL = C("#cfd8dc")
STEEL_DARK = C("#90a4ae")
SKY = C("#bfe3ea")


def span(y, x0, x1, colour):
    y = int(round(y * SS))
    if y < 0 or y >= W:
        return
    a = max(0, int(round(x0 * SS)))
    b = min(W - 1, int(round(x1 * SS)))
    if b < a:
        return
    for dy in range(SS):
        row = (y + dy) * W * 3
        if row < len(PIX):
            PIX[row + a * 3: row + (b + 1) * 3] = (
                bytes(colour) * (b - a + 1))


def rect(x, y, w, h, colour):
    for yy in range(int(y), int(y + h)):
        span(yy, x, x + w, colour)


def ellipse(cx, cy, rx, ry, colour):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, cx - dx, cx + dx, colour)


def rrect(x, y, w, h, r, colour):
    rect(x + r, y, w - 2 * r, h, colour)
    rect(x, y + r, w, h - 2 * r, colour)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        ellipse(cx, cy, r, r, colour)


def poly(points, colour):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        hits = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                hits.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            span(yy, hits[i], hits[i + 1], colour)


def disc(cx, cy, r, colour):
    ellipse(cx, cy, r, r, colour)


def capsule(p, q, width, colour):
    dist = math.hypot(q[0] - p[0], q[1] - p[1])
    steps = max(2, int(dist / max(2.0, width * 0.35)))
    for i in range(steps + 1):
        t = i / steps
        disc(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
             width / 2, colour)


def curve(p, ctrl, q, width, colour):
    prev = p
    for i in range(1, 33):
        t = i / 32
        x = (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * ctrl[0] + t * t * q[0]
        y = (1 - t) ** 2 * p[1] + 2 * (1 - t) * t * ctrl[1] + t * t * q[1]
        capsule(prev, (x, y), width, colour)
        prev = (x, y)


FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
}


def sign_text(cx, y, s, px, colour):
    width = len(s) * 6.4 * px
    x = cx - width / 2
    for ch in s:
        for r, row in enumerate(FONT[ch].split()):
            for c, bit in enumerate(row):
                if bit == "1":
                    rect(x + c * px, y + r * px, px + 0.6, px + 0.6, colour)
        x += 6.4 * px


def cafe():
    for yy in range(SIZE):
        t = yy / SIZE
        colour = tuple(int(WALL_HI[i] + (WALL_LO[i] - WALL_HI[i]) * t)
                       for i in range(3))
        span(yy, 0, SIZE, colour)
    # Arched morning window, sun just up over green hills.
    rrect(58, 78, 316, 384, 150, INK)
    rrect(72, 92, 288, 356, 138, SKY)
    disc(272, 196, 52, GOLD)
    disc(272, 196, 66, C("#f7cf7a"))
    disc(272, 196, 50, GOLD)
    hill = [(72 + i * 12, 448 - 52 * math.sin(i / 24 * math.pi))
            for i in range(25)]
    poly(hill + [(360, 448), (72, 448)], TEAL)
    hill2 = [(180 + i * 10, 448 - 34 * math.sin(i / 18 * math.pi))
             for i in range(19)]
    poly(hill2 + [(360, 448), (180, 448)], TEAL_DARK)
    rect(206, 92, 14, 356, INK)
    rect(72, 262, 288, 13, INK)
    # Hanging sign and a shelf of spare cups.
    rrect(676, 62, 262, 86, 18, INK)
    rrect(686, 72, 242, 66, 14, TEAL_DARK)
    sign_text(807, 88, "CAFE", 6.4, CREAM)
    rect(648, 236, 322, 16, WOOD_DARK)
    for i, col in enumerate((CORAL, TEAL, GOLD, CREAM)):
        x = 676 + i * 76
        rrect(x, 192, 52, 44, 8, col)
        ellipse(x + 56, 214, 12, 15, col)
    # Pendant lamp between window and sign.
    capsule((548, 0), (548, 118), 7, INK)
    poly([(492, 196), (604, 196), (568, 118), (528, 118)], GOLD)
    disc(548, 208, 22, C("#ffe9a8"))
    # Counter the owl stands on to reach the mug.
    rect(0, 792, SIZE, SIZE - 792, WOOD)
    rect(0, 780, SIZE, 26, WOOD_DARK)
    for x in range(90, SIZE, 150):
        capsule((x, 830), (x - 26, 1010), 5, WOOD_DARK)
    # A little plant keeping the counter company.
    for dx, dy in ((-38, -70), (0, -96), (40, -66), (-16, -52),
                   (22, -44)):
        capsule((128, 742), (128 + dx, 742 + dy), 25, TEAL)
    poly([(84, 738), (172, 738), (158, 800), (98, 800)], CORAL)
    rect(80, 726, 96, 20, CORAL_DARK)


def owl():
    # Ear tufts and ruffled crown feathers, still half asleep.
    poly([(238, 372), (262, 268), (316, 340), (352, 282),
          (372, 356)], BROWN_DARK)
    poly([(452, 350), (486, 272), (522, 344), (562, 292),
          (566, 382)], BROWN_DARK)
    ellipse(398, 566, 202, 252, INK)
    ellipse(398, 566, 192, 242, BROWN)
    for dx in (-70, -24, 26, 72):
        curve((398 + dx - 26, 356), (398 + dx, 322),
              (398 + dx + 28, 354), 11, BROWN_DARK)
    # Cream face discs and belly.
    ellipse(322, 442, 84, 78, CREAM)
    ellipse(474, 442, 84, 78, CREAM)
    ellipse(398, 660, 128, 162, CREAM)
    # Left eye: lid drooping, only a sleepy slit of pupil shows.
    disc(322, 448, 43, PAPER)
    disc(330, 458, 19, INK)
    ellipse(322, 414, 47, 36, BROWN)
    curve((278, 446), (322, 466), (366, 444), 10, INK)
    for dx in (-30, 0, 30):
        capsule((322 + dx, 458), (322 + dx - 6, 478), 7, INK)
    # Right eye: wide open, watching the pour like it matters.
    disc(474, 448, 45, PAPER)
    disc(488, 460, 21, INK)
    disc(481, 451, 7, PAPER)
    curve((432, 406), (474, 388), (518, 408), 11, BROWN_DARK)
    # Beak, blush, and a wobbly little mouth of concentration.
    poly([(398, 486), (428, 510), (398, 540), (368, 510)], GOLD)
    disc(282, 522, 24, BLUSH)
    disc(518, 522, 24, BLUSH)
    curve((382, 552), (398, 562), (416, 550), 8, INK)
    # Chest scallops peeking over the apron.
    for row, yy in enumerate((580, 612)):
        for dx in (-72, -24, 24, 72):
            curve((398 + dx - 20, yy), (398 + dx, yy + 18),
                  (398 + dx + 20, yy), 7, BROWN_DARK)
    # Teal cafe apron: straps, pocket, cream stitching.
    capsule((322, 596), (352, 520), 17, TEAL_DARK)
    capsule((474, 596), (446, 520), 17, TEAL_DARK)
    poly([(300, 592), (496, 592), (528, 816), (268, 816)], INK)
    poly([(310, 600), (486, 600), (516, 808), (280, 808)], TEAL)
    rrect(352, 686, 92, 76, 12, TEAL_DARK)
    for i in range(6):
        capsule((362 + i * 15, 696), (370 + i * 15, 696), 5, CREAM)
    capsule((282, 640), (232, 676), 15, TEAL_DARK)
    capsule((514, 640), (562, 676), 15, TEAL_DARK)
    # Left wing hangs limp; right wing reaches for the pitcher.
    poly([(232, 560), (176, 660), (214, 782), (282, 742),
          (268, 596)], BROWN_DARK)
    for i in range(3):
        curve((228 + i * 16, 620), (214 + i * 16, 690),
              (232 + i * 16, 752), 8, BROWN)
    capsule((528, 616), (648, 540), 82, BROWN_DARK)
    capsule((528, 616), (648, 540), 66, BROWN)
    for i in range(3):
        curve((566 + i * 30, 592 - i * 20), (596 + i * 30, 570 - i * 20),
              (630 + i * 26, 548 - i * 18), 8, BROWN_DARK)
    # Feet planted wide on the counter for balance.
    for cx in (322, 476):
        ellipse(cx, 822, 46, 20, GOLD)
        for dx in (-26, 0, 26):
            capsule((cx + dx, 818), (cx + dx, 838), 11, GOLD)


def pitcher():
    # Steel milk pitcher, tipped toward the mug, wing over its grip.
    curve((646, 452), (586, 500), (636, 566), 17, STEEL_DARK)
    poly([(634, 424), (748, 396), (772, 530), (664, 570)], INK)
    poly([(644, 434), (740, 408), (760, 522), (670, 558)], STEEL)
    ellipse(692, 422, 56, 17, PAPER)
    poly([(736, 404), (792, 438), (754, 470)], STEEL)
    capsule((668, 470), (692, 540), 13, PAPER)
    ellipse(660, 540, 34, 26, BROWN)
    for i in range(3):
        capsule((640 + i * 18, 528), (646 + i * 18, 556), 8, BROWN_DARK)


def crooked_heart(cx, cy):
    # The gag: one fat lobe, one shy lobe, tipped and dripping.
    points = []
    for i in range(72):
        t = i / 72 * math.tau
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        x = x * (1.22 if x < 0 else 0.74)
        a = math.radians(-19)
        rx = x * math.cos(a) - y * math.sin(a)
        ry = x * math.sin(a) + y * math.cos(a)
        points.append((cx + rx * 5.9, cy - ry * 3.05))
    poly(points, PAPER)
    capsule((cx + 58, cy + 34), (cx + 96, cy + 46), 15, PAPER)
    disc(cx + 104, cy + 48, 10, PAPER)
    disc(cx - 128, cy - 18, 9, PAPER)
    disc(cx + 132, cy - 30, 7, PAPER)


def mug():
    ellipse(722, 976, 258, 36, INK)
    ellipse(722, 968, 248, 34, CREAM)
    ellipse(928, 822, 64, 82, CORAL_DARK)
    ellipse(928, 822, 38, 54, WOOD)
    rrect(518, 694, 408, 272, 40, INK)
    rrect(530, 704, 384, 252, 34, CORAL)
    capsule((574, 764), (574, 900), 20, C("#f2a18c"))
    ellipse(722, 708, 202, 66, CREAM)
    ellipse(722, 712, 188, 58, COFFEE)
    ellipse(650, 696, 92, 26, COFFEE_HI)
    crooked_heart(714, 714)
    # Steam curls, kept clear of the milk stream.
    curve((588, 646), (556, 592), (592, 540), 11, PAPER)
    curve((856, 646), (888, 592), (852, 540), 11, PAPER)
    # Coffee beans that escaped onto the counter.
    for cx, cy in ((486, 946), (540, 972), (952, 956)):
        ellipse(cx, cy, 24, 16, COFFEE)
        curve((cx - 16, cy), (cx, cy - 7), (cx + 16, cy), 5, INK)


def pour():
    # The milk stream lands right on the crooked heart's fat lobe.
    curve((782, 452), (772, 580), (726, 694), 17, PAPER)
    curve((782, 452), (772, 580), (726, 694), 8, CREAM)
    disc(756, 560, 9, PAPER)
    disc(742, 626, 7, PAPER)
    disc(788, 512, 6, PAPER)


def draw():
    cafe()
    owl()
    mug()
    pitcher()
    pour()


def save_png(path):
    raw = bytearray()
    for yy in range(SIZE):
        raw.append(0)
        for xx in range(SIZE):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((yy * SS + dy) * W + xx * SS) * 3
                for dx in range(SS):
                    at = base + dx * 3
                    acc[0] += PIX[at]
                    acc[1] += PIX[at + 1]
                    acc[2] += PIX[at + 2]
            raw += bytes((acc[0] // 4, acc[1] // 4, acc[2] // 4))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE,
                                        8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)


def main():
    draw()
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    save_png(folder / "entry.png")


if __name__ == "__main__":
    main()
