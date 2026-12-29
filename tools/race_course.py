#!/usr/bin/env python3
"""Paints the land of the horse race in the manner of the wallpaper: desktop/art/race/*.webp.

    python tools/race_course.py              all of it
    python tools/race_course.py far grass    only these

Far, hills, grass and reeds are tiles: each runs on into itself, so that the land never ends. Marsh, sand and stream lie on the grass.
"""
import math, random, re, sys

from PIL import Image, ImageChops, ImageStat

from paint import (BROWN, CREAM, LEAF, OLIVE, PINE, SLATE,
                   ROOT, blade, bud, cloud, curve, curve_at, defs, fade, grain, ink, inside, leaf, lily, mound, paint, parts, peak, picture, put, shape, tuft)

MIST, GOLD = "#c6dacb", "#e8c65f"


# ---------- how a tile meets itself ----------
def tile(width, height, *rows):
    """A sheet whose right end runs on into its left one. The rows, from back to front, are drawn three times, one width apart, so that
    whatever crosses an edge comes in again on the other side; a row in a list is as broad as the sheet and drawn once. The two filters of
    picture() are taken over with a noise that repeats with the width: lines tremble alike at both ends, and there is no seam to hide."""
    page = picture(width, height, "", 2)
    for name in ("grain", "hand"):
        steps = re.search(rf'<filter id="{name}"[^>]*>(.*?)</filter>', page, re.S)[1]
        steps = re.sub(r'(<feTurbulence [^>]*?)( result="\w+")?/>', rf'\1 stitchTiles="stitch" x="0" y="-20" width="{width}" height="{height + 40}"/><feTile\2/>', steps)
        defs.append(f'<filter id="{name}-round" filterUnits="userSpaceOnUse" x="-20" y="-20" width="{width + 40}" height="{height + 40}" color-interpolation-filters="sRGB">{steps}</filter>')
    body = "".join(row[0].replace("url(#grain)", "url(#grain-round)") if isinstance(row, list) else "".join(put(k * width, 0, row) for k in (-1, 0, 1)) for row in rows)
    return width, height, f'<g id="plain" filter="url(#hand-round)">{body}</g>'


def small(x, y, what, scale, line=1.0):
    """Set down smaller, but the ink does not get thinner with it."""
    return put(x, y, re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{float(m[1]) * line / scale:.2f}"', what), scale)


def strokes(seed, width, top, floor, size, gap, colour, strong, wide=1.6):
    """Short strokes of grass, small at the back and large at the front, never in rows."""
    r, d, y = random.Random(seed), "", top
    while y < floor:
        near = .5 + .5 * (y - top) / (floor - top)
        x = r.uniform(0, gap)
        while x < width:
            s = size * near * r.uniform(.7, 1.25)
            d += f"M{x:.1f} {y + r.uniform(-.8, .8) * size * near:.1f}q{s * .6:.1f} {-s * .75:.1f} {s * 1.5:.1f} {-s * .1:.1f}"
            x += gap * near * r.uniform(.4, 1.8)
        y += size * 1.6 * near
    return ink(d, colour, wide, f'opacity="{strong}"')


def flat_stone(x, y, w, seed, fill="#b9b7a6", line=2.0):
    r = random.Random(seed)
    d = curve([(x + w * .5 * r.uniform(.88, 1.1) * math.cos(k / 7 * math.tau), y + w * .24 * r.uniform(.88, 1.1) * math.sin(k / 7 * math.tau)) for k in range(7)], True)
    return shape(d, fill, "#3f4648" if line > 1.5 else "#8a8463", fade(SLATE, x, y + w * .25, x, y - w * .1, .85), wide=line)


# ---------- the far mountains ----------
def far():
    """(x, width, height, stone, seed, snow): the tall ones behind, the small ones in front. Between some of them one sees the sky."""
    back = [(138, 200, 170, "violet", 7, .26), (330, 148, 150, "gold", 3, 0), (572, 350, 204, "holy", 2, .42), (828, 190, 176, "indigo", 8, .24), (1002, 142, 138, "bone", 2, 0),
            (1258, 204, 188, "violet", 9, .26), (1440, 146, 134, "bone", 4, 0), (1586, 176, 172, "indigo", 10, 0), (1776, 146, 152, "gold", 5, 0)]
    front = [(28, 122, 100, "crimson", 12, 0), (236, 124, 104, "bone", 6, 0), (412, 122, 104, "crimson", 14, 0), (724, 128, 116, "crimson", 15, 0), (918, 130, 106, "violet", 13, 0),
             (1140, 118, 100, "gold", 17, 0), (1356, 122, 106, "crimson", 16, 0), (1510, 112, 92, "violet", 19, 0), (1676, 120, 100, "crimson", 12, 0)]
    def one(x, w, h, rock, seed, snow):
        what = peak(0, 0, w / .6, h / .6, rock, seed, snow)
        haze = grain(what.split('"')[1], fade(MIST, 0, 0, 0, -max(130, h * .9), .9))           # the first path of a peak is its outline
        return put(x, 234, what + haze, .6)
    clouds = "".join(small(x - w * scale / 2, y, cloud(w, rows, seed, lean)[2], scale, .62) for x, y, w, rows, seed, lean, scale in (
        (470, 116, 560, (2, 4), 9, .1, .36), (1072, 122, 620, (2, 5), 1, -.1, .34), (1660, 128, 440, (1, 3), 2, .12, .38)))
    return tile(1800, 230, "".join(one(*p) for p in back), "".join(one(*p) for p in front), clouds)


# ---------- the mounds in front of them ----------
def hill(x, y, left, right, seed, flip=False, **more):
    """A mound with its crest at x, y, which runs out to the left and to the right of it. Mirrored, its creases fall the other way."""
    side, foot = ((1.04, 1.02), (.78, .8), (.52, .46), (.26, .13)), 128
    west, east = (right, left) if flip else (left, right)
    line = [(-west * a, y + (foot - y) * b) for a, b in side] + [(0, y)] + [(east * a, y + (foot - y) * b) for a, b in side[::-1]]
    return put(x, 0, mound([(a / .7, b / .7) for a, b in line], (foot + 8) / .7, seed, **more), .7, flip=flip)


def hills():
    wide = 1600
    crest = [(x, 117 + 5 * math.sin(math.tau * x / 800) + 3 * math.sin(math.tau * x / 320 + 1)) for x in range(-40, wide + 41, 40)]
    far_ones = {"gold": "#dcc070", "green": "#93a352"}
    behind = hill(372, 74, 170, 240, 3, creases=.6, flip=True, **far_ones) + hill(820, 64, 250, 190, 4, creases=0, **far_ones) + hill(1420, 70, 210, 230, 8, creases=0, **far_ones)
    before = hill(120, 58, 330, 250, 1, creases=1) + hill(600, 66, 200, 330, 2, creases=.7, flip=True) + hill(1130, 52, 370, 240, 5, creases=1.2)
    d = curve(crest) + f"L{wide + 40} 230L-40 230Z"
    plain = shape(d, "#bdb866", None, fade("#7f9444", 0, 196, 0, 120, .95), fade("#6f8a3e", 0, 230, 0, 150, .8)) + ink(curve(crest), PINE, 2.6)
    return tile(wide, 200, behind, before, [plain], strokes(3, wide, 130, 200, 8, 70, PINE, .34, 1.4))


# ---------- the ground the horses run on ----------
def posy(x, y, size, tone, seed):
    """A few small flowers of one kind, close together."""
    r = random.Random(seed)
    spots = [(x + r.uniform(-15, 15) * size, y + r.uniform(-4, 4) * size, r.uniform(1.3, 1.9) * size) for _ in range(6)]
    return ink("".join(f"M{a:.1f} {b:.1f}v{4 * size:.1f}" for a, b, _ in spots), "#5f7a35", 1.2) + "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{c:.1f}" fill="{tone}"/>' for a, b, c in spots)


def grass():
    wide, high = 1400, 290
    r = random.Random(11)
    sheet = f"M-20 14H{wide + 20}V{high + 20}H-20Z"
    base = shape(sheet, "#c3bf68", None, fade("#b2b057", 0, 0, 0, high, .5, .5), fade("#8ea146", 0, 240, 0, 138, .9), fade("#6f8a3e", 0, 340, 0, 180, .9), fade(GOLD, 0, 8, 0, 50, .95)) + ink(f"M-20 14H{wide + 20}", PINE, 3.6)
    paths, hooves = "", ""
    for y, x in ((49, 40), (90, 210), (134, -60)):          # where many have run before, the grass is worn
        while x < wide - 60:
            long = min(r.uniform(260, 420), wide - 60 - x)
            back = [(x + long * k, y - 4 * math.sin(math.pi * k) * r.uniform(.6, 1.3)) for k in (0, .15, .35, .55, .8, 1)]
            front = [(x + long * k, y + 4 * math.sin(math.pi * k) * r.uniform(.6, 1.3)) for k in (.86, .6, .4, .2)]
            paths += grain(curve([(a, y + (b - y) * 2.1) for a, b in (*back, *front)], True), fade("#ddcc88", 0, y + 10, 0, y - 10, .5, .5))
            for _ in range(int(long / 46)):
                a, b = x + long * r.uniform(.12, .88), y + r.uniform(-1.5, 2)
                hooves += f"M{a:.1f} {b:.1f}q2.4 -3 4.8 0"
            x += long + r.uniform(70, 190)
    # what is small and bright grows behind the lanes and in front of them, never on them
    flowers = "".join(posy(*p, i) for i, p in enumerate(((96, 27, 1, "#f4d23c"), (520, 26, 1, "#f7ecd0"), (884, 28, 1, "#c08fc6"), (1210, 27, 1, "#f4d23c"),
                                                         (210, 178, 1.5, "#f4d23c"), (468, 226, 1.8, "#c08fc6"), (742, 172, 1.5, "#f7ecd0"), (1000, 206, 1.7, "#f4d23c"), (1290, 186, 1.6, "#c08fc6"), (660, 268, 2, "#f4d23c"), (1120, 262, 2, "#f7ecd0"))))
    pebbles = "".join(flat_stone(x + dx, y + dy, w, x + dx, "#cfc8ac", 1.3) for x, y in ((330, 194), (860, 238), (1180, 168), (70, 252), (590, 30), (1060, 31)) for dx, dy, w in ((0, 0, 9), (10, 3, 6), (-8, 4, 5)))
    clumps = "".join(small(x, y, tuft(0, 0, 40, x), s, .5) for x, y, s in ((140, 214, .5), (392, 176, .42), (610, 198, .46), (926, 176, .42), (1086, 226, .52), (1348, 236, .54), (540, 280, .6), (820, 284, .6)))
    edge = "".join(small(x, 16, tuft(0, 0, 30, i), s, .5) for i, (x, s) in enumerate((r.uniform(0, wide), r.uniform(.28, .5)) for _ in range(24)))
    # between the lanes nobody runs: there it stands higher. The two rows go up and down with the hills, so one sees where a lane goes
    rows, x = "", 0
    while x < wide:
        for y in (68, 111):
            a, b, s = x + r.uniform(-5, 5), y + r.uniform(-2, 2), r.uniform(.8, 1.3) * (1 if y < 100 else 1.25)
            rows += f"M{a:.1f} {b:.1f}q{-1 * s:.1f} {-4 * s:.1f} {-4 * s:.1f} {-6 * s:.1f}M{a + 1:.1f} {b:.1f}q{.4 * s:.1f} {-5 * s:.1f} {1.4 * s:.1f} {-9 * s:.1f}M{a + 2:.1f} {b:.1f}q{2 * s:.1f} {-4 * s:.1f} {5.4 * s:.1f} {-6 * s:.1f}"
        x += 20
    return tile(wide, high, [base], paths, ink(rows, "#5f7431", 1.7, 'opacity=".85"'), ink(hooves, "#8f7d3c", 1.5, 'opacity=".5"'), strokes(5, wide, 32, 146, 7.5, 74, "#7c8840", .55), strokes(6, wide, 152, high, 11, 80, "#4f6b34", .6, 1.8), flowers + pebbles + clumps + edge)


# ---------- right in front of the viewer ----------
def edelweiss(x, y, size, seed):
    """Tsagaan turuu: a star of white wool around small yellow heads."""
    r = random.Random(seed)
    star = lambda many, long, wide, tone: "".join(
        f'<path d="{blade((0, 0), (math.cos(a) * long * k, math.sin(a) * long * .74 * k), wide)}" fill="{tone}" stroke="#6b7048" stroke-width="1.7" stroke-linejoin="round"/>'
        for i in range(many) for a, k in [((i + r.uniform(-.25, .25)) / many * math.tau, r.uniform(.8, 1.12))])
    heads = "".join(f'<circle cx="{a}" cy="{b}" r="2.3" fill="#d8b23f" stroke="#6d5a20" stroke-width="1.1"/>' for a, b in ((-3.6, 0), (3.4, -.4), (0, 2.6), (-.4, -3), (0, 0)))
    return put(x, y, star(8, 17, 6, "#dfe2c8") + star(6, 11.5, 5.6, "#f8f5e4") + heads, size)


def plumes(x, high, seed):
    """Feather grass: long silky hair, laid over by the wind."""
    r = random.Random(seed)
    out = small(x + 4, 124, tuft(0, 0, 40, seed), .7, .7)
    for i in range(7):
        lean, h = 10 + i * 6 + r.uniform(-3, 3), high * r.uniform(.8, 1) * (1 - .03 * i)
        foot, knee = (x + i * 1.6, 126), (x + i * 1.6 + lean * .4, 124 - h * .62)
        tip = (knee[0] + 16 + lean * .9, 124 - h * r.uniform(.84, 1))
        out += ink(curve([foot, (foot[0] + lean * .1, 124 - h * .3), knee]), "#5f7238", 1.8)
        out += f'<path d="{blade(knee, tip, 6.5, -7)}" fill="#faf3dc" stroke="#857a42" stroke-width="1.5" stroke-linejoin="round"/>'
    return out


stalk = lambda *points: ink(curve(points), PINE, 6.4) + ink(curve(points), LEAF, 3)


def reeds():
    out = "".join(small(x, 124, tuft(0, 0, 60, seed), size / 60, .9) for x, size, seed in ((84, 62, 1), (118, 40, 6), (676, 56, 2), (1120, 66, 3)))
    out += plumes(262, 78, 4) + plumes(312, 60, 9) + plumes(880, 76, 5)
    for x, lean, turn in ((494, 12, -10), (1236, -8, 8)):
        out += stalk((x, 126), (x + lean * .2, 96), (x + lean, 64)) + small(x, 116, leaf(0, 0, 150, -38), .26, .62) + small(x, 110, leaf(0, 0, 130, -146, fill=OLIVE), .26, .62) + small(x + lean, 68, lily(turn), .29, .55)
    out += stalk((1234, 104), (1248, 88), (1262, 78)) + small(1262, 76, bud(-24), .3, .55)
    out += "".join(ink(f"M{x + lean} 126Q{x + lean * .6} {y + 22} {x} {y}", PINE, 3) + edelweiss(x, y, s, x) for x, y, lean, s in ((730, 66, 7, .95), (756, 80, -3, .82), (1012, 72, 6, .95)))
    return tile(1300, 120, out)


# ---------- what lies on the grass ----------
def sunk(d, earth, what, deep):
    """A hollow with something in it: where the edge is on the far side, one sees the earth of the bank."""
    return inside(d, f'<path d="{d}" fill="{earth}"/>', put(0, deep, what))


def spray(colour):
    """The soft ends of a patch: it thins out to dots on both sides."""
    left, right = "M8 27C44 9 130 5 210 7V46C130 49 50 44 8 27Z", "M412 25C372 8 290 5 210 7V46C290 48 366 44 412 25Z"
    return grain(left, fade(colour, 150, 0, 12, 0, 1)) + grain(right, fade(colour, 270, 0, 408, 0, 1))


def rushes(x, y, high, seed):
    """Dark blades out of the wet, some with a brown head."""
    r, out = random.Random(seed), ""
    for i in range(5):
        lean = (i - 2) * 2.6 + r.uniform(-1, 1)
        tip = (x + i * 2.4 + lean, y - high * r.uniform(.7, 1.1))
        out += ink(f"M{x + i * 2.4:.1f} {y}Q{x + i * 2.4:.1f} {y - high * .5:.1f} {tip[0]:.1f} {tip[1]:.1f}", PINE, 2.2)
        if i % 3 == 1:
            out += ink(f"M{tip[0]:.1f} {tip[1]:.1f}v4", BROWN, 3.6)
    return out


def marsh():
    mud = curve([(48, 27), (96, 16), (160, 12), (236, 11), (312, 13), (372, 24), (330, 38), (262, 42), (176, 43), (100, 39)], True)
    pools = [curve(p, True) for p in ([(60, 28), (98, 20), (150, 19), (178, 26), (140, 34), (92, 35)], [(170, 20), (226, 14), (290, 17), (318, 24), (268, 29), (206, 28)], [(196, 37), (250, 32), (316, 32), (350, 30), (322, 38), (250, 41)])]
    water = "".join(sunk(d, "#1d3a2c", shape(d, "#2d6e74", None, fade("#123c44", 0, 42, 0, 16, .9)), 2.4) + ink(d, "#12333a", 2.2) for d in pools)
    glints = ink("M92 27h26M126 31h16M204 21h34M252 25h26M236 37h30M290 35h18", "#d8efe6", 2.2)
    plants = "".join(rushes(x, y, h, i) for i, (x, y, h) in enumerate(((66, 25, 12), (152, 19, 11), (186, 34, 14), (300, 18, 11), (340, 27, 13), (120, 42, 12), (270, 45, 11))))
    return 420, 52, spray("#4c7038") + f'<path d="{mud}" fill="#48703c"/>' + grain(mud, fade("#24452f", 0, 46, 0, 14, .9)) + water + glints + plants


def sand():
    dune = curve([(30, 30), (70, 24), (96, 15), (150, 13), (196, 8), (262, 9), (306, 15), (352, 16), (392, 25), (356, 31), (330, 39), (268, 41), (214, 45), (150, 40), (104, 40), (74, 34)], True)
    r = random.Random(3)
    ripples = ""
    for row, y in enumerate((15, 20.5, 26, 31.5, 37)):
        x = 74 + abs(row - 2) * 30 + r.uniform(0, 20)
        while x < 350 - abs(row - 2) * 34:
            long = r.uniform(34, 62)
            ripples += curve([(x, y + 1), (x + long * .3, y - 1.8), (x + long * .6, y + .9), (x + long, y - 1)])
            x += long + r.uniform(10, 26)
    return 420, 52, spray("#f3dfa8") + f'<path d="{dune}" fill="#f7e6b6"/>' + grain(dune, fade("#d3a35a", 0, 48, 0, 20, .85)) + ink(ripples, "#b48448", 1.9)


def stream():
    """It winds from the far edge towards the viewer: narrow and quick turns at the back, broad ones in front, and slips away behind the near bank.
    (left x, y, right x, y, how far the shallows reach in on the left, on the right): the water is deep where the bend is thrown out."""
    course = [(154, 12, 214, 12, .15, .15), (130, 21, 205, 21, .1, .16), (98, 32, 185, 32, .06, .2), (78, 46, 172, 46, .05, .24), (82, 62, 188, 62, .1, .2), (104, 78, 220, 77, .2, .1), (113, 95, 235, 94, .25, .05),
              (94, 114, 226, 114, .2, .07), (62, 132, 210, 131, .1, .13), (40, 150, 196, 146, .05, .2), (28, 166, 172, 160, .05, .22), (30, 179, 128, 174, .12, .16)]
    left, right = [(a, b) for a, b, *_ in course], [(c, d) for _, _, c, d, *_ in course]
    d = parts(left, [left[-1], (44, 184), (74, 183), right[-1]], right[::-1], [right[0], left[0]])
    across = lambda t, k: tuple(a + (b - a) * k for a, b in zip(curve_at(left, t), curve_at(right, t)))
    deep = parts([(a + (c - a) * k, b + (e - b) * k) for a, b, c, e, k, _ in course], [(c + (a - c) * k, e + (b - e) * k) for a, b, c, e, _, k in course][::-1], [(205, 12), (163, 12)])
    r, t, row, ripples = random.Random(4), .05, 0, {1.6: "", 2.0: "", 2.5: ""}
    while t < .97:
        for k in ((.32, .72) if row % 2 else (.5,)):
            x, y = across(t, k + r.uniform(-.12, .12))
            long = (9 + 26 * t) * r.uniform(.7, 1.3)
            ripples[1.6 if t < .35 else 2.0 if t < .7 else 2.5] += curve([(x - long / 2, y + long * .05), (x - long * .15, y - long * .07), (x + long * .2, y + long * .03), (x + long / 2, y - long * .04)])
        t, row = t + .028 + .03 * t, row + 1
    water = f'<path d="{d}" fill="#a8d3c5"/>' + f'<path d="{deep}M150 0H218V14H150Z" fill="#4f9fb0"/>' + grain(deep, fade("#1f6078", 0, 190, 0, 40, .9)) + "".join(ink(line, CREAM, w) for w, line in ripples.items())
    stones = "".join(flat_stone(*s) for s in ((86, 40, 14, 1), (77, 51, 10, 3), (229, 85, 17, 4), (236, 98, 12, 5, "#d0c3a0"), (217, 74, 9, 9, "#d0c3a0"), (48, 142, 21, 6), (36, 155, 14, 7, "#d0c3a0"), (68, 130, 11, 10)))
    grown = "".join(small(x, y, tuft(0, 0, 40, i), s, .6) for i, (x, y, s) in enumerate(((152, 15, .26), (217, 15, .24), (116, 100, .3), (180, 58, .26), (186, 158, .42), (142, 175, .5), (92, 183, .5), (48, 184, .44))))
    return 260, 190, sunk(d, "#7a5228", water, 5) + ink(d, PINE, 2.6) + stones + grown


def chalk():
    """The line in the grass, sprinkled by hand, from the far edge to the viewer. It leans as the noses stand when all are level."""
    r = random.Random(2)
    side = lambda a, b: [(a + (b - a) * k + r.uniform(-1.4, 1.4) * (.4 + k), 1 + 247 * k) for k in (0, .1, .2, .32, .44, .56, .68, .8, .9, 1)]
    left, right, wider = side(14, 75), side(21, 86), lambda run, out: [(x + out, y) for x, y in run]
    band = lambda out: parts(wider(left, -out), [(left[-1][0] - out, 248), (right[-1][0] + out, 248)], wider(right, out)[::-1], [(right[0][0] + out, 1), (left[0][0] - out, 1)])
    return 90, 250, grain(band(3.4), fade("#fbf4e2", 0, 250, 0, 0, .75, .55)) + f'<path d="{band(0)}" fill="#fbf4e2"/>' + grain(band(0), fade("#b3a675", 30, 250, 110, 0, .55, .3))


twin = lambda draw: lambda: [draw()[2], put(420, 0, draw()[2], flip=True)]            # a row that blocks two lanes must not show the same patch twice
LAYERS = {"far": far, "hills": hills, "grass": grass, "reeds": reeds, "marsh": lambda: (420, 52, twin(marsh)()), "sand": lambda: (420, 52, twin(sand)()), "stream": stream, "line": chalk}

def seam(name):
    """How far the two ends of a tile are apart, measured by the step between any two neighbouring columns: 1 is like everywhere else."""
    image = Image.open(ROOT / "desktop" / "art" / "race" / f"{name}.webp").convert("RGBA")
    flat = Image.alpha_composite(Image.new("RGBA", image.size, MIST), image).convert("RGB")
    steps = ImageChops.difference(flat, ImageChops.offset(flat, 1, 0))                          # its first column is the seam
    return sum(ImageStat.Stat(steps.crop((0, 0, 1, steps.height))).mean) / sum(ImageStat.Stat(steps).mean)


if __name__ == "__main__":
    wanted = sys.argv[1:] or list(LAYERS)
    paint({f"race/{name}": LAYERS[name] for name in wanted}, None, 2, 2)
    for name in {"far", "hills", "grass", "reeds"} & set(wanted):
        assert seam(name) < 2, f"{name} no longer runs on into itself: {seam(name):.1f}"
