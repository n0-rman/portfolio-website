#!/usr/bin/env python3
"""Paints Steppe Explorer in the manner of the wallpaper (tools/paint.py): desktop/art/steppe/*.webp.

    python tools/steppe.py                 all of it
    python tools/steppe.py things medal    only these: things, ground, chart, medal

The land is seen from above and what stands on it from the front, as on the old painted maps of a day in Mongolia. This file decides where
everything is; `things` and `ground` write that down for the game in desktop/games/steppe/land.js.
"""
import collections, itertools, json, math, random, sys

from camp import BLACK, HAIR, RED_ONE, WHITE, cart, cos, cow, horse_line, limb, sin, walker
from ger import horns, ring
from race_riders import LEAP, footfall, horse as racer
from PIL import ImageDraw, ImageFilter
from paint import (BROWN, CREAM, DEEP, FLAME, LEAF, OCHRE, OLIVE, PINE, ROOT, RUST, SKY, SLATE, Chrome, Image,
                   blade, camel, clear, cloud, curve, curve_at, defs, fade, grain, ink, inside, khadag, mound, ovoo, pack, paint, parts, peak, put, ribbon, shape, sheet, spot, tuft)
from race_things import FIELD, disc, goat, ground, mounted, nag, poly, sheep
from room import bone
from steppe_animals import argali, bear, crane, khavtgai, musk_deer, saiga, saker, wild
from steppe_people import (SHADOW, WHO, atlas_dancer, biyelgee, dancer, felt_maker, fire, front, grandmas_home, grapple, home, hunter, khiimori, log_yurt, milking, mud_house, muqam, musician, serge, throat_singer, tovshuur, urts, wrestler)

# the land lies between these; its first grandma's ger stands near 900, 900, and everything grew around it
LEFT, WIDE, TOP, HIGH, SHARP = -1360, 2720, -1800, 3000, 1.6
ACROSS, DOWN = 6, 10                                        # the ground is cut into so many pictures
NORTH = 262                                                 # about here stand the mountains

# the river from the mountains to the lakes in the west, where another one comes to meet it: x, y, half its width; and where one can ride through it
RIVER = [(1566, 236, 9), (1530, 330, 25), (1590, 470, 31), (1650, 600, 34), (1570, 730, 36), (1410, 830, 38), (1340, 960, 40), (1390, 1090, 40), (1290, 1200, 42), (1080, 1262, 44),
         (850, 1250, 44), (630, 1318, 46), (390, 1392, 47), (170, 1372, 48), (-40, 1352, 50), (-160, 1330, 74), (-290, 1316, 128), (-440, 1300, 142), (-580, 1330, 108), (-700, 1344, 48), (-860, 1318, 26), (-1010, 1330, 25), (-1150, 1300, 23), (-1400, 1250, 20)]
FORDS = [(1632, 640), (965, 1258), (-1010, 1330)]
# the way into the snow: a ridge between two abysses, straight to the north; its middle, half of what one can walk on, and half of what one sees of it
RIDGE, STEP, BRIM = 470, 58, 88
ROCKS = [("boulder-0", 430, 236), ("boulder-1", 512, 160), ("white-boulder-0", 428, 84), ("white-boulder-1", 512, 8), ("white-boulder-2", 430, -64)]

SPOTS = {
    "start": (905, 968), "grandma": (985, 905), "herder": (700, 985), "girl": (1165, 985), "musician": (2050, 985), "camels": (1215, 1600), "cameleer": (1090, 1562), "hunter": (205, 905), "reindeer": (470, -372),
    "ovoo": (1175, 610), "spring": (775, 470), "rocks": (120, 1235), "deer": (1885, 470), "man": (2430, 1075), "takhi": (2330, 385), "eggs": (2290, 1690), "dunes": (560, 1690),
    "stallion": (2215, 745), "leopard": (1212, -566), "tuva": (-720, -430), "buryat": (640, -1200), "oirat": (-650, 740), "kyrgyz": (-760, 1800), "uyghur": (-470, 2420), "inner": (1880, 2430),
    "mazaalai": (470, 2030), "khavtgai": (860, 2020), "khulan": (1700, 1700), "saiga": (-300, 1050), "argali": (-1010, 640), "khuder": (262, 440), "crane": (1738, 545), "saker": (2300, 930), "bin": (185, 1790), "sign": (1690, 1370),
}
KIDS = [(300, 660), (1385, 395), (455, 1235)]
BONES = [(1040, 735), (612, 640), (236, -540), (1445, 545), (820, 1140), (335, 1085), (1790, 640), (2560, 870), (2080, 1235), (1500, 1770), (2545, 1840), (820, 1830)]
PATHS = [[(905, 960), (700, 1010), (430, 960), (240, 930), (60, 900), (-200, 870), (-460, 830), (-650, 790)], [(905, 960), (1000, 780), (1140, 690)], [(700, 980), (640, 740), (720, 560), (560, 480), (490, 400), (470, 330), (486, 290), (502, 236), (470, 198), (438, 160), (470, 122), (502, 84), (470, 46)], [(905, 960), (1165, 1005), (1040, 1150), (965, 1258), (960, 1420), (1120, 1590)],
         [(1140, 690), (1400, 650), (1632, 640), (1830, 700), (2050, 1000), (2300, 1060), (2430, 1090)], [(1830, 700), (1885, 500)], [(2050, 1000), (1900, 1210), (1690, 1390), (1400, 1500), (1140, 1590)], [(1690, 1390), (1960, 1580), (2230, 1690)],
         [(960, 1420), (760, 1560), (580, 1700)], [(1830, 700), (2040, 590), (2150, 480), (2290, 420)],
         [(-650, 790), (-820, 620), (-850, 330), (-820, 60), (-860, -200), (-760, -390)], [(-760, -390), (-480, -330), (-100, -325), (60, -325)], [(1040, -780), (1030, -900), (900, -1030), (740, -1130)], [(-650, 790), (-900, 1050), (-1010, 1330), (-990, 1500), (-960, 1640), (-800, 1830)],
         [(-800, 1830), (-950, 1910), (-960, 2060), (-840, 2230), (-560, 2470)], [(-560, 2470), (-100, 2490), (300, 2500), (620, 2480), (860, 2440), (1200, 2440), (1560, 2470), (1860, 2460)], [(1400, 1500), (1480, 1700), (1510, 1900), (1520, 2060), (1640, 2300), (1860, 2460)], [(960, 1420), (1010, 1700), (900, 1940), (600, 2060)]]
# in the snow there are only footprints: over the ridge, from Tuva, and on to the Buryats
TRAIL = [(470, 198), (438, 160), (470, 122), (502, 84), (470, 46), (438, 8), (470, -28), (502, -64), (482, -130), (470, -220), (470, -345)]
TRAILS = [TRAIL, [(-170, -325), (-60, -325), (120, -325), (300, -320), (470, -300)], [(470, -345), (720, -470), (900, -600), (1040, -700), (1040, -800), (1034, -900)]]
LAKE = (858, -330, 168, 66)
# Lake Baikal: its shore ends the land of the Buryats
BAIKAL = [(780, -1570), (900, -1510), (960, -1400), (1020, -1280), (1120, -1180), (1250, -1130), (1390, -1130), (1500, -1220), (1560, -1380), (1500, -1540), (1350, -1650), (1130, -1700), (920, -1670)]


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


# where the land ends: once round it all, then round the mountains in its middle, west and south of the oldest part
EDGE = [rounded(line) for line in ([
    (620, 312), (720, 316), (800, 326), (930, 304), (1080, 272), (1250, 296), (1400, 276), (1500, 262), (1640, 262), (1760, 322), (1900, 330), (2060, 284), (2250, 274), (2420, 296), (2520, 350), (2574, 452), (2530, 560), (2600, 700), (2618, 880), (2520, 960), (2508, 1130), (2612, 1220), (2570, 1370), (2470, 1440), (2540, 1530), (2624, 1640), (2596, 1800), (2500, 1892),
    (2300, 1862), (2100, 1906), (1900, 1850), (1700, 1906), (1612, 1900), (1606, 1970), (1680, 2050), (1840, 2100), (2050, 2066), (2250, 2110), (2420, 2090), (2540, 2170), (2600, 2310), (2550, 2460), (2606, 2600), (2520, 2740), (2370, 2800), (2200, 2770), (2000, 2830), (1780, 2790), (1560, 2840), (1350, 2790),
    (1160, 2820), (1000, 2770), (890, 2680), (800, 2580), (600, 2580), (440, 2570), (310, 2620), (240, 2730), (100, 2810), (-120, 2780), (-340, 2840), (-560, 2790), (-780, 2840), (-980, 2790), (-1140, 2690), (-1190, 2540), (-1130, 2380), (-1200, 2230), (-1130, 2110), (-1050, 2040), (-1050, 1960), (-1160, 1890), (-1230, 1750), (-1180, 1620), (-1100, 1540), (-1140, 1440), (-1230, 1330), (-1200, 1200), (-1130, 1090),
    (-1200, 960), (-1140, 800), (-1190, 640), (-1130, 510), (-980, 440), (-930, 330), (-910, 200), (-980, 90), (-1130, 40), (-1210, -110), (-1150, -280), (-1230, -440), (-1160, -600), (-1220, -780), (-1160, -960), (-1020, -1110), (-840, -1080), (-660, -1150), (-460, -1090), (-300, -1000), (-210, -860), (-260, -700), (-190, -560), (-150, -450), (-50, -396), (50, -396), (110, -420),
    (168, -480), (120, -580), (250, -676), (430, -636), (610, -700), (800, -650), (930, -706), (980, -780), (970, -870), (900, -940), (760, -950), (600, -910), (420, -960), (260, -930), (170, -1040), (230, -1180), (150, -1320), (220, -1450), (380, -1530), (580, -1490), (720, -1540), *BAIKAL[1:6], (1340, -1070), (1220, -980), (1120, -910), (1104, -840), (1120, -760), (1160, -690),
    (1290, -640), (1310, -540), (1196, -468), (1262, -350), (1200, -214), (1050, -150), (900, -104), (740, -126), (590, -124), *((RIDGE + STEP + (3 if k % 2 else -2), -97 + 83 * k) for k in range(6)),
], [
    *((RIDGE - STEP + (3 if k % 2 else -2), 318 - 83 * k) for k in range(6)), (350, -124), (250, -116), (160, -190), (100, -250), (0, -256), (-110, -250), (-200, -170), (-270, -40), (-420, 50), (-600, 80), (-730, 130), (-760, 260), (-730, 380), (-660, 480), (-520, 520), (-380, 490), (-200, 550), (-80, 640), (20, 710), (110, 700), (196, 590), (120, 480), (96, 380), (180, 312), (300, 306),
], [
    (-880, 1490), (-740, 1470), (-560, 1500), (-380, 1500), (-200, 1480), (-60, 1500), (40, 1486), (90, 1500), (120, 1570), (80, 1660), (90, 1790), (200, 1868), (310, 1910), (300, 2010), (400, 2110), (600, 2120), (800, 2080), (1000, 2050), (1090, 1960), (1140, 1870), (1300, 1800), (1400, 1810), (1436, 1890), (1430, 1980), (1370, 2070), (1240, 2160), (1080, 2240), (960, 2310), (870, 2360),
    (760, 2390), (600, 2410), (440, 2400), (330, 2370), (240, 2280), (110, 2180), (-60, 2130), (-260, 2170), (-460, 2100), (-640, 2140), (-790, 2100), (-860, 2030), (-850, 1970), (-740, 1940), (-600, 1970), (-450, 1920), (-370, 1810), (-420, 1700), (-560, 1650), (-720, 1670), (-840, 1620), (-890, 1550),
])]


def in_land(x, y):
    odd = False
    for (ax, ay), (bx, by) in (side for line in EDGE for side in zip(line, [*line[1:], line[0]])):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            odd = not odd
    return odd


S = .6                                                      # people are drawn 110 high


# ---------- on horseback ----------
ME = WHO["me"]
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
        return put(0, 0, running, flip=True) + put(*seat, mounted(RED_ONE, ME, cheer=False, under=" ", bit=(-bit[0] - seat[0], bit[1] - seat[1])), turn=round(pitch * .5 + (7 if view == "side" else 0), 1))
    beat, back = sin(t), view == "back"
    legs = "".join(limb([(x, -34), (x + x * .1, -6 - high)], 8, dark if back else coat, BROWN) + ink(f"M{x - 4} {-3 - high}h8", HAIR, 6) for x, high in ((-10, 9 * max(0, beat)), (10, 9 * max(0, -beat))))
    chest = shape(ring(0, -44, 19, 21), coat, BROWN, fade(dark, 0, -22, 0, -56, .9), wide=3.2)
    boots = "".join(limb([(x * 13, -68), (x * 25, -54), (x * 25, -40)], 10, ME["dark"], ME["line"]) + shape(parts([(x * 25 - 6, -44), (x * 25 - 7, -29)], [(x * 25 - 7, -29), (x * 25 + 7, -29)], [(x * 25 + 7, -29), (x * 25 + 6, -44)]), "#4a2a1c", HAIR, wide=2.6) for x in (-1, 1))
    man = put(0, -38 - 2 * abs(beat), front(ME, 0, back, ((-9, -52), (9, -52)), boots=False))
    if back:
        tail = shape(curve([(-5, -58), (-9, -36), (-6 + 4 * beat, -10), (2 + 4 * beat, -6), (8, -34), (5, -58)], True), hair, HAIR, wide=2.6)
        return legs + man + chest + boots + tail
    nod = 2 * beat
    head = (ink(f"M-9 {-92 + nod}L-11 {-103 + nod}M9 {-92 + nod}L11 {-103 + nod}", BROWN, 7) + ink(f"M-9 {-92 + nod}L-11 {-102 + nod}M9 {-92 + nod}L11 {-102 + nod}", coat, 3)
            + shape(curve([(-10, -88 + nod), (-9, -68 + nod), (-7, -50 + nod), (0, -45 + nod), (7, -50 + nod), (9, -68 + nod), (10, -88 + nod), (0, -95 + nod)], True), coat, BROWN, fade(dark, 0, -44, 0, -72, .8), wide=3)
            + shape(curve([(-5, -95 + nod), (5, -95 + nod), (4, -80 + nod), (0, -72 + nod), (-4, -80 + nod)], True), hair, None) + f'<circle cx="-7" cy="{-77 + nod}" r="1.9" fill="{HAIR}"/><circle cx="7" cy="{-77 + nod}" r="1.9" fill="{HAIR}"/>' + ink(f"M-3 {-51 + nod}v1M3 {-51 + nod}v1", HAIR, 2.6))
    return legs + man + boots + chest + head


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
SNOW = "#f6f8f5"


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


def birch(seed):
    r, out = random.Random(seed), ground(0, -1, 30)
    trunk = curve([(0, 0), (r.uniform(-5, 5), -50), (r.uniform(-8, 8), -118)])
    out += ink(trunk, BROWN, 10) + ink(trunk, "#f3eddc", 5) + ink("".join(f"M{x} {-12 - 15 * k}h4" for k, x in enumerate((-2, 0, -3, 1, -2))), HAIR, 2.2)
    for x, y, a, b in ((-20, -82, 21, 16), (21, -92, 22, 17), (-12, -112, 22, 17), (13, -126, 20, 16)):
        x += r.uniform(-4, 4)
        out += shape(ring(x, y, a, b, 9), r.choice(("#d9b83a", "#a9b84a", "#e0a53c")), "#5a4a1c", fade("#7a7a2c", x + a, y + b, x - 4, y - b, .8), wide=2.8)
    return out


def poplar(seed):
    r = random.Random(seed)
    high, w = r.uniform(150, 184), r.uniform(17, 22)
    crown = curve([(-w * .7, -26), (-w, -high * .45), (-w * .6, -high * .8), (0, -high), (w * .6, -high * .8), (w, -high * .45), (w * .7, -26), (0, -18)], True)
    return ground(0, -1, 26, "#8a5a2a", .7) + ink("M0 0V-40", BROWN, 9) + ink("M0-1V-40", "#c9b48a", 4.4) + shape(crown, ("#5f9a42", "#6fa84a", "#4c8a44")[seed % 3], PINE, fade(PINE, w, -20, -w * .4, -high * .6, .9), wide=3) + inside(crown, *(ink(curve([(x, -34 - 9 * k), (x + 4, -52 - 9 * k), (x + 1, -66 - 9 * k)]), PINE, 1.8, 'opacity=".6"') for k, x in enumerate((-8, 6, -3, 8, -7, 3, -5, 4))))


def oasis():
    """Shallow water in the Gobi, with reeds."""
    pool = ring(0, -10, 62, 17, 14)
    return grain(ring(0, -8, 92, 30), spot("#7f9a45", 0, -8, 90, .9)) + "".join(put(x, y, tuft(0, 0, 44, n, ("#a9a04a", "#7f9a45")), .9) for n, (x, y) in enumerate(((-52, -18), (-30, -24), (24, -25), (48, -20)))) + shape(pool, "#6fb4c0", DEEP, fade(CREAM, 0, -26, 0, -6, .7), wide=3) + ink("M-30-12Q-18-17-4-12M8-7Q20-11 34-7", CREAM, 2.2) + put(64, 0, tuft(0, 0, 40, 9, ("#a9a04a", "#7f9a45")), .9)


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
EARTH = {"snow": ("#e9f0f1", "#7f9cb4"), "wood": ("#4d8c44", PINE), "west": ("#a3a457", "#5a4a2c"), "meadow": ("#86b84f", PINE), "tuva": ("#9db052", "#4a5a2c"), "alp": ("#7cb553", PINE), "sand": ("#ecc878", "#8a4f26"), "red": ("#dc8a48", "#7c2a1c")}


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
frames = lambda name, many, draw, size=S: {f"{name}-{i}": sized(lambda i=i: draw(i), size) for i in range(many)}
grazing = lambda name, draw, size: {name: sized(lambda: draw(False), size), f"{name}-graze": sized(lambda: draw(True), size)}
THINGS = {
    **{f"walk-side-{i}": sized(lambda i=i: walker(ME, i / 8)) for i in range(8)}, **{f"walk-{view}-{i}": sized(lambda i=i, view=view: front(ME, i / 8, view == "back")) for view in ("front", "back") for i in range(8)},
    **{f"ride-{view}-{i}": sized(lambda i=i, view=view: rider(view, i / 8)) for view in ("side", "front", "back") for i in range(8)},
    "ride-stand": sized(lambda: rider("stand", 0)), "grandma": sized(lambda: front(WHO["grandma"], hands=((-13, -58), (13, -58)), held=shape(curve([(-13, -66), (13, -66), (8, -52), (-8, -52)], True), "#fbf4e2", BROWN, wide=2.6) + ink("M-10-65H10", "#d9a679", 3))),
    "herder": sized(lambda: front(WHO["herder"], hands=((-21, -47), (25, -58)), held=ink("M25 2L25-128", BROWN, 5.4) + ink("M25 1L25-127", "#d9a85c", 2.6) + ink(curve([(25, -126), (36, -138), (44, -124), (32, -114), (25, -122)]), HAIR, 2.4))), "girl": sized(lambda: front(WHO["girl"]), .48),
    "musician-0": sized(lambda: musician(0)), "musician-1": sized(lambda: musician(1)), "cameleer": sized(lambda: front(WHO["cameleer"])), "hunter-0": sized(hunter), "hunter-1": sized(lambda: hunter(True)), "taiga": sized(lambda: front(WHO["reindeer"])),
    "bay": sized(lambda: put(0, 0, racer(COURSER, (1, 0, 0, 48, 50), 0, STANDS, 0)[0], flip=True)), "stallion": sized(lambda: nag(*WHITE)), "stallion-graze": sized(lambda: nag(*WHITE, True)), "black-graze": sized(lambda: nag(*BLACK, True)), "red-graze": sized(lambda: nag(*RED_ONE, True)),
    **frames("singer", 2, throat_singer), **frames("biyelgee", 4, biyelgee), **frames("tovshuur", 2, tovshuur), **frames("felt", 2, felt_maker), **frames("muqam", 2, muqam), **frames("atlas", 4, atlas_dancer), **frames("grapple", 2, grapple), **frames("bokh", 4, wrestler), **frames("fire", 4, fire), **frames("khiimori", 4, khiimori, .52),
    **frames("milking", 2, lambda i: milking(i, deer(False))), "kyrgyz": sized(lambda: front(WHO["kyrgyz-man"])), **{f"yokhor-{who}-{view}-{i}": sized(lambda i=i, who=who, view=view: dancer(who == "man", view == "back", i)) for who in ("man", "woman") for view in ("front", "back") for i in range(2)},
    **grazing("takhi", lambda graze: wild("#cfa05c", "#8a6234", "#3a2618", False, graze), .56), **grazing("khulan", lambda graze: wild("#cf9a62", "#9a6236", "#4a3020", True, graze), .54), **grazing("khavtgai", khavtgai, .62), **grazing("saiga", lambda graze: saiga(True, graze), .6), **grazing("doe", lambda graze: saiga(False, graze), .54), **grazing("bear", bear, .6),
    "argali": sized(argali, .62), "ewe": sized(lambda: argali(False), .54), "khuder": sized(musk_deer, .5), **frames("crane", 2, crane, .5), **frames("saker", 2, saker, .6),
    "deer": sized(lambda: deer(False), .66), "deer-graze": sized(lambda: deer(True), .66), "camel": sized(lambda: camel("#c98548", "#94522a", "#57301a", saddle=False), .3), "camel-2": sized(lambda: camel(), .3), "calf": sized(calf, 1), "leopard": sized(leopard, .62),
    "cow": sized(lambda: cow("#a8522a", "#6a2c14", CREAM, 6), .66), "cow-2": sized(lambda: cow("#5b3a2a", "#2f1a12", "#c98a4a", -8), .66), **{f"flock-{i}": sized(lambda animal=animal: animal, .7, flip) for i, (animal, flip) in enumerate(flock())},
    "kid": sized(lambda: goat("#f3ead6", "#b3a88f"), .5), "kid-hop": sized(lambda: put(0, -9, goat("#f3ead6", "#b3a88f"), turn=8), .5),
    **{f"ger-{who}": sized(lambda who=who: home(who), .52) for who in ("herder", "musician", "cameleer", "hunter", "tuva", "oirat", "kyrgyz", "inner")}, "urts": sized(urts, .8), "ger-grandma": sized(grandmas_home, .64), "log-yurt": sized(log_yurt, .6), "serge": sized(serge, .5), "mud-house": sized(mud_house, .62), "ovoo": sized(lambda: ground(0, 6, 180) + ovoo(), .5), **{f"khadag-{i}": sized(lambda i=i: khadag(i / 8), .5) for i in range(8)}, "cart": sized(cart, .55, True), "posts": sized(lambda: put(-215, -122, horse_line()), .5),
    **{f"larch-{i}": sized(lambda i=i: larch(i), .78) for i in range(6)}, **{f"saxaul-{i}": sized(lambda i=i: saxaul(i), .62) for i in range(3)}, **{f"boulder-{i}": sized(lambda i=i: boulder(i), .72) for i in range(3)}, **{f"crag-{i}": sized(lambda i=i: crag(i + 3), .95) for i in range(3)},
    **{f"birch-{i}": sized(lambda i=i: birch(i), .7) for i in range(4)}, **{f"poplar-{i}": sized(lambda i=i: poplar(i), .74) for i in range(3)}, "oasis": sized(oasis, .8),
    **{f"white-larch-{i}": sized(lambda i=i: larch(i + 6, True), .78) for i in range(6)}, **{f"white-boulder-{i}": sized(lambda i=i: boulder(i + 3, snow=True), .72) for i in range(3)}, **{f"white-crag-{i}": sized(lambda i=i: crag(i + 7, .5), .95) for i in range(3)},
    **{f"cliff-{i}": sized(lambda i=i: cliff(i), .9) for i in range(3)}, "hump-0": sized(lambda: hump(3), 1), "hump-1": sized(lambda: hump(8, 190, 60), 1), "deer-stone-0": sized(lambda: deer_stone(1), .66), "deer-stone-1": sized(lambda: deer_stone(2), .56), "stone-man": sized(stone_man, .66),
    "drawings": sized(drawings, .7), "spring": sized(spring, .8), "nest": sized(nest, .8), "bin": sized(trash, .62), "sign": sized(signpost, .7), **{f"bone-{i}": sized(lambda i=i: put(-32, -46, bone(i)), .42) for i in range(4)},
    **{f"tuft-{i}": sized(lambda i=i: tuft(0, 0, 26, i), .7) for i in range(3)},
}


# ---------- where everything stands ----------
# how much room a thing takes on the ground: half its width, half its depth, and how far behind its foot the middle of that is
ROOM = {"larch": (9, 6, 2), "saxaul": (15, 7, 2), "boulder": (30, 11, 7), "crag": (54, 18, 12), "white-larch": (9, 6, 2), "white-boulder": (30, 11, 7), "white-crag": (54, 18, 12), "cliff": (72, 20, 14), "hump-0": (106, 24, 18), "hump-1": (80, 18, 14), "ger": (84, 24, 14), "urts": (48, 16, 8), "log-yurt": (80, 24, 14), "mud-house": (96, 20, 12), "serge": (24, 6, 3), "birch": (7, 5, 2), "poplar": (8, 5, 2), "oasis": (52, 14, 8), "ovoo": (80, 22, 10),
        "cart": (34, 9, 6), "deer-stone": (17, 7, 3), "stone-man": (16, 7, 3), "drawings": (52, 14, 8), "spring": (46, 17, 10), "sign": (6, 4, 1), "bin": (11, 6, 3), "camel": (40, 9, 5), "calf": (22, 6, 3), "cow": (24, 7, 4),
        "flock": (13, 5, 3), "takhi": (26, 7, 4), "deer": (20, 6, 3), "stallion": (28, 8, 4), "black": (28, 8, 4), "red": (28, 8, 4), "nest": (36, 13, 8),
        "singer": (24, 9, 5), "biyelgee": (16, 7, 3), "tovshuur": (24, 9, 5), "felt": (50, 18, -2), "muqam": (84, 20, 2), "atlas": (16, 7, 3), "grapple": (34, 9, 4), "bokh": (18, 7, 3), "fire": (112, 52, 0), "khiimori": (30, 6, 3), "milking": (38, 9, 5), "kyrgyz": (14, 6, 3),
        "khulan": (25, 7, 4), "khavtgai": (26, 7, 4), "saiga": (17, 6, 3), "doe": (15, 5, 3), "bear": (32, 9, 5), "argali": (24, 7, 4), "ewe": (20, 6, 3), "khuder": (12, 5, 3), "crane": (8, 5, 2), "saker": (20, 8, 4)}
# x, y; who only stands there to be looked at
PLACED = [
    ("ger-grandma", 880, 850), ("serge", 1006, 846), ("ger-herder", 640, 880), ("ger-musician", 1985, 905), ("ger-hunter", 116, 850), ("ger-cameleer", 1015, 1500), ("urts", 350, -452), ("urts", 634, -478), ("urts", 262, -290), ("milking", 560, -330), ("cart", 775, 870), ("cart", 2110, 900), ("posts", 545, 1062), ("ovoo", *SPOTS["ovoo"]), ("spring", *SPOTS["spring"]),
    ("drawings", *SPOTS["rocks"]), ("deer-stone-0", *SPOTS["deer"]), ("deer-stone-1", 1945, 508), ("deer-stone-1", 1835, 436), ("deer-stone-0", 1968, 428), ("stone-man", *SPOTS["man"]), ("nest", *SPOTS["eggs"]), ("bin", *SPOTS["bin"]), ("sign", *SPOTS["sign"]),
    ("crag-0", 246, 640), ("crag-2", 190, 762), ("crag-0", 222, 1172), ("crag-1", 330, 838),
    ("white-crag-0", 1108, -592), ("white-crag-2", 1262, -604), ("white-crag-1", 1010, -650), ("white-crag-0", 1130, -470), ("white-crag-2", 172, -604), ("white-crag-0", 1180, -262), ("white-boulder-0", 700, -238), ("white-boulder-1", 1050, -262), ("white-boulder-2", 330, -150), *ROCKS, ("boulder-0", 260, 1240),
    ("cliff-0", 2200, 1622), ("cliff-1", 2300, 1602), ("cliff-2", 2400, 1632), ("cliff-0", 2440, 1722), ("cliff-1", 2372, 1812), ("cliff-0", 2540, 1650), ("cliff-1", 2070, 1500), ("cliff-2", 1930, 1810), ("cliff-0", 2190, 1846),
    ("hump-0", 2060, 420), ("hump-1", 2120, 340), ("hump-0", 2300, 576), ("hump-0", 2470, 590), ("hump-0", 2500, 800), ("hump-0", 2480, 1270), ("hump-1", 2350, 1330), ("hump-1", 1640, 1010), ("hump-0", 1800, 1120),
    ("hump-1", 2250, 1190), ("hump-1", 560, 1190), ("hump-1", 1240, 420), ("hump-0", 1050, 372), ("hump-1", 1720, 400),
    ("camel", *SPOTS["camels"]), ("camel-2", 985, 1625), ("camel-2", 1345, 1520), ("cow", 1205, 1105), ("cow-2", 1262, 1048), ("cow", 1120, 1128), ("flock-0", 770, 1062), ("flock-1", 826, 1040), ("flock-2", 742, 1108), ("flock-3", 812, 1100), ("flock-4", 872, 1080), ("flock-5", 690, 1078),
    ("takhi", *SPOTS["takhi"]), ("takhi", 2420, 430), ("takhi", 2240, 350), ("takhi", 2465, 355), ("deer", 352, -350), ("deer", 590, -396), ("deer", 420, -236), ("deer", 690, -560), ("deer", 520, -560), ("deer", 246, -400), ("khuder", *SPOTS["khuder"]), ("crane", *SPOTS["crane"]), ("crane", 1790, 572), ("saker", *SPOTS["saker"]),
    # Tuva
    ("ger-tuva", -830, -520), ("ger-tuva", -560, -560), ("singer", *SPOTS["tuva"]), ("cow-2", -1010, -330), ("cow", -950, -290), ("cow-2", -1080, -250), ("black-graze", -480, -200), ("red-graze", -400, -240), ("flock-0", -560, -130), ("flock-3", -610, -100), ("flock-1", -520, -90), ("cart", -690, -590), ("boulder-0", -1130, -480), ("hump-0", -1060, -620), ("hump-1", -330, -420),
    # the Buryats
    ("fire", *SPOTS["buryat"]), ("log-yurt", 360, -1330), ("log-yurt", 700, -1390), ("serge", 480, -1270), ("cow", 330, -1080), ("cow-2", 400, -1050), ("cow", 270, -1130), ("red-graze", 860, -1330), ("cart", 540, -1400),
    # the west: Oirats, the saiga, the argali
    ("ger-oirat", -790, 700), ("ger-oirat", -520, 640), ("biyelgee", *SPOTS["oirat"]), ("tovshuur", -580, 722), ("black-graze", -430, 740), ("red-graze", -350, 700), ("camel-2", -880, 820), ("flock-2", -700, 900), ("flock-4", -640, 920), ("flock-0", -750, 930),
    ("saiga", *SPOTS["saiga"]), ("doe", -230, 1080), ("doe", -350, 1110), ("doe", -190, 1030), ("saiga", -400, 1010), ("doe", -260, 990), ("argali", *SPOTS["argali"]), ("ewe", -1070, 690), ("ewe", -960, 690), ("crag-1", -1050, 570), ("crag-0", -920, 560), ("boulder-1", -1100, 760), ("crag-2", -1110, 1000), ("boulder-2", -180, 700),
    # the Kyrgyz
    ("ger-kyrgyz", -620, 1770), ("ger-kyrgyz", -940, 1790), ("felt", *SPOTS["kyrgyz"]), ("kyrgyz", -690, 1845), ("flock-0", -1080, 1780), ("flock-5", -1130, 1740), ("flock-2", -1060, 1820), ("flock-0", -1120, 1810), ("red-graze", -500, 1840), ("black-graze", -1010, 1700),
    # the oasis of the Uyghurs
    ("mud-house", -640, 2330), ("mud-house", -260, 2350), ("mud-house", -900, 2480), ("muqam", *SPOTS["uyghur"]), ("atlas", -470, 2500), ("camel-2", 0, 2560), ("camel-2", 90, 2580), ("camel-2", 180, 2560), ("cart", -340, 2520),
    # the Great Gobi
    ("oasis", 380, 2060), ("bear", *SPOTS["mazaalai"]), ("khavtgai", *SPOTS["khavtgai"]), ("khavtgai", 790, 2060), ("khavtgai", 930, 1985), ("khulan", *SPOTS["khulan"]), ("khulan", 1630, 1740), ("khulan", 1770, 1740), ("khulan", 1590, 1670), ("khulan", 1690, 1790),
    # Inner Mongolia
    ("ger-inner", 1750, 2290), ("ger-inner", 2010, 2300), ("ger-inner", 2230, 2370), ("khiimori", 1880, 2290), ("grapple", *SPOTS["inner"]), ("bokh", 1770, 2420), ("bokh", 2000, 2470), ("cart", 1610, 2330), ("black-graze", 2300, 2550), ("red-graze", 2390, 2600), ("stallion-graze", 2240, 2620), ("red-graze", 2140, 2580), ("black-graze", 2450, 2520),
    ("flock-0", 1300, 2580), ("flock-1", 1360, 2560), ("flock-2", 1240, 2600), ("flock-0", 1330, 2630), ("flock-5", 1400, 2610), ("camel-2", 1080, 2560), ("hump-0", 1200, 2280), ("hump-1", 1480, 2680), ("hump-0", 2100, 2720),
    ("black-graze", 2112, 715), ("red-graze", 2300, 700), ("black-graze", 2318, 800), ("red-graze", 2130, 800),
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
        return (wet > half + 16 and all(in_land(x + a, y + b) for a, b in ((-24, 0), (24, 0), (0, -14), (0, 14))) and (y > 352 or y < 0 or not 90 < x < 890) and all(near_line(x, y, path)[0] > 34 for path in (*PATHS, *TRAILS)) and math.hypot((x - LAKE[0]) / (LAKE[2] + 24), (y - LAKE[1]) / (LAKE[3] + 20)) > 1 and all(math.hypot(x - a, (y - b) * 1.3) > far for a, b in marks)
                and not any(abs(x - a) < room(name)[0] + 12 and b - 105 < y < b for name, a, b in PLACED)      # or it seems to grow out of a roof
                and all(math.hypot(x - a, (y - b) * 1.5) > gap + 1.1 * room(name)[0] for name, a, b in [*PLACED, *out]))
    for kind, many, gap, tries, where in (
            ("larch", 6, 26, 900, lambda: (r.uniform(24, 830), r.uniform(292, 640))), ("larch", 6, 30, 16, lambda: (r.uniform(880, 1480), r.uniform(292, 520))), ("larch", 6, 60, 26, lambda: (r.uniform(1650, 2040), r.uniform(292, 720))), ("larch", 6, 34, 40, lambda: (r.uniform(480, 1320), r.uniform(1090, 1240))), ("larch", 6, 34, 34, lambda: (r.uniform(1440, 1660), r.uniform(720, 1420))),
            ("white-larch", 6, 30, 420, lambda: (r.uniform(110, 1290), r.uniform(-690, -90))), ("white-boulder", 3, 60, 30, lambda: (r.uniform(110, 1290), r.uniform(-690, -90))),
            ("tuft", 3, 24, 260, lambda: (r.uniform(300, 2600), r.uniform(300, 1420))),
            ("boulder", 3, 40, 24, lambda: (r.uniform(20, 440), r.uniform(700, 1240))), ("boulder", 3, 60, 14, lambda: (r.uniform(1700, 2600), r.uniform(820, 1420))), ("saxaul", 3, 60, 60, lambda: (r.uniform(40, 1980), r.uniform(1500, 1900))), ("saxaul", 3, 60, 40, lambda: (r.uniform(320, 1140), r.uniform(1880, 2120))),
            ("larch", 6, 30, 330, lambda: (r.uniform(-1240, -200), r.uniform(-1160, -660))), ("larch", 6, 60, 40, lambda: (r.uniform(-1240, -200), r.uniform(-660, 100))), ("birch", 4, 40, 110, lambda: (r.uniform(150, 1340), r.uniform(-1550, -930))), ("larch", 6, 40, 60, lambda: (r.uniform(150, 1340), r.uniform(-1550, -930))),
            ("boulder", 3, 90, 18, lambda: (r.uniform(-1200, 0), r.uniform(460, 1180))), ("larch", 6, 34, 70, lambda: (r.uniform(-1230, -360), r.uniform(1620, 1970))), ("poplar", 3, 26, 130, lambda: (r.uniform(-1080, -60), r.uniform(2200, 2700))), ("saxaul", 3, 70, 50, lambda: (r.uniform(-1180, 700), r.uniform(2150, 2830))),
            ("tuft", 3, 30, 200, lambda: (r.uniform(880, 2580), r.uniform(2100, 2820))), ("tuft", 3, 30, 110, lambda: (r.uniform(-1200, 0), r.uniform(480, 1260))), ("tuft", 3, 30, 70, lambda: (r.uniform(-1200, -200), r.uniform(-660, 80)))):
        for _ in range(tries):
            x, y = map(round, where())
            wood, glade = (((x - 380) / 440) ** 2 + ((y - 430) / 200) ** 2, ((x - 455) / 150) ** 2 + ((y - 455) / 95) ** 2)
            camp = ((x - 470) / 250) ** 2 + ((y + 400) / 150) ** 2 < 1
            if (kind == "larch" and 0 < x < 840 and y > 0 and (wood > 1 or glade < 1)) or (kind == "white-larch" and camp) or (kind == "saxaul" and 0 < x < 900 and 1540 < y < 1900) or (kind == "poplar" and ((x + 520) / 520) ** 2 + ((y - 2440) / 240) ** 2 > 1) or (kind == "saxaul" and y > 2130 and ((x + 520) / 560) ** 2 + ((y - 2440) / 270) ** 2 < 1):
                continue
            hides = kind in ("larch", "white-larch", "birch", "poplar") and any(abs(x - a) < {"buryat": 170, "uyghur": 125, "kyrgyz": 130}.get(spot, 58) and 0 < y - b < 135 + 60 * (spot == "buryat") for spot, (a, b) in SPOTS.items())
            if not hides and free(x, y, 62, gap):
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
    for trail in TRAILS:
        many = 260 if trail is TRAIL else 170
        for i in range(many):
            b = curve_at(trail, i / many)
            out.append(f'<ellipse cx="{f1(b[0] + (7 if i % 2 else -7) + r.uniform(-3, 3))}" cy="{f1(b[1] + r.uniform(-3, 3))}" rx="4.6" ry="3" fill="#7f9db4"/>')
    return out


SOUTH = [(50, 1640), (110, 1545), (240, 1500), (520, 1450), (820, 1420), (1100, 1452), (1400, 1470), (1640, 1500), (1900, 1450), (2160, 1420), (2400, 1450), (2760, 1430)]      # here begins the sand
MIDDLE = [(-40, 2250), (700, 2250), (860, 2225), (1000, 2150), (1120, 2060), (1240, 1960), (1420, 1990), (2760, 1990)]      # and here it ends, among the mountains


def earth(x, y):
    """What the ground is at x, y."""
    if x > -60 and y < 130:
        return "meadow" if y < -840 and x < 1420 else "snow"
    if (x < 760 and y > 2140) or (x < -40 and y > 2030):
        return "sand"
    if x < -40:
        return "tuva" if y < 330 else "west" if y < 1480 else "alp"
    if y > curve_y(MIDDLE, x):
        return "meadow"
    if y > curve_y(SOUTH, x):
        return "red" if math.hypot(x - 2330, (y - 1690) * 1.6) < 420 else "sand"
    return "wood" if ((x - 390) / 560) ** 2 + ((y - 430) / 280) ** 2 < 1 else "west" if ((x - 40) / 380) ** 2 + ((y - 940) / 350) ** 2 < 1 else "meadow"


def reached():
    """A map of the land, one point for four units: white where one can go, and a little beyond."""
    cell, rand = 4, 240
    taken = Image.new("L", ((WIDE - LEFT + 2 * rand) // cell, (HIGH - TOP + 2 * rand) // cell))
    draw, spot_ = ImageDraw.Draw(taken), lambda x, y: ((x - LEFT + rand) / cell, (y - TOP + rand) / cell)
    for tone, line in zip((255, 0, 0), EDGE):
        draw.polygon([spot_(x, y) for x, y in line], tone)
    return taken, spot_, cell


def snowfield():
    """The taiga beyond the mountains: snow with blue shade, a frozen lake."""
    r = random.Random(21)
    whole = f"M-140 {TOP}H{WIDE + 40}V330H-140Z"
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
    r, out = random.Random(5), collections.defaultdict(list)
    taken, spot_, cell = reached()
    taken = taken.filter(ImageFilter.MaxFilter(13))         # so much air is between the land and the mountains
    draw = ImageDraw.Draw(taken)
    draw.polygon([spot_(x, y) for x, y in ((206, -110), (734, -110), (734, 310), (206, 310))], 255)
    draw.polygon([spot_(x, y) for x, y in rounded(BAIKAL)], 255)
    for (x1, y1, a), (x2, y2, b) in itertools.pairwise(RIVER):
        draw.line([spot_(x1, y1 - 30 * (y1 < 300)), spot_(x2, y2)], 255, round((a + b + 34) / cell))
    look = taken.load()
    def fits(x, y, w, h):
        rows = [(k, y - h * (1 - 2 * k)) for k in (0, .08, .16, .24, .32, .4, .5)]
        return not any(look[min(taken.width - 1, max(0, int(px))), min(taken.height - 1, max(0, int(py)))] for k, py_ in rows for t in (-1, -.5, 0, .5, 1) for px, py in [spot_(x + t * w * k, py_)])
    for h, stones in ((216, "holy"), (280, 0), (215, 0), (160, 0), (118, 0), (84, 0), (58, 0)):
        for row in range(TOP + 190, HIGH + 230, max(12, h // 7)):
            for column in range(LEFT - 110, WIDE + 130, max(16, h // 5)):
                x, y, high = column + r.uniform(-9, 9), row + r.uniform(-7, 7), h * r.uniform(.9, 1.12)
                w = high * r.uniform(1.15, 1.42)
                if stones == "holy":
                    x, y = 1130, 226
                if not fits(x, y, w, high):
                    continue
                home_ = int(x // 300), int(y // 300)        # only what stands in the squares around it can be too near
                if any((abs(a - x) < .55 * w and abs(b - y) < .36 * high) or (c > high * 1.2 and abs(a - x) < .34 * c and -.12 * c < b - y < .4 * c) for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, c, _ in out[home_[0] + i, home_[1] + j]):
                    continue
                kind = earth(x, y)
                stone = stones or r.choice({"snow": ("indigo", "violet", "bone", "indigo", "violet"), "sand": ("gold", "crimson", "bone", "gold"), "red": ("gold", "crimson", "bone", "gold")}.get(kind, ("indigo", "violet", "bone", "gold", "crimson")))
                snow = r.uniform(.4, .56) if kind == "snow" else r.uniform(.2, .36) if kind in ("tuva", "alp") or -200 < y < 330 or stones else r.choice((0, .2)) if kind not in ("sand", "red") and high > 100 else 0
                seed = r.randrange(1, 60)
                out[home_].append((x, y, high, peak(x, y, w, high, stone, seed, snow) + foothills(x, y, w, seed, *EARTH[kind])))
    return [(y - high * 1.1, y + 30, picture) for _, y, high, picture in sorted(itertools.chain(*out.values()), key=lambda m: m[1])]


def waters():
    """Lake Baikal, deep and clear."""
    lake = curve(BAIKAL, True)
    lines = "".join(f"M{f1(x)} {y}q14-7 28 0t28 0" for n, y in enumerate(range(-1670, -1130, 26)) for x in range(840 + n % 3 * 40, 1540, 118))
    return ink(lake, "#e8dfb4", 34) + shape(lake, "#3f93ae", DEEP, fade("#123f58", 1500, -1600, 1050, -1200, .95), fade("#a9dfe0", 900, -1300, 1120, -1420, .7), wide=4.6) + inside(lake, ink(lines, "#d9f0ec", 2.2, 'opacity=".75"'), ink(lake, "#9fd6dc", 15, 'opacity=".6"'))


def land():
    """The whole ground: meadow, forest floor, stony west, Gobi, red earth, and the lands around it; the river, the lakes, the ways; and the snow in the north."""
    r = random.Random(7)
    whole = f"M{LEFT - 40} {TOP - 40}H{WIDE + 40}V{HIGH + 40}H{LEFT - 40}Z"
    gobi = f"M50 1200H{WIDE + 40}V1990" + "".join(f"L{x} {y}" for x, y in MIDDLE[-2:0:-1]) + "H50Z"      # what the sand of the south can cover
    sand = curve(SOUTH) + f"L{WIDE + 40} 2260L50 2260Z"
    stain = lambda tone, x, y, a, b, strong=.95: f'<g transform="translate({x} {y}) scale(1 {b / a:.3f})">{grain(ring(0, 0, a, a, 20), spot(tone, 0, 0, a, strong))}</g>'
    def drift(tone, x1, x2, y1, y2, *way):
        """Sand or snow that is blown over a border, less and less along the way."""
        return [grain(f"M{x1} {y1}H{x2}V{y2}H{x1}Z", fade(tone, *way, 1))] * 2
    out = [f'<path d="{whole}" fill="#8fbd55"/>', grain(whole, fade("#6ba347", 0, 300, 0, 1500, .55, .5)), stain("#2f7038", 390, 430, 620, 330), stain("#3f7f3c", 390, 440, 520, 260, .8), stain("#c2a066", 60, 960, 440, 420), stain("#a98a58", 30, 900, 280, 320, .8), stain("#c9c85a", 2050, 760, 560, 300, .5), stain("#d6cc62", 980, 980, 380, 200, .45),
           *[stain("#c3b75c", -700, -260, 800, 560, .8)] * 2, stain("#4f8a44", -720, -960, 760, 360), stain("#3f7f3c", -720, -980, 620, 260, .8), stain("#d3c04c", 560, -1230, 640, 330, .8), *[stain("#c9ab66", -600, 820, 860, 480, .8)] * 2, stain("#a98a58", -1010, 700, 330, 330, .8), stain("#86ad52", -430, 1330, 470, 230), *[stain("#58a04e", -800, 1800, 620, 300, .8)] * 2, *[stain("#d3cf62", 1760, 2430, 1000, 430, .7)] * 2, stain("#7fb04a", 1200, 2650, 460, 200, .6),
           inside(gobi, grain(curve([(x, y - 70) for x, y in SOUTH]) + f"L{WIDE + 40} 2260L50 2260Z", fade("#e6bf6c", 0, 1500, 0, 1380, 1)), grain(sand, fade("#ecc878", 0, 1450, 0, 1500, 1, 1)), f'<path d="{curve([(x, y + 46) for x, y in SOUTH])}L{WIDE + 40} 2260L50 2260Z" fill="#ecc878"/>'),
           stain("#cf6a35", 2330, 1690, 480, 300), stain("#b9502a", 2330, 1700, 300, 190, .7), *drift("#ecc878", 1240, 1900, 1986, 2110, 0, 1990, 0, 2110),
           f'<path d="M{LEFT - 40} 2060H600V{HIGH + 40}H{LEFT - 40}Z" fill="#ecc878"/>', *drift("#ecc878", -1240, -300, 1930, 2064, 0, 2060, 0, 1930), *drift("#ecc878", 596, 780, 2330, 2660, 600, 0, 780, 0), stain("#7fa84a", -520, 2440, 600, 290), stain("#6b9a42", -520, 2430, 420, 190, .8), stain("#c98f4a", 600, 1990, 420, 150, .5)]
    wet = lambda x, y, more: near_line(x, y, RIVER)[0] < near_line(x, y, RIVER)[1] + more
    dry = lambda x, y: earth(x, y) in ("sand", "red") and ((x + 520) / 520) ** 2 + ((y - 2440) / 240) ** 2 > 1
    taken, spot_, _ = reached()
    look = taken.filter(ImageFilter.MaxFilter(31)).load()
    seen = lambda x, y: look[tuple(map(int, spot_(x, y)))]
    # strokes of grass, and ripples where it is sand
    tones, y = collections.defaultdict(str), TOP + 14.0
    while y < HIGH:
        x = LEFT + r.uniform(0, 40)
        while x < WIDE:
            kind = earth(x, y)
            if seen(x, y) and kind != "snow" and not wet(x, y, 10) and all(near_line(x, y, path)[0] > 15 for path in PATHS):
                s = r.uniform(5, 9)
                if dry(x, y):
                    tones[kind] += f"M{f1(x)} {f1(y)}q{f1(s)} {f1(-s * .5)} {f1(s * 2)} 0t{f1(s * 2)} 0"
                else:
                    tones["meadow" if kind == "sand" else kind] += f"M{f1(x)} {f1(y)}q{f1(s * .5)} {f1(-s * .8)} {f1(s * 1.3)} {f1(-s * .1)}"
            x += r.uniform(26, 74) * (1.7 if kind in ("sand", "red") else 1)
        y += r.uniform(13, 20)
    out += [ink(tones[kind], tone, 1.8, f'opacity="{thick}"') for kind, tone, thick in (("meadow", "#3f7a34", .6), ("wood", "#1f4a30", .7), ("west", "#7a5a34", .6), ("tuva", "#4f6a2c", .6), ("alp", "#2f6a34", .6), ("sand", "#c08a3e", .6), ("red", "#7c2a1c", .5))]
    for tone, many in (("#f4d23c", 260), ("#fbf4e2", 220), ("#c08fc6", 170), ("#e2583a", 100)):
        for _ in range(many):
            x, y = r.uniform(LEFT, WIDE), r.uniform(TOP, HIGH)
            if seen(x, y) and not wet(x, y, 24) and earth(x, y) in ("meadow", "wood", "tuva", "alp"):
                out.append("".join(f'<circle cx="{f1(x + r.uniform(-16, 16))}" cy="{f1(y + r.uniform(-8, 8))}" r="{f1(r.uniform(1.6, 2.6))}" fill="{tone}"/>' for _ in range(9)))
    for path in PATHS:                                      # where many have gone
        d = curve(path)
        out += [ink(d, "#dcc588", 21, 'opacity=".5"'), ink(d, "#e6d29a", 13, 'opacity=".75"'), ink(curve([(x - 3, y - 4) for x, y in path]), "#b99a5a", 1.8, 'opacity=".8" stroke-dasharray="26 14 40 18"')]
    left, right = banks(RIVER)
    bed = parts(left, right[::-1])
    out += [ink(curve([p[:2] for p in RIVER]), "#c6d77c", 104, 'opacity=".55"'), ink(bed, "#d9d08a", 22, 'opacity=".6"'), shape(bed, "#4f9fb0", DEEP, fade("#1f6078", 0, 1500, 900, 800, .8), wide=4.6), waters()]
    for x, y in FORDS:                                      # light water over gravel, and flat stones
        shoal = ring(x, y, 62, 50, 18)
        out.append(inside(bed, grain(shoal, spot("#eadfae", x, y, 62, 1)), grain(shoal, spot("#eadfae", x, y, 54, .9)), *(shape(ring(x + dx, y + dy, a, a * .6, 8), tone, "#3f4648", fade(SLATE, x + dx + a, y + dy + a, x + dx - a, y + dy - a, .7), wide=2.2)
                   for dx, dy, a, tone in ((-34, -8, 9, "#c9c4b2"), (-14, 9, 10, "#d8c9a4"), (6, -10, 8, "#a7aca6"), (24, 7, 10, "#c9c4b2"), (42, -9, 8, "#bda98a"), (-48, 14, 7, "#a7aca6"), (2, 24, 7, "#c9c4b2"), (-4, -28, 7, "#d8c9a4")))))
    out += [dune(x, y, w, h, i) for i, (x, y, w, h) in enumerate(((250, 1610, 330, 74), (700, 1590, 360, 84), (450, 1690, 420, 110), (820, 1712, 380, 88), (220, 1740, 320, 84), (560, 1800, 440, 104), (330, 1880, 360, 84), (760, 1890, 340, 74),
                                                                          (-1010, 2690, 330, 80), (-700, 2760, 380, 84), (-250, 2720, 360, 78), (60, 2690, 360, 86), (-60, 2260, 280, 64), (-1080, 2330, 240, 60)))]
    # fields of the oasis, and the water that is led to them
    ditch = curve([(-1000, 2300), (-820, 2380), (-740, 2560), (-540, 2600), (-300, 2590), (-140, 2660)])
    out += [ink(ditch, "#4a7a3a", 13), ink(ditch, "#6fb4c0", 7), *(shape(poly((x, y), (x + 104, y - 6), (x + 116, y + 46), (x - 6, y + 50)), tone, "#4a5a2c", fade(PINE, x + 100, y + 50, x + 30, y, .5), wide=2.6) + ink("".join(f"M{x + 8} {y + k}l98-5" for k in range(8, 48, 9)), "#4f7a34", 2.4, 'opacity=".7"') for x, y, tone in ((-700, 2620, "#a9b84a"), (-570, 2624, "#8fae48"), (-430, 2616, "#c9b84a")))]
    sky = f"M{LEFT - 40} {TOP - 40}H{WIDE + 40}V{TOP + 220}H{LEFT - 40}Z"
    crest = curve([(-60, 240), (180, 240), (300, 60), (380, 10), (560, 10), (640, 60), (760, 240), (1420, 220), (1560, 130), (1700, 220), (2100, 236), (WIDE + 60, 240)])
    strip = f"M{RIDGE - BRIM - 6}-20H{RIDGE + BRIM + 6}V330H{RIDGE - BRIM - 6}Z"
    north = f"{crest}V{TOP - 40}H1650V-1080H1420V-850H-60Z"
    out += [*drift("#eef3f2", -220, -56, -540, -120, -60, 0, -220, 0), *drift("#eef3f2", 60, 1330, -970, -846, 0, -850, 0, -970), inside(north, *snowfield()),
            f'<path d="{sky}" fill="#a9cdbf"/>', grain(sky, fade("#4f98a4", 0, TOP, 0, TOP + 220, .9)), *(put(x, y, cloud(560, (2, 4), n, .1)[2], .42) for n, x, y in ((6, LEFT + 60, TOP + 14), (9, -520, TOP + 10), (4, 260, TOP + 2), (6, 1100, TOP + 14), (9, 2000, TOP + 6))),
            # out of the grass and into the snow
            grain(strip, fade("#eef3f2", 0, 30, 0, 300, 1)), grain(strip, fade("#eef3f2", 0, 60, 0, 200, 1)), f'<path d="M{RIDGE - BRIM - 6}-20H{RIDGE + BRIM + 6}V36H{RIDGE - BRIM - 6}Z" fill="#eef3f2"/>', *footprints(),
            abyss()]
    return "".join(out)


f1 = lambda x: f"{x:.1f}"


def curve_y(line, x):
    """How high a line that runs from left to right is at x."""
    x = min(max(x, line[0][0]), line[-1][0])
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
        out = sheet(chrome, WIDE - LEFT + 2 * edge, bottom - top + 2 * edge, put(edge - LEFT, edge - top, body), SHARP, 1.3).crop((rim, rim, rim + round((WIDE - LEFT) * SHARP), rim + high))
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
        field = parts([(616, -20), (610, 60), (604, 130), (568, 176), (558, 240), (568, 310), (560, 372)], [(560, 372), (620, 386), (700, 372), (840, 388)], [(840, 388), (840, -20)], [(840, -20), (616, -20)])
        hook, line = curve([(566, 104), (584, 62), (632, 46), (680, 66), (688, 112), (656, 146), (634, 172), (632, 200)]), "#3f3d3a"
        dot = ring(632, 244, 5, 5)
        veil = sheet(chrome, chart.width, chart.height, f'<path d="{field}" fill="#b5b2aa" opacity=".62"/>' + grain(field, spot("#8d8a84", 700, 180, 260, .7)) + ink(field, line, 3) + put(66, 40, "".join(ink(d, line, 52) for d in (hook, dot)) + "".join(ink(d, "#f3ead2", 38) for d in (hook, dot))), 1)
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
export const LAND = {{left: {LEFT}, right: {WIDE}, top: {TOP}, low: {HIGH}, across: {ACROSS}, down: {DOWN}}};
/* x, y, half the width. Where one can ride through: x, y. */
export const RIVER = {water()}, FORDS = {[list(p) for p in FORDS]};
/* Where the land ends: a line around it, and lines around the mountains in its middle: x, y. */
export const EDGE = {[[list(p) for p in line] for line in EDGE]};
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
            px, py, w, h, left, top = spots.get(name) or spots[name + "-0"]
            thing = sprites.crop((px, py, px + w, py + h)).resize((round(w / 2 * SHARP), round(h / 2 * SHARP)))
            whole.alpha_composite(thing, (round((x - LEFT + left) * SHARP), round((y - TOP + top) * SHARP)))
        unknown(whole.convert("RGB").resize((816, 960), Image.LANCZOS)).save(folder / "chart.webp", quality=78, method=6)
    if "medal" in chosen:
        paint({"steppe/medal": lambda: (200, 200, medal())}, None, 2, 2)
