#!/usr/bin/env python3
"""Paints the archery of the naadam in the manner of the wallpaper: desktop/art/archery/*.webp.

    python tools/archery.py                all of it
    python tools/archery.py archer sur     only these

The archer holds the bow in the left hand and draws with the right thumb. One stands behind his right shoulder, so the draw arm is near and
the bow arm far; the shot goes away from the viewer, to the right and up.
"""
import math, random, sys

from camp import HAIR, SKIN, cos, ger, sin
from ger import horns, ring
from paint import (BROWN, CREAM, FLAME, LEAF, OCHRE, PINE, ROOT, RUST, SKY,
                   blade, curve, fade, grain, ink, inside, mound, paint, parts, peak, put, ribbon, shape, spiral, spot, tuft)
from race_course import GOLD, edelweiss, small, tile
from race_riders import mass
from race_things import FIELD, FOLK, INDIGO, SILK, STONE, disc, ground, guest, poly

LEATHER, HORN = "#7a4424", "#e2a95c"


def strip(points, wides):
    """A band along a line, `wides` from edge to edge at each of its points."""
    up, low = [], []
    for i, ((x, y), wide) in enumerate(zip(points, wides, strict=True)):
        (ax, ay), (bx, by) = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        half = wide / 2 / math.hypot(bx - ax, by - ay)
        up.append((x - (by - ay) * half, y + (bx - ax) * half))
        low.append((x + (by - ay) * half, y - (bx - ax) * half))
    return parts(up, [up[-1], low[-1]], low[::-1], [low[0], up[0]])


def mix(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b, strict=True))


# ---------- the bow ----------
REST = [(0, 0), (5, -12), (6, -28), (0, -46), (-10, -62), (-13, -74), (-7, -90)]
FULL = [(0, 0), (4, -12), (0, -26), (-12, -40), (-28, -50), (-36, -60), (-37, -76)]


def bow(drawn):
    """Its grip is at 0, 0 and it shoots to the right. Gives the picture and the two ends of the string."""
    line, out, ends = "#33180d", [], []
    for way in (1, -1):
        limb = [(x, y * way) for x, y in (mix(a, b, drawn) for a, b in zip(REST, FULL, strict=True))]
        d = strip(limb, (6.4, 6, 8, 8.4, 6.4, 5, 4))
        out.append(shape(d, HORN, line, fade(RUST, *limb[5], *limb[2], .9), wide=2.8) + inside(d, ink(curve([(x - 2.6, y) for x, y in limb[:5]]), "#4a2417", 3.4)))
        for i, k, tone, wide in ((1, .7, "#b8321f", 3), (4, .7, "#b8321f", 3), (4, .2, CREAM, 2)):    # bound with sinew where the pieces of the bow meet
            (ax, ay), (bx, by) = limb[i], limb[i + 1]
            (x, y), long = mix(limb[i], limb[i + 1], k), math.hypot(bx - ax, by - ay)
            nx, ny = -(by - ay) / long * 3.2, (bx - ax) / long * 3.2
            out.append(ink(f"M{x - nx:.1f} {y - ny:.1f}L{x + nx:.1f} {y + ny:.1f}", tone, wide))
        ends.append(mix(limb[5], limb[6], .72))
    return "".join(out) + ink("M0-9V9", line, 11) + ink("M0-8V8", LEATHER, 6), ends


def feathers(size=1.0):
    """The end of an arrow, which points along x: its nock is at 0, 0."""
    line = "#3a2218"
    vane = lambda way: parts([(5, 0), (7, way * 5.4), (12, way * 7)], [(12, way * 7), (27, way * 5.4), (36, 0)], [(36, 0), (5, 0)])
    out = "".join(shape(vane(way), CREAM, line, wide=1.8) + inside(vane(way), ink("M11-9L16 0L11 9M19-9L24 0L19 9", "#6b4636", 2.6)) for way in (-1, 1))
    return f'<g transform="scale({size})">{out}</g>'


def flying_arrow(a, b):
    """An arrow from the nock a to its blunt tip b, foreshortened."""
    turn, long = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), math.dist(a, b)
    d = f"M0 0H{long:.1f}"
    return put(*a, ink(d, "#3a2218", 5) + ink(d, "#f0cf8e", 2.2) + feathers(.62) + shape(parts([(long - 7, -2.4), (long, -4), (long + 3, 0)], [(long + 3, 0), (long, 4), (long - 7, 2.4)], [(long - 7, 2.4), (long - 7, -2.4)]), CREAM, "#3a2218", wide=1.8), turn=turn)


# ---------- the archer ----------
SILKEN = dict(coat="#2f66a6", dark="#173765", line="#0f2142", trim="#edc25a", sash="#dd7a26", hat="#a8321f", brim="#4a2a1e")


def bone(a, b, wide, narrow):
    """A piece of a sleeve, round at both ends; `wide` and `narrow` are half of it at a and at b."""
    long = math.dist(a, b)
    nx, ny = (a[1] - b[1]) / long, (b[0] - a[0]) / long
    return (f"M{a[0] + nx * wide:.1f} {a[1] + ny * wide:.1f}L{b[0] + nx * narrow:.1f} {b[1] + ny * narrow:.1f}A{narrow} {narrow} 0 0 0 {b[0] - nx * narrow:.1f} {b[1] - ny * narrow:.1f}"
            f"L{a[0] - nx * wide:.1f} {a[1] - ny * wide:.1f}A{wide} {wide} 0 0 0 {a[0] + nx * wide:.1f} {a[1] + ny * wide:.1f}Z")


def arm(bones, wides, far=False, guard=.42):
    """A sleeve from the shoulder to the wrist with a leather guard on the forearm. `wides`: half of it at the shoulder, elbow and wrist."""
    (shoulder, elbow, wrist), (a, b, c) = bones, wides
    line, tone, dark = SILKEN["line"], SILKEN["dark" if far else "coat"], SILKEN["dark"]
    start = mix(elbow, wrist, guard)
    half = b + (c - b) * guard
    upper, fore = bone(shoulder, elbow, a, b), bone(elbow, start, b, half)
    cuff = strip([start, mix(start, wrist, .5), wrist], (half * 2.06, (half + c) * .98, c * 2.1))
    ux, uy = (elbow[0] - shoulder[0]) / math.dist(shoulder, elbow), (elbow[1] - shoulder[1]) / math.dist(shoulder, elbow)
    out = [mass([upper, fore], tone, line, 3)]
    if not far:                                             # the shoulder grows out of the back: no line there
        out.append(f'<path d="{bone((shoulder[0] - ux * 5, shoulder[1] - uy * 5), mix(shoulder, elbow, .3), a - .4, a - 2)}" fill="{tone}"/>')
        out += [grain(upper, fade(dark, elbow[0], elbow[1] + b, *mix(shoulder, elbow, .4), .9)), grain(fore, fade(dark, start[0], start[1] + half, start[0], start[1] - half * .4, .9))]
    lace = "".join(put(*mix(start, wrist, k), f'<circle r="1.7" fill="{OCHRE}"/>') for k in (.2, .5, .8))
    return "".join(out) + shape(cuff, LEATHER, HAIR, fade(HAIR, wrist[0], wrist[1] + c, start[0], start[1] - half, .7), wide=2.6) + lace


def fist(x, y, r=7.0, turn=0):
    return put(x, y, shape(curve([(-r, -r * .5), (-r * .2, -r), (r * .8, -r * .8), (r, r * .2), (r * .4, r), (-r * .7, r * .8)], True), SKIN, "#6b3216", fade("#a85c32", 0, r, 0, -r, .8), wide=2.4) + ink(f"M{r * .1:.1f} {-r * .45:.1f}L{r * .8:.1f} {-r * .4:.1f}M{r * .1:.1f} {r * .15:.1f}L{r * .8:.1f} {r * .2:.1f}", "#6b3216", 1.5), turn=turn)


def gutal(x, y, size=1.0):
    """A boot with its tip turned up, which points to the right and a little away. The heel is at y."""
    d = parts([(-11, -44), (-11, -20), (-13, -7), (-13, 0)], [(-13, 0), (4, 0), (20, -1), (28, -8), (30, -15)], [(30, -15), (21, -13), (11, -20), (9, -30), (10, -44)], [(10, -44), (-11, -44)])
    return put(x, y, '<g transform="scale(.9 1) skewY(-8)">' + shape(d, LEATHER, HAIR, fade(HAIR, -10, 0, 8, -26, .9), wide=3.2) + inside(d, ink("M-16 1H12Q24 0 30-8", "#d9c39a", 6), ink(curve(spiral(-1, -17, 5.6, 1.2, math.pi, -1)), OCHRE, 2.2)) + ink(d[:-1], HAIR, 3) + "</g>", size)


def quiver():
    """It hangs from the belt at the right hip; its mouth is at 0, 0."""
    line = "#2f160c"
    out = [put(x, y, feathers(.86), turn=turn) for x, y, turn in ((-13, -37, 84), (12, -36, 97), (-1, -42, 90))]
    d = parts([(-14, -3), (-13, 26), (-9, 58)], [(-9, 58), (0, 62), (9, 58)], [(9, 58), (13, 26), (14, -3)], [(14, -3), (0, 2), (-14, -3)])
    return "".join(out) + shape(d, "#a8532a", line, fade("#4a1c10", -14, 50, 8, 8, .95), wide=3) + inside(d, ink("M-16 5Q0 10 16 5M-14 49Q0 54 14 49", OCHRE, 3.4), horns(0, 28, 9, "#f0c86a", 2.4))


def head(tilt, blown):
    """Seen from behind the right ear; it looks away and to the right. 0, 0 is the middle of the skull; `blown`: how far the ribbons fly."""
    line = SILKEN["line"]
    out = [shape(parts([(-11, 12), (-12, 29)], [(-12, 29), (12, 29)], [(12, 29), (10, 14)], [(10, 14), (-11, 12)]), SKIN, "#6b3216", fade("#a85c32", 0, 16, 0, 34, .9), wide=2.6), *(ink(curve([(-14, 26), (0, 31), (14, 26)]), tone, wide) for tone, wide in ((line, 9.4), (SILKEN["trim"], 5)))]
    skull = parts([(23, -8), (23.4, 0), (28, 6.4)], [(28, 6.4), (27, 9), (23.4, 9.4)], [(23.4, 9.4), (25.4, 12.4), (23, 14.4), (23.4, 18), (19, 23.4), (8, 23), (-4, 21), (-16, 17), (-22, 8), (-23, -8)], [(-23, -8), (23, -8)])
    hair = parts([(-26, -10), (-23, 9), (-14, 20), (-4, 21)], [(-4, 21), (3, 14), (9, 9), (14, 3), (14, -10)], [(14, -10), (-26, -10)])
    out += [shape(skull, SKIN, "#6b3216", spot("#c9472c", 18, 11, 7, .9), wide=2.6), inside(skull, f'<path d="{hair}" fill="{HAIR}"/>'), shape(curve([(6, -3), (12, -4), (13.6, 2), (10, 9), (6, 6)], True), SKIN, "#6b3216", wide=2.2) + ink("M9 0Q11 2 8.6 5", "#6b3216", 1.5), f'<ellipse cx="20.6" cy="3" rx="1.5" ry="2.1" fill="{HAIR}"/>' + ink("M19.6 15.4L23 15", "#6b3216", 1.6)]
    for x, shift in ((-11, .3), (-5, 0)):
        way = [(x - blown * 26 * k ** 1.3, -4 + 52 * k * (1 - .35 * blown) + 3 * sin(k * .8 + shift)) for k in (0, .3, .65, 1)]
        out.append(ribbon(way, 9, "#c9402a", "#4a120c", "#7a1d14"))
    crown = parts([(-25, -8), (-20, -24), (-8, -38), (-1, -54)], [(-1, -54), (7, -38), (18, -25), (24, -9)], [(24, -9), (-25, -8)])
    brim = curve([(-29, -9), (-24, -20), (-8, -17), (8, -17), (23, -21), (29, -10), (22, -2), (6, 0), (-10, 0), (-24, -1)], True)
    out += [shape(crown, SILKEN["hat"], "#3f0f0a", fade("#5e1512", -24, -10, 8, -30, .95), wide=3) + ink("M-1-52Q-10-34-12-18M-1-52Q7-34 9-18", OCHRE, 2.2), shape(brim, SILKEN["brim"], "#1d0f0b", fade("#8a5a3a", 14, -20, 0, -2, .8), wide=3),
            f'<circle cx="-1" cy="-56" r="4.6" fill="{OCHRE}" stroke="{line}" stroke-width="2.4"/>']
    return f'<g transform="rotate({tilt})">{"".join(out)}</g>'


def body(near):
    """Deel, sash and boots, from behind and from the right: a deel is closed on that side. `near`: how far the shoulder of the draw arm is taken back."""
    coat, dark, line, trim = (SILKEN[part] for part in ("coat", "dark", "line", "trim"))
    skirt = parts([(116, 198), (107, 236), (98, 280), (90, 312)], [(90, 312), (120, 322), (160, 321), (203, 308)], [(203, 308), (194, 268), (184, 232), (175, 198)], [(175, 198), (116, 198)])
    back = parts([(140, 117), (120 - near * .6, 124), (107 - near, 140), (108 - near * .6, 166), (112, 188), (115, 206)], [(115, 206), (146, 211), (177, 204)], [(177, 204), (182, 180), (184, 154), (178, 134), (164, 118)], [(164, 118), (152, 122), (140, 117)])
    folds = curve([(134, 214), (128, 250), (122, 298)]) + curve([(152, 214), (154, 256), (160, 300)])
    closing = ink(curve([(166, 122), (170, 144), (165, 166), (165, 196)]), line, 8) + ink(curve([(166, 122), (170, 144), (165, 166), (165, 196)]), trim, 4.4)
    sash = parts([(113, 190), (146, 198), (179, 189)], [(179, 189), (179, 208)], [(179, 208), (146, 217), (113, 209)], [(113, 209), (113, 190)])
    end = parts([(150, 212), (153, 240), (149, 268)], [(149, 268), (163, 266)], [(163, 266), (166, 240), (162, 212)], [(162, 212), (150, 212)])
    return (gutal(188, 338, .9) + gutal(108, 348) + shape(skirt, coat, line, fade(dark, 90, 326, 118, 230, .95), fade(dark, 120, 205, 126, 240, .8), wide=3.4)
            + inside(skirt, ink(curve([(84, 306), (120, 316), (160, 315), (210, 301)]), trim, 7), ink(curve([(84, 299), (120, 309), (160, 308), (210, 294)]), line, 1.8), ink(curve([(173, 208), (183, 250), (191, 330)]), line, 7) + ink(curve([(173, 208), (183, 250), (191, 330)]), trim, 3.8), ink(folds, line, 2.4)) + ink(skirt, line, 3.4)
            + shape(back, coat, line, fade(dark, 104, 206, 138, 150, .95), wide=3.4)
            + inside(back, flower(126 - near * .4, 163), closing) + blades(near)
            + shape(end, SILKEN["sash"], "#5a210a", fade(RUST, 158, 270, 156, 222, .9), wide=2.6) + shape(sash, SILKEN["sash"], "#5a210a", fade(RUST, 116, 214, 150, 196, .95), wide=3) + inside(sash, ink("M108 197Q146 206 184 196M108 203Q146 211 184 202", "#5a210a", 1.6)))


POSES = [   # how far the bow is drawn, the hand on the string, elbow and shoulder of the draw arm, how far that shoulder is back, tilt of the head, flight of the ribbons
    (0, (191, 107), (150, 158), (140, 140), 0, 0, 0), (.5, (173, 112), (118, 138), (132, 138), 2, 1, .05), (1, (152, 118), (91, 119), (130, 139), 5, 2, .1), (0, (100, 92), (86, 126), (128, 140), 6, 1, .75),
]


def archer(n):
    if n == 4:
        return lowered()
    drawn, hand, elbow, shoulder, near, tilt, blown = POSES[n]
    gx, gy = 207, 102
    picture, ends = bow(drawn)
    (ax, ay), (bx, by) = ((gx + x, gy + y) for x, y in ends)
    nock = (gx - 13, gy + 3) if n == 3 else (hand[0] + 5, hand[1] - 3)
    string = f"M{ax:.1f} {ay:.1f}L{nock[0]:.1f} {nock[1]:.1f}L{bx:.1f} {by:.1f}"
    out = [arm([(166, 138), (186, 121), (gx - 4, gy + 4)], (12, 9.4, 6.4), True, .1), put(gx, gy, picture), fist(gx, gy, 7), body(near), put(153, 92, head(tilt, blown))]
    out += [ink(string, "#2a1710", 2.6) + ink(string, "#f4e6c4", 1)]
    if n == 3:                                              # the string still hums
        out.append(ink(curve([(ax, ay), (nock[0] - 5, gy), (bx, by)]) + curve([(ax, ay), (nock[0] + 5, gy), (bx, by)]), "#f4e6c4", 1, 'opacity=".8"'))
    if n < 3:
        out.append(flying_arrow(nock, (gx + 17, gy - 5)))
    out += [put(121, 212, quiver(), turn=14), arm([shoulder, elbow, mix(elbow, hand, .88)], (15, 12.4, 7.4)), fist(*hand, 7.6)]
    return "".join(out)


def blades(near):
    """The shoulder blade, which comes out in the draw, and the furrow of the back."""
    return ink(curve([(112 - near * .6, 150), (118 - near * .4, 162), (131 - near * .2, 168 - near * .4), (142, 160 - near)]) + curve([(116, 176), (116.6, 184), (118, 190)]), SILKEN["line"], 2.4)


def flower(x, y):
    """A sign woven into the silk, as on every good deel."""
    tone = "#5e93cc"
    return ink(ring(x, y, 15, 17), tone, 2.2) + put(x, y + 1, horns(0, 0, 15, tone, 2.2), .8)


def lowered():
    picture, _ = bow(0)
    out = [arm([(168, 140), (186, 168), (200, 194)], (12, 9.6, 7), True, .3), put(204, 202, picture + ink("M-11-80V80", "#2a1710", 2.4), turn=24), fist(204, 202, 7.4, 30), body(0), put(153, 91, head(-5, .25))]
    return "".join(out) + put(121, 212, quiver(), turn=14) + arm([(127, 140), (108, 174), (120, 200)], (15, 12, 8)) + fist(122, 205, 7.6, 60)


# ---------- the target ----------
def sur(red, lying):
    """Plaited leather, filled hard. Upright one sees its side and a little of its top, lying its end."""
    light, middle, dark, line = ("#f07a54", "#db452d", "#8e1d12", "#430d08") if red else ("#f8dda8", "#e3b06a", "#9a5f30", "#4a2512")
    if lying:
        out = [shape(ring(30, 33, 21.5, 20.4), middle, line, fade(dark, 36, 56, 24, 22, .95), wide=3.4)]
        for k in range(10):                                 # the straps run from the rim into the middle, one over the other
            a = k / 10
            pad = curve([(30 + r * cos(a + t), 33 + r * .95 * sin(a + t)) for r, t in ((18.5, -.035), (18.5, .045), (13, .085), (8, .1), (8, .03), (13, 0))], True)
            out.append(shape(pad, light if k % 2 else middle, dark, wide=1.8))
        return "".join(out) + shape(ring(30, 33, 6.4, 6, 9), dark, line, wide=2.2)
    side = parts([(9, 19), (7.6, 34), (10, 49)], [(10, 49), (30, 54.6), (50, 49)], [(50, 49), (52.4, 34), (51, 19)], [(51, 19), (30, 25), (9, 19)])
    out = [f'<path d="{side}" fill="{dark}"/>']
    at = lambda angle, y: (30 + 22 * math.sin(math.radians(max(-90, min(90, angle)))), y + 5.6 * math.cos(math.radians(max(-90, min(90, angle)))))
    for level in range(6):                                  # straps that run up to the left and up to the right, one over the other
        for k in range(-3, 4):
            a, y = k * 36 + level % 2 * 18, 15 + level * 6.6
            out.append(shape(poly(at(a - 17, y + (1.6 if level % 2 else -.6)), at(a - 2, y - 6), at(a + 17, y - (.6 if level % 2 else -1.6)), at(a + 2, y + 6)), light if level % 2 else middle, dark, wide=1.5))
    knots = "".join(f"M{30 + 21 * cos(k / 14 + .02):.1f} {19 + 7 * sin(k / 14 + .02):.1f}L{30 + 14.6 * cos(k / 14 - .02):.1f} {19.2 + 4.4 * sin(k / 14 - .02):.1f}" for k in range(14))
    return inside(side, *out, grain(side, fade(dark, 60, 54, 30, 32, .9))) + ink(side, line, 3.4) + shape(ring(30, 19, 21.4, 7.2), light, line, wide=3.2) + ink(knots, dark, 1.7) + shape(ring(30, 19.4, 13.6, 4, 12), dark, line, wide=2.2)


# ---------- the judges ----------
def judge(who, n):
    up = (((-21, -48), (18, -48)), ((-33, -106), (30, -112)), ((-31, -112), (30, -106)))[n]
    lean = (0, -3, 4)[n]
    return put(75, 220, f'<g transform="skewX({-lean})">{small(0, 0, guest(FOLK[who], up, n > 0, nod=lean * 1.5), 1.6, 1.2)}</g>')


# ---------- the wind ----------
def pole(force, t):
    """`force` 0 to 2: how the silk hangs. It blows to the right."""
    fall, swing = (66, 32, 6)[force], (3, 6, 5)[force]
    def silk(long, start, shift, more=0):
        points, (x, y) = [], start
        for i in range(6):
            points.append((x, y))
            a = math.radians(fall + more - i * (3, 4, 1)[force] + swing * 3.4 * sin(t - i * .24 + shift))
            x, y = x + long / 5 * math.cos(a), y + long / 5 * math.sin(a)
        return points
    _, a, b, _, tip, _ = silk(64, (43, 34), .5)
    pennant = parts([(43, 23), (a[0], a[1] - 9), (b[0], b[1] - 6.4), tip], [tip, (b[0] - 2, b[1] + 6), (a[0] - 4, a[1] + 8), (43, 46)], [(43, 46), (43, 23)])
    wood = curve([(40, 250), (41, 170), (40, 90), (40, 20)])
    return (ground(40, 250, 26) + ribbon(silk(92, (42, 62), .3, 8), 17, SILK, INDIGO, "#174a70") + ink(wood, BROWN, 8.6) + ink(wood, "#d08a45", 4) + shape(pennant, "#d8452c", "#54150f", fade("#8e2318", *tip, 46, 28, .8), wide=2.8)
            + ribbon(silk(108, (42, 60), 0), 20, SKY, INDIGO, "#174a70") + shape(ring(40, 60, 7, 6.4, 9), SKY, INDIGO, wide=2.8) + shape(ring(40, 17, 5.6, 6.4, 9), OCHRE, BROWN, wide=2.8) + put(38, 252, tuft(0, 0, 30, 4), .5))


# ---------- arrows ----------
def arrow():
    d = "M16 20H176"
    head_ = parts([(166, 15.6), (178, 12.4), (189, 13.4)], [(189, 13.4), (191, 20), (189, 26.6)], [(189, 26.6), (178, 27.6), (166, 24.4)], [(166, 24.4), (166, 15.6)])
    return (ink(d, "#3a2218", 7.4) + ink(d, "#f0cf8e", 3.4) + put(12, 20, feathers(1.5)) + ink("M72 20H78M160 20H164", "#b8321f", 4.4) + shape(head_, CREAM, "#3a2218", fade("#b08a5a", 180, 30, 176, 14, .9), wide=2.8) + ink("M184 15V25", "#3a2218", 1.6) + ink("M12 20H18", "#3a2218", 7))


def shaft():
    # Three narrow vanes seen from the nock, the odd one red, so that nobody takes them for a bone.
    vane = "M-1.500-3L-2.700-15.500L0-17.500L2.700-15.500L1.500-3Z"
    return "".join(put(20, 20, shape(vane, tone, "#3a2218", wide=1.5), turn=turn) for turn, tone in ((0, "#c8402a"), (120, CREAM), (240, CREAM))) + '<circle cx="20" cy="20" r="3" fill="#f0cf8e" stroke="#3a2218" stroke-width="1.800"/>'


# ---------- the field ----------
def plants(n):
    stalks = lambda *tips: "".join(ink(curve([(45 + (x - 45) * .2, 62), (45 + (x - 45) * .55, (y + 62) / 2), (x, y)]), PINE, 4.4) + ink(curve([(45 + (x - 45) * .2, 62), (45 + (x - 45) * .55, (y + 62) / 2), (x, y)]), LEAF, 2) for x, y in tips)
    if n < 2:
        return small(45, 62, tuft(0, 0, 40, (3, 8)[n]), (1, .72)[n], .85)
    if n == 2:                                              # feather grass
        r, out = random.Random(6), []
        for i in range(5):
            x = 40 + i * 2.6
            knee, tip = (x + i * 4 - 6, 34 - r.uniform(0, 6)), (x + 6 + i * 6, 11 + abs(i - 1.4) * 5)
            out.append(ink(curve([(x, 62), (x - 1, 48), knee]), "#5f7238", 2.2) + f'<path d="{blade(knee, tip, 6, -5)}" fill="#faf3dc" stroke="#857a42" stroke-width="1.6" stroke-linejoin="round"/>')
        return "".join(out) + small(44, 62, tuft(0, 0, 40, 5), .42, .8)
    if n == 3:
        return stalks((30, 34), (47, 25), (62, 38)) + small(45, 62, tuft(0, 0, 40, 2), .4, .8) + edelweiss(30, 33, .72, 1) + edelweiss(47, 23, .84, 2) + edelweiss(63, 37, .66, 3)
    if n == 4:
        bloom = lambda x, y, a: put(x, y, "".join(put(0, 0, shape(ring(0, -5, 3.2, 4.6, 7), "#f6cf35", "#8a5a12", wide=1.6), turn=k * 72) for k in range(5)) + shape(ring(0, 0, 3, 3, 7), FLAME, "#8a5a12", wide=1.4), a)
        return stalks((28, 36), (44, 22), (61, 32), (53, 46)) + small(45, 62, tuft(0, 0, 40, 9), .4, .8) + bloom(28, 35, .9) + bloom(44, 20, 1) + bloom(62, 31, .95) + bloom(54, 46, .7)
    d = poly((22, 60), (25, 48), (36, 39), (50, 37), (62, 46), (67, 60))
    return (shape(d, "#9f9bb3", None) + inside(d, shape(poly((20, 52), (36, 39), (50, 37), (44, 47), (30, 52)), "#d3d0de", None), grain(d, fade(STONE, 60, 64, 40, 42, .9)), ink("M50 37L44 47L52 62M44 47L30 52", STONE, 1.8)) + ink(d, STONE, 3)
            + small(24, 62, tuft(0, 0, 40, 3), .28, .8) + small(66, 62, tuft(0, 0, 40, 7), .24, .8))


def field():
    wide, high = 1400, 300
    r = random.Random(21)
    sheet = f"M-20 9H{wide + 20}V{high + 20}H-20Z"
    base = shape(sheet, "#b9bb60", None, fade("#a9ae55", 0, 0, 0, high, .5, .5), fade("#86a046", 0, 230, 0, 70, .95), fade("#5f8038", 0, 360, 0, 150, .95), fade(GOLD, 0, 4, 0, 40, .8))
    lane = lambda k: parts([(700 - 3 * k, 9), (696 - 7 * k, 60), (694 - 34 * k, 160), (700 - 84 * k, 330)], [(700 - 84 * k, 330), (700 + 84 * k, 330)], [(700 + 84 * k, 330), (712 + 34 * k, 160), (703 + 7 * k, 60), (700 + 3 * k, 9)], [(700 + 3 * k, 9), (700 - 3 * k, 9)])
    worn = "".join(grain(lane(k), fade("#d8cb84", 700, 340, 700, 0, .26, .42)) for k in (1.15, .9, .65))
    blades, y = [], 24.0
    while y < high + 10:                                    # further down it is nearer: the strokes grow and stand apart
        k, d, x = (y - 8) / (high - 8), "", r.uniform(0, 26 + 70 * (y - 8) / (high - 8))
        while x < wide - 12:
            s = (3 + 17 * k) * r.uniform(.7, 1.25)
            if abs(x - 700) > 6 + 90 * k or r.random() < .25:
                d += f"M{x:.1f} {y + r.uniform(-3, 3) * (.3 + k):.1f}q{s * .5:.1f} {-s * .75:.1f} {s * 1.3:.1f} {-s * .15:.1f}"
            x += (26 + 70 * k) * r.uniform(.5, 1.7)
        blades.append(ink(d, "#6f8238" if k < .3 else "#46622e", 1.1 + 1.1 * k, f'opacity="{.4 + .2 * k:.2f}"'))
        y += 5 + 17 * k
    edge, x = "", 0.0
    while x < wide:
        s = r.uniform(3.2, 6.6)
        edge += f"M{x:.1f} 11q{r.uniform(-1.4, 1.4):.1f} {-s * .6:.1f} {r.uniform(-2.6, 2.6):.1f} {-s:.1f}"
        x += r.uniform(2.6, 6)
    return tile(wide, high, [base], [worn], *blades, ink(edge, "#7f8d43", 1.8))


# ---------- the medals ----------
def master():
    """The round is won: bow and arrow over the red sur, and a khadag."""
    picture, ((ax, ay), (bx, by)) = bow(.12)
    held = ink(f"M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}", "#2a1710", 2.6)
    long = ink("M-60 0H52", "#3a2218", 6) + ink("M-60 0H52", "#f0cf8e", 2.6) + put(-66, 0, feathers(1.05)) + shape(parts([(50, -3.4), (60, -6)], [(60, -6), (63, 0), (60, 6)], [(60, 6), (50, 3.4)], [(50, 3.4), (50, -3.4)]), CREAM, "#3a2218", wide=2.2)
    silk = ribbon([(104, 158), (78, 166), (56, 160), (34, 172), (16, 168)], 21, SILK, INDIGO, "#174a70") + ribbon([(96, 158), (122, 166), (144, 160), (166, 172), (184, 168)], 21, SKY, INDIGO, "#174a70")
    return (disc(RUST, (OCHRE, FLAME), "#f3bd5c", BROWN, spot("#fbe3a0", 100, 84, 62, 1), fade(FLAME, 100, 176, 100, 100, .9)) + put(112, 84, picture + held, .9, turn=-24) + put(98, 90, long, .98, turn=-24)
            + silk + put(100, 128, put(-30, -33, sur(True, False)), 1.12) + shape(ring(100, 162, 9, 7, 9), SKY, INDIGO, wide=2.8))


def row():
    """Not yet: the row still stands."""
    line = "#2b3f4a"
    sky = f'<path d="{FIELD}" fill="#8dbcbb"/>' + grain(FIELD, fade("#3f8f99", 100, 20, 100, 92, .95)) + peak(62, 100, 74, 52, "violet", 9, .2) + peak(140, 102, 88, 62, "holy", 2, .42) + mound([(16, 102), (60, 94), (110, 97), (150, 92), (190, 100)], 190, 3, creases=0, wide=3)
    tall = "".join(put(x, 146 - h * 29, small(-30, -54, sur(x == 100, False), 1, 1.25), .72) for x in (32, 66, 100, 134, 168) for h in (0, 1))
    mark = ink(curve([(20, 156), (100, 160), (180, 156)]), "#fbf4e2", 3.4)
    return disc("#94a6ae", ("#e3eaea", SKY), "#8dbcbb", line) + inside(FIELD, sky, ground(100, 144, 80), tall, mark) + ink(FIELD, line, 3.4)


def uukhai():
    """All three rounds: the old man sings."""
    back = f'<path d="{FIELD}" fill="#f6d99c"/>' + grain(FIELD, fade(FLAME, 100, 20, 100, 110, .9)) + mound([(16, 138), (60, 126), (110, 130), (190, 122)], 200, 3, creases=0, wide=3) + put(48, 142, ger(4), .11)
    man = small(100, 220, guest(FOLK["olive"], ((-35, -104), (32, -108)), True), 1.36, 1.1)
    return disc("#8a4a26", ("#e3b06a", "#c47a3a"), "#f3cf8e", BROWN) + inside(FIELD, back, man) + ink(FIELD, BROWN, 3.4)


LAYERS = {
    "archer": lambda: (300, 360, [archer(n) for n in range(5)]), "sur": lambda: (60, 60, [sur(red, lying) for lying in (False, True) for red in (False, True)]),
    "judge": lambda: (150, 230, [judge(who, n) for who in ("wine", "violet", "olive") for n in range(3)]), "pole": lambda: (170, 260, [pole(force, t) for force in range(3) for t in (0, .5)]),
    "arrow": lambda: (200, 40, arrow()), "shaft": lambda: (40, 40, shaft()), "tuft": lambda: (90, 70, [plants(n) for n in range(6)]), "field": field, "medal": lambda: (200, 200, [master(), row(), uukhai()]),
}

if __name__ == "__main__":
    (ROOT / "desktop" / "art" / "archery").mkdir(exist_ok=True)
    paint({f"archery/{name}": layer for name, layer in LAYERS.items()}, [f"archery/{name}" for name in sys.argv[1:]], 2, 2)
