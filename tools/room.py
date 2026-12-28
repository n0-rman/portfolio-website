#!/usr/bin/env python3
"""Paints My Ger, the room one can look around in, in the manner of the wallpaper: desktop/art/ger/*.webp.

    python tools/room.py               all of it
    python tools/room.py room shelf    only these

One stands at the door and looks north: guests and instruments on the left, the hoimor at the back, books and kitchen on the right.
The room is 1200 wide and 750 high; what can be touched is a picture of its own, and desktop.css puts it into its place.
"""
import math, random, sys

from camp import BAY, DUN, HAIR, WOOD, cos, horse, sin
from ger import SHADE, WOOL, bag, box, chest, hammers, horns, piece, ring
from paint import (BROWN, CREAM, DEEP, FLAME, LEAF, OCHRE, PINE, RUST, SKY, SLATE,
                   blade, camel, curve, defs, fade, grain, ink, inside, mound, paint, parts, peak, put, shape, spiral, spot)

ORNAMENT = "#f6d079"
slant = lambda x, y, slope, what, wide=1: f'<g transform="matrix({wide} {slope} 0 1 {x} {y})">{what}</g>'


def wall(a, v):
    """A point of the round wall: a in degrees from the north, v from 0, the eave, to 1, the floor."""
    s, c = math.sin(math.radians(a)), 1 - math.cos(math.radians(a))
    top, foot = 300 - 165 * c, 462 + 200 * c
    return 600 + 680 * s, top + (foot - top) * v


def pillar(x, foot):
    d = box(x - 13, 112, 26, foot - 112)
    cap = parts([(x - 48, 104), (x + 48, 104)], [(x + 48, 104), (x + 38, 124), (x + 16, 134), (x + 13, 152)], [(x + 13, 152), (x - 13, 152)], [(x - 13, 152), (x - 16, 134), (x - 38, 124), (x - 48, 104)])
    rings = "".join(ink(f"M{x - 11} {y}L{x + 11} {y - 16}", tone, 6.4) for y, tone in zip(range(182, foot - 20, 30), (SKY, RUST) * 9, strict=False))
    scarf = "".join(shape(parts([(x - 12, 206), (x - 20 + k * 14, 256), (x - 24 + k * 20, 300 - k * 14)], [(x - 24 + k * 20, 300 - k * 14), (x - 8 + k * 20, 304 - k * 14)], [(x - 8 + k * 20, 304 - k * 14), (x - 2 + k * 12, 256), (x + 8, 206)]),
                          "#5fa8cf" if k else SKY, "#143b5c", fade("#174a70", x, 300, x, 210, .8), wide=3) for k in (1, 0))
    return (shape(d, OCHRE, BROWN, fade(RUST, x + 16, 0, x - 9, 0, .8), wide=4.6) + rings + shape(cap, FLAME, BROWN, fade(RUST, x, 152, x, 104, .8), wide=4.6)
            + "".join(ink(curve(spiral(x + way * 27, 116, 8, 1.1, 0, way)), ORNAMENT, 3) for way in (-1, 1)) + scarf + shape(box(x - 15, 200, 30, 13), SKY, "#143b5c", wide=3) + shape(box(x - 22, foot - 8, 44, 18), RUST, BROWN, wide=4.4))


def bed():
    """An orange bed along the western wall, with a blue quilt and cushions; its long side looks at the fire."""
    front = slant(20, 548, -.31, chest(0, 0, 176, 78) + chest(176, 0, 176, 78))
    top = "M20 548L372 439L318 416L-40 505Z"
    quilt = "M14 540L366 431L330 408L-40 492Z"
    cushion = lambda x, y, tone, dark: put(x, y, shape(parts([(-34, 18), (-38, -20)], [(-38, -20), (0, -30), (36, -24)], [(36, -24), (40, 14)], [(40, 14), (2, 24), (-34, 18)]), tone, BROWN, fade(dark, 38, 20, -10, -14, .9), wide=4) + horns(1, 0, 17, ORNAMENT, 3.2))
    return (shape(top, "#cf5a2c", BROWN, wide=4) + front + shape(quilt, "#3a74a8", "#142a42", fade("#1c3f66", 40, 540, 180, 440, .9), wide=4.4) + inside(quilt, *(ink(f"M{x} 560L{x + 70} 400", "#8fbfe0", 3) for x in range(-30, 380, 44)))
            + cushion(300, 412, "#c4453c", "#7c1f26") + cushion(236, 432, "#e8b13c", RUST) + cushion(60, 482, "#c4453c", "#7c1f26"))


def altar():
    """The hoimor: two chests with the family's pictures, a butter lamp and a khadag."""
    out = [chest(462, 380, 136, 98), chest(602, 380, 136, 98)]
    hanging = box(488, 300, 224, 80)                        # a wall carpet with two horses
    out.insert(0, shape(hanging, "#8e2f24", BROWN, fade("#4d1511", 0, 380, 0, 310, .8), wide=4.4) + ink(box(497, 309, 206, 62), OCHRE, 3))
    frame = lambda x, w, h, what: shape(box(x, 380 - h, w, h), OCHRE, BROWN, fade(RUST, x + w, 380, x, 380 - h, .8), wide=4) + inside(box(x + 8, 388 - h, w - 16, h - 16), what) + ink(box(x + 8, 388 - h, w - 16, h - 16), BROWN, 2.6)
    view = f'<path d="{box(640, 300, 90, 80)}" fill="#8dbcbb"/>' + peak(684, 372, 66, 40, "violet", 3, .3) + mound([(630, 366), (680, 358), (740, 366)], 384, 2, creases=0, wide=3)
    family = f'<path d="{box(470, 300, 90, 80)}" fill="#ead9b0"/>' + "".join(ink(f"M{x} {y}V380", tone, 17) + f'<circle cx="{x}" cy="{y - 11}" r="7.4" fill="#dfa070" stroke="{BROWN}" stroke-width="2.4"/>' for x, y, tone in ((497, 352, "#3a74a8"), (519, 355, "#3f8d74"), (508, 367, "#c4453c")))
    out += [frame(476, 66, 60, family), frame(648, 74, 56, view)]
    out.append(shape(parts([(560, 380), (554, 366), (570, 362)], [(570, 362), (586, 366), (580, 380)], [(580, 380), (560, 380)]), "#e8b13c", BROWN, wide=3) + shape(parts([(563, 362), (570, 340)], [(570, 340), (577, 362)], [(577, 362), (563, 362)]), FLAME, RUST, wide=2.4))
    return "".join(out)


def room():
    r, out = random.Random(2), []
    a = 63
    eave, foot = [wall(t * a / 12, 0) for t in range(-12, 13)], [wall(t * a / 12, 1) for t in range(-12, 13)]
    sheet = box(-20, -20, 1240, 800)
    roof = curve(eave) + "L1240 -20H-40Z"
    out += [f'<path d="{sheet}" fill="#ead9b0"/>', grain(roof, fade("#a5743c", 0, 300, 0, 110, .85)), grain(roof, spot("#8a5a2c", 600, 80, 330, .7))]
    ends = [(-30 if way < 0 else 1230, y) for y in (-60, 0, 58, 112, 160) for way in (-1, 1)] + [wall(t, 0) for t in range(-60, 61, 6)]
    for i, (x, y) in enumerate(ends):
        turn = math.atan2((y - 78) * 3.1, x - 600)
        x0, y0 = 600 + 196 * math.cos(turn), 78 + 60 * math.sin(turn)
        d = f"M{x0:.0f} {y0:.0f}L{x:.0f} {y:.0f}"
        out.append(ink(d, BROWN, 15) + ink(d, FLAME if i % 2 else "#c9552b", 8.6))
        for k, tone in ((.8, OCHRE), (.86, SKY), (.92, OCHRE)):
            out.append(ink(f"M{x0 + (x - x0) * k:.0f} {y0 + (y - y0) * k:.0f}L{x0 + (x - x0) * (k + .03):.0f} {y0 + (y - y0) * (k + .03):.0f}", tone, 8.6))
    felt = curve(eave) + curve(foot[::-1], start="L") + "Z"
    cross = "".join("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*wall(t, 0), *wall(t + way * 13, 1)) for k in range(-32, 33) for t in (k * 2.9,) for way in (1, -1))
    out += [f'<path d="{felt}" fill="#efe2c0"/>', grain(felt, fade("#a5743c", 0, 250, 0, 430, .8)), inside(felt, ink(cross, BROWN, 8.4), ink(cross, "#d9813a", 4.4))]
    # the cloth along the eave, with the hammer pattern bent round the wall
    low = [(x, y + 30 + (7 if i % 2 else 0)) for i, (x, y) in enumerate(wall(t * a / 24, 0) for t in range(-24, 25))]
    hem = curve([(x, y - 12) for x, y in eave]) + curve(low[::-1], start="L") + "Z"
    out.append(shape(hem, SKY, "#143b5c", fade("#174a70", 0, 330, 0, 230, .6), wide=4))
    for t in range(-60, 61, 3):
        (x, y), (x2, y2) = wall(t, 0), wall(t + 1, 0)
        out.append(put(x, y - 3, hammers(-15, 0, 31, 14, CREAM, 2.8), turn=math.degrees(math.atan2(y2 - y, x2 - x))))
    # boards, and the big carpet
    ground = curve(foot) + "L1240 780H-40Z"
    boards = "".join(f"M{600 + (x - 600) * .42:.0f} 455L{x} 770" for x in range(-900, 2200, 128)) + "".join(f"M{r.uniform(0, 1200):.0f} {y}h{r.uniform(24, 60):.0f}" for y in (520, 560, 610, 660, 720) for _ in range(3))
    out += [f'<path d="{ground}" fill="#c98f4c"/>', grain(ground, fade(RUST, 0, 440, 0, 610, .85)), inside(ground, ink(boards, BROWN, 2.6, 'opacity=".5"')), ink(curve(foot), BROWN, 5)]
    out += [altar(), bed()]
    carpet, field = "M352 520H848L1046 742H154Z", "M382 540H818L974 720H226Z"
    out += [shape(carpet, "#b8431f", BROWN, fade("#6d1f12", 0, 742, 0, 530, .85), wide=5), ink("M367 530H833L1010 731H190Z", OCHRE, 3.4), shape(field, DEEP, OCHRE, fade("#0f2b34", 0, 725, 0, 540, .9), wide=4)]
    knots = []
    for row, (y, half, size) in enumerate(((568, 200, 24), (622, 250, 29), (686, 305, 34))):
        many = 6 if row % 2 else 7
        knots += [put(600 + (2 * i / (many - 1) - 1) * half, y, f'<g transform="scale(1.4 .74)">{horns(0, 0, size, "#e8b25a" if (i + row) % 2 else "#8dbcbb", 4.4)}</g>') for i in range(many)]
    out += [inside(field, *knots), ink("".join(f"M{352 - 198 * k / 11:.0f} {520 + 222 * k / 11:.0f}l-16 3M{848 + 198 * k / 11:.0f} {520 + 222 * k / 11:.0f}l16 3" for k in range(12)), CREAM, 4)]
    # the sack with this year's aaruul, the stovepipe on its way to the crown and the iron plate under the stove, then the pillars
    out += [put(1160, 664, bag(), .84), ink("M633 520V110", HAIR, 27), ink("M633 520V110", SLATE, 17), ink("M620 380H646M620 250H646", HAIR, 4.4),
            shape("M508 648H692L716 700H484Z", SLATE, HAIR, fade(HAIR, 0, 700, 0, 650, .7), wide=4.4), pillar(494, 556), pillar(706, 556)]
    # nothing is painted where the crown is open: the sky is there
    defs.append('<mask id="open"><path d="M-40-40H1280V820H-40Z" fill="#fff"/><path d="' + ring(600, 78, 180, 52) + '" fill="#000"/></mask>')
    return 1200, 750, f'<g mask="url(#open)">{"".join(out)}</g>'


# ---------- what can be touched ----------
def crown():
    """Toono. Its middle lies at 220, 84."""
    rim = ring(220, 84, 208, 70, 20)
    hole = ring(220, 80, 172, 48, 20)
    out = [f'<path d="{rim}{hole}" fill-rule="evenodd" fill="{OCHRE}"/>', f'<g mask="url(#hole)">{grain(rim, fade(RUST, 0, 154, 0, 60, .9))}</g>']
    defs.append(f'<mask id="hole"><path d="M0 0H440V170H0Z" fill="#fff"/><path d="{hole}" fill="#000"/></mask>')
    spokes = "".join(f"M220 80L{220 + 178 * math.cos(math.radians(t)):.0f} {80 + 51 * math.sin(math.radians(t)):.0f}" for t in range(0, 360, 45))
    out += [ink("M253 122V40", HAIR, 27) + ink("M253 122V40", SLATE, 17) + shape("M238 46L253 30L268 46Z", SLATE, HAIR, wide=4), ink(spokes, BROWN, 12) + ink(spokes, FLAME, 6), shape(ring(220, 80, 62, 18), OCHRE, BROWN, fade(RUST, 220, 98, 220, 66, .8), wide=4) + ink(ring(220, 80, 46, 12), RUST, 3), ink(hole, BROWN, 4.4), ink(rim, BROWN, 5)]
    out += [ink(f"M{220 + 184 * cos(k / 28):.0f} {83 + 53 * sin(k / 28):.0f}L{220 + 200 * cos(k / 28):.0f} {84 + 65 * sin(k / 28):.0f}", SKY if k % 2 else RUST, 6) for k in range(28)]
    return 440, 170, "".join(out)


def fiddle(on):
    """Morin khuur with its bow: a trapezoid body, two strings of horsehair, a horse's head."""
    body = parts([(-42, -96), (42, -96)], [(42, -96), (58, 0)], [(58, 0), (0, 7), (-58, 0)], [(-58, 0), (-42, -96)])
    head = curve([(-6, -248), (-13, -268), (-9, -288), (4, -298), (16, -294), (34, -276), (44, -266), (40, -256), (24, -256), (12, -252), (9, -242)], True)
    mane = curve([(0, -300), (-14, -292), (-22, -270), (-16, -248), (-8, -244), (-9, -266), (-4, -286)], True)
    string = lambda x, way: ink(curve([(x, -250), (x + way * (5 if on else 0), -190), (x - way * (5 if on else 0), -120), (x, -28)]), CREAM, 2)
    out = [ink("M34-228L82-4", BROWN, 9) + ink("M34-228L82-4", "#d9a85c", 4.4) + ink(curve([(36, -226), (74, -120), (84, -6)]), "#efe6cf", 3),
           shape("M-9-92L-7-246H7L9-92Z", "#7a3a20", HAIR, wide=4), ink("M-24-226L24-219M-24-206L24-199", BROWN, 8) + ink("M-24-226L24-219M-24-206L24-199", OCHRE, 3.4), shape(mane, HAIR, HAIR, wide=2),
           shape(head, "#5b8f5a", PINE, fade(PINE, 0, -244, 14, -284, .6), wide=3.4), ink("M6-297L9-311L17-296", PINE, 4), f'<circle cx="18" cy="-279" r="3" fill="{HAIR}"/>', ink("M34-262L42-262", PINE, 2.6),
           shape(body, "#c9652c", BROWN, fade(RUST, 56, 0, -14, -70, .9), wide=4.6), inside(body, ink("M-60-84H60M-60-12H60", OCHRE, 4.6), horns(-1, -52, 24, OCHRE, 3.8)), string(-4, 1), string(4, -1), ink("M-17-28H17", BROWN, 6)]
    if on:
        out += [put(x, y, f'<ellipse cx="0" cy="0" rx="7" ry="5.4" transform="rotate(-20)" fill="{BROWN}"/>' + ink("M6-2V-30Q16-26 16-16", BROWN, 3.4)) for x, y in ((-46, -150), (52, -170))]
    return put(76, 318, "".join(out))


def shelf(on):
    """The bookshelf. One book leans out when it is looked at."""
    r, out = random.Random(6), []
    out.append(shape("M0 0H172V282H0Z", "#cf5a2c", BROWN, fade(RUST, 172, 282, 20, 40, .9), wide=5))
    tones = [("#3a74a8", "#142a42"), ("#e8b13c", "#6a3712"), ("#3f8d74", "#12332e"), ("#c4453c", "#48121a"), ("#6f6da6", "#262347"), (CREAM, "#55564f")]
    for row in range(3):
        floor = 86 + row * 88
        out += [f'<path d="{box(12, floor - 72, 148, 72)}" fill="#5e2a14"/>', grain(box(12, floor - 72, 148, 72), fade(HAIR, 0, floor - 72, 0, floor - 10, .9))]
        x, books = 16, []
        while x < 146 and not (row == 1 and x > 92):
            wide, high = r.randint(12, 21), r.randint(48, 66)
            tone, line = tones[r.randrange(6)]
            pulled = on and row == 0 and 60 < x < 84
            book = shape(box(0, -high, wide, high), tone, line, fade(line, wide, 0, 0, -high * .6, .6), wide=3) + ink(f"M2 {-high + 11}H{wide - 2}M2 {-12}H{wide - 2}", ORNAMENT if tone != CREAM else RUST, 2.8)
            books.append(put(x, floor + (5 if pulled else 0), book, 1.1 if pulled else 1, turn=-13 if pulled else 0))
            x += wide + 2
        out += books
        if row == 1:                                        # the middle row leaves room for a globe
            out.append(put(130, floor, ink("M0-12V0M-14 0H14", BROWN, 6) + shape(ring(0, -34, 21, 21), "#4f9fb0", DEEP, fade(DEEP, 16, -18, -8, -44, .9), wide=3.4) + f'<path d="{curve([(-12, -46), (2, -50), (8, -38), (0, -30), (4, -20), (-6, -22), (-14, -34)], True)}" fill="{LEAF}"/>'))
        out.append(shape(box(4, floor, 164, 13), OCHRE, BROWN, fade(RUST, 0, floor + 13, 0, floor, .8), wide=3.6))
    return put(8, 12, slant(0, 0, .13, "".join(out)))


def hill(x, y, w, h):
    """A mound on the map: only its crest is inked, and its colour runs out into the paper."""
    top = curve([(x - w / 2, y), (x - w * .28, y - h * .62), (x, y - h), (x + w * .28, y - h * .62), (x + w / 2, y)])
    return f'<path d="{top}Z" fill="{fade("#d9a63f", 0, y - h, 0, y, .95)}"/>' + grain(top + "Z", fade("#7d9440", 0, y, 0, y - h * .7, .8)) + ink(top, PINE, 3)


def fir(x, y, s):
    return shape(f"M{x} {y - 34 * s}l{9 * s} {15 * s}h{-5 * s}l{9 * s} {19 * s}h{-26 * s}l{9 * s} {-19 * s}h{-5 * s}z", LEAF, PINE, fade(PINE, x + 12 * s, y, x - 4 * s, y - 26 * s, .8), wide=2.8)


def house(x, y, s):
    """A timbered house, as they stand in German towns."""
    return put(x, y, shape("M-22 0V-28H22V0Z", CREAM, BROWN, wide=3) + ink("M-22-14H22M-8-28V0M8-28V0M-22-14L-8 0M22-14L8 0", BROWN, 2.4) + shape("M-28-26L0-56L28-26Z", "#b8431f", BROWN, fade("#6d1f12", 24, -26, -6, -48, .8), wide=3)
               + shape("M-5-34V-42H5V-34Z", CREAM, BROWN, wide=2), s)


def small_ger(x, y, s):
    felt = "#f7f0de"
    return put(x, y, shape("M-32 0V-20Q0-28 32-20V0Q0 6-32 0Z", felt, BROWN, fade("#b7a98c", 32, 0, 0, -14, .8), wide=3) + shape("M-36-19Q-14-42-6-44H6Q14-42 36-19Q0-27-36-19Z", felt, BROWN, fade("#b7a98c", 30, -20, 0, -36, .7), wide=3)
               + ink("M-33-17Q0-25 33-17", SKY, 4) + shape("M-7 2V-17H7V2Z", FLAME, BROWN, wide=2.4) + ink("M3-44V-54", HAIR, 5), s)


WAY = [(596, 232), (548, 204), (500, 214), (452, 240), (404, 226), (356, 196), (308, 204), (262, 232), (214, 246)]


def chart():
    """The way from Mongolia to Germany as a painted map, 760 by 330; it is not to scale."""
    sheet = "M10 14Q380 4 750 14L756 318Q380 310 4 318Z"
    river = curve([(470, 330), (486, 292), (440, 268), (430, 246), (474, 222), (462, 196), (480, 172)])
    out = [f'<path d="{sheet}" fill="#f3e3ba"/>', grain(sheet, fade("#b98a4e", 0, 330, 0, 170, .7)), grain(sheet, fade("#8dbcbb", 0, 0, 0, 120, .9))]
    out += [peak(x, 158, w, h, stone, seed, snow) for x, w, h, stone, seed, snow in ((520, 90, 70, "gold", 5, 0), (718, 110, 88, "indigo", 3, 0), (574, 120, 104, "crimson", 4, 0), (656, 140, 124, "violet", 7, .28))]
    out += [hill(x, y, w, h) for x, y, w, h in ((330, 160, 190, 46), (450, 164, 170, 38), (240, 166, 150, 34), (70, 166, 200, 40), (690, 188, 210, 34), (560, 186, 170, 24))]
    out += [fir(x, y, s) for x, y, s in ((36, 172, .8), (62, 180, .95), (100, 172, .8), (128, 184, 1), (168, 176, .85), (204, 184, .9), (28, 236, 1.1), (56, 262, 1.2), (34, 298, 1.3), (252, 300, 1.1))]
    out += [ink(river, DEEP, 15) + ink(river, "#4f9fb0", 9.4) + ink(river, CREAM, 1.8, 'stroke-dasharray="26 18"'), house(116, 236, .95), house(168, 224, .85), house(150, 268, 1.05), house(208, 276, 1)]
    out += [put(x, y, camel(FLAME if i else OCHRE, RUST if i else FLAME, saddle=bool(i)), .15, flip=False) for i, (x, y) in enumerate(((290, 292), (342, 298)))]
    out += [small_ger(648, 246, 1), small_ger(706, 274, .84), put(596, 300, horse(.1, *DUN), .42), put(548, 296, horse(.5, *BAY), .46)]
    # a compass with a lily for the north
    out += [put(384, 66, "".join(ink(f"M0 0L{26 * sin(k / 8):.0f} {-26 * cos(k / 8):.0f}", BROWN, 2) for k in range(8)) + shape("M0-34L7-7L30 0L7 7L0 26L-7 7L-30 0L-7-7Z", OCHRE, BROWN, fade(RUST, 10, 20, -4, -10, .8), wide=2.8) + shape(ring(0, 0, 7, 7), RUST, BROWN, wide=2.4))]
    return inside(sheet, *out) + ink(sheet, BROWN, 4) + "".join(shape(box(-6, y, 772, 13), WOOD, BROWN, fade(BROWN, 0, y + 13, 0, y, .7), wide=4) for y in (4, 314))


def on_the_wall(on):
    """The same map from afar; the way lights up when it is looked at."""
    flags = "".join(ink(f"M{x} {y}V{y - 46}", HAIR, 7) + shape(f"M{x} {y - 46}L{x + 34} {y - 36}L{x} {y - 24}Z", RUST, HAIR, wide=4) for x, y in (WAY[0], WAY[-1])) if on else ""
    return put(6, 6, chart() + ink(curve(WAY), RUST if on else BROWN, 9, 'stroke-dasharray="20 18"' + ("" if on else ' opacity=".6"')) + flags, .25)


def table(on):
    """The low table with the laptop, a bowl of tea and some aaruul. The screen wakes up when it is looked at."""
    top = "M24 116H300L322 146H2Z"
    out = [ink("M26 150L18 194M298 150L306 194", BROWN, 19) + ink("M26 150L18 192M298 150L306 192", FLAME, 10), shape("M2 146H322V172H2Z", FLAME, BROWN, fade(RUST, 0, 172, 0, 148, .8), wide=4.6), hammers(16, 152, 296, 14, ORNAMENT, 3),
           shape(top, "#cf5a2c", BROWN, fade(RUST, 320, 146, 60, 116, .8), wide=4.6)]
    lid, glass = "M70 10H226L230 112H66Z", "M80 20H216L219 101H77Z"
    out += [shape(lid, SLATE, HAIR, fade(HAIR, 228, 112, 90, 20, .7), wide=4.4)]
    if on:
        candles = "".join(ink(f"M{x} {y - 9}V{y + h + 9}", HAIR, 2) + f'<path d="M{x - 4.5} {y}h9v{h}h-9z" fill="{tone}" stroke="{HAIR}" stroke-width="1.8"/>' for x, y, h, tone in ((94, 66, 18, "#3f8f99"), (108, 60, 14, FLAME), (122, 52, 20, "#3f8f99"), (136, 48, 13, "#3f8f99"), (150, 52, 12, FLAME)))
        out += [shape(glass, "#f8edd2", HAIR, wide=3), inside(glass, '<path d="M150 58L222 22V92Z" fill="#f0b03a" opacity=".55"/>', ink("M77 84H219M77 40H219", "#d9c08c", 1.8), candles, ink("M150 56Q190 52 220 36", RUST, 4))]
    else:
        out += [shape(glass, "#24454f", HAIR, fade("#0f2b34", 200, 100, 100, 30, .9), wide=3), ink("M92 32L112 24M94 46L136 28", "#6ba3a6", 3)]
    keys = "M66 112H230L246 134H50Z"
    out += [shape(keys, "#8b999d", HAIR, fade(SLATE, 240, 134, 80, 112, .8), wide=4), ink("M70 119H226M66 126H230", HAIR, 2.6, 'stroke-dasharray="8 4"')]
    bowl = shape(parts([(-20, -9), (-13, 9), (0, 12), (13, 9), (20, -9)], [(20, -9), (0, -5), (-20, -9)]), CREAM, DEEP, fade("#8fb4c4", 18, 10, -4, -4, .8), wide=3.2) + shape(ring(0, -9, 20, 5), "#e9d2a0", DEEP, wide=2.4) + ink("M-11 3Q0 8 11 3", SKY, 3)
    out += [put(276, 128, bowl), put(30, 134, piece(1, 1, 3), .17), put(40, 126, piece(2, 2, 2), .17, -8)]
    return "".join(out)


def stove(t, boiling):
    """The hearth in the middle. Its pot begins to boil when somebody puts wood on the fire."""
    iron = parts([(24, 92), (88, 84), (152, 92)], [(152, 92), (146, 184)], [(146, 184), (30, 184)], [(30, 184), (24, 92)])
    pipe = "M118 90V-10"
    big = 1.35 if boiling else 1
    flame = lambda x, tone, k: shape(parts([(x - 11, 166), (x - 12, 152), (x + 4 * sin(t + k), 166 - (30 + 5 * sin(2 * t + k)) * big)], [(x + 4 * sin(t + k), 166 - (30 + 5 * sin(2 * t + k)) * big), (x + 12, 152), (x + 11, 166)]), tone, RUST, wide=2.2)
    out = [ink(pipe, HAIR, 27), ink(pipe, SLATE, 17), ink("M105 34H131", HAIR, 4.4), ink("M44 184V200M132 184V200", HAIR, 9), shape(iron, SLATE, HAIR, fade(HAIR, 152, 184, 60, 96, .9), wide=5), ink("M28 104Q88 97 148 104", HAIR, 3.4),
           shape("M54 120H122V168H54Z", "#3a2420", HAIR, wide=4.4), flame(72, FLAME, 0), flame(104, FLAME, .4), flame(88, OCHRE, .7)]
    rattle = 3 * sin(2 * t) if boiling else 0
    pot = parts([(28, 62), (32, 84), (62, 92)], [(62, 92), (92, 84), (96, 62)], [(96, 62), (62, 67), (28, 62)])
    out += [shape(pot, "#7a4a28", HAIR, fade(HAIR, 94, 90, 44, 66, .9), wide=4.4), put(62, 58 - (4 if boiling else 0), shape(curve([(-36, 4), (-22, -8), (0, -12), (22, -8), (36, 4), (0, 8)], True), "#b98a4e", HAIR, fade(BROWN, 30, 6, -10, -6, .8), wide=4) + shape(ring(0, -15, 6, 5), RUST, HAIR, wide=3), turn=rattle)]
    if boiling:
        for k in range(3):
            up = (t + k / 3) % 1
            line = [(38 + k * 24 + 6 * sin(up + j * .13 + k * .3), 46 - up * 22 - j * 7) for j in range(5)]
            out.append(ink(curve(line), "#fbf5e6", 7, f'opacity="{.95 * math.sin(math.pi * min(1, up + .08)):.2f}"'))
    return "".join(out)


def airag(t):
    """Khokhuur, the leather bag for mare's milk. Whoever comes in gives it a stir."""
    push = 13 * cos(t)
    d = curve([(-40, -150), (40, -150), (54, -100), (72, -30), (44, 6), (-44, 6), (-72, -30), (-54, -100)], True)
    paddle = f"M8-142L20 {-262 + push:.1f}"
    return put(84, 292, ink("M-36-156L-52-236M36-156L50-236", HAIR, 5.4) + ink(paddle, BROWN, 15) + ink(paddle, OCHRE, 8) + ink(f"M4 {-258 + push:.1f}L36 {-254 + push:.1f}", BROWN, 13) + ink(f"M6 {-258 + push:.1f}L34 {-254 + push:.1f}", OCHRE, 6)
               + shape(d, "#8a4a26", HAIR, fade("#4a2413", 70, 6, 0, -80, .9), wide=5) + horns(0, -58, 32, "#e2ae5e", 4.6) + ink("M-42-146Q0-134 42-146", "#e2ae5e", 5.4) + ink(curve([(-60, -20), (-30, -8), (0, -4), (30, -8), (60, -20)]), "#e2ae5e", 4))


def kid(frame):
    """A kid goat, born early in spring, keeps warm by the stove: 0 and 1 asleep, 2 and 3 awake."""
    line, breath, awake = "#5a4030", 2.4 if frame == 1 else 0, frame > 1
    mat = ring(92, 118, 88, 22)
    body = curve([(24, 108), (18, 84 - breath), (40, 64 - breath), (78, 58 - breath), (112, 68 - breath), (128, 92), (120, 114), (76, 122), (36, 120)], True)
    legs = ink(curve([(98, 108), (74, 122), (46, 119)]), line, 15) + ink(curve([(98, 108), (74, 122), (46, 119)]), "#e4d3ac", 9) + ink("M48 119L40 118", HAIR, 11)
    face = parts([(-20, -2), (-10, -20), (10, -20), (26, -4), (36, 8)], [(36, 8), (34, 18), (16, 19), (-8, 16), (-20, -2)])
    ear = parts([(-8, -14), (-26, -14), (-36, 0)], [(-36, 0), (-20, 4), (-8, -4)], [(-8, -4), (-8, -14)])
    eye = shape(ring(8, -5, 4.6, 5), "#e8b13c", line, wide=2.2) + f'<circle cx="9" cy="-5" r="2.2" fill="{HAIR}"/>' if awake else ink(curve([(2, -5), (8, -1), (14, -5)]), line, 3)
    mouth = ink("M34 14L22 12", line, 2.6) if frame < 3 else shape(parts([(34, 12), (20, 11)], [(20, 11), (24, 22), (33, 19)], [(33, 19), (34, 12)]), "#8e2f24", line, wide=2.4)
    horn = "".join(ink(f"M{x} -20Q{x - 3} -30 {x - 9} -33", line, 6.4) + ink(f"M{x} -20Q{x - 3} -30 {x - 9} -33", "#c99655", 2.6) for x in (0, 7))
    head = horn + shape(face, WOOL, line, fade("#d9a679", 34, 14, 12, -4, .9), wide=3.6) + shape(ear, "#ecd9b2", line, wide=3) + eye + mouth + grain(ring(16, 6, 8, 6), spot("#d2694a", 16, 6, 9, .8))
    neck = shape(parts([(102, 76), (112, 48), (128, 38)], [(128, 38), (142, 54), (130, 96)], [(130, 96), (112, 100), (102, 76)]), WOOL, line, fade(SHADE, 0, 100, 0, 50, .8), wide=3.6) if awake else ""
    locks = "".join(f'<path d="{blade((x, y - breath), (x - 7, y + 20 - breath), 6, 3)}" fill="{SHADE}" opacity=".9"/>' for x, y in ((40, 78), (58, 70), (78, 72), (98, 78), (50, 94), (86, 90)))
    tail = shape(parts([(24, 84), (8, 76), (6, 62)], [(6, 62), (18, 66), (32, 74)], [(32, 74), (24, 84)]), WOOL, line, wide=3)
    return (shape(mat, "#c4453c", "#48121a", fade("#7c1f26", 0, 140, 0, 104, .9), wide=4) + ink(ring(92, 118, 76, 16), OCHRE, 3) + tail + shape(body, WOOL, line, fade(SHADE, 0, 124, 0, 74, .95), wide=4) + locks + legs + neck
            + (put(140, 36, head, turn=-6 if frame == 3 else 0) if awake else put(128, 104, head, turn=12)))


SIDES = 4


def bone(side):
    """Shagai, the ankle bone of a sheep, on one of its four sides: horse, camel, sheep, goat."""
    d = (curve([(-24, -6), (-20, -17), (-8, -13), (0, -8), (9, -14), (21, -16), (24, -5), (20, 13), (8, 15), (0, 10), (-9, 15), (-21, 12)], True), curve([(-24, -10), (-10, -16), (8, -10), (22, -14), (25, 0), (16, 13), (2, 9), (-12, 15), (-25, 6)], True),
         curve([(-25, -4), (-18, -17), (0, -21), (18, -17), (25, -3), (20, 13), (0, 17), (-20, 13)], True), curve([(-25, -6), (-17, -18), (-2, -12), (15, -19), (25, -5), (21, 12), (6, 16), (-8, 13), (-22, 14)], True))[side]
    mark = (ink(curve([(-13, 0), (-5, -5), (3, 3), (13, -2)]), "#a8864e", 3.4), ink(curve([(-14, -2), (0, 3), (14, -4)]), "#a8864e", 3.4), ink(curve([(-12, -4), (0, -9), (12, -4)]), "#c9b48a", 3), shape(ring(0, 0, 11, 7), "#c9b48a", "#a8864e", wide=2.6))[side]
    return put(32, 26, shape(d, "#fbf1d8", "#6d5532", fade("#cbb283", 22, 14, -8, -8, .9), wide=4) + mark)


def leaf_of_the_door(way):
    """One wing of the door."""
    d = box(6, 6, 288, 738)
    panel = lambda y, h: shape(box(40, y, 220, h), "#e07c34", OCHRE, fade(RUST, 260, y + h, 100, y, .8), wide=6) + inside(box(40, y, 220, h), horns(150, y + h / 2, 74, ORNAMENT, 9), *(ink(curve(spiral(150 + a * 78, y + h / 2 + b * (h / 2 - 42), 24, 1.2, 0 if a < 0 else math.pi, -a)), SKY, 8) for a in (-1, 1) for b in (-1, 1)))
    knob = 262 if way < 0 else 38
    return (shape(d, "#cf5a2c", BROWN, fade(RUST, 0, 744, 0, 200, .9), wide=9) + hammers(30, 26, 250, 26, ORNAMENT, 5) + panel(74, 280) + panel(386, 280) + hammers(30, 694, 250, 26, ORNAMENT, 5)
            + shape(ring(knob, 372, 17, 17), "#e8b13c", BROWN, fade(RUST, knob + 14, 386, knob - 4, 364, .8), wide=5))


LAYERS = {
    "room": room, "crown": crown, "fiddle": lambda: (180, 340, [fiddle(on) for on in (False, True)]), "shelf": lambda: (190, 330, [shelf(on) for on in (False, True)]),
    "map": lambda: (202, 96, [on_the_wall(on) for on in (False, True)]), "table": lambda: (326, 204, [table(on) for on in (False, True)]),
    "stove": lambda: (170, 206, [stove(i / 4, boiling) for boiling in (False, True) for i in range(4)]), "airag": lambda: (168, 306, [airag(i / 4) for i in range(4)]),
    "kid": lambda: (190, 146, [put(0, 0, kid(i)) for i in range(4)]), "bones": lambda: (64, 52, [bone(side) for side in range(SIDES)]),
    "door": lambda: (300, 750, [leaf_of_the_door(way) for way in (-1, 1)]), "way": lambda: (776, 340, put(8, 4, chart())),
}

if __name__ == "__main__":
    paint({f"ger/{name}": layer for name, layer in LAYERS.items()}, [f"ger/{name}" for name in sys.argv[1:]], 1.4)
