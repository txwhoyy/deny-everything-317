#!/usr/bin/env python3
"""Deny Everything: a smug golden retriever on an exploded teal sofa cushion.
Pure stdlib rasterizer -> 1024x1024 PNG at /output/entry.png (no text)."""
import os, zlib, struct, math, random

W = H = 1024
buf = bytearray(W * H * 3)

CREAM = (250, 240, 214)
BROWN = (92, 58, 32)
DARK = (58, 38, 24)
TEAL = (24, 138, 140)
TEAL_D = (16, 102, 108)
TEAL_L = (52, 172, 170)
GOLD = (233, 172, 82)
GOLD_D = (205, 138, 54)
GOLD_L = (247, 203, 122)
PALE = (252, 236, 196)
WHITE = (255, 253, 248)
FLUFF_SH = (226, 220, 205)
PINK = (240, 150, 150)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        row = bytes(c) * (min(W, x1) - max(0, x0))
        s = base + max(0, x0) * 3
        buf[s:s + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not (0 <= y < H):
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = int(cx - dx), int(cx + dx)
        base = y * W * 3
        a, b = max(0, x0), min(W, x1 + 1)
        if b > a:
            s = base + a * 3
            buf[s:s + (b - a) * 3] = bytes(c) * (b - a)


def oellipse(cx, cy, rx, ry, c, ow=7):
    ellipse(cx, cy, rx + ow, ry + ow, BROWN)
    ellipse(cx, cy, rx, ry, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ocircle(cx, cy, r, c, ow=6):
    oellipse(cx, cy, r, r, c, ow)


def polygon(pts, c):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            a, b = max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)
            if b > a:
                s = (y * W + a) * 3
                buf[s:s + (b - a) * 3] = bytes(c) * (b - a)


def opolygon(pts, c, ow=8):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    big = []
    for x, y in pts:
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy) or 1
        big.append((int(x + dx / d * ow), int(y + dy / d * ow)))
    polygon(big, BROWN)
    polygon(pts, c)


def line(x0, y0, x1, y1, c, w=7):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), w // 2, c)


def rrect(x0, y0, x1, y1, r, c, outline=True):
    if outline:
        rrect(x0 - 8, y0 - 8, x1 + 8, y1 + 8, r + 8, BROWN, False)
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        circle(cx, cy, r, c)


def fluff(cx, cy, scale=1.0, seed=0):
    rnd = random.Random(seed)
    blobs = [(0, 0, 34), (-30, 8, 26), (30, 6, 27), (-14, -20, 24), (16, -18, 25), (0, 16, 26)]
    for dx, dy, r in blobs:
        circle(int(cx + dx * scale), int(cy + dy * scale), int((r + 5) * scale), FLUFF_SH)
    for dx, dy, r in blobs:
        circle(int(cx + dx * scale), int(cy + dy * scale), int(r * scale), WHITE)
    for _ in range(5):
        a = rnd.uniform(0, 6.28)
        line(int(cx), int(cy), int(cx + math.cos(a) * 30 * scale),
             int(cy + math.sin(a) * 22 * scale), FLUFF_SH, 3)


def draw():
    rect(0, 0, W, H, CREAM)
    # soft wall dots / floor
    rect(0, 820, W, H, (240, 222, 182))
    line(0, 820, W, 820, (222, 198, 152), 6)
    ellipse(512, 880, 420, 62, (226, 202, 158))

    # ---- sofa backrest ----
    rrect(150, 300, 874, 700, 70, TEAL)
    rrect(190, 340, 834, 660, 55, TEAL_L, outline=False)
    # backrest buttons / seams
    for x in (300, 512, 724):
        ocircle(x, 430, 13, TEAL_D, 4)
    line(512, 345, 512, 655, TEAL_D, 6)

    # ---- exploded seat cushion: two torn halves ----
    opolygon([(170, 660), (470, 620), (430, 700), (490, 740), (420, 790),
              (180, 800), (150, 720)], TEAL)
    opolygon([(854, 660), (560, 620), (600, 700), (540, 745), (615, 795),
              (845, 800), (880, 720)], TEAL)
    # white stuffing bursting from the tear
    for i, (x, y, s) in enumerate([(470, 690, 1.1), (555, 700, 1.2), (512, 745, 1.3),
                                   (425, 745, 0.9), (610, 750, 0.9), (512, 655, 0.9)]):
        fluff(x, y, s, seed=10 + i)
    # zigzag torn stitches along both torn edges
    for pts in [[(470, 625), (432, 665), (478, 700), (438, 740), (472, 778)],
                [(560, 625), (598, 665), (552, 702), (592, 742), (558, 780)]]:
        for i in range(len(pts) - 1):
            line(*pts[i], *pts[i + 1], WHITE, 9)
            line(*pts[i], *pts[i + 1], BROWN, 3)

    # sofa arms
    rrect(105, 520, 245, 815, 55, TEAL_D)
    rrect(779, 520, 919, 815, 55, TEAL_D)
    ellipse(175, 545, 62, 34, TEAL_L)
    ellipse(849, 545, 62, 34, TEAL_L)
    # sofa feet
    rect(205, 815, 245, 865, BROWN); rect(779, 815, 819, 865, BROWN)

    # ---- tail: long feathered plume curling low around the sofa's right
    # side, well away from the raised paw so the two never read as one limb ----
    opolygon([(630, 745), (760, 800), (880, 825), (950, 770), (958, 700),
              (905, 705), (880, 760), (790, 745), (680, 690)], GOLD_L)
    for x0, y0, x1, y1 in [(700, 730, 800, 780), (770, 755, 875, 790),
                           (845, 760, 925, 735), (895, 740, 940, 712)]:
        line(x0, y0, x1, y1, GOLD_D, 6)
    fluff(940, 700, 0.7, seed=31)

    # ---- dog body sitting proudly ----
    oellipse(512, 665, 185, 165, GOLD, 9)
    ellipse(512, 700, 118, 118, PALE)          # chest
    # hind legs / feet splayed
    oellipse(360, 800, 95, 48, GOLD_D, 8)
    oellipse(664, 800, 95, 48, GOLD_D, 8)
    for x in (325, 365, 405, 625, 665, 705):
        line(x, 782, x, 812, BROWN, 5)
    # front leg down (left)
    opolygon([(420, 640), (478, 640), (472, 800), (415, 800)], GOLD)
    oellipse(445, 805, 48, 30, GOLD_L, 7)
    for x in (425, 448, 470):
        line(x, 790, x, 812, BROWN, 5)
    # raised paw is drawn after the head (below) so the ear can't cover it

    # ---- head ----
    # floppy ears
    opolygon([(385, 300), (300, 330), (285, 540), (360, 590), (415, 480), (410, 350)], GOLD_D)
    opolygon([(640, 300), (725, 330), (740, 540), (665, 590), (610, 480), (615, 350)], GOLD_D)
    oellipse(512, 405, 185, 168, GOLD, 9)
    ellipse(512, 330, 150, 80, GOLD_L)         # forehead light
    # muzzle
    oellipse(512, 495, 105, 72, PALE, 7)
    # nose
    oellipse(512, 462, 42, 30, DARK, 5)
    ellipse(496, 450, 13, 8, (140, 110, 90))
    # smug mouth: flat line curving up one side
    line(512, 492, 512, 518, BROWN, 7)
    line(512, 518, 462, 522, BROWN, 7)
    line(462, 522, 448, 508, BROWN, 7)
    line(512, 518, 566, 514, BROWN, 7)
    line(566, 514, 582, 496, BROWN, 7)         # smirk lift
    ellipse(612, 505, 30, 16, PINK)            # cheek blush
    ellipse(412, 505, 30, 16, PINK)

    # side-eye denying eyes: pupils glancing hard left, heavy lids
    for cx in (432, 592):
        oellipse(cx, 392, 40, 34, WHITE, 6)
        circle(cx - 20, 396, 15, DARK)         # pupil far left
        circle(cx - 25, 390, 5, WHITE)
        # heavy upper lid
        polygon([(cx - 42, 392), (cx - 30, 360), (cx + 30, 360), (cx + 42, 392),
                 (cx + 20, 380), (cx - 20, 380)], GOLD_D)
        line(cx - 40, 384, cx + 40, 384, BROWN, 7)
    # raised innocent brows
    line(392, 330, 462, 318, BROWN, 10)
    line(562, 318, 632, 330, BROWN, 10)

    # ---- raised paw (right) — "wasn't me": held high and clear beside the
    # head, drawn last over ear and sofa so it reads instantly ----
    opolygon([(590, 635), (662, 600), (778, 430), (712, 388), (612, 545)], GOLD)
    oellipse(800, 368, 68, 80, GOLD_L, 9)
    ellipse(800, 394, 33, 29, PINK)            # main pad
    for dx, dy in [(-42, -42), (-14, -58), (15, -58), (43, -40)]:
        ellipse(800 + dx, 368 + dy, 14, 19, PINK)

    # fluff stuck on head + nose (the evidence)
    fluff(455, 238, 1.0, seed=41)
    fluff(575, 252, 0.75, seed=42)
    fluff(548, 448, 0.42, seed=43)

    # ---- flying fluff everywhere ----
    spots = [(120, 180, 1.0), (300, 110, 0.8), (720, 120, 0.9), (905, 210, 1.1),
             (90, 420, 0.85), (935, 460, 0.9), (180, 900, 0.9), (850, 905, 1.0),
             (512, 95, 0.7), (250, 250, 0.6), (705, 185, 0.6), (130, 660, 0.7),
             (900, 680, 0.75), (380, 915, 0.7), (660, 920, 0.75)]
    for i, (x, y, s) in enumerate(spots):
        fluff(x, y, s, seed=60 + i)
    # small drifting bits
    rnd = random.Random(7)
    for _ in range(70):
        x, y = rnd.randint(30, 994), rnd.randint(30, 960)
        circle(x, y, rnd.randint(4, 10), WHITE)
        circle(x, y, rnd.randint(2, 5), FLUFF_SH)

    # ---- big foreground fluff piles spilling toward the viewer ----
    fluff(135, 945, 2.1, seed=91)
    fluff(895, 950, 2.2, seed=92)
    fluff(505, 975, 1.8, seed=93)
    fluff(60, 835, 1.4, seed=94)
    fluff(970, 600, 1.3, seed=95)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    out_dir = os.path.dirname(os.path.abspath(path))
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return len(png)


if __name__ == "__main__":
    draw()
    path = os.environ.get("ENTRY_PNG_PATH", "/output/entry.png")
    size = write_png(path)
    print(f"wrote {path} {size} bytes {W}x{H}")
