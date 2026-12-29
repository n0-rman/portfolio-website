#!/usr/bin/env python3
"""Paints Steppe Explorer in the manner of the wallpaper (tools/paint.py): desktop/art/steppe/*.webp.

    python tools/steppe.py                 all of it
    python tools/steppe.py things medal    only these: things, ground, chart, medal

The land is seen from above and what stands on it from the front, as on the old painted maps of a day in Mongolia. This file decides where
everything is; `things` and `ground` write that down for the game in desktop/games/steppe/land.js.
"""
import itertools, json, math, random, sys

from camp import BLACK, BLUE, HAIR, RED_ONE, SKIN, WHITE, cart, cos, cow, ger, horse_line, limb, sin, walker
from ger import fiddle, horns, ring
from race_riders import LEAP, footfall, horse as racer
from PIL import ImageDraw, ImageFilter
from paint import (BROWN, CREAM, DEEP, FLAME, LEAF, OCHRE, OLIVE, PINE, ROOT, RUST, SKY, SLATE, Chrome, Image,
                   blade, camel, clear, cloud, curve, curve_at, defs, fade, grain, ink, inside, khadag, mound, ovoo, pack, paint, parts, peak, put, ribbon, shape, sheet, spot, tuft)
from race_things import FIELD, FOLK, disc, goat, ground, mounted, nag, poly, sheep
from room import bone

WIDE, HIGH, TOP, SHARP = 2720, 2040, -960, 1.6              # beyond the mountains, north of 0, lies the taiga in the snow
ACROSS, DOWN = 4, 6                                         # the ground is cut into so many pictures
NORTH = 262                                                 # about here stand the mountains

# the river from the mountains to the west: x, y, half its width; and where one can ride through it
RIVER = [(1566, 236, 9), (1530, 330, 25), (1590, 470, 31), (1650, 600, 34), (1570, 730, 36), (1410, 830, 38), (1340, 960, 40), (1390, 1090, 40), (1290, 1200, 42), (1080, 1262, 44),
         (850, 1250, 44), (630, 1318, 46), (390, 1392, 47), (170, 1372, 48), (-70, 1420, 50)]
FORDS = [(1632, 640), (965, 1258)]
# the only way into the snow: a ridge between two abysses, straight to the north; its middle, half of what one can walk on, and half of what one sees of it
RIDGE, STEP, BRIM = 470, 58, 88
ROCKS = [("boulder-0", 430, 236), ("boulder-1", 512, 160), ("white-boulder-0", 428, 84), ("white-boulder-1", 512, 8), ("white-boulder-2", 430, -64)]

SPOTS = {
    "start": (905, 968), "grandma": (985, 905), "herder": (700, 985), "girl": (1165, 985), "musician": (2050, 985), "camels": (1215, 1600), "cameleer": (1090, 1562), "hunter": (205, 905), "reindeer": (470, -372),
    "ovoo": (1175, 610), "spring": (775, 470), "rocks": (120, 1235), "deer": (1885, 470), "man": (2430, 1075), "takhi": (2330, 385), "eggs": (2290, 1690), "dunes": (560, 1690),
    "stallion": (2215, 745), "leopard": (1212, -566), "bin": (185, 1790), "sign": (1690, 1370),
}
KIDS = [(300, 660), (1385, 395), (455, 1235)]
BONES = [(1040, 735), (612, 640), (236, -540), (1445, 545), (820, 1140), (335, 1085), (1790, 640), (2560, 870), (2080, 1235), (1500, 1770), (2545, 1840), (820, 1830)]
PATHS = [[(905, 960), (700, 1010), (430, 960), (240, 930)], [(905, 960), (1000, 780), (1140, 690)], [(700, 980), (640, 740), (720, 560), (560, 480), (490, 400), (470, 330), (486, 290), (502, 236), (470, 198), (438, 160), (470, 122), (502, 84), (470, 46)], [(905, 960), (1165, 1005), (1040, 1150), (965, 1258), (960, 1420), (1120, 1590)],
         [(1140, 690), (1400, 650), (1632, 640), (1830, 700), (2050, 1000), (2300, 1060), (2430, 1090)], [(1830, 700), (1885, 500)], [(2050, 1000), (1900, 1210), (1690, 1390), (1400, 1500), (1140, 1590)], [(1690, 1390), (1960, 1580), (2230, 1690)],
         [(960, 1420), (760, 1560), (580, 1700)], [(1830, 700), (2040, 590), (2150, 480), (2290, 420)]]
TRAIL = [(470, 198), (438, 160), (470, 122), (502, 84), (470, 46), (438, 8), (470, -28), (502, -64), (482, -130), (470, -220), (470, -345)]      # in the snow
LAKE = (858, -330, 168, 66)


def banks(line):
    """The left and the right bank of a line with half its width at every point."""
    left, right = [], []
    for i, (x, y, half) in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        long = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / long * half, (b[0] - a[0]) / long * half
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    return left, right


def rounded(line):
    """The same closed line with three points for one, so that it bends."""
    out = []
    for i in range(len(line)):
        a, b, c, d = (line[(i + k) % len(line)] for k in (-1, 0, 1, 2))
        out += [tuple(round(((2 * q) + (v - p_) * t + (2 * p_ - 5 * q + 4 * v - w) * t * t + (3 * q - p_ - 3 * v + w) * t ** 3) / 2) for p_, q, v, w in zip(a, b, c, d)) for t in (0, .34, .67)]
    return out


# where the land ends, once round: the west side of the ridge, the snow, the east side, and then the great land from its north to its west
EDGE = rounded([
    *((RIDGE - STEP + (3 if k % 2 else -2), 318 - 83 * k) for k in range(6)), (350, -124), (250, -116), (160, -190), (104, -330), (168, -450), (120, -580), (250, -676), (430, -636), (610, -700), (800, -650), (960, -706), (1130, -672), (1290, -640), (1310, -540), (1196, -468), (1262, -350), (1200, -214), (1050, -150), (900, -104), (740, -126), (590, -124), *((RIDGE + STEP + (3 if k % 2 else -2), -97 + 83 * k) for k in range(6)),
    (620, 312), (720, 316), (800, 326), (930, 304), (1080, 272), (1250, 296), (1400, 276), (1500, 262), (1640, 262), (1760, 322), (1900, 330), (2060, 284), (2250, 274), (2420, 296), (2520, 350), (2574, 452), (2530, 560), (2600, 700), (2618, 880), (2520, 960), (2508, 1130), (2612, 1220), (2570, 1370), (2470, 1440), (2540, 1530), (2624, 1640), (2596, 1800), (2500, 1892),
    (2300, 1862), (2100, 1906), (1900, 1850), (1700, 1906), (1500, 1828), (1300, 1786), (1150, 1840), (950, 1904), (700, 1884), (420, 1906), (200, 1868), (90, 1790), (80, 1650), (120, 1540), (72, 1470), (62, 1300), (76, 1130), (40, 1000), (26, 800), (110, 700), (196, 590), (120, 480), (96, 380), (180, 312), (300, 306)])


def in_land(x, y):
    odd = False
    for (ax, ay), (bx, by) in zip(EDGE, [*EDGE[1:], EDGE[0]]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            odd = not odd
    return odd


S = .6                                                      # people are drawn 110 high


# ---------- people ----------
FOX = dict(FOLK["wine"], coat="#4a4a52", dark="#26262e", sash="#c4532c", trim="#c9a05a", head="#d8842f", line="#1a1a20", kind="fox")
WHO = {
    "grandma": dict(FOLK["violet"], head="#f0e0bc", kind="woman", old=True), "herder": dict(FOLK["olive"], kind="man", head="#3a5a78"), "girl": FOLK["girl"], "musician": dict(FOLK["wine"], kind="man"),
    "cameleer": dict(FOLK["gold"], kind="woman", head="#3f8d74"), "hunter": FOX, "reindeer": dict(FOLK["teal"], kind="man", head="#7a4a28"),
}


def bonnet(who, y, back):
    """The head from the front or from behind, and what is on it."""
    line, tone, kind = who["line"], who["head"], who["kind"]
    old = who.get("old")
    skin = shape(ring(0, y, 12.5, 13), SKIN, line, wide=2.8)
    looks = "" if back else (ink(f"M-6 {y}q2-2.500 4 0M2 {y}q2-2.500 4 0", HAIR, 2) if old else f'<circle cx="-4.6" cy="{y}" r="1.9" fill="{HAIR}"/><circle cx="4.6" cy="{y}" r="1.9" fill="{HAIR}"/>') + "".join(grain(ring(x, y + 5, 4, 3), spot("#c9472c", x, y + 5, 5, .9)) for x in (-7, 7)) + ink(f"M-3 {y + 7}Q0 {y + 9} 3 {y + 7}", line, 1.8)
    if kind == "woman":
        out = shape(ring(0, y - 1, 15.5, 16), tone, line, fade(line, 10, y + 14, -4, y - 6, .5), wide=2.8)
        return out + (shape(poly((-9, y + 8), (9, y + 8), (0, y + 25)), tone, line, wide=2.4) if back else shape(ring(0, y + 1, 10.5, 11.5), SKIN, line, wide=2.2) + looks + shape(ring(0, y + 15, 5, 3.6), tone, line, wide=2.2))
    if kind == "child":
        tails = "".join(shape(curve([(x * 10, y - 6), (x * 21, y - 8), (x * 23, y + 6), (x * 15, y + 4)], True), HAIR, None) + f'<circle cx="{x * 13}" cy="{y - 5}" r="3" fill="{tone}"/>' for x in (-1, 1))
        crown = shape(ring(0, y - 1, 13, 14) if back else curve([(-13, y + 1), (-12, y - 10), (0, y - 15), (12, y - 10), (13, y + 1), (6, y - 6), (-6, y - 6)], True), HAIR, None)
        return tails + skin + looks + crown
    hair = shape(ring(0, y + 1, 13, 13), HAIR, line, wide=2.4) if back else skin
    if kind == "fox":
        flaps = "".join(shape(curve([(x * 9, y - 8), (x * 18, y - 2), (x * 17, y + 13), (x * 9, y + 10)], True), tone, "#5a2f12", wide=2.4) for x in (-1, 1))
        return hair + looks + flaps + shape(curve([(-17, y - 5), (-13, y - 17), (0, y - 23), (13, y - 17), (17, y - 5), (0, y - 9)], True), tone, "#5a2f12", fade("#7a3a10", 12, y, -4, y - 20, .8), wide=2.8)
    return (hair + looks + shape(parts([(-13, y - 7), (-8, y - 19), (0, y - 31)], [(0, y - 31), (8, y - 19), (13, y - 7)], [(13, y - 7), (-13, y - 7)]), tone, line, wide=2.6)
            + shape(curve([(-17, y - 6), (0, y - 12), (17, y - 6), (16, y - 1), (0, y - 5), (-16, y - 1)], True), "#7a4a28", HAIR, wide=2.4) + f'<circle cx="0" cy="{y - 32}" r="3" fill="{RUST}"/>')


def front(who, t=0.0, back=False, hands=None, held="", boots=True):
    """Somebody who looks at us, or walks away from us, at the time t of a step pair; 110 high, on y = 0. `held` is drawn before the hands."""
    line, coat, dark, step = who["line"], who["coat"], who["dark"], sin(t)
    up = 1.6 * abs(cos(t)) if hands is None else 0
    feet = "".join(shape(parts([(x - 6, -19 - high), (x - 8, -2 - high)], [(x - 8, -2 - high), (x + 8, -2 - high)], [(x + 8, -2 - high), (x + 6, -19 - high)]), "#4a2a1c", HAIR, wide=2.6) for x, high in ((-8, 7 * max(0, step)), (8, 7 * max(0, -step)))) if boots else ""
    robe = parts([(-14, -84), (-17, -56), (-23, -12)], [(-23, -12), (0, -8), (23, -12)], [(23, -12), (17, -56), (14, -84)], [(14, -84), (0, -90), (-14, -84)])
    body = shape(robe, coat, line, fade(dark, 24, -10, -6, -60, .95), wide=3) + inside(robe, ink("M-26-15Q0-10 26-15", who["trim"], 4.4), ink("M-22-54Q0-48 22-54", who["sash"], 9), "" if back else ink(curve([(-2, -90), (3, -80), (13, -74), (14, -56)]), who["trim"], 3.6)) + ink("M-17-58Q0-53 17-58M-17.500-50Q0-45 17.500-50", line, 1.8)
    left, right = hands or ((-21, -46 + 6 * step), (21, -46 - 6 * step))
    arms = "".join(limb([(x * 13, -79), ((x * 13 + hand[0]) / 2 + x * 5, (-79 + hand[1]) / 2 + 3), hand], 9.4, coat, line) + f'<circle cx="{hand[0]}" cy="{hand[1]:.1f}" r="4.8" fill="{SKIN}" stroke="{line}" stroke-width="2.4"/>' for x, hand in ((-1, left), (1, right)))
    return feet + put(0, -up, (arms + body if back else body + held + arms) + bonnet(who, -99, back))


COURSER = dict(coat=RED_ONE[0], dark=RED_ONE[1], far="#9c4319", line=BROWN, mane=RED_ONE[2], hair=HAIR, hoof="#3a2618", tack="#5e2a14", rein="#5e2a14", felt=RUST, trim=OCHRE)
STANDS = ((0, 40, 0), -14), ((0, 40, -4), -34), ((0, 40), 47, (3, -5)), ((0, 40), 38, (0, -5))


def rider(view, t):
    """On the brown horse: from the side (to the left, in the leap of the race), standing, from the front, from behind."""
    coat, dark, hair = RED_ONE
    if view in ("side", "stand"):
        pose, legs = (LEAP[round(t * 8)], footfall(round(t * 8))) if view == "side" else ((1, 0, 0, 48, 50), STANDS)
        rise, pitch = pose[:2]
        running, _, _, bit = racer(COURSER, pose, t, legs, .7 if view == "side" else 0)
        seat = (2, -7 - rise)
        return put(0, 0, running, flip=True) + put(*seat, mounted(RED_ONE, FOLK["blue"], cheer=False, under=" ", bit=(-bit[0] - seat[0], bit[1] - seat[1])), turn=round(pitch * .5 + (7 if view == "side" else 0), 1))
    beat, back = sin(t), view == "back"
    legs = "".join(limb([(x, -34), (x + x * .1, -6 - high)], 8, dark if back else coat, BROWN) + ink(f"M{x - 4} {-3 - high}h8", HAIR, 6) for x, high in ((-10, 9 * max(0, beat)), (10, 9 * max(0, -beat))))
    chest = shape(ring(0, -44, 19, 21), coat, BROWN, fade(dark, 0, -22, 0, -56, .9), wide=3.2)
    boots = "".join(limb([(x * 13, -68), (x * 25, -54), (x * 25, -40)], 10, BLUE["dark"], BLUE["line"]) + shape(parts([(x * 25 - 6, -44), (x * 25 - 7, -29)], [(x * 25 - 7, -29), (x * 25 + 7, -29)], [(x * 25 + 7, -29), (x * 25 + 6, -44)]), "#4a2a1c", HAIR, wide=2.6) for x in (-1, 1))
    man = put(0, -38 - 2 * abs(beat), front(BLUE, 0, back, ((-9, -52), (9, -52)), boots=False))
    if back:
        tail = shape(curve([(-5, -58), (-9, -36), (-6 + 4 * beat, -10), (2 + 4 * beat, -6), (8, -34), (5, -58)], True), hair, HAIR, wide=2.6)
        return legs + man + chest + boots + tail
    nod = 2 * beat
    head = (ink(f"M-9 {-92 + nod}L-11 {-103 + nod}M9 {-92 + nod}L11 {-103 + nod}", BROWN, 7) + ink(f"M-9 {-92 + nod}L-11 {-102 + nod}M9 {-92 + nod}L11 {-102 + nod}", coat, 3)
            + shape(curve([(-10, -88 + nod), (-9, -68 + nod), (-7, -50 + nod), (0, -45 + nod), (7, -50 + nod), (9, -68 + nod), (10, -88 + nod), (0, -95 + nod)], True), coat, BROWN, fade(dark, 0, -44, 0, -72, .8), wide=3)
            + shape(curve([(-5, -95 + nod), (5, -95 + nod), (4, -80 + nod), (0, -72 + nod), (-4, -80 + nod)], True), hair, None) + f'<circle cx="-7" cy="{-77 + nod}" r="1.9" fill="{HAIR}"/><circle cx="7" cy="{-77 + nod}" r="1.9" fill="{HAIR}"/>' + ink(f"M-3 {-51 + nod}v1M3 {-51 + nod}v1", HAIR, 2.6))
    return legs + man + boots + chest + head


def hunter():
    """Burkitshi: a coat of dark cloth, a hat of fox fur, and the eagle on the thick glove."""
    eagle = (shape(parts([(0, 0), (-13, -14), (-12, -34), (-2, -46)], [(-2, -46), (10, -38), (13, -16), (9, 14)], [(9, 14), (0, 0)]), "#5e3a22", "#24140c", fade("#24140c", 10, 6, -4, -30, .8), wide=2.8)
             + shape(curve([(-8, -44), (-6, -55), (3, -57), (8, -48), (4, -40), (-4, -39)], True), "#c08a3e", "#24140c", wide=2.4) + shape("M-7-50L-15-46L-7-43Z", OCHRE, "#24140c", wide=2) + f'<circle cx="-2" cy="-50" r="1.7" fill="{HAIR}"/>' + ink("M-6-30Q-2-18-6-8M2-32Q6-18 3-4", "#8a5a34", 2.4))
    return front(FOX, hands=((-31, -70), (20, -47)), held=limb([(-24, -68), (-34, -72)], 13, "#8a5a34", "#3a1f10") + put(-34, -76, eagle))


def musician(playing):
    """He sits on the grass, the morin khuur between his knees."""
    who = WHO["musician"]
    knees = parts([(-15, -58), (-33, -18), (-36, -2)], [(-36, -2), (0, 3), (36, -2)], [(36, -2), (33, -18), (15, -58)], [(15, -58), (-15, -58)])
    robe = shape(knees, who["coat"], who["line"], fade(who["dark"], 34, 0, -10, -44, .95), wide=3) + inside(knees, ink("M-38-4Q0 1 38-4", who["trim"], 4))
    hand, x = lambda x, y: f'<circle cx="{x}" cy="{y}" r="4.8" fill="{SKIN}" stroke="{who["line"]}" stroke-width="2.4"/>', 26 - 9 * playing
    return (inside("M-80-200H80V-6H-80Z", put(0, 26, front(who, hands=((-20, -78), (x, -46)), boots=False))) + robe + put(-9, -3, fiddle(), .52, turn=-7)
            + ink(f"M{x} -18L{x - 50} -25", BROWN, 4) + ink(f"M{x} -15L{x - 50} -22", CREAM, 1.6) + hand(-20, -54) + hand(x, -19))


# ---------- animals ----------
def deer(graze):
    """Reindeer, looking to the left."""
    coat, dark, line = "#a89684", "#6b5a4c", "#3d3028"
    legs = "".join(ink(f"M{x}-36L{x + 1}-2", line, 8) + ink(f"M{x}-36L{x + 1}-3", tone, 4) for x, tone in ((-18, dark), (24, dark), (-26, coat), (32, coat)))
    body = curve([(-32, -58), (-10, -62), (18, -61), (36, -58), (40, -44), (28, -33), (0, -31), (-26, -34), (-35, -46)], True)
    antler = "".join(ink(curve(p), line, 6) + ink(curve(p), "#d9c39a", 2.8) for p in ([(0, 0), (12, -14), (12, -34), (0, -48)], [(12, -22), (22, -30), (24, -40)], [(9, -8), (-4, -14), (-10, -24)], [(11, -36), (20, -46)]))
    head = put(0, 0, antler) + shape(curve([(6, -4), (-6, -6), (-20, 4), (-30, 13), (-26, 20), (-12, 16), (2, 12)], True), coat, line, fade(dark, -28, 18, -6, 0, .7), wide=2.8) + ink("M4-1L15-6", line, 5) + f'<circle cx="-9" cy="3" r="1.8" fill="{HAIR}"/>'
    neck = [(-22, -56), (-42, -50), (-52, -28), (-44, -22), (-34, -38), (-22, -36)] if graze else [(-20, -58), (-36, -72), (-46, -78), (-50, -66), (-40, -50), (-24, -36)]
    return (legs + shape(body, coat, line, fade(dark, 0, -30, 0, -54, .85), wide=3) + shape(curve([(38, -56), (46, -52), (42, -44)], True), CREAM, line, wide=2) + shape(curve(neck, True), "#d8ccba", line, wide=2.8)
            + put(*((-48, -30, head, .9, -34) if graze else (-46, -80, head, .9))))


def takhi(graze):
    """The wild horse: sand and white, dark legs, a brush of a mane."""
    return nag("#cfa05c", "#8a6234", "#3a2618", graze)


def leopard():
    """Irves, asleep: her tail is as long as she is."""
    coat, line = "#d9d6c8", "#4a4a4c"
    tail = [(52, -10), (76, -4), (92, -16), (84, -30), (70, -26)]
    body = curve([(-40, -8), (-34, -26), (-8, -36), (26, -36), (50, -24), (56, -6), (30, 0), (-20, 0)], True)
    spots = "".join(ink(ring(x, y, 4.6, 3.4, 7), "#5b5b60", 2.2) for x, y in ((-18, -22), (-4, -28), (10, -22), (24, -29), (36, -18), (2, -14), (20, -10), (44, -8), (-10, -8)))
    head = shape(curve([(-60, -4), (-62, -18), (-50, -27), (-36, -22), (-32, -8), (-42, 0)], True), coat, line, wide=2.8) + "".join(shape(ring(x, y, 4.4, 4.4, 7), coat, line, wide=2.2) for x, y in ((-57, -25), (-39, -25)))
    return (ink(curve(tail), line, 14) + ink(curve(tail), coat, 9) + ink("M66-7l4-5M80-6l5-5M90-20l-7-3", "#5b5b60", 3) + shape(body, coat, line, fade("#8f8d86", 0, 0, 0, -24, .8), wide=3) + spots + head
            + ink(curve([(-56, -14), (-53, -12), (-50, -14)]), HAIR, 2) + ink(curve([(-46, -14), (-43, -12), (-40, -14)]), HAIR, 2) + shape("M-51-9h5l-2.500 3z", "#c98a7a", None) + ink("M-54-22l2 2M-47-23v2M-41-22l-2 2", "#5b5b60", 2))


def calf():
    return put(0, 0, camel("#dfb06a", "#b07a3e", "#6d4424", saddle=False), .2)


# ---------- what stands on the land ----------
SNOW, SHADOW = "#f6f8f5", "#5d7690"


def snowed(d, y, w, deep):
    """Snow that lies on a shape from its top at y down to `deep` below, with a hem of its own."""
    hem = [(-w + 2 * w * k / 8, y + deep * (1 if k % 2 else .62)) for k in range(9)]
    cap = parts([(-w - 9, y - 40), (w + 9, y - 40)], [(w + 9, y - 40), hem[-1]], hem[::-1], [hem[0], (-w - 9, y - 40)])
    return inside(d, f'<path d="{cap}" fill="{SNOW}"/>', grain(cap, fade("#9dbccb", w, y + deep, -w * .1, y, .9)), ink(curve(hem), "#7ea9b8", 1.8))


def larch(seed, snow=False):
    r = random.Random(seed)
    high, wide = r.uniform(128, 160), r.uniform(29, 35)
    tone, dark = [("#5f9a42", "#24482e"), ("#4c8a44", "#1f4030"), ("#7aa545", "#2f5530")][seed % 3]
    if snow:
        tone, dark = [("#4f7f5e", "#1f4038"), ("#3f7058", "#183a38"), ("#5d8a66", "#254a40")][seed % 3]
    out = ground(0, -1, 34, *([SHADOW] if snow else [])) + ink(f"M0 0V{-high * .4}", BROWN, 11) + ink(f"M0-1V{-high * .4}", "#8a5a34", 6)
    for i in range(5):                                      # from the lowest branches up
        y, w = -high * (.16 + .15 * i), wide * (1 - .17 * i)
        hem = [(-w + 2 * w * k / 6, y + (5 if k % 2 else -1) + r.uniform(-2, 2) + 5 * (1 - abs(k - 3) / 3)) for k in range(7)]
        tier = parts([(0, y - high * .27), (-w * .42, y - high * .1), hem[0]], hem, [hem[-1], (w * .42, y - high * .1), (0, y - high * .27)])
        out += shape(tier, tone, None, fade(dark, w, y + 6, -w * .4, y - high * .2, .9)) + (snowed(tier, y - high * .27, w, high * .2) if snow else "") + ink(tier, PINE, 3)
    return out


def saxaul(seed):
    r = random.Random(seed)
    out, tufts = ground(0, -1, 40, "#8a5a2a", .6), ""
    for a in (-1.2, -.5, .15, .8, 1.35):
        x, y = 46 * math.sin(a) * r.uniform(.8, 1.1), -58 * math.cos(a * .8) * r.uniform(.8, 1.1)
        out += ink(curve([(0, 0), (x * .3 + r.uniform(-6, 6), y * .5), (x, y)]), BROWN, 8) + ink(curve([(0, 0), (x * .3, y * .5), (x, y)]), "#a07a52", 3)
        tufts += put(x, y + 9, tuft(0, 0, 30, seed + int(a * 10), ("#8c9a4a", "#6d8a45")), .8)
    return out + tufts


def boulder(seed, tones=("#a7a9b4", "#5c5a72", "#302e44"), snow=False):
    r, (light, dark, line) = random.Random(seed), tones
    w, h = r.uniform(38, 50), r.uniform(44, 66)
    d = poly(*[(round(x * w), round(-y * h)) for x, y in ((-1, 0), (-.94, .42), (-.55, .84), (-.1, 1), (.42, .9), (.86, .5), (1, 0))])
    ridge = f"M{-.1 * w:.0f} {-h:.0f}L{.08 * w:.0f} {-.58 * h:.0f}L{-.12 * w:.0f} {-.3 * h:.0f}L{.05 * w:.0f} 0"
    return ground(0, 0, w * 1.2, *([SHADOW] if snow else [])) + shape(d, light, None) + inside(d, f'<path d="{ridge}H{w + 9:.0f}V{-h - 9:.0f}Z" fill="{dark}" opacity=".72"/>', grain(d, fade(line, 0, 2, 0, -h * .7, .8))) + ink(ridge + f"M{.08 * w:.0f} {-.58 * h:.0f}L{.62 * w:.0f} {-.4 * h:.0f}", line, 2.2) + (snowed(d, -h, w, h * .5) if snow else "") + ink(d, line, 3.4)


# the ground, and the line along the crest of a hill in it
EARTH = {"snow": ("#e9f0f1", "#7f9cb4"), "wood": ("#4d8c44", PINE), "west": ("#a3a457", "#5a4a2c"), "meadow": ("#86b84f", PINE), "sand": ("#ecc878", "#8a4f26"), "red": ("#dc8a48", "#7c2a1c")}


def foothills(x, y, w, seed, tone, line):
    """Low hills in front of a mountain: nobody sees where it ends."""
    r, out = random.Random(seed), ""
    for t in (-.32, .32, 0):
        cx, a, b = x + w * (t + r.uniform(-.05, .05)), w * r.uniform(.22, .27), 9 + w * r.uniform(.05, .08)
        crest = [(cx - a, y + 7), (cx - a * .62, y - b * .62), (cx - a * .1, y - b), (cx + a * .55, y - b * .66), (cx + a, y + 7)]
        out += grain(ring(cx, y + 6, a * 1.05, 16), spot(tone, cx, y + 6, a * 1.05, 1)) + shape(curve(crest) + "Z", tone, None, fade(line, 0, y + 14, 0, y - b, .32)) + ink(curve(crest), line, 3)
    return out


def crag(seed, snow=0.0):
    return ground(0, 0, 80, *([SHADOW] if snow else [])) + peak(0, 2, 128, 128, ("violet", "bone", "indigo")[seed % 3], seed, snow) + foothills(0, 2, 128, seed, *(EARTH["snow"] if snow else EARTH["west"]))


def cliff(seed):
    """A stump of red sandstone in layers."""
    r, line = random.Random(seed), "#54191d"
    w, h = r.uniform(72, 92), r.uniform(84, 112)
    side = lambda way: [(way * w * (1 - .3 * k / 5) + way * (5 if k % 2 else -4), -h * k / 5) for k in range(6)]
    d = parts(side(-1), [side(-1)[-1], (0, -h - 7), side(1)[-1]], side(1)[::-1])
    layers = "".join(ink(curve([(-w, y + r.uniform(-3, 3)), (-w * .3, y + 5), (w * .3, y - 3), (w, y + 4)]), tone, wide) for y, tone, wide in ((-h * .2, "#a8431f", 7), (-h * .42, "#f0b070", 8), (-h * .6, "#a8431f", 5), (-h * .8, "#f0b070", 6)))
    return ground(0, 0, w * 1.15, "#7a3216") + shape(d, "#d9713a", None) + inside(d, layers, grain(d, fade("#7c2a1c", w, 0, -w * .2, -h * .6, .95))) + ink(d, line, 3.6)


def hump(seed, wide=250, high=74):
    """A green hill that is in the way."""
    top = [(-wide / 2, 0), (-wide * .36, -high * .42), (-wide * .16, -high * .9), (wide * .03, -high), (wide * .2, -high * .8), (wide * .38, -high * .34), (wide / 2, 0)]
    return ground(0, 0, wide * .5) + inside(f"M{-wide} {-high * 2}H{wide}V2H{-wide}Z", mound(top, 34, seed, "#b3c94e", wide=4))


def home(who):
    """Whose ger it is one sees from afar: the felt, the band under the roof, the door, and what is sewn on."""
    white, line = "#fbf4e2", BROWN
    row = lambda y, xs, size, tone, wide: "".join(horns(x, y, size, tone, wide) for x in xs)
    looks = {
        "grandma": dict(sign=row(-32, (-118, -70, 70, 118), 17, SKY, 4)),
        "herder": dict(felt="#d6c7a8", shade="#8a7652", band="#7a4a28", door="#3f8d74", wood="#1d5147", flap="#8a5a34", dark="#4a2a16", sign="".join(shape(poly((x, y), (x + a, y - 4), (x + a + 4, y + b), (x + 3, y + b + 3)), tone, "#5a4a3c", wide=2.2) + ink(f"M{x + 5} {y + 5}l{a - 6}-3M{x + 7} {y + b - 3}l{a - 6}-3", "#8a7652", 1.6, 'stroke-dasharray="4 4"') for x, y, a, b, tone in ((-104, -108, 30, 18, "#b79a6a"), (62, -122, 24, 16, "#e6dabc"), (84, -44, 30, 22, "#b79a6a")))),
        "musician": dict(band="#b8321f", door=SKY, wood="#174a70", flap="#b8321f", dark="#48121a", sign=row(-32, (-114, -66, 66, 114), 20, "#b8321f", 5) + row(-104, (-76, 76), 26, "#d9a23a", 5)),
        "cameleer": dict(felt="#efdcae", shade="#b98f52", band=OCHRE, door="#c4453c", wood="#7c1f26", flap="#d8762f", dark="#7a3312", sign=ink("M-150-30Q0-6 -30-10M150-30Q90-14 32-11", "#c98f3e", 5, 'stroke-dasharray="1 13"') + ink("M-148-46Q-90-30-32-28M148-46Q90-30 32-28", "#c4453c", 3.4)),
        "hunter": dict(felt="#cdc3b4", shade="#7f7264", band="#7a2030", door="#8e2f24", wood="#48121a", flap="#7a2030", dark="#3a0f16",
                       sign=ink("M-160-14Q-90 6-30 9M160-14Q90 6 30 9", "#7a2030", 9) + row(-34, (-126, -84, -46, 46, 84, 126), 19, "#7a2030", 5) + row(-104, (-84, -30, 30, 84), 24, "#2f2a30", 5)),
    }
    out = ger(4, **looks[who])
    if who == "hunter":                                     # a kiiz ui has a higher, rounder roof
        out = f'<g transform="scale(.96 1.2)">{out}</g>'
    if who == "herder":                                     # and power from the sun for lamp and telephone
        panel = poly((188, -44), (246, -52), (256, -14), (196, -6))
        out += ink("M224-30L232 6M196-8L190 6", line, 5) + shape(panel, "#2a4a80", "#16243c", fade("#16243c", 250, -10, 200, -40, .8), wide=3) + inside(panel, ink("M207-50L215 0M227-54L236 0M180-26L260-36", "#9fc0dc", 1.8))
    return ground(0, 6, 190) + out + ("" if who != "grandma" else put(-196, 4, shape(parts([(-17, -30), (-15, -6), (-9, 0)], [(-9, 0), (9, 0)], [(9, 0), (15, -6), (17, -30)], [(17, -30), (-17, -30)]), "#b8c4c6", "#2f3b40", fade("#5c6d74", 14, 0, -6, -24, .8), wide=3) + shape(ring(0, -30, 17, 5), white, "#2f3b40", wide=2.6)))


def orts():
    """The tent of the reindeer herders: poles, and canvas around them."""
    cone = parts([(-9, -128), (-38, -62), (-62, 0)], [(-62, 0), (0, 9), (62, 0)], [(62, 0), (38, -62), (9, -128)], [(9, -128), (-9, -128)])
    poles = "M-26-166L10-118M-8-172L2-118M12-172L-4-118M30-164L-10-118"
    return (ground(0, 2, 78, SHADOW) + ink(poles, BROWN, 7) + ink(poles, "#b8692c", 3) + shape(cone, "#efe2c2", "#5a4a3c", fade("#a08c68", 62, 0, -10, -60, .95), wide=4) + inside(cone, ink("M-3-128L-24 8M8-128L36 6", "#8d7a5a", 2.4))
            + shape(parts([(-2, -66), (-17, 6)], [(-17, 6), (14, 6)], [(14, 6), (-2, -66)]), "#4a3428", "#2a1b18", wide=3))


def stag():
    """A stag as the people of the Bronze Age cut it: a long beak, legs drawn up, antlers that roll along its back."""
    body = parts([(-26, -9), (-14, -8), (-7, -3), (4, -5), (17, -1)], [(17, -1), (16, 8), (7, 6), (-3, 9), (-9, 4), (-15, -3), (-26, -9)])
    antlers = "".join(ink(curve([(x, y), (x + 1, y - 9), (x + 8, y - 11), (x + 9, y - 5)]), CARVED, 2.6) for x, y in ((-13, -7), (-4, -5), (6, -6)))
    return f'<path d="{body}" fill="{CARVED}"/>' + antlers + ink("M-13-7L15-7", CARVED, 2.6)


CARVED = "#4f4038"


def deer_stone(seed):
    """Stags that fly up a pillar; above them a ring, below them a belt."""
    r = random.Random(seed)
    w, h = r.uniform(27, 30), r.uniform(136, 162)
    d = parts([(-w, 0), (-w * 1.04, -h * .5), (-w * .86, -h + 8)], [(-w * .86, -h + 8), (0, -h - 6), (w * .8, -h)], [(w * .8, -h), (w, -h * .5), (w * .96, 0)], [(w * .96, 0), (-w, 0)])
    stags = "".join(put(3, y, stag(), .98, turn=28) for y in (-h * .33, -h * .53, -h * .73))
    return ground(0, 0, 42) + shape(d, "#c9b9a2", "#3d3028", fade("#7a6858", w, 0, -w * .2, -h * .4, .85), wide=3.8) + inside(d, stags, ink(ring(0, -h * .91, 6, 6, 9), CARVED, 2.8), ink(f"M{-w} {-h * .1}H{w}M{-w} {-h * .16}H{w}", CARVED, 2.4))


def stone_man():
    line, tone = "#3f4648", "#a9aca2"
    body = parts([(-22, 0), (-25, -40), (-19, -72)], [(-19, -72), (0, -79), (19, -72)], [(19, -72), (25, -40), (22, 0)], [(22, 0), (-22, 0)])
    head = shape(curve([(-15, -78), (-17, -98), (-9, -113), (9, -113), (17, -98), (15, -78), (0, -70)], True), tone, line, fade(SLATE, 16, -76, -6, -100, .9), wide=3.6)
    return (ground(0, 0, 36) + shape(body, tone, line, fade(SLATE, 24, 0, -10, -50, .95), wide=3.8) + head + ink("M-10-100Q-5-104-2-100L-2-90L3-90M10-100Q6-103 3-100M-9-83Q0-88 9-83M-5-78H5M-7-96h3M5-96h3", line, 2.6)
            + ink(curve([(-20, -62), (-19, -46), (-6, -46)]), line, 3) + ink(curve([(20, -62), (19, -46), (6, -46)]), line, 3) + shape("M-7-58H7L4-44H-4Z", "#c9ccc0", line, wide=2.6) + ink("M-23-26H23", line, 3))


def drawings():
    """A dark rock with ibex, a hunter and a rider scratched into it."""
    d = poly((-74, 0), (-70, -46), (-46, -84), (-6, -94), (40, -86), (70, -50), (76, 0))
    ibex = lambda x, y, size: put(x, y, ink("M-9 0H8M-8 0V9M-4 0V8M4 0V8M8 0V9M-9 0L-14-7L-19-5", CREAM, 3) + ink(curve([(-14, -7), (-10, -17), (0, -15), (4, -7)]), CREAM, 2.8), size)
    man = ink("M0-10V4L-5 14M0 4L5 14M0-6L-12-7M0-6L8-1", CREAM, 3) + f'<circle cx="0" cy="-14" r="3.4" fill="{CREAM}"/>' + ink(curve([(-12, -16), (-17, -7), (-12, 3)]), CREAM, 2.4)
    horse_ = ink("M-12 0H10M-11 0L-14 9M-7 0V9M6 0V9M10 0L14 9M-12 0L-19-9L-25-6M10 0L17 4", CREAM, 3) + ink("M-1 0V-11M-1-8L-10-6", CREAM, 2.8) + f'<circle cx="-1" cy="-15" r="3" fill="{CREAM}"/>'
    return ground(0, 0, 92) + shape(d, "#5b4a44", "#241a1a", fade("#241a1a", 70, 0, -20, -60, .95), wide=4.4) + inside(d, ibex(-34, -58, 1.1), ibex(4, -72, .8), put(24, -42, man, 1.05), put(-22, -22, horse_, 1.1), ibex(48, -22, .8))


def spring():
    """Water between stones, and a young tree with a khadag over it."""
    pool = ring(0, -12, 44, 16, 14)
    r = random.Random(8)
    stones = [shape(ring(46 * cos(k / 13), -12 + 18 * sin(k / 13), r.uniform(9, 13), r.uniform(6, 9), 7), r.choice(("#c9c4b2", "#a7aca6", "#8f9a9a")), "#3f4648", fade(SLATE, 46 * cos(k / 13) + 9, -4 + 18 * sin(k / 13), 46 * cos(k / 13) - 4, -18 + 18 * sin(k / 13), .8), wide=2.6) for k in range(13)]
    tree = ink(curve([(-58, -14), (-54, -60), (-62, -104)]), BROWN, 9) + ink(curve([(-58, -14), (-54, -60), (-62, -104)]), "#efe6d2", 4.4) + "".join(shape(ring(x, y, a, b, 9), tone, PINE, fade(PINE, x + a, y + b, x - 4, y - b, .8), wide=2.8) for x, y, a, b, tone in ((-84, -98, 22, 17, LEAF), (-40, -106, 24, 18, OLIVE), (-62, -124, 25, 19, "#7aa545")))
    silk = ribbon([(-55, -72), (-36, -70), (-22, -56), (-4, -60), (12, -48)], 13, SKY, "#143b5c", "#174a70")
    return "".join(stones[7:]) + tree + silk + shape(pool, "#6fb4c0", DEEP, fade(CREAM, 0, -28, 0, -6, .8), wide=3) + ink("M-22-14Q-10-19 2-14M4-8Q14-12 24-8", CREAM, 2.4) + "".join(stones[:7])


def nest():
    """Long eggs of stone in a ring."""
    eggs = [(30 * cos(k / 9), -12 + 12 * sin(k / 9), k) for k in range(9)]
    return shape(ring(0, -10, 48, 20, 16), "#a8431f", "#54191d", fade("#54191d", 0, 8, 0, -22, .8), wide=3) + "".join(put(x, y, shape(ring(0, 0, 11, 6.4, 10), "#f0dcb4", "#6a3712", fade("#a5622a", 8, 6, -5, -4, .8), wide=2.6), turn=round(math.degrees(math.atan2(12 * sin(k / 9), 30 * cos(k / 9))))) for x, y, k in sorted(eggs, key=lambda e: e[1]))


def trash():
    """The Recycle Bin, a long way from home."""
    d = poly((-17, -44), (17, -44), (13, 0), (-13, 0))
    return ground(0, 0, 26, "#8a5a2a", .7) + shape(d, "#9fb9bd", "#26353d", fade("#4a6a74", 16, 0, -6, -30, .9), wide=3) + shape(ring(0, -44, 19, 6), "#dfe8e4", "#26353d", wide=2.8) + ink("M-9-34L-7-6M0-34V-6M9-34L7-6", "#4a6a74", 2) + ink("M-6-18L0-27L6-18M7-14L-6-14", "#4f8a3c", 4) + shape(poly((-11, -47), (-6, -58), (4, -53), (9, -47)), CREAM, "#6f5c36", wide=2.2)


def signpost():
    boards = [(-74, "#d8622b", True, 40), (-50, "#2f7fae", False, 46)]
    out = ground(0, 0, 22) + ink("M0 0V-88", BROWN, 9) + ink("M0-1V-87", "#b8692c", 5)
    for y, tone, left, long in boards:
        d = poly((-long, y), (-long + 9, y - 9), (12, y - 9), (12, y + 9), (-long + 9, y + 9))
        out += put(0, 0, shape(d, tone, BROWN, wide=3) + ink(f"M{-long + 14} {y - 2}H4M{-long + 14} {y + 4}H-6", CREAM, 2.2), flip=not left)
    return out


def flock():
    """Sheep and goats around the pen."""
    white, black, brown = "#efe2c6", "#4a3a34", "#8a5a3a"
    return ((sheep(white, True), False), (sheep(black), False), (goat("#f3ead6", "#b3a88f"), False), (sheep(brown), True), (goat("#7a5442", "#452d22"), True), (sheep(white), True))


sized = lambda draw, size=S, flip=False: lambda: put(260, 320, draw(), size, flip=flip)
THINGS = {
    **{f"walk-side-{i}": sized(lambda i=i: walker(BLUE, i / 8)) for i in range(8)}, **{f"walk-{view}-{i}": sized(lambda i=i, view=view: front(BLUE, i / 8, view == "back")) for view in ("front", "back") for i in range(8)},
    **{f"ride-{view}-{i}": sized(lambda i=i, view=view: rider(view, i / 8)) for view in ("side", "front", "back") for i in range(8)},
    "ride-stand": sized(lambda: rider("stand", 0)), "grandma": sized(lambda: front(WHO["grandma"], hands=((-13, -58), (13, -58)), held=shape(curve([(-13, -66), (13, -66), (8, -52), (-8, -52)], True), "#fbf4e2", BROWN, wide=2.6) + ink("M-10-65H10", "#d9a679", 3))),
    "herder": sized(lambda: front(WHO["herder"], hands=((-21, -47), (25, -58)), held=ink("M25 2L25-128", BROWN, 5.4) + ink("M25 1L25-127", "#d9a85c", 2.6) + ink(curve([(25, -126), (36, -138), (44, -124), (32, -114), (25, -122)]), HAIR, 2.4))), "girl": sized(lambda: front(WHO["girl"]), .48),
    "musician-0": sized(lambda: musician(0)), "musician-1": sized(lambda: musician(1)), "cameleer": sized(lambda: front(WHO["cameleer"])), "hunter": sized(hunter), "taiga": sized(lambda: front(WHO["reindeer"])),
    "bay": sized(lambda: put(0, 0, racer(COURSER, (1, 0, 0, 48, 50), 0, STANDS, 0)[0], flip=True)), "stallion": sized(lambda: nag(*WHITE)), "stallion-graze": sized(lambda: nag(*WHITE, True)), "black-graze": sized(lambda: nag(*BLACK, True)), "red-graze": sized(lambda: nag(*RED_ONE, True)), "takhi": sized(lambda: takhi(False), .56), "takhi-graze": sized(lambda: takhi(True), .56),
    "deer": sized(lambda: deer(False), .66), "deer-graze": sized(lambda: deer(True), .66), "camel": sized(lambda: camel("#c98548", "#94522a", "#57301a", saddle=False), .3), "camel-2": sized(lambda: camel(), .3), "calf": sized(calf, 1), "leopard": sized(leopard, .62),
    "cow": sized(lambda: cow("#a8522a", "#6a2c14", CREAM, 6), .66), "cow-2": sized(lambda: cow("#5b3a2a", "#2f1a12", "#c98a4a", -8), .66), **{f"flock-{i}": sized(lambda animal=animal: animal, .7, flip) for i, (animal, flip) in enumerate(flock())},
    "kid": sized(lambda: goat("#f3ead6", "#b3a88f"), .5), "kid-hop": sized(lambda: put(0, -9, goat("#f3ead6", "#b3a88f"), turn=8), .5),
    **{f"ger-{who}": sized(lambda who=who: home(who), .52) for who in ("grandma", "herder", "musician", "cameleer", "hunter")}, "orts": sized(orts, .8), "ovoo": sized(lambda: ground(0, 6, 180) + ovoo(), .5), **{f"khadag-{i}": sized(lambda i=i: khadag(i / 8), .5) for i in range(8)}, "cart": sized(cart, .55, True), "posts": sized(lambda: put(-215, -122, horse_line()), .5),
    **{f"larch-{i}": sized(lambda i=i: larch(i), .78) for i in range(6)}, **{f"saxaul-{i}": sized(lambda i=i: saxaul(i), .62) for i in range(3)}, **{f"boulder-{i}": sized(lambda i=i: boulder(i), .72) for i in range(3)}, **{f"crag-{i}": sized(lambda i=i: crag(i + 3), .95) for i in range(3)},
    **{f"white-larch-{i}": sized(lambda i=i: larch(i + 6, True), .78) for i in range(6)}, **{f"white-boulder-{i}": sized(lambda i=i: boulder(i + 3, snow=True), .72) for i in range(3)}, **{f"white-crag-{i}": sized(lambda i=i: crag(i + 7, .5), .95) for i in range(3)},
    **{f"cliff-{i}": sized(lambda i=i: cliff(i), .9) for i in range(3)}, "hump-0": sized(lambda: hump(3), 1), "hump-1": sized(lambda: hump(8, 190, 60), 1), "deer-stone-0": sized(lambda: deer_stone(1), .66), "deer-stone-1": sized(lambda: deer_stone(2), .56), "stone-man": sized(stone_man, .66),
    "drawings": sized(drawings, .7), "spring": sized(spring, .8), "nest": sized(nest, .8), "bin": sized(trash, .62), "sign": sized(signpost, .7), **{f"bone-{i}": sized(lambda i=i: put(-32, -46, bone(i)), .42) for i in range(4)},
    **{f"tuft-{i}": sized(lambda i=i: tuft(0, 0, 26, i), .7) for i in range(3)},
}


# ---------- where everything stands ----------
# how much room a thing takes on the ground: half its width, half its depth, and how far behind its foot the middle of that is
ROOM = {"larch": (9, 6, 2), "saxaul": (15, 7, 2), "boulder": (30, 11, 7), "crag": (54, 18, 12), "white-larch": (9, 6, 2), "white-boulder": (30, 11, 7), "white-crag": (54, 18, 12), "cliff": (72, 20, 14), "hump-0": (106, 24, 18), "hump-1": (80, 18, 14), "ger": (84, 24, 14), "orts": (48, 16, 8), "ovoo": (80, 22, 10),
        "cart": (34, 9, 6), "deer-stone": (17, 7, 3), "stone-man": (16, 7, 3), "drawings": (52, 14, 8), "spring": (46, 17, 10), "sign": (6, 4, 1), "bin": (11, 6, 3), "camel": (40, 9, 5), "calf": (22, 6, 3), "cow": (24, 7, 4),
        "flock": (13, 5, 3), "takhi": (26, 7, 4), "deer": (20, 6, 3), "stallion": (28, 8, 4), "black": (28, 8, 4), "red": (28, 8, 4), "nest": (36, 13, 8)}
# x, y; who only stands there to be looked at
PLACED = [
    ("ger-grandma", 880, 850), ("ger-herder", 640, 880), ("ger-musician", 1985, 905), ("ger-hunter", 116, 850), ("ger-cameleer", 1015, 1500), ("orts", 350, -452), ("orts", 634, -478), ("orts", 262, -290), ("cart", 775, 870), ("cart", 2110, 900), ("posts", 545, 1062), ("ovoo", *SPOTS["ovoo"]), ("spring", *SPOTS["spring"]),
    ("drawings", *SPOTS["rocks"]), ("deer-stone-0", *SPOTS["deer"]), ("deer-stone-1", 1945, 508), ("deer-stone-1", 1835, 436), ("deer-stone-0", 1968, 428), ("stone-man", *SPOTS["man"]), ("nest", *SPOTS["eggs"]), ("bin", *SPOTS["bin"]), ("sign", *SPOTS["sign"]),
    ("crag-0", 246, 640), ("crag-2", 190, 762), ("crag-0", 222, 1172), ("crag-1", 330, 838),
    ("white-crag-0", 1108, -592), ("white-crag-2", 1262, -604), ("white-crag-1", 1010, -650), ("white-crag-0", 1130, -470), ("white-crag-2", 172, -604), ("white-crag-0", 1180, -262), ("white-boulder-0", 700, -238), ("white-boulder-1", 1050, -262), ("white-boulder-2", 330, -150), *ROCKS, ("boulder-0", 260, 1240),
    ("cliff-0", 2200, 1622), ("cliff-1", 2300, 1602), ("cliff-2", 2400, 1632), ("cliff-0", 2440, 1722), ("cliff-1", 2372, 1812), ("cliff-0", 2540, 1650), ("cliff-1", 2070, 1500), ("cliff-2", 1930, 1810), ("cliff-0", 2190, 1846),
    ("hump-0", 2060, 420), ("hump-1", 2120, 340), ("hump-0", 2300, 576), ("hump-0", 2470, 590), ("hump-0", 2500, 800), ("hump-0", 2480, 1270), ("hump-1", 2350, 1330), ("hump-1", 1640, 1010), ("hump-0", 1800, 1120),
    ("hump-1", 2250, 1190), ("hump-1", 560, 1190), ("hump-1", 1240, 420), ("hump-0", 1050, 372), ("hump-1", 1720, 400),
    ("camel", *SPOTS["camels"]), ("camel-2", 985, 1625), ("camel-2", 1345, 1520), ("cow", 1205, 1105), ("cow-2", 1262, 1048), ("cow", 1120, 1128), ("flock-0", 770, 1062), ("flock-1", 826, 1040), ("flock-2", 742, 1108), ("flock-3", 812, 1100), ("flock-4", 872, 1080), ("flock-5", 690, 1078),
    ("takhi", *SPOTS["takhi"]), ("takhi", 2420, 430), ("takhi", 2240, 350), ("takhi", 2465, 355), ("deer", 352, -350), ("deer", 590, -396), ("deer", 420, -236), ("deer", 690, -560), ("deer", 520, -560), ("deer", 246, -400), ("black-graze", 2112, 715), ("red-graze", 2300, 700), ("black-graze", 2318, 800), ("red-graze", 2130, 800),
]


def near_line(x, y, line):
    """How far a point is from a line of points, and the third number of the line there."""
    best = (1e9, 0)
    for a, b in itertools.pairwise(line):
        dx, dy = b[0] - a[0], b[1] - a[1]
        k = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))
        best = min(best, (math.hypot(x - a[0] - dx * k, y - a[1] - dy * k), a[2] + (b[2] - a[2]) * k if len(a) > 2 else 0))
    return best


def grown():
    """The forest in the north, saxaul in the Gobi, stones in the west: wherever nothing else is."""
    r, out = random.Random(12), []
    marks = [*SPOTS.values(), *KIDS, *BONES]
    def free(x, y, far, gap):
        wet, half = near_line(x, y, RIVER)
        return (wet > half + 16 and all(in_land(x + a, y + b) for a, b in ((-24, 0), (24, 0), (0, -14), (0, 14))) and (y > 352 or y < 0 or abs(x - RIDGE) > 300) and all(near_line(x, y, path)[0] > 34 for path in (*PATHS, TRAIL)) and math.hypot((x - LAKE[0]) / (LAKE[2] + 24), (y - LAKE[1]) / (LAKE[3] + 20)) > 1 and all(math.hypot(x - a, (y - b) * 1.3) > far for a, b in marks)
                and not any(abs(x - a) < room(name)[0] + 12 and b - 105 < y < b for name, a, b in PLACED)      # or it seems to grow out of a roof
                and all(math.hypot(x - a, (y - b) * 1.5) > gap + 1.1 * room(name)[0] for name, a, b in [*PLACED, *out]))
    for kind, many, gap, tries, where in (
            ("larch", 6, 26, 900, lambda: (r.uniform(24, 830), r.uniform(292, 640))), ("larch", 6, 30, 16, lambda: (r.uniform(880, 1480), r.uniform(292, 520))), ("larch", 6, 60, 26, lambda: (r.uniform(1650, 2040), r.uniform(292, 720))), ("larch", 6, 34, 40, lambda: (r.uniform(480, 1320), r.uniform(1090, 1240))), ("larch", 6, 34, 34, lambda: (r.uniform(1440, 1660), r.uniform(720, 1420))),
            ("white-larch", 6, 30, 420, lambda: (r.uniform(110, 1290), r.uniform(-690, -90))), ("white-boulder", 3, 60, 30, lambda: (r.uniform(110, 1290), r.uniform(-690, -90))),
            ("tuft", 3, 24, 260, lambda: (r.uniform(300, 2600), r.uniform(300, 1420))),
            ("boulder", 3, 40, 24, lambda: (r.uniform(20, 440), r.uniform(700, 1240))), ("boulder", 3, 60, 14, lambda: (r.uniform(1700, 2600), r.uniform(820, 1420))), ("saxaul", 3, 60, 60, lambda: (r.uniform(40, 1980), r.uniform(1500, 1900)))):
        for _ in range(tries):
            x, y = map(round, where())
            wood, glade = (((x - 380) / 440) ** 2 + ((y - 430) / 200) ** 2, ((x - 455) / 150) ** 2 + ((y - 455) / 95) ** 2)
            camp = ((x - 470) / 250) ** 2 + ((y + 400) / 150) ** 2 < 1
            if (kind == "larch" and x < 840 and (wood > 1 or glade < 1)) or (kind == "white-larch" and camp) or (kind == "saxaul" and x < 900 and y > 1540):
                continue
            if free(x, y, 62, gap):
                out.append((f"{kind}-{r.randrange(many)}", x, y))
    return out


def room(name):
    return next((space for kind, space in ROOM.items() if name.startswith(kind)), (0, 0, 0))


STAND = sorted([*PLACED, *grown()], key=lambda thing: thing[2])
assert all(in_land(x, y) for x, y in (*SPOTS.values(), *KIDS, *BONES)) and all(in_land(x, y) for _, x, y in PLACED), [thing for thing in (*SPOTS.values(), *KIDS, *BONES, *(p[1:] for p in PLACED)) if not in_land(*thing)]


# ---------- the land ----------
def dune(x, y, w, h, seed):
    """A dune with a sharp crest: one side in the sun, one in the shade."""
    r = random.Random(seed)
    crest = [(x - w * .5, y), (x - w * .3, y - h * .5), (x - w * .06, y - h * r.uniform(.92, 1.05)), (x + w * .2, y - h * .62), (x + w * .5, y - h * .04)]
    foot = [(x + w * .5, y - h * .04), (x + w * .2, y + h * .2), (x - w * .2, y + h * .16), (x - w * .5, y)]
    ridge = [crest[2], (x + w * .03, y - h * .55), (x - w * .05, y - h * .2), (x + w * .06, y + h * .19)]
    lee = parts(ridge, [ridge[-1], (x + w * .2, y + h * .2), foot[0]], [foot[0], crest[3], crest[2]])
    d = parts(crest, foot)
    lines = "".join(ink(curve([(x - w * .4 + 12 * i, y - h * .04 - i * h * .12), (x - w * .24 + 9 * i, y - h * .12 - i * h * .13), (x - w * .1 + 3 * i, y - h * .02 - i * h * .16)]), "#c98f3e", 1.8, 'opacity=".7"') for i in range(4))
    return shape(d, "#f0cd80", None) + inside(d, f'<path d="{lee}" fill="#d49a4a"/>', grain(lee, fade("#a5622a", x + w * .4, y, x, y - h * .8, .7)), lines, ink(curve(ridge), "#a5622a", 2)) + ink(curve(crest), "#8a4f26", 3.2)


def water():
    """The river as the game knows it, four points where the painter has one: x, y, half its width."""
    left, right = banks(RIVER)
    along = lambda line, i, t: [((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) / 2 for a, b, c, d in zip(line[max(0, i - 1)], line[i], line[i + 1], line[min(len(line) - 1, i + 2)])]
    ends = [(along(left, i, t / 4), along(right, i, t / 4)) for i in range(len(RIVER) - 1) for t in range(4)] + [(left[-1], right[-1])]
    return [[round((a + c) / 2), round((b + d) / 2), round(math.hypot(a - c, b - d) / 2)] for (a, b), (c, d) in ends]


def footprints():
    """Of many who went to the reindeer and came back."""
    r, out = random.Random(3), []
    for i in range(0, 260):                                 # footprints of many who went there and back
        k = i / 260
        b = curve_at(TRAIL, k)
        if b[1] < 200:
            out.append(f'<ellipse cx="{f1(b[0] + (7 if i % 2 else -7) + r.uniform(-3, 3))}" cy="{f1(b[1] + r.uniform(-3, 3))}" rx="4.6" ry="3" fill="#7f9db4"/>')
    return out


SOUTH = [(-40, 1512), (240, 1500), (520, 1450), (820, 1420), (1100, 1452), (1400, 1470), (1640, 1500), (1900, 1450), (2160, 1420), (2400, 1450), (2760, 1430)]      # here begins the sand


def earth(x, y):
    """What the ground is at x, y."""
    if y < 130:
        return "snow"
    if y > curve_y(SOUTH, min(WIDE, max(0, x))):
        return "red" if math.hypot(x - 2330, (y - 1690) * 1.6) < 420 else "sand"
    return "wood" if ((x - 390) / 560) ** 2 + ((y - 430) / 280) ** 2 < 1 else "west" if ((x - 40) / 380) ** 2 + ((y - 940) / 350) ** 2 < 1 else "meadow"


def snowfield():
    """The taiga beyond the mountains: snow with blue shade, a frozen lake."""
    r = random.Random(21)
    whole = f"M-40 {TOP}H{WIDE + 40}V330H-40Z"
    out = [f'<path d="{whole}" fill="#eef3f2"/>', *(grain(ring(x, y, a, a * .5, 16), spot("#a9c6d6", x, y, a, strong)) for x, y, a, strong in ((300, -330, 330, .7), (900, -520, 360, .8), (1120, -300, 280, .7), (620, -160, 300, .6), (180, -600, 200, .7), (1900, -300, 700, .8)))]
    waves = ""
    y = -700.0
    while y < 60:
        x = r.uniform(60, 120)
        while x < 1340:
            if in_land(x, y) and in_land(x + 30, y):
                long = r.uniform(9, 20)
                waves += f"M{f1(x)} {f1(y)}q{f1(long * .6)} {f1(-long * .32)} {f1(long * 1.6)} 0"
            x += r.uniform(34, 100)
        y += r.uniform(14, 24)
    out.append(ink(waves, "#8fb4c4", 2, 'opacity=".75"'))
    x, y, a, b = LAKE
    ice = ring(x, y, a, b, 22)
    out += [ink(ice, "#ffffff", 16), shape(ice, "#a9d3df", "#3f7f96", fade("#4f98b0", x, y + b, x, y - b * .6, .8), wide=3.6), inside(ice, ink("".join(curve([(x + u, y + v), (x + u + 26, y + v - 9), (x + u + 44, y + v + 7), (x + u + 78, y + v - 3)]) for u, v in ((-130, -14), (-60, 22), (-20, -34), (30, 4), (70, 34), (62, -26))), "#f2fafa", 2.6),
                                                                                                   ink(curve([(x - 26, y + 14), (x - 40, y + 32), (x - 34, y + 50)]) + curve([(x + 66, y + 2), (x + 84, y - 14), (x + 80, y - 30)]), "#f2fafa", 2))]
    return out


def abyss():
    """Left and right of the ridge the rock falls away; far down there is a river in a wood, and clouds drift below one's feet."""
    r, out = random.Random(8), []
    rock, dark, line = "#8d86ae", "#3d3763", "#2a2547"
    left, right = RIDGE - BRIM, RIDGE + BRIM
    ragged = lambda edge: [(edge + r.uniform(-9, 9), -84 + 390 * k / 9) for k in range(10)]
    west, east = ragged(left), ragged(right)                # the mountains on both sides stand on the outer ends
    halves = [(parts([(90, -40), (200, -76), (300, -98), west[0]], west, [west[-1], (330, 290), (270, 306), (180, 284), (90, 236)], [(90, 236), (90, -40)]), left, -1),
              (parts([east[0], (650, -98), (760, -72), (880, -30)], [(880, -30), (880, 220)], [(880, 220), (790, 274), (700, 304), (620, 290), east[-1]], east[::-1]), right, 1)]
    whole = "M80-120H890V330H80Z"
    river = curve([(70, 150), (150, 168), (236, 142), (318, 190), (400, 170), (540, 214), (616, 172), (694, 206), (800, 176), (900, 200)])
    deep = [f'<path d="{whole}" fill="#7fae9f"/>', grain(whole, fade("#4f8a80", 0, 330, 0, 60, .8)), ink(river, "#e3efe0", 24, 'opacity=".5"'), ink(river, "#2f7c96", 17), ink(river, "#74c0d2", 12), ink(river, "#e8f6f4", 2, 'stroke-dasharray="16 22 7 30"')]
    for _ in range(210):                                    # firs, so small that one feels how far down it is
        x, y = r.uniform(90, 880), r.uniform(70, 300)
        if near_line(x, y, [(150, 168, 9), (236, 142, 9), (318, 190, 9), (400, 170, 9), (540, 214, 9), (616, 172, 9), (694, 206, 9), (800, 176, 9)])[0] > 15:
            deep.append(f'<path d="M{f1(x - 4)} {f1(y)}L{f1(x)} {f1(y - 12)}L{f1(x + 4)} {f1(y)}Z" fill="{r.choice(("#3c7566", "#2f6459", "#4b8672"))}"/>')
    deep.append(grain(whole, fade("#dcebea", 0, -100, 0, 330, .62, .22)))
    # the rock below the snow, which looks at us
    rim = lambda x: -90 + 5 * math.sin(x / 31)
    foot = [(x, 44 + r.uniform(-20, 34)) for x in range(80, 913, 32)]
    wall = parts([(80, -120), (foot[-1][0], -120)], [(foot[-1][0], -120), foot[-1]], foot[::-1], [foot[0], (80, -120)])
    cracks = "".join(f'<path d="{blade((x, rim(x) + r.uniform(0, 34)), (x + r.uniform(-9, 9), rim(x) + r.uniform(70, 150)), r.uniform(3, 9), r.uniform(-3, 3))}" fill="{r.choice((dark, dark, "#c3bfe0"))}" opacity="{f1(r.uniform(.5, .9))}"/>' for x in range(86, 890, 11))
    deep.append(shape(wall, rock, line, fade(dark, 0, -96, 0, 30, .75), wide=3.4) + inside(wall, cracks, grain(wall, fade("#c9dcdf", 0, 74, 0, -20, .9))))
    deep += [put(x, y, cloud(560, (2, 4), n, .1)[2], size) for n, x, y, size in ((9, 176, 40, .2), (4, 600, 66, .24), (6, 214, 214, .22), (9, 606, 218, .2))]
    for half, edge, way in halves:
        flank, y = [(edge - way * 12, -100)], -100
        while y < 330:                                      # the flank of the ridge, in ribs
            flank.append((edge + way * r.uniform(34, 70), y + 52))
            y += r.uniform(20, 38)
        side = parts(flank, [flank[-1], (edge - way * 12, 420)], [(edge - way * 12, 420), (edge - way * 12, -100)])
        ribs = "".join(f'<path d="{blade((edge - way * 9, y), (edge + way * r.uniform(30, 62), y + r.uniform(44, 84)), r.uniform(4, 10), r.uniform(-3, 3))}" fill="{r.choice((dark, dark, "#c3bfe0"))}" opacity="{f1(r.uniform(.5, .9))}"/>' for y in range(-110, 330, 12))
        out.append(inside(half, *deep, shape(side, rock, line, fade(dark, edge, 0, edge + way * 60, 0, .8), wide=3.4) + inside(side, ribs, grain(side, fade("#c9dcdf", edge + way * 74, 0, edge + way * 26, 0, .8)))) + ink(half, line, 5))
    return "".join(out)


def ranges():
    """Mountains wherever nobody goes, so close that each hides the foot of the one behind it; the last ones stand behind low hills.
    From the north to the south: its top, its bottom, its picture."""
    r, out, cell, rand = random.Random(5), [], 4, 240
    taken = Image.new("L", ((WIDE + 2 * rand) // cell, (HIGH - TOP + 2 * rand) // cell))
    draw, spot_ = ImageDraw.Draw(taken), lambda x, y: ((x + rand) / cell, (y - TOP + rand) / cell)
    draw.polygon([spot_(x, y) for x, y in EDGE], 255)
    taken = taken.filter(ImageFilter.MaxFilter(13))         # so much air is between the land and the mountains
    draw = ImageDraw.Draw(taken)
    draw.polygon([spot_(x, y) for x, y in ((206, -110), (734, -110), (734, 310), (206, 310))], 255)
    for (x1, y1, a), (x2, y2, b) in itertools.pairwise(RIVER):
        draw.line([spot_(x1, y1 - 30 * (y1 < 300)), spot_(x2, y2)], 255, round((a + b + 34) / cell))
    look = taken.load()
    def fits(x, y, w, h):
        rows = [(k, y - h * (1 - 2 * k)) for k in (0, .08, .16, .24, .32, .4, .5)]
        return not any(look[min(taken.width - 1, max(0, int(px))), min(taken.height - 1, max(0, int(py)))] for k, py_ in rows for t in (-1, -.5, 0, .5, 1) for px, py in [spot_(x + t * w * k, py_)])
    for h, stones in ((216, "holy"), (280, 0), (215, 0), (160, 0), (118, 0), (84, 0), (58, 0)):
        for row in range(TOP + 190, HIGH + 230, max(12, h // 7)):
            for column in range(-110, WIDE + 130, max(16, h // 5)):
                x, y, high = column + r.uniform(-9, 9), row + r.uniform(-7, 7), h * r.uniform(.9, 1.12)
                w = high * r.uniform(1.15, 1.42)
                if stones == "holy":
                    x, y = 1130, 226
                near = [(a, b, c) for a, b, c, *_ in out if (abs(a - x) < .55 * w and abs(b - y) < .36 * high) or (c > high * 1.2 and abs(a - x) < .34 * c and -.12 * c < b - y < .4 * c)]
                if near or not fits(x, y, w, high):
                    continue
                kind = earth(x, y)
                stone = stones or r.choice(("gold", "crimson", "bone", "gold") if kind in ("sand", "red") else ("indigo", "violet", "bone", "indigo", "violet") if y < -40 else ("indigo", "violet", "bone", "gold", "crimson"))
                snow = r.uniform(.4, .56) if y < 40 else r.uniform(.2, .36) if y < 330 or stones else r.choice((0, .2)) if kind not in ("sand", "red") and high > 100 else 0
                seed = r.randrange(1, 60)
                out.append((x, y, high, peak(x, y, w, high, stone, seed, snow) + foothills(x, y, w, seed, *EARTH[kind])))
    return [(y - high * 1.1, y + 30, picture) for _, y, high, picture in sorted(out, key=lambda m: m[1])]


def land():
    """The whole ground: snow beyond the mountains, meadow, forest floor, stony west, Gobi, red earth; the river, the ways, and what lies around it all."""
    r = random.Random(7)
    whole = f"M-40-40H{WIDE + 40}V{HIGH + 40}H-40Z"
    sand = curve(SOUTH) + f"L{WIDE + 40} {HIGH + 40}L-40 {HIGH + 40}Z"
    stain = lambda tone, x, y, a, b, strong=.95: f'<g transform="translate({x} {y}) scale(1 {b / a:.3f})">{grain(ring(0, 0, a, a, 20), spot(tone, 0, 0, a, strong))}</g>'
    out = [f'<path d="{whole}" fill="#8fbd55"/>', grain(whole, fade("#6ba347", 0, 300, 0, 1500, .55, .5)), stain("#2f7038", 390, 430, 620, 330), stain("#3f7f3c", 390, 440, 520, 260, .8), stain("#c2a066", 60, 960, 440, 420), stain("#a98a58", 30, 900, 280, 320, .8), stain("#c9c85a", 2050, 760, 560, 300, .5), stain("#d6cc62", 980, 980, 380, 200, .45),
           grain(curve([(x, y - 70) for x, y in SOUTH]) + f"L{WIDE + 40} {HIGH + 40}L-40 {HIGH + 40}Z", fade("#e6bf6c", 0, 1500, 0, 1380, 1)), grain(sand, fade("#ecc878", 0, 1450, 0, 1500, 1, 1)), f'<path d="{curve([(x, y + 46) for x, y in SOUTH])}L{WIDE + 40} {HIGH + 40}L-40 {HIGH + 40}Z" fill="#ecc878"/>',
           stain("#cf6a35", 2330, 1690, 480, 300), stain("#b9502a", 2330, 1700, 300, 190, .7)]
    wet = lambda x, y, more: near_line(x, y, RIVER)[0] < near_line(x, y, RIVER)[1] + more
    dry = lambda x, y: y > curve_y(SOUTH, x) - 20
    # strokes of grass, and ripples where it is sand
    tones, y = {"meadow": "", "wood": "", "west": "", "sand": "", "red": ""}, NORTH + 14.0
    while y < HIGH:
        x = r.uniform(0, 40)
        while x < WIDE:
            if not wet(x, y, 10) and all(near_line(x, y, path)[0] > 15 for path in PATHS):
                s = r.uniform(5, 9)
                if dry(x, y):
                    tones["red" if math.hypot(x - 2330, (y - 1690) * 1.6) < 420 else "sand"] += f"M{f1(x)} {f1(y)}q{f1(s)} {f1(-s * .5)} {f1(s * 2)} 0t{f1(s * 2)} 0"
                else:
                    tones[earth(x, y)] += f"M{f1(x)} {f1(y)}q{f1(s * .5)} {f1(-s * .8)} {f1(s * 1.3)} {f1(-s * .1)}"
            x += r.uniform(26, 74) * (1.7 if dry(x, y) else 1)
        y += r.uniform(13, 20)
    out += [ink(tones[kind], tone, 1.8, f'opacity="{thick}"') for kind, tone, thick in (("meadow", "#3f7a34", .6), ("wood", "#1f4a30", .7), ("west", "#7a5a34", .6), ("sand", "#c08a3e", .6), ("red", "#7c2a1c", .5))]
    for tone, many in (("#f4d23c", 70), ("#fbf4e2", 60), ("#c08fc6", 44), ("#e2583a", 26)):
        for _ in range(many):
            x, y = r.uniform(40, WIDE - 40), r.uniform(NORTH + 40, 1400)
            if not wet(x, y, 24) and not dry(x, y) and x > 420:
                out.append("".join(f'<circle cx="{f1(x + r.uniform(-16, 16))}" cy="{f1(y + r.uniform(-8, 8))}" r="{f1(r.uniform(1.6, 2.6))}" fill="{tone}"/>' for _ in range(9)))
    for path in PATHS:                                      # where many have gone
        d = curve(path)
        out += [ink(d, "#dcc588", 21, 'opacity=".5"'), ink(d, "#e6d29a", 13, 'opacity=".75"'), ink(curve([(x - 3, y - 4) for x, y in path]), "#b99a5a", 1.8, 'opacity=".8" stroke-dasharray="26 14 40 18"')]
    left, right = banks(RIVER)
    bed = parts(left, right[::-1])
    out += [ink(curve([p[:2] for p in RIVER]), "#c6d77c", 104, 'opacity=".55"'), shape(bed, "#4f9fb0", DEEP, fade("#1f6078", 0, 1500, 900, 800, .8), wide=4.6)]
    for x, y in FORDS:                                      # light water over gravel, and flat stones
        shoal = ring(x, y, 62, 50, 18)
        out.append(inside(bed, grain(shoal, spot("#eadfae", x, y, 62, 1)), grain(shoal, spot("#eadfae", x, y, 54, .9)), *(shape(ring(x + dx, y + dy, a, a * .6, 8), tone, "#3f4648", fade(SLATE, x + dx + a, y + dy + a, x + dx - a, y + dy - a, .7), wide=2.2)
                   for dx, dy, a, tone in ((-34, -8, 9, "#c9c4b2"), (-14, 9, 10, "#d8c9a4"), (6, -10, 8, "#a7aca6"), (24, 7, 10, "#c9c4b2"), (42, -9, 8, "#bda98a"), (-48, 14, 7, "#a7aca6"), (2, 24, 7, "#c9c4b2"), (-4, -28, 7, "#d8c9a4")))))
    out += [dune(x, y, w, h, i) for i, (x, y, w, h) in enumerate(((250, 1610, 330, 74), (700, 1590, 360, 84), (450, 1690, 420, 110), (820, 1712, 380, 88), (220, 1740, 320, 84), (560, 1800, 440, 104), (330, 1880, 360, 84), (760, 1890, 340, 74)))]
    sky = f"M-40 {TOP - 40}H{WIDE + 40}V-740H-40Z"
    crest = curve([(-60, 240), (180, 240), (300, 60), (380, 10), (560, 10), (640, 60), (760, 240), (1420, 220), (1560, 130), (1700, 220), (2100, 236), (WIDE + 60, 240)])
    strip = f"M{RIDGE - BRIM - 6}-20H{RIDGE + BRIM + 6}V330H{RIDGE - BRIM - 6}Z"
    out = [f'<path d="{sky}" fill="#a9cdbf"/>', grain(sky, fade("#4f98a4", 0, TOP, 0, -740, .9)), *(put(x, y, cloud(560, (2, 4), n, .1)[2], .42) for n, x, y in ((9, 120, -950), (4, 900, -958), (6, 1760, -946), (9, 2330, -954))),
           inside(f"M-40-746H{WIDE + 40}V340H-40Z", *snowfield()), inside(f"{crest}V{HIGH + 40}H-60Z", *out),
           # out of the grass and into the snow
           grain(strip, fade("#eef3f2", 0, 30, 0, 300, 1)), grain(strip, fade("#eef3f2", 0, 60, 0, 200, 1)), f'<path d="M{RIDGE - BRIM - 6}-20H{RIDGE + BRIM + 6}V36H{RIDGE - BRIM - 6}Z" fill="#eef3f2"/>', *footprints(),
           abyss()]
    return "".join(out)


f1 = lambda x: f"{x:.1f}"


def curve_y(line, x):
    """How high a line that runs from left to right is at x."""
    (ax, ay), (bx, by) = next((a, b) for a, b in itertools.pairwise(line) if x <= b[0])
    return ay + (by - ay) * (x - ax) / (bx - ax)


def source():
    """Where the river comes out from between the mountains."""
    left, right = banks(RIVER)
    return inside(f"M1480 {NORTH - 70}H1640V{NORTH + 60}H1480Z", shape(parts(left, right[::-1]), "#4f9fb0", DEEP, fade(CREAM, 0, 220, 0, 330, .8), wide=4.6))


def lay_ground():
    """Cuts the ground into tiles, and makes the little map of it with everything that stands there."""
    chrome, edge = clear(Chrome()), 20                      # the trembling hand frays the rim of a sheet

    def strip(top, bottom, body):
        """What lies between two heights, over the whole width."""
        rim, high = round(edge * SHARP), round((bottom - top) * SHARP)
        out = sheet(chrome, WIDE + 2 * edge, bottom - top + 2 * edge, put(edge, edge - top, body), SHARP, 1.3).crop((rim, rim, rim + round(WIDE * SHARP), rim + high))
        defs.clear()
        return out

    try:
        whole, rest = strip(TOP, HIGH, land()), [*ranges(), (NORTH - 70, NORTH + 60, source())]
        drawn = list(defs)
        for i in range(0, len(rest), 50):                   # Chrome cannot draw all of the mountains at once
            some = rest[i:i + 50]
            top, bottom = max(TOP, 5 * (min(m[0] for m in some) // 5)), min(HIGH, 5 * (max(m[1] for m in some) // 5 + 1))
            defs[:] = drawn
            whole.alpha_composite(strip(int(top), int(bottom), "".join(m[2] for m in some)), (0, round((top - TOP) * SHARP)))
    finally:
        chrome.close()
        defs.clear()
    a, b, folder = whole.width // ACROSS, whole.height // DOWN, ROOT / "desktop" / "art" / "steppe"
    for n in range(ACROSS * DOWN):
        tile = folder / f"ground-{n}.webp"
        whole.crop((n % ACROSS * a, n // ACROSS * b, (n % ACROSS + 1) * a, (n // ACROSS + 1) * b)).convert("RGB").save(tile, quality=74, method=6)
    return whole


def unknown(chart):
    """Nobody has been in the north-east: on the little map it is grey, with a question mark."""
    chrome = clear(Chrome())
    try:
        field = parts([(436, -20), (432, 60), (448, 130), (430, 200), (452, 262), (500, 300)], [(500, 300), (560, 286), (640, 306), (720, 288), (840, 302)], [(840, 302), (840, -20)], [(840, -20), (436, -20)])
        hook, line = curve([(566, 104), (584, 62), (632, 46), (680, 66), (688, 112), (656, 146), (634, 172), (632, 200)]), "#3f3d3a"
        dot = ring(632, 244, 5, 5)
        veil = sheet(chrome, chart.width, chart.height, f'<path d="{field}" fill="#b5b2aa" opacity=".62"/>' + grain(field, spot("#8d8a84", 632, 140, 260, .7)) + ink(field, line, 3) + "".join(ink(d, line, 52) for d in (hook, dot)) + "".join(ink(d, "#f3ead2", 38) for d in (hook, dot)), 1)
        mask = sheet(chrome, chart.width, chart.height, f'<path d="{field}" fill="#000"/>', 1).getchannel("A")
    finally:
        chrome.close()
        defs.clear()
    chart = Image.composite(chart.convert("L").convert("RGBA"), chart.convert("RGBA"), mask)
    chart.alpha_composite(veil)
    return chart.convert("RGB")


def write(spots):
    """What the game has to know of all this."""
    solid = [[x, y - back, a, b] for name, x, y in STAND for a, b, back in [room(name)] if a]
    lists = lambda rows: ",\n".join("  " + ", ".join(json.dumps(row).replace('"', "'") for row in rows[i:i + 8]) for i in range(0, len(rows), 8))
    table = lambda rows: ",\n".join(f"  '{name}': {spot}" for name, spot in rows.items())
    (ROOT / "desktop" / "games" / "steppe" / "land.js").write_text(f"""/* Written by tools/steppe.py. The land in units; y grows to the south, and a thing stands on its y. */
export const LAND = {{wide: {WIDE}, top: {TOP}, high: {HIGH}, across: {ACROSS}, down: {DOWN}}};
/* x, y, half the width. Where one can ride through: x, y. */
export const RIVER = {water()}, FORDS = {[list(p) for p in FORDS]};
/* Where the land ends, once round: x, y. */
export const EDGE = {[list(p) for p in EDGE]};
export const SPOTS = {{
{table({name: list(spot) for name, spot in SPOTS.items()})},
}};
export const KIDS = {[list(p) for p in KIDS]};
export const BONES = {[list(p) for p in BONES]};
/* Picture, x, y; from the north to the south. */
export const STAND = [
{lists([list(thing) for thing in STAND])},
];
/* What one cannot walk through: ovals, x, y, half the width, half the depth. */
export const SOLID = [
{lists(solid)},
];
/* Where a picture is in things.webp, x, y, width and height with 2 pixels a unit, and its corner as seen from its foot. */
export const THINGS = {{
{table(spots)},
}};
""")


def medal():
    """0: a bowl of milk tea before the mountains. 1: the same on a khadag, for whoever has seen everything."""
    bowl = (shape(parts([(66, 118), (74, 150), (90, 160)], [(90, 160), (110, 160)], [(110, 160), (126, 150), (134, 118)], [(134, 118), (66, 118)]), "#fbf4e2", BROWN, fade("#b7a98c", 130, 160, 90, 124, .8), wide=4) + shape(ring(100, 118, 34, 9), "#d9a679", BROWN, wide=3.6)
            + horns(100, 137, 13, SKY, 3.4) + "".join(ink(curve([(x, 106), (x - 5, 97), (x + 4, 88), (x - 1, 78)]), CREAM, 3.6) for x in (88, 101, 114)))
    scene = lambda sky: grain(FIELD, fade(sky, 0, 20, 0, 120, .9)) + inside(FIELD, peak(58, 134, 80, 74, "violet", 7, .3), peak(146, 134, 84, 64, "gold", 4), mound([(0, 134), (60, 124), (130, 128), (200, 136)], 200, 5, wide=3))
    scarf = shape(parts([(6, 158), (50, 170), (100, 166)], [(100, 166), (150, 170), (194, 158)], [(194, 158), (186, 174), (194, 188)], [(194, 188), (150, 194), (100, 186)], [(100, 186), (50, 194), (6, 188)], [(6, 188), (14, 174), (6, 158)]), SKY, "#143b5c", fade("#174a70", 0, 196, 0, 166, .8), wide=4) + horns(100, 177, 14, CREAM, 2.6)
    return [disc("#5c9aa6", (CREAM, SKY), "#8dbcbb", PINE) + scene(DEEP) + bowl, disc(RUST, (OCHRE, CREAM), "#f6c26a", BROWN) + scene(FLAME) + put(0, -8, bowl) + scarf]


if __name__ == "__main__":
    folder = ROOT / "desktop" / "art" / "steppe"
    folder.mkdir(exist_ok=True)
    (ROOT / "desktop" / "games" / "steppe").mkdir(exist_ok=True)
    chosen = [name for name in sys.argv[1:] if name[0] != "-"] or ["things", "medal"]
    if "things" in chosen:                                  # the little map needs both, so they are always painted together
        write(spots := pack(THINGS, (520, 400), (260, 320), "steppe/things"))
        whole, sprites = lay_ground().convert("RGBA"), Image.open(folder / "things.webp").convert("RGBA")
        for name, x, y in STAND:
            px, py, w, h, left, top = spots[name]
            thing = sprites.crop((px, py, px + w, py + h)).resize((round(w / 2 * SHARP), round(h / 2 * SHARP)))
            whole.alpha_composite(thing, (max(0, round((x + left) * SHARP)), max(0, round((y - TOP + top) * SHARP)))) if x + left >= 0 else None
        unknown(whole.convert("RGB").resize((816, 900), Image.LANCZOS)).save(folder / "chart.webp", quality=78, method=6)
    if "medal" in chosen:
        paint({"steppe/medal": lambda: (200, 200, medal())}, None, 2, 2)
