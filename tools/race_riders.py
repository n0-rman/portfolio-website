#!/usr/bin/env python3
"""Paints the horses and riders of the Naadam race, in the manner of tools/paint.py: desktop/art/race/rider-0.webp to rider-5.webp, stand.webp.

    python tools/race_riders.py            all of it
    python tools/race_riders.py rider-0    only this one

A leap is eight pictures. The hind feet land one after the other (0 and 1), then the fore feet (3 and 4); in picture 7 no foot touches the
ground. A foot that stands is carried back by STEP from picture to picture, so the ground has to pass by at that pace.
Everything is drawn around the point on the ground under the middle of the horse, which runs to the right.
"""
import math, sys
from itertools import pairwise

from camp import HAIR, SKIN, cos, sin
from paint import BROWN, OCHRE, ROOT, SKY, SLATE, curve, curve_at, fade, grain, ink, inside, paint, parts, put, shape, spiral, spot

STEP, CANTER = 28, 18


# ---------- bones and what is on them ----------
def turned(p, angle, about=(0, 0)):
    c, s, x, y = math.cos(math.radians(angle)), math.sin(math.radians(angle)), p[0] - about[0], p[1] - about[1]
    return about[0] + x * c - y * s, about[1] + x * s + y * c


def hang(p, angle, long):
    """The other end of a bone that hangs from p: 0 straight down, 90 forward."""
    return p[0] + long * math.sin(math.radians(angle)), p[1] + long * math.cos(math.radians(angle))


def joint(a, b, first, second, way=1):
    """The knee between a and b, which bends forward; an elbow (-1) bends back. Bones that are too short grow."""
    x, y = b[0] - a[0], b[1] - a[1]
    far = math.hypot(x, y)
    grow = max(1, far / (first + second))
    down = ((first * grow) ** 2 - (second * grow) ** 2 + far * far) / 2 / far
    out = math.sqrt(max(0, (first * grow) ** 2 - down * down)) * way
    return a[0] + x / far * down + y / far * out, a[1] + y / far * down - x / far * out


def skin(bones, profile, front=(), back=()):
    """The outline of a limb: its front from the top down and its back from the bottom up, as smooth pieces. For each (bone, how far along it,
    how wide in front, how wide behind) there is a point on both sides; inside a fold the points fall away and the line gets a corner.
    `front`, `back`: points above the first bone."""
    long = [math.dist(a, b) for a, b in pairwise(bones)]
    ways = [((b[0] - a[0]) / n, (b[1] - a[1]) / n) for (a, b), n in zip(pairwise(bones), long)]
    bends = [0, *(math.atan2(p[0] * q[1] - p[1] * q[0], p[0] * q[0] + p[1] * q[1]) for p, q in pairwise(ways)), 0]
    sides = []
    for side, above in ((1, front), (-1, back)):
        runs = [[*above]]
        for i, t, *wide in profile:
            o, (dx, dy), (x, y) = wide[side < 0] * side, ways[i], bones[i]
            if t == 0 and i:                                # at a joint: half way between the bones
                fold = bends[i] * side < 0
                mx, my = dx + ways[i - 1][0], dy + ways[i - 1][1]
                o *= (min(1 / max(.3, math.cos(bends[i] / 2)), 1.8) if fold else 1) / math.hypot(mx, my)
                runs[-1].append((x + my * o, y - mx * o))
                if fold and abs(bends[i]) > .8:
                    runs.append([runs[-1][-1]])
            elif not any(bends[j] * side < 0 and s < abs(o) * math.tan(min(abs(bends[j]), 2.6) / 2) for j, s in ((i, t * long[i]), (i + 1, (1 - t) * long[i]))):
                runs[-1].append((x + dx * long[i] * t + dy * o, y + dy * long[i] * t - dx * o))
        sides.append(runs)
    return sides[0], [run[::-1] for run in sides[1][::-1]]


def closed(front, back):
    return parts(*front, [front[-1][-1], back[0][0]], *back)


def lock(points, wide, blunt=.55):
    """A lock of hair along a line: it starts at `blunt` of its width, swells and runs out in a tip."""
    up, low, n = [], [], len(points) - 1
    for i, (x, y) in enumerate(points[:-1]):
        a, b, k = points[max(0, i - 1)], points[i + 1], i / n
        half = wide / 2 * (blunt + (1 - blunt) * min(1, k * 2.4)) * min(1, (1 - k) * 1.9) / math.dist(a, b)
        up.append((x + (a[1] - b[1]) * half, y + (b[0] - a[0]) * half))
        low.append((x - (a[1] - b[1]) * half, y - (b[0] - a[0]) * half))
    return parts([*up, points[-1]], [points[-1], *low[::-1]])


def mass(shapes, fill, line, wide):
    """Shapes that lie over each other and share one outline."""
    return "".join(ink(d, line, wide * 2) for d in shapes) + "".join(f'<path d="{d}" fill="{fill}"/>' for d in shapes)


# ---------- the horse ----------
# for each picture of the leap: the body rises, its nose goes up, the croup tucks under; the neck above the level, the head below the level
LEAP = [(5, 1, 11, 41, 47), (1, 4, 7, 38, 43), (-1, 4, 1, 33, 38), (-2, 2, -6, 28, 34), (-2, -2, -7, 27, 35), (0, -4, -2, 31, 40), (4, -4, 5, 36, 45), (8, -2, 11, 40, 48)]
# a leg from the picture on in which its foot lands. As long as it stands: hoof tipped, pastern, cannon bone; then every bone from the top down
HIND = [(0, 46, 10), (0, 62, -10), (38, 8, -30), (6, -78, -38, -70), (38, -74, -22, -72), (60, -74, -3, -48), (70, -54, 12, -18), (72, -22, 22, 22)]
FORE = [(-4, 48), (0, 64), (38, 0), (-15, -75, -100), (15, -95, -125), (45, -72, -105), (64, -18, -48), (58, 42, 18)]
ELBOW = [(6, 0), (0, -3), (-5, -2), (-5, -1), (-1, -2), (4, -3), (8, -4), (9, -3)]
HIND_BONES, FORE_BONES = (24, 27, 23, 9), (26, 18, 9)
HIND_SKIN = [(1, .3, 7.4, 8.6), (1, .62, 5.4, 5.8), (1, .88, 4.2, 4.4), (2, 0, 4.7, 7), (2, .2, 4, 4.6), (2, .55, 3.3, 3.4), (2, .86, 3.5, 3.8), (3, 0, 3.8, 5.2), (3, .55, 3.4, 3.6), (3, 1, 4, 4.2)]
FORE_SKIN = [(0, .1, 8.4, 8), (0, .34, 7, 6.8), (0, .64, 5.4, 5.2), (0, .88, 4.7, 4.4), (1, 0, 5.2, 4.5), (1, .24, 4, 4.1), (1, .56, 3.3, 3.5), (1, .84, 3.5, 3.9), (2, 0, 3.9, 5.2), (2, .55, 3.4, 3.6), (2, 1, 4, 4.2)]


def trunk(rise, pitch, tuck):
    """Gives the place of a point of the body; `hind`: how far it belongs to the pelvis, which bends under the loin."""
    def at(x, y, hind=0.0):
        a = turned((x, y), -pitch, (8, -70))
        b = turned(turned((x + .35 * tuck, y), -tuck, (-18, -84)), -pitch, (8, -70))
        return a[0] + (b[0] - a[0]) * hind, a[1] + (b[1] - a[1]) * hind - rise
    return at


def bones(top, longs, angles, toe):
    """The joints of a leg from its top to the hoof, and how far the hoof is tipped, heel up. `toe`: where it stands, None in the air."""
    if toe is None:
        out = [top]
        for angle, long in zip(angles, longs):
            out.append(hang(out[-1], angle, long))
        return out, 45 - angles[-1]
    out = [turned((toe - 7.2, -9.6), angles[0], (toe, -3.6))]   # 3.6 above the line, because the trembling of the ink adds some
    for angle, long in zip(angles[1:], longs[::-1]):
        out.append(hang(out[-1], angle + 180, long))
    return [top, joint(top, out[-1], *longs[:2]), *out[::-1]], angles[0]


def leg(joints, tip, profile, front, back, coat, far, marks=""):
    """`front`, `back`: the points on the body where the leg grows out of it; the first of them gets no line."""
    fore, hind = skin(joints, profile, front, back)
    d = closed(fore, hind)
    out = [f'<path d="{d}" fill="{coat["far" if far else "coat"]}"/>', inside(d, marks) if marks else ""]
    knee, end = joints[-3], joints[-1]
    if "sock" in coat:                                      # white, or the dark points of a bay: from a little above or below the knee
        up, colour = coat["up"], coat["sock"][far]
        start = curve_at([knee, joints[-4 if up > 0 else -2]], abs(up))
        out.append(inside(d, ink(curve([start, *([knee] if up > 0 else []), *joints[-2:]]), colour, 17)) + (grain(d, spot(colour, *start, 15, 1)) if up < .1 and up > 0 else ""))
    low, high = max(y for _, y in joints), min(y for _, y in joints[1:])
    x, y = back[len(back) // 2]
    out += [grain(d, fade(coat.get("shade", coat["line" if far else "dark"]), 0, low, 0, high, .8)), "" if far else grain(d, spot(coat["dark"], x - 3, y + 7, 25, .95))]
    fore[0], hind[-1] = fore[0][1:], hind[-1][:-1]
    hoof = [turned((end[0] + x, end[1] + y), tip, end) for x, y in ((4, -1), (7.2, 6), (-4.6, 6), (-4.2, .6))]
    return "".join(out) + ink("".join(curve(run) for run in (*fore, *hind) if len(run) > 1), coat["line"], 2.8) + shape("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in hoof) + "Z", coat["hoof"], coat["line"], wide=2.4)


def hind_leg(at, angles, toe, coat, far, marks=""):
    joints, tip = bones(at(-32, -75, 1), HIND_BONES, angles, toe)
    (x, y), seat, calf = joints[1], at(-52, -71, 1), curve_at(joints[1:3], .3)
    return leg(joints, tip, HIND_SKIN, [at(-26, -86, .7), (x + 8, y)], [at(-42, -86, 1), at(-49, -80, 1), seat, ((seat[0] + calf[0]) / 2 - 7, (seat[1] + calf[1]) / 2 + 2)], coat, far, marks)


def fore_leg(at, angles, toe, elbow, coat, far, marks=""):
    x, y = at(29, -55)
    return leg(*bones((x + elbow[0], y + elbow[1]), FORE_BONES, angles, toe), FORE_SKIN, [at(38, -78), at(45, -62)], [at(18, -74), at(17, -56)], coat, far, marks)


def tail(root, t, coat, wind):
    """Tied in its middle with a strap for the race, so that the end spreads like a brush."""
    if wind:
        way = lambda k, side=0: (root[0] - 51.5 * k + side * .2, root[1] - (11 + 7 * cos(t - .95)) * math.sin(k * 2.4) + 30 * k ** 2.4 + 5 * k * sin(t - k * .6) + side * max(0, k - .45) * 1.9)
    else:
        way = lambda k, side=0: (root[0] - 13 * math.sin(k * 2.2) + side * max(0, k - .45) * 1.1, root[1] - 5 * math.sin(k * 5) + 56 * k ** 1.15 - abs(side) * .3)
    hair = [lock([way(k) for k in (0, .1, .2, .3, .4, .47)], 14), *(lock([way(.46 + (far - .46) * k, side) for k in (0, .22, .45, .7, 1)], 9.5) for side, far in ((-9, .93), (10, .95), (4, 1.03), (-3, 1)))]
    strands = "".join(curve([way(k, side) for k in ks]) for side, ks in ((-3, (.6, .72, .86)), (4, (.6, .74, .9)), (0, (.08, .2, .32))))
    (ax, ay), (bx, by) = way(.41), way(.49)
    strap = put(*way(.45), ink("M0-4.6V4.6", coat["hair"], 6) + ink("M0-4.6V4.6", coat["tack"], 2.6), turn=math.degrees(math.atan2(by - ay, bx - ax)))
    return mass(hair, coat["mane"], coat["hair"], 2.4) + ink(strands, coat["hair"], 1.5) + strap


def mane(crest, t, coat, wind):
    """Trimmed for the race: a short brush that stands along the neck, from the head down; the wind of the ride ripples through it."""
    n = 7
    along, edge, foot = [curve_at(crest, i / n) for i in range(n + 1)], [], []
    for i, ((ax, ay), (bx, by)) in enumerate(pairwise(along)):
        long = math.dist((ax, ay), (bx, by))
        nx, ny, high, lean = (ay - by) / long, (bx - ax) / long, 9.6 - .34 * i, (3.4 + 1.8 * sin(t - .09 * i)) * wind
        tip = ax + nx * high - lean, ay + ny * high + lean * .35
        edge += [[edge[-1][-1] if edge else (ax + 2, ay - 1), ((ax + tip[0]) / 2 + nx * 2.4 + 1.4, (ay + tip[1]) / 2 + ny * 2.4), tip], [tip, (bx + nx * high * .62 - lean * .2, by + ny * high * .62)]]
        foot.append((ax - nx * 2.4, ay - ny * 2.4))
    d = parts(*edge, [edge[-1][-1], along[-1]], [along[-1], *foot[::-1]], [foot[0], edge[0][0]])
    x, y = along[5]
    return shape(d, coat["mane"], coat["hair"], fade(coat["hair"], x, y, x - 5, y - 7, .5), wide=2.2)


def skull(coat):
    """The head with its bridle. It hangs from 0, 0 behind the ears and points along x."""
    fill, dark, line = coat["coat"], coat["dark"], coat["line"]
    face = [(1, 0), (8, -2.4), (14, -2.8), (22, -.6), (30, 1.4), (36, 2.2), (41, 4), (43.4, 8), (42.4, 12.4), (39, 14), (37, 16.4), (32.5, 17), (28, 14.2), (21, 16), (13, 21.5), (5, 22.5), (-1, 18.5), (-2.5, 10)]
    d = curve(face, True)
    blaze = curve([(7, -4), (15, -4), (24, -2), (33, 0), (44, 3), (46, 11), (39, 9), (30, 5), (21, 3.4), (13, 2)], True)
    return (f'<path d="{d}" fill="{fill}"/>' + (inside(d, f'<path d="{blaze}" fill="{coat["white"]}"/>') if "white" in coat else "") + grain(d, fade(dark, 18, 23, 14, 4, .85)) + grain(d, spot(dark, 42, 11, 13, .95)) + ink(curve(face[:-1]), line, 2.8)
            + shape(curve([(10, 4.6), (13.6, 1.4), (17.4, 4.2), (13.8, 6.8)], True), HAIR, None) + ink("M9 4Q13 -1.2 18 3", coat.get("lid", line), 2) + ink("M38.4 6.4q2.4 1.2 1 4", line, 2.6) + ink("M39 13.4Q35 12.2 32 13", line, 2)
            + ink(curve([(3, 0), (5, 8), (6, 18)]) + curve([(5.4, 11), (19, 12), (34, 12.6)]) + "M26.6 .4L29 14", coat["tack"], 2.3) + f'<circle cx="34.5" cy="12.8" r="2.1" fill="{OCHRE}" stroke="{line}" stroke-width="1.4"/>')


def forelock(t, coat, wind):
    """Tied up into a little fountain of hair."""
    tips = [(x + (2 * sin(t) - 2.6) * wind * k, y) for x, y, k in ((-8, -11, 1), (-4.4, -15.4, .9), (.4, -17, .7), (4.6, -14.6, .5))]
    return mass([lock([(0, -2), (x * .2, -6), (x * .62, y * .74 - 1), (x, y)], 5, .7) for x, y in tips], coat["mane"], coat["hair"], 2) + ink("M-2.4-4.6L2.6-4.2", coat["hair"], 4.6) + ink("M-2-4.6L2.2-4.2", coat["tack"], 2)


def horse(coat, pose, t, legs, wind):
    """The picture, then where the rider finds a place on the body, a place along the neck, and the bit."""
    *body, up, down = pose
    at, fill, dark, line = trunk(*body), coat["coat"], coat["dark"], coat["line"]
    (bx, by), a = at(34, -80), math.radians(up)
    neck = lambda k, side: (bx + 44 * k * math.cos(a) - side * math.sin(a), by - 44 * k * math.sin(a) - side * math.cos(a))
    crest = [at(10, -89.5), at(20, -94), neck(.36, 16.5), neck(.7, 14.5), neck(1, 11)]
    d = parts([at(-49, -80, 1), at(-44, -87.5, 1), at(-34, -92, 1), at(-20, -90, .55), at(-4, -87.5, .1), *crest], [crest[-1], neck(.98, -9)],
              [neck(.98, -9), neck(.55, -14), at(48, -73), at(50, -64), at(45, -55), at(35, -48), at(20, -46), at(2, -48, .1), at(-12, -53, .35), at(-24, -60, .7)], [at(-24, -60, .7), at(-36, -68, 1), at(-49, -80, 1)])
    far_hind, near_hind, far_fore, near_fore = legs
    marks = "".join(f'<path d="{curve([at(*p) for p in patch], True)}" fill="{coat["white"]}"/>' for patch in coat.get("patches", ()))
    (tx, ty), belly = crest[-1], at(0, -42)[1]
    on_head = lambda x, y: turned((tx + x, ty + y), down, (tx, ty))
    ear = lambda x, tone, turn: put(*on_head(x, 0), shape(parts([(-3, 2), (-3.4, -5), (.6, -12)], [(.6, -12), (3.4, -5), (2.6, 2)]), tone, line, wide=2.2), turn=turn - 24 * wind)
    # the felt that serves as a saddle, and its girth
    girth = curve([at(9, -70), at(12, -58), at(12.6, -46.4)])
    felt = parts([at(-16, -90, .2), at(-2, -91), at(14, -93)], [at(14, -93), at(19, -82), at(17, -71)], [at(17, -71), at(2, -68), at(-15, -72, .2)], [at(-15, -72, .2), at(-19, -81, .2), at(-16, -90, .2)])
    out = [hind_leg(at, *far_hind, coat, True), fore_leg(at, *far_fore, coat, True), tail(at(-45, -83, 1), t, coat, wind),
           f'<path d="{d}" fill="{fill}"/>', inside(d, marks) if marks else "", grain(d, fade(dark, 0, belly, 0, belly - 34, .95)), grain(d, fade(dark, *neck(.7, -14), *neck(.62, 4), .75)), ink(d, line, 3),
           hind_leg(at, *near_hind, coat, False, marks), fore_leg(at, *near_fore, coat, False, marks),
           mane([curve_at(crest[::-1], .03 + k * .16) for k in range(6)], t, coat, wind), ear(4.4, dark, 12), put(tx, ty, skull(coat), turn=down), put(*on_head(9.4, -1.8), forelock(t, coat, wind)), ear(1, fill, 0),
           ink(girth, line, 6) + ink(girth, coat["tack"], 2.8), shape(felt, coat["felt"], BROWN, fade(BROWN, *at(0, -66), *at(0, -88), .6), wide=2.8),
           inside(felt, ink(curve([at(15, -74.4), at(2, -71.8), at(-15, -75.4, .2)]), coat["trim"], 2.2), ink(curve([at(16, -80), at(2, -77.4), at(-17, -81, .2)]), coat["trim"], 2.2, 'stroke-dasharray=".1 4.6"'))]
    return "".join(out), at, neck, on_head(34.5, 12.8)


# ---------- the rider ----------
def sleeve(shoulder, hand, dress, far):
    front, back = skin([shoulder, joint(shoulder, hand, 12.5, 12.5, -1), hand], [(0, -.26, 2.2, 2.2), (0, 0, 4.5, 4.5), (0, .5, 4.3, 4.3), (1, 0, 3.8, 4), (1, .5, 3.5, 3.7), (1, .78, 3.3, 3.4)])
    return shape(closed(front, back), dress["dark" if far else "silk"], dress["line"], fade(dress["dark"], hand[0], hand[1] + 4, *shoulder, .8), wide=2.4) + ink("M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*front[-1][-1], *back[0][0]), dress["trim"], 2.2)


def sign(kind, colour, line):
    """What the child wears on the back: a bird or a running horse, because it is fast; a butterfly, because the child is light; the horns of the felt rugs."""
    if kind == "bird":
        return f'<path d="M10-2Q7-4.6 4.6-2.6L3-2Q1-7.4-3.6-9.4Q-3.4-4.6-2-.6Q-6-.4-10 3.4L-5.6 2.8Q-6 5-7.6 7Q-3 5.6-1.4 3.4Q4.4 4.4 6.4-1Z" fill="{colour}"/>'
    if kind == "butterfly":
        return "".join(put(x, y, f'<ellipse rx="{a}" ry="{b}" fill="{colour}"/>', turn=turn) for x, y, a, b, turn in ((-4, -2.8, 4.6, 3.1, 40), (4, -2.8, 4.6, 3.1, -40), (-3, 3.4, 3.3, 2.3, -40), (3, 3.4, 3.3, 2.3, 40))) + ink("M0-4V5", line, 1.6)
    if kind == "horse":
        return (ink("M-4.4-1L1.6-1.6", colour, 5) + ink("M1.2-2.4L3.8-6.8", colour, 3.4) + ink("M3.8-7L7.2-4.8", colour, 2.6)
                + ink("M-4.8.2L-7.2 2.4L-8.8 6.2M-3.8.8L-4.2 4L-6.2 7.2M2.2.2L5.6 1.6L6.8 5.2M1.6.8L3.2 4L5.2 6.8M-6.2-2Q-8.8-4.2-9.8-.4", colour, 1.9))
    horns = "".join(lock(spiral(4.2 * way, -1.6, 4.6, start=math.pi if way > 0 else 0, way=way)[:10], 3.4, 1) for way in (1, -1))
    return f'<path d="{horns}M-1.6-2.6H1.6L1.3 3.4L3.6 8H-3.6L-1.3 3.4Z" fill="{colour}"/>'


def child(dress, t, wind):
    """The head, from the neck up, looking to the right."""
    silk, trim, line, soft = dress["silk"], dress["trim"], dress["line"], "#8f4c2a"
    flying = lambda y, long, drop: [(-9 - long * q, y + drop * q + 3.4 * q * sin(t - .35 * q)) if wind else (-9 - 6 * math.sin(q * 2.2), y + long * q) for q in (0, .3, .65, 1)]
    face = curve([(-7, -13), (-7, -4), (-2, .8), (5, 1.6), (9, -1.4), (9.6, -5), (11.4, -7), (9.8, -10), (9.4, -16), (0, -20), (-6, -17)], True)
    shell = parts([(11, -13.6), (9.6, -20), (4, -25), (-4, -25), (-10.6, -20), (-12.6, -12), (-10.6, -4.6)], [(-10.6, -4.6), (-6, -5), (-3.4, -10.6), (3, -13), (11, -13.6)])
    peak = parts([(7.6, -17), (14, -17), (19, -13.4)], [(19, -13.4), (13, -12.4), (6.6, -12.8)], [(6.6, -12.8), (7.6, -17)])
    braid = curve(flying(-5, 20, 6))
    hair = ink(braid, HAIR, 5.6) + ink(braid, "#6b4636", 1.6, 'stroke-dasharray="1.6 3"') + put(*flying(-5, 20, 6)[-1], f'<circle r="2.4" fill="{trim}"/>') if dress["braid"] else shape(curve([(-9, -8), (-9.4, -2), (-6, 1), (-4, -4)], True), HAIR, None)
    return (hair + ink("M0 3V-3", soft, 8.4) + ink("M0 3V-3", SKIN, 5) + mass([lock(flying(y, 17, drop), 4.6, .8) for y, drop in ((-8, -4), (-6.6, 3))], trim, line, 1.7)
            + shape(face, SKIN, soft, spot("#c9472c", 2.4, -4, 4.8, .85), wide=2) + shape(curve([(-3.8, -8.4), (-1, -8), (-1, -4), (-3.6, -4)], True), SKIN, soft, wide=1.5) + ink("M-2.6-3.4Q-1.4-.4 1.4 1.2", line, 1.2)
            + f'<ellipse cx="5.8" cy="-7.4" rx="1.6" ry="2.2" fill="{HAIR}"/>' + ink("M5-2.4Q6.8-1 8.6-3", BROWN, 1.5) + shape(shell, silk, line, fade(dress["dark"], -10, -4, 2, -20, .9), wide=2.4) + ink("M0-25Q-4-18-3.4-11", line, 1.6)
            + shape(peak, trim, line, wide=2) + ink("M-10-6L-6.4-6.6L-4.2-11.4L3-14.2L7-14.8", trim, 1.7) + f'<circle cx="0" cy="-26" r="2" fill="{trim}" stroke="{line}" stroke-width="1.6"/>')


def ride(who, pose, t, legs, lean, seat=0.0, wind=1):
    """Horse and rider. `wind`: 1 in the gallop, 0 at the start, where everything hangs down."""
    coat, dress = COATS[who], DRESS[who]
    picture, at, neck, bit = horse(coat, pose, t, legs, wind)
    silk, dark, line, seam = dress["silk"], dress["dark"], dress["line"], dress["seam"]
    x, y = at(-2, -98 - seat)
    body = lambda a, b: (x + turned((a, b), lean)[0], y + turned((a, b), lean)[1])
    fist = lambda p: put(*p, f'<circle r="3.5" fill="{SKIN}" stroke="{BROWN}" stroke-width="2"/>')
    # the far hand holds the reins
    hold = neck(.12 + .28 * wind, 21)
    out = [picture, sleeve(body(4, -24), hold, dress, True), ink(curve([bit, (bit[0] - 20, bit[1] + 4), ((bit[0] + hold[0]) / 2 - 4, (bit[1] + hold[1]) / 2 + 5), hold]), coat["rein"], 2.2), fist(hold)]
    knee, (ax, ay) = at(23, -91), at(13, -70)
    trousers = closed(*skin([(x, y), knee, (ax, ay)], [(0, .55, 6, 7.4), (0, .84, 5.2, 6.2), (1, 0, 5.4, 6), (1, .4, 4.8, 5.4), (1, 1, 4, 4.2)], [body(8, -4), (x + 7, y - 3.6)], [body(-8, -4), (x - 10.4, y - 1), (x - 9.6, y + 5.4), (x - 3, y + 8.4)]))
    boot = parts([(4, -2), (5, 3.6), (11, 5), (14.6, 4)], [(14.6, 4), (13, 9), (-4.6, 9.4)], [(-4.6, 9.4), (-4.4, -2)], [(-4.4, -2), (4, -2)])
    out += [put(ax, ay, ink("M4-4V11M0 11.4H9", HAIR, 4.4) + ink("M4-4V11M0 11.4H9", SLATE, 1.6) + shape(boot, "#6a3a22", HAIR, wide=2.2)), shape(trousers, silk, line, fade(dark, ax, ay + 6, ax + 8, ay - 18, .9), fade(dark, x - 8, y + 9, x + 2, y - 2, .8), wide=2.4)]
    # over the silk shirt the padded vest
    vest = parts([(-8.6, -.4), (-10.4, -9), (-10.6, -18), (-7.4, -25), (-3.6, -28.2)], [(-3.6, -28.2), (3.6, -27.6)], [(3.6, -27.6), (8, -21), (9, -12), (8.6, -1)], [(8.6, -1), (0, 1.8), (-8.6, -.4)])
    quilt = "".join(curve([(-14, y - 1.4), (-2, y + 1), (12, y - 1.4)]) for y in (-5.6, -12.6, -19.6))
    out.append(put(x, y, ink("M-2.8-28.8Q1-26.6 4.4-28.2", line, 6.6) + ink("M-2.8-28.8Q1-26.6 4.4-28.2", silk, 3) + shape(vest, dress["vest"], seam, fade(seam, 0, 4, 3, -18, .7), wide=2.6)
                   + inside(vest, ink(quilt, seam, 1.4, 'opacity=".6"')) + put(-3.6, -12.6, sign(dress["sign"], silk, seam), .92, turn=-lean), turn=lean))
    out.append(put(*body(1.6, -29.6), child(dress, t, wind), turn=(8 + 3 * cos(t - .4)) * wind))
    # the near hand holds the tashuur still, along the thigh
    hand = at(26 + 7 * wind, -102 - 1.5 * wind)
    ex, ey = hand[0] - 43, hand[1] + 8
    stick, strap = f"M{hand[0] + 6:.1f} {hand[1] - 1:.1f}L{ex:.1f} {ey:.1f}", curve([(ex, ey), (ex - 6, ey + 2 * sin(t)), (ex - 12, ey - 1 - 2 * sin(t)), (ex - 18, ey + 2 + 2 * sin(t - .2))])
    return "".join(out) + ink(strap, HAIR, 2) + ink(stick, HAIR, 4.8) + ink(stick, "#d08a45", 2.2) + sleeve(body(.6, -23.4), hand, dress, False) + fist(hand)


def footfall(i, slow=False):
    """The four legs in picture i of the leap: far and near hind leg, far and near foreleg."""
    step = CANTER if slow else STEP
    def foot(table, lands, toe):
        p = (i - lands) % 8
        if p > 2:
            return (table[p][0] * (.8 if slow else 1), *table[p][1:]), None
        return (*table[p][:2], *(a * step / STEP for a in table[p][2:])), toe - STEP + step - step * p
    return foot(HIND, 0, -1), foot(HIND, 1, 3), (*foot(FORE, 3, 65), ELBOW[i - 3]), (*foot(FORE, 4, 69), ELBOW[i - 4])


def leap(who, i, slow=False):
    """Picture i of the leap. `slow`: of the canter, which is shorter and lower; the neck is up and the child sits."""
    (rise, pitch, tuck, up, down), legs = LEAP[i], footfall(i, slow)
    if slow:
        return ride(who, (rise * .5, pitch, tuck * .6, up + 10, down + 6), i / 8, legs, 17 + 4 * cos(i / 8 - .42), .6 * cos(i / 8 - .5), .55)
    return ride(who, LEAP[i], i / 8, legs, 38 + 5 * cos(i / 8 - .42), 1.5 * cos(i / 8 - .5))


def trip(who):
    """A foot in a hole: the forelegs fold, the nose goes down, the child sits back."""
    legs = ((0, 40, -26), -38), ((0, 48, -18), -20), ((52, -64, -96), None, ELBOW[0]), ((34, -84, -112), None, ELBOW[3])
    return ride(who, (-13, -17, 6, 16, 44), 0, legs, 6, 0, .7)


def stand(who):
    """Before the start: on four feet, the head up. No two stand alike."""
    up, back, front = ((50, 0, 0), (45, 3, -2), (54, -4, 2), (47, -2, 3), (51, 5, -4), (43, 1, 1))[who]
    return ride(who, (1, 0, 0, up, up * .5 + 29), 0, (((0, 40, 0), -14 - back), ((0, 40, -4), -31 + back), ((0, 40), 49 - front, (3, -5)), ((0, 40), 38 + front, (0, -5))), 14, wind=0)


# `sock`: the colour of the lower leg, near and far, which begins `up` of a bone above the knee (or under it, below 0); `shade`: what it is sprayed with
WHITE, WHITE_FAR, GREYED = "#f4ead6", "#cbbea1", "#a68a68"
COATS = [
    dict(coat="#f1e8d4", dark="#a99f8a", far="#c2b79f", line="#4f3f35", mane="#8e97a0", hair="#434449", hoof="#6b5c4e", tack="#8e2f24", rein="#5a2413", felt="#c4532c", trim=OCHRE),
    dict(coat="#cf6a30", dark="#8a3514", far="#9c4319", line="#541f0c", mane="#e0a457", hair="#8a4a1c", hoof="#4a2f22", tack="#4a1a10", rein="#3a140c", felt="#efe2c0", trim="#b8321f", white=WHITE, sock=(WHITE, WHITE_FAR), up=-.45, shade=GREYED),
    dict(coat="#4d4143", dark="#1f1718", far="#322829", line="#171011", mane="#2c2224", hair="#0f0a0b", hoof="#6b5c50", tack="#d9a03a", rein="#e2b35e", felt="#7a8a4a", trim="#f0d9a0", lid="#a08c80"),
    dict(coat="#a2552a", dark="#5a2813", far="#6e3418", line="#33150b", mane="#33221e", hair="#160c0a", hoof="#4a3a30", tack="#33150b", rein="#2a120a", felt="#e6b13c", trim="#9c3a1c", sock=("#66493c", "#231512"), up=.06, shade="#2a1712"),
    dict(coat="#e0b469", dark="#9a6c30", far="#b0823f", line="#573313", mane="#5a3a24", hair="#2f1b10", hoof="#3f2a1e", tack="#7a2c1c", rein="#4a2010", felt="#8e2f24", trim="#f0c65a", sock=("#8a6038", "#4d301b"), up=.06, shade="#4a2d18"),
    dict(coat="#a4552a", dark="#6a2f14", far="#7a3c1c", line="#3f1a0c", mane="#5e2f1a", hair="#2c130a", hoof="#5b4636", tack="#33422a", rein="#2c130a", felt="#4d6b3a", trim="#f0d080", white=WHITE, sock=(WHITE, WHITE_FAR), up=.55, shade=GREYED,
         patches=[[(20, -100), (32, -98), (36, -84), (44, -76), (52, -66), (40, -58), (28, -62), (22, -74), (12, -82)], [(-8, -94, .1), (-2, -76), (4, -60), (2, -40), (-16, -44, .4), (-26, -54, .7), (-18, -66, .5), (-26, -78, .7), (-20, -94, .6)]]),
]
DRESS = [
    dict(silk=SKY, dark="#174a70", line="#102f4a", vest="#efb03c", seam="#7a4312", trim=OCHRE, sign="bird", braid=False),
    dict(silk="#f4c430", dark="#c07a18", line="#5f3408", vest="#c93a2a", seam="#5e1512", trim="#d8452c", sign="butterfly", braid=True),
    dict(silk="#d63f2e", dark="#85201d", line="#43100f", vest="#f7ecd2", seam="#7a5f3c", trim="#f7ecd2", sign="horse", braid=False),
    dict(silk="#3f9b57", dark="#1f5c3a", line="#11331f", vest="#f2dfa8", seam="#6d5a26", trim="#f4d35e", sign="horns", braid=False),
    dict(silk="#8156b0", dark="#492f72", line="#26153f", vest="#f0a8a0", seam="#7a2c3c", trim="#f4b8ae", sign="butterfly", braid=True),
    dict(silk="#f07d26", dark="#a94413", line="#511d07", vest="#3a6b4c", seam="#143024", trim="#fbf0d4", sign="bird", braid=False),
]

LAYERS = {f"rider-{n}": lambda n=n: (230, 190, [put(108, 178, what) for what in (*(leap(n, i, slow) for slow in (False, True) for i in range(8)), trip(n))]) for n in range(6)}
LAYERS["stand"] = lambda: (230, 190, [put(108, 178, stand(n)) for n in range(6)])

if __name__ == "__main__":
    (ROOT / "desktop" / "art" / "race").mkdir(exist_ok=True)
    paint({f"race/{name}": layer for name, layer in LAYERS.items()}, [f"race/{name}" for name in sys.argv[1:]], 2, 2)
