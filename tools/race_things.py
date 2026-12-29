#!/usr/bin/env python3
"""Paints what lies in the way of the race and what stands beside it, in the manner of the wallpaper: desktop/art/race/*.webp.

    python tools/race_things.py               all of it
    python tools/race_things.py hole medal    only these

The riders go to the right and ride against the wind, so everything that waves waves to the left.
"""
import math, random, sys

from camp import BAY, BLACK, DUN, HAIR, RED_ONE, SKIN, WHITE, WOOD, bent, boot, buryat_side, cart, cos, folk, ger, glasses, limb, sin
from ger import box, hammers, horns, ring
from race_riders import COATS, DRESS, sign
from paint import (BROWN, CREAM, DEEP, FLAME, OCHRE, RUST, SKY, SLATE,
                   blade, camel, curve, curve_at, defs, fade, grain, ink, inside, khadag, mound, ovoo, paint, parts, peak, put, ribbon, shape, spiral, spot, tuft)

SILK, INDIGO, STONE, MILK = "#5fa8cf", "#143b5c", "#262347", "#fffdf4"
poly = lambda *points: "M" + "L".join(f"{x} {y}" for x, y in points) + "Z"


def cut(what, rim=CREAM):
    """A pale edge, as if the thing were cut out of paper: it has to be seen in time."""
    defs.append(f'<filter id="cut{rim[1:]}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="1.7"/><feComponentTransfer result="far"><feFuncA type="linear" slope="14" intercept="-1.6"/></feComponentTransfer>'
                f'<feFlood flood-color="{rim}"/><feComposite in2="far" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    return f'<g filter="url(#cut{rim[1:]})">{what}</g>'


def ground(x, y, wide, colour="#4a5424", strong=.9):
    """The shade a thing throws on the grass; it thins out to all sides."""
    return f'<g transform="translate({x} {y}) scale(1 .13)">{grain(ring(0, 0, wide, wide), spot(colour, 0, 0, wide, strong))}</g>'


def calm(what, strong=.9, haze=.05):
    """Takes some of the colour away, so that the riders in front of it stay the brightest."""
    row = lambda own, tone: " ".join(f"{(1 - haze) * ((1 - strong) * grey + strong * (i == own)):.3f}" for i, grey in enumerate((.3, .59, .11))) + f" 0 {haze * tone:.3f} "
    defs.append(f'<filter id="calm" x="-5%" y="-10%" width="110%" height="120%" color-interpolation-filters="sRGB"><feColorMatrix values="{row(0, .93)}{row(1, .87)}{row(2, .68)}0 0 0 1 0"/></filter>')
    return f'<g filter="url(#calm)">{what}</g>'


def sprig(x, y, size, seed):
    return put(x, y, tuft(0, 0, 30, seed), size / 30)


def tongue(points, wide):
    """A lick of water or a lock of hair along a line: broad at its root, pointed at its end."""
    up, low, many = [], [], len(points) - 1
    for i, (x, y) in enumerate(points[:-1]):
        (ax, ay), (bx, by) = points[max(0, i - 1)], points[i + 1]
        half = wide / 2 * (1 - i / many) ** .6 / math.hypot(bx - ax, by - ay)
        up.append((x - (by - ay) * half, y + (bx - ax) * half))
        low.append((x + (by - ay) * half, y - (bx - ax) * half))
    return parts([*up, points[-1]], [points[-1], *low[::-1]])


def drop(x, y, size, turn=0, fill=MILK, line=DEEP):
    return put(x, y, shape(f"M0-{size * 1.8:.1f}Q{size * 1.3:.1f} 0 0 {size}Q-{size * 1.3:.1f} 0 0-{size * 1.8:.1f}Z", fill, line, wide=2), turn=turn)


# ---------- in the way ----------
def marmot():
    """Tarvaga, upright in its hole. It has never seen so many horses."""
    line, coat, dark, pale = "#35180d", "#e2a75a", "#8a4a22", "#fbe9c2"
    body = curve([(-9, -10), (-13, 0), (-15, 14), (-15, 30), (15, 30), (15, 14), (13, 0), (9, -10)], True)
    face = curve([(0, -37), (9, -35.5), (13, -28), (15, -19), (14, -11), (7, -6), (0, -5), (-7, -6), (-14, -11), (-15, -19), (-13, -28), (-9, -35.5)], True)
    cap = curve([(-9, -40), (0, -42), (9, -40), (9.5, -29), (6, -24), (3, -17), (-3, -17), (-6, -24), (-9.5, -29)], True)
    out = [shape(body, coat, line, fade(dark, 16, 24, -6, -2, .8), wide=2.8), inside(body, f'<path d="{ring(0, 15, 7.4, 17)}" fill="{pale}"/>'), *(shape(ring(x, -32, 3.8, 4.2, 8), "#b86a30", line, wide=2.2) for x in (-12, 12))]
    out += [shape(face, coat, None, fade(dark, 16, -8, 6, -18, .7)), inside(face, f'<path d="{cap}" fill="#7a401b"/>'), f'<path d="{ring(0, -13, 9.8, 6.6)}" fill="{pale}"/>', ink(face, line, 2.8)]
    out += [f'<circle cx="{x}" cy="-23" r="4.9" fill="#fffdf4" stroke="{line}" stroke-width="1.5"/><circle cx="{x * .92:.1f}" cy="-22.6" r="2.7" fill="{line}"/>' for x in (-6.8, 6.8)]
    out += [shape(ring(0, -6.2, 4.8, 5, 9), "#5e1a14", line, wide=2), f'<path d="M-3.6-11.6H3.6V-4.4H-3.6Z" fill="#fffdf4" stroke="{line}" stroke-width="1.1"/>' + ink("M0-11V-5", line, 1), f'<path d="{ring(0, -16.4, 3.6, 2.5, 8)}" fill="{line}"/>']
    out += [limb([(way * 12, 1), (way * 13, 9), (way * 7, 13)], 4.6, coat, line) + f'<circle cx="{way * 5.4}" cy="13.6" r="3" fill="#54290f"/>' for way in (-1, 1)]
    return "".join(out)


def hole():
    line, earth, dark = "#5a2f16", "#f6e3b6", "#bd8a50"
    heap = parts([(7, 42), (11, 33), (17, 32)], [(17, 32), (21, 23), (27, 26)], [(27, 26), (33, 20), (45, 26), (57, 19)], [(57, 19), (63, 25), (69, 22)], [(69, 22), (73, 31), (79, 33), (82, 42)], [(82, 42), (45, 49), (7, 42)])
    rim, mouth = curve([(6, 42), (17, 49.5), (45, 53), (73, 49.5), (83, 42), (73, 35), (45, 32), (17, 35)], True), ring(45, 41, 31, 8.2)
    clods = [shape(poly((x - a, y + 1), (x - 1, y - a), (x + a, y), (x + 1, y + a * .8)), earth, line, wide=2) for x, y, a in ((10, 25, 3.4), (79, 23, 3.6), (73, 13, 3), (17, 15, 2.8))]
    front = "M0-20H90V41H76" + curve([(76, 41), (67, 46.6), (45, 49.2), (23, 46.6), (14, 41)], start="L") + "H0Z"
    return 90, 60, cut(shape(heap, earth, line, fade(dark, 45, 48, 45, 24, .9), wide=2.8) + "".join(clods) + shape(rim, earth, line, fade(dark, 45, 58, 45, 44, .9), wide=2.8) + shape(mouth, "#1d0d07", line, wide=2.4) + inside(front, put(45, 40.6, marmot(), .95)) + sprig(14, 51, 12, 3) + sprig(73, 51, 12, 5), "#35180d")


def stone():
    line, light, middle, dark = STONE, "#d3d0de", "#9f9bb3", "#5f5a7c"
    def rock(outline, lit, shady, cracks, moss):
        d = poly(*outline)
        high, low = min(y for _, y in outline), max(y for _, y in outline)
        return (shape(d, middle, None) + inside(d, shape(poly(*lit), light, None), shape(poly(*shady), dark, None), grain(d, fade(line, 0, low + 2, 0, high + (low - high) * .45, .75)), *(f'<path d="{ring(x + dx * a, y + dy * a, a * size, a * size * .75, 7)}" fill="{tone}"/>' for x, y, a, tone in moss for dx, dy, size in ((0, 0, 1), (1.3, .5, .5), (-.5, 1.2, .45))), ink(cracks, line, 1.8)) + ink(d, line, 3.2))
    big = rock([(21, 50), (17, 37), (23, 21), (33, 9), (43, 7), (52, 18), (55, 33), (58, 50)], [(14, 40), (22, 20), (33, 8), (43, 7), (37, 20), (29, 33), (24, 44)], [(43, 7), (54, 16), (60, 52), (42, 52), (45, 34), (37, 20)], "M43 7L37 20L45 34L42 50M37 20L29 33L24 44", ((27, 27, 4, "#e9a13a"), (32, 17, 2.6, "#d8d27a"), (49, 27, 3.2, "#e9a13a")))
    right = rock([(52, 51), (52, 39), (60, 29), (71, 26), (79, 35), (84, 51)], [(50, 40), (60, 28), (71, 26), (67, 35), (56, 42)], [(71, 26), (81, 34), (86, 52), (70, 52), (72, 42), (67, 35)], "M71 26L67 35L72 42L70 51M67 35L56 42", ((61, 34, 3, "#d8d27a"), (77, 41, 3.4, "#e9a13a")))
    small = rock([(6, 52), (8, 41), (17, 34), (27, 39), (32, 52)], [(6, 43), (17, 34), (27, 39), (19, 43), (9, 46)], [(27, 39), (34, 54), (19, 54), (19, 43)], "M27 39L19 43L19 52M19 43L9 46", ((14, 40, 2.8, "#e9a13a"),))
    return 90, 60, ground(45, 51, 42) + cut(big + right + small + sprig(41, 54, 12, 2) + sprig(77, 53, 11, 4), STONE)


def cup(x, y, a, deep, foot, sign="", wide=3):
    """A bowl: `a` from the middle to the rim, which lies at y; `sign`: its ornament."""
    low = y + deep
    d = parts([(x - a, y), (x - a * .96, y + deep * .42), (x - a * .7, y + deep * .8), (x - foot, low - 1)], [(x - foot, low - 1), (x - foot * 1.04, low + 3)], [(x - foot * 1.04, low + 3), (x, low + 4.4), (x + foot * 1.04, low + 3)],
              [(x + foot * 1.04, low + 3), (x + foot, low - 1)], [(x + foot, low - 1), (x + a * .7, y + deep * .8), (x + a * .96, y + deep * .42), (x + a, y)], [(x + a, y), (x, y + a * .25), (x - a, y)])
    return shape(d, MILK, DEEP, fade("#8fb4c4", x + a * 1.15, low, x + a * .25, y + deep * .4, .8), wide=wide) + inside(d, ink(curve([(x - a, y + 2.4), (x, y + a * .25 + 3), (x + a, y + 2.4)]), SKY, wide), sign)


def airag():
    top = shape(curve([(9, 35), (18, 28), (35, 26), (52, 28), (61, 35), (35, 42)], True), MILK, DEEP, wide=2.4)
    crown = parts([(22, 36), (22, 29), (14, 21)], [(14, 21), (25, 24), (30, 29)], [(30, 29), (32, 23), (36, 16)], [(36, 16), (40, 23), (41, 29)], [(41, 29), (47, 24), (56, 21)], [(56, 21), (49, 29), (49, 36)])
    drops = drop(35, 10.6, 3.2) + drop(19, 14, 2.8, -24) + drop(52, 13, 2.8, 22)
    bowl = cup(35, 35, 27, 21.5, 9.6, ink("M10 43.5H16V49.5H22V43.5H28V49.5H34V43.5H40V49.5H46V43.5H52V49.5H58V43.5", SKY, 2.4))
    return 70, 70, ground(35, 60, 30) + cut(top + shape(crown, MILK, None, fade("#a9cbd4", 35, 39, 35, 25, .5)) + ink(crown[:-1], DEEP, 2.4) + drops + bowl)


def scarf():
    pole = curve([(55, 81), (57, 58), (56, 32), (59, 9)])
    upper = parts([(58, 17), (47, 9), (35, 15), (22, 9), (8, 14)], [(8, 14), (12, 25), (9, 36)], [(9, 36), (22, 32), (35, 39), (47, 32), (58, 27)], [(58, 27), (58, 17)])
    lower = parts([(57, 24), (50, 38), (37, 42), (26, 53), (14, 53)], [(14, 53), (20, 61), (20, 70)], [(20, 70), (33, 67), (43, 56), (56, 50), (61, 30)], [(61, 30), (57, 24)])
    silk = (shape(lower, SILK, INDIGO, fade("#174a70", 62, 28, 30, 58, .9), wide=3) + inside(lower, ink("M19 50Q26 60 25 72", CREAM, 2.2)) + ink(curve([(54, 36), (44, 49), (32, 57)]), INDIGO, 1.8)
            + shape(upper, SKY, INDIGO, fade("#174a70", 60, 22, 34, 24, .9), wide=3) + inside(upper, shape(curve([(22, 6), (36, 12), (40, 26), (34, 42), (26, 34), (28, 20)], True), SILK, None), ink("M13 10Q18 24 14 38", CREAM, 2.2)) + ink(curve([(52, 19), (44, 25), (38, 24)]), INDIGO, 1.8) + ink(upper, INDIGO, 3))
    knot = shape(curve([(53, 18), (59, 14), (65, 19), (64, 27), (57, 30), (52, 25)], True), SKY, INDIGO, fade("#174a70", 65, 30, 55, 16, .8), wide=2.8)
    return 80, 90, ground(48, 81, 30) + cut(ink(pole, BROWN, 8) + ink(pole, "#d08a45", 3.6) + silk + knot + sprig(56, 83, 15, 2) + sprig(48, 83, 10, 6))


# ---------- under the hooves ----------
def dust(n):
    """Earth that the hooves throw up: 0 to 3, it grows, comes apart and is gone."""
    earth, dark, line = "#f1dba9", "#c98f4c", "#8a5426"
    balls = (((50, 44, 9), (38, 46, 7), (59, 47, 6)), ((40, 38, 12), (56, 42, 10), (26, 44, 9), (68, 47, 6)), ((30, 34, 13), (50, 30, 13), (64, 40, 10), (18, 45, 8), (45, 46, 9)), ((24, 28, 11), (46, 21, 12), (66, 32, 9), (14, 45, 6), (40, 44, 7)))[n]
    wide, out = (2.8, 2.6, 2.2, 1.7)[n], []
    for i, (x, y, a) in enumerate(balls):
        way = -1 if i % 2 else 1
        ball = curve([(x + a * (1.08 if k % 2 else .96) * cos(k / 8), y + a * .9 * sin(k / 8)) for k in range(8)], True)
        hook = curve([(x - way * a * .82, y + a * .5)] + spiral(x + way * a * .1, y, a * .62, .95, math.pi if way > 0 else 0, way))
        out.append((shape(ball, earth, line, fade(dark, x, y + a, x, y - a * .4, .9), wide=wide) if n < 3 else grain(ball, spot(earth, x, y, a * 1.1, .8))) + ink(hook, line, wide * .85))
    clods = "".join(shape(poly((x - 2.6, y), (x, y - 2.8), (x + 2.6, y), (x, y + 2)), dark, line, wide=1.6) for x, y in (((30, 34), (64, 34), (70, 40)), ((18, 28), (66, 25), (48, 20)), ((10, 24), (76, 24)), ())[n])
    return "".join(out) + clods


def splash(n):
    """Water: 0 it jumps up, 1 it is a crown, 2 it falls back as drops."""
    ripple = lambda a, wide: ink(ring(45, 50, a, a * .15), "#ffffff", wide)
    if n == 2:
        return ripple(37, 2.2) + ripple(22, 2.6) + "".join(drop(*d) for d in ((13, 30, 3, -34), (28, 17, 3.6, -14), (48, 11, 3, 4), (65, 20, 3.6, 20), (77, 34, 2.8, 38), (40, 34, 3)))
    wide, high = ((.6, .46), (1, 1))[n]
    crown = parts(*([(45 + (x - 45) * wide, 53 - (53 - y) * high) for x, y in part] for part in (
        [(27, 53), (28, 43), (20, 33), (8, 33)], [(8, 33), (18, 25), (28, 29), (34, 38)], [(34, 38), (33, 26), (25, 13)], [(25, 13), (38, 20), (44, 34)], [(44, 34), (47, 20), (58, 9)], [(58, 9), (55, 22), (57, 36)],
        [(57, 36), (62, 27), (72, 24), (82, 32)], [(82, 32), (71, 33), (63, 43), (63, 53)])))
    flow = "".join(ink(curve([(45 + (x - 45) * wide, 53 - (53 - y) * high) for x, y in line]), "#8fcbd8", 2) for line in ([(35, 50), (34, 43), (28, 35)], [(42, 50), (41, 38), (35, 26)], [(49, 50), (50, 36), (52, 25)], [(56, 50), (58, 42), (65, 33)]))
    return ripple((26, 36)[n], 2.6) + shape(crown, "#f3fbf8", None, fade("#5fb0c4", 45, 55, 45, 55 - 34 * high, .95)) + flow + ink(crown[:-1], DEEP, 2.6) + ink(curve([(45 - 20 * wide, 53), (45, 55), (45 + 20 * wide, 53)]), "#ffffff", 2.4) + ("" if n == 0 else drop(12, 16, 3, -36) + drop(43, 9, 3) + drop(77, 13, 2.8, 30))


# ---------- the finish ----------
def flag(x, y, long, high, tone, dark, wave=0.0, tail=True):
    """A plain festival flag that flies to the left from its pole at x."""
    top = [(x - long * k, y + 5 * sin(k * .9 + wave) * k) for k in (0, .25, .5, .75, 1)]
    low = [(px, py + high * (1 - .1 * k)) for k, (px, py) in enumerate(top)]
    middle = (x - long * .78, y + high * .5 + 5 * sin(.78 + wave) * .78)
    d = parts(top, *(([top[-1], middle], [middle, low[-1]]) if tail else ([top[-1], low[-1]],)), low[::-1], [low[0], top[0]])
    return shape(d, tone, None, fade(dark, x - long, y + high, x, y, .9)) + inside(d, *(ink(f"M{x - long * k:.0f} {y + 4}q-4 {high * .4:.0f} 1 {high * .9:.0f}", dark, 2, 'opacity=".7"') for k in (.3, .6))) + ink(d, BROWN, 3)


def gate(n):
    pole = box(69, 34, 12, 282)
    turns = ink("".join(f"M66 {y}L84 {y - 13}" for y in range(56, 330, 26)), SKY if n else RUST, 7)
    tones = (("#c4453c", "#7c1f26"), ("#e8b13c", "#a5622a"), ("#3f8d74", "#1d5147")) if n else (("#e8b13c", "#a5622a"), ("#3f8d74", "#1d5147"), ("#c4453c", "#7c1f26"))
    flags = "".join(flag(70, y, long, high, *tone, wave=y / 90) for y, long, high, tone in ((28, 60, 40, tones[0]), (76, 54, 34, tones[1]), (118, 46, 28, tones[2]))[:1 if n else 3])
    silk = ribbon([(74, 164), (58, 174), (44, 168), (30, 186), (12, 182)], 22, SILK, INDIGO, "#174a70") + ribbon([(74, 166), (62, 186), (50, 192), (40, 212), (24, 220)], 22, SKY, INDIGO, "#174a70")
    stones = "".join(shape(ring(x, y, a, a * .7, 7), "#a7aca6", "#3f4648", fade(SLATE, x + a, y + a, x - 3, y - 5, .8), wide=2.8) for x, y, a in ((58, 311, 11), (92, 311, 11), (75, 314, 12)))
    return (ground(75, 316, 42) + flags + shape(pole, OCHRE, BROWN, fade(RUST, 84, 0, 68, 0, .8), wide=4) + inside(pole, turns) + ink(pole, BROWN, 3.6) + shape(ring(75, 24, 8, 10, 10), "#e8b13c", BROWN, fade(RUST, 84, 34, 70, 18, .8), wide=3.4)
            + ("" if n else silk + shape(box(66, 157, 18, 12), SKY, INDIGO, wide=3)) + stones)


# ---------- the guests ----------
def nag(coat, dark, mane, graze=False):
    """A small horse that stands and looks to the left, on y = 0; a grown man beside it is 110 high."""
    def leg(points, tone):
        d = parts(*points)
        return shape(d, tone, None, fade(dark, 0, 0, 0, -40, .8)) + ink(d[:-1], BROWN, 3) + ink(f"M{points[1][0][0] + 2} -1H{points[1][1][0] - 2}", HAIR, 5)
    fore = lambda x: ([(x - 8, -54), (x - 6, -28), (x - 5, -10), (x - 8, 0)], [(x - 8, 0), (x + 4, 0)], [(x + 4, 0), (x + 3, -10), (x + 4, -28), (x + 9, -54)])
    hind = lambda x: ([(x - 14, -60), (x - 9, -42), (x, -29), (x - 3, -10), (x - 7, 0)], [(x - 7, 0), (x + 5, 0)], [(x + 5, 0), (x + 5, -10), (x + 9, -30), (x + 10, -46), (x + 13, -62)])
    body = curve([(-14, -86), (8, -80), (28, -83), (42, -82), (52, -73), (54, -58), (42, -46), (10, -40), (-18, -42), (-38, -50), (-45, -64), (-38, -78)], True)
    neck = ([(-8, -84), (-30, -92), (-48, -86), (-62, -72), (-72, -56), (-76, -36), (-80, -18), (-74, -10), (-66, -12), (-60, -28), (-54, -42), (-44, -50), (-34, -54), (-16, -58)] if graze else
            [(-8, -84), (-30, -104), (-48, -122), (-62, -128), (-73, -121), (-86, -104), (-97, -90), (-94, -82), (-84, -81), (-72, -91), (-60, -98), (-54, -86), (-48, -68), (-34, -56), (-16, -58)])
    locks = [(-20, -92), (-32, -90), (-44, -84), (-54, -76)] if graze else [(-20, -96), (-32, -107), (-43, -118), (-54, -126)]
    ear = (-66, -70) if graze else (-61, -127)
    hair = "".join(shape(parts([(x, y - 3), (x + 9, y + 8), (x + 8, y + 24)], [(x + 8, y + 24), (x - 1, y + 14), (x - 9, y + 3)]), mane, HAIR, wide=2) for x, y in locks)
    return (leg(fore(-22), dark) + leg(hind(34), dark) + shape(parts([(48, -78), (62, -70), (66, -44), (60, -16)], [(60, -16), (54, -30), (52, -52), (46, -66)]), mane, HAIR, wide=2.8)
            + shape(body, coat, None, fade(dark, 0, -38, 0, -72, .9)) + leg(fore(-32), coat) + leg(hind(43), coat) + ink(body, BROWN, 3) + inside(body, grain(ring(-28, -56, 16, 14), spot(coat, -28, -56, 16, 1)), grain(ring(40, -58, 13, 16), spot(coat, 40, -58, 15, 1)))
            + shape(curve(neck, True), coat, None, fade(dark, -30, -50, -44, -96, .7)) + ink(curve(neck), BROWN, 3) + hair + shape(poly((ear[0] - 5, ear[1] + 3), (ear[0] - 1, ear[1] - 12), (ear[0] + 6, ear[1] + 1)), coat, BROWN, wide=2.4)
            + (f'<circle cx="-70" cy="-40" r="1.9" fill="{HAIR}"/>' if graze else f'<circle cx="-73" cy="-111" r="2.1" fill="{HAIR}"/>' + ink("M-90-94L-79-84M-62-124L-74-90L-86-98", "#5e2a14", 2.4) + ink("M-92-88l3 1", HAIR, 1.8)))


def hat(kind, tone, dark, line):
    """What sits on a head whose middle is 0, 0; it looks to the left."""
    if kind == "fedora":
        return put(0, -2.6, shape(parts([(-10, -8), (-9, -20), (-3, -23), (0, -20), (5, -23), (10, -19), (11, -8)], [(11, -8), (-10, -8)]), tone, line, fade(dark, 12, -8, -4, -20, .8), wide=2.6) + ink("M-10-10H11", dark, 4) + shape(curve([(-20, -6), (-8, -10), (10, -10), (19, -7), (10, -3), (-8, -3)], True), tone, line, fade(dark, 18, -3, -4, -9, .6), wide=2.6))
    if kind == "peak":
        return (shape(parts([(-12, -8), (-7, -18), (1, -28)], [(1, -28), (8, -18), (13, -8)], [(13, -8), (-12, -8)]), tone, line, fade(dark, 13, -8, -2, -20, .8), wide=2.6) + ink("M1-27V-9M-6-19L-8-9M8-18L9-9", dark, 1.8)
                + shape(curve([(-16, -8), (0, -13), (16, -9), (15, -2), (0, -6), (-15, -2)], True), dark, line, wide=2.6) + f'<circle cx="1" cy="-29" r="3.4" fill="{RUST}" stroke="{line}" stroke-width="1.8"/>')
    if kind == "buryat":
        return buryat_side(tone, line)
    if kind == "scarf":
        return (shape(curve([(8, 8), (20, 5), (24, 13), (13, 13)], True), tone, line, wide=2.4) + shape(parts([(-13, -4), (-9, -14), (3, -17), (14, -8), (14, 6), (4, 14)], [(4, 14), (8, 2), (2, -7), (-13, -4)]), tone, line, fade(dark, 15, 8, 0, -10, .8), wide=2.6))
    if kind == "tails":
        return (shape(curve([(-13, -5), (-8, -14), (4, -16), (13, -9), (14, 3), (6, -4), (-4, -6)], True), HAIR, None) + "".join(shape(curve([(x, 2), (x + w * 9, 2), (x + w * 11, 13), (x + w * 5, 18), (x + w, 10)], True), HAIR, None) + shape(ring(x + w * 3, 2, 3.6, 3.2, 7), tone, line, wide=1.8) for x, w in ((12, 1),)))
    return shape(curve([(-13, -5), (-9, -14), (3, -17), (13, -10), (14, 2), (9, 1), (4, -6), (-5, -8)], True), HAIR, None)


def face(who, cheer, x, y, size=1.0, turn=0):
    """A head from the front that looks to the left."""
    white, old = "#f4efe2", who.get("old")
    out = [shape(curve([(-12, -3), (-11.4, 6), (-4, 13), (6, 11.6), (12, 3), (10, -9), (0, -13), (-9, -10)], True), SKIN, BROWN, wide=2.6), *(grain(ring(a, b, 4, 3.4), spot("#c9472c", a, b, 5, .9)) for a, b in ((-9.4, 4), (5, 4.6)))]
    if cheer and who["kind"] != "child":                    # who laughs shuts the eyes
        out.append(ink("M-10.6-.6Q-8.4-4-6.2-.6M-1.6-.6Q1-4 3.6-.6", BROWN, 2))
    else:
        out += [f'<circle cx="{e}" cy="-1.2" r="1.9" fill="{HAIR}"/>' for e in (-8, .6)]
    out.append(ink("M-4.4 1L-6 3.4", BROWN, 1.5))
    if old:
        out.append(shape(parts([(-8, 9), (-6.4, 14), (-5.6, 19)], [(-5.6, 19), (-1, 14), (0, 9)], [(0, 9), (-8, 9)]), white, BROWN, wide=1.6) + shape(curve([(8, -5), (12.4, -4), (12, 3), (8.6, 2)], True), white, None))
    out.append(shape(parts([(-9.6, 5), (-4.6, 6.2), (1, 5)], [(1, 5), (-1, 9.4), (-5, 10.2), (-8.4, 8.4), (-9.6, 5)]), "#8e2f24", BROWN, wide=1.5) if cheer else ink("M-8.4 6.4Q-5 8.8-.6 6.2", BROWN, 1.9))
    if who.get("glasses"):
        out.append(glasses((-8, 1.6), -1.2, 12))
    if old:
        out.append(ink("M-5 5Q-8 4.4-10.4 7.4M-3.8 5Q0 4.4 2.4 7.2", white, 2.6))
    return put(x, y, "".join(out) + hat(who["hat"], who["head"], who["dark"], who["line"]), size, turn=turn)


def guest(who, hands, cheer=True, low=False, nod=0, held="", over="", belt=""):
    """A guest of the naadam from the front, 110 high, on y = 0. `hands`: on the left and on the right of the picture. `low`: sits on the
    grass. `held` is drawn behind the arms, `over` in front of them, `belt` hangs from the sash."""
    coat, dark, line, up = who["coat"], who["dark"], who["line"], 24 if low else 0
    foot = 0 if low else -10
    robe = (parts([(-13, -56), (-15, -40), (-16, -26), (-36, -12), (-34, 0)], [(-34, 0), (0, 4), (34, 0)], [(34, 0), (36, -12), (16, -26), (15, -40), (13, -56)], [(13, -56), (0, -60), (-13, -56)]) if low else
            parts([(-13, -80), (-15, -62), (-14, -46), (-22, foot)], [(-22, foot), (0, foot + 4), (22, foot)], [(22, foot), (14, -46), (15, -62), (13, -80)], [(13, -80), (0, -84), (-13, -80)]))
    out = [] if low else [boot(-3, 0), boot(14, 0)]
    out += [shape(robe, coat, line, fade(dark, 20, foot, -10, foot - 40, .95), fade(dark, 16, -50 + up, 0, -72 + up, .7), wide=3),
            inside(robe, ink(curve([(-38, foot - 3), (0, foot + 1), (38, foot - 3)]), who["trim"], 5), ink(curve([(9, -84 + up), (0, -74 + up), (-12, -66 + up), (-15, -50 + up)]), who["trim"], 4), ink(curve([(-17, -47 + up), (0, -44 + up), (17, -47 + up)]), who["sash"], 9),
                   ink(curve([(-17, -52 + up), (0, -49 + up), (17, -52 + up)]) + curve([(-17, -42 + up), (0, -39 + up), (17, -42 + up)]), line, 1.6)), belt]
    arms = []
    for (x, y), way in zip(hands, (-1, 1), strict=True):
        a = (way * 12, -74 + up)
        elbow = max((bent(a, (x, y), 19, side)[1] for side in (-1, 1)), key=lambda p: way * p[0] + .7 * p[1])
        cuff = f"M{x + (elbow[0] - x) * .25:.1f} {y + (elbow[1] - y) * .25:.1f}L{x + (elbow[0] - x) * .12:.1f} {y + (elbow[1] - y) * .12:.1f}"
        arms.append(limb([a, elbow, (x + (elbow[0] - x) * .25, y + (elbow[1] - y) * .25)], 10, coat, line) + ink(cuff, line, 14) + ink(cuff, who["trim"], 9) + f'<circle cx="{x}" cy="{y}" r="5" fill="{SKIN}" stroke="{line}" stroke-width="2.4"/>')
    return "".join(out) + held + face(who, cheer, 0, -93 + up, 1.2 if who["kind"] == "child" else 1.04, nod) + "".join(arms) + over


def dressed(kind, coat, dark, sash, trim, hat_, head, line=BROWN, old=False):
    return dict(folk(kind, coat, dark, sash, trim, head, line), hat=hat_, old=old)


FOLK = {
    "blue": dressed("man", "#3a74a8", "#1c3f66", OCHRE, "#e8c25a", "peak", "#8e2f24", "#142a42"), "brown": dressed("man", "#a8602c", "#6a3312", "#3c8a86", "#efc25c", "fedora", "#8a5a34"),
    "olive": dressed("man", "#77804a", "#3f4a26", FLAME, "#e8d08a", "fedora", "#5c5a4c", "#263015", True), "red": dressed("woman", "#c4453c", "#7c1f26", "#e8b13c", "#f2d07a", "scarf", "#f0c65a", "#48121a"),
    "green": dressed("woman", "#3f8d74", "#1d5147", "#e88a3c", "#f2d9a0", "scarf", "#e8896a", "#12332e"), "violet": dressed("woman", "#7a5aa0", "#43306a", "#efb84a", "#f3dfa8", "peak", "#3f8d74", "#26183f"),
    "gold": dressed("woman", "#e0a53c", "#a5622a", "#3a74a8", "#8e2f24", "tails", "#c4392c"), "wine": dressed("man", "#8e2f3c", "#4d1520", "#e8b13c", "#f2d07a", "peak", "#22356e", "#3a0f18"),
    "teal": dressed("man", "#3f8f99", "#1b4e57", RUST, "#f2d9a0", "bare", RUST, "#12333c"), "kid": dressed("child", "#e58a35", "#a34d17", "#2f7a8c", "#fbe6b0", "tails", "#c4392c"),
    "boy": dressed("child", "#4f9a5c", "#28582f", "#e8b13c", "#fbe6b0", "bare", RUST, "#163018"), "grey": dressed("man", "#7f8a94", "#454f5c", "#c4532c", "#e6e0cc", "fedora", "#3f3a38", "#23282f", True), "navy": dressed("man", "#33508a", "#1c2c55", "#c4453c", "#e8c25a", "bare", RUST, "#121c38"),
    "plum": dressed("woman", "#a04a78", "#5c2146", "#efb84a", "#f3dfa8", "peak", "#3a74a8", "#33102a"), "rose": dressed("woman", "#e0836a", "#a5432f", "#3f8d74", "#fbe6b0", "scarf", "#fbf4e2", "#5a1d14"),
    "mint": dressed("child", "#7fb59a", "#3f7a62", "#c4453c", "#fbf4e2", "tails", "#e58a35", "#1f4a3a"), "girl": dressed("child", "#d8567a", "#8c2a4a", "#e8b13c", "#fbe6b0", "tails", "#e8b13c", "#4a1226"),
}


def mounted(coat, who, hands=((-26, -98), (-20, -96)), cheer=True, held="", catcher=False, under="", bit=(-80, -88)):
    """Somebody in the saddle. A catcher (mori bariach) takes the first five horses behind the line; he has a khadag in his belt.
    `under`: another horse than the one that stands. `bit`: where the reins end."""
    line, tone, dark = who["line"], who["coat"], who["dark"]
    robe = parts([(-10, -130), (-13, -112), (-10, -96), (-24, -76), (-22, -58)], [(-22, -58), (-6, -54), (8, -62), (16, -80)], [(16, -80), (14, -98), (16, -114), (12, -130)], [(12, -130), (0, -134), (-10, -130)])
    arm = lambda way, hand, fill: limb(bent((way * 9, -124), hand, 19, 1), 10, fill, line) + f'<circle cx="{hand[0]}" cy="{hand[1]}" r="5" fill="{SKIN}" stroke="{line}" stroke-width="2.4"/>'
    rug = parts([(-18, -86), (4, -80), (26, -84)], [(26, -84), (28, -62)], [(28, -62), (4, -56), (-18, -62)], [(-18, -62), (-18, -86)])
    silk = "".join(shape(tongue_, tone_, INDIGO, wide=2.2) for tone_, tongue_ in ((SILK, parts([(4, -98), (10, -84), (18, -76), (20, -62)], [(20, -62), (28, -64)], [(28, -64), (24, -80), (16, -90), (12, -100)], [(12, -100), (4, -98)])), (SKY, parts([(2, -99), (4, -84), (0, -70), (4, -56)], [(4, -56), (13, -58)], [(13, -58), (10, -70), (13, -84), (11, -99)], [(11, -99), (2, -99)])))) if catcher else ""
    return ((under or nag(*coat)) + shape(rug, RUST, BROWN, wide=2.8) + ink(curve([(-26, -98), (-50, -86), bit]), "#5e2a14", 2.4) + held + arm(1, hands[1], dark) + limb([(-14, -62), (-16, -46)], 9, dark, line) + put(-12, -36, boot(0, 0)) + shape(robe, tone, line, fade(dark, 14, -60, -8, -90, .95), wide=3)
            + inside(robe, ink("M-16-98Q0-94 18-98", who["sash"], 9), ink("M8-134Q0-124-12-116", who["trim"], 4)) + silk + face(who, cheer, 1, -143, 1.04) + arm(-1, hands[0], tone))


def maikhan():
    """The tent of the feast: white cloth over a ridge pole, blue ornaments sewn on. Its middle is 0, 0."""
    line = "#4a5a64"
    roof = parts([(-52, -104), (20, -100), (92, -104)], [(92, -104), (112, -66), (134, -32)], [(134, -32), (56, -26), (-20, -30)], [(-20, -30), (-34, -70), (-52, -104)])
    front = parts([(-52, -104), (-34, -70), (-20, -30)], [(-20, -30), (-20, 2)], [(-20, 2), (-96, 0)], [(-96, 0), (-94, -32)], [(-94, -32), (-72, -68), (-52, -104)])
    side = parts([(-20, -30), (56, -26), (134, -32)], [(134, -32), (132, -2)], [(132, -2), (56, 4), (-20, 2)], [(-20, 2), (-20, -30)])
    door = parts([(-53, -88), (-66, -40), (-72, 0)], [(-72, 0), (-40, 1)], [(-40, 1), (-44, -40), (-53, -88)])
    out = [ink("M-52-104L-53-118M92-104L93-117", BROWN, 6), ink("M-94-32L-122 2M134-32L160 0M-52-104L-124-2", "#8a6a44", 2.4), shape(side, "#f7f0de", line, fade("#a9b0ac", 134, 0, 20, -20, .9), wide=3.4), shape(front, "#fffaf0", line, fade("#a9b0ac", -20, 0, -60, -40, .8), wide=3.4),
           shape(roof, "#fffaf0", line, fade("#a9b0ac", 60, -28, 30, -100, .9), wide=3.6)]
    out += [inside(front, ink("M-94-30L-20-28", SKY, 6), *(ink(curve(spiral(x, -14, 8, 1.1, a, w)), SKY, 3.4) for x, a, w in ((-84, 0, 1), (-30, math.pi, -1)))), shape(door, "#5a3a26", line, wide=2.8),
            inside(roof, ink(curve([(-20, -36), (56, -32), (134, -38)]), SKY, 8), ink(curve([(-50, -99), (20, -95), (92, -99)]), SKY, 6), horns(38, -62, 22, SKY, 5), *(ink(curve(spiral(x, y, 11, 1.2, a, w)), SKY, 4) for x, y, a, w in ((-8, -50, math.pi, -1), (104, -54, 0, 1), (-22, -82, math.pi, 1), (84, -84, 0, -1)))),
            inside(side, hammers(-14, -20, 150, 12, SKY, 3))]
    return "".join(out)


def crowd(n):
    """Two pictures: what is in the air goes up and down."""
    up, wave, clap, give = (((-26, -100), (24, -104)), ((-22, -112), (17, -46)), ((-11, -68), (3, -70)), ((-17, -62), (9, -60))) if n else (((-22, -90), (29, -112)), ((-31, -103), (17, -46)), ((-17, -70), (9, -73)), ((-17, -62), (9, -60)))
    on_the_grass = ((-22, -20), (18, -22))
    bowl = put(-4, -72, shape(ring(0, 0, 11, 3, 10), MILK, DEEP, wide=2.2) + cup(0, 0, 11, 9, 4, wide=2.4))
    scraper = ink("M12-44L17-8", BROWN, 6.4) + ink("M12-44L17-9", "#ecd2a0", 3)                 # khusuur, for the sweat of the horse
    silk = shape(parts([(-24, -66), (-8, -56), (8, -56), (21, -66)], [(21, -66), (31, -50), (26, -26)], [(26, -26), (18, -28)], [(18, -28), (20, -46), (15, -54), (0, -45), (-18, -54), (-22, -44), (-24, -24)], [(-24, -24), (-32, -24)], [(-32, -24), (-33, -46), (-24, -66)]), SKY, INDIGO, fade("#174a70", 0, -20, 0, -62, .8), wide=2.6)
    pennant = ink("M-22-108L-28-172", BROWN, 4) + shape(poly((-28, -172), (-62, -162), (-26, -150)), "#e8b13c", BROWN, wide=2.6)
    lifted = put(0, -99 - 5 * n, guest(FOLK["girl"], ((-27, -92), (27, -96))), .6)
    legs = "".join(limb([(way * 17, -91), (way * 15, -76), (way * 11, -62)], 8, "#e0a53c", BROWN) + put(way * 12, -46, boot(0, 0), .8, flip=way > 0) for way in (-1, 1))
    riding = put(2, -92, guest(FOLK["boy"], ((-24, -108), (22, -112)), low=True), .62) + legs          # his feet are in the hands of the man
    tents = put(136, 200, ger(4), .62) + put(762, 200, ger(4), .56) + put(440, 203, maikhan(), 1.12)
    poles = "".join(ink(f"M{x} 206V{y}", BROWN, 6) + ink(f"M{x} 206V{y + 2}", WOOD, 2.6) + flag(x - 1, y + 4, long, high, tone, dark, x / 70, tail) for x, y, long, high, tone, dark, tail in (
        (68, 30, 46, 26, "#c4453c", "#7c1f26", True), (252, 14, 50, 28, "#e8b13c", "#a5622a", False), (596, 16, 50, 28, "#3f8d74", "#1d5147", True), (672, 38, 42, 24, "#f3ead6", "#a9a08a", False), (866, 22, 50, 28, "#c4453c", "#7c1f26", True)))
    F, people = FOLK, []
    for x, y, size, lean, what in (
        (302, 207, .95, 0, mounted(BAY, F["wine"], ((-34, -152), (-20, -96)), catcher=True)), (634, 207, .95, 0, mounted(WHITE, F["blue"], catcher=True)), (832, 206, .88, 0, mounted(DUN, F["violet"], ((-26, -98), (24, -160)))),
        (42, 208, .92, 0, guest(F["olive"], ((-24, -50), (17, -42)), False, held=ink("M-24-54V0", BROWN, 5) + ink("M-24-54V-1", WOOD, 2))), (84, 209, .9, -3, guest(F["green"], clap)), (118, 212, .64, 5, guest(F["kid"], up)),
        (156, 209, .98, -4, guest(F["brown"], wave, belt=scraper)), (196, 212, .7, -6, guest(F["boy"], ((-20, -116), (22, -104)))), (236, 210, .92, 0, guest(F["red"], ((-20, -64), (17, -64)), over=silk)),
        (366, 210, .96, 0, guest(F["teal"], ((-13, -112), (13, -112)), held=lifted)), (404, 211, .88, 3, guest(F["gold"], up)), (446, 213, .92, 0, guest(F["grey"], on_the_grass, True, True)), (486, 213, .66, 0, guest(F["mint"], ((-24, -80), (20, -84)), True, True)), (518, 214, .62, -5, guest(F["girl"], up)),
        (558, 210, .94, 0, guest(F["plum"], give, over=bowl)), (700, 210, .96, 0, guest(F["navy"], ((-9, -58), (12, -58)), held=riding)), (742, 210, .9, 4, guest(F["rose"], wave, over=pennant)), (776, 213, .66, -4, guest(F["kid"], clap)), (806, 213, .9, 0, guest(F["green"], on_the_grass, True, True)), (866, 212, .62, -5, guest(F["girl"], ((-22, -112), (17, -50))))):
        people.append((y, put(x, y, what, size, turn=lean)))
    return calm("".join(ground(x, 209, 116) for x in (140, 295, 450, 605, 760)) + tents + poles + "".join(what for _, what in sorted(people, key=lambda p: p[0])), .9, .07)


# ---------- what one rides past ----------
def sheep(face_, graze=False):
    """Fat-tailed, as sheep are in Mongolia; it looks to the left and stands on y = 0."""
    line, wool = "#5a4a3a", "#f6edd8"
    curls = [(24 * cos(k / 11), -26 + 13 * sin(k / 11)) for k in range(12)]
    body = f"M{curls[0][0]:.1f} {curls[0][1]:.1f}" + "".join(f"A7.6 7.6 0 0 1 {x:.1f} {y:.1f}" for x, y in curls[1:]) + "Z"
    legs = "".join(ink(f"M{x} -14V-1", line, 6.6) + ink(f"M{x} -14V-2", tone, 3) for x, tone in ((-9, "#8a7a62"), (16, "#8a7a62"), (-15, face_), (10, face_)))
    skull = curve([(-14, -34), (-23, -37), (-31, -32), (-37, -23), (-34, -19), (-27, -21), (-17, -24)], True)
    eye = CREAM if face_ < "#a" else HAIR
    head_ = shape(skull, face_, line, wide=2.4) + shape(curve([(-18, -34), (-10, -34), (-6, -27), (-14, -28)], True), face_, line, wide=2) + shape(curve([(-15, -39), (-20, -41), (-25, -38), (-21, -34), (-15, -34)], True), wool, line, wide=1.8) + f'<circle cx="-26" cy="-30" r="1.6" fill="{eye}"/>'
    return (legs + shape(curve([(22, -36), (31, -30), (31, -18), (25, -13), (20, -22)], True), wool, line, fade("#b7a682", 32, -12, 22, -32, .9), wide=2.4) + shape(body, wool, line, fade("#b7a682", 0, -8, 0, -34, .95), wide=2.6)
            + "".join(ink(curve(spiral(a, b, 4, .8, k)), "#b7a682", 1.8) for k, (a, b) in enumerate(((-6, -30), (6, -34), (15, -26), (2, -22)))) + (f'<g transform="rotate(-50 -13 -28)">{head_}</g>' if graze else head_))


def goat(coat, dark):
    line = "#4a3428"
    body = curve([(-22, -38), (0, -38), (22, -40), (27, -28), (22, -18), (0, -15), (-20, -18), (-26, -28)], True)
    legs = "".join(ink(f"M{x} -20V-1", line, 6.4) + ink(f"M{x} -20V-2", tone, 3) for x, tone in ((-13, dark), (17, dark), (-19, coat), (12, coat)))
    fringe = "".join(shape(poly((x, -18), (x + 7, -18), (x + 2, -8)), coat, line, wide=1.8) for x in (-16, -8, 0, 8))
    head_ = curve([(-22, -48), (-32, -50), (-41, -42), (-42, -37), (-34, -37), (-26, -36), (-20, -32), (-14, -36), (-16, -44)], True)
    horn = curve([(-24, -49), (-18, -60), (-8, -62)])
    return (legs + shape(parts([(24, -40), (32, -50), (33, -42)], [(33, -42), (26, -34), (24, -40)]), coat, line, wide=2.2) + fringe + shape(body, coat, line, fade(dark, 0, -14, 0, -34, .9), wide=2.8) + ink(horn, line, 5) + ink(horn, "#c99655", 2)
            + shape(head_, coat, line, fade(dark, -40, -36, -26, -48, .6), wide=2.6) + shape(poly((-22, -46), (-12, -48), (-18, -40)), coat, line, wide=2) + shape(poly((-36, -37), (-30, -37), (-35, -28)), coat, line, wide=1.8) + f'<circle cx="-32" cy="-44" r="1.6" fill="{HAIR if coat > "#8" else CREAM}"/>')


def wayside(n):
    black, brown, white = "#4a3a34", "#8a5a3a", "#efe2c6"
    if n == 0:
        what = ground(170, 183, 104) + put(176, 180, ovoo() + khadag(.15), .5, flip=True) + sprig(64, 187, 18, 3) + sprig(290, 188, 16, 4)
    elif n == 1:
        what = ground(92, 183, 80) + ground(170, 183, 80) + ground(268, 184, 50) + put(124, 180, ger(4), .64) + put(238, 184, cart(), .5) + sprig(18, 187, 16, 5)
    elif n == 2:
        herd = ((70, 152, .74, sheep(white, True), False), (134, 148, .72, goat("#f3ead6", "#b3a88f"), False), (200, 151, .74, sheep(black), True), (262, 155, .78, goat("#7a5442", "#452d22"), False),
                (104, 168, .86, sheep(brown), False), (172, 170, .86, sheep(black, True), False), (240, 174, .9, sheep(white), False), (52, 184, .98, goat("#4a4240", "#241d1c"), False), (134, 187, .98, sheep(black), False), (184, 187, .56, sheep(white), True), (286, 187, .98, sheep(brown, True), True))
        what = "".join(ground(x, y - 1, 34 * size) + put(x, y, animal, size, flip=flip) for x, y, size, animal, flip in herd)
    elif n == 3:
        what = ground(120, 184, 100) + ground(236, 177, 86) + put(318, 176, camel("#dfb06a", "#b07a3e", "#6d4424", saddle=False), .39, flip=True) + put(16, 184, camel("#c98548", "#94522a", "#57301a"), .42)
    else:                                                   # herders; the one in the middle has his uurga with him, the pole with the noose
        noose = curve([(66, -196), (80, -204), (88, -192), (78, -180), (68, -190)])
        uurga = ink("M-26-86L67-196", BROWN, 5) + ink("M-26-86L67-196", "#d9a85c", 2.2) + ink(noose, HAIR, 2.2)
        what = "".join(ground(x, y - 1, 62) + put(x, y, mounted(coat, FOLK[who], hands, False, held), .78) for x, y, coat, who, hands, held in (
            (258, 176, BLACK, "olive", ((-26, -98), (-20, -96)), ""), (172, 180, DUN, "wine", ((-23, -90), (-20, -96)), uurga), (94, 186, WHITE, "blue", ((-26, -98), (-20, -96)), "")))
    return calm(what)


# ---------- the posters after the race ----------
def disc(ground_, beads, fill, line, *shades):
    """The round field of a medal in a ring of beads, like the ring of the sun."""
    rim = "".join(shape(ring(100 + 83 * cos(k / 32), 100 + 83 * sin(k / 32), 5.6, 5.6, 7), beads[k % 2], line, wide=2) for k in range(32))
    return shape(ring(100, 100, 91, 91, 24), ground_, line, wide=4) + rim + shape(FIELD, fill, line, *shades, wide=3.4)


FIELD = ring(100, 100, 74, 74, 24)


def winner():
    """The head of the horse that came in first: forelock tied up, mane trimmed, a khadag round its neck."""
    coat, dark, line, mane, tack = (COATS[0][part] for part in ("coat", "dark", "line", "mane", "tack"))
    r = random.Random(3)
    crest = [(98, 47), (80, 50), (63, 62), (49, 82), (39, 108), (32, 140), (26, 190)]
    neck = parts(crest, [(26, 190), (140, 190)], [(140, 190), (134, 166), (122, 142), (108, 124), (100, 106)], [(100, 106), (98, 47)])
    skull = [(94, 54), (101, 45), (112, 46), (124, 57), (136, 73), (148, 90), (158, 104), (166, 114), (170, 124), (167, 132), (159, 136), (150, 137), (142, 132), (131, 126), (119, 124), (107, 119), (97, 106), (92, 88), (91, 70)]
    face_ = curve(skull, True)
    roots = [curve_at(crest, k / 60) for k in range(56)]    # a brush of short hair stands on the crest
    tips = [(x - (y2 - y1) * k, y + (x2 - x1) * k) for i, (x, y) in enumerate(roots) for (x1, y1), (x2, y2) in ((roots[max(0, i - 1)], roots[min(55, i + 1)]),) for k in ((13 if i % 2 else 9.5) * r.uniform(.92, 1.08) / math.hypot(x2 - x1, y2 - y1),)]
    brush = poly(*roots, *tips[::-1])
    hair = shape(brush, mane, line, fade(line, 80, 90, 40, 60, .5), wide=2.4) + ink("".join(f"M{x:.1f} {y:.1f}L{x + (a - x) * .7:.1f} {y + (b - y) * .7:.1f}" for (x, y), (a, b) in list(zip(roots, tips, strict=True))[2::4]), line, 1.6)
    knot = shape(parts([(101, 47), (100, 36), (93, 22), (90, 10)], [(90, 10), (97, 14), (100, 7)], [(100, 7), (105, 13), (111, 8)], [(111, 8), (113, 20), (110, 36), (111, 47)], [(111, 47), (101, 47)]), mane, line, fade(line, 106, 46, 104, 16, .7), wide=2.8) + ink("M101 37L111 36M101 42L111 41", tack, 4)
    d = parts([(-7, 4), (-9, -10), (-2, -27)], [(-2, -27), (7, -14), (7, 3)])
    ear = lambda x, y, tone, turn: put(x, y, shape(d, tone, None) + ink(d[:-1], line, 3) + f'<path d="{blade((0, 0), (-1, -20), 6)}" fill="{dark}"/>', turn=turn)
    strap = lambda d: ink(d, line, 7.4) + ink(d, tack, 4.6) + ink(d, "#eef0ec", 1.8, 'stroke-dasharray=".1 7"')
    band = parts([(37, 112), (52, 128), (76, 140), (104, 141), (124, 134)], [(124, 134), (131, 150)], [(131, 150), (106, 160), (74, 159), (48, 146), (32, 130)], [(32, 130), (37, 112)])
    silk = shape(band, SKY, INDIGO, fade("#174a70", 80, 164, 76, 138, .9), wide=3.4) + ink(curve([(38, 122), (56, 138), (80, 149), (108, 150)]), INDIGO, 2)
    ends = (shape(parts([(80, 146), (66, 159), (50, 162), (38, 175), (22, 177)], [(22, 177), (30, 185), (30, 193)], [(30, 193), (48, 189), (62, 178), (78, 173), (92, 156)], [(92, 156), (80, 146)]), SILK, INDIGO, fade("#174a70", 90, 150, 50, 180, .9), wide=3.2) + ink(curve([(80, 157), (62, 168), (46, 179)]), INDIGO, 2)
            + shape(parts([(84, 150), (82, 166), (72, 177), (72, 190)], [(72, 190), (82, 186), (92, 191)], [(92, 191), (94, 179), (102, 168), (100, 150)], [(100, 150), (84, 150)]), SKY, INDIGO, fade("#174a70", 96, 150, 82, 186, .9), wide=3.2) + ink(curve([(92, 160), (86, 174), (83, 184)]), INDIGO, 2)
            + shape(curve([(78, 142), (90, 137), (102, 142), (103, 154), (91, 159), (79, 154)], True), SKY, INDIGO, fade("#174a70", 102, 160, 84, 140, .9), wide=3.2))
    return (disc(RUST, (OCHRE, FLAME), "#f3bd5c", BROWN, spot("#fbe3a0", 132, 66, 60, 1), fade(FLAME, 100, 176, 100, 96, .9)) + ear(112, 50, dark, 16)
            + inside(FIELD, hair, shape(neck, coat, line, fade(dark, 140, 180, 70, 120, .95), fade(dark, 106, 118, 80, 100, .9), wide=4), silk) + ends + shape(face_, coat, None, fade(dark, 104, 130, 124, 84, .9), spot("#8f8078", 166, 124, 22, .95)) + ink(face_, line, 3.8)
            + knot + ear(95, 53, coat, -4) + strap("M97 57Q100 92 141 122") + strap("M146 84Q136 104 129 126") + ink(ring(143, 124, 5.4, 5.4, 9), line, 6) + ink(ring(143, 124, 5.4, 5.4, 9), "#dfe6e6", 2.8)
            + shape(curve([(113, 74), (119, 69), (127, 71), (130, 78), (122, 80.5), (115, 79)], True), "#2a1b18", line, wide=2) + '<circle cx="120.5" cy="73" r="1.9" fill="#fff"/>' + ink(curve([(109, 71), (118, 64.5), (129, 67)]), line, 2.6)
            + ink(curve([(156, 112), (162, 112), (165, 118), (161, 122)]), line, 3.4) + ink(curve([(167, 129), (157, 128), (150, 124)]), line, 2.6))


def racer(t, coat, dark, hair):
    """A race horse, 36 high, at the time t of a leap; it runs to the right with trimmed mane and tied tail."""
    def leg(x, y, phase, tone):
        a = t + phase
        d = curve(bent((x, y), (x + 13 * cos(a) + 2, -1.5 - 7 * max(0, sin(a))), 7.6, -1 if x > 0 else 1))
        return ink(d, BROWN, 5.2) + ink(d, tone, 2.6)
    body = curve([(-17, -20), (-10, -24), (2, -22.5), (12, -24), (18, -19), (15, -12), (3, -10.5), (-8, -12), (-16, -14)], True)
    neck = [(6, -22), (14, -29), (20, -35), (25, -37), (31, -31), (36, -25), (33, -22), (26, -25), (21, -20), (17, -12), (8, -13)]
    brush = poly((4, -23), (8, -29), (10, -28), (12, -34), (14, -32), (17, -38), (19, -36), (22, -40), (24, -37), (15, -27))
    tail = shape(tongue([(-15, -21), (-22, -25), (-28, -23), (-36, -25)], 5), hair, HAIR, wide=1.6) + shape(tongue([(-26, -23.5), (-31, -23), (-36, -20), (-42, -19)], 8), hair, HAIR, wide=1.6) + ink("M-26-26L-25-21", RUST, 2.6)
    return (leg(12, -13, .12, dark) + leg(-12, -14, .62, dark) + tail + shape(brush, hair, HAIR, wide=1.6) + shape(body, coat, BROWN, fade(dark, 0, -9, 0, -21, .9), wide=2.2) + shape(curve(neck, True), coat, None) + ink(curve(neck), BROWN, 2.2)
            + shape("M22-36L22-42L26-37Z", coat, BROWN, wide=1.6) + ink("M25-38L26-44", HAIR, 3.4) + f'<circle cx="27.5" cy="-31.5" r="1.3" fill="{HAIR}"/>' + leg(14, -13, 0, coat) + leg(-13, -14, .5, coat))


def five():
    """The first five horses, and the bowl of airag that they are named after."""
    line, wood, silver = "#3a1c10", "#a8602c", "#e3eaea"
    at = lambda a, far=0: (100 + (112 + far) * math.sin(math.radians(a)), 194 - (112 + far) * math.cos(math.radians(a)))
    crest = [at(a) for a in range(-44, 45, 8)]
    hill = mound(crest, 200, 6, wide=3.4)
    run = "".join(put(*at(a, far), racer(t, *coat), size, turn=a * .8) for a, far, t, size, coat in ((-29, 1, .06, .8, BAY), (29, 1, .02, .8, BLACK), (-14.5, 0, -.05, .84, DUN), (14.5, 0, .08, .84, RED_ONE), (0, -2, 0, .92, WHITE)))
    end = lambda way: shape(parts([(100 + way * 40, 149), (100 + way * 52, 151), (100 + way * 64, 160)], [(100 + way * 64, 160), (100 + way * 54, 168), (100 + way * 49, 180)], [(100 + way * 49, 180), (100 + way * 30, 172), (100 + way * 8, 165)], [(100 + way * 8, 165), (100 + way * 40, 149)]), SILK, INDIGO, fade("#174a70", 100 + way * 14, 164, 100 + way * 50, 168, .9), wide=3)
    silk = end(-1) + end(1) + shape(parts([(56, 152), (100, 144), (144, 152)], [(144, 152), (122, 166), (100, 169), (78, 166), (56, 152)]), SKY, INDIGO, fade("#174a70", 100, 172, 100, 148, .9), wide=3)
    bowl = parts([(61, 112), (63, 127), (74, 142), (88, 150)], [(88, 150), (86, 157)], [(86, 157), (100, 160), (114, 157)], [(114, 157), (112, 150)], [(112, 150), (126, 142), (137, 127), (139, 112)], [(139, 112), (100, 123), (61, 112)])
    rim = curve([(61, 113), (80, 120.5), (100, 123), (120, 120.5), (139, 113)])
    crown = parts([(82, 114), (80, 104), (69, 94)], [(69, 94), (84, 97), (92, 105)], [(92, 105), (95, 95), (100, 87)], [(100, 87), (106, 95), (109, 105)], [(109, 105), (117, 98), (131, 94)], [(131, 94), (121, 104), (119, 114)])
    return (disc("#94a6ae", (silver, SKY), "#8dbcbb", "#2b3f4a", fade("#3f8f99", 100, 20, 100, 92, .95)) + inside(FIELD, hill) + ink(FIELD, "#2b3f4a", 3.4) + run + silk
            + shape(curve([(63, 112), (80, 103), (100, 101), (120, 103), (137, 112), (100, 122)], True), MILK, DEEP, wide=2.8) + shape(crown, MILK, None, fade("#a9cbd4", 100, 120, 100, 100, .6)) + ink(crown[:-1], DEEP, 2.8)
            + shape(bowl, wood, line, fade("#5a2a12", 136, 150, 92, 122, .95), wide=3.6) + inside(bowl, ink("M80 157H120", line, 10) + ink("M80 157H120", silver, 5.6)) + ink(rim, line, 9) + ink(rim, silver, 5.4) + ink(rim, "#9fb0b6", 1.6, 'stroke-dasharray=".1 5"') + horns(100, 138, 13, silver, 3.2))


def home():
    """Everybody else rides home; the smoke of the ger can be seen already."""
    coat, dress = COATS[0], DRESS[0]
    fill, dark, line = coat["coat"], coat["dark"], coat["line"]
    twin = lambda draw: draw(lambda x: x) + draw(lambda x: 224 - x)
    sky = (f'<path d="{FIELD}" fill="#f6d99c"/>' + grain(FIELD, fade(FLAME, 100, 20, 100, 104, .85)) + shape(ring(45, 88, 13, 13, 14), "#dc5a2a", RUST, fade("#8e2f24", 45, 104, 45, 80, .8), wide=2.6)
           + peak(88, 122, 58, 40, "violet", 9) + peak(34, 122, 50, 34, "crimson", 12) + peak(146, 124, 88, 78, "holy", 2, .42)
           + mound([(16, 124), (44, 116), (84, 114), (130, 118), (190, 112)], 200, 3, wide=3))
    path = shape(parts([(84, 186), (72, 166), (55, 154), (61, 142), (57, 130)], [(57, 130), (62, 130)], [(62, 130), (69, 142), (68, 152), (92, 160), (124, 186)], [(124, 186), (84, 186)]), "#f0dba6", None, fade("#c98f4c", 100, 186, 60, 130, .8))
    puff = curve([(61, 107), (64, 100), (59, 93), (64, 85), (60, 77)])
    smoke, tent = ink(puff, BROWN, 5.4) + ink(puff, CREAM, 3), put(59, 129, ger(4), .115)
    neck = [(120, 94), (107, 76), (97, 62), (90, 57), (83, 61), (75, 72), (67, 82), (68, 88), (75, 88), (84, 83), (90, 92), (98, 108)]
    brush = poly((116, 90), (121, 84), (113, 80), (116, 74), (107, 70), (109, 64), (101, 61), (101, 55), (94, 55), (96, 62))
    horse_ = (shape(brush, coat["mane"], coat["hair"], wide=2.4) + shape(curve(neck, True), fill, None, fade(dark, 104, 106, 92, 76, .9)) + ink(curve(neck), line, 3) + shape("M84 62L82 48L91 57Z", fill, line, wide=2.4) + ink("M92 57L95 44", coat["hair"], 7) + ink("M92 57L95 45", coat["mane"], 3.6) + ink("M90.5 55L95 56", coat["tack"], 2.6)
              + ink("M88 60L77 86M74 73L83 84", coat["tack"], 2.6) + f'<circle cx="82" cy="69" r="2" fill="{HAIR}"/>')
    fore = "".join(ink(f"M{x} 134V164", line, 9) + ink(f"M{x} 134V162", dark, 4.4) + ink(f"M{x} 166v1", coat["hoof"], 8) for x in (105, 119))
    leg = lambda at: shape(parts([(at(90), 122), (at(88), 142), (at(93), 153), (at(92), 164), (at(90), 170)], [(at(90), 170), (at(102), 170)], [(at(102), 170), (at(101), 163), (at(103), 152), (at(105), 144), (at(111), 132)], [(at(111), 132), (at(90), 122)]), fill, line, fade(dark, at(92), 172, at(98), 130, .8), wide=3) + ink(f"M{at(92)} 170.5H{at(100)}", coat["hoof"], 5)
    rump = curve([(88, 118), (90, 104), (100, 97), (112, 95), (124, 97), (134, 104), (136, 118), (133, 133), (124, 140), (112, 138), (100, 140), (91, 133)], True)
    tail = (shape(parts([(107, 99), (103, 111), (108, 122)], [(108, 122), (101, 136), (102, 157)], [(102, 157), (107, 152), (111, 161), (116, 152), (122, 156)], [(122, 156), (123, 136), (116, 122)], [(116, 122), (121, 111), (117, 99)], [(117, 99), (107, 99)]), coat["mane"], coat["hair"], fade(coat["hair"], 112, 160, 112, 118, .8), wide=2.8)
            + ink(curve([(110, 128), (108, 140), (108, 150)]) + curve([(115, 128), (117, 140), (116, 150)]), coat["hair"], 1.6) + ink("M106 122H118", coat["hair"], 7) + ink("M107 122H117", coat["tack"], 3.6))
    felt = shape(parts([(88, 106), (94, 92), (112, 88), (130, 92), (136, 106)], [(136, 106), (124, 101), (112, 100), (100, 101), (88, 106)]), coat["felt"], BROWN, wide=2.8)
    thigh = lambda at: limb([(at(102), 93), (at(90), 98), (at(87), 112)], 9, dress["silk"], dress["line"]) + shape(parts([(at(82), 110), (at(83), 122), (at(79), 126)], [(at(79), 126), (at(92), 126)], [(at(92), 126), (at(92), 110)], [(at(92), 110), (at(82), 110)]), "#6a3a22", HAIR, wide=2.4)
    sleeve = lambda at: limb([(at(100), 70), (at(91), 80), (at(97), 89)], 8, dress["silk"], dress["line"])
    vest = parts([(98, 95), (96, 80), (98, 69), (105, 63)], [(105, 63), (112, 65), (119, 63)], [(119, 63), (126, 69), (128, 80), (126, 95)], [(126, 95), (112, 98), (98, 95)])
    shell = curve([(100.5, 57), (100, 47), (105, 39), (112, 36.5), (119, 39), (124, 47), (123.5, 57), (112, 60.5)], True)
    child = (twin(sleeve) + shape(vest, dress["vest"], dress["seam"], fade(dress["seam"], 128, 96, 108, 72, .7), wide=3) + ink("M98 74Q112 78 126 74M97 90Q112 94 127 90", dress["seam"], 1.6) + put(112, 83, sign(dress["sign"], dress["silk"], dress["line"]), 1.15, turn=-14)
             + shape(parts([(106, 58), (106, 65)], [(106, 65), (112, 67), (118, 65)], [(118, 65), (118, 58)], [(118, 58), (106, 58)]), SKIN, BROWN, wide=2.4) + shape(shell, dress["silk"], dress["line"], fade(dress["dark"], 124, 58, 106, 44, .9), wide=3) + ink("M112 37V59", dress["trim"], 4) + ink(curve([(101, 55.5), (112, 59), (123, 55.5)]), dress["trim"], 3) + f'<circle cx="112" cy="35.5" r="2.6" fill="{dress["trim"]}" stroke="{dress["line"]}" stroke-width="1.8"/>')
    return disc("#8a4a26", ("#e3b06a", "#c47a3a"), "#f3cf8e", BROWN) + inside(FIELD, sky, path, smoke, tent, ground(112, 170, 34)) + ink(FIELD, BROWN, 3.4) + horse_ + fore + twin(leg) + shape(rump, fill, line, fade(dark, 112, 144, 112, 104, .9), wide=3.2) + tail + felt + twin(thigh) + child


def streamer(n):
    """What flies behind the child while the khadag carries the horse: one wave in 4 pictures."""
    way = lambda shift, low: [(206 - i * 25, 34 + low + math.sin(n / 4 * math.tau - i * .9 + shift) * (2 + i * 1.6)) for i in range(8)]
    return ribbon(way(1.3, 9), 20, SILK, INDIGO, "#174a70") + ribbon(way(0, -5), 24, SKY, INDIGO, "#174a70")


LAYERS = {
    "streamer": lambda: (212, 76, [streamer(n) for n in range(4)]), "hole": hole, "stone": stone, "airag": airag, "khadag": scarf, "dust": lambda: (90, 60, [dust(n) for n in range(4)]), "splash": lambda: (90, 60, [splash(n) for n in range(3)]),
    "crowd": lambda: (900, 230, [crowd(n) for n in range(2)]), "shadow": lambda: (170, 30, ground(85, 15, 76, "#4a5424", .8)), "gate": lambda: (150, 330, [gate(n) for n in range(2)]), "wayside": lambda: (330, 200, [wayside(n) for n in range(5)]), "medal": lambda: (200, 200, [winner(), five(), home()]),
}

if __name__ == "__main__":
    paint({f"race/{name}": layer for name, layer in LAYERS.items()}, [f"race/{name}" for name in sys.argv[1:]], 2, 2)
