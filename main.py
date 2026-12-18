#!/usr/bin/env python3
"""Sofa Fluff Denial - a flat editorial-cartoon poster drawn with Pillow.

A golden retriever sits statue-proud in front of a teal sofa whose right
cushion has exploded. Fluff is everywhere - a wig on his head, a bit at
his mouth, clouds in the air, drifts on the rug - while he wears a
tilted halo and the most innocent side-eye he can manage.

Drawn at 2x in a 1024 coordinate space, then downscaled to 1024x1024.
Writes /output/entry.png (creating /output if needed) and, when run
locally, entry-preview.png beside this file.
"""

import math
import os
import random

from PIL import Image, ImageDraw

S = 2            # supersample factor
W = 1024         # design space

# ---- palette -------------------------------------------------------------
INK = (74, 44, 26)          # warm brown outline
WALL = (250, 231, 199)      # cream wall
WALL_SHADE = (243, 214, 172)
FLOOR = (176, 106, 66)      # terracotta floorboards
FLOOR_LINE = (150, 86, 52)
RUG = (214, 84, 70)         # coral rug (the accent)
RUG_RING = (240, 178, 120)
SOFA = (38, 128, 128)       # teal sofa
SOFA_DARK = (28, 102, 104)
SOFA_LIGHT = (66, 156, 150)
PILLOW = (242, 183, 64)     # mustard pillow
GOLD = (232, 164, 76)       # retriever coat
GOLD_DARK = (201, 130, 52)
GOLD_DEEP = (171, 104, 38)
CREAM = (252, 236, 205)     # muzzle / chest
FLUFF = (255, 252, 246)
FLUFF_SHADE = (226, 222, 214)
FLUFF_LINE = (196, 190, 182)
RED = (196, 48, 49)         # collar
TAG = (250, 205, 84)
NOSE = (56, 36, 30)
WHITE = (255, 255, 255)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(points):
    return [(sc(x), sc(y)) for x, y in points]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, W * S), WALL)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, x0, y0, x1, y1, fill, outline=None, width=0):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=sc(width) if width else 1)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=None, width=0):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r),
                                 fill=fill, outline=outline,
                                 width=sc(width) if width else 1)

    def poly(self, points, fill, outline=None, width=0, joint="curve"):
        self.d.polygon(pts(points), fill=fill)
        if outline and width:
            self.d.line(pts(points + [points[0]]), fill=outline,
                        width=sc(width), joint=joint)

    def line(self, points, fill, width=5, joint="curve"):
        self.d.line(pts(points), fill=fill, width=sc(width), joint=joint)
        # round caps
        for x, y in (points[0], points[-1]):
            r = width / 2
            self.ellipse(x - r, y - r, x + r, y + r, fill)

    def arc(self, x0, y0, x1, y1, start, end, fill, width=5):
        self.d.arc(box(x0, y0, x1, y1), start, end, fill=fill,
                   width=sc(width))

    def pieslice(self, x0, y0, x1, y1, start, end, fill, outline=None,
                 width=0):
        self.d.pieslice(box(x0, y0, x1, y1), start, end, fill=fill,
                        outline=outline, width=sc(width) if width else 1)

    def rotated_ellipse(self, cx, cy, w, h, angle, fill, outline=None,
                        width=0):
        layer = Image.new("RGBA", (sc(w + 40), sc(h + 40)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse([sc(20), sc(20), sc(20 + w), sc(20 + h)], fill=fill,
                   outline=outline, width=sc(width) if width else 1)
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.img.paste(layer, (int(sc(cx) - layer.width / 2),
                               int(sc(cy) - layer.height / 2)), layer)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rotated_rrect(self, cx, cy, w, h, r, angle, fill, outline=None,
                      width=0):
        layer = Image.new("RGBA", (sc(w + 40), sc(h + 40)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle(box(20, 20, 20 + w, 20 + h), radius=sc(r),
                             fill=fill, outline=outline,
                             width=sc(width) if width else 1)
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.img.paste(layer, (int(sc(cx) - layer.width / 2),
                               int(sc(cy) - layer.height / 2)), layer)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def fluff(self, cx, cy, r, seed=0, squash=0.82):
        """A cottony cloud: one scalloped blob, not soap bubbles.

        The outline is a closed curve whose radius swells and dips
        around the rim, so it reads as a single tuft of stuffing.
        """
        rng = random.Random(seed)
        bumps = [rng.uniform(0.78, 1.12) for _ in range(9)]
        points = []
        steps = 72
        for i in range(steps):
            a = 2 * math.pi * i / steps
            # interpolate between neighbouring bump radii
            pos = i / steps * len(bumps)
            lo = int(pos) % len(bumps)
            hi = (lo + 1) % len(bumps)
            frac = pos - int(pos)
            smooth = frac * frac * (3 - 2 * frac)
            rad = r * (bumps[lo] * (1 - smooth) + bumps[hi] * smooth)
            points.append((cx + rad * math.cos(a),
                           cy + rad * squash * math.sin(a)))
        self.poly(points, FLUFF, outline=FLUFF_LINE, width=4)
        # one or two faint fibre strokes near the rim - kept high and
        # off-centre so they never pair up into a "smiling face"
        shade = (238, 233, 226)
        if r >= 34:
            self.arc(cx - r * 0.62, cy - r * 0.55, cx - r * 0.05,
                     cy + r * 0.05, 200, 320, shade, width=5)
        if r >= 52:
            self.arc(cx + r * 0.18, cy - r * 0.5, cx + r * 0.72,
                     cy + r * 0.02, 215, 330, shade, width=5)


def draw_room(c):
    # wall + wainscot line
    c.d.rectangle(box(0, 0, W, 760), fill=WALL)
    c.d.rectangle(box(0, 700, W, 760), fill=WALL_SHADE)
    # floor
    c.d.rectangle(box(0, 760, W, W), fill=FLOOR)
    for y in (812, 872, 938):
        c.line([(0, y), (W, y)], FLOOR_LINE, width=4)
    for x, y0, y1 in ((180, 760, 812), (560, 760, 812), (900, 760, 812),
                      (340, 812, 872), (730, 812, 872),
                      (120, 872, 938), (500, 872, 938), (860, 872, 938),
                      (300, 938, 1024), (680, 938, 1024)):
        c.line([(x, y0), (x - 14, y1)], FLOOR_LINE, width=4)
    # crooked picture frame, knocked askew by the "accident"
    c.rotated_ellipse(150, 150, 4, 4, 0, WALL)  # no-op keeps layer warm
    frame = Image.new("RGBA", (sc(240), sc(300)), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle(box(10, 10, 230, 290), radius=sc(10),
                         fill=(146, 92, 52), outline=INK, width=sc(6))
    fd.rectangle(box(34, 34, 206, 266), fill=(196, 226, 232))
    fd.ellipse(box(140, 52, 190, 102), fill=PILLOW)          # sun
    fd.polygon(pts([(34, 266), (110, 150), (160, 266)]),
               fill=(110, 168, 120))                          # hills
    fd.polygon(pts([(110, 266), (170, 180), (206, 266)]),
               fill=(88, 146, 102))
    frame = frame.rotate(9, expand=True, resample=Image.BICUBIC)
    c.img.paste(frame, (int(sc(150) - frame.width / 2),
                        int(sc(168) - frame.height / 2)), frame)
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # wall clock, hands at "just now"
    c.ellipse(822, 74, 946, 198, WHITE, outline=INK, width=7)
    c.line([(884, 136), (884, 98)], INK, width=7)
    c.line([(884, 136), (914, 150)], INK, width=7)
    c.ellipse(876, 128, 892, 144, RED)
    # rug
    c.ellipse(96, 782, 928, 1006, RUG, outline=INK, width=6)
    c.ellipse(150, 806, 874, 982, None, outline=RUG_RING, width=7)
    c.ellipse(212, 832, 812, 958, None, outline=RUG_RING, width=5)


def draw_sofa(c):
    # legs
    for x in (168, 818):
        c.rrect(x, 726, x + 34, 792, 8, (110, 66, 38), outline=INK, width=5)
    # backrest
    c.rrect(118, 372, 906, 648, 56, SOFA, outline=INK, width=7)
    c.rrect(150, 402, 874, 620, 44, SOFA_LIGHT)
    # back cushions seam
    c.line([(512, 410), (512, 612)], SOFA_DARK, width=6)
    # arms
    c.rrect(84, 512, 238, 748, 52, SOFA, outline=INK, width=7)
    c.rrect(786, 512, 940, 748, 52, SOFA, outline=INK, width=7)
    c.rrect(102, 520, 220, 584, 30, SOFA_LIGHT, outline=INK, width=6)
    c.rrect(804, 520, 922, 584, 30, SOFA_LIGHT, outline=INK, width=6)
    # base
    c.rrect(150, 628, 874, 756, 30, SOFA_DARK, outline=INK, width=7)
    # left seat cushion: intact, smug
    c.rrect(226, 596, 506, 690, 34, SOFA_LIGHT, outline=INK, width=6)
    c.ellipse(352, 632, 380, 660, SOFA_DARK)
    # right seat cushion: EXPLODED. Torn shell with jagged mouth.
    c.rrect(518, 596, 798, 690, 34, SOFA_LIGHT, outline=INK, width=6)
    # burst lines behind the tear
    for ang in (-70, -45, -20, 5, 30, 55):
        rad = math.radians(ang)
        x0, y0 = 660 + 118 * math.cos(rad), 600 + 96 * math.sin(rad)
        x1, y1 = 660 + 168 * math.cos(rad), 600 + 140 * math.sin(rad)
        c.line([(x0, y0), (x1, y1)], (232, 150, 60), width=9)
    # jagged tear (dark cavity, then fluff erupting)
    tear = [(566, 636), (606, 600), (640, 630), (676, 594), (706, 628),
            (744, 602), (762, 642), (728, 664), (694, 640), (656, 670),
            (622, 642), (588, 666)]
    c.poly(tear, (24, 70, 72), outline=INK, width=6)
    c.fluff(664, 592, 100, seed=11)
    c.fluff(596, 632, 56, seed=12)
    c.fluff(736, 630, 60, seed=13)
    # wide ripped fabric flaps still attached to the cushion shell,
    # peeling back around the erupting fluff
    c.poly([(592, 636), (548, 584), (574, 566), (606, 600), (622, 570),
            (640, 624)], SOFA, outline=INK, width=6)
    # torn flap hanging down the cushion's front face, jagged hem
    c.poly([(712, 644), (792, 636), (776, 688), (754, 666), (742, 722),
            (724, 682), (706, 700)], SOFA, outline=INK, width=6)
    c.line([(738, 656), (744, 696)], SOFA_DARK, width=5)
    # torn fabric flap hanging off the cushion front
    flap = [(612, 676), (668, 668), (656, 730), (626, 712), (606, 736)]
    c.poly(flap, SOFA, outline=INK, width=6)
    c.line([(618, 684), (640, 716)], SOFA_DARK, width=4)
    # intact mustard pillow, left (square, buttoned, clearly a cushion)
    c.rotated_rrect(298, 522, 158, 148, 34, -12, PILLOW, outline=INK,
                    width=6)
    c.ellipse(286, 510, 310, 534, (214, 150, 40), outline=INK, width=4)
    # a torn-off chunk of teal cushion fabric abandoned on the rug
    c.poly([(128, 848), (196, 824), (228, 856), (196, 884), (210, 906),
            (146, 902), (120, 876)], SOFA, outline=INK, width=6)
    c.line([(146, 856), (196, 880)], SOFA_DARK, width=5)
    c.fluff(178, 852, 40, seed=14)


def draw_dog(c):
    cx = 512
    # feathered tail curled around his right side on the rug, outlined
    # so it reads as a tail and not a plank; fluff stuck to the tip
    tail = [(620, 730), (696, 796), (790, 836), (866, 830), (902, 786),
            (910, 728), (866, 720), (840, 772), (772, 786), (696, 748),
            (640, 698)]
    c.poly(tail, GOLD, outline=INK, width=7)
    for x, y in ((712, 788), (784, 800), (848, 780)):
        c.arc(x - 38, y - 24, x + 38, y + 28, 15, 165, GOLD_DEEP, width=5)
    c.line([(662, 738), (748, 780), (838, 776), (878, 742)],
           (242, 188, 102), width=12)
    # haunches (sitting)
    c.ellipse(318, 640, 512, 892, GOLD_DARK, outline=INK, width=7)
    c.ellipse(512, 640, 706, 892, GOLD_DARK, outline=INK, width=7)
    # hind paws peeking out at the sides, set wider and higher than
    # the front paws so the four do not merge into one row of ovals
    c.ellipse(272, 812, 404, 878, GOLD, outline=INK, width=7)
    c.ellipse(620, 812, 752, 878, GOLD, outline=INK, width=7)
    for x in (314, 348):
        c.line([(x, 838), (x, 866)], GOLD_DEEP, width=5)
    for x in (676, 710):
        c.line([(x, 838), (x, 866)], GOLD_DEEP, width=5)
    # torso: proud, chest out - a tapered bell shape
    torso = []
    for t in range(0, 41):
        a = math.pi * t / 40          # 0..pi down the right side
        x = cx + 138 * math.sin(a) ** 0.8
        y = 452 + 420 * (t / 40)
        torso.append((x, y))
    for t in range(40, -1, -1):
        a = math.pi * t / 40
        x = cx - 138 * math.sin(a) ** 0.8
        y = 452 + 420 * (t / 40)
        torso.append((x, y))
    c.poly(torso, GOLD, outline=INK, width=7)
    # cream chest bib
    c.ellipse(438, 486, 586, 812, CREAM)
    c.poly([(462, 780), (512, 848), (562, 780), (548, 720), (476, 720)],
           CREAM)
    for i, y in enumerate((560, 620, 680)):
        c.arc(472, y, 552, y + 52, 25, 155, (238, 214, 170), width=6)
    # front legs: statue-straight, planted together
    for x0 in (424, 528):
        c.rrect(x0, 656, x0 + 72, 884, 32, GOLD, outline=INK, width=7)
        c.ellipse(x0 - 8, 848, x0 + 80, 910, GOLD, outline=INK, width=7)
        for dx in (24, 48):
            c.line([(x0 + dx, 876), (x0 + dx, 902)], GOLD_DEEP, width=5)
    # ears: retriever ears - broad, feathered, only a shade deeper
    # than the coat (long dark ears would read as a hound)
    c.rotated_ellipse(388, 362, 128, 222, -13, GOLD_DARK,
                      outline=INK, width=7)
    c.rotated_ellipse(636, 362, 128, 222, 13, GOLD_DARK,
                      outline=INK, width=7)
    c.rotated_ellipse(396, 378, 70, 162, -13, GOLD)
    c.rotated_ellipse(628, 378, 70, 162, 13, GOLD)
    # feathering strokes at the ear tips
    for x, y in ((362, 452), (388, 466), (636, 466), (662, 452)):
        c.arc(x - 24, y - 16, x + 24, y + 22, 20, 160, GOLD_DEEP, width=5)
    # head, held high
    c.ellipse(376, 212, 648, 500, GOLD, outline=INK, width=7)
    # forehead shine
    c.ellipse(448, 238, 576, 318, (242, 188, 102))
    # muzzle
    c.ellipse(438, 376, 586, 506, CREAM, outline=INK, width=6)
    # nose
    c.poly([(478, 392), (546, 392), (534, 436), (512, 448), (490, 436)],
           NOSE, outline=INK, width=5)
    c.ellipse(492, 398, 520, 414, (120, 96, 88))
    # proud little closed-mouth smile, slightly smug to one side
    c.line([(512, 448), (512, 464)], INK, width=6)
    c.arc(462, 428, 516, 492, 20, 105, INK, width=7)
    c.arc(508, 428, 568, 496, 55, 150, INK, width=7)
    # whisker dots
    for x, y in ((468, 438), (482, 452), (556, 438), (542, 452)):
        c.ellipse(x - 4, y - 4, x + 4, y + 4, (190, 150, 110))
    # eyes: huge, glossy, side-eyeing AWAY from the wreck (to his left)
    for ex in (452, 572):
        c.ellipse(ex - 34, 306, ex + 34, 386, WHITE, outline=INK, width=6)
        # pupil pushed hard to his left, away from the wreck: side-eye
        c.ellipse(ex - 33, 320, ex - 3, 374, (52, 34, 26))
        c.ellipse(ex - 27, 328, ex - 13, 344, WHITE)          # highlight
        c.ellipse(ex - 15, 354, ex - 6, 363, WHITE)
        # heavy innocent upper lid
        c.arc(ex - 36, 300, ex + 36, 372, 180, 360, INK, width=9)
    # raised brows, low enough to stay visible under the fluff wig
    c.arc(410, 268, 496, 330, 200, 340, GOLD_DEEP, width=12)
    c.arc(528, 268, 614, 330, 200, 340, GOLD_DEEP, width=12)
    # blush of pure innocence
    c.ellipse(398, 396, 452, 432, (244, 168, 128))
    c.ellipse(572, 396, 626, 432, (244, 168, 128))
    # collar + tag
    c.arc(420, 452, 604, 580, 15, 165, RED, width=30)
    c.arc(420, 452, 604, 580, 15, 165, INK, width=4)
    c.ellipse(488, 528, 536, 580, TAG, outline=INK, width=6)
    c.ellipse(505, 538, 519, 552, (214, 164, 52), outline=INK, width=4)


def draw_fluff_storm(c):
    # airborne clouds, drifting like snow after the blast
    air = [(196, 300, 54, 21), (300, 196, 44, 22), (724, 210, 58, 23),
           (848, 330, 50, 24), (140, 470, 46, 25), (896, 486, 44, 26),
           (660, 128, 40, 27), (392, 116, 38, 28), (788, 430, 40, 29),
           (238, 610, 42, 30)]
    for x, y, r, seed in air:
        c.fluff(x, y, r, seed=seed)
    # small puffs
    for x, y, r, seed in ((520, 92, 26, 31), (96, 640, 30, 32),
                          (930, 640, 30, 33), (470, 168, 24, 34),
                          (852, 140, 26, 35), (170, 140, 24, 36)):
        c.fluff(x, y, r, seed=seed)
    # drifts piled on the rug and floor
    floor = [(196, 884, 84, 41), (826, 940, 78, 42), (150, 966, 66, 43),
             (690, 902, 58, 44), (330, 944, 62, 45), (512, 962, 70, 46),
             (910, 812, 52, 47), (108, 800, 50, 48)]
    for x, y, r, seed in floor:
        c.fluff(x, y, r, seed=seed, squash=0.6)


def draw_evidence(c):
    # the fluff WIG on his head - the smoking gun
    c.fluff(512, 198, 108, seed=51, squash=0.66)
    c.fluff(428, 240, 46, seed=52)
    c.fluff(598, 236, 48, seed=53)
    # a guilty tuft at the corner of his mouth
    c.fluff(572, 472, 30, seed=54)
    # one puff balanced on his nose
    c.fluff(512, 384, 24, seed=55)
    # fluff on a front paw and on the tail tip
    c.fluff(462, 862, 34, seed=56, squash=0.65)
    c.fluff(884, 730, 42, seed=57)
    # tilted halo of total innocence, floating above the wig
    halo = Image.new("RGBA", (sc(280), sc(120)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse(box(24, 30, 256, 92), outline=(250, 196, 64, 255),
               width=sc(17))
    hd.ellipse(box(24, 30, 256, 92), outline=(214, 150, 36, 255),
               width=sc(4))
    halo = halo.rotate(-11, expand=True, resample=Image.BICUBIC)
    c.img.paste(halo, (int(sc(512) - halo.width / 2),
                       int(sc(96) - halo.height / 2)), halo)
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # sparkle glints around the halo
    for x, y, r in ((368, 84, 20), (664, 66, 16), (622, 140, 13)):
        c.poly([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y),
                (x + r * 0.28, y + r * 0.28), (x, y + r),
                (x - r * 0.28, y + r * 0.28), (x - r, y),
                (x - r * 0.28, y - r * 0.28)], (250, 205, 84))


def main():
    c = Canvas()
    draw_room(c)
    draw_sofa(c)
    draw_fluff_storm(c)      # airborne + floor fluff behind the star
    # soft contact shadow grounding the star on the rug
    c.ellipse(292, 848, 732, 936, (120, 44, 36, 90))
    draw_dog(c)
    # small bits still flying off the wreck, with motion streaks
    for x, y, dx, dy in ((806, 520, 34, -22), (850, 586, 38, -8),
                         (776, 452, 26, -30)):
        c.line([(x - dx, y - dy), (x - dx * 0.35, y - dy * 0.35)],
               (232, 150, 60), width=7)
        c.fluff(x, y, 26, seed=x)
    # a few foreground drifts overlapping his paws
    c.fluff(300, 918, 58, seed=61, squash=0.6)
    c.fluff(724, 922, 60, seed=62, squash=0.6)
    c.fluff(512, 946, 54, seed=63, squash=0.55)
    draw_evidence(c)

    img = c.img.resize((W, W), Image.LANCZOS)
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        os.makedirs("/output", exist_ok=True)
        img.save("/output/entry.png", optimize=True)
    except OSError:
        pass
    try:
        img.save(os.path.join(here, "entry-preview.png"), optimize=True)
    except OSError:
        pass


if __name__ == "__main__":
    main()
