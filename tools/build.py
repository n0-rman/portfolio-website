#!/usr/bin/env python3
"""Paints Build a Ger in the manner of the wallpaper (tools/paint.py): desktop/art/build/*.webp.

    python tools/build.py               all of it
    python tools/build.py medal tiles   only these

The ger is one round thing that is put together from many pictures, so every part is painted where it stands, on the same sheet, and then
cut out. `parts` packs them into one picture and writes down in desktop/games/build/parts.js where each lies there and on the sheet.
"""
import math, sys

from camp import BLUE, HAIR, person
from ger import hammers, horns
from paint import (BROWN, CREAM, DEEP, FLAME, OCHRE, PINE, ROOT, RUST, SKY, SLATE, Chrome, Image,
                   clear, curve, defs, fade, grain, ink, inside, mound, paint, parts, peak, put, sheet, shape, spiral, tuft)
from race_things import FIELD, disc

WIDE, HIGH, X, Y = 640, 450, 320, 336                       # the sheet, and the middle of the floor on it
SIDE, FLAT, WALL, HUB, TOP = 222, .4, 104, 46, 206          # radius of the ring, how flat one sees it, height of the wall, radius and height of the crown
DOOR = 9                                                    # half of the door, in degrees; the eleven parts of the wall share the rest
STEP = (360 - 2 * DOOR) / 11
FAR = range(4, 9)                                           # the parts whose inner side one sees
SEAM, SHADE = "#5a4a3c", "#b7a98c"


def at(angle, far=SIDE, high=0.0):
    """A place in the ger: degrees clockwise from the door as seen from the crown, distance from the middle, height."""
    a = math.radians(angle)
    return X - far * math.sin(a), Y + far * FLAT * math.cos(a) - high


def line(a, b):
    return f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}"


def edge(n):
    """Where part n begins."""
    return DOOR + (n - 1) * STEP if n else -DOOR


def bow(a, b, far=SIDE, high=0.0):
    many = max(2, round(abs(b - a) / 9))
    return [at(a + (b - a) * i / many, far, high) for i in range(many + 1)]


def face(a, b, low=0.0, high=WALL, below=SIDE, above=SIDE):
    """A piece of the wall or the roof between two directions."""
    return parts(bow(a, b, below, low), [at(b, below, low), at(b, above, high)], bow(b, a, above, high), [at(a, above, high), at(a, below, low)])


# ---------- the frame ----------
def floor():
    d = curve([at(a, SIDE + 10) for a in range(0, 360, 20)], True)
    planks = "".join(f"M{X - 260} {y}H{X + 260}" for y in range(Y - 90, Y + 100, 13))
    return (f'<path d="{curve([at(a, SIDE + 26) for a in range(0, 360, 20)], True)}" fill="{fade("#4a5424", 0, Y + 100, 0, Y - 120, .9, .5)}" opacity=".7"/>' + shape(d, "#c98a4a", BROWN, fade("#8a4f26", X, Y - 100, X, Y + 60, .8), wide=4)
            + inside(d, ink(planks, "#8a4f26", 1.8)))


def wall(n):
    """Khana: laths that cross, and their heads above the rim."""
    a, b, far = edge(n), edge(n) + STEP, n in FAR
    step, lines = STEP / 5, ["", ""]
    for i in range(-3, 6):
        for way in (0, 1):
            low, high = a + (i + (0 if way else 3)) * step, a + (i + (3 if way else 0)) * step
            lines[way] += curve([at(low + (high - low) * t / 4, SIDE, -2 + (WALL + 8) * t / 4) for t in range(5)])
    tone, dark = ("#b9552a", "#4c1a0e") if far else (FLAME, BROWN)
    laths = "".join(ink(d, dark, 6) + ink(d, tone, 3.4) for d in (lines if far else lines[::-1]))
    nails = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.7" fill="{dark}"/>' for x, y in (at(a + (i + .5 * (row % 2)) * step, SIDE, -2 + (WALL + 8) * row / 6) for i in range(6) for row in range(1, 6)))
    return inside(face(a, b, -6, WALL + 9), laths, nails)


def pole(n):
    """Uni: five for every part, four over the door."""
    a, wide, many = (edge(n), STEP, 5) if n else (-DOOR, 2 * DOOR, 4)
    out = ""
    for i in range(many):
        turn = a + wide * (i + .5) / many
        (x1, y1), (x2, y2) = at(turn, SIDE + 3, WALL + 1), at(turn, HUB - 2, TOP - 3)
        mx, my = x1 + (x2 - x1) * .72, y1 + (y2 - y1) * .72
        out += ink(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}", BROWN, 6.4) + ink(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}", FLAME, 3.4) + ink(f"M{mx:.1f} {my:.1f}L{x2:.1f} {y2:.1f}", "#3f8d74", 3.4)
    return out


def posts():
    out = ""
    for x in (-27, 27):
        d = f"M{X + x} {Y + 4}V{Y - TOP + 6}"
        out += ink(d, BROWN, 13) + ink(d, "#d8622b", 8) + ink(f"M{X + x} {Y - 22}V{Y - 34}M{X + x} {Y - 92}V{Y - 104}M{X + x} {Y - 160}V{Y - 172}", "#f0bf55", 8) + ink(f"M{X + x} {Y - 60}V{Y - 72}M{X + x} {Y - 128}V{Y - 140}", "#3f8d74", 8) + ink(f"M{X + x - 9} {Y + 5}H{X + x + 9}", BROWN, 7)
    return out


def crown():
    """Toono: two rings, spokes and a hub."""
    ring = lambda r, h: curve([at(a, r, h) for a in range(0, 360, 24)], True)
    spokes = "".join(line(at(a, HUB - 4, TOP), at(a + 180, HUB - 4, TOP)) for a in range(0, 180, 45))
    return (ink(ring(HUB, TOP - 6), BROWN, 13) + ink(ring(HUB, TOP - 6), "#b23c1f", 8) + ink(ring(HUB, TOP), BROWN, 11) + ink(ring(HUB, TOP), "#e8b13c", 6.4) + ink(spokes, BROWN, 6.4) + ink(spokes, "#d8622b", 3)
            + shape(ring(19, TOP + 2), "#e8b13c", BROWN, wide=3) + shape(ring(8, TOP + 3), "#3f8d74", BROWN, wide=2.4))


def door():
    x1, x2 = at(DOOR)[0], at(-DOOR)[0]
    foot = at(0)[1] + 3
    d = f"M{x1} {foot}V{foot - 112}H{x2}V{foot}Z"
    leaf = f"M{x1 + 10} {foot - 5}V{foot - 100}H{X - 1.5}V{foot - 5}ZM{x2 - 10} {foot - 5}V{foot - 100}H{X + 1.5}V{foot - 5}Z"
    return (shape(d, "#d8622b", BROWN, fade("#8a2f16", x2, foot, x1, foot - 70, .8), wide=4.6) + shape(leaf, "#2f7fae", "#143b5c", fade("#174a70", X, foot, X, foot - 80, .8), wide=2.8)
            + "".join(horns(X + way * 14, foot - 62, 14, "#f6d079", 2.6) + ink(curve(spiral(X + way * 14, foot - 28, 8, 1.3, 0 if way < 0 else math.pi, way)), "#f6d079", 2.4) for way in (-1, 1))
            + hammers(x1 + 8, foot - 109, x2 - x1 - 14, 5, "#f6d079", 1.6) + ink(f"M{X + 5} {foot - 48}v7", CREAM, 3))


def rope(spans, high, wide=6, tone="#e6c98a", far=SIDE + 1):
    out = ""
    for a, b in spans:
        d = curve(bow(a, b, far, high))
        out += ink(d, HAIR, wide) + ink(d, tone, wide - 2.8) + ink(d, "#8a5a2a", wide - 2.8, 'stroke-dasharray="1.6 6"')
    return out


FRONT_SPANS = ((DOOR, 95), (-95, -DOOR))


# ---------- the covers ----------
def felt(n):
    a, b, far = edge(n), edge(n) + STEP, n in FAR
    d = face(a, b, -4, WALL - 2, SIDE + 3, SIDE + 3)
    mid = at((a + b) / 2, SIDE, 50)
    if far:
        return f'<path d="{d}" fill="#b9aa8a"/>' + grain(d, fade("#7d6c50", 0, mid[1] + 60, 0, mid[1] - 40, .8))
    tufts = "".join("M{:.1f} {:.1f}l3 2.500".format(*at(a + STEP * (i + .5 * (j % 2) + .25) / 4, SIDE + 3, 18 + j * 21)) for i in range(4) for j in range(4))
    return (f'<path d="{d}" fill="#efe4c8"/>' + grain(d, fade("#a8977a", 0, Y + 100, 0, Y + 25, .7)) + grain(d, fade("#a8977a", X + SIDE, 0, X + 60, 0, .85)) + inside(d, ink(tufts, "#b39f7c", 2))
            + ink(curve(bow(a, b, SIDE + 3, -4)), SEAM, 4) + ink(curve(bow(a, b, SIDE + 3, WALL - 2)), SEAM, 3))


def seam(n):
    """Where two pieces of felt meet: a line and its stitches."""
    a = edge(n)
    (x1, y1), (_, y2) = at(a, SIDE + 3, -4), at(a, SIDE + 3, WALL - 2)
    tone = "#5d4d38" if 90 < a < 270 else SEAM
    return ink(f"M{x1:.1f} {y1:.1f}V{y2:.1f}", tone, 3.4) + ink("".join(f"M{x1 - 5:.1f} {y2 + 10 + 16 * i:.1f}h10" for i in range(6)), tone, 2)


def roof_shape(low=WALL - 5, far=SIDE + 12):
    left, right = at(90, far, low), at(-90, far, low)
    a, b = at(90, HUB - 3, TOP + 4), at(-90, HUB - 3, TOP + 4)
    back = [at(t, HUB - 3, TOP + 4) for t in range(90, 271, 30)]
    slope = lambda p, q: [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 7), q]
    return parts(slope(left, a), back, slope(b, right), bow(-90, 90, far, low))


def folds(tone, wide=2):
    return "".join(ink(curve([at(a, HUB, TOP + 2), at(a, 140, 158), at(a, SIDE + 12, WALL - 5)]), tone, wide, 'opacity=".7"') for a in (-75, -50, -26, 26, 50, 75))


def roof():
    d = roof_shape()
    return shape(d, "#e6d8b8", SEAM, fade("#a8977a", X + SIDE, 0, X, 0, .8), fade("#a8977a", 0, Y + 20, 0, Y - 60, .7), wide=4) + inside(d, folds("#8d7a5a", 2.6), ink(curve(bow(-90, 90, SIDE + 2, WALL + 4)), "#8d7a5a", 2, 'stroke-dasharray="7 7"'))


def canvas():
    """The white cover: over the roof, and round the walls up to the door."""
    dark, out = "#4f5a60", ""
    for a, b in ((DOOR + .5, 97), (-97, -DOOR - .5)):
        d = face(a, b, -6, WALL - 12, SIDE + 6, SIDE + 6)
        out += shape(d, "#fbf7ea", dark, fade("#a9b4b2", X + SIDE, 0, X + 80, 0, .85), fade("#c3c8bc", 0, Y + 100, 0, Y + 40, .8), wide=4) + inside(d, "".join(ink(line(at(t, SIDE + 6, -6), at(t, SIDE + 6, WALL)), "#9aa5a2", 1.8, 'opacity=".7"') for t in range(int(a) + 14, int(b), 17)))
    d = roof_shape()
    return out + shape(d, "#fffdf4", dark, fade("#a9b4b2", X + SIDE, 0, X + 30, 0, .9), fade("#c9cfc6", 0, Y + 12, 0, Y - 50, .7), wide=4) + inside(d, folds("#9aa5a2"))


def ropes():
    return rope(FRONT_SPANS, 66, 5.6, "#e6d3a0", SIDE + 8) + rope(FRONT_SPANS, 34, 5.6, "#e6d3a0", SIDE + 8)


def flap():
    """Urkh: a blue square with a sign on it, and the stovepipe beside."""
    y = Y - TOP
    d = parts([(X - 74, y + 6), (X, y - 26), (X + 74, y + 6)], [(X + 74, y + 6), (X + 38, y + 34), (X, y + 62)], [(X, y + 62), (X - 38, y + 34), (X - 74, y + 6)])
    pipe = f"M{X + 22} {y - 8}V{y - 50}"
    return (ink(pipe, HAIR, 15) + ink(pipe, SLATE, 9) + ink(f"M{X + 14} {y - 50}H{X + 30}", HAIR, 6) + shape(d, "#2f7fae", "#143b5c", fade("#174a70", X + 60, y + 30, X - 30, y, .9), wide=4) + inside(d, ink(d, CREAM, 11), ink(d, "#2f7fae", 8.4)) + horns(X, y + 16, 26, CREAM, 3.6))


# ---------- the ornament over the eave: seven places on the front, from one side of the ger to the other ----------
EAVE = (10.5, 32, 55, 90)                                   # where they end, in degrees to both sides of the door; at the sides one sees them from the edge
rim = lambda half: math.copysign(EAVE[int(abs(half))], half)


def wave(x, y, size, colour, wide):
    return ink(curve(spiral(x - size * .5, y, size * .52, 1.3, 0, 1)), colour, wide) + ink(curve(spiral(x + size * .5, y, size * .52, 1.3, math.pi, 1)), colour, wide)


def motif(kind, x, y, size, wide=2.6):
    if kind == "hammer":
        return hammers(x - size * 1.05, y - size * .5, size * 2.300, size, CREAM, wide)
    return horns(x, y + size * .1, size * 1.05, "#f6d079", wide) if kind == "horns" else wave(x, y, size, "#f3b08a", wide)


GROUND = {"hammer": ("#2f6f9e", "#143b5c"), "horns": ("#a8321f", "#48120c"), "wave": ("#2f7f68", "#12332e")}


def trim(kind, n):
    """Place n of the ornament, -3 to 3 from left to right."""
    a, b = -rim(n - .5), -rim(n + .5)
    turn = math.degrees(math.asin((math.sin(math.radians(rim(n - .5))) + math.sin(math.radians(rim(n + .5)))) / 2))
    fill, line = GROUND[kind]
    d = face(a, b, WALL - 4, WALL + 13, SIDE + 13, SIDE - 18)
    x, y = at(-turn, SIDE - 2, WALL + 4.500)
    thin = max(.42, math.cos(math.radians(turn)))
    lean = -math.degrees(math.atan(FLAT * math.tan(math.radians(turn)))) * .8
    return shape(d, fill, line, wide=3) + inside(d, f'<g transform="translate({x:.1f} {y:.1f}) rotate({lean:.1f}) scale({thin:.2f} 1)">{motif(kind, 0, 0, 11)}</g>')


# ---------- ribbons ----------
TONES = {"red": ("#d2402a", "#4c0f0a"), "blue": ("#3f8fc4", "#12344f"), "gold": ("#f2bd3f", "#5e3a08")}


def ribbon(tone, x=20, y=16):
    """Three ribbons that one can tell without their colour: a bow, two long ends, a round knot with a tassel."""
    fill, line = TONES[tone]
    if tone == "red":
        loops = parts([(x, y), (x - 9, y - 9), (x - 15, y - 1)], [(x - 15, y - 1), (x - 11, y + 7), (x, y)]) + parts([(x, y), (x + 9, y - 9), (x + 15, y - 1)], [(x + 15, y - 1), (x + 11, y + 7), (x, y)])
        return shape(loops, fill, line, wide=2.8) + shape(curve([(x - 4, y - 4), (x + 4, y - 4), (x + 4, y + 4), (x - 4, y + 4)], True), fill, line, wide=2.4)
    if tone == "blue":
        tails = parts([(x - 2, y), (x - 9, y + 14), (x - 8, y + 30)], [(x - 8, y + 30), (x - 1, y + 25)], [(x - 1, y + 25), (x, y + 2)]) + parts([(x + 2, y), (x + 9, y + 12), (x + 9, y + 25)], [(x + 9, y + 25), (x + 2, y + 21)], [(x + 2, y + 21), (x, y + 2)])
        return shape(tails, fill, line, wide=2.8) + shape(f"M{x - 6} {y - 5}H{x + 6}V{y + 4}H{x - 6}Z", fill, line, wide=2.6)
    tassel = "".join(f"M{x + i} {y + 8}L{x + i * 1.5} {y + 22}" for i in (-4, 0, 4))
    return ink(tassel, line, 5) + ink(tassel, fill, 2.4) + shape(curve([(x + 9 * math.cos(t * math.tau / 10), y + 9 * math.sin(t * math.tau / 10)) for t in range(10)], True), fill, line, wide=2.8) + ink(f"M{x - 4} {y - 3}L{x + 4} {y + 3}", line, 2)


SPRITES = {
    "floor": floor, "posts": posts, "crown": crown, "door": door, "roof": roof, "canvas": canvas, "ropes": ropes, "flap": flap,
    "girth-far": lambda: rope(((95, 265),), WALL - 14, 6.4, "#f0d9a0", SIDE - 1), "girth": lambda: rope(FRONT_SPANS, WALL - 14, 6.4, "#f0d9a0"),
    **{f"walls-{n}": lambda n=n: wall(n) for n in range(1, 12)}, **{f"felt-{n}": lambda n=n: felt(n) for n in range(1, 12)}, **{f"seam-{n}": lambda n=n: seam(n) for n in range(2, 12)},
    **{f"poles-{n}": lambda n=n: pole(n) for n in range(12)}, **{f"{kind}-{n}": lambda kind=kind, n=n: trim(kind, n) for kind in GROUND for n in range(-3, 4)}, **{tone: lambda tone=tone: ribbon(tone, X, Y) for tone in TONES},
}


def pack():
    chrome, cut, spots = clear(Chrome()), {}, {}
    try:
        for name, draw in SPRITES.items():
            whole = sheet(chrome, WIDE, HIGH, draw(), 2, 2)
            defs.clear()
            left, top, right, low = whole.getbbox()
            left, top = left // 2 * 2, top // 2 * 2
            cut[name] = whole.crop((left, top, right, low)), left // 2, top // 2
    finally:
        chrome.close()
    x = y = row = 0
    for name in sorted(cut, key=lambda n: -cut[n][0].height):
        image, left, top = cut[name]
        if x + image.width > 1900:
            x, y, row = 0, y + row + 4, 0
        spots[name] = [x, y, image.width, image.height, left - X, top - Y]
        x, row = x + image.width + 4, max(row, image.height)
    whole = Image.new("RGBA", (1900, y + row))
    for name, (x, y, *_) in spots.items():
        whole.paste(cut[name][0], (x, y))
    target = ROOT / "desktop" / "art" / "build" / "parts.webp"
    whole.save(target, quality=78, method=6)
    lines = ",\n".join(f"  '{name}': {spots[name]}" for name in SPRITES)
    geometry = f"export const GER = {{side: {SIDE}, flat: {FLAT}, wall: {WALL}, hub: {HUB}, top: {TOP}, door: {DOOR}, step: {STEP:.4f}, eave: {list(EAVE)}}};"
    (ROOT / "desktop" / "games" / "build" / "parts.js").write_text(f"/* Written by tools/build.py. The ger in units, and for each part of it: x, y, width and height in parts.webp, 2 pixels a unit, and where its\n   upper left corner is, in units from the middle of the floor. */\n{geometry}\nexport const PARTS = {{\n{lines},\n}};\n")
    print(whole.size, target.stat().st_size // 1024, "KB")


# ---------- what lies ready ----------
def flat_wall(x, y, w, h, step=11):
    lines = "".join(f"M{x + i * step} {y + h}l{h * .5} {-h}M{x + i * step} {y}l{h * .5} {h}" for i in range(-4, int(w / step) + 2))
    return inside(f"M{x} {y - 3}h{w}v{h + 6}h{-w}z", ink(lines, BROWN, 5.4), ink(lines, FLAME, 2.8))


def tiles():
    """44 x 60 each, side by side without a seam: wall, poles, felt, the three patterns; then what ends a wall: the post at the door, the ribbons."""
    full = "M-4 {}H48V{}H-4Z"
    band = lambda kind: shape(full.format(14, 46), *GROUND[kind], wide=4) + motif(kind, 22, 30, 15 if kind != "hammer" else 13, 3.4)
    poles = "".join(ink(f"M-6 {y}H50", BROWN, 7) + ink(f"M-6 {y}H50", tone, 4) for y, tone in ((12, FLAME), (21, "#d8622b"), (30, FLAME), (39, "#d8622b"), (48, FLAME))) + ink("M22 6V54", HAIR, 6) + ink("M22 6V54", "#e6d3a0", 3)
    d = full.format(8, 52)
    felt_ = shape(d, "#efe4c8", SEAM, fade("#a8977a", 0, 56, 0, 20, .8), wide=4) + ink("M8 20l4 3M30 20l4 3M19 31l4 3M8 42l4 3M30 42l4 3", "#b39f7c", 2.4)
    return [flat_wall(-6, 8, 56, 44), poles, felt_, band("hammer"), band("horns"), band("wave"), ink("M22 4V56", BROWN, 13) + ink("M22 4V56", "#2f7fae", 8), *(put(-3, -8, ribbon(tone, 20, 18 if tone == "blue" else 24), 1.25) for tone in TONES)]


def kinds():
    """72 x 60 each, in the order in which they are built."""
    mini = lambda what, x, y, size: f'<g transform="translate({x} {y}) scale({size})"><g transform="translate({-X} {-Y})">{what}</g></g>'
    coil = lambda tone: "".join(ink(curve([(36 + (22 - i * 6) * math.cos(t * math.tau / 14), 30 + (17 - i * 4.500) * math.sin(t * math.tau / 14)) for t in range(14)], True), HAIR, 7) + ink(curve([(36 + (22 - i * 6) * math.cos(t * math.tau / 14), 30 + (17 - i * 4.500) * math.sin(t * math.tau / 14)) for t in range(14)], True), tone, 4) for i in range(3))
    bundle = "".join(ink(f"M10 {48 - i * 6}L60 {30 - i * 6}", BROWN, 6.4) + ink(f"M10 {48 - i * 6}L60 {30 - i * 6}", FLAME, 3.6) + ink(f"M48 {34.300 - i * 6}L60 {30 - i * 6}", "#3f8d74", 3.6) for i in range(4)) + ink("M30 48L26 18", "#e6d3a0", 4)
    roll = shape(parts([(16, 14), (56, 14)], [(56, 14), (66, 30), (56, 46)], [(56, 46), (16, 46)], [(16, 46), (7, 30), (16, 14)]), "#efe4c8", SEAM, fade("#a8977a", 0, 50, 0, 22, .8), wide=4) + ink(curve(spiral(17, 30, 14, 2, 0, 1)), SEAM, 2.6) + ink("M34 15V45M48 15V45", "#8a5a2a", 3)
    folded = "".join(shape(f"M{12 + i} {46 - i * 9}h{48 - 2 * i}v-9h{-48 + 2 * i}z", "#fffdf4", "#4f5a60", fade("#a9b4b2", 60, 0, 24, 0, .8), wide=3.4) for i in range(4))
    strip = shape("M5 19H67V42H5Z", *GROUND["horns"], wide=3.6) + horns(36, 31, 13, "#f6d079", 3) + ink(curve(spiral(16, 31, 7, 1.200, 0, 1)), "#f6d079", 2.6) + ink(curve(spiral(56, 31, 7, 1.200, math.pi, -1)), "#f6d079", 2.6)
    return [mini(door(), 36, 9, .44), flat_wall(10, 12, 52, 36, 10), coil("#f0d9a0"), mini(crown(), 36, 142, .54), bundle, roll, mini(roof(), 36, 53, .145), folded, coil("#b98a4a"), mini(flap(), 36, 122, .44), strip]


def hold():
    """He who helps, and what he has ready: a sheet for every kind."""
    return [put(80, 140, person(BLUE, ((-16, -49), (-42, -50)), lean=-4, nod=4, elbow=-1, over=put(-62, -98, what, .86))) for what in kinds()]


def built():
    """The whole ger."""
    return "".join((floor(), canvas(), ropes(), *(trim(kind, n) for kind, n in zip(("horns", "hammer", "hammer", "horns", "hammer", "hammer", "horns"), range(-3, 4))), door(), flap()))


def medal():
    """0: the ger stands. 1: the same in fewest moves, with a khadag under it."""
    scene = lambda sky_: (grain(FIELD, fade(sky_, 0, 20, 0, 120, .9)) + inside(FIELD, peak(56, 124, 74, 76, "violet", 7, .3), peak(150, 124, 82, 62, "gold", 4), mound([(0, 126), (60, 116), (130, 118), (200, 128)], 200, 5, wide=3),
             f'<g transform="translate(100 146) scale(.27)"><g transform="translate({-X} {-Y})">{built()}</g></g>', *(tuft(x, y, 12, x) for x, y in ((48, 168), (92, 176), (150, 170)))))
    scarf = shape(parts([(6, 158), (50, 170), (100, 166)], [(100, 166), (150, 170), (194, 158)], [(194, 158), (186, 174), (194, 188)], [(194, 188), (150, 194), (100, 186)], [(100, 186), (50, 194), (6, 188)], [(6, 188), (14, 174), (6, 158)]), SKY, "#143b5c", fade("#174a70", 0, 196, 0, 166, .8), wide=4) + horns(100, 177, 14, CREAM, 2.6)
    return [disc("#5c9aa6", (CREAM, SKY), "#8dbcbb", PINE) + scene(DEEP), disc(RUST, (OCHRE, CREAM), "#f6c26a", BROWN) + scene(FLAME) + scarf]


LAYERS = {"tiles": lambda: (44, 60, tiles()), "kinds": lambda: (72, 60, kinds()), "hold": lambda: (120, 150, hold()), "medal": lambda: (200, 200, medal())}

if __name__ == "__main__":
    (ROOT / "desktop" / "art" / "build").mkdir(exist_ok=True)
    chosen = sys.argv[1:] or ["parts", *LAYERS]
    if "parts" in chosen:
        pack()
    if names := [f"build/{name}" for name in chosen if name != "parts"]:
        paint({f"build/{name}": layer for name, layer in LAYERS.items()}, names, 2, 2)
