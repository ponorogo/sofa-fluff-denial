#!/usr/bin/env python3
"""The Cat Did It -- a make.fun pairwise-image entry.

A golden retriever sits proudly in the middle of an exploded sofa cushion,
wearing the stuffing as a judge's wig, holding a mugshot sign that blames
the cat.  The cat, spotless except for one planted tuft, wears a halo.
Crime-scene evidence markers and a trail of fluffy paw prints complete
the frame-up.

Pure Pillow, deterministic, no external assets.  Draws at 2x and
downscales to a 1024x1024 PNG in the output directory.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

SS = 2                      # supersample factor
W = H = 1024

# ---------------------------------------------------------------- palette
INK = (67, 40, 24)          # warm dark-brown outline
WALL = (244, 205, 158)
WALL_STRIPE = (238, 192, 140)
FLOOR = (176, 113, 63)
FLOOR_LINE = (146, 90, 48)
RUG = (46, 110, 106)
RUG_RING = (222, 184, 110)
SOFA = (142, 59, 70)
SOFA_DARK = (112, 42, 54)
SOFA_LIGHT = (168, 82, 92)
HOLE = (58, 31, 36)
GOLD = (232, 163, 61)
GOLD_DARK = (201, 123, 38)
GOLD_DEEP = (172, 98, 28)
CREAM = (247, 220, 168)
FLUFF = (255, 250, 238)
FLUFF_SHADE = (233, 219, 196)
SIGN = (255, 246, 224)
CAT = (120, 124, 138)
CAT_DARK = (92, 96, 110)
MARKER = (250, 204, 21)

img = Image.new("RGB", (W * SS, H * SS), WALL)
d = ImageDraw.Draw(img, "RGBA")


def s(v):
    return v * SS


def box(b):
    return [s(b[0]), s(b[1]), s(b[2]), s(b[3])]


def pts(p):
    return [(s(x), s(y)) for x, y in p]


def E(b, fill, outline=INK, w=6):
    d.ellipse(box(b), fill=fill, outline=outline,
              width=s(w) if outline else 1)


def P(p, fill, outline=INK, w=6):
    d.polygon(pts(p), fill=fill)
    if outline:
        d.line(pts(p) + [pts(p)[0]], fill=outline, width=s(w), joint="curve")


def L(p, fill=INK, w=6):
    d.line(pts(p), fill=fill, width=s(w), joint="curve")


def R(b, rad, fill, outline=INK, w=6):
    d.rounded_rectangle(box(b), radius=s(rad), fill=fill, outline=outline,
                        width=s(w) if outline else 1)


def ARC(b, a0, a1, fill=INK, w=6):
    d.arc(box(b), a0, a1, fill=fill, width=s(w))


def thick(p, fill, w, outline=INK, ow=5):
    """A limb/tail: outlined thick polyline."""
    if outline:
        d.line(pts(p), fill=outline, width=s(w + ow * 2), joint="curve")
    d.line(pts(p), fill=fill, width=s(w), joint="curve")


def cloud(cx, cy, r, seed=0, fill=FLUFF, outline=FLUFF_SHADE, w=4):
    """A puff of sofa stuffing: overlapping circles, one soft outline pass."""
    rng = random.Random(seed)
    puffs = [(0, 0, 1.0)]
    for _ in range(7):
        ang = rng.uniform(0, math.tau)
        dist = rng.uniform(0.45, 0.8)
        puffs.append((math.cos(ang) * dist, math.sin(ang) * dist * 0.75,
                      rng.uniform(0.45, 0.7)))
    for dx, dy, rr in puffs:                       # outline pass
        E((cx + dx * r - rr * r, cy + dy * r - rr * r,
           cx + dx * r + rr * r, cy + dy * r + rr * r),
          fill, outline=outline, w=w)
    for dx, dy, rr in puffs:                       # clean fill pass
        E((cx + dx * r - rr * r + 3, cy + dy * r - rr * r + 3,
           cx + dx * r + rr * r - 3, cy + dy * r + rr * r - 3),
          fill, outline=None)
    # one inner curl so it reads as stuffing, not a snowball
    a0 = rng.uniform(0, 360)
    ARC((cx - r * 0.38, cy - r * 0.3, cx + r * 0.28, cy + r * 0.36),
        a0, a0 + 130, fill=FLUFF_SHADE, w=3)


def paw_print(cx, cy, r, fill=FLUFF):
    # darker warm outline so the planted trail reads on the teal rug
    E((cx - r * 0.55, cy - r * 0.1, cx + r * 0.55, cy + r * 0.75),
      fill, outline=(176, 146, 104), w=4)
    for dx, dy in ((-0.62, -0.42), (0, -0.62), (0.62, -0.42)):
        E((cx + dx * r - r * 0.3, cy + dy * r - r * 0.36,
           cx + dx * r + r * 0.3, cy + dy * r + r * 0.36),
          fill, outline=(176, 146, 104), w=4)


def font(size):
    return ImageFont.load_default(size=s(size))


def text(cx, cy, string, size, fill=INK, stroke=1):
    f = font(size)
    bb = d.textbbox((0, 0), string, font=f, stroke_width=s(stroke))
    d.text((s(cx) - (bb[2] - bb[0]) / 2 - bb[0],
            s(cy) - (bb[3] - bb[1]) / 2 - bb[1]),
           string, font=f, fill=fill, stroke_width=s(stroke),
           stroke_fill=fill)


# ------------------------------------------------------------------- room
for x in range(0, W, 128):                          # wallpaper stripes
    d.rectangle([s(x), 0, s(x + 64), s(706)], fill=WALL_STRIPE)
d.rectangle([0, s(690), s(W), s(712)], fill=(214, 164, 110))   # skirting
L([(0, 690), (W, 690)], fill=INK, w=5)
d.rectangle([0, s(712), s(W), s(H)], fill=FLOOR)
for y in (770, 845, 935):
    L([(0, y), (W, y)], fill=FLOOR_LINE, w=5)
for x, y in ((180, 712), (620, 712), (400, 770), (850, 770),
             (120, 845), (560, 845), (300, 935), (780, 935)):
    L([(x, y), (x - 26, y + 58)], fill=FLOOR_LINE, w=5)

# rug
E((72, 786, 952, 992), RUG, w=7)
E((112, 806, 912, 972), None, outline=RUG_RING, w=6)
E((170, 832, 854, 946), None, outline=RUG_RING, w=4)

# crooked portrait of the dearly departed cushion (left wall)
portrait = Image.new("RGBA", (s(230), s(190)), (0, 0, 0, 0))
pd = ImageDraw.Draw(portrait)
pd.rounded_rectangle([s(6), s(6), s(224), s(184)], radius=s(10),
                     fill=(120, 78, 40), outline=INK, width=s(6))
pd.rectangle([s(26), s(26), s(204), s(164)], fill=(250, 238, 210))
pd.rounded_rectangle([s(66), s(62), s(164), s(146)], radius=s(18),
                     fill=SOFA, outline=INK, width=s(5))
pd.ellipse([s(78), s(34), s(152), s(56)], outline=RUG_RING, width=s(6))
for bx, by in ((92, 88), (138, 88), (115, 118)):
    pd.ellipse([s(bx - 5), s(by - 5), s(bx + 5), s(by + 5)], fill=SOFA_DARK)
portrait = portrait.rotate(7, expand=True, resample=Image.BICUBIC)
img.paste(portrait, (s(52), s(58)), portrait)

# crooked clock (right wall)
clock = Image.new("RGBA", (s(170), s(170)), (0, 0, 0, 0))
cd = ImageDraw.Draw(clock)
cd.ellipse([s(8), s(8), s(162), s(162)], fill=(250, 238, 210),
           outline=INK, width=s(7))
for ang in range(0, 360, 30):
    x1 = 85 + 62 * math.sin(math.radians(ang))
    y1 = 85 - 62 * math.cos(math.radians(ang))
    x2 = 85 + 70 * math.sin(math.radians(ang))
    y2 = 85 - 70 * math.cos(math.radians(ang))
    cd.line([(s(x1), s(y1)), (s(x2), s(y2))], fill=INK, width=s(5))
cd.line([(s(85), s(85)), (s(85), s(38))], fill=INK, width=s(8))
cd.line([(s(85), s(85)), (s(122), s(102))], fill=INK, width=s(8))
cd.ellipse([s(78), s(78), s(92), s(92)], fill=SOFA, outline=INK, width=s(3))
clock = clock.rotate(-11, expand=True, resample=Image.BICUBIC)
img.paste(clock, (s(792), s(52)), clock)
d = ImageDraw.Draw(img, "RGBA")

# ------------------------------------------------------------------- sofa
R((96, 296, 928, 664), 64, SOFA, w=8)               # back
E((96, 268, 928, 372), SOFA_LIGHT, w=7)             # top roll
for bx in (250, 512, 774):                          # back cushions
    R((bx - 118, 348, bx + 118, 624), 42, SOFA_LIGHT, outline=SOFA_DARK, w=5)
for bx, by in ((205, 420), (295, 420), (205, 540), (295, 540),
               (729, 420), (819, 420), (729, 540), (819, 540)):
    E((bx - 7, by - 7, bx + 7, by + 7), SOFA_DARK, outline=None)

# centre cushion: exploded open, stuffing bursting around where the
# dog's head will sit -- a halo of guilt
hole = []
for i in range(28):
    ang = i / 28 * math.tau
    r = 205 if i % 2 == 0 else 138
    hole.append((512 + r * math.cos(ang), 468 + r * 0.92 * math.sin(ang)))
P(hole, HOLE, w=7)
for i in range(0, 28, 2):                           # torn fabric flaps
    ang = i / 28 * math.tau
    tip = (512 + 238 * math.cos(ang), 468 + 219 * math.sin(ang))
    a1 = ang - 0.16
    a2 = ang + 0.16
    P([(512 + 150 * math.cos(a1), 468 + 138 * math.sin(a1)), tip,
       (512 + 150 * math.cos(a2), 468 + 138 * math.sin(a2))],
      SOFA_DARK, w=5)
for i, ang in enumerate(range(0, 360, 30)):         # burst ring of fluff
    a = math.radians(ang)
    cloud(512 + 196 * math.cos(a), 468 + 180 * math.sin(a),
          52, seed=100 + i)
cloud(512, 300, 58, seed=7)                         # plume over the top
cloud(408, 322, 44, seed=8)
cloud(620, 318, 46, seed=9)

# left cushion tear + escaped spring
tear = [(196, 452), (238, 428), (262, 466), (306, 448), (300, 500),
        (330, 528), (282, 544), (258, 578), (224, 540), (186, 548),
        (206, 500)]
P(tear, HOLE, w=6)
cloud(252, 492, 46, seed=21)
cloud(206, 540, 34, seed=22)
spring = []
for i in range(41):
    t = i / 40
    spring.append((288 + 66 * t, 458 - 92 * t + 19 * math.sin(t * math.tau * 4)))
L(spring, fill=INK, w=13)
L(spring, fill=(190, 196, 212), w=7)

# right cushion tear + ejected squeaky duck
tear2 = [(724, 470), (766, 442), (796, 478), (838, 462), (828, 514),
         (856, 544), (806, 556), (784, 590), (752, 552), (714, 558),
         (734, 512)]
P(tear2, HOLE, w=6)
cloud(782, 508, 44, seed=31)
cloud(832, 552, 32, seed=32)
duck = (836, 330)                                   # mid-flight, alarmed
for dx in (-72, -56, -40):
    L([(duck[0] + dx, duck[1] + 30), (duck[0] + dx - 28, duck[1] + 48)],
      fill=INK, w=6)
E((duck[0] - 44, duck[1] - 8, duck[0] + 38, duck[1] + 46),
  (250, 204, 21), w=6)
ARC((duck[0] - 30, duck[1] + 2, duck[0] + 22, duck[1] + 42),
    20, 170, fill=(214, 164, 10), w=5)                    # wing
E((duck[0] + 8, duck[1] - 40, duck[0] + 58, duck[1] + 10),
  (250, 204, 21), w=6)
P([(duck[0] + 50, duck[1] - 26), (duck[0] + 86, duck[1] - 14),
   (duck[0] + 50, duck[1] - 1)], (240, 130, 40), w=5)
E((duck[0] + 26, duck[1] - 28, duck[0] + 40, duck[1] - 14),
  (255, 252, 244), w=4)                                   # wide eye
E((duck[0] + 31, duck[1] - 24, duck[0] + 39, duck[1] - 16), INK, outline=None)

# arms, seat, base, legs
R((150, 606, 874, 724), 36, SOFA, w=7)              # seat
R((150, 700, 874, 814), 30, SOFA_DARK, w=7)         # base front
for lx in (196, 796):
    R((lx, 806, lx + 34, 852), 8, (90, 58, 34), w=5)
for ax in (66, 788):                                # arms
    R((ax, 512, ax + 170, 812), 56, SOFA, w=8)
    E((ax - 4, 478, ax + 174, 566), SOFA_LIGHT, w=7)
cloud(150, 500, 40, seed=41)                        # fluff on the arms
cloud(874, 496, 42, seed=42)
cloud(268, 648, 40, seed=43)                        # fluff on the seat
cloud(756, 652, 38, seed=44)

# -------------------------------------------------------------------- dog
# tail sweeping out to the right, fluff stuck to the tip
thick([(664, 878), (742, 884), (800, 852)], GOLD_DARK, 40)
thick([(688, 894), (756, 898), (802, 872)], GOLD, 26)
cloud(806, 848, 26, seed=51)

# chest: proud, puffed, utterly innocent (lower half behind the sign)
chest = [(404, 548), (620, 548), (664, 700), (360, 700)]
P(chest, GOLD, w=8)
E((428, 566, 596, 720), CREAM, outline=None)        # cream bib

# haunches and hind paws
E((292, 742, 478, 942), GOLD, w=8)
E((546, 742, 732, 942), GOLD, w=8)
ARC((330, 790, 470, 930), 100, 210, fill=GOLD_DEEP, w=5)
ARC((554, 790, 694, 930), -30, 80, fill=GOLD_DEEP, w=5)
E((450, 812, 574, 918), CREAM, outline=None)        # belly between haunches
for i in range(4):                                  # belly feathering
    fx = 468 + i * 30
    L([(fx, 856), (fx + 8, 894)], fill=(226, 196, 140), w=5)
for px in (300, 580):
    E((px, 898, px + 146, 956), GOLD, w=7)
    for tx in (px + 48, px + 96):
        L([(tx, 912), (tx, 940)], fill=GOLD_DEEP, w=5)

# front legs reaching to the sign (paws drawn over it later)
thick([(420, 620), (382, 668)], GOLD, 58)
thick([(604, 620), (642, 668)], GOLD, 58)

# ears: long, wavy, darker gold -- one wearing a fluff earring
def ear(side):
    cx = 512 + side * 138
    outer = [(cx - side * 6, 348), (cx + side * 52, 400),
             (cx + side * 58, 500), (cx + side * 34, 596),
             (cx + side * 8, 622), (cx - side * 26, 588),
             (cx - side * 40, 480), (cx - side * 34, 392)]
    P(outer, GOLD_DARK, w=8)
    inner = [(cx + side * 6, 396), (cx + side * 34, 452),
             (cx + side * 30, 548), (cx + side * 4, 578),
             (cx - side * 16, 500), (cx - side * 12, 428)]
    P(inner, GOLD_DEEP, outline=None)
    for i in range(3):
        wy = 470 + i * 46
        ARC((cx - 34, wy, cx + 40, wy + 52), 15, 165,
            fill=(186, 116, 40), w=4)

ear(-1)
ear(1)
cloud(330, 566, 34, seed=61)                        # fluff earring, left ear

# neck ruff zigzag under the head
ruff = []
for i in range(13):
    ang = math.radians(18 + i * 12)
    r = 168 if i % 2 == 0 else 140
    ruff.append((512 + r * math.cos(ang), 452 + r * 0.94 * math.sin(ang)))
P(ruff, GOLD, w=7)

# head
E((360, 298, 664, 566), GOLD, w=8)
E((404, 318, 620, 440), (240, 184, 92), outline=None)   # forehead light
for sx in (-1, 1):                                  # cheek feathering
    for i in range(3):
        cy = 478 + i * 30
        L([(512 + sx * 138, cy), (512 + sx * 162, cy + 16)],
          fill=GOLD_DEEP, w=5)

# muzzle, held high; nose in the air
E((430, 436, 594, 562), CREAM, w=7)
E((468, 440, 556, 502), (58, 36, 28), w=6)          # nose
E((486, 452, 516, 470), (140, 104, 92), outline=None)
L([(512, 502), (512, 524)], w=6)
# rosy guilty cheeks -- charm + "caught" read at thumbnail size
E((398, 474, 452, 508), (244, 150, 120, 110), outline=None)
E((572, 474, 626, 508), (244, 150, 120, 110), outline=None)
# the smug little smile, drifting toward the cat: asymmetric + fang
ARC((448, 452, 578, 552), 8, 128, w=9)
ARC((552, 492, 606, 544), 295, 60, w=8)             # smirk hook
P([(540, 530), (560, 526), (550, 550)], (255, 252, 244), w=4)  # fang
cloud(592, 548, 24, seed=71)                        # tuft escaping the mouth
cloud(466, 598, 24, seed=72)                        # chin beard of fluff

# eyes: half-lidded, sliding sideways toward the cat; brows asymmetric
# (left raised in fake innocence, right lowered in sly calculation)
for ex, brow_dy in ((448, -14), (576, 6)):
    E((ex - 38, 380, ex + 38, 436), (255, 252, 244), w=6)
    E((ex + 6, 390, ex + 38, 426), (52, 32, 20), outline=None)
    E((ex + 22, 394, ex + 34, 406), (255, 255, 255), outline=None)
    P([(ex - 40, 378), (ex + 40, 378), (ex + 40, 396),
       (ex, 404), (ex - 40, 396)], GOLD, outline=None)   # heavy lid
    ARC((ex - 40, 374, ex + 40, 430), 180, 360, w=7)     # lid line
    ARC((ex - 36, 344 + brow_dy, ex + 36, 384 + brow_dy),
        195, 345, w=9)                                   # brow
# nervous sweat drops flinging off the wig -- guilt, instantly legible
for sx, sy, sr in ((322, 262, 15), (282, 308, 11)):
    drop = [(sx + sr * math.sin(a) * (0.35 + 0.65 * (1 - math.cos(a)) / 2),
             sy - sr * 1.6 * math.cos(a) + sr * 0.35)
            for a in (i / 20 * math.tau for i in range(20))]
    P(drop, (140, 212, 245), w=4)
    E((sx - sr * 0.5, sy + sr * 0.45, sx - sr * 0.12, sy + sr * 1.0),
      (225, 248, 255), outline=None)

# the judge's wig: stuffing arranged with great dignity
for i, wx in enumerate(range(396, 640, 42)):
    cloud(wx, 302 - 26 * math.sin((wx - 396) / 244 * math.pi),
          40, seed=80 + i)
cloud(372, 356, 36, seed=90)                        # side curls
cloud(652, 356, 36, seed=91)
cloud(366, 424, 30, seed=92)
cloud(658, 424, 30, seed=93)

# ------------------------------------------------------------- the sign
L([(438, 572), (376, 640)], fill=(120, 78, 40), w=6)     # strings
L([(586, 572), (648, 640)], fill=(120, 78, 40), w=6)
R((298, 626, 726, 830), 18, (160, 104, 56), w=8)         # board frame
R((318, 646, 706, 810), 12, SIGN, w=5)
text(512, 694, "THE CAT", 90, stroke=2)
text(462, 770, "DID IT", 90, stroke=2)
# big red arrow to the cat, white halo so it pops off the board
P([(588, 748), (646, 748), (646, 726), (700, 770), (646, 814),
   (646, 792), (588, 792)], (255, 252, 244), outline=None)
P([(594, 752), (644, 752), (644, 734), (692, 770), (644, 806),
   (644, 788), (594, 788)], (205, 42, 52), w=5)          # arrow to the cat
# incriminating fluff paw-print stamped on the board he "didn't" make
paw_print(512, 632, 22)
for px in (338, 618):                                    # paws on the board
    E((px, 606, px + 68, 662), GOLD, w=7)
    for tx in (px + 22, px + 45):
        L([(tx, 626), (tx, 650)], fill=GOLD_DEEP, w=5)

# ------------------------------------------------- the framed cat (right)
catx, caty = 876, 880
thick([(catx + 38, caty + 48), (catx + 84, caty + 44),
       (catx + 88, caty - 18)], CAT, 22)                 # tail
E((catx - 53, caty - 58, catx + 53, caty + 64), CAT, w=6)   # body
E((catx - 51, caty - 134, catx + 51, caty - 38), CAT, w=6)  # head
P([(catx - 46, caty - 118), (catx - 39, caty - 166),
   (catx - 9, caty - 132)], CAT, w=6)                    # ears
P([(catx + 46, caty - 118), (catx + 39, caty - 166),
   (catx + 9, caty - 132)], CAT, w=6)
P([(catx - 38, caty - 122), (catx - 34, caty - 150),
   (catx - 18, caty - 129)], (240, 170, 180), outline=None)
P([(catx + 38, caty - 122), (catx + 34, caty - 150),
   (catx + 18, caty - 129)], (240, 170, 180), outline=None)
# deadpan glare aimed back at the dog (pupils left, lids flat, brow up)
for ex in (-23, 23):
    E((catx + ex - 13, caty - 98, catx + ex + 13, caty - 72),
      (255, 252, 244), w=5)
    E((catx + ex - 12, caty - 94, catx + ex - 1, caty - 76),
      (52, 52, 60), outline=None)
    L([(catx + ex - 14, caty - 96), (catx + ex + 14, caty - 96)], w=7)
ARC((catx + 8, caty - 122, catx + 40, caty - 100), 200, 340, w=6)
P([(catx - 7, caty - 68), (catx + 7, caty - 68), (catx, caty - 59)],
  (240, 140, 150), w=3)                                  # nose
L([(catx - 14, caty - 48), (catx + 14, caty - 48)], w=6)  # flat mouth
for wy in (-66, -55):                                    # whiskers
    L([(catx - 34, caty + wy), (catx - 70, caty + wy - 5)], w=3)
    L([(catx + 34, caty + wy), (catx + 70, caty + wy - 5)], w=3)
for px in (-34, 9):                                      # front paws
    E((catx + px, caty + 44, catx + px + 29, caty + 68), CAT_DARK, w=5)
E((catx - 44, caty - 208, catx + 44, caty - 180), None,
  outline=(255, 220, 120, 120), w=14)                    # halo glow
E((catx - 40, caty - 204, catx + 40, caty - 182), None,
  outline=(250, 204, 21), w=8)                           # halo
cloud(catx + 34, caty - 146, 22, seed=95)                # one planted tuft

# ------------------------------------------- evidence & the planted trail
for i, (px, py) in enumerate(((668, 872), (722, 902), (774, 876),
                              (818, 906))):
    paw_print(px, py, 30 - i * 2)
paw_print(238, 896, 30)
paw_print(300, 928, 26)


def marker(cx, cy, num):
    P([(cx - 30, cy + 26), (cx + 30, cy + 26), (cx, cy - 34)],
      MARKER, w=6)
    P([(cx, cy - 34), (cx + 30, cy + 26), (cx + 44, cy + 26),
       (cx + 14, cy - 34)], (214, 164, 10), w=6)
    text(cx - 2, cy + 8, str(num), 40, stroke=2)


marker(168, 906, 1)
marker(742, 952, 2)
marker(796, 812, 3)

# fluff piles on the floor and tufts still falling
cloud(196, 852, 38, seed=111)
cloud(700, 822, 32, seed=112)
cloud(452, 962, 36, seed=113)
cloud(120, 742, 30, seed=114)
rng = random.Random(2026)
for i in range(16):
    fx = rng.uniform(70, 954)
    fy = rng.uniform(60, 560)
    if 330 < fx < 694 and 240 < fy < 620:
        continue                                    # keep the dog clear
    r = rng.uniform(14, 30)
    for tx in (-10, 0, 10):
        L([(fx + tx, fy - r - 16), (fx + tx, fy - r - 4)],
          fill=(196, 150, 104), w=4)
    cloud(fx, fy, r, seed=200 + i)

# soft vignette: corners fall off, dog + sign hold the eye in a pair
_vig = Image.new("L", (256, 256), 72)
_vd = ImageDraw.Draw(_vig)
for _i in range(128, 0, -1):
    _a = int(72 * (1 - _i / 128) ** 2)
    _vd.ellipse([128 - _i * 1.45, 118 - _i * 1.45,
                 128 + _i * 1.45, 118 + _i * 1.45], fill=72 - _a)
img.paste(Image.new("RGB", img.size, (46, 24, 14)),
          (0, 0), _vig.resize(img.size, Image.BICUBIC))

# ------------------------------------------------------------------ output
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
final = img.resize((W, H), Image.LANCZOS)
final.save(os.path.join(out_dir, "entry.png"), optimize=True)
print("wrote", os.path.join(out_dir, "entry.png"))
