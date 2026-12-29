#!/usr/bin/env python3
"""Paints the wallpaper: every layer is drawn here as vector shapes and set into desktop/art/*.webp by a headless Chrome.

    python tools/paint.py            all layers
    python tools/paint.py land sun   only these

The look is a hand-pulled Mongolian print: flat colour, an ink line in a darker shade of the same hue, and shade that is sprayed
on as grain. Curves go through points, so a shape is moved by moving its points.
"""
import math, random, sys
from base64 import b64decode
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tests.browser import Chrome                            # noqa: E402

PAPER, CREAM, OCHRE, FLAME, RUST, BROWN = "#f3e8d0", "#fbf4e2", "#e9a13a", "#d8701f", "#a5431a", "#56230f"
OLIVE, LEAF, PINE = "#8c9443", "#54793c", "#22422e"
TEAL, DEEP, SKY = "#6ba3a6", "#235a66", "#2f7fb5"
SLATE = "#5c6468"

rng = random.Random(4)
defs, count = [], 0


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def curve(points, closed=False, start="M"):
    """A smooth line through the points (Catmull-Rom as Bezier curves)."""
    n = len(points)
    at = (lambda i: points[i % n]) if closed else (lambda i: points[min(max(i, 0), n - 1)])
    d = f"{start}{f(points[0][0])} {f(points[0][1])}"
    for i in range(n if closed else n - 1):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = at(i - 1), at(i), at(i + 1), at(i + 2)
        d += "C" + " ".join(map(f, (bx + (cx - ax) / 6, by + (cy - ay) / 6, cx - (dx - bx) / 6, cy - (dy - by) / 6, cx, cy)))
    return d + ("Z" if closed else "")


def parts(*lines):
    """One outline made of smooth pieces that meet in corners."""
    return curve(lines[0]) + "".join(curve(line, start="L") for line in lines[1:]) + "Z"


def fade(colour, x1, y1, x2, y2, strong=.9, weak=0.0):
    """A colour that is dense at the first point and gone at the second."""
    global count
    count += 1
    defs.append(f'<linearGradient id="f{count}" gradientUnits="userSpaceOnUse" x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}">'
                f'<stop stop-color="{colour}" stop-opacity="{strong}"/><stop offset="1" stop-color="{colour}" stop-opacity="{weak}"/></linearGradient>')
    return f"url(#f{count})"


def spot(colour, x, y, r, strong=.9):
    global count
    count += 1
    defs.append(f'<radialGradient id="f{count}" gradientUnits="userSpaceOnUse" cx="{f(x)}" cy="{f(y)}" r="{f(r)}">'
                f'<stop stop-color="{colour}" stop-opacity="{strong}"/><stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient>')
    return f"url(#f{count})"


def grain(d, paint):
    return f'<path d="{d}" fill="{paint}" filter="url(#grain)"/>'


def ink(d, colour, wide=4, extra=""):
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{wide}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def shape(d, fill, line, *shades, wide=4):
    """Flat colour, sprayed shade, ink line."""
    return f'<path d="{d}" fill="{fill}"/>' + "".join(grain(d, s) for s in shades) + (ink(d, line, wide) if line else "")


def inside(d, *what):
    global count
    count += 1
    defs.append(f'<clipPath id="c{count}"><path d="{d}"/></clipPath>')
    return f'<g clip-path="url(#c{count})">{"".join(what)}</g>'


def put(x, y, what, scale=1.0, turn=0, flip=False):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({turn}) scale({-scale if flip else scale} {scale})">{what}</g>'


def spiral(x, y, r, turns=1.4, start=0.0, way=1):
    """The ram's horn of Mongolian ornament, from the outside in."""
    steps = int(turns * 10)
    return [(x + r * (1 - .86 * i / steps) * math.cos(start + way * i / 10 * math.tau),
             y + r * (1 - .86 * i / steps) * math.sin(start + way * i / 10 * math.tau)) for i in range(steps + 1)]


def picture(width, height, body, fine=1):
    """The whole sheet. Two filters make it look made by hand: lines tremble a little, and shade breaks up into grain."""
    page = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><defs>
      <filter id="grain" x="-2%" y="-2%" width="104%" height="104%" color-interpolation-filters="sRGB">
        <feTurbulence type="fractalNoise" baseFrequency="{.62 * fine:g}" numOctaves="3" seed="8"/>
        <feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1.9 0 0 0 -.45" result="noise"/>
        <feComposite in="SourceAlpha" in2="noise" operator="arithmetic" k2="2.6" k3="2.2" k4="-2.05" result="dots"/>
        <feComponentTransfer in="SourceGraphic" result="solid"><feFuncA type="linear" slope="60"/></feComponentTransfer>
        <feComposite in="solid" in2="dots" operator="in"/></filter>
      <filter id="hand" filterUnits="userSpaceOnUse" x="0" y="0" width="{width}" height="{height}" color-interpolation-filters="sRGB">
        <feTurbulence type="fractalNoise" baseFrequency=".011" numOctaves="2" seed="3" result="slow"/>
        <feDisplacementMap in="SourceGraphic" in2="slow" scale="10" xChannelSelector="R" yChannelSelector="G" result="moved"/>
        <feTurbulence type="fractalNoise" baseFrequency="{.28 * fine:g}" numOctaves="2" seed="5" result="quick"/>
        <feDisplacementMap in="moved" in2="quick" scale="{2.6 / fine:g}" xChannelSelector="G" yChannelSelector="R"/></filter>
      {"".join(defs)}</defs><g{'' if 'id="plain"' in body else ' filter="url(#hand)"'}>{body}</g></svg>"""
    return page


# ---------- sky ----------
def flames():
    """Two rings of flames; they turn slowly behind the face."""
    out, mid = [], 300
    for ring, (many, far, wide, fill, line) in enumerate([(14, 262, 34, FLAME, BROWN), (14, 218, 40, OCHRE, RUST)]):
        for i in range(many):
            turn = (i + ring / 2) * 360 / many
            long = far * rng.uniform(.93, 1.05)
            side = 1 if i % 2 else -1
            flame = parts([(-wide, -96), (-wide * .72 + side * 10, -135), (-wide * .3 - side * 13, -long * .8), (side * 9, -long)],
                          [(side * 9, -long), (wide * .42 - side * 11, -long * .76), (wide * .8 + side * 8, -132), (wide, -96)])
            vein = curve([(0, -112), (side * 7, -long * .62), (-side * 3, -long * .82)])
            out.append(put(mid, mid, shape(flame, fill, line, fade(RUST if ring else BROWN, 0, -100, 0, -long * .85, .8), wide=4)
                           + ink(vein, line, 2.4), turn=turn))
    return 600, 600, "".join(out)


def sun():
    """A calm face in a ring."""
    out, mid = [], 300
    ring = curve([(mid + 122 * math.cos(a / 30 * math.tau), mid + 122 * math.sin(a / 30 * math.tau)) for a in range(30)], True)
    out.append(shape(ring, RUST, BROWN, spot(BROWN, mid, mid, 128, .8), wide=5))
    for i in range(24):
        out.append(put(mid, mid, shape(parts([(-13, -98), (-11, -112), (0, -118), (11, -112), (13, -98)], [(13, -98), (0, -94), (-13, -98)]),
                                       OCHRE if i % 2 else FLAME, BROWN, wide=2.6), turn=i * 15))
    face = curve([(300, 207), (346, 216), (381, 250), (393, 296), (383, 342), (350, 379), (302, 393), (252, 381), (217, 344), (207, 298),
                  (218, 251), (253, 217)], True)
    out.append(shape(face, "#f3bd5c", BROWN, spot(FLAME, 243, 334, 40, .95), spot(FLAME, 357, 334, 40, .95),
                     fade(OCHRE, 300, 205, 300, 290, .8), wide=4.5))
    out += [ink(curve(line), BROWN, w) for line, w in [
        ([(238, 272), (254, 260), (274, 262), (290, 276), (293, 300), (288, 325), (291, 335), (301, 338), (311, 334)], 4.4),    # brow runs into the nose
        ([(310, 276), (326, 262), (346, 260), (362, 272)], 4.4),
        ([(240, 296), (252, 287), (268, 287), (280, 297), (266, 303), (252, 303), (240, 296)], 3.4),
        ([(320, 297), (332, 287), (348, 287), (360, 296), (348, 303), (334, 303), (320, 297)], 3.4),
        ([(277, 359), (290, 352), (300, 356), (310, 352), (324, 359)], 3.6), ([(277, 359), (300, 370), (324, 359)], 3.6)]]
    out += [f'<circle cx="{x}" cy="295" r="6" fill="{BROWN}"/>' for x in (261, 339)]
    out += [shape(curve([(x, y - 9), (x + 6, y), (x, y + 8), (x - 6, y)], True), RUST, None) for x, y in ((300, 232), (287, 242), (313, 242))]
    return 600, 600, "".join(out)


def moon():
    """A sleeping crescent; its back is wrapped in a cloud scroll."""
    ivory, line = "#f1e6c6", "#33507a"
    back = [(318, 70), (246, 74), (178, 108), (130, 168), (112, 244), (126, 320), (172, 386), (240, 426), (316, 432)]
    front = [(316, 432), (276, 404), (252, 372), (247, 346), (262, 336), (254, 322), (268, 312), (263, 300), (276, 289), (273, 274), (261, 246),
             (256, 210), (262, 160), (284, 110), (318, 70)]
    out = [shape(parts(back, front), ivory, line, fade("#7f9cc0", 110, 260, 215, 250, .95), fade("#c9b98c", 270, 420, 230, 330, .7), wide=5)]
    out += [ink(curve(p), line, w) for p, w in [
        ([(212, 246), (226, 256), (242, 254), (252, 244)], 4), ([(208, 218), (226, 206), (246, 210)], 3.6),
        ([(214, 251), (208, 260)], 2.6), ([(224, 256), (220, 267)], 2.6), ([(236, 256), (236, 267)], 2.6),
        ([(240, 322), (250, 323)], 3), (spiral(168, 206, 30, 1.5, 1.2), 3.6), (spiral(160, 306, 34, 1.5, -1.8, -1), 3.6),
        ([(182, 236), (176, 256), (182, 276)], 3.4), ([(206, 372), (232, 392), (262, 408)], 3), ([(196, 124), (226, 102), (262, 92)], 3)]]
    out.append(grain(curve([(226, 296), (240, 290), (246, 302), (232, 310)], True), spot("#d98a5c", 235, 300, 24, .9)))
    for i in range(11):                                     # drops of light on the dark side
        a = math.radians(118 + i * 12.4)
        x, y, size = 256 + 196 * math.cos(a), 250 + 196 * math.sin(a) * 1.02, 7 if i % 2 else 11
        out.append(put(x, y, f'<path d="M0 {-size * 1.7}Q{size} 0 0 {size}Q{-size} 0 0 {-size * 1.7}Z" fill="{ivory}"/>', turn=math.degrees(a) + 90))
    return 500, 500, "".join(out)


def stars():
    """A clear night: a loose scatter, some with rays, and the Seven Gods (the Big Dipper)."""
    r, out = random.Random(12), []
    w, h = 1600, 760
    def star(x, y, size, points=4):
        d = "M" + "L".join(f"{f(x + size * (1 if k % 2 == 0 else .3) * math.sin(k * math.pi / points + .2))} {f(y - size * (1 if k % 2 == 0 else .3) * math.cos(k * math.pi / points + .2))}" for k in range(points * 2)) + "Z"
        return f'<path d="{d}" fill="{r.choice(["#fdf3d3", "#fdf3d3", "#cfe0f2", "#f7d08a"])}"/>'
    for _ in range(230):
        x, y = r.uniform(0, w), h * r.random() ** 1.35
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r.uniform(.9, 2.3))}" fill="#eef0e2" opacity="{f(r.uniform(.45, 1))}"/>')
    for _ in range(26):
        x, y, size, points = r.uniform(20, w - 20), h * r.random() ** 1.2 * .9 + 14, r.uniform(6, 12), r.choice((4, 4, 6))
        if not (270 < x < 640 and y < 440):                 # the moon stands here
            out.append(star(x, y, size, points))
    seven = [(690, 96), (752, 78), (804, 102), (860, 122), (878, 176), (960, 188), (966, 130)]
    out.append(ink("M" + "L".join(f"{x} {y}" for x, y in [*seven, seven[3]]), "#8fa9cf", 1.6, 'stroke-dasharray="1 6"'))
    out += [star(x, y, 13, 6) for x, y in seven]
    return w, h, "".join(out)


def cloud(width, rows, seed, lean=0.0):
    """Scroll cloud: curls that lie on each other like scales, over a long blown tail. `rows`: how many curls, from the top row down."""
    r, out = random.Random(seed), []
    paint, line, blue = "#fbf5e6", "#3f7f89", "#7fb3b5"
    floor, mid, high = 60 + 50 * len(rows), width * (.5 + lean), 50
    for row, many in enumerate(rows):
        y, gap = floor - high * (len(rows) - 1 - row) - 22, 54
        shift = (len(rows) - 1 - row) * 34 * (1 if lean < 0 else -1)
        out.append(shape(curve([(mid + shift + (many * gap * .46) * math.cos(a / 10 * math.tau), y + 24 + 30 * math.sin(a / 10 * math.tau)) for a in range(10)], True), paint, None))
        for i in sorted(range(many), key=lambda i: -abs(i - (many - 1) / 2)):
            t = i - (many - 1) / 2
            size, way = r.uniform(35, 43) * (1.08 - .09 * abs(t)), 1 if t + r.uniform(-.3, .3) > 0 else -1
            x, top = mid + shift + t * gap, y + 5 * t * t + r.uniform(-4, 4)
            ball = curve([(x + size * r.uniform(.94, 1.06) * math.cos(a / 8 * math.tau), top + size * .92 * math.sin(a / 8 * math.tau)) for a in range(8)], True)
            hook = [(x - way * size * .82, top + size * .42)] + spiral(x + way * size * .1, top - size * .02, size * .6, .95, math.pi if way > 0 else 0, way)
            out.append(shape(ball, paint, line, fade(blue, x, top + size, x, top - size * .3, .9), wide=3.4) + ink(curve(hook), line, 2.8))
    left, right = width * (.02 + max(0, lean) * .5), width * (.98 + min(0, lean) * .5)
    tail = parts([(left, floor + 34), (mid - width * .3, floor + 20), (mid - width * .16, floor + 2), (mid, floor + 16), (mid + width * .15, floor), (mid + width * .3, floor + 18), (right, floor + 22)],
                 [(right, floor + 22), (mid + width * .28, floor + 38), (mid + width * .1, floor + 34), (mid - width * .1, floor + 46), (mid - width * .28, floor + 36), (left, floor + 34)])
    out.append(shape(tail, paint, line, fade(blue, mid, floor + 46, mid, floor + 2, .8), wide=3.4))
    out += [ink(curve([(mid + a * width, floor + b) for a, b in p]), line, 2.4) for p in
            ([(-.36, 30), (-.18, 16), (-.02, 28), (.12, 16), (.2, 14)], [(.02, 34), (.16, 24), (.34, 26)], [(-.2, 32), (-.1, 36), (-.02, 38)])]
    return width, floor + 60, "".join(out)


# ---------- land ----------
W, H = 2400, 800


# one mountain: body, shade, light, ink
STONES = {
    "holy": ("#86adb6", "#2f6472", "#dbe6dc", DEEP), "violet": ("#6f6da6", "#383566", "#c3bfe0", "#262347"), "crimson": ("#c25a4b", "#7c2a2c", "#f0b59a", "#54191d"),
    "indigo": ("#48719c", "#22406b", "#b4cde0", "#17294a"), "gold": ("#dca54a", "#a5622a", "#f8e0a4", "#6a3712"), "bone": ("#d9d0b6", "#94907f", "#fbf4e2", "#55564f"),
}


def blade(a, b, wide, lean=0.0):
    """A stroke of the brush from a to b that starts thin, swells and runs out."""
    (ax, ay), (bx, by) = a, b
    long = math.hypot(bx - ax, by - ay) or 1
    nx, ny = -(by - ay) / long, (bx - ax) / long
    at = lambda t, side: (ax + (bx - ax) * t + nx * (side + lean * math.sin(math.pi * t)), ay + (by - ay) * t + ny * (side + lean * math.sin(math.pi * t)))
    return parts([a, at(.35, wide * .4), at(.68, wide * .5), b], [b, at(.68, -wide * .5), at(.35, -wide * .4), a])


def peak(x, y, w, h, stone, seed, snow=0.0):
    """A sharp peak on y: one side in the light, one in the shade, and streaks that fan out from the top like folds of cloth."""
    fill, dark, light, line = STONES[stone]
    r = random.Random(seed)
    tip = (x + w * r.uniform(-.07, .07), y - h)
    def side(way):
        steps = [(k + r.uniform(-.03, .03), r.uniform(.012, .03) * (1 if i % 2 else -1)) for i, k in enumerate((.12, .25, .38, .5, .62, .74, .86))]
        return [(tip[0] + (x + way * w * .5 - tip[0]) * (1 - k) + way * w * out * (1 - k * .5), y - h * k) for k, out in steps]
    left, right = [(x - w * .53, y), *side(-1), tip], [tip, *side(1)[::-1], (x + w * .53, y)]
    d = parts(left, right)
    spine = [tip, *((tip[0] + w * (.03 * (1 if i % 2 else -1) * (.4 + k) + .1 * k), y - h * (1 - k)) for i, k in enumerate((.12, .27, .42, .58, .76))), (x + w * .13, y + 4)]
    shade = parts(spine, [(x + w * .13, y + 4), (x + w * .6, y + 4)], [(x + w * .6, y + 4), *right[::-1]])
    folds = []
    for _ in range(int(w / 6)):                             # each fold lies on a ray from the top to the foot
        t = r.uniform(-1, 1)
        start = r.uniform(.08, .8)
        a, b = ((tip[0] + (x + t * w * .5 - tip[0]) * k, y - h * (1 - k)) for k in (start, min(1.02, start + r.uniform(.14, .34))))
        lit = t < .22 * start
        tone = r.choice((light, light, dark) if lit else (line, line, fill))
        folds.append(f'<path d="{blade(a, b, w * r.uniform(.012, .026) * (.5 + start), r.uniform(-3, 3))}" fill="{tone}" opacity="{f(r.uniform(.45, .85))}"/>')
    for i in range(int(h / 24)):                            # short ribs on both sides of the spine
        k = .06 + .8 * i / (h / 24)
        (sx, sy), reach = curve_at(spine, k), w * .5 * k
        folds.append(f'<path d="{blade((sx - 2, sy), (sx - reach * r.uniform(.3, .6), sy + h * .07 + reach * .5), 3 + 8 * k, -4)}" fill="{light}" opacity=".8"/>')
        folds.append(f'<path d="{blade((sx + 3, sy + 5), (sx + reach * r.uniform(.25, .5), sy + h * .08 + reach * .5), 3 + 6 * k, 4)}" fill="{line}" opacity=".55"/>')
    dust = "".join(f'<circle cx="{f(r.uniform(x - w * .5, x + w * .5))}" cy="{f(y - h * .4 * r.random() ** 1.5)}" r="{f(r.uniform(1.1, 2.4))}"/>' for _ in range(int(w * h / 500)))
    out = [shape(d, fill, None, fade(light, x - w * .35, y - h * .1, x, y - h * .5, .5)), inside(d, f'<path d="{shade}" fill="{dark}" opacity=".62"/>', grain(shade, fade(dark, x + w * .45, y, x + w * .05, y - h * .5, .95)), *folds, f'<g fill="{light}" opacity=".85">{dust}</g>')]
    if snow:
        low, teeth = y - h * (1 - snow), 11
        edge = [(x + w * (.42 - .84 * i / teeth), low + h * (.06 if i % 2 else -.055) * r.uniform(.5, 1.5)) for i in range(teeth + 1)]
        cap = parts([(x - w * .5, y - h * 1.1), (x + w * .5, y - h * 1.1)], [(x + w * .5, y - h * 1.1), edge[0]], edge, [edge[-1], (x - w * .5, y - h * 1.1)])
        veins = []
        for k, way in ((.08, 1), (.14, -1), (.19, 1), (.25, -1), (.3, 1), (.35, -1)):
            (sx, sy), reach = curve_at(spine, k), w * .5 * k
            veins.append(f'<path d="{blade((sx, sy), (sx + way * reach * .62, sy + h * .06 + reach * .4), 5, way * 4)}" fill="#7ea9b8" opacity=".8"/>')
        out.append(inside(d, shape(cap, CREAM, line, wide=3), inside(cap, grain(shade, fade("#8fb4c4", x + w * .2, low, x - w * .02, y - h, .95)), *veins)))
    return "".join(out) + ink(curve(spine[:-1]), line, 2.6) + ink(d[:-1], line, 4)


def curve_at(points, t):
    """The point at t, 0 to 1, of the line through the points."""
    t = min(max(t, 0), 1) * (len(points) - 1)
    i = min(int(t), len(points) - 2)
    (ax, ay), (bx, by) = points[i], points[i + 1]
    return ax + (bx - ax) * (t - i), ay + (by - ay) * (t - i)


def mound(top, floor, seed, gold="#c6c24e", green="#5b963c", dark=PINE, wide=5):
    """A round hill as the steppe painters see it: the sun on its top, green below, a dark line along the crest and short strokes of grass."""
    r = random.Random(seed)
    (x0, _), (x1, _) = top[0], top[-1]
    d = curve(top) + f"L{x1} {floor}L{x0} {floor}Z"
    sy = min(y for _, y in top)
    deep = floor - sy
    out = [shape(d, gold, None, fade(green, 0, floor, 0, sy + deep * .12, 1), fade(green, 0, floor, 0, sy + deep * .4, 1), fade(dark, 0, floor + deep * .2, 0, sy + deep * .6, .75), fade("#f0e08a", 0, sy, 0, sy + deep * .2, .7))]
    grass, y = "", sy + 16
    while y < floor:                                        # rows of grass, thinner towards the viewer
        x = x0 + r.uniform(0, 40)
        while x < x1:
            if r.random() < .5:
                s = r.uniform(5, 10) * (.8 + .5 * (y - sy) / deep)
                grass += f"M{f(x)} {f(y)}q{f(s * .7)} {f(-s * .8)} {f(s * 1.7)} {f(-s * .1)}"
            x += r.uniform(22, 60)
        y += r.uniform(10, 15)
    lines = [ink(grass, dark, 1.8, 'opacity=".42"'), ink(curve([(x, y + 12 + 3 * math.sin(x / 40)) for x, y in top]), dark, 2.2, 'opacity=".55" stroke-dasharray="90 16 40 22"')]
    return "".join(out) + inside(d, *lines) + ink(curve(top), dark, wide)


def ribbon(points, wide, fill, line, shade):
    """A silk scarf along a line, narrow at the pole and split at the end."""
    up, low, n = [], [], len(points)
    for i, (x, y) in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(n - 1, i + 1)]
        long = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny, half = -(b[1] - a[1]) / long, (b[0] - a[0]) / long, wide * (.3 + .7 * min(1, i / 2)) / 2
        up.append((x + nx * half, y + ny * half))
        low.append((x - nx * half, y - ny * half))
    ex, ey = points[-1]
    bx, by = points[-2]
    notch = (ex - (ex - bx) * .3, ey - (ey - by) * .3)
    d = parts(up, [up[-1], notch], [notch, low[-1]], low[::-1])
    return shape(d, fill, line, fade(shade, *points[0], *points[-1], .8, .1), wide=2.6) + ink(curve(points[1:-1]), line, 1.6, 'opacity=".7"')


def ovoo():
    """The cairn on the pass: everybody who goes by adds a stone and ties a blue scarf (see khadag)."""
    r, out = random.Random(3), []
    for x, y in ((-34, -262), (-13, -292), (12, -300), (36, -270)):
        out.append(ink(curve([(x * .2, -120), (x * .6, -200), (x, y)]), BROWN, 6) + ink(curve([(x * .85, y + 40), (x * 1.25, y + 18)]), BROWN, 4))
    for i in range(8):
        y = -128 - i * 19
        out.append(f'<path d="M-20 {y}L20 {y - 5}" stroke="{[SKY, OCHRE, CREAM, FLAME][i % 4]}" stroke-width="7" stroke-linecap="round"/>')
    return "".join(out) + cairn(r)


SCARVES = [([(12, -282), (60, -300), (108, -276), (156, -292), (206, -262), (246, -270)], SKY), ([(-12, -270), (34, -258), (80, -238), (122, -248), (168, -214)], "#5fa8cf"),
           ([(34, -250), (76, -222), (112, -214), (150, -184), (190, -186)], SKY), ([(-30, -240), (6, -214), (36, -190), (74, -176), (96, -146)], CREAM)]


def khadag(t):
    """The scarves on the ovoo at the time t of a wave, 0 to 1."""
    out = []
    for n, (points, colour) in enumerate(SCARVES):
        dark = SLATE if colour == CREAM else "#174a70"
        waving = [(x, y + 5.5 * i * math.sin(math.tau * (t - i * .22 + n * .3))) for i, (x, y) in enumerate(points)]
        out.append(ribbon(waving, 24, colour, dark, TEAL if colour == CREAM else dark))
    return "".join(out)


def cairn(r):
    out, stones = [], ["#c9c4b2", "#a7aca6", "#d8c9a4", "#8f9a9a", "#bda98a"]
    for row in range(7):
        many, y = 9 - row, -row * 21
        for i in range(many):
            x = (i - (many - 1) / 2) * 34 + r.uniform(-5, 5)
            a, b = r.uniform(18, 23), r.uniform(12, 16)
            d = curve([(x + a * r.uniform(.88, 1.1) * math.cos(k / 7 * math.tau), y + b * r.uniform(.88, 1.1) * math.sin(k / 7 * math.tau)) for k in range(7)], True)
            out.append(shape(d, r.choice(stones), "#3f4648", fade(SLATE, x + a, y + b, x - a * .3, y - b, .8), wide=2.8))
    return "".join(out)


def camel(coat=FLAME, dark=RUST, line=BROWN, saddle=True, asleep=False):
    """Two humps, facing left, on y = 0: standing, or lying on folded legs with the neck along the ground, as camels sleep."""
    down = 94 if asleep else 0
    def leg(points, colour, shade):
        d = parts(*points)
        ys = [y for part in points for _, y in part]
        return shape(d, colour, None, fade(shade, 0, max(ys), 0, min(ys), .8)) + ink(d[:-1], line, 4)
    out = [] if asleep else [leg([[(168, -140), (178, -100), (172, -62), (180, -14), (174, 0)], [(174, 0), (204, 0)], [(204, 0), (200, -20), (198, -62), (210, -104), (214, -140)]], dark, line),
           leg([[(312, -150), (300, -112), (314, -72), (298, -16), (290, 0)], [(290, 0), (320, 0)], [(320, 0), (324, -18), (340, -72), (344, -110), (352, -150)]], dark, line)]
    tail = (parts([(380, -96), (408, -74), (416, -40), (438, -14), (466, -4)], [(466, -4), (434, 4), (402, -4), (388, -40), (372, -76)]) if asleep else
            parts([(372, -198), (392, -178), (396, -140), (392, -108), (400, -84), (390, -58)], [(390, -58), (380, -84), (380, -110), (380, -144), (370, -170), (362, -178)]))
    out.append(shape(tail, dark, line, wide=3.6))
    body = [(24, -262), (14, -252), (16, -240), (30, -234), (52, -234), (66, -222), (70, -196), (78, -166), (96, -140), (122, -122), (152, -112), (200, -108),
            (250, -112), (296, -122), (330, -118), (362, -132), (378, -168), (376, -204), (356, -226), (334, -240), (326, -270), (310, -302), (290, -312),
            (270, -292), (258, -258), (240, -238), (222, -242), (212, -270), (196, -304), (176, -314), (158, -292), (150, -258), (138, -228), (124, -214),
            (112, -224), (106, -250), (100, -278), (86, -296), (64, -300), (44, -286)]
    if asleep:
        body = [(-66, -26), (-76, -16), (-74, -4), (-60, 2), (-38, 2), (-10, 0), (30, 2), (80, 3), (140, 3), (200, 4), (260, 4), (330, 3), (376, 0), (398, -24), (402, -66), (388, -102),
                (362, -128), (336, -146), (326, -176), (310, -208), (290, -218), (270, -198), (258, -164), (240, -144), (222, -148), (212, -176), (196, -210), (176, -220), (158, -198),
                (148, -164), (134, -134), (112, -108), (84, -84), (54, -64), (28, -50), (10, -48), (-4, -60), (-26, -64), (-46, -50)]
    d = curve(body, True)
    out.append(shape(d, coat, None, fade(dark, 200, -96 + down, 210, -210 + down, .95), fade(OCHRE, 180, -320 + down, 190, -250 + down, .9), fade(OCHRE, 292, -318 + down, 298, -250 + down, .9),
                     spot(coat, -30, -38, 66, 1) if asleep else fade(dark, 120, -190, 70, -230, .6)))
    # wool: under the neck, on the crown, on the humps
    wool = ((20, -14, -4, 6, 8), (38, -18, 16, 8, 9), (56, -22, 38, 9, 10), (76, -26, 60, 10, 11), (96, -30, 84, 10, 11)) if asleep else (
        (60, -226, 44, -168, 9), (66, -206, 50, -140, 10), (72, -186, 58, -116, 11), (82, -164, 74, -92, 12), (98, -144, 94, -76, 12), (116, -130, 116, -70, 12), (134, -122, 140, -76, 11))
    for x, y, tx, ty, w in wool:
        mx, my = (x + tx) / 2 - 5, (y + ty) / 2
        out.append(shape(parts([(x - w * .4, y - 6), (mx - w * .5, my), (tx, ty)], [(tx, ty), (mx + w * 1.3, my + 4), (x + w * 1.8, y + 4)]), dark, line, fade(line, tx, ty, x, y, .8), wide=3))
    out.append(ink(d, line, 4.6))
    for x, lean in ((182, -1), (292, 1)):
        for i in range(4):
            a = (i - 1.5) * 13
            foot, tip = -296 + abs(a) * .7 + down, -330 + abs(a) + down
            out.append(shape(parts([(x + a - 8, foot), (x + a + lean * 4, tip)], [(x + a + lean * 4, tip), (x + a + 8, foot), (x + a - 8, foot)]), dark, line, wide=2.8))
        out.append(ink(curve([(x - 20, -262 + down), (x - 8, -276 + down), (x + 8, -276 + down), (x + 20, -262 + down)]), line, 2.6))
    if asleep:
        haunch = curve([(296, 2), (284, -26), (300, -62), (336, -84), (374, -74), (394, -42), (388, -8), (344, 5)], True)
        shin = curve([(100, -4), (98, -24), (118, -42), (152, -46), (184, -36), (196, -16), (184, 2), (140, 6)], True)
        for limb, low, high in ((haunch, 4, -80), (shin, 6, -46)):
            out.append(shape(limb, coat, None, fade(dark, 0, low, 0, high, .8)) + ink(limb, line, 4))
        out += [leg([[(300, -22), (268, -24), (240, -14), (236, 4)], [(236, 4), (270, 7), (306, 5)], [(306, 5), (312, -10), (300, -22)]], coat, dark),
                ink(curve([(186, -26), (160, -20), (132, -22)]), line, 2.8), ink(curve([(256, -18), (252, -6), (254, 4)]), line, 2.8)]
    else:
        out += [leg([[(128, -148), (132, -104), (126, -66), (134, -16), (126, 0)], [(126, 0), (160, 0)], [(160, 0), (156, -18), (156, -64), (170, -104), (176, -146)]], coat, dark),
            leg([[(334, -172), (334, -122), (354, -82), (340, -18), (330, 0)], [(330, 0), (364, 0)], [(364, 0), (366, -20), (384, -84), (380, -128), (380, -176)]], coat, dark)]
        out += [shape(parts([(120 + i * 14, -150), (124 + i * 14, -124), (129 + i * 14, -98)], [(129 + i * 14, -98), (138 + i * 14, -124), (140 + i * 14, -150)]), dark, line, wide=2.8) for i in range(4)]
        out.append(grain(curve([(334, -196), (380, -196), (384, -150), (356, -120), (326, -150)], True), spot(coat, 356, -168, 46, 1)))
    eye = [(44, -270), (56, -263), (70, -269)]
    lids = ink(curve(eye), line, 4) + "".join(ink(f"M{x} {y}l{lean} 8", line, 3) for x, y, lean in ((48, -267, -4), (56, -263, -1), (64, -265, 3)))
    head = [shape(parts([(80, -290), (88, -316), (100, -318)], [(100, -318), (102, -300), (94, -284)]), dark, line, wide=3.2),
            shape(parts([(56, -298), (52, -322), (66, -312), (74, -330), (80, -312), (94, -318), (92, -294)], [(92, -294), (74, -288), (56, -298)]), dark, line, wide=3),
            lids if asleep else ink(curve([(46, -270), (56, -276), (68, -270), (58, -264), (46, -270)]), line, 3) + f'<circle cx="57" cy="-270" r="3.4" fill="{line}"/>',
            ink(curve([(22, -240), (36, -246), (48, -242)]), line, 3), ink(curve([(20, -254), (26, -256)]), line, 3),
            ink(curve([(30, -262), (40, -250), (60, -246), (90, -262), (98, -282)]), SKY, 6), ink(curve([(30, -262), (40, -250), (60, -246), (90, -262), (98, -282)]), CREAM, 1.6, 'stroke-dasharray="2 9"')]
    out.append(put(-90, 236, "".join(head)) if asleep else "".join(head))
    if saddle:
        rug = parts([(202, -262), (222, -244), (242, -240), (266, -262)], [(266, -262), (274, -210), (270, -150)], [(270, -150), (236, -140), (200, -148)], [(200, -148), (194, -204), (202, -262)])
        cloth = [shape(rug, DEEP, line, fade("#12333c", 236, -140, 236, -230, .8), wide=4), inside(rug, ink(curve([(270, -168), (236, -158), (198, -166)]), OCHRE, 7), ink(curve([(272, -156), (236, -146), (196, -154)]), RUST, 6)),
                ink(curve(spiral(222, -200, 15, 1.2, 0, 1)), OCHRE, 4), ink(curve(spiral(252, -200, 15, 1.2, math.pi, -1)), OCHRE, 4),
                ink(curve([(237, -196), (237, -178)]), OCHRE, 4), shape(curve([(237, -232), (245, -222), (237, -212), (229, -222)], True), FLAME, OCHRE, wide=2.4)]
        cloth += [ink(f"M{x} {-146 + abs(x - 236) * -.06}v14", OCHRE, 3.4) for x in range(206, 270, 9)]
        out.append(put(0, down, "".join(cloth)))
    return "".join(out)


def lily(turn=0):
    """The red lily of the steppe: petals rolled back like horns, stamens hanging out."""
    red, line, dark = "#dd5b2a", "#6d1f12", "#a72f1c"
    side = lambda way, far, high: shape(parts(
        [(0, -8), (way * far * .42, 22), (way * far * .86, 8), (way * far, -high * .5), (way * far * .82, -high), (way * far * .58, -high * .92), (way * far * .56, -high * .62), (way * far * .7, -high * .55)],
        [(way * far * .7, -high * .55), (way * far * .72, -high * .2), (way * far * .4, -8), (0, -26)]), red, line, fade(dark, 0, 0, way * far, -high * .4, .95), fade(OCHRE, way * far * .8, -high, way * far * .8, -high * .3, .8), wide=3.6)
    out = [side(-1, 74, 78), side(1, 74, 78), side(-1, 48, 44), side(1, 48, 44)]
    for x, y in ((-26, 74), (-9, 86), (10, 86), (27, 72)):
        out.append(ink(curve([(x * .2, 0), (x * .7, y * .6), (x, y)]), line, 3) + shape(curve([(x - 7, y - 1), (x, y - 5), (x + 7, y + 2), (x, y + 6)], True), OCHRE, line, wide=2.2))
    drop = parts([(0, -30), (-22, -6), (-17, 30), (0, 54)], [(0, 54), (17, 30), (22, -6), (0, -30)])
    out.append(shape(drop, red, line, fade(dark, 0, -28, 0, 30, .95), wide=3.6) + ink(curve([(0, -16), (-2, 12), (0, 40)]), line, 2.4))
    out += [f'<circle cx="{x}" cy="{y}" r="2.6" fill="{line}"/>' for x, y in ((-8, 4), (8, 8), (-7, 20), (6, 24))]
    out.append(shape(curve([(-13, -30), (0, -40), (13, -30), (0, -20)], True), LEAF, PINE, wide=3))
    return f'<g transform="rotate({turn})">{"".join(out)}</g>'


def bud(turn=0):
    d = parts([(0, 0), (-15, 18), (-13, 48), (0, 70)], [(0, 70), (13, 48), (15, 18), (0, 0)])
    return f'<g transform="rotate({turn})">{shape(d, "#e88a3c", "#6d1f12", fade(LEAF, 0, 0, 0, 40, .95), wide=3.4)}{ink(curve([(0, 10), (-3, 36), (0, 60)]), "#6d1f12", 2.2)}</g>'


def leaf(x, y, long, turn, wide=.2, fill=LEAF):
    """A blade with a bent tip, from its foot at x, y."""
    d = parts([(0, 0), (long * .3, -long * wide), (long * .68, -long * wide * .9), (long, long * .1)], [(long, long * .1), (long * .62, long * wide * .12), (long * .3, long * wide * .4), (0, 0)])
    return put(x, y, shape(d, fill, PINE, fade(PINE, 0, 0, long * .7, 0, .85), wide=3.4) + ink(curve([(4, 0), (long * .4, -long * wide * .3), (long * .84, 0)]), PINE, 2), turn=turn)


def stem(points, wide=9):
    d = curve(points)
    return ink(d, PINE, wide + 6) + ink(d, LEAF, wide)
def tuft(x, y, size, seed, colours=(OLIVE, LEAF)):
    r, out = random.Random(seed), []
    for i in range(7):
        t = (i - 3) / 3
        tip = (x + t * size * .75 + r.uniform(-4, 4), y - size * (1.1 - .45 * abs(t)) * r.uniform(.85, 1.1))
        out.append(shape(parts([(x + t * size * .12 - 4, y), (x + t * size * .3 - 3, y - size * .5), tip], [tip, (x + t * size * .34 + 4, y - size * .45), (x + t * size * .12 + 5, y)]),
                         colours[i % len(colours)], PINE, fade(PINE, x, y, x, y - size, .8), wide=2.6))
    return "".join(out)


def feather_grass(x, y, high, lean, seed):
    """Long silky plumes that the wind lays over."""
    r, out = random.Random(seed), []
    for i in range(4):
        h, way = high * r.uniform(.72, 1.05), lean * r.uniform(.7, 1.25) + i * 9
        a, b, c, tip = (x + i * 7, y), (x + i * 7 + way * .12, y - h * .55), (x + i * 7 + way * .5, y - h * .95), (x + i * 7 + way * 1.25, y - h * .86)
        out.append(ink(curve([a, b, c]), PINE, 3.4))
        out.append(shape(parts([b, (c[0] - 9, c[1] - 5), tip], [tip, (c[0] + 4, c[1] + 11), (b[0] + 6, b[1] + 6), b]), CREAM, "#7a7440", fade(OCHRE, *b, *c, .9), wide=2.4)
                   + ink(curve([b, c, tip]), "#7a7440", 1.6))
    return "".join(out)


def peaks():
    """The far mountains, each in a colour of its own, around the holy one. Clouds pass between them and the hills."""
    row = [(300, 300, 330, "bone", 2), (690, 330, 380, "gold", 3), (1395, 320, 370, "bone", 4), (1905, 300, 300, "gold", 5), (2290, 330, 330, "bone", 6),
           (150, 360, 390, "violet", 7), (505, 400, 430, "indigo", 8), (1590, 440, 445, "violet", 9), (2090, 380, 385, "indigo", 10), (2420, 330, 290, "violet", 11), (-30, 330, 270, "indigo", 18),
           (1060, 780, 492, "holy", 2),
           (375, 250, 230, "crimson", 12), (740, 300, 250, "violet", 13), (1370, 290, 240, "crimson", 14), (1800, 280, 245, "crimson", 15), (2215, 250, 215, "crimson", 16), (45, 240, 200, "gold", 17), (1950, 230, 170, "violet", 19)]
    return W, 520, "".join(peak(x, 516, w, h, stone, seed, snow=.42 if stone == "holy" else .24 if stone in ("violet", "indigo") and seed % 2 else 0) for x, w, h, stone, seed in row)


RIVER = ([(1068, 478), (1010, 494), (962, 512), (1010, 538), (1120, 556), (1150, 584), (1040, 616), (880, 650), (800, 700), (820, 760), (860, 810)],
         [(1420, 810), (1360, 760), (1290, 712), (1330, 668), (1390, 622), (1370, 580), (1270, 548), (1120, 524), (1046, 510), (1070, 494), (1092, 480)])
RIVER_TALL = ([(366, 524), (322, 540), (290, 562), (330, 590), (410, 612), (420, 642), (330, 684), (240, 740), (220, 820), (260, 920), (300, 1030)],
              [(700, 1030), (620, 940), (520, 860), (470, 780), (500, 720), (560, 670), (550, 620), (480, 592), (390, 570), (350, 556), (366, 540), (392, 526)])


def water(left, right):
    d, (_, top), (_, low) = parts(left, right), left[0], left[-1]
    return shape(d, "#4f9fb0", DEEP, fade("#1f6078", 0, low + 10, 0, top + 90, .95), fade(CREAM, 0, top - 8, 0, top + 100, .8), wide=4.5)


def current(left, right, hills, x, y, t):
    """The lines of the current between the hills at the time t, 0 to 1, on a sheet whose corner is x, y. They run on by one length in that time."""
    back = [curve_at(right[::-1], i / (len(left) - 1)) for i in range(len(left))]
    lines = [ink(curve([(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k) for a, b in zip(left, back)]), CREAM, w, f'stroke-dasharray="{long} {260 - long}" stroke-dashoffset="{f(shift - 260 * t)}"')
             for k, w, long, shift in ((.08, 3, 236, 0), (.2, 2.4, 200, 90), (.32, 3, 230, 40), (.44, 2.4, 190, 150), (.56, 3, 236, 80), (.68, 2.4, 200, 10), (.8, 3, 226, 120), (.92, 2.6, 210, 50))]
    first, second = hills
    valley = curve(first) + curve(second, start="L") + f"L{second[-1][0]} 0L{first[0][0]} 0Z"
    return put(-x, -y, inside(valley, inside(parts(left, right), *lines)))


NEAR = [(-40, 520), (160, 486), (360, 474), (560, 500), (740, 560), (860, 640), (900, 730), (900, 830)]
NEAR_RIGHT = [(1420, 830), (1430, 760), (1480, 690), (1610, 612), (1800, 540), (2020, 486), (2240, 470), (2440, 500)]


def land():
    out = [
        mound([(1520, 520), (1690, 452), (1830, 388), (1960, 344), (2050, 338), (2150, 372), (2290, 436), (2460, 480)], 640, 1),
        mound([(-60, 440), (60, 386), (170, 338), (250, 330), (350, 366), (480, 426), (620, 470), (780, 510)], 640, 2),
        mound([(600, 520), (710, 474), (800, 428), (870, 412), (950, 436), (1030, 474), (1120, 520)], 600, 3, gold="#cdc552"),
        mound([(1040, 526), (1160, 478), (1290, 424), (1400, 392), (1480, 398), (1590, 442), (1720, 490), (1860, 530)], 640, 4, gold="#cdc552"),
        mound([(-40, 500), (300, 506), (700, 500), (1068, 480), (1400, 500), (1800, 510), (2440, 500)], 830, 5, gold="#a3bd58", green="#5f9a42", wide=3),
        water(*RIVER),
        # the hill of the ovoo on the left, the hill of the camp on the right; who stands on them is a layer of its own
        mound(NEAR, 830, 6, gold="#aabf4a", green="#4f9039"), mound(NEAR_RIGHT, 830, 7, gold="#aabf4a", green="#549339"),
        put(520, 540, ovoo(), .78)]
    out += [tuft(x, y, size, i) for i, (x, y, size) in enumerate(((700, 590, 32), (1470, 742, 26), (1392, 806, 40), (2230, 560, 30), (2330, 600, 38), (300, 560, 30), (120, 580, 36), (820, 650, 26)))]
    out += [feather_grass(x, 830, h, lean, i) for i, (x, h, lean) in enumerate(((2250, 200, 90), (2330, 260, 120), (80, 260, 100), (10, 200, 80)))]
    out += [tuft(2210, 830, 90, 21), tuft(2360, 830, 110, 22), tuft(60, 830, 100, 23)]
    return W, H, "".join(out)


TALL = [(-40, 570), (60, 572), (180, 600), (256, 662), (284, 770), (286, 900), (280, 1040)]
TALL_RIGHT = [(446, 1040), (432, 900), (440, 790), (480, 700), (580, 632), (700, 596), (800, 600)]


def land_tall():
    """The same valley for a phone held upright: the river comes straight towards us."""
    out = [
        mound([(-200, 560), (-60, 500), (70, 470), (190, 492), (300, 536), (400, 570)], 700, 1), mound([(340, 570), (470, 510), (600, 470), (720, 486), (900, 540)], 700, 4),
        mound([(-40, 548), (200, 552), (366, 526), (560, 550), (800, 546)], 1040, 5, gold="#a3bd58", green="#5f9a42", wide=3), water(*RIVER_TALL),
        mound(TALL, 1040, 6, gold="#aabf4a", green="#4f9039"), mound(TALL_RIGHT, 1040, 7, gold="#aabf4a", green="#549339"),
        put(150, 636, ovoo(), .52), tuft(190, 700, 30, 1), tuft(690, 640, 32, 4), tuft(640, 1040, 90, 21), tuft(360, 1040, 60, 24)]
    return 760, 1000, "".join(out)


def lilies(n):
    """Saraana, the red lilies in front: three plants, so that the wind can bend each on its own."""
    return (
        stem([(200, 420), (208, 290), (170, 180), (182, 110), (230, 90)]) + leaf(206, 350, 170, -36) + leaf(204, 290, 160, -150, fill=OLIVE) + leaf(192, 230, 120, -28, fill=OLIVE)
        + leaf(208, 390, 190, -100, .16) + put(236, 130, lily(-6), 1.12),
        stem([(140, 420), (136, 330), (170, 250), (220, 224)], 8) + leaf(136, 370, 150, -20) + leaf(138, 400, 120, -165, fill=OLIVE) + put(234, 258, lily(-12), .92),
        stem([(180, 420), (176, 330), (146, 254), (122, 240)], 8) + leaf(176, 370, 140, -160) + leaf(160, 290, 90, -60, fill=OLIVE) + put(114, 276, bud(24), 1.05),
    )[n]


def cranes(t):
    """Demoiselle cranes on their way south, at the time t of a wing beat."""
    out = []
    for n, (x, y, size) in enumerate(((60, 120, 1.0), (170, 66, .84), (268, 112, .74), (330, 40, .62))):
        beat = math.cos(math.tau * (t + n * .23))
        up, rise = .3 + .7 * beat, 5 * beat
        body = parts([(-52, 6), (-30, 0), (-6, -4), (14, 2), (34, 12), (54, 8)], [(54, 8), (34, 18), (10, 16), (-8, 6), (-30, 5), (-52, 6)])
        wing = parts([(-4, 0), (4, -34 * up), (30, -56 * up), (62, -62 * up)], [(62, -62 * up), (48, -48 * up), (56, -44 * up), (40, -34 * up), (46, -28 * up), (30, -18 * up), (22, 6)])
        far = parts([(-2, 0), (-14, -28 * up), (-10, -56 * up), (4, -72 * up)], [(4, -72 * up), (8, -50 * up), (14, -26 * up), (14, 4)])
        out.append(put(x, y + rise, shape(far, "#8fa4a4", PINE, wide=3) + shape(body, "#dfe3d8", PINE, fade(SLATE, 54, 10, 0, 0, .9), wide=3)
                       + shape(wing, "#f6efdc", PINE, fade(SLATE, 62, -56 * up, 10, -10 * up, .95), wide=3) + ink("M54 12L84 20M52 14L80 25", PINE, 2.4) + ink("M-52 6L-66 9", RUST, 3), size))
    return "".join(out)


def snore():
    """One z."""
    d = "M8 9L30 7L10 34L33 32"
    return ink(d, "#22356e", 11) + ink(d, CREAM, 6)


def name():
    """Altanbagana in Mongolian script, which runs from top to bottom: "altan" and "bagan-a", golden pillar. A mask for the start menu."""
    return 48, 206, ('<g id="plain"><text transform="translate(15 4) rotate(90)" font-family="Noto Sans Mongolian" font-size="37">'
                     '\u1820\u182f\u1832\u1820\u1828 \u182a\u1820\u182d\u1820\u1828\u180e\u1820</text></g>')


def spray():
    """A tile of fine dots; the sky is sprayed on with it, dense at the top. It has to meet itself, so it is not drawn by hand."""
    side = 320
    dots = "".join(f'<circle cx="{f(rng.uniform(0, side))}" cy="{f(rng.uniform(0, side))}" r="{f(rng.choice((.35, .45, .6, .8)))}" opacity="{f(rng.uniform(.5, 1))}"/>' for _ in range(15000))
    return side, side, f'<g id="plain">{dots}</g>'


beats = lambda draw, many: [draw(i / many) for i in range(many)]
LAYERS = {
    "name": name, "flames": flames, "sun": sun, "moon": moon, "stars": stars, "spray": spray,
    "cloud-1": lambda: cloud(620, (2, 5), 1, -.1), "cloud-2": lambda: cloud(440, (1, 3), 2, .12), "cloud-3": lambda: cloud(560, (2, 4), 9, .1),
    "cranes": lambda: (420, 190, beats(cranes, 8)), "peaks": peaks, "land": land, "land-tall": land_tall,
    "river": lambda: (660, 340, [current(*RIVER, (NEAR, NEAR_RIGHT), 780, 470, t / 8) for t in range(8)]), "river-tall": lambda: (500, 490, [current(*RIVER_TALL, (TALL, TALL_RIGHT), 210, 516, t / 8) for t in range(8)]),
    "z": lambda: (42, 42, snore()),
    "khadag": lambda: (350, 230, [put(66, 336, khadag(t / 8)) for t in range(8)]),
    "lily-1": lambda: (420, 400, lilies(0)), "lily-2": lambda: (420, 400, lilies(1)), "lily-3": lambda: (420, 400, lilies(2)),
    "camel": lambda: (440, 350, put(12, 342, camel())), "camel-asleep": lambda: (560, 240, put(86, 230, camel(asleep=True))),
    "camel-2": lambda: (440, 350, put(12, 342, camel(OCHRE, FLAME, saddle=False))), "camel-2-asleep": lambda: (560, 240, put(86, 230, camel(OCHRE, FLAME, saddle=False, asleep=True))),
}


def sheet(chrome, width, height, body, scale, fine=1):
    """One sheet as a picture; `chrome` has a clear background."""
    chrome.ask("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=scale, mobile=False)
    chrome.js(f"document.documentElement.innerHTML = '<body style=\"margin:0\"></body>'; document.body.innerHTML = {picture(width, height, body, fine)!r}; 1")
    return Image.open(BytesIO(b64decode(chrome.ask("Page.captureScreenshot", format="png")["data"]))).convert("RGBA")


def clear(chrome):
    chrome.ask("Emulation.setDefaultBackgroundColorOverride", color={"r": 0, "g": 0, "b": 0, "a": 0})
    return chrome


def paint(layers, names, sharp=None, fine=1):
    """Every layer is (width, height, picture), or a list of pictures: the frames of a movement, which are set side by side. Each frame
    is drawn on a sheet of its own, so that the trembling of the lines is the same in all of them."""
    chrome = clear(Chrome())
    try:
        for name in names or layers:
            width, height, body = layers[name]()
            frames = body if isinstance(body, list) else [body]
            scale = sharp or (1.3 if width * len(frames) > 3800 else 1.6 if width > 1000 else 2)
            sheets = [sheet(chrome, width, height, frame, scale, fine) for frame in frames]
            defs.clear()
            image = Image.new("RGBA", (sheets[0].width * len(sheets), sheets[0].height))
            for i, page in enumerate(sheets):
                image.paste(page, (i * page.width, 0))
            target = ROOT / "desktop" / "art" / f"{name}.webp"
            image.save(target, quality=70, method=6)
            print(f"{target.relative_to(ROOT)}  {image.size}  {target.stat().st_size // 1024} KB")
            if name == "land":                              # with the mountains, for the two little monitors in Settings
                small = Image.new("RGBA", image.size)
                small.alpha_composite(Image.open(target.with_name("peaks.webp")).convert("RGBA"))
                small.alpha_composite(image)
                small.resize((480, 160), Image.LANCZOS).save(target.with_name("land-small.webp"), quality=80, method=6)
    finally:
        chrome.close()


def pack(sprites, size, origin, name):
    """Things that are drawn one by one, each on a sheet of this size at its origin, cut out and laid into one picture: desktop/art/`name`.webp.
    Returns for each where it lies there, x, y, width and height with 2 pixels for a unit, and where its corner is, seen from the origin."""
    chrome, cut, spots = clear(Chrome()), {}, {}
    try:
        for what, draw in sprites.items():
            whole = sheet(chrome, *size, draw(), 2, 2)
            defs.clear()
            left, top, right, low = whole.getbbox()
            left, top = left // 2 * 2, top // 2 * 2
            cut[what] = whole.crop((left, top, right, low)), left // 2, top // 2
    finally:
        chrome.close()
    x = y = row = 0
    for what in sorted(cut, key=lambda n: -cut[n][0].height):
        image, left, top = cut[what]
        if x + image.width > 1900:
            x, y, row = 0, y + row + 4, 0
        spots[what] = [x, y, image.width, image.height, left - origin[0], top - origin[1]]
        x, row = x + image.width + 4, max(row, image.height)
    whole = Image.new("RGBA", (1900, y + row))
    for what, (x, y, *_) in spots.items():
        whole.paste(cut[what][0], (x, y))
    target = ROOT / "desktop" / "art" / f"{name}.webp"
    whole.save(target, quality=78, method=6)
    print(f"{target.relative_to(ROOT)}  {whole.size}  {target.stat().st_size // 1024} KB")
    return {what: spots[what] for what in sprites}


if __name__ == "__main__":
    paint(LAYERS, sys.argv[1:])
