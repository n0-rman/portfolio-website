#!/usr/bin/env python3
"""Paints Steppe Explorer in the manner of the wallpaper (tools/paint.py): desktop/art/steppe/*.webp.

    python tools/steppe.py                 all of it
    python tools/steppe.py things medal    only these: things, ground, chart, medal

The land is seen from above and what stands on it from the front, as on the old painted maps of a day in Mongolia. This file decides where
everything is; `things` and `ground` write that down for the game in desktop/games/steppe/land.js.
"""
import itertools, json, math, random, sys

from camp import BLACK, BLUE, HAIR, RED_ONE, SKIN, WHITE, cart, cos, cow, ger, horse, horse_line, limb, sin, walker
from ger import fiddle, horns, ring
from paint import (BROWN, CREAM, DEEP, FLAME, LEAF, OCHRE, OLIVE, PINE, ROOT, RUST, SKY, SLATE, Chrome, Image,
                   camel, clear, cloud, curve, defs, fade, grain, ink, inside, khadag, mound, ovoo, pack, paint, parts, peak, put, ribbon, shape, sheet, spot, tuft)
from race_things import FIELD, FOLK, disc, goat, ground, mounted, nag, poly, sheep
from room import bone

WIDE, HIGH, SHARP = 2640, 1920, 1.6
ACROSS, DOWN = 4, 3                                         # the ground is cut into so many pictures
NORTH = 262                                                 # the mountains stand above this line

# the river from the mountains to the west: x, y, half its width; and where one can ride through it
RIVER = [(1566, 236, 9), (1530, 330, 25), (1590, 470, 31), (1650, 600, 34), (1570, 730, 36), (1410, 830, 38), (1340, 960, 40), (1390, 1090, 40), (1290, 1200, 42), (1080, 1262, 44),
         (850, 1250, 44), (630, 1318, 46), (390, 1392, 47), (170, 1372, 48), (-70, 1420, 50)]
FORDS = [(1632, 640), (965, 1258)]

SPOTS = {
    "start": (905, 968), "grandma": (985, 905), "herder": (700, 985), "girl": (1165, 985), "musician": (2050, 985), "camels": (1215, 1600), "cameleer": (1090, 1562), "hunter": (205, 905), "reindeer": (455, 455),
    "ovoo": (1175, 610), "spring": (775, 470), "rocks": (120, 1235), "deer": (1885, 470), "man": (2430, 1075), "takhi": (2330, 385), "eggs": (2290, 1690), "dunes": (560, 1690),
    "stallion": (2215, 745), "leopard": (75, 640), "bin": (185, 1790), "sign": (1690, 1370),
}
KIDS = [(300, 660), (1385, 395), (455, 1235)]
BONES = [(1040, 735), (612, 640), (215, 330), (1445, 545), (820, 1140), (335, 1085), (1790, 640), (2560, 870), (2080, 1235), (1500, 1770), (2545, 1840), (820, 1830)]
PATHS = [[(905, 960), (700, 1010), (430, 960), (240, 930)], [(905, 960), (1000, 780), (1140, 690)], [(700, 980), (640, 740), (720, 560), (560, 480), (470, 480)], [(905, 960), (1165, 1005), (1040, 1150), (965, 1258), (960, 1420), (1120, 1590)],
         [(1140, 690), (1400, 650), (1632, 640), (1830, 700), (2050, 1000), (2300, 1060), (2430, 1090)], [(1830, 700), (1885, 500)], [(2050, 1000), (1900, 1210), (1690, 1390), (1400, 1500), (1140, 1590)], [(1690, 1390), (1960, 1580), (2230, 1690)],
         [(960, 1420), (760, 1560), (580, 1700)], [(1830, 700), (2040, 590), (2150, 480), (2290, 420)]]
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


def rider(view, t):
    """On the brown horse: from the side (to the left), from the front, from behind."""
    coat, dark, hair = RED_ONE
    if view == "side":
        return put(0, 24, mounted(RED_ONE, FOLK["blue"], cheer=False, under=put(0, -24, horse(t, *RED_ONE))))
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
def larch(seed):
    r = random.Random(seed)
    high, wide = r.uniform(128, 160), r.uniform(29, 35)
    tone, dark = [("#5f9a42", "#24482e"), ("#4c8a44", "#1f4030"), ("#7aa545", "#2f5530")][seed % 3]
    out = ground(0, -1, 34) + ink(f"M0 0V{-high * .4}", BROWN, 11) + ink(f"M0-1V{-high * .4}", "#8a5a34", 6)
    for i in range(5):                                      # from the lowest branches up
        y, w = -high * (.16 + .15 * i), wide * (1 - .17 * i)
        hem = [(-w + 2 * w * k / 6, y + (5 if k % 2 else -1) + r.uniform(-2, 2) + 5 * (1 - abs(k - 3) / 3)) for k in range(7)]
        out += shape(parts([(0, y - high * .27), (-w * .42, y - high * .1), hem[0]], hem, [hem[-1], (w * .42, y - high * .1), (0, y - high * .27)]), tone, PINE, fade(dark, w, y + 6, -w * .4, y - high * .2, .9), wide=3)
    return out


def saxaul(seed):
    r = random.Random(seed)
    out, tufts = ground(0, -1, 40, "#8a5a2a", .6), ""
    for a in (-1.2, -.5, .15, .8, 1.35):
        x, y = 46 * math.sin(a) * r.uniform(.8, 1.1), -58 * math.cos(a * .8) * r.uniform(.8, 1.1)
        out += ink(curve([(0, 0), (x * .3 + r.uniform(-6, 6), y * .5), (x, y)]), BROWN, 8) + ink(curve([(0, 0), (x * .3, y * .5), (x, y)]), "#a07a52", 3)
        tufts += put(x, y + 9, tuft(0, 0, 30, seed + int(a * 10), ("#8c9a4a", "#6d8a45")), .8)
    return out + tufts


def boulder(seed, tones=("#a7a9b4", "#5c5a72", "#302e44")):
    r, (light, dark, line) = random.Random(seed), tones
    w, h = r.uniform(38, 50), r.uniform(44, 66)
    d = poly(*[(round(x * w), round(-y * h)) for x, y in ((-1, 0), (-.94, .42), (-.55, .84), (-.1, 1), (.42, .9), (.86, .5), (1, 0))])
    ridge = f"M{-.1 * w:.0f} {-h:.0f}L{.08 * w:.0f} {-.58 * h:.0f}L{-.12 * w:.0f} {-.3 * h:.0f}L{.05 * w:.0f} 0"
    return ground(0, 0, w * 1.2) + shape(d, light, None) + inside(d, f'<path d="{ridge}H{w + 9:.0f}V{-h - 9:.0f}Z" fill="{dark}" opacity=".72"/>', grain(d, fade(line, 0, 2, 0, -h * .7, .8))) + ink(ridge + f"M{.08 * w:.0f} {-.58 * h:.0f}L{.62 * w:.0f} {-.4 * h:.0f}", line, 2.2) + ink(d, line, 3.4)


def crag(seed):
    return ground(0, 0, 80) + peak(0, 2, 128, 128, ("violet", "bone", "indigo")[seed % 3], seed)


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


def orts():
    """The tent of the reindeer herders: poles, and canvas around them."""
    cone = parts([(-9, -128), (-38, -62), (-62, 0)], [(-62, 0), (0, 9), (62, 0)], [(62, 0), (38, -62), (9, -128)], [(9, -128), (-9, -128)])
    poles = "M-26-166L10-118M-8-172L2-118M12-172L-4-118M30-164L-10-118"
    return (ground(0, 2, 78) + ink(poles, BROWN, 7) + ink(poles, "#b8692c", 3) + shape(cone, "#efe2c2", "#5a4a3c", fade("#a08c68", 62, 0, -10, -60, .95), wide=4) + inside(cone, ink("M-3-128L-24 8M8-128L36 6", "#8d7a5a", 2.4))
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
    "ride-stand": sized(lambda: mounted(RED_ONE, FOLK["blue"], cheer=False)), "grandma": sized(lambda: front(WHO["grandma"], hands=((-13, -58), (13, -58)), held=shape(curve([(-13, -66), (13, -66), (8, -52), (-8, -52)], True), "#fbf4e2", BROWN, wide=2.6) + ink("M-10-65H10", "#d9a679", 3))),
    "herder": sized(lambda: front(WHO["herder"], hands=((-21, -47), (25, -58)), held=ink("M25 2L25-128", BROWN, 5.4) + ink("M25 1L25-127", "#d9a85c", 2.6) + ink(curve([(25, -126), (36, -138), (44, -124), (32, -114), (25, -122)]), HAIR, 2.4))), "girl": sized(lambda: front(WHO["girl"]), .48),
    "musician-0": sized(lambda: musician(0)), "musician-1": sized(lambda: musician(1)), "cameleer": sized(lambda: front(WHO["cameleer"])), "hunter": sized(hunter), "taiga": sized(lambda: front(WHO["reindeer"])),
    "bay": sized(lambda: nag(*RED_ONE)), "stallion": sized(lambda: nag(*WHITE)), "stallion-graze": sized(lambda: nag(*WHITE, True)), "black-graze": sized(lambda: nag(*BLACK, True)), "red-graze": sized(lambda: nag(*RED_ONE, True)), "takhi": sized(lambda: takhi(False), .56), "takhi-graze": sized(lambda: takhi(True), .56),
    "deer": sized(lambda: deer(False), .66), "deer-graze": sized(lambda: deer(True), .66), "camel": sized(lambda: camel("#c98548", "#94522a", "#57301a", saddle=False), .3), "camel-2": sized(lambda: camel(), .3), "calf": sized(calf, 1), "leopard": sized(leopard, .62),
    "cow": sized(lambda: cow("#a8522a", "#6a2c14", CREAM, 6), .66), "cow-2": sized(lambda: cow("#5b3a2a", "#2f1a12", "#c98a4a", -8), .66), **{f"flock-{i}": sized(lambda animal=animal: animal, .7, flip) for i, (animal, flip) in enumerate(flock())},
    "kid": sized(lambda: goat("#f3ead6", "#b3a88f"), .5), "kid-hop": sized(lambda: put(0, -9, goat("#f3ead6", "#b3a88f"), turn=8), .5),
    "ger": sized(lambda: ground(0, 6, 190) + ger(4), .52), "orts": sized(orts, .8), "ovoo": sized(lambda: ground(0, 6, 180) + ovoo(), .5), **{f"khadag-{i}": sized(lambda i=i: khadag(i / 8), .5) for i in range(8)}, "cart": sized(cart, .55, True), "posts": sized(lambda: put(-215, -122, horse_line()), .5),
    **{f"larch-{i}": sized(lambda i=i: larch(i), .78) for i in range(6)}, **{f"saxaul-{i}": sized(lambda i=i: saxaul(i), .62) for i in range(3)}, **{f"boulder-{i}": sized(lambda i=i: boulder(i), .72) for i in range(3)}, **{f"crag-{i}": sized(lambda i=i: crag(i + 3), .95) for i in range(3)},
    **{f"cliff-{i}": sized(lambda i=i: cliff(i), .9) for i in range(3)}, "hump-0": sized(lambda: hump(3), 1), "hump-1": sized(lambda: hump(8, 190, 60), 1), "deer-stone-0": sized(lambda: deer_stone(1), .66), "deer-stone-1": sized(lambda: deer_stone(2), .56), "stone-man": sized(stone_man, .66),
    "drawings": sized(drawings, .7), "spring": sized(spring, .8), "nest": sized(nest, .8), "bin": sized(trash, .62), "sign": sized(signpost, .7), **{f"bone-{i}": sized(lambda i=i: put(-32, -46, bone(i)), .42) for i in range(4)},
    **{f"tuft-{i}": sized(lambda i=i: tuft(0, 0, 26, i), .7) for i in range(3)},
}


# ---------- where everything stands ----------
# how much room a thing takes on the ground: half its width, half its depth, and how far behind its foot the middle of that is
ROOM = {"larch": (9, 6, 2), "saxaul": (15, 7, 2), "boulder": (30, 11, 7), "crag": (54, 18, 12), "cliff": (72, 20, 14), "hump-0": (106, 24, 18), "hump-1": (80, 18, 14), "ger": (84, 24, 14), "orts": (48, 16, 8), "ovoo": (80, 22, 10),
        "cart": (34, 9, 6), "deer-stone": (17, 7, 3), "stone-man": (16, 7, 3), "drawings": (52, 14, 8), "spring": (46, 17, 10), "sign": (6, 4, 1), "bin": (11, 6, 3), "camel": (40, 9, 5), "calf": (22, 6, 3), "cow": (24, 7, 4),
        "flock": (13, 5, 3), "takhi": (26, 7, 4), "deer": (20, 6, 3), "stallion": (28, 8, 4), "black": (28, 8, 4), "red": (28, 8, 4), "nest": (36, 13, 8)}
# x, y; who only stands there to be looked at
PLACED = [
    ("ger", 880, 850), ("ger", 640, 880), ("ger", 1985, 905), ("ger", 112, 850), ("ger", 1015, 1500), ("orts", 370, 400), ("orts", 560, 345), ("cart", 775, 870), ("cart", 2110, 900), ("posts", 545, 1062), ("ovoo", *SPOTS["ovoo"]), ("spring", *SPOTS["spring"]),
    ("drawings", *SPOTS["rocks"]), ("deer-stone-0", *SPOTS["deer"]), ("deer-stone-1", 1945, 508), ("deer-stone-1", 1835, 436), ("deer-stone-0", 1968, 428), ("stone-man", *SPOTS["man"]), ("nest", *SPOTS["eggs"]), ("bin", *SPOTS["bin"]), ("sign", *SPOTS["sign"]),
    ("crag-0", 172, 650), ("crag-1", 52, 742), ("crag-2", 168, 762), ("crag-1", 8, 560), ("crag-0", 26, 1010), ("crag-2", 34, 1160), ("crag-0", 222, 1172), ("crag-1", 330, 838), ("boulder-0", 260, 1240), ("boulder-1", 20, 1262),
    ("cliff-0", 2200, 1622), ("cliff-1", 2300, 1602), ("cliff-2", 2400, 1632), ("cliff-0", 2440, 1722), ("cliff-1", 2372, 1812), ("cliff-2", 2560, 1560), ("cliff-0", 2590, 1690), ("cliff-1", 2070, 1500), ("cliff-2", 1930, 1810), ("cliff-1", 2440, 1896), ("cliff-0", 2190, 1880),
    ("hump-0", 2060, 420), ("hump-1", 2120, 340), ("hump-0", 2300, 576), ("hump-0", 2470, 590), ("hump-0", 2590, 510), ("hump-1", 2600, 420), ("hump-0", 2590, 790), ("hump-1", 2610, 1010), ("hump-0", 2560, 1290), ("hump-1", 2390, 1330), ("hump-1", 1640, 1010), ("hump-0", 1800, 1120),
    ("hump-1", 2250, 1190), ("hump-1", 560, 1190), ("hump-1", 1240, 420), ("hump-0", 1050, 372), ("hump-1", 1720, 400),
    ("camel", *SPOTS["camels"]), ("camel-2", 985, 1625), ("camel-2", 1345, 1520), ("cow", 1205, 1105), ("cow-2", 1262, 1048), ("cow", 1120, 1128), ("flock-0", 770, 1062), ("flock-1", 826, 1040), ("flock-2", 742, 1108), ("flock-3", 812, 1100), ("flock-4", 872, 1080), ("flock-5", 690, 1078),
    ("takhi", *SPOTS["takhi"]), ("takhi", 2420, 430), ("takhi", 2240, 350), ("takhi", 2465, 355), ("deer", 325, 505), ("deer", 560, 430), ("deer", 500, 540), ("black-graze", 2112, 715), ("red-graze", 2300, 700), ("black-graze", 2318, 800), ("red-graze", 2130, 800),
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
        return (wet > half + 16 and all(near_line(x, y, path)[0] > 34 for path in PATHS) and all(math.hypot(x - a, (y - b) * 1.3) > far for a, b in marks)
                and not any(abs(x - a) < room(name)[0] + 12 and b - 105 < y < b for name, a, b in PLACED)      # or it seems to grow out of a roof
                and all(math.hypot(x - a, (y - b) * 1.5) > gap + 1.1 * room(name)[0] for name, a, b in [*PLACED, *out]))
    for kind, many, gap, tries, where in (
            ("larch", 6, 26, 900, lambda: (r.uniform(24, 830), r.uniform(292, 640))), ("larch", 6, 30, 16, lambda: (r.uniform(880, 1480), r.uniform(292, 520))), ("larch", 6, 60, 26, lambda: (r.uniform(1650, 2040), r.uniform(292, 720))), ("larch", 6, 34, 40, lambda: (r.uniform(480, 1320), r.uniform(1090, 1240))), ("larch", 6, 34, 34, lambda: (r.uniform(1440, 1660), r.uniform(720, 1420))),
            ("tuft", 3, 24, 260, lambda: (r.uniform(300, 2600), r.uniform(300, 1420))),
            ("boulder", 3, 40, 24, lambda: (r.uniform(20, 440), r.uniform(700, 1240))), ("boulder", 3, 60, 14, lambda: (r.uniform(1700, 2600), r.uniform(820, 1420))), ("saxaul", 3, 60, 60, lambda: (r.uniform(40, 1980), r.uniform(1500, 1900)))):
        for _ in range(tries):
            x, y = map(round, where())
            wood, glade = (((x - 380) / 440) ** 2 + ((y - 430) / 200) ** 2, ((x - 455) / 150) ** 2 + ((y - 455) / 95) ** 2)
            if (kind == "larch" and x < 840 and (wood > 1 or glade < 1)) or (kind == "saxaul" and x < 900 and y > 1540):
                continue
            if free(x, y, 62, gap):
                out.append((f"{kind}-{r.randrange(many)}", x, y))
    return out


def room(name):
    return next((space for kind, space in ROOM.items() if name.startswith(kind)), (0, 0, 0))


STAND = sorted([*PLACED, *grown()], key=lambda thing: thing[2])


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


def banks():
    left, right = [], []
    for i, (x, y, half) in enumerate(RIVER):
        a, b = RIVER[max(0, i - 1)], RIVER[min(len(RIVER) - 1, i + 1)]
        long = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / long * half, (b[0] - a[0]) / long * half
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    return left, right


def water():
    """The river as the game knows it, four points where the painter has one: x, y, half its width."""
    left, right = banks()
    along = lambda line, i, t: [((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) / 2 for a, b, c, d in zip(line[max(0, i - 1)], line[i], line[i + 1], line[min(len(line) - 1, i + 2)])]
    ends = [(along(left, i, t / 4), along(right, i, t / 4)) for i in range(len(RIVER) - 1) for t in range(4)] + [(left[-1], right[-1])]
    return [[round((a + c) / 2), round((b + d) / 2), round(math.hypot(a - c, b - d) / 2)] for (a, b), (c, d) in ends]


def land():
    """The whole ground: meadow, forest floor, stony west, Gobi, red earth; the river, the ways, the mountains in the north."""
    r = random.Random(7)
    whole = f"M-40-40H{WIDE + 40}V{HIGH + 40}H-40Z"
    south = [(-40, 1512), (240, 1500), (520, 1450), (820, 1420), (1100, 1452), (1400, 1470), (1640, 1500), (1900, 1450), (2160, 1420), (2400, 1450), (2680, 1430)]
    sand = curve(south) + f"L{WIDE + 40} {HIGH + 40}L-40 {HIGH + 40}Z"
    stain = lambda tone, x, y, a, b, strong=.95: f'<g transform="translate({x} {y}) scale(1 {b / a:.3f})">{grain(ring(0, 0, a, a, 20), spot(tone, 0, 0, a, strong))}</g>'
    out = [f'<path d="{whole}" fill="#8fbd55"/>', grain(whole, fade("#6ba347", 0, 300, 0, 1500, .55, .5)), stain("#2f7038", 390, 430, 620, 330), stain("#3f7f3c", 390, 440, 520, 260, .8), stain("#c2a066", 60, 960, 440, 420), stain("#a98a58", 30, 900, 280, 320, .8), stain("#c9c85a", 2050, 760, 560, 300, .5), stain("#d6cc62", 980, 980, 380, 200, .45),
           grain(curve([(x, y - 70) for x, y in south]) + f"L{WIDE + 40} {HIGH + 40}L-40 {HIGH + 40}Z", fade("#e6bf6c", 0, 1500, 0, 1380, 1)), grain(sand, fade("#ecc878", 0, 1450, 0, 1500, 1, 1)), f'<path d="{curve([(x, y + 46) for x, y in south])}L{WIDE + 40} {HIGH + 40}L-40 {HIGH + 40}Z" fill="#ecc878"/>',
           stain("#cf6a35", 2330, 1690, 480, 300), stain("#b9502a", 2330, 1700, 300, 190, .7)]
    wet = lambda x, y, more: near_line(x, y, RIVER)[0] < near_line(x, y, RIVER)[1] + more
    dry = lambda x, y: y > curve_y(south, x) - 20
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
                    kind = "wood" if ((x - 390) / 560) ** 2 + ((y - 430) / 280) ** 2 < 1 else "west" if ((x - 40) / 380) ** 2 + ((y - 940) / 350) ** 2 < 1 else "meadow"
                    tones[kind] += f"M{f1(x)} {f1(y)}q{f1(s * .5)} {f1(-s * .8)} {f1(s * 1.3)} {f1(-s * .1)}"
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
    left, right = banks()
    bed = parts(left, right[::-1])
    out += [ink(curve([p[:2] for p in RIVER]), "#c6d77c", 104, 'opacity=".55"'), shape(bed, "#4f9fb0", DEEP, fade("#1f6078", 0, 1500, 900, 800, .8), wide=4.6)]
    for x, y in FORDS:                                      # light water over gravel, and flat stones
        shoal = ring(x, y, 62, 50, 18)
        out.append(inside(bed, grain(shoal, spot("#eadfae", x, y, 62, 1)), grain(shoal, spot("#eadfae", x, y, 54, .9)), *(shape(ring(x + dx, y + dy, a, a * .6, 8), tone, "#3f4648", fade(SLATE, x + dx + a, y + dy + a, x + dx - a, y + dy - a, .7), wide=2.2)
                   for dx, dy, a, tone in ((-34, -8, 9, "#c9c4b2"), (-14, 9, 10, "#d8c9a4"), (6, -10, 8, "#a7aca6"), (24, 7, 10, "#c9c4b2"), (42, -9, 8, "#bda98a"), (-48, 14, 7, "#a7aca6"), (2, 24, 7, "#c9c4b2"), (-4, -28, 7, "#d8c9a4")))))
    out += [dune(x, y, w, h, i) for i, (x, y, w, h) in enumerate(((250, 1610, 330, 74), (700, 1590, 360, 84), (450, 1690, 420, 110), (820, 1712, 380, 88), (220, 1740, 320, 84), (560, 1800, 440, 104), (330, 1880, 360, 84), (760, 1890, 340, 74)))]
    sky = f"M-40-40H{WIDE + 40}V{NORTH}H-40Z"
    row = r.sample(range(1, 40), 34)
    far = [f'<path d="{sky}" fill="#a9cdbf"/>', grain(sky, fade("#4f98a4", 0, -20, 0, 200, .9))]
    far += [put(x, y, cloud(560, (2, 4), n, .1)[2], .42) for n, x, y in ((9, 120, 16), (4, 900, 4), (6, 1760, 20), (9, 2330, 6))]
    for depth, (low, high, step) in enumerate(((190, 236, 232), (120, 164, 206))):
        x, i = -30.0 - 90 * depth, 0
        while x < WIDE + 100:
            if abs(x - 1560) > 90 or not depth:
                h = r.uniform(low, high)
                stone = "holy" if not depth and abs(x - 1130) < 116 else ("violet", "indigo", "bone", "crimson", "gold")[(i * 2 + depth) % 5]
                far.append(peak(x, NORTH + 3 * depth, h * r.uniform(1.15, 1.4), h, stone, row[(i + 17 * depth) % 34], .42 if stone == "holy" else .24 if stone in ("violet", "indigo") and not depth else 0))
            x, i = x + step * r.uniform(.8, 1.1), i + 1
    crest = curve([(x, NORTH - 6 + 7 * math.sin(x / 130) + 4 * math.sin(x / 47)) for x in range(-40, WIDE + 60, 50)])
    out = [*far, inside(f"{crest}V{HIGH + 40}H-40Z", *out), ink(crest, PINE, 4), inside(f"M1480 {NORTH - 60}H1640V{NORTH + 60}H1480Z", shape(bed, "#4f9fb0", DEEP, fade(CREAM, 0, 220, 0, 330, .8), wide=4.6))]
    return "".join(out)


f1 = lambda x: f"{x:.1f}"


def curve_y(line, x):
    """How high a line that runs from left to right is at x."""
    (ax, ay), (bx, by) = next((a, b) for a, b in itertools.pairwise(line) if x <= b[0])
    return ay + (by - ay) * (x - ax) / (bx - ax)


def lay_ground():
    """Cuts the ground into tiles, and makes the little map of it with everything that stands there."""
    chrome = clear(Chrome())
    try:
        edge = 20                                           # the trembling hand frays the rim of a sheet
        whole = sheet(chrome, WIDE + 2 * edge, HIGH + 2 * edge, put(edge, edge, land()), SHARP, 1.3).crop((round(edge * SHARP), round(edge * SHARP), round((WIDE + edge) * SHARP), round((HIGH + edge) * SHARP)))
    finally:
        chrome.close()
        defs.clear()
    a, b, folder = whole.width // ACROSS, whole.height // DOWN, ROOT / "desktop" / "art" / "steppe"
    for n in range(ACROSS * DOWN):
        tile = folder / f"ground-{n}.webp"
        whole.crop((n % ACROSS * a, n // ACROSS * b, (n % ACROSS + 1) * a, (n // ACROSS + 1) * b)).convert("RGB").save(tile, quality=74, method=6)
    return whole


def write(spots):
    """What the game has to know of all this."""
    solid = [[x, y - back, a, b] for name, x, y in STAND for a, b, back in [room(name)] if a]
    lists = lambda rows: ",\n".join("  " + ", ".join(json.dumps(row).replace('"', "'") for row in rows[i:i + 8]) for i in range(0, len(rows), 8))
    table = lambda rows: ",\n".join(f"  '{name}': {spot}" for name, spot in rows.items())
    (ROOT / "desktop" / "games" / "steppe" / "land.js").write_text(f"""/* Written by tools/steppe.py. The land in units; y grows to the south, and a thing stands on its y. */
export const LAND = {{wide: {WIDE}, high: {HIGH}, north: {NORTH + 6}, across: {ACROSS}, down: {DOWN}}};
/* x, y, half the width. Where one can ride through: x, y. */
export const RIVER = {water()}, FORDS = {[list(p) for p in FORDS]};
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
            whole.alpha_composite(thing, (max(0, round((x + left) * SHARP)), max(0, round((y + top) * SHARP)))) if x + left >= 0 else None
        whole.convert("RGB").resize((880, 640), Image.LANCZOS).save(folder / "chart.webp", quality=78, method=6)
        if "--keep" in sys.argv:
            whole.convert("RGB").save("whole.png")
    if "medal" in chosen:
        paint({"steppe/medal": lambda: (200, 200, medal())}, None, 2, 2)
