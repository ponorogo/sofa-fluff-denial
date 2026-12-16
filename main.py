#!/usr/bin/env python3
"""Room Service: I Found This Fluff, Sir.

A golden retriever, bow-tied like a butler, sits proudly in the wreckage
of an exploded sofa cushion and presents a silver tray of fluff as if he
merely discovered it. Pure-stdlib editorial-cartoon rasteriser: shapes are
drawn on a 2x supersampled canvas and box-downsampled to 1024x1024, then
written as a PNG with zlib + struct. Fully deterministic.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
OUT = os.environ.get("ENTRY_OUT", "/output/entry.png")

# --- palette -------------------------------------------------------------
INK    = (58, 36, 21)      # warm brown outline
WALL   = (246, 231, 199)   # cream
WALL_D = (238, 216, 176)
FLOOR  = (176, 118, 74)
FLOOR_D= (150, 96, 56)
RUG    = (178, 74, 58)     # rust
RUG_D  = (146, 56, 44)
SOFA   = (38, 110, 112)    # deep teal
SOFA_D = (27, 82, 86)
SOFA_L = (62, 140, 140)
CUSH   = (232, 163, 61)    # intact cushion, mustard
CUSH_D = (198, 132, 40)
FLUFF  = (255, 252, 244)
FLUFF_S= (226, 216, 196)   # fluff shadow
DOG    = (232, 163, 61)    # golden
DOG_L  = (248, 196, 110)
DOG_D  = (196, 124, 38)
EAR    = (178, 104, 34)
CREAM  = (252, 232, 196)   # muzzle / chest
NOSE   = (52, 34, 28)
TONGUE = (238, 128, 138)
BOW    = (196, 44, 52)     # bow tie red
BOW_D  = (150, 30, 40)
SILVER = (206, 214, 220)
SILVER_D = (150, 162, 172)
WHITE  = (255, 255, 255)

buf = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def fill_all(c):
    row = bytes(c) * W
    for y in range(H):
        buf[y * W * 3:(y + 1) * W * 3] = row


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    x0, x1 = max(0, x0), min(W, x1)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    cosr, sinr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        if y < 0 or y >= H:
            continue
        dy = y - cy
        # solve x-span of rotated ellipse on this scanline by sampling ends
        # via quadratic form; fall back to per-pixel inside the bbox row.
        x_lo, x_hi = int(cx - ext), int(cx + ext)
        for x in range(max(0, x_lo), min(W, x_hi + 1)):
            dx = x - cx
            u = (dx * cosr + dy * sinr) / rx
            v = (-dx * sinr + dy * cosr) / ry
            if u * u + v * v <= 1.0:
                i = (y * W + x) * 3
                buf[i:i + 3] = bytes(c)


def poly(points, c):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            a, b = max(0, int(xs[k])), min(W, int(xs[k + 1]) + 1)
            if b > a:
                i = (y * W + a) * 3
                buf[i:i + (b - a) * 3] = bytes(c) * (b - a)


def capsule(x1, y1, x2, y2, w, c):
    x1, y1, x2, y2, r = x1 * S, y1 * S, x2 * S, y2 * S, w * S / 2
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy or 1
    for y in range(int(min(y1, y2) - r - 1), int(max(y1, y2) + r + 2)):
        if y < 0 or y >= H:
            continue
        for x in range(int(min(x1, x2) - r - 1), int(max(x1, x2) + r + 2)):
            if x < 0 or x >= W:
                continue
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / L2))
            px, py = x1 + t * dx - x, y1 + t * dy - y
            if px * px + py * py <= r * r:
                i = (y * W + x) * 3
                buf[i:i + 3] = bytes(c)


def line(points, w, c):
    for a, b in zip(points, points[1:]):
        capsule(a[0], a[1], b[0], b[1], w, c)


def bez(p0, p1, p2, p3, steps=24):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0] +
                    3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] +
                    3 * u * t * t * p2[1] + t**3 * p3[1]))
    return pts


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, c)


def outlined_ellipse(cx, cy, rx, ry, fill, ow=5, rot=0.0, ink=INK):
    ellipse(cx, cy, rx + ow, ry + ow, ink, rot)
    ellipse(cx, cy, rx, ry, fill, rot)


def fluff_tuft(cx, cy, r, seed=0):
    """A lumpy wad of cushion stuffing: big scalloped bumps around a
    deliberately small core, with little fibre curls inside, so it reads
    as cotton wadding at a glance rather than a smooth oval."""
    bumps = []
    n = 9
    for i in range(n):
        a = i * 2 * math.pi / n + seed * 0.7
        # ring of bumps well outside the core, sizes varied deterministically
        bx = cx + r * 0.80 * math.cos(a)
        by = cy + r * 0.54 * math.sin(a)
        br = r * (0.34 + 0.13 * ((i * 53 + seed * 7) % 4) / 3)
        bumps.append((bx, by, br))
    # outline pass: ink bumps + a small ink core (NOT a big covering oval)
    for bx, by, br in bumps:
        ellipse(bx, by, br + 4.5, br * 0.85 + 4.5, INK)
    ellipse(cx, cy, r * 0.80 + 4.5, r * 0.54 + 4.5, INK)
    # fill pass: bumps first, then the small core; the ink scallops
    # between neighbouring bumps stay visible as stuffing seams
    for bx, by, br in bumps:
        ellipse(bx, by, br, br * 0.85, FLUFF)
    ellipse(cx, cy, r * 0.80, r * 0.54, FLUFF)
    # soft shading tucked into the lower bumps only (no central oval)
    ellipse(cx - r * 0.45, cy + r * 0.38, r * 0.34, r * 0.18, FLUFF_S)
    ellipse(cx + r * 0.48, cy + r * 0.36, r * 0.30, r * 0.16, FLUFF_S)
    ellipse(cx - r * 0.38, cy - r * 0.34, r * 0.28, r * 0.15, WHITE)
    # fibre curls: short C-shaped strokes scattered through the wad
    curl_c = (203, 189, 158)
    w = max(2.6, r * 0.065)
    # positions/flips shuffled per seed so the curls never line up into
    # a sleepy face; smaller and more numerous = fibre texture
    spots = ((-0.48, -0.18), (-0.12, -0.36), (0.34, -0.28), (0.55, 0.10),
             (-0.30, 0.14), (0.08, 0.08), (-0.52, 0.34), (0.38, 0.36))
    for k, (fx, fy) in enumerate(spots):
        flip = 1 if (seed * 5 + k * 7) % 3 else -1
        px = cx + fx * r + ((seed + k * 3) % 3 - 1) * r * 0.07
        py = cy + fy * r + ((seed * 2 + k) % 3 - 1) * r * 0.05
        s = r * (0.13 + 0.04 * ((seed + k) % 3) / 2)
        pts = bez((px - s, py), (px - s * 0.2, py - s * flip),
                  (px + s * 0.9, py - s * 0.7 * flip),
                  (px + s * 0.55, py + s * 0.35 * flip), steps=12)
        line(pts, w, curl_c)


# --- tiny 5x7 bitmap font (only the glyphs the speech bubble needs) -----
FONT = {
    'I': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    'F': ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    'O': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'U': ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'N': ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    'D': ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'H': ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'R': ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    ',': [".....", ".....", ".....", ".....", ".....", ".##..", ".#..."],
    '.': [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ' ': ["....."] * 7,
}


def text(x, y, s, scale, c):
    cx = x
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, px in enumerate(row):
                if px == '#':
                    rect(cx + gx * scale, y + gy * scale,
                         cx + (gx + 1) * scale, y + (gy + 1) * scale, c)
        cx += 6 * scale
    return cx - x


# --- scene ---------------------------------------------------------------
def draw():
    fill_all(WALL)
    # wallpaper stripes + picture frame, knocked askew by the blast
    for x in range(40, 1024, 92):
        rect(x, 0, x + 26, 700, WALL_D)
    rect(0, 688, 1024, 1024, FLOOR)
    for y in range(724, 1024, 58):
        rect(0, y, 1024, y + 5, FLOOR_D)
    rect(0, 680, 1024, 696, INK)
    # crooked frame, top right
    poly([(726, 66), (946, 96), (928, 252), (708, 222)], INK)
    poly([(740, 84), (930, 110), (915, 234), (724, 208)], (196, 222, 226))
    ellipse(826, 150, 44, 34, (250, 214, 120), rot=0.13)   # sun in painting
    poly([(724, 208), (800, 150), (856, 196), (915, 160), (915, 234)], SOFA_L)

    # rug
    outlined_ellipse(512, 902, 452, 118, RUG, ow=5)
    ellipse(512, 902, 398, 92, RUG_D)
    ellipse(512, 902, 352, 76, RUG)

    # ---- sofa -----------------------------------------------------------
    # backrest
    rrect(96, 318, 928, 600, 46, INK)
    rrect(104, 326, 920, 592, 40, SOFA)
    for x in (300, 512, 724):                      # backrest seams
        capsule(x, 348, x, 560, 7, SOFA_D)
    # seat base
    rrect(88, 556, 936, 726, 34, INK)
    rrect(96, 564, 928, 718, 28, SOFA_D)
    # intact cushion, left, slightly squashed: piping band, curved top
    # highlight, bottom shadow and a button with pull-creases, so it reads
    # as a plump sofa cushion rather than a drawer front
    rrect(150, 512, 452, 640, 34, INK)
    rrect(158, 520, 444, 632, 28, CUSH_D)          # piping band
    rrect(168, 530, 434, 622, 22, CUSH)
    ellipse(282, 554, 112, 20, (244, 188, 96))     # curved top sheen
    ellipse(306, 606, 118, 17, CUSH_D)             # underside shadow
    line(bez((184, 556), (250, 540), (352, 540), (418, 556)), 5, CUSH_D)
    line(bez((184, 600), (250, 616), (352, 616), (418, 600)), 5, CUSH_D)
    for gx, gy in ((248, 560), (354, 560), (248, 596), (354, 596)):
        capsule(301, 578, gx, gy, 4, CUSH_D)       # creases to the button
    ellipse(301, 578, 15, 15, CUSH_D)              # button
    ellipse(301, 578, 8, 8, (164, 104, 28))
    # exploded cushion, right: tall torn shell, jagged ripped edge, and a
    # big burst of stuffing rising well above the seat (and above the
    # tray) so the explosion reads even behind the dog
    shell = [(542, 642), (548, 472), (594, 530), (628, 424), (670, 502),
             (714, 402), (754, 490), (798, 410), (834, 500), (876, 446),
             (888, 642)]
    poly(shell, INK)
    inner = [(x + (7 if x < 715 else -7), y + 9) for x, y in shell]
    poly(inner, CUSH)
    inner2 = [(x + (16 if x < 715 else -16), y + 22) for x, y in shell]
    poly(inner2, CUSH_D)                           # hollow inside of shell
    line(shell[1:-1], 6, (164, 104, 28))           # torn edge shading
    fluff_tuft(724, 434, 92, seed=3)               # the burst itself
    fluff_tuft(592, 472, 50, seed=7)
    fluff_tuft(856, 468, 54, seed=5)
    fluff_tuft(704, 528, 58, seed=11)              # stuffing pouring out
    # front flap of the torn cushion, in FRONT of the stuffing: its
    # jagged ripped edge is the clearest "this cushion exploded" cue
    flap = [(552, 642), (560, 538), (606, 588), (646, 530), (690, 584),
            (734, 534), (778, 584), (822, 530), (862, 578), (888, 546),
            (888, 642)]
    poly(flap, INK)
    flap_in = [(x + (6 if x < 720 else -6), y + 8) for x, y in flap]
    poly(flap_in, CUSH)
    line(flap[1:-1], 5, (164, 104, 28))
    ellipse(720, 618, 130, 16, CUSH_D)             # flap underside shadow
    fluff_tuft(846, 652, 50, seed=13)              # spilling over seat front
    fluff_tuft(612, 656, 42, seed=15)
    # arms
    for x0 in (64, 856):
        rrect(x0, 448, x0 + 118, 730, 40, INK)
        rrect(x0 + 8, 456, x0 + 110, 722, 34, SOFA)
        ellipse(x0 + 59, 486, 40, 26, SOFA_L)
    # cushion shell draped over right arm like a flag of surrender
    poly([(884, 452), (962, 486), (940, 612), (896, 560), (872, 610),
          (862, 500)], INK)
    poly([(890, 464), (950, 494), (932, 596), (898, 548), (880, 592),
          (872, 502)], CUSH)
    fluff_tuft(916, 520, 30, seed=9)

    # fluff drifts on sofa + floor, paw-print trail through the front drift
    fluff_tuft(238, 646, 44, seed=2)
    fluff_tuft(120, 780, 62, seed=4)
    fluff_tuft(902, 792, 70, seed=6)
    fluff_tuft(788, 884, 58, seed=8)
    fluff_tuft(196, 896, 66, seed=1)
    fluff_tuft(512, 948, 84, seed=10)
    for px, py, rot in ((330, 872, -0.4), (392, 908, 0.3), (640, 916, -0.3),
                        (700, 876, 0.4)):
        ellipse(px, py, 15, 11, FLUFF_S, rot=rot)
        for k in (-1, 0, 1):
            ellipse(px + k * 15, py - 15, 6, 8, FLUFF_S, rot=rot)
    # airborne tufts, still settling
    for cx, cy, r, sd in ((150, 300, 30, 3), (880, 300, 34, 5),
                          (700, 210, 24, 7), (642, 138, 20, 2),
                          (940, 430, 26, 4), (84, 470, 24, 6)):
        fluff_tuft(cx, cy, r, seed=sd)

    # ---- the dog: sitting proudly, dead centre -------------------------
    # tail sweeping the fluff, mid-wag
    line(bez((606, 838), (706, 856), (762, 812), (742, 748)), 40, INK)
    line(bez((606, 838), (706, 856), (762, 812), (742, 748)), 28, DOG)
    line(bez((720, 806), (748, 788), (750, 764), (742, 748)), 26, DOG_L)
    # haunches
    outlined_ellipse(404, 826, 96, 84, DOG, ow=6, rot=0.35)
    outlined_ellipse(620, 826, 96, 84, DOG, ow=6, rot=-0.35)
    # body, chest out
    body = (bez((512, 520), (408, 540), (386, 700), (404, 856)) +
            bez((404, 856), (452, 892), (572, 892), (620, 856))[1:] +
            bez((620, 856), (638, 700), (616, 540), (512, 520))[1:])
    poly([(x, y) for x, y in body], DOG)
    line(body + [body[0]], 11, INK)
    # cream chest bib
    chest = (bez((512, 566), (452, 590), (446, 720), (472, 838)) +
             bez((472, 838), (500, 856), (528, 856), (552, 838))[1:] +
             bez((552, 838), (578, 720), (572, 590), (512, 566))[1:])
    poly(chest, CREAM)
    # front legs: left planted, right raised to hold the tray
    capsule(452, 720, 446, 884, 56, INK)
    capsule(452, 720, 446, 884, 43, DOG)
    outlined_ellipse(444, 892, 40, 24, DOG_L, ow=5)          # left paw
    for tx in (424, 444, 464):
        capsule(tx, 880, tx, 900, 5, INK)
    capsule(576, 700, 728, 662, 56, INK)                     # raised arm
    capsule(576, 700, 728, 662, 43, DOG)
    # paw planted directly under the tray stem (tray centre x=742), drawn
    # before the tray so the tray foot rests on top of it
    outlined_ellipse(742, 680, 38, 27, DOG_L, ow=5)
    for tx in (720, 742, 764):
        capsule(tx, 690, tx, 704, 5, INK)
    # hind paws peeking out
    outlined_ellipse(352, 900, 48, 26, DOG_L, ow=5, rot=0.15)
    outlined_ellipse(672, 900, 48, 26, DOG_L, ow=5, rot=-0.15)

    # ---- silver tray of "found" fluff, presented at paw's length -------
    ellipse(742, 618, 128, 30, INK)
    ellipse(742, 612, 128, 30, SILVER)
    ellipse(742, 606, 104, 22, SILVER_D)
    capsule(742, 640, 742, 664, 16, SILVER_D)                # stem
    ellipse(742, 668, 44, 11, INK)
    ellipse(742, 665, 44, 11, SILVER)
    fluff_tuft(742, 566, 62, seed=12)                        # the evidence
    # toes curling up the front of the tray foot: paw is supporting it
    for tx in (722, 742, 762):
        capsule(tx, 652, tx, 668, 11, INK)
        capsule(tx, 652, tx, 668, 7, DOG_L)
    # little evidence tag tied to the fluff
    capsule(792, 540, 824, 576, 4, INK)
    poly([(824, 560), (876, 576), (862, 622), (812, 606)], INK)
    poly([(828, 568), (866, 580), (855, 612), (819, 600)], WHITE)
    ellipse(834, 582, 5, 5, BOW)

    # ---- head: chin up, side-eye innocence, enormous grin --------------
    # ears first, flopping behind the cheeks
    ear_l = (bez((420, 330), (348, 356), (336, 486), (392, 556)) +
             bez((392, 556), (436, 540), (446, 430), (440, 352))[1:])
    poly(ear_l, EAR)
    line(ear_l + [ear_l[0]], 10, INK)
    ear_r = (bez((604, 330), (676, 356), (688, 486), (632, 556)) +
             bez((632, 556), (588, 540), (578, 430), (584, 352))[1:])
    poly(ear_r, EAR)
    line(ear_r + [ear_r[0]], 10, INK)
    # skull
    outlined_ellipse(512, 420, 128, 118, DOG, ow=6)
    ellipse(512, 356, 96, 58, DOG_L)                          # forehead sheen
    # one guilty tuft stuck on top of the head (not the nose — the crown)
    fluff_tuft(512, 300, 34, seed=14)
    # muzzle
    outlined_ellipse(512, 486, 82, 58, CREAM, ow=5)
    outlined_ellipse(512, 452, 34, 24, NOSE, ow=4)
    ellipse(500, 444, 11, 7, (120, 96, 88))                   # nose shine
    capsule(512, 476, 512, 496, 6, INK)
    # grin: wide, toothy, utterly unbothered
    grin = bez((440, 492), (478, 548), (548, 548), (584, 492))
    line(grin, 9, INK)
    poly([(462, 516), (562, 516), (548, 544), (476, 544)], WHITE)
    for tx in (487, 512, 537):
        capsule(tx, 518, tx, 540, 4, INK)
    line(bez((440, 492), (478, 548), (548, 548), (584, 492)), 7, INK)
    ellipse(512, 552, 26, 20, TONGUE)                         # tongue tip
    capsule(512, 540, 512, 562, 4, (206, 96, 108))
    # eyes: big, shiny, glancing AWAY from the tray (toward viewer-left)
    for ex in (456, 568):
        outlined_ellipse(ex, 410, 27, 31, WHITE, ow=5)
        ellipse(ex - 9, 404, 14, 17, NOSE)                   # pupil, side-eye
        ellipse(ex - 14, 396, 5, 6, WHITE)
    # raised innocent brows
    line(bez((424, 362), (448, 344), (478, 344), (492, 358)), 9, INK)
    line(bez((532, 358), (546, 344), (576, 344), (600, 362)), 9, INK)
    # blush of pride
    ellipse(408, 478, 24, 14, (244, 170, 130))
    ellipse(616, 478, 24, 14, (244, 170, 130))

    # ---- bow tie: the butler's uniform ---------------------------------
    poly([(512, 574), (452, 544), (452, 604)], INK)
    poly([(512, 574), (572, 544), (572, 604)], INK)
    poly([(508, 574), (462, 552), (462, 596)], BOW)
    poly([(516, 574), (562, 552), (562, 596)], BOW)
    outlined_ellipse(512, 574, 15, 15, BOW_D, ow=4)

    # ---- speech bubble --------------------------------------------------
    # wide, tall bubble; tail tip aims at the top-left of the dog's head.
    # Text at scale 5: "I FOUND THIS," is 13 glyphs * 6 * 5 = 390 wide,
    # centred in the 496-wide inner bubble with room to spare.
    bubble = [(44, 48), (580, 48), (580, 208), (396, 208), (452, 282),
              (348, 208), (44, 208)]
    poly(bubble, INK)
    inner_b = [(56, 60), (568, 60), (568, 196), (390, 196), (446, 260),
               (356, 196), (56, 196)]
    poly(inner_b, WHITE)
    text(117, 84, "I FOUND THIS,", 5, INK)
    text(117, 136, "SIR.", 5, INK)


def downsample_and_write(path):
    out_w = out_h = 1024
    raw = bytearray()
    for y in range(out_h):
        raw.append(0)                       # PNG filter: none
        for x in range(out_w):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = S * S
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", out_w, out_h, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


if __name__ == "__main__":
    draw()
    size = downsample_and_write(OUT)
    print(f"wrote {OUT}: 1024x1024, {size} bytes")
