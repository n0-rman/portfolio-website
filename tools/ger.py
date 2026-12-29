#!/usr/bin/env python3
"""Paints Grandma's Aaruul in the manner of the wallpaper (tools/paint.py): desktop/art/game/*.webp.

    python tools/ger.py               all of it
    python tools/ger.py goat bowls    only these

The room is 1170 wide and 630 high; desktop.css puts the goat and the old couple into it.
"""
import math, random, sys

from camp import BLUE, HAIR, SKIN, WOOD, bent, cos, limb, sin
from paint import (BROWN, CREAM, DEEP, FLAME, LEAF, OCHRE, PINE, RUST, SKY, SLATE,
                   blade, curve, fade, grain, ink, inside, mound, paint, parts, peak, put, shape, spiral, spot)

box = lambda x, y, w, h: f"M{x} {y}H{x + w}V{y + h}H{x}Z"


def ring(x, y, a, b, n=16):
    return curve([(x + a * cos(i / n), y + b * sin(i / n)) for i in range(n)], True)


def hammers(x, y, long, size, colour, wide=3):
    """Alkhan khee, the hammer pattern, along a line."""
    one = lambda x: f"M{x} {y + size}V{y}H{x + size * 1.5}V{y + size * .66}H{x + size * .75}V{y + size * .36}M{x + size * 1.5} {y + size}H{x + size * 2.2}"
    return ink("".join(one(x + i * size * 2.2) for i in range(int(long / size / 2.2))), colour, wide)


def horns(x, y, size, colour, wide=4):
    """Ever ugalz: two ram's horns back to back over a drop."""
    return (ink(curve(spiral(x - size * .55, y, size * .5, 1.2, 0, 1)), colour, wide) + ink(curve(spiral(x + size * .55, y, size * .5, 1.2, math.pi, -1)), colour, wide)
            + ink(f"M{x} {y + size * .1}V{y + size * .7}", colour, wide) + f'<path d="M{x} {y - size * .85}l{size * .2} {size * .32}l{-size * .2} {size * .32}l{-size * .2} {-size * .32}z" fill="{colour}"/>')


# ---------- the room ----------
def outside():
    """What one sees through the open door."""
    return (f'<path d="{box(190, 190, 140, 220)}" fill="#8dbcbb"/>' + grain(box(190, 190, 140, 220), fade(DEEP, 0, 180, 0, 320, .6)) + peak(232, 352, 120, 118, "violet", 7, .26) + peak(300, 352, 90, 74, "crimson", 3)
            + mound([(180, 356), (225, 338), (275, 334), (340, 350)], 420, 3, wide=4))


def fiddle():
    """Morin khuur: a trapezoid body, two strings and a horse's head."""
    body = parts([(-30, -66), (30, -66)], [(30, -66), (42, 0)], [(42, 0), (0, 5), (-42, 0)], [(-42, 0), (-30, -66)])
    head = curve([(-5, -166), (-9, -184), (-3, -198), (8, -200), (22, -186), (30, -178), (25, -171), (12, -174), (7, -164)], True)
    return (shape("M-9-60L-7-168H7L9-60Z", "#7a3a20", HAIR, wide=4.4) + ink("M-17-152L17-146M-17-140L17-134", BROWN, 5.4) + shape(head, "#5b8f5a", PINE, fade(PINE, 0, -164, 10, -190, .6), wide=3.2) + ink("M5-199L7-209L12-199", PINE, 3.4) + f'<circle cx="13" cy="-187" r="2.2" fill="{HAIR}"/>' + ink(curve([(-6, -196), (-11, -182), (-7, -168)]), HAIR, 5)
            + shape(body, "#c9652c", BROWN, fade(RUST, 40, 0, -10, -50, .9), wide=4) + inside(body, ink("M-32-58H32M-40-7H40", OCHRE, 4), horns(0, -40, 17, OCHRE, 3)) + ink("M-3-164L-4-16M3-164L4-16", CREAM, 1.8) + ink("M-14-19H14", BROWN, 5))


def chest(x, y, w, h):
    d = box(x, y, w, h)
    field = box(x + 12, y + 16, w - 24, h - 28)
    return (shape(d, "#cf5a2c", BROWN, fade(RUST, 0, y + h, 0, y + 10, .9), wide=4.4) + shape(field, "#e07c34", OCHRE, fade(RUST, x + w, y + h, x + w * .4, y + 20, .7), wide=3) + inside(field, horns(x + w / 2, y + h * .5, h * .26, "#f6d079", 4.4),
            *(ink(curve(spiral(x + w / 2 + way * w * .33, y + h * .54, h * .15, 1.2, 0 if way < 0 else math.pi, -way)), SKY, 4.4) for way in (-1, 1))) + ink(f"M{x + 10} {y + h}v10M{x + w - 10} {y + h}v10", BROWN, 9))


def bag():
    """The sack of aaruul at the door, rolled open."""
    r = random.Random(5)
    d = parts([(-74, -128), (-92, -92), (-96, -40), (-78, -4)], [(-78, -4), (0, 6), (80, -4)], [(80, -4), (98, -42), (92, -94), (74, -128)], [(74, -128), (0, -120), (-74, -128)])
    heap = "".join(put(x, y, piece(shape_, flavour, pattern), .36, turn) for x, y, shape_, flavour, pattern, turn in (
        (-40, -146, 0, 1, 3, -14), (38, -150, 0, 2, 4, 16), (0, -160, 1, 0, 2, -5), (-26, -134, 2, 2, 1, 10), (26, -134, 0, 0, 3, -8)))
    roll = curve([(-84, -126), (-60, -140), (0, -128), (60, -140), (84, -126), (76, -112), (0, -104), (-76, -112)], True)
    folds = "".join(f'<path d="{blade((x, -104), (x * 1.16 + r.uniform(-4, 4), -104 + r.uniform(44, 84)), 7)}" fill="#a07b48" opacity=".7"/>' for x in (-62, -34, 30, 60))
    return (f'<path d="{ring(0, -128, 72, 15)}" fill="{BROWN}"/>' + heap + shape(d, "#dcc08a", BROWN, fade("#93683a", 90, 0, 10, -60, .95), fade("#93683a", 0, 10, 0, -40, .7), wide=5) + folds
            + shape(roll, "#ecd6a6", BROWN, fade("#a07b48", 0, -104, 0, -132, .8), wide=4.4) + horns(0, -50, 32, RUST, 5.4))


def airag_skin():
    """Khokhuur, the leather bag for mare's milk, with its paddle."""
    d = curve([(-24, -96), (24, -96), (34, -60), (46, -18), (26, 4), (-26, 4), (-46, -18), (-34, -60)], True)
    return (ink("M-22-100L-34-146M22-100L30-146", HAIR, 4) + ink("M6-92L14-176", BROWN, 11) + ink("M6-92L14-176", OCHRE, 5.4) + shape(d, "#8a4a26", HAIR, fade("#4a2413", 44, 4, 0, -50, .9), wide=4.4)
            + horns(0, -34, 20, "#e2ae5e", 3.6) + ink("M-26-94Q0-86 26-94", "#e2ae5e", 4))


def room():
    eave, floor = 214, 404
    r = random.Random(2)
    out = [f'<path d="M-20-20H1190V{eave}H-20Z" fill="#ead9b0"/>', grain(f"M-20-20H1190V{eave}H-20Z", fade("#a5743c", 0, eave, 0, 60, .8))]
    # roof poles run up to the crown; every one is painted
    ends = [(585 + way * (640 - k * 8), 176 - k * 46) for k in range(6) for way in (-1, 1)] + [(585 + k * 62, eave) for k in range(-9, 10)]
    for i, (x, y) in enumerate(ends):                       # the first ones pass over our heads
        a, b = (585 + (x - 585) * .17, 34 + (y - 34) * .08), (x, y)
        out.append(ink(f"M{a[0]:.0f} {a[1]:.0f}L{b[0]} {b[1]}", BROWN, 14) + ink(f"M{a[0]:.0f} {a[1]:.0f}L{b[0]} {b[1]}", FLAME if i % 2 else "#c9552b", 8))
        for k, tone in ((.8, OCHRE), (.86, SKY), (.92, OCHRE)):
            x1, y1, x2, y2 = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[0] + (b[0] - a[0]) * (k + .03), a[1] + (b[1] - a[1]) * (k + .03))
            out.append(ink(f"M{x1:.0f} {y1:.0f}L{x2:.0f} {y2:.0f}", tone, 8))
    crown = ring(585, 26, 168, 40)
    out += [shape(crown, OCHRE, BROWN, fade(RUST, 585, 66, 585, 10, .8), wide=5), shape(ring(585, 20, 126, 25), "#8dbcbb", BROWN, wide=4.4), ink("M459 20H711M585-6V45M500 2L670 39M670 2L500 39", BROWN, 9), ink("M459 20H711M585-6V45M500 2L670 39M670 2L500 39", FLAME, 4)]
    # she is a Buryat: her home has walls of logs, as the bulgaahan has, with a cloth along their upper edge
    wall = box(-20, eave, 1210, floor - eave)
    out.append(f'<path d="{wall}" fill="#c98a4a"/>')
    for k in range(8):
        y = eave + 6 + k * 24
        log = box(-20, y, 1210, 24)
        out += [grain(log, fade("#7a4420", 0, y + 24, 0, y + 6, .9)), ink(f"M-20 {y}H1190", BROWN, 4), ink("".join(f"M{x:.0f} {y + r.uniform(8, 17):.0f}h{r.uniform(20, 70):.0f}" for x in (r.uniform(0, 1150) for _ in range(9))), "#8a5426", 2.2)]
    hem = parts([(-20, eave - 12), (1190, eave - 12)], [(1190, eave - 12), (1190, eave + 18)], [(1190 - i * 55, eave + (18 if i % 2 else 26)) for i in range(23)], [(-20, eave + 18), (-20, eave - 12)])
    out += [shape(hem, SKY, "#143b5c", fade("#174a70", 0, eave + 28, 0, eave - 8, .8), wide=4), hammers(-16, eave - 5, 1200, 13, CREAM, 2.8)]
    # floor
    ground = box(-20, floor, 1210, 250)
    out += [f'<path d="{ground}" fill="#c98f4c"/>', grain(ground, fade(RUST, 0, floor - 10, 0, floor + 120, .8)), ink("".join(f"M-20 {y}H1190" for y in (floor + 34, floor + 80, floor + 138, floor + 206)), BROWN, 2.6, 'opacity=".55"'),
            ink("".join(f"M{r.uniform(0, 1170):.0f} {y}v{h}" for y, h in ((floor, 34), (floor + 34, 46), (floor + 80, 58), (floor + 138, 68)) for _ in range(6)), BROWN, 2.6, 'opacity=".55"'), ink(f"M-20 {floor}H1190", BROWN, 5)]
    # the open door
    out += [inside(box(196, 196, 126, 210), outside()), ink("M196 410V196H322V410", BROWN, 21), ink("M196 410V196H322V410", FLAME, 12), ink("M196 380V340M322 380V340M196 270V230M322 270V230", OCHRE, 5)]
    leaf = "M188 200L122 218V430L188 410Z"
    out += [shape(leaf, "#cf5a2c", BROWN, fade(RUST, 122, 430, 180, 260, .9), wide=5), ink("M176 222L134 233V310L176 300ZM176 318L134 329V408L176 396Z", OCHRE, 4), ink("M155 246V292M144 270L166 264M155 340V388M144 366L166 360", "#f6d079", 4)]
    # what hangs and stands along the wall
    out += [put(398, 392, airag_skin()), put(737, 408, fiddle(), 1.08), chest(842, 306, 142, 98), chest(990, 306, 142, 98),
            shape(box(934, 232, 106, 74), OCHRE, BROWN, fade(RUST, 1040, 306, 950, 240, .8), wide=4.4), shape(box(945, 243, 84, 52), "#8dbcbb", BROWN, wide=3), inside(box(945, 243, 84, 52), peak(987, 298, 66, 46, "holy", 2, .4), mound([(940, 292), (985, 284), (1034, 292)], 310, 2, wide=3))]
    # posts, stove and its pipe
    for x in (494, 676):
        d = box(x - 11, 62, 22, 366)
        cap = parts([(x - 52, 58), (x + 52, 58)], [(x + 52, 58), (x + 40, 76), (x + 14, 84), (x + 11, 100)], [(x + 11, 100), (x - 11, 100)], [(x - 11, 100), (x - 14, 84), (x - 40, 76), (x - 52, 58)])
        out += [shape(d, OCHRE, BROWN, fade(RUST, x + 14, 0, x - 8, 0, .8), wide=4.4), *(ink(f"M{x - 9} {y}L{x + 9} {y - 14}", tone, 6) for y, tone in zip(range(130, 420, 26), (SKY, RUST) * 6, strict=False)), shape(cap, FLAME, BROWN, fade(RUST, x, 100, x, 60, .8), wide=4.4),
                *(ink(curve(spiral(x + way * 27, 68, 8, 1.1, 0, way)), "#f6d079", 3) for way in (-1, 1)), shape(box(x - 19, 416, 38, 16), RUST, BROWN, wide=4)]
    pipe = "M585 372V40"
    out += [ink(pipe, HAIR, 24), ink(pipe, SLATE, 15), ink("M573 300H597M573 170H597", HAIR, 4), shape(parts([(532, 372), (585, 364), (638, 372)], [(638, 372), (632, 432)], [(632, 432), (538, 432)], [(538, 432), (532, 372)]), SLATE, HAIR, fade(HAIR, 638, 432, 560, 380, .9), wide=5),
            shape(box(560, 390, 50, 30), "#3a2420", HAIR, wide=4), *(shape(parts([(x - 8, 418), (x - 9, 406), (x, 393 + k)], [(x, 393 + k), (x + 9, 406), (x + 8, 418)]), tone, RUST, wide=2) for x, k, tone in ((573, 5, FLAME), (597, 4, FLAME), (585, 0, OCHRE))), ink("M544 432V446M626 432V446", HAIR, 8)]
    # the carpet the goat walks on
    carpet = "M150 474H1030L1110 612H70Z"
    field = "M188 496H992L1044 590H136Z"
    out += [shape(carpet, "#b8431f", BROWN, fade("#6d1f12", 0, 612, 0, 480, .85), wide=5), ink("M170 486H1010L1076 601H104Z", OCHRE, 3.4), shape(field, DEEP, OCHRE, fade("#0f2b34", 0, 592, 0, 500, .9), wide=4),
            inside(field, *(put(x, 543, f'<g transform="scale(1.5 .72)">{horns(0, 0, 34, "#e8b25a" if i % 2 else "#8dbcbb", 4.6)}</g>') for i, x in enumerate(range(214, 1010, 94)))),
            ink("".join(f"M{70 + (150 - 70) * (1 - k / 7) - 2:.0f} {474 + 138 * k / 7:.0f}l-15 3M{1110 - 80 * (1 - k / 7) + 2:.0f} {474 + 138 * k / 7:.0f}l15 3" for k in range(8)), CREAM, 4)]
    out.append(put(104, 566, bag(), 1.02))
    return 1170, 630, "".join(out)


# ---------- grandma and grandpa ----------
# Buryats, both: she wears the waistcoat of a married woman over her robe, he the three bands on the chest
GRANDMA = dict(coat="#8e2f3c", dark="#4d1520", line="#3a0f18", trim="#e8b13c", sash="#8e2f3c", sign="#f2c98a", sleeve="#3f8d74", shade="#1d5147")
GRANDPA = dict(BLUE, trim="#e8c25a", sash="#c4532c", sign="#8fbfe0", bands=("#2f7fae", "#1c1a22", "#c4392c"))


def features(mood, line, content=False):
    """A face in the manner of the sun's: the brow runs into the nose. Calm, happy, sad; `content`: with the eyes shut."""
    up = (0, -3, 5)[mood]
    brow = [(-29, -14 + up), (-20, -21 + up * .2), (-10, -19 - up * .6), (-4, -10), (-3, 3), (-6, 11), (-3, 15), (3, 15)]
    out = [grain(ring(-21, 14, 12, 9), spot("#d2492a", -21, 14, 13, .95)), grain(ring(21, 14, 12, 9), spot("#d2492a", 21, 14, 13, .95)),
           ink(curve(brow), line, 3.4), ink(curve([(7, -18 - up * .6), (18, -21 + up * .2), (28, -14 + up)]), line, 3.4)]
    for x in (-16, 17):
        if mood == 1 or content:
            out.append(ink(curve([(x - 9, 1), (x, -7), (x + 9, 1)]), line, 3.6))
        else:
            out.append(shape(curve([(x - 10, -2), (x, -9 + mood * 1.4), (x + 10, -2), (x, 3)], True), CREAM, line, wide=2.6) + f'<circle cx="{x}" cy="{-3 + mood * .8}" r="4" fill="{line}"/>')
        way = 1 if x > 0 else -1
        out.append(ink(f"M{x + way * 13} -3l{way * 6} -3M{x + way * 13} 1l{way * 6} 1", line, 1.8))
    mouth = ([(-9, 25), (0, 28), (9, 25)], [(-13, 22), (0, 27), (13, 22)], [(-9, 30), (0, 25), (9, 30)])[mood]
    out.append(shape(parts(mouth, [mouth[-1], (0, 39), mouth[0]]), "#8e2f24", line, wide=3) if mood == 1 else ink(curve(mouth), line, 3.4))
    return "".join(out)


def buryat_hat(line, tone):
    """A pointed crown, sewn in lines, over a brim of black velvet that is turned up; the red tassel stands for the rays of the sun."""
    crown = parts([(-36, -30), (-22, -62), (0, -102)], [(0, -102), (22, -62), (36, -30)], [(36, -30), (0, -38), (-36, -30)])
    brim = parts([(-54, -52), (0, -34), (54, -52)], [(54, -52), (42, -16)], [(42, -16), (0, -25), (-42, -16)], [(-42, -16), (-54, -52)])
    return (shape(crown, tone, line, fade("#1c3f66", 34, -34, -8, -70, .9), wide=4) + inside(crown, *(ink(f"M-40 {y}Q0 {y + 10} 40 {y}", CREAM, 2.6) for y in (-50, -64, -78))) + ink("M-5-98L-26-50M0-98V-44M5-98L26-50", "#c4392c", 5)
            + shape(brim, "#26222a", line, fade("#4a4452", -40, -50, 0, -30, .7), wide=4) + f'<circle cx="0" cy="-104" r="7" fill="{OCHRE}" stroke="{line}" stroke-width="3"/>')


def grandma_head(mood):
    line = GRANDMA["line"]
    face = curve([(0, -40), (24, -34), (36, -12), (35, 14), (21, 36), (0, 43), (-21, 36), (-35, 14), (-36, -12), (-24, -34)], True)
    plaits = "".join(shape(curve([(way * 30, 4), (way * 44, 20), (way * 46, 56), (way * 40, 92), (way * 30, 92), (way * 33, 56), (way * 26, 24)], True), "#ddd9cc", line, fade("#8f8c88", way * 46, 90, way * 30, 30, .8), wide=3)
                     + ink("".join(f"M{way * 32} {y}l{way * 12} 7" for y in (30, 44, 58, 72)), "#8f8c88", 2.4) + ink(f"M{way * 29} 88H{way * 42}", "#c4392c", 7) for way in (-1, 1))
    hair = "".join(shape(parts([(0, -34), (way * 18, -32), (way * 35, -6)], [(way * 35, -6), (way * 18, -17), (0, -34)]), "#ddd9cc", line, wide=2.4) for way in (-1, 1))
    jewels = "".join(ink(f"M{way * 39} -8V22", "#e9ecec", 6) + "".join(f'<circle cx="{way * 39}" cy="{y}" r="{size}" fill="{tone}" stroke="{line}" stroke-width="2.2"/>' for y, size, tone in ((2, 4.4, SKY), (24, 6, "#c4392c"))) for way in (-1, 1))
    return plaits + shape(face, SKIN, line, fade("#c9753f", 30, 40, 0, 0, .55), wide=3.6) + inside(face, hair) + features(mood, line) + jewels + buryat_hat(line, "#2f5fa8")


def grandpa_head(mood):
    line = GRANDPA["line"]
    face = curve([(0, -40), (24, -36), (37, -12), (35, 14), (21, 36), (0, 43), (-21, 36), (-35, 14), (-37, -12), (-24, -36)], True)
    white = "#efeade"
    crown = parts([(-37, -28), (-28, -58), (-7, -80), (0, -96)], [(0, -96), (7, -80), (28, -58), (37, -28)], [(37, -28), (0, -36), (-37, -28)])
    brim = curve([(-50, -24), (-44, -42), (-22, -40), (0, -46), (22, -40), (44, -42), (50, -24), (38, -14), (18, -24), (0, -26), (-18, -24), (-38, -14)], True)
    tache = "".join(shape(parts([(0, 19), (way * 11, 18), (way * 25, 30)], [(way * 25, 30), (way * 12, 26), (0, 23)]), white, line, wide=2.4) for way in (-1, 1))
    beard = parts([(-8, 38), (-7, 56), (0, 74)], [(0, 74), (7, 56), (8, 38)], [(8, 38), (-8, 38)])
    ears = "".join(shape(ring(way * 37, 2, 7, 10), SKIN, line, wide=3) for way in (-1, 1))
    return (ears + shape(face, SKIN, line, fade("#c9753f", 30, 40, 0, 0, .55), wide=3.6) + features(mood, line, mood == 0) + tache + shape(beard, white, line, fade("#a9b3b0", 6, 72, -2, 40, .8), wide=2.6) + ink("M0 42V64", line, 1.6)
            + shape(crown, "#8e2f24", line, fade("#4d1511", 36, -30, -6, -66, .9), wide=4) + inside(crown, ink("M0-92V-30M-18-66L-24-30M18-66L24-30", OCHRE, 3)) + shape(brim, "#7a4a28", line, fade(HAIR, 46, -18, 0, -36, .8), wide=4)
            + shape(curve([(0, -110), (8, -100), (0, -92), (-8, -100)], True), FLAME, line, wide=3))


def sitting(who, head, hands, held=""):
    """Cross-legged on a cushion, seen from the front; the seat is at 0, 0. `hands`: on the left and on the right of the picture."""
    coat, dark, line = who["coat"], who["dark"], who["line"]
    cushion = parts([(-112, -6), (-104, -26), (0, -34), (104, -26), (112, -6)], [(112, -6), (100, 16), (0, 22), (-100, 16), (-112, -6)])
    legs = parts([(-34, -84), (-82, -62), (-106, -28), (-92, -2)], [(-92, -2), (-30, 8), (34, 8), (92, -2)], [(92, -2), (106, -28), (82, -62), (34, -84)], [(34, -84), (-34, -84)])
    body = parts([(-26, -186), (-54, -172), (-64, -130), (-54, -66)], [(-54, -66), (0, -56), (54, -66)], [(54, -66), (64, -130), (54, -172), (26, -186)], [(26, -186), (0, -178), (-26, -186)])
    out = [shape(cushion, "#c4453c", "#48121a", fade("#7c1f26", 0, 22, 0, -20, .9), wide=4), ink(curve([(-106, -6), (0, 4), (106, -6)]), OCHRE, 3.4),
           shape(legs, coat, line, fade(dark, 0, 10, 0, -60, .95), wide=4), ink(curve([(-88, -14), (-30, -28), (24, -20)]), line, 3.4), ink(curve([(88, -14), (52, -30), (24, -40)]), line, 3.4),
           *(shape(curve([(way * 30, 4), (way * 48, -10), (way * 70, -6), (way * 78, 6), (way * 60, 12), (way * 36, 12)], True), "#7a3a20", HAIR, fade(HAIR, way * 70, 12, way * 40, -6, .8), wide=3.6) for way in (-1, 1)),
           *(ink(curve(spiral(way * 66, -36, 14, 1.2, 0 if way < 0 else math.pi, -way)), who["sign"], 3.4) for way in (-1, 1)),
           shape(body, coat, line, fade(dark, 66, -70, 0, -130, .9), fade(dark, 0, -56, 0, -110, .7), wide=4)]
    flap = [(20, -184), (2, -170), (-26, -156), (-50, -140), (-56, -118)]     # a deel closes on the wearer's right
    edge = ink(curve(flap), line, 14) + ink(curve(flap), who["trim"], 8) + ink(curve([(-58, -118), (-52, -60)]), line, 12) + ink(curve([(-58, -118), (-52, -60)]), who["trim"], 6)
    if "sleeve" in who:                                     # the waistcoat closes in the middle
        edge = ink("M0-186V-60", line, 13) + ink("M0-186V-60", who["trim"], 7) + horns(-28, -122, 17, who["sign"], 3.2) + horns(28, -122, 17, who["sign"], 3.2)
    elif "bands" in who:
        edge += "".join(ink(f"M14 {-176 + 9 * k}V{-150 + 9 * k}H-60", tone, 9) for k, tone in enumerate(who["bands"]))
    out += [inside(body, edge, horns(20, -116, 19, who["sign"], 3.6) if "sleeve" not in who else "", ink(curve([(-60, -82), (0, -72), (60, -82)]), line, 24), ink(curve([(-60, -82), (0, -72), (60, -82)]), who["sash"], 17), ink(curve([(-60, -86), (0, -76), (60, -86)]), "#f6d079", 2)),
            *(f'<circle cx="{x}" cy="{y}" r="4" fill="#f6ead0" stroke="{line}" stroke-width="2"/>' for x, y in (((0, -152), (0, -130), (0, -108)) if "sleeve" in who else ((-12, -162), (-47, -142)))), shape(curve([(-25, -188), (0, -178), (25, -188), (22, -176), (0, -167), (-22, -176)], True), who["trim"], line, wide=3)]
    arms = []
    for (x, y), way in zip(hands, (-1, 1), strict=True):
        a = (way * 50, -160)
        elbow = max((bent(a, (x, y), 47, side)[1] for side in (-1, 1)), key=lambda p: way * p[0] + .7 * p[1])
        cuff = (x + (elbow[0] - x) * .22, y + (elbow[1] - y) * .22)
        arms.append(limb([a, elbow, cuff], 27, who.get("sleeve", coat), line) + ink(curve([a, elbow, cuff]), who.get("shade", dark), 9, 'opacity=".35" transform="translate(5 6)"') + ink(f"M{cuff[0]:.1f} {cuff[1]:.1f}L{x + (elbow[0] - x) * .12:.1f} {y + (elbow[1] - y) * .12:.1f}", line, 31)
                    + ink(f"M{cuff[0]:.1f} {cuff[1]:.1f}L{x + (elbow[0] - x) * .12:.1f} {y + (elbow[1] - y) * .12:.1f}", who["trim"], 24) + shape(ring(x, y, 12.5, 11.5, 9), SKIN, line, wide=3.4))
    puffs = "".join(shape(ring(way * 50, -157, 22, 21), who["sleeve"], line, fade(who["shade"], way * 64, -140, way * 44, -166, .8), wide=3.6) for way in (-1, 1)) if "sleeve" in who else ""
    return "".join(out) + put(0, -222, head) + held + "".join(arms) + puffs


def couple(mood):
    """0 waiting, 1 happy, 2 disappointed. The low table stands in front of them."""
    tea = shape(parts([(-22, -10), (-15, 8), (0, 12), (15, 8), (22, -10)], [(22, -10), (0, -6), (-22, -10)]), CREAM, DEEP, fade("#8fb4c4", 20, 10, -4, -4, .8), wide=3.2) + shape(ring(0, -10, 22, 5), "#e9d2a0", DEEP, wide=2.6) + ink("M-13 3Q0 8 13 3", SKY, 3)
    her = (((-16, -92), (17, -92)), ((-13, -140), (13, -140)), ((-46, -196), (30, -84)))[mood]
    his = (((-66, -62), (66, -62)), ((-78, -214), (76, -196)), ((-24, -98), (24, -92)))[mood]
    grandma = sitting(GRANDMA, put(0, 0, grandma_head(mood), turn=(0, -5, 8)[mood]), her, put(0, -100, tea) if mood == 0 else "")
    grandpa = sitting(GRANDPA, put(0, 0, grandpa_head(mood), turn=(0, 6, -7)[mood]), his)
    top = parts([(-122, -58), (0, -62), (122, -58)], [(122, -58), (132, -40)], [(132, -40), (-132, -40)], [(-132, -40), (-122, -58)])
    front = box(-122, -40, 244, 24)
    table = (ink("M-108-20L-114 12M108-20L114 12", BROWN, 17) + ink("M-108-20L-114 10M108-20L114 10", FLAME, 9) + shape(front, FLAME, BROWN, fade(RUST, 0, -16, 0, -40, .8), wide=4.4) + hammers(-112, -34, 230, 12, "#f6d079", 2.8)
             + shape(top, "#cf5a2c", BROWN, fade(RUST, 130, -40, 0, -60, .8), wide=4.4) + shape(ring(-6, -52, 74, 9), CREAM, DEEP, fade("#8fb4c4", 60, -46, -20, -54, .8), wide=3.4) + put(98, -58, tea, .8))
    return put(126, 326, grandpa) + put(318, 330, grandma) + put(222, 398, table, .92)


# ---------- the goat ----------
WOOL, SHADE = "#fbf5e6", "#c3b697"


def goat(t):
    """She walks to the right with a tray on her back, at the time t, 0 to 1, of her four steps. The floor is at 345."""
    line, bob = "#5a4030", 2.6 * cos(2 * t)
    def leg(x, y, phase, far, hind):
        a = (t + phase) % 1
        foot = (x + 34 - 68 * a / .6, 338) if a < .6 else (x - 34 + 68 * (a - .6) / .4, 338 - 19 * math.sin((a - .6) / .4 * math.pi))
        hip, knee, foot = bent((x, y), foot, 58, 1 if hind else -1)
        thigh = parts([(hip[0] - 23, hip[1] - 12), (knee[0] - 12, knee[1] - 4), (knee[0] - 6, knee[1] + 13)], [(knee[0] - 6, knee[1] + 13), (knee[0], knee[1] + 6), (knee[0] + 7, knee[1] + 12)], [(knee[0] + 7, knee[1] + 12), (knee[0] + 12, knee[1] - 6), (hip[0] + 25, hip[1] - 12)], [(hip[0] + 25, hip[1] - 12), (hip[0] - 23, hip[1] - 12)])
        wool = SHADE if far else WOOL
        hoof = parts([(foot[0] - 8, foot[1] - 9), (foot[0] - 9, foot[1] + 6)], [(foot[0] - 9, foot[1] + 6), (foot[0] + 13, foot[1] + 6)], [(foot[0] + 13, foot[1] + 6), (foot[0] + 7, foot[1] - 9)], [(foot[0] + 7, foot[1] - 9), (foot[0] - 8, foot[1] - 9)])
        return (ink(f"M{knee[0]:.1f} {knee[1]:.1f}L{foot[0]:.1f} {foot[1] - 6:.1f}", line, 17) + ink(f"M{knee[0]:.1f} {knee[1]:.1f}L{foot[0]:.1f} {foot[1] - 6:.1f}", "#a88a63" if far else "#e4d3ac", 10.5) + shape(hoof, "#4a2f22", HAIR, wide=3)
                + shape(thigh, wool, line, fade("#8f7d5c" if far else SHADE, 0, knee[1] + 12, 0, hip[1], .9), wide=3.6))
    y = lambda v: v + bob
    back = [(56, y(196)), (62, y(168)), (92, y(152)), (150, y(152)), (210, y(154)), (252, y(150)), (274, y(168))]
    belly, r = [], random.Random(3)
    for i in range(13):                                     # locks of wool hang from the belly
        x = 268 - i * 16.4
        belly += [[(x, y(236 - 6 * math.sin(i / 12 * math.pi))), (x - 5, y(256 + r.uniform(-4, 6)) + 1.6 * sin(t + i * .13)), (x - 12, y(268 + r.uniform(-5, 9)) + 2.4 * sin(t + i * .13))],
                  [(x - 12, y(268 + 2)), (x - 14, y(250)), (x - 16.4, y(236 - 6 * math.sin((i + 1) / 12 * math.pi)))]]
    body = parts(back, [back[-1], (282, y(204)), (268, y(236))], *belly, [belly[-1][-1], (50, y(222)), back[0]])
    locks = "".join(f'<path d="{blade((x, yy + bob), (x - 9, yy + 30 + bob), 7, 3)}" fill="{SHADE}" opacity=".8"/>' for x, yy in ((78, 176), (70, 200), (100, 214), (128, 226), (160, 220), (190, 228), (222, 214), (250, 196), (262, 172), (240, 226), (92, 190)))
    tail = parts([(62, y(172)), (44, y(164)), (30, y(146) + 3 * sin(t)), (26, y(128) + 3 * sin(t))], [(26, y(128) + 3 * sin(t)), (46, y(140)), (56, y(152)), (72, y(158))])
    nod = 3 * sin(2 * t + .1)
    # neck and head hang together, so they nod together
    neck = parts([(-62, 74), (-50, 40), (-30, 12), (-8, -4)], [(-8, -4), (22, 18)], [(22, 18), (12, 48), (6, 78), (-4, 104)], [(-4, 104), (-14, 92), (-22, 108)], [(-22, 108), (-30, 92), (-40, 104)], [(-40, 104), (-52, 92), (-62, 74)])
    face = parts([(-16, 2), (-12, -22), (6, -34), (28, -28), (44, -10), (62, 8), (70, 18)], [(70, 18), (70, 30), (56, 35), (36, 32), (14, 32), (-6, 22), (-16, 2)])
    horn = lambda dx, fill: shape(parts([(-6 + dx, -28), (-10 + dx, -56), (-26 + dx, -80), (-50 + dx, -90)], [(-50 + dx, -90), (-24 + dx, -96), (2 + dx, -74), (12 + dx, -44), (13 + dx, -30)], [(13 + dx, -30), (-6 + dx, -28)]), fill, BROWN, fade(BROWN, -46 + dx, -88, 4 + dx, -40, .8), wide=3.4)
    ridges = ink("M-9-42Q0-48 11-46M-14-56Q-4-62 7-60M-22-69Q-12-76-1-74M-33-79Q-26-86-15-86", BROWN, 2.6)
    ear = parts([(-12, -14), (-34, -18), (-50, -4)], [(-50, -4), (-32, 4), (-10, 0)], [(-10, 0), (-12, -14)])
    beard = "".join(shape(parts([(x, 31), (x - 2, 48), (x - 8 + 2 * sin(t), 30 + long)], [(x - 8 + 2 * sin(t), 30 + long), (x + 8, 50), (x + 11, 32)]), WOOL, line, fade(SHADE, x, 30 + long, x, 34, .9), wide=2.8) for x, long in ((36, 32), (24, 44), (30, 40)))
    head = (shape(neck, WOOL, line, fade(SHADE, -20, 108, -10, 10, .9), wide=4) + "".join(f'<path d="{blade((x, yy), (x - 8, yy + 26), 7, 3)}" fill="{SHADE}" opacity=".8"/>' for x, yy in ((-34, 40), (-16, 34), (-22, 62), (-42, 64), (-2, 52), (2, 26)))
            + horn(9, "#a5743c") + beard + shape(face, WOOL, line, fade("#d9a679", 72, 34, 34, 4, .95), fade(SHADE, -10, 30, 10, 0, .7), wide=4) + horn(0, "#c99655") + ridges + shape(ear, "#ecd9b2", line, fade("#c98a6a", -44, -4, -16, -8, .8), wide=3.4)
            + ink(curve([(12, -13), (22, -20), (32, -14)]), line, 3.6) + shape(curve([(13, -9), (22, -15), (31, -8), (22, -3)], True), "#e8b13c", line, wide=2.6) + f'<path d="M17-9H28" stroke="{HAIR}" stroke-width="5"/>'
            + ink(curve([(58, 14), (62, 19), (67, 19)]), line, 3) + ink(curve([(66, 28), (54, 24), (44, 27)]), line, 3) + grain(ring(38, 12, 12, 9), spot("#d2694a", 38, 12, 13, .8))
            + ink(curve([(-50, 62), (-26, 74), (0, 62), (12, 48)]), "#143b5c", 14) + ink(curve([(-50, 62), (-26, 74), (0, 62), (12, 48)]), SKY, 8.4)
            + shape(curve([(-16, 74), (-6, 76), (-2, 96), (-12, 98), (-20, 94)], True), OCHRE, BROWN, fade(RUST, -2, 98, -16, 78, .8), wide=3) + f'<circle cx="-10" cy="101" r="4" fill="{BROWN}"/>')
    cloth = parts([(100, y(148)), (170, y(152)), (236, y(148))], [(236, y(148)), (242, y(200)), (240, y(232))], [(240, y(232)), (170, y(240)), (98, y(232))], [(98, y(232)), (94, y(196)), (100, y(148))])
    fringe = ink("".join(f"M{x} {y(236 - abs(x - 169) * .06):.1f}v{13 + 1.6 * sin(t + x / 70):.1f}" for x in range(102, 240, 9)), OCHRE, 4)
    blanket = fringe + shape(cloth, "#b8431f", BROWN, fade("#6d1f12", 0, y(238), 0, y(160), .85), wide=4) + inside(cloth, ink(f"M108 {y(140)}V{y(222):.1f}Q170 {y(230):.1f} 230 {y(222):.1f}V{y(140)}", OCHRE, 4), horns(169, y(188), 34, "#f6d079", 5))
    frame = ink(f"M112 {y(156):.1f}L136 128M224 {y(156):.1f}L200 128M112 128L134 {y(156):.1f}M224 128L204 {y(156):.1f}", BROWN, 11) + ink(f"M112 {y(156):.1f}L136 128M224 {y(156):.1f}L200 128M112 128L134 {y(156):.1f}M224 128L204 {y(156):.1f}", WOOD, 5.6)
    board = parts([(56, 104), (176, 107), (296, 104)], [(296, 104), (292, 134)], [(292, 134), (176, 137), (60, 134)], [(60, 134), (56, 104)])
    tray = shape("M52 96H66V136H52ZM286 96H300V136H286Z", RUST, BROWN, wide=3.6) + shape(board, "#d9813a", BROWN, fade(RUST, 0, 137, 0, 104, .85), wide=4.4) + hammers(68, 113, 226, 13, "#fbe3a6", 3)
    return (leg(82, y(232), .5, True, True) + leg(238, y(236), .75, True, False) + shape(tail, WOOL, line, fade(SHADE, 60, 170, 30, 130, .8), wide=3.6) + leg(94, y(230), 0, False, True) + leg(252, y(236), .25, False, False)
            + shape(body, WOOL, line, fade(SHADE, 0, y(268), 0, y(178), .95), wide=4) + locks + blanket + put(306, 106 + bob, head, turn=nod) + frame + tray)


# ---------- aaruul ----------
FLAVOURS = (("#f8efd6", "#d9c08c", "#7a5a2c"), ("#8b93cf", "#4d529a", "#23265f"), ("#f0a038", "#c9641e", "#6d2c0c"))
FORMS = (ring(0, 0, 80, 62, 14), parts([(-50, -44), (0, -47), (50, -44)], [(50, -44), (92, -28), (92, 28), (50, 44)], [(50, 44), (0, 47), (-50, 44)], [(-50, 44), (-92, 28), (-92, -28), (-50, -44)]),
         parts([(-86, -50), (0, -54), (86, -50)], [(86, -50), (90, 0), (86, 50)], [(86, 50), (0, 54), (-86, 50)], [(-86, 50), (-90, 0), (-86, -50)]))


def stamp(n, colour):
    """The patterns of the wooden moulds: 1 hammers, 2 a sprig, 3 a blossom, 4 a whirl."""
    turned = lambda many, d, wide=6: "".join(put(0, 0, ink(d, colour, wide), turn=i * 360 / many) for i in range(many))
    leaf_ = lambda a, b, wide=11: f'<path d="{blade(a, b, wide)}" fill="{colour}"/>'
    return ("", turned(4, "M6-6V-36H-22V-18H-10V-26"), ink(curve([(0, 38), (-2, 10), (3, -14), (0, -38)]), colour, 5.4) + "".join(leaf_((0, y), (way * 34, y - 21), 15) for y in (30, 12, -6) for way in (-1, 1)) + leaf_((0, -16), (0, -44), 15),
            "".join(put(0, 0, ink(curve([(0, -8), (-13, -22), (-10, -36), (0, -42), (10, -36), (13, -22)], True), colour, 5.4) + ink("M0-16V-29", colour, 4), turn=i * 60) for i in range(6)) + f'<circle r="6" fill="{colour}"/>',
            "".join(put(0, 0, ink(curve([(0, -4), (13, -14), (14, -30), (0, -40), (-11, -34), (-8, -25)]), colour, 6), turn=i * 72) for i in range(5)))[n]


def piece(form, flavour, pattern):
    """One piece from the front: a thick edge below, a rim, and the pattern pressed in, with light on the lower side of the groove."""
    face, dark, line = FLAVOURS[flavour]
    d = FORMS[form]
    out = [put(0, 13, shape(d, dark, line, wide=7)), shape(d, face, line, fade(dark, 80, 60, -10, -10, .85), wide=7), f'<g transform="scale(.86 .82)">{ink(d, dark, 5)}</g>']
    if pattern:
        press = lambda tone: stamp(pattern, tone) + ("" if form == 0 else "".join(put(way * 66, 0, ink(curve(spiral(0, 0, 13, 1.2, math.pi if way > 0 else 0, way)), tone, 5)) for way in (-1, 1)))
        out.append(put(0, 0, put(1, 4, press("#fffaf0" if flavour == 0 else face), .92) + put(0, 0, press(line), .92), .98))
    return "".join(out)


def pieces():
    """A line for each shape and flavour; plain, then the four patterns."""
    return 1100, 1620, "".join(put(110 + p * 220, 82 + (s * 3 + f) * 180, piece(s, f, p)) for s in range(3) for f in range(3) for p in range(5))


def bowl(flavour):
    r = random.Random(flavour)
    wood = parts([(-74, -22), (-60, 24), (-30, 42), (0, 45), (30, 42), (60, 24), (74, -22)], [(74, -22), (0, -10), (-74, -22)])
    inner = ring(0, -22, 74, 20)
    if flavour == 0:                                        # aarts: a white heap with a dent
        what = shape(curve([(-60, -24), (-40, -46), (-12, -62), (18, -58), (44, -44), (60, -24), (0, -12)], True), "#fffaf0", "#7a5a2c", fade("#d9c08c", 50, -14, 0, -50, .9), wide=4.4) + ink(curve([(-22, -40), (-4, -48), (14, -42), (6, -34), (-6, -36)]), "#a8864e", 3.6)
    else:
        places = [(-46, -30), (46, -30), (-24, -26), (24, -26), (0, -22), (-34, -46), (34, -46), (-12, -44), (12, -46), (-16, -62), (14, -64)]
        berry = lambda x, y: (shape(ring(x, y, 14, 13, 9), "#6f78bf", "#23265f", fade("#3a3f86", x + 12, y + 12, x - 4, y - 6, .95), wide=3.4) + ink(f"M{x - 5} {y - 4}l5-4l5 4l-2 6h-6z", "#23265f", 2.6)) if flavour == 1 else (
            put(x, y, shape(curve([(0, -14), (11, -5), (10, 9), (0, 14), (-10, 9), (-11, -5)], True), "#f0a038", "#6d2c0c", fade("#c9641e", 8, 12, -4, -8, .95), wide=3.4) + ink("M0-13V-8", "#6d2c0c", 3), turn=r.uniform(-40, 40)))
        green = "".join(f'<path d="{blade(a, b, 13, 4)}" fill="{LEAF}" stroke="{PINE}" stroke-width="3"/>' for a, b in (((-4, -64), (-44, -76)), ((6, -66), (42, -78)), ((0, -66), (6, -92))))
        what = green + "".join(berry(x, y) for x, y in sorted(places, key=lambda p: p[1]))
    return (shape(inner, "#5e3216", BROWN, wide=5) + what + shape(wood, "#c4783a", BROWN, fade(BROWN, 60, 40, -20, -6, .85), wide=5.4) + inside(wood, ink(curve([(-72, 0), (0, 14), (72, 0)]), OCHRE, 5), ink(curve([(-68, 9), (0, 23), (68, 9)]), RUST, 3.4)))


LAYERS = {
    "ger": room, "folk": lambda: (430, 420, [couple(mood) for mood in range(3)]), "goat": lambda: (390, 360, [goat(i / 8) for i in range(8)]),
    "aaruul": pieces, "bowls": lambda: (176, 154, [put(88, 98, bowl(flavour)) for flavour in range(3)]),
}

if __name__ == "__main__":
    paint({f"game/{name}": layer for name, layer in LAYERS.items()}, [f"game/{name}" for name in sys.argv[1:]], 1.4)
