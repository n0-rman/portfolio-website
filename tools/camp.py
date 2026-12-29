#!/usr/bin/env python3
"""Paints the camp by the river and the people in it, in the manner of tools/paint.py: desktop/art/camp/*.webp.

    python tools/camp.py             all of it
    python tools/camp.py ger wash    only these

Somebody who works or walks is drawn frame by frame. A figure is 110 high, looks to the left and stands on y = 0.
"""
import math, random, sys

from paint import (BROWN, CREAM, DEEP, FLAME, OCHRE, RUST, SKY, SLATE,
                   curve, fade, grain, ink, inside, paint, parts, put, shape, spot, tuft)

FELT, WOOD, SKIN, HAIR = "#f7f0de", "#b8692c", "#dfa070", "#2a1b18"
sin, cos = lambda t: math.sin(math.tau * t), lambda t: math.cos(math.tau * t)


# ---------- people ----------
def limb(points, wide, fill, line):
    d = curve(points)
    return ink(d, line, wide + 5) + ink(d, fill, wide)


def bent(a, b, long, way):
    """Shoulder, elbow, hand: the elbow of an arm whose halves are `long`."""
    x, y = b[0] - a[0], b[1] - a[1]
    far = math.hypot(x, y) or 1
    out = math.sqrt(max(0, long * long - far * far / 4)) * way
    return [a, ((a[0] + b[0]) / 2 - y / far * out, (a[1] + b[1]) / 2 + x / far * out), b]


def boot(x, y):
    return shape(parts([(x + 6, y - 17), (x + 7, y)], [(x + 7, y), (x - 10, y)], [(x - 10, y), (x - 15, y - 6), (x - 6, y - 8), (x - 6, y - 17)], [(x - 6, y - 17), (x + 6, y - 17)]),
                 "#4a2a1c", HAIR, wide=2.6)


def buryat_side(tone, line):
    """The hat of the Buryats on a head that looks to the left: a sewn crown, a black velvet brim turned up, a red tassel."""
    crown = parts([(-12, -9), (-6, -23), (1, -38)], [(1, -38), (8, -23), (13, -9)], [(13, -9), (-12, -9)])
    return (shape(crown, tone, line, wide=2.6) + inside(crown, *(ink(f"M-13 {-y}Q0 {4 - y} 14 {-y}", "#f8e9c8", 1.4) for y in (14, 20, 26))) + ink("M-1-36L-9-16M1-36V-15M3-36L10-16", "#c4392c", 2.6)
            + shape(parts([(-18, -15), (0, -9), (18, -16)], [(18, -16), (14, -3)], [(14, -3), (0, -4), (-14, -2)], [(-14, -2), (-18, -15)]), "#26222a", line, wide=2.4) + f'<circle cx="1" cy="-40" r="3.3" fill="#e8b13c" stroke="{line}" stroke-width="1.8"/>')


def glasses(eyes, y, ear):
    """Large thin frames over the `eyes`, from left to right, and curls on the forehead; `ear`: where the frame ends."""
    left = eyes[0] - 5
    curls = "".join(f'<circle cx="{left + (ear - left) * k / 4:.1f}" cy="{y - 6.4 - k % 2:.1f}" r="3.2" fill="{HAIR}"/>' for k in range(5))
    return curls + ink("".join(f"M{x - 4.8} {y}a4.8 4.8 0 1 0 9.6 0a4.8 4.8 0 1 0 -9.6 0" for x in eyes) + "".join(f"M{a + 4.8} {y - 1}H{b}" for a, b in zip(eyes, [*(x - 4.8 for x in eyes[1:]), ear], strict=True)), "#26222a", 1.7)


def head(who, x, y, nod):
    out = []
    if who["kind"] == "woman":                              # a scarf, tied at the neck
        tied = "".join(shape(curve([(9, 7), (20, a), (25, a + 7), (14, 12)], True), who["head"], who["line"], wide=2.6) for a in (5, 12))
        out = [tied, shape(curve([(-11, -2), (-10, 8), (-2, 12), (8, 9), (11, -2), (4, -11), (-6, -11)], True), SKIN, who["line"], wide=2.8),
               shape(curve([(-11, -7), (-2, -15), (9, -12), (14, -1), (10, 11), (2, 13), (4, 2), (0, -5)], True), who["head"], who["line"], fade(who["line"], 14, 6, 2, -6, .6), wide=2.8)]
    else:
        out = [shape(curve([(-11, -2), (-10, 8), (-2, 12), (8, 9), (11, -2), (4, -11), (-6, -11)], True), SKIN, who["line"], wide=2.8)]
        out.append(shape(curve([(-3, -10), (9, -11), (14, -1), (10, 9), (5, 8), (4, -1), (-2, -5)], True), HAIR, None))
        if who["kind"] == "man":                            # pointed hat with a fur brim
            out += [shape(parts([(-12, -8), (-6, -17), (1, -28)], [(1, -28), (8, -18), (13, -8)], [(13, -8), (-12, -8)]), who["head"], who["line"], wide=2.6),
                    shape(curve([(-15, -8), (0, -13), (15, -9), (14, -3), (0, -6), (-14, -2)], True), "#7a4a28", HAIR, wide=2.4), f'<circle cx="1" cy="-29" r="3" fill="{RUST}"/>']
        elif who["kind"] == "buryat":
            out.append(buryat_side(who["head"], who["line"]))
        else:                                               # a child: two tails with ribbons
            out += [shape(curve([(-12, -6), (-3, -15), (8, -13), (13, -5), (2, -7)], True), HAIR, None),
                    shape(curve([(10, -10), (19, -15), (23, -5), (17, 1), (12, -3)], True), HAIR, None), shape(curve([(9, -12), (14, -13), (14, -6), (9, -5)], True), who["head"], None)]
    out += [f'<circle cx="-5" cy="-1" r="1.9" fill="{HAIR}"/>', grain(curve([(-6, 1), (0, 3), (-3, 8), (-8, 6)], True), spot("#c9472c", -3, 5, 6, .9)), ink("M-8 6Q-6 8-3 7", who["line"], 1.8)]
    if who.get("glasses"):
        out.append(glasses((-5,), -1, 9))
    return put(x, y, "".join(out), 1.22 if who["kind"] == "child" else 1, turn=nod)


def person(who, hands, feet=((-7, 0), (8, 0)), hip=(0, -46), lean=0, nod=0, low=False, elbow=1, near="", far="", over=""):
    """`hands` and `feet`: the near one, then the far one. `low`: on the knees. `near`, `far`: what the hands hold, drawn at the hand;
    `over`: what is drawn over everything but the near arm."""
    line, coat, dark = who["line"], who["coat"], who["dark"]
    lx, ly = math.sin(math.radians(lean)), math.cos(math.radians(lean))
    up = lambda high, side=0: (hip[0] - lx * high + ly * side, hip[1] - ly * high - lx * side)
    arm = lambda i, side, fill: limb(bent(up(33, side), hands[i], 19, elbow), 10, fill, line) + f'<circle cx="{hands[i][0]:.1f}" cy="{hands[i][1]:.1f}" r="4.8" fill="{SKIN}" stroke="{line}" stroke-width="2.4"/>'
    a, b, c, d = up(36, -9), up(1, -12), up(1, 12), up(36, 9)
    if low:
        front, back, hem = hip[0] - 25, hip[0] + 25, 0
    else:
        xs = [feet[0][0], feet[1][0]]
        front, back, hem = min(-15, min(xs) - 7), max(16, max(xs) + 6), -13
    robe = parts([a, b, (front, hem)], [(front, hem), ((front + back) / 2, hem + 4), (back, hem)], [(back, hem), c, d], [d, up(41), a])
    out = [put(*hands[1], far), arm(1, 1, dark)]
    if not low:
        for foot, side in ((feet[1], 5), (feet[0], -4)):
            out.append(limb([(hip[0] + side, hip[1] + 14), (foot[0], foot[1] - 14)], 10, dark, line) + boot(*foot))
    out.append(shape(robe, coat, line, fade(dark, back + 4, hem, hip[0] - 8, hip[1] - 6, .95), fade(dark, *up(12, 16), *up(24, -4), .7), wide=3))
    out.append(inside(robe, ink(curve([(front - 2, hem - 3), ((front + back) / 2, hem + 1), (back + 2, hem - 3)]), who["trim"], 4),
                      ink(curve([up(38, -3), up(28, -9), up(2, -11)]), who["trim"], 3.4), ink(curve([up(2, -16), up(0, 0), up(3, 16)]), who["sash"], 8)))
    out += [ink(curve([up(6, -12.5), up(4, 0), up(7, 12.5)]), line, 1.8), ink(curve([up(-2, -13.5), up(-4, 0), up(-1, 13.5)]), line, 1.8), head(who, *up(50, -1), nod), over]
    return "".join(out) + put(*hands[0], near) + arm(0, -1, coat)


def folk(kind, coat, dark, sash, trim, scarf, line=BROWN):
    return dict(kind=kind, coat=coat, dark=dark, sash=sash, trim=trim, head=scarf, line=line)


BLUE = folk("man", "#3a74a8", "#1c3f66", OCHRE, "#e8c25a", "#8e2f24", "#142a42")
BROWNISH = folk("man", "#a8602c", "#6a3312", "#3c8a86", "#efc25c", "#23506b")
GREY = folk("man", "#77804a", "#3f4a26", FLAME, "#e8d08a", "#7a2c22", "#263015")
RED = folk("woman", "#c4453c", "#7c1f26", "#e8b13c", "#f2d07a", "#f0c65a", "#48121a")
GREEN = folk("woman", "#3f8d74", "#1d5147", "#e88a3c", "#f2d9a0", "#e8896a", "#12332e")
KID, KID2 = folk("child", "#e58a35", "#a34d17", "#2f7a8c", "#fbe6b0", "#c4392c"), folk("child", "#7a5aa0", "#43306a", "#efb84a", "#f3dfa8", "#e58a35", "#26183f")


def walker(who, t, near="", far="", over="", arms=None):
    """One step pair. The foot on the ground slides back, the other swings forward over it."""
    stride = 17
    def foot(t):
        t %= 1
        return (-stride + 4 * stride * t, 0) if t < .5 else (stride - 4 * stride * (t - .5), -9 * math.sin((t - .5) * math.tau))
    swing = sin(t + .25) * 5
    hands = arms or ((-9 + swing, -40), (9 - swing, -41))
    return person(who, hands, (foot(t), foot(t + .5)), hip=(0, -46 + 1.8 * cos(2 * t)), lean=4, elbow=-1 if arms else 1, near=near, far=far, over=over)


def bucket(full):
    pail = parts([(-10, 6), (-8, 27)], [(-8, 27), (0, 29), (8, 27)], [(8, 27), (10, 6)], [(10, 6), (0, 3), (-10, 6)])
    return (ink("M-9 7Q0-14 9 7", HAIR, 2) + shape(pail, "#c98a4a", BROWN, fade(BROWN, 10, 20, -6, 14, .7), wide=2.6) + ink("M-9 14Q0 17 9 14M-8 22Q0 25 8 22", BROWN, 2)
            + (shape(curve([(-10, 6), (0, 0 if full else 3), (10, 6), (0, 9)], True), "#fffdf4" if full else "#6a3a1c", BROWN, wide=2.2)))


def felt_roll():
    """Rolled up felt on the shoulder."""
    d = parts([(-44, -88), (30, -96)], [(30, -96), (41, -86), (33, -74)], [(33, -74), (-41, -66)], [(-41, -66), (-52, -76), (-44, -88)])
    return shape(d, FELT, BROWN, fade("#b9a888", 0, -68, -2, -90, .9), wide=3) + ink(curve([(-44, -86), (-50, -76), (-42, -68), (-36, -76), (-42, -80)]), BROWN, 2.2) + ink("M-14-92Q-8-82-12-70M12-95Q18-84 14-72", RUST, 3)


def lifting(t):
    """Lifts a roof pole up to the crown."""
    high = 7 * sin(t)
    pole = ink("M34 40L-88-54", BROWN, 8.4) + ink("M34 40L-88-54", FLAME, 4.4)
    return person(BLUE, ((-15, -84 - high), (-27, -92 - high)), ((-15, 0), (13, 0)), hip=(0, -45 - high * .2), lean=7, nod=14, elbow=-1, far=pole)


def pulling(t):
    """Pulls the rope that holds the felt."""
    back = 5 * sin(t)
    return person(BROWNISH, ((-25 + back, -60), (-33 + back, -64)), ((-19, 0), (17, 0)), hip=(5 + back * .5, -42), lean=-15 - back, nod=-6,
                  over=ink(curve([(-90, -92), (-58, -76 - back * .3), (-33 + back, -64), (-23 + back, -58), (-14, -26), (-24, -3)]), HAIR, 4.4)
                  + ink(curve([(-90, -92), (-58, -76 - back * .3), (-33 + back, -64), (-23 + back, -58), (-14, -26), (-24, -3)]), "#e6d3a0", 2.2))


def scrubbing(t):
    """On her knees at the wash tub."""
    s = 6 * sin(t)
    tub = parts([(-82, -26), (-74, 0)], [(-74, 0), (-50, 3), (-27, 0)], [(-27, 0), (-19, -26)], [(-19, -26), (-50, -30), (-82, -26)])
    suds = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="#6ba3a6" stroke-width="1.8"/>' for x, y, r in ((-70, -28, 6), (-60 + s * .4, -31, 7.5), (-33, -29, 6.5), (-26, -27, 4.5), (-44 - s * .4, -31, 6)))
    front = shape(tub, "#8fb4bd", DEEP, fade(DEEP, -24, 0, -70, -14, .8), wide=3) + ink("M-79-17Q-50-12-22-17", DEEP, 2.4)
    cloth = shape(curve([(-58 + s, -42), (-44 + s, -44), (-38, -28), (-62, -26)], True), "#e8a0a8", "#7c1f26", wide=2.6)
    return person(GREEN, ((-44 + s, -37), (-54 + s, -38)), hip=(4, -21), lean=30 + s * .5, nod=-14, low=True, over=cloth + suds) + front


def hanging(t):
    """Pegs a shirt to the line, which is 98 above the ground."""
    s = 2.4 * sin(t)
    shirt = shape(parts([(-13, 1), (-15 + s * .3, 24), (-14 + s, 44)], [(-14 + s, 44), (2 + s, 47), (17 + s, 43)], [(17 + s, 43), (15, 24), (13, 1)], [(13, 1), (0, 6), (-13, 1)]), "#f2c14e", BROWN, fade(FLAME, s, 46, 0, 8, .8), wide=2.8)
    return person(RED, ((-16, -90 + s * .5), (-34, -96)), ((-8, 0), (9, 0)), hip=(0, -46), lean=3, nod=12, over=put(-25, -98, shirt))


def washing_line(t):
    """Two poles and a string of clothes in the wind; the gap is where the woman hangs the next one."""
    string = [(12, -96), (60, -91), (125, -89), (190, -91), (238, -96)]
    out = [ink("M12 2L12-104M4 2L12-20L22 3", BROWN, 7) + ink("M12 2L12-104", WOOD, 3), ink("M238 0L238-104M229 1L238-20L247 1", BROWN, 7) + ink("M238 0L238-104", WOOD, 3), ink(curve(string), HAIR, 2.6)]
    def blown(x, wide, long, fill, dark, line, shift, body):
        way = [5 * k * k * sin(t - .3 * k + shift) - 9 * k * k for k in (0, .5, 1)]
        d = body(x, wide, long, way)
        return shape(d, fill, line, fade(dark, x, -92 + long, x, -80, .8), wide=2.8)
    sheet = lambda x, w, n, s: parts([(x - w, -92), (x - w + s[1], -92 + n / 2), (x - w + s[2], -92 + n)], [(x - w + s[2], -92 + n), (x + s[2], -89 + n + s[1]), (x + w + s[2], -93 + n)],
                                     [(x + w + s[2], -93 + n), (x + w + s[1], -92 + n / 2), (x + w, -92)], [(x + w, -92), (x, -88), (x - w, -92)])
    deel = lambda x, w, n, s: parts([(x - w * 2, -91), (x - w * 2.1, -80), (x - w, -78), (x - w * .9 + s[1], -92 + n * .55), (x - w * 1.3 + s[2], -92 + n)], [(x - w * 1.3 + s[2], -92 + n), (x + s[2], -89 + n), (x + w * 1.3 + s[2], -93 + n)],
                                    [(x + w * 1.3 + s[2], -93 + n), (x + w * .9 + s[1], -92 + n * .55), (x + w, -78), (x + w * 2.1, -80), (x + w * 2, -91)], [(x + w * 2, -91), (x, -86), (x - w * 2, -91)])
    trousers = lambda x, w, n, s: parts([(x - w, -91), (x - w * 1.1 + s[1], -92 + n * .5), (x - w * 1.3 + s[2], -92 + n)], [(x - w * 1.3 + s[2], -92 + n), (x - w * .3 + s[2], -92 + n)], [(x - w * .3 + s[2], -92 + n), (x + s[1] * .7, -92 + n * .4)],
                                        [(x + s[1] * .7, -92 + n * .4), (x + w * .4 + s[2], -92 + n)], [(x + w * .4 + s[2], -92 + n), (x + w * 1.3 + s[2], -93 + n)], [(x + w * 1.3 + s[2], -93 + n), (x + w * 1.1 + s[1], -92 + n * .5), (x + w, -91)], [(x + w, -91), (x, -88), (x - w, -91)])
    out += [blown(42, 13, 58, "#3a74a8", "#1c3f66", "#142a42", 0, deel), blown(86, 14, 48, "#fbf6e6", "#9dbfc4", SLATE, .2, sheet), blown(208, 11, 52, "#c4453c", "#7c1f26", "#48121a", .5, trousers)]
    out += [ink(f"M{x}-97v8", OCHRE, 3.4) for x in (24, 60, 74, 98, 199, 217)]
    return "".join(out)


def hobby_horse(t):
    """Gallops on a stick with a wooden horse's head."""
    hop = abs(sin(t)) * 7
    mane = shape(curve([(-28, -72), (-20, -80), (-11, -70), (-14, -54), (-22, -56)], True), HAIR, None)
    horse = ink("M18-12L-25-55", BROWN, 7) + ink("M18-12L-25-55", OCHRE, 3.4) + mane + shape(
        parts([(-26, -74), (-30, -68), (-46, -55), (-45, -48), (-33, -50), (-27, -48), (-18, -52), (-18, -66)], [(-18, -66), (-20, -80), (-26, -74)]), "#d98f45", BROWN, fade(RUST, -20, -50, -30, -66, .8), wide=2.8) + f'<circle cx="-29" cy="-63" r="2" fill="{HAIR}"/>'
    feet = ((-14 * cos(t), -4 - 9 * max(0, sin(t))), (12 * cos(t), -4 - 9 * max(0, -sin(t))))
    return put(0, -hop * .6, person(KID, ((-20, -44), (-13, -38)), feet, hip=(8, -40), lean=8, nod=-4, over=put(-13, 0, horse)))


def toys(t):
    """Sits on the grass and lets a wooden horse on wheels roll to and fro in front of a wooden ger."""
    x = -48 + 11 * sin(t)
    wheel = lambda cx: f'<circle cx="{cx}" cy="-5" r="5" fill="{OCHRE}" stroke="{BROWN}" stroke-width="2.4"/><circle cx="{cx}" cy="-5" r="1.4" fill="{BROWN}"/>'
    horse = put(x, 0, ink("M-13-9L14-9", BROWN, 5) + wheel(-11) + wheel(12) + shape(parts(
        [(-9, -10), (-10, -22), (-15, -30), (-26, -27), (-27, -33), (-17, -41), (-10, -43), (-3, -32), (10, -31), (14, -26)], [(14, -26), (12, -10)], [(12, -10), (7, -11), (5, -19), (-3, -19), (-5, -10)], [(-5, -10), (-9, -10)]),
        "#d98f45", BROWN, fade(RUST, 10, -12, -8, -30, .8), wide=2.8) + ink("M-10-42L-3-31", HAIR, 4) + f'<circle cx="-17" cy="-34" r="1.7" fill="{HAIR}"/>')
    small_ger = put(-104, 0, shape(parts([(-15, 0), (-16, -14), (-4, -25), (4, -25), (16, -14), (15, 0)], [(15, 0), (-15, 0)]), "#e9c58c", BROWN, fade(RUST, 15, 0, -8, -18, .7), wide=2.8) + ink("M-16-14L16-14M-4 0L-4-10L4-10L4 0", BROWN, 2.2))
    return small_ger + horse + person(KID2, ((x + 6, -33), (-22, -22)), hip=(4, -19), lean=15 + sin(t), nod=-10, low=True)


# ---------- the camp ----------
def ger(stage, felt=FELT, shade="#b7a98c", band=SKY, door=FLAME, wood=RUST, flap=SKY, dark="#143b5c", sign=""):
    """1 the lattice wall and the door, 2 the crown on its posts and the roof poles, 3 half the felt, 4 finished. The middle of the floor is 0, 0.
    The colours: of the felt and its shade, the band under the roof, the door and its shade, the flap and its line. `sign`: what is sewn on the felt."""
    side, eave, top = 158, -76, -146
    ring = lambda wide, y, deep: [(wide * -cos(i / 20), y + deep * sin(i / 20)) for i in range(11)]
    rim = ring(side + 4, eave, 15)
    wall = parts(ring(side + 2, -8, 20), [(side + 2, -8), rim[-1]], rim[::-1], [rim[0], (-side - 2, -8)])
    crown = curve([(33 * cos(i / 12), top + 8 * sin(i / 12)) for i in range(12)], True)
    out = []
    if stage < 4:                                           # the lattice bends round the ring: its squares get narrow at the sides
        round_ = lambda a: (side * math.sin(math.radians(a)), math.cos(math.radians(a)))
        for tone, wide, far in ((RUST, 2.4, True), (FLAME, 3.6, False)):
            lines = ""
            for k in range(-15, 16):
                for way in (-1, 1):
                    a, b = k * 7.5, k * 7.5 + way * 15
                    if abs(a) <= 90 and abs(b) <= 90:
                        (x1, z1), (x2, z2) = round_(a), round_(b)
                        lines += f"M{x1:.1f} {-10 + 19 * z1 * (-.6 if far else 1):.1f}L{x2:.1f} {eave + 15 * z2 * (-.9 if far else 1):.1f}"
            out.append(ink(lines, BROWN, wide + 2.6, 'opacity=".5"' if far else "") + ink(lines, tone, wide, 'opacity=".5"' if far else ""))
        out.append(ink(curve(rim), BROWN, 5) + ink(curve(rim), OCHRE, 2))
    if stage in (2, 3):
        for x in (-20, 20):
            out.append(ink(f"M{x}-2L{x} {top + 4}", BROWN, 8) + ink(f"M{x}-2L{x} {top + 4}", OCHRE, 4))
        poles = "".join(f"M{math.sin(math.radians(a)) * side:.1f} {eave + 15 * math.cos(math.radians(a)):.1f}L{math.sin(math.radians(a)) * 33:.1f} {top + 8 * math.cos(math.radians(a)):.1f}" for a in range(-90, 271, 12))
        out += [ink(poles, BROWN, 5), ink(poles, FLAME, 2.6), shape(crown, "#e8b13c", BROWN, wide=4), shape(curve([(22 * cos(i / 12), top + 4.6 * sin(i / 12)) for i in range(12)], True), "#7fb3b5", BROWN, wide=2.4),
                ink(f"M-22 {top}L22 {top}M0 {top - 5}L0 {top + 5}M-15 {top - 4}L15 {top + 4}M15 {top - 4}L-15 {top + 4}", RUST, 3)]
    if stage >= 3:
        roof = parts([(-side - 9, eave + 5), (-104, eave - 36), (-38, top - 2)], [(-38, top - 2), (0, top + 8), (38, top - 2)], [(38, top - 2), (104, eave - 36), (side + 9, eave + 5)],
                     ring(side + 9, eave + 5, 18)[::-1])
        line = "#5a4a3c"
        cover = [shape(wall, felt, line, fade(shade, side, 0, 40, -30, .9), fade("#c9bda0", 0, 12, 0, -40, .7), wide=4)]
        for y in (-26, -52):
            cover.append(ink(curve(ring(side + 1, y - 10, 17)), line, 5) + ink(curve(ring(side + 1, y - 10, 17)), "#d9b878", 2))
        cover += [shape(roof, felt, line, fade(shade, side, eave, 40, top + 20, .9), fade("#cfc3a6", 0, eave + 26, 0, eave - 20, .7), wide=4),
                 inside(roof, ink(curve(ring(side + 9, eave - 1, 16)), band, 9),
                        ink(curve(ring(side + 9, eave - 1, 16)), CREAM, 2, 'stroke-dasharray="2 9"'),
                        *(ink(curve([(x * .24, top), (x * .7, (top + eave) / 2 - 4), (x, eave + 20)]), line, 2.2, 'opacity=".75"') for x in (-120, -66, 66, 120)))]
        half = f"M{-side - 30}-190L14-190L-10 20L{-side - 30} 20Z"
        out.append(inside(half, *cover) if stage == 3 else "".join(cover) + sign)
        if stage == 4:                                      # the blue flap over the crown, and the stovepipe
            cap = parts([(-46, top + 4), (0, top - 17), (46, top + 4)], [(46, top + 4), (24, top + 24), (0, top + 47)], [(0, top + 47), (-24, top + 24), (-46, top + 4)])
            out += [ink(f"M13 {top - 4}L13 {top - 34}", HAIR, 11) + ink(f"M13 {top - 4}L13 {top - 34}", SLATE, 6), shape(cap, flap, dark, fade("#174a70" if flap == SKY else dark, 40, top + 10, -20, top, .9), wide=3.4),
                    ink(curve([(-9, top + 12), (-9, top + 2), (0, top - 3), (9, top + 2), (9, top + 12), (0, top + 17), (-9, top + 12)]), CREAM, 2.8), ink(f"M0 {top - 3}L0 {top + 17}M-9 {top + 7}L9 {top + 7}", CREAM, 2.8)]
    leaf = parts([(-25, 9), (-25, -58)], [(-25, -58), (25, -58)], [(25, -58), (25, 9)], [(25, 9), (-25, 9)])
    out += [shape(leaf, door, BROWN, fade(wood, 25, 9, -10, -30, .9), wide=4.4), ink("M-16 1L-16-49L-3-49L-3 1ZM16 1L16-49L3-49L3 1Z", BROWN, 2.4)]
    out += [ink(curve([(x - 4, -34), (x, -39), (x + 4, -34), (x, -28), (x - 4, -34)]), "#f6d079", 2.6) + ink(f"M{x}-28L{x}-12", "#f6d079", 2.4) for x in (-9.5, 9.5)]
    return "".join(out)


def lamp():
    """The ger at night: light in the panes of the door, on the grass in front of it and under the flap of the crown."""
    glow = "M-185-194H185V16H-185Z"
    return (f'<path d="{glow}" fill="{spot("#ffb84a", 0, -24, 92, .55)}"/><path d="{glow}" fill="{spot("#ffb84a", 0, -138, 62, .5)}"/>' + grain("M-24 9L24 9L58 18L-58 18Z", fade("#ffcf6b", 0, 6, 0, 22, .9))
            + shape("M-16 1L-16-49L-3-49L-3 1ZM16 1L16-49L3-49L3 1Z", "#ffd77a", RUST, fade("#f08a2c", 0, 4, 0, -50, .8), wide=2.4) + ink("M-9.5-46L-9.5-2M9.5-46L9.5-2M-16-24L-3-24M3-24L16-24", RUST, 1.8))


def cart():
    """Uher tereg: the ox cart, two big spoked wheels and shafts that rest on the ground."""
    out = [ink("M150-34L6-22L-34-2", BROWN, 9) + ink("M150-34L6-22L-34-2", WOOD, 4.6)]
    chest = parts([(38, -48), (36, -88)], [(36, -88), (86, -94), (138, -88)], [(138, -88), (136, -48)], [(136, -48), (38, -48)])
    out += [shape(chest, "#c4532c", BROWN, fade(RUST, 136, -48, 60, -80, .9), wide=3.8), inside(chest, ink("M34-80L140-80M34-56L140-56", OCHRE, 4)), ink(curve([(76, -62), (74, -70), (82, -76), (90, -70), (86, -62), (81, -66)]), OCHRE, 3.2),
            ink("M22-44L154-44", BROWN, 10) + ink("M22-44L154-44", WOOD, 5.4)]
    wheel = [f'<circle cx="0" cy="0" r="36" fill="none" stroke="{BROWN}" stroke-width="12"/><circle cx="0" cy="0" r="36" fill="none" stroke="{WOOD}" stroke-width="6.6"/>']
    wheel += [ink(f"M{35 * cos(i / 10):.1f} {35 * sin(i / 10):.1f}L0 0", BROWN, 5.4) + ink(f"M{35 * cos(i / 10):.1f} {35 * sin(i / 10):.1f}L0 0", "#d08a45", 2.4) for i in range(10)]
    wheel.append(f'<circle cx="0" cy="0" r="8.5" fill="{WOOD}" stroke="{BROWN}" stroke-width="3.6"/>')
    return put(100, -44, "".join(wheel), .92) + "".join(out) + put(84, -40, "".join(wheel))


def horse_line():
    """Aduunii zogsool: posts with a rope between them, and the ground around them bare. The grass thins out towards the middle."""
    r, out = random.Random(5), []
    bare = curve([(215 + 200 * cos(i / 14) * r.uniform(.92, 1.06), 122 + 56 * sin(i / 14) * r.uniform(.92, 1.06)) for i in range(14)], True)
    sheet = "M0-120H430V360H0Z"
    earth = "".join(f'<path d="{sheet}" fill="{spot("#cb9c60", 215, 122, r, .9)}"/>' for r in (212, 190, 160)) + grain(sheet, spot("#cb9c60", 215, 122, 215, 1)) + grain(sheet, spot("#b57f45", 215, 122, 170, .8))
    out.append(f'<g transform="translate(0 88) scale(1 .28)">{earth}</g>')
    out.append(inside(bare, *(ink(curve([(x, y), (x + 14, y + 2), (x + 26, y - 1)]), "#8a5a2c", 2.2, 'opacity=".55"') for x, y in ((120, 116), (196, 140), (260, 112), (310, 134), (160, 134), (236, 126)))))
    grass = sorted(((215 + d * 205 * math.cos(a), 122 + d * 58 * math.sin(a), d) for a, d in (((i + r.random()) / 64 * math.tau, r.uniform(.62, 1.02)) for i in range(64))), key=lambda g: g[1])
    blades = [(y, put(x, y, tuft(0, 0, 30, i), .16 + .75 * ((d - .6) / .42) ** 1.3)) for i, (x, y, d) in enumerate(grass)]
    rope = ink(curve([(96, 14), (160, 30), (222, 12)]), HAIR, 5) + ink(curve([(96, 14), (160, 30), (222, 12)]), "#e6d3a0", 2.4) + ink(curve([(222, 12), (282, 28), (338, 14)]), HAIR, 5) + ink(curve([(222, 12), (282, 28), (338, 14)]), "#e6d3a0", 2.4)
    posts = "".join(ink(f"M{x} {y}L{x + lean} 4", BROWN, 13) + ink(f"M{x} {y - 2}L{x + lean} 6", WOOD, 7) + ink(f"M{x - 4 + lean} 20L{x + 5 + lean} 18", SKY, 5) for x, y, lean in ((92, 122, -3), (222, 116, 0), (340, 122, 3)))
    return "".join([*out, *(b for y, b in blades if y < 124), posts, rope, *(b for y, b in blades if y >= 124)])


def cow(coat, dark, patch, seed):
    body = curve([(-44, -40), (-30, -47), (0, -45), (28, -48), (42, -42), (44, -26), (34, -18), (0, -14), (-30, -18), (-42, -26)], True)
    legs = "".join(ink(f"M{x}-22L{x + 1} 0", BROWN, 10) + ink(f"M{x}-22L{x + 1}-1", dark if x in (-22, 36) else coat, 5.4) for x in (-22, 36, -34, 26))
    face = curve([(-46, -30), (-58, -24), (-70, -8), (-64, -2), (-54, -8), (-42, -20)], True)
    horns = ink(curve([(-50, -26), (-58, -36), (-53, -46)]), BROWN, 5) + ink(curve([(-50, -26), (-58, -36), (-53, -46)]), CREAM, 2.4)
    return (ink(curve([(42, -42), (50, -30), (48, -12)]), BROWN, 4) + legs + shape(body, coat, BROWN, fade(dark, 0, -12, 0, -44, .8), wide=3.4)
            + inside(body, shape(curve([(-10 + seed, -48), (12 + seed, -50), (16 + seed, -34), (0 + seed, -28), (-12 + seed, -36)], True), patch, None)) + horns + shape(face, coat, BROWN, fade(dark, -66, -4, -48, -26, .8), wide=3.2))


def resting(coat, dark, patch, seed):
    """The same cow at night: her legs under her, her chin on the ground."""
    body = curve([(-42, -14), (-36, -28), (-18, -34), (10, -33), (32, -35), (45, -26), (47, -9), (36, -1), (0, 1), (-32, 0)], True)
    face = curve([(-42, -21), (-54, -17), (-68, -8), (-73, -2), (-66, 1), (-52, 0), (-40, -6)], True)
    horns = ink(curve([(-46, -19), (-55, -26), (-53, -35)]), BROWN, 5) + ink(curve([(-46, -19), (-55, -26), (-53, -35)]), CREAM, 2.4)
    legs = "".join(ink(d, BROWN, 9.5) + ink(d, tone, 5) for d, tone in (("M-34-4L-22 0L-38 1", coat), ("M38-7L24 0L40 1", dark)))
    return (ink(curve([(45, -24), (53, -14), (46, -1), (34, 1)]), BROWN, 4) + shape(body, coat, BROWN, fade(dark, 0, 2, 0, -30, .8), wide=3.4)
            + inside(body, shape(curve([(-10 + seed, -36), (12 + seed, -38), (16 + seed, -22), (0 + seed, -16), (-12 + seed, -24)], True), patch, None)) + legs
            + shape(face, coat, BROWN, fade(dark, -70, 2, -48, -18, .8), wide=3.2) + horns + ink("M-59-10Q-56-7.500-52.500-9", HAIR, 2.6))


def herd(cow=cow):
    return put(62, 62, cow("#a8522a", "#6a2c14", CREAM, 6), .62) + put(150, 54, cow("#5b3a2a", "#2f1a12", "#c98a4a", -8), .5) + put(212, 74, cow("#d9b27a", "#8e5f2f", "#f6ead0", 2), .7, flip=True)


def horse(t, coat, dark, mane):
    """A small Mongolian horse at full gallop, facing left, at the time t of a leap."""
    rise, rock = 5 * sin(t), 5 * cos(t)
    def leg(hip, phase, reach, fill):
        a = t + phase
        foot = (hip[0] + reach * cos(a) - 4, -2 - 15 * max(0, sin(a)))
        return ink(curve(bent(hip, foot, 21, 1 if hip[0] > 0 else -1)), BROWN, 9.5) + ink(curve(bent(hip, foot, 21, 1 if hip[0] > 0 else -1)), fill, 5) + ink(f"M{foot[0]:.1f} {foot[1]:.1f}l-3 1", HAIR, 6)
    chest, rump = (-24, -36 - rise), (26, -38 - rise)
    body = curve([(-40, -52), (-22, -58), (4, -55), (28, -59), (42, -48), (38, -34), (18, -31), (-6, -28), (-30, -32), (-42, -42)], True)
    neck = curve([(-22, -57), (-38, -74), (-50, -86), (-58, -88), (-76, -72), (-78, -65), (-70, -62), (-56, -68), (-48, -60), (-38, -42), (-24, -40)], True)
    flying = lambda x, y, long, wide, drop: shape(parts([(x, y), (x + long * .4, y - 9 + rock * .6), (x + long, y - 3 + drop + rock)], [(x + long, y - 3 + drop + rock), (x + long * .5, y + wide * .7), (x - 2, y + wide)]), mane, HAIR, wide=2.4)
    return (leg(chest, .12, 27, dark) + leg(rump, .62, 27, dark)
            + put(0, -rise, flying(38, -56, 40, 10, 8) + shape(body, coat, BROWN, fade(dark, 0, -26, 0, -54, .85), wide=3.2) + shape(neck, coat, None, fade(dark, -26, -40, -46, -70, .6)) + ink(neck[:-1], BROWN, 3)
                  + inside(body, grain(body, spot(coat, -26, -48, 14, 1)))
                  + "".join(flying(x, y, 22, 11, 3) for x, y in ((-30, -66), (-38, -75), (-47, -85)))
                  + shape("M-56-88L-55-97L-49-89Z", coat, BROWN, wide=2.4) + f'<circle cx="-64" cy="-78" r="2" fill="{HAIR}"/>', turn=rock * .7)
            + leg(chest, 0, 30, coat) + leg(rump, .5, 30, coat))


BAY, DUN, WHITE, BLACK, RED_ONE = ("#9a4f28", "#5e2a14", "#2a1b18"), ("#d9a85c", "#9a672c", "#4a2d1a"), ("#f3ead6", "#b3a88f", "#d8ccb0"), ("#4a3a38", "#241a1a", "#1c1412"), ("#c9652c", "#8a3514", "#6a2812")


ADUU = ((150, 88, .74, .3, BLACK), (330, 86, .72, .7, DUN), (470, 90, .74, .15, RED_ONE), (80, 116, .9, 0, BAY), (250, 114, .88, .45, WHITE), (400, 118, .92, .85, BAY), (520, 122, .56, .55, DUN))


def gallop(t):
    """Aduu: six horses and a foal, each at its own point of the leap."""
    return "".join(put(x, y, horse(t + shift, *coat), size) for x, y, size, shift, coat in ADUU)


def splash(t):
    """The water that the same horses throw up at the same time: a crown of drops where each pair of feet comes down, and foam round the legs."""
    r, out = random.Random(4), ""
    for x, y, size, shift, _ in ADUU:
        one = ""
        for hip, phase in ((-24, 0), (26, .5)):             # as the near legs in horse()
            age = (t + shift + phase - .5) % 1
            drops = [(way * r.uniform(10, 52), r.uniform(36, 78), r.uniform(4, 7.6)) for way in (-1, 1, 1, -.6, .5, 1.2, .2)]
            flight = [(f"M{hip - 20 + dx * age * .7:.1f} {-high * 4 * age * (1 - age) * .8 - 3:.1f}L{hip - 20 + dx * (age + .1):.1f} {-high * 4 * (age + .08) * (.92 - age) - 3:.1f}", wide * (1.25 - age)) for dx, high, wide in drops]
            crown = "".join(ink(d, "#2f7f96", wide + 3.4) for d, wide in flight) + "".join(ink(d, "#f4fbf6", wide) for d, wide in flight)
            one += crown + ink(ring_(hip - 20 + 34 * age, -1, 14 + 26 * age, 4 + 4 * age), "#f4fbf6", 4.5 * (1.1 - age))
        out += put(x, y, one, size)
    return out


def ring_(x, y, a, b):
    return curve([(x + a * cos(i / 10), y + b * sin(i / 10)) for i in range(10)], True)


beats = lambda draw, many, *more: [put(80, 146, draw(i / many, *more)) for i in range(many)]
walk = lambda who, *pails: (160, 156, [put(80, 146, walker(who, i / 8, *pails)) for i in range(8)])
LAYERS = {
    "ger": lambda: (370, 210, [put(185, 194, ger(stage)) for stage in (1, 2, 3, 4)]),
    "lamp": lambda: (370, 210, put(185, 194, lamp())),
    "cart": lambda: (210, 110, put(44, 102, cart())), "posts": lambda: (430, 206, put(0, 16, horse_line())), "herd": lambda: (270, 90, herd()), "herd-asleep": lambda: (270, 90, herd(resting)),
    "gallop": lambda: (580, 130, [gallop(i / 8) for i in range(8)]), "splash": lambda: (580, 130, [splash(i / 8) for i in range(8)]),
    "lift": lambda: (210, 200, [put(132, 190, lifting(i / 8)) for i in range(8)]), "pull": lambda: (190, 156, [put(110, 146, pulling(i / 8)) for i in range(8)]),
    "carry": lambda: (160, 156, [put(80, 146, walker(GREY, i / 8, over=felt_roll(), arms=((-22, -66), (12, -70)))) for i in range(8)]),
    "scrub": lambda: (170, 116, [put(110, 108, scrubbing(i / 8)) for i in range(8)]), "hang": lambda: (160, 156, beats(hanging, 8)), "line": lambda: (250, 116, [put(0, 110, washing_line(i / 8)) for i in range(8)]),
    "milk-1": lambda: walk(RED, bucket(False), bucket(False)), "milk-2": lambda: walk(GREEN, bucket(False), bucket(False)),
    "full-1": lambda: walk(RED, bucket(True), bucket(True)), "full-2": lambda: walk(GREEN, bucket(True), bucket(True)),
    "ride": lambda: (160, 156, beats(hobby_horse, 8)), "toys": lambda: (190, 116, [put(136, 108, toys(i / 8)) for i in range(8)]),
}

if __name__ == "__main__":
    paint({f"camp/{name}": layer for name, layer in LAYERS.items()}, [f"camp/{name}" for name in sys.argv[1:]], 1.6)
