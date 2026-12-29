"""The wild animals of Steppe Explorer. Each looks to the left and stands on y = 0; a grown man beside it is 110 high."""
import math

from camp import HAIR, OCHRE
from paint import curve, curve_at, fade, grain, ink, inside, parts, put, shape, spot
from race_things import poly
from ger import ring

# a neck grows out of the body: no line where it begins
throat = lambda line_, coat, line, *shades, wide=3: shape(curve(line_, True), coat, None, *shades) + ink(curve(line_), line, wide)
eye = lambda x, y, r=2.0: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{HAIR}"/>'


def legs(spots, wide, line):
    """Straight legs with a small hoof: x at the body, y there, x at the foot, colour."""
    return "".join(ink(f"M{x} {y}L{to}-2", line, wide + 5) + ink(f"M{x} {y}L{to}-3", tone, wide) + ink(f"M{to - wide * .6:.1f}-1.500h{wide * 1.1:.1f}", HAIR, 4) for x, y, to, tone in spots)


def bear(eats=False):
    """Mazaalai: light brown, small for a bear, with a pale band round the shoulders."""
    coat, dark, line = "#a9794a", "#6b4526", "#3a2416"
    paws = "".join(shape(parts([(x - 10, -34), (x - 11, -8), (x - 15, 0)], [(x - 15, 0), (x + 10, 0)], [(x + 10, 0), (x + 10, -34)]), tone, line, fade(dark, 0, 0, 0, -26, .9), wide=3) for x, tone in ((-16, dark), (52, dark), (-32, coat), (38, coat)))
    body = curve([(-46, -34), (-44, -58), (-26, -74), (-4, -70), (24, -72), (50, -66), (66, -46), (62, -26), (44, -16), (0, -20), (-32, -18)], True)
    head = (shape(ring(6, -20, 7, 7), dark, line, wide=2.8) + shape(curve([(18, -16), (4, -22), (-10, -16), (-20, -6), (-34, -1), (-37, 7), (-28, 12), (-10, 14), (8, 14), (20, 6)], True), coat, line, fade(dark, 16, 12, -6, -10, .7), wide=3)
            + shape(ring(-3, -19, 7, 7), coat, line, wide=2.8) + shape(curve([(-22, -5), (-35, -1), (-37, 7), (-28, 11), (-18, 7)], True), "#d9b98a", None) + shape(ring(-35, 1, 4, 3.4), HAIR, None) + eye(-13, -4) + ink("M-34 7Q-26 10-20 7", line, 2))
    return (shape(ring(66, -50, 6, 6), dark, line, wide=2.6) + paws + shape(body, coat, line, fade(dark, 0, -14, 0, -58, .9), wide=3.2) + inside(body, grain(ring(-20, -48, 13, 32), spot("#e3c692", -20, -48, 22, 1)))
            + (put(-52, -24, head, turn=-24) if eats else put(-54, -56, head)))


def wild(coat, dark, mane, ass, graze):
    """What was never tame, so without a halter: the takhi with its brush of a mane, or the khulan with long ears and a white belly."""
    line = "#4a2f1c"
    shank = dark if not ass else "#efe0c4"
    fore = lambda x: ([(x - 8, -54), (x - 6, -28), (x - 5, -10), (x - 8, 0)], [(x - 8, 0), (x + 4, 0)], [(x + 4, 0), (x + 3, -10), (x + 4, -28), (x + 9, -54)])
    hind = lambda x: ([(x - 14, -60), (x - 9, -42), (x, -29), (x - 3, -10), (x - 7, 0)], [(x - 7, 0), (x + 5, 0)], [(x + 5, 0), (x + 5, -10), (x + 9, -30), (x + 10, -46), (x + 13, -62)])
    def leg(points, far):
        d = parts(*points)
        return shape(d, coat, None, fade(shank, 0, 0, 0, -44, 1, .4)) + (inside(d, f'<path d="{d}" fill="{dark}" opacity=".45"/>') if far else "") + ink(d[:-1], line, 3) + ink(f"M{points[1][0][0] + 2} -1H{points[1][1][0] - 2}", HAIR, 5)
    body = curve([(-14, -84), (8, -79), (28, -82), (42, -81), (52, -72), (54, -58), (42, -45), (10, -38), (-18, -41), (-38, -50), (-45, -64), (-38, -78)], True)
    neck = ([(-8, -84), (-30, -92), (-48, -86), (-62, -72), (-72, -56), (-76, -36), (-80, -18), (-74, -10), (-66, -12), (-60, -28), (-54, -42), (-44, -50), (-34, -54), (-16, -58)] if graze else
            [(-8, -84), (-30, -102), (-48, -118), (-62, -124), (-73, -118), (-86, -102), (-97, -89), (-94, -80), (-84, -79), (-72, -89), (-60, -96), (-54, -84), (-48, -66), (-34, -54), (-16, -58)])
    d, nose = curve(neck, True), (-76, -14) if graze else (-93, -85)
    pale = "#f3e6cc"
    crest = [(-12, -86), (-30, -93), (-46, -88), (-60, -75)] if graze else [(-12, -87), (-30, -103), (-47, -118), (-60, -125)]
    high = 6 if ass else 13
    lift = [(x - high * (.5 if graze else .45), y - high * .9) for x, y in crest]
    brush = shape(parts(crest, [crest[-1], lift[-1]], lift[::-1], [lift[0], crest[0]]), mane, line, wide=2.2)
    if ass:
        tail = ink(curve([(52, -72), (62, -58), (62, -40)]), line, 6) + ink(curve([(52, -72), (62, -58), (62, -40)]), coat, 2.6) + shape(curve([(58, -42), (66, -42), (68, -22), (61, -14), (57, -26)], True), mane, line, wide=2.2)
    else:
        tail = shape(parts([(48, -78), (62, -70), (66, -44), (60, -14)], [(60, -14), (53, -30), (52, -52), (46, -66)]), mane, line, wide=2.6)
    x, y = (-64, -70) if graze else (-59, -122)
    long = 21 if ass else 12
    ears = "".join(shape(poly((x + a - 4, y + 3), (x + a - 1 - (6 if graze else 0), y - long), (x + a + 5, y + 1)), coat, line, wide=2.4) for a in ((8, 0) if ass else (0,)))
    return (leg(fore(-22), True) + leg(hind(34), True) + tail + shape(body, coat, None, fade(dark, 0, -84, 0, -60, .5)) + leg(fore(-32), False) + leg(hind(43), False)
            + inside(body, grain(ring(0, -36, 52, 17 if ass else 11), spot(pale, 0, -34, 50, 1)), ink(curve([(-14, -83), (8, -78), (28, -81), (42, -80), (52, -71)]), mane, 5) if ass else "") + ink(body, line, 3)
            + shape(d, coat, None, fade(dark, -20, -64, -44, -96, .4)) + inside(d, grain(ring(*nose, 15, 13), spot(pale, *nose, 14, 1)), grain(ring(-46, -60, 13, 20), spot(pale, -46, -60, 18, .9)) if ass else "") + ink(curve(neck), line, 3) + brush + ears
            + (eye(-70, -40) + ink("M-78-15l2 1", HAIR, 2.4) if graze else eye(-74, -108) + ink("M-94-87l3 1", HAIR, 2.4)))


def khavtgai(graze=False):
    """The wild camel: slender, short hair the colour of sand, two small pointed humps, no saddle and no rope."""
    coat, dark, line = "#d6b27c", "#99703f", "#4e3420"
    body = curve([(-42, -84), (-32, -99), (-24, -104), (-19, -124), (-12, -104), (2, -101), (12, -104), (18, -122), (25, -103), (40, -96), (50, -80), (44, -64), (12, -60), (-22, -60), (-40, -68)], True)
    neck = ([(-28, -96), (-46, -84), (-58, -60), (-66, -34), (-80, -20), (-88, -10), (-80, -4), (-66, -10), (-54, -26), (-44, -46), (-28, -66)] if graze else
            [(-28, -98), (-46, -86), (-58, -92), (-64, -114), (-66, -132), (-78, -136), (-94, -130), (-98, -122), (-88, -117), (-78, -116), (-76, -98), (-70, -78), (-54, -66), (-30, -66)])
    limbs = "".join(ink(curve([(x, -66), (x + k, -36), (x + 1, -4)]), line, 12) + ink(curve([(x, -66), (x + k, -36), (x + 1, -4)]), tone, 6.4) + shape(ring(x - 1, -3, 8, 4), tone, line, wide=2.4) for x, k, tone in ((-18, -2, dark), (30, 5, dark), (-30, -2, coat), (42, 5, coat)))
    head = eye(-74, -14) + ink("M-86-9l4 2", line, 2.2) if graze else eye(-80, -127) + ink("M-96-123q5 3 10 1", line, 2.2) + shape(poly((-68, -132), (-62, -142), (-60, -130)), coat, line, wide=2.4)
    return (ink(curve([(48, -84), (58, -70), (56, -54)]), line, 6) + limbs + shape(body, coat, line, fade(dark, 0, -56, 0, -88, .85), wide=3.2) + ink("M-23-108L-19-121L-14-108M14-108L18-119L23-107", dark, 3) + throat(neck, coat, line, fade(dark, -30, -62, -56, -100, .6), wide=3.2) + head)


def saiga(buck=True, graze=False):
    """A small antelope with a nose like a short trunk; only the buck has horns, the colour of wax."""
    coat, pale, line = "#dcb680", "#f7ecd4", "#5a3f28"
    body = curve([(-26, -50), (-6, -52), (16, -52), (30, -46), (32, -34), (22, -26), (-6, -24), (-24, -28), (-31, -38)], True)
    rings = "".join(f"M{-4.4 + k * .3:.1f} {-6 - 5.4 * k:.1f}l5 1" for k in range(4))
    horn = lambda x: put(x, -8, ink(curve([(0, 0), (-3, -12), (2, -24), (-1, -34)]), line, 6.4) + ink(curve([(0, 0), (-3, -12), (2, -24), (-1, -34)]), "#e8b25a", 3) + ink(rings, "#9a6426", 1.6))
    head = ((horn(4) + horn(-3) if buck else "") + shape(poly((6, -6), (18, -11), (12, 0)), coat, line, wide=2.2) + shape(curve([(10, -8), (-6, -11), (-18, -8), (-27, 0), (-30, 11), (-25, 17), (-18, 12), (-8, 9), (6, 10)], True), coat, line, fade("#b38450", -4, -10, -4, 4, .6), wide=2.8)
            + shape(ring(-26, 13, 4.6, 4), "#b98a62", line, wide=2) + ink("M-19-1Q-15 4-19 9M-24 3Q-20 6-23 10", "#a5764a", 1.8) + eye(-7, -2))
    neck = [(-16, -50), (-32, -42), (-40, -24), (-32, -18), (-24, -28), (-14, -32)] if graze else [(-14, -51), (-28, -62), (-38, -66), (-42, -54), (-32, -40), (-18, -30)]
    return (legs(((-14, -30, -13, "#c49a64"), (22, -32, 24, "#c49a64"), (-22, -30, -22, coat), (28, -34, 31, coat)), 3.6, line) + shape(body, coat, line, wide=2.8) + inside(body, grain(ring(0, -24, 34, 9), spot(pale, 0, -24, 32, 1)))
            + shape(poly((29, -46), (37, -38), (30, -34)), pale, line, wide=2) + throat(neck, coat, line, fade(pale, -40, -30, -24, -44, .9), wide=2.6) + put(*((-40, -20, head, .9, -30) if graze else (-42, -62, head, .9))))


def argali(ram=True):
    """The largest of all wild sheep; the horns of a ram roll once round his ears."""
    coat, dark, pale, line = "#b08a62", "#6e4e34", "#f3e8d2", "#3f2a1c"
    body = curve([(-36, -66), (-12, -68), (16, -68), (38, -64), (46, -50), (40, -36), (10, -31), (-20, -32), (-38, -42), (-43, -56)], True)
    head = shape(curve([(10, -8), (-4, -12), (-18, -6), (-30, 6), (-28, 13), (-16, 13), (0, 10), (12, 6)], True), "#c9ad88", line, fade(pale, -30, 10, -10, 0, 1), wide=2.8) + eye(-9, -3) + ink("M-28 7l4 1", HAIR, 2)
    if ram:
        turn = [(16 * (1 - .06 * k) * math.cos(-2.2 + k * .56) + 11, 17 * (1 - .06 * k) * math.sin(-2.2 + k * .56) + 1) for k in range(11)]
        turn += [(turn[-1][0] - 8, turn[-1][1] - 6)]
        d = curve(turn)
        notch = "".join(f"M{x - 4 * math.cos(a):.1f} {y - 4 * math.sin(a):.1f}L{x + 4 * math.cos(a):.1f} {y + 4 * math.sin(a):.1f}" for k in range(1, 20) for (x, y), a in [(curve_at(turn, k / 21), -2.2 + k * .3)])
        horn = ink(d, line, 14) + ink(d, "#d9b982", 9) + ink(notch, "#94703f", 1.7)
        head += horn
    else:
        head += shape(poly((6, -8), (20, -12), (13, 0)), coat, line, wide=2.2) + ink(curve([(2, -11), (6, -20), (13, -22)]), line, 6) + ink(curve([(2, -11), (6, -20), (13, -22)]), "#d9b982", 2.8)
    neck = [(-14, -68), (-32, -80), (-48, -88), (-54, -74), (-44, -56), (-32, -40), (-20, -36)]
    return (legs(((-18, -38, -17, dark), (30, -42, 32, dark), (-28, -38, -28, pale), (38, -44, 41, pale)), 5.6, line) + shape(body, coat, line, fade(dark, 0, -32, 0, -58, .7), wide=3.2)
            + inside(body, grain(ring(46, -52, 15, 17), spot(pale, 46, -52, 17, 1))) + throat(neck, coat, line, fade(pale, -44, -56, -28, -66, 1) if ram else fade(dark, -30, -44, -40, -70, .5)) + put(-51, -84, head, 1.05))


def musk_deer():
    """Khüder: no larger than a hare hound, higher behind than in front, big ears, and two long teeth instead of antlers."""
    coat, dark, line = "#7a5638", "#4a3222", "#2a1a12"
    body = curve([(-24, -36), (-6, -42), (14, -50), (30, -46), (36, -34), (28, -24), (6, -20), (-16, -20), (-28, -26)], True)
    spots = "".join(f'<circle cx="{x}" cy="{y}" r="1.7" fill="#d9b98a"/>' for x, y in ((-8, -34), (2, -38), (12, -42), (22, -40), (8, -30), (18, -32), (28, -34), (-2, -28)))
    head = (shape(curve([(2, -8), (8, -24), (16, -22), (12, -4)], True), coat, line, wide=2.4) + shape(curve([(-4, -9), (-5, -25), (4, -27), (6, -8)], True), coat, line, wide=2.4) + shape(curve([(10, -8), (-4, -11), (-18, -2), (-24, 5), (-18, 9), (-6, 9), (8, 7)], True), coat, line, fade("#c9a57c", -22, 8, -8, 0, .8), wide=2.6)
            + shape(curve([(-15, 6), (-11, 7), (-13, 20), (-16, 21)], True), "#fbf6e6", line, wide=1.7) + eye(-6, -3, 2.3) + shape(ring(-22, 3, 2.6, 2.2), HAIR, None))
    return (legs(((-10, -24, -9, dark), (24, -32, 28, dark), (-18, -24, -18, coat), (31, -34, 36, coat)), 3.6, line) + shape(body, coat, line, fade(dark, 0, -18, 0, -40, .9), wide=2.8) + inside(body, spots)
            + throat([(-6, -42), (-22, -50), (-34, -52), (-36, -42), (-29, -30), (-20, -23)], coat, line, fade("#c9a57c", -34, -34, -24, -42, .9), wide=2.6) + put(-34, -50, head))


def crane(dances=False):
    """Tsen togoruu: grey, a white nape, a red face, pink legs. They dance, too."""
    grey, dark, line = "#8d97a3", "#4d5663", "#2a2f38"
    limbs = (ink("M-4-46L-6-2M6-46L22-30L10-22", line, 6) + ink("M-4-46L-6-3M6-46L22-30L11-23", "#d98f86", 2.8) if dances else ink("M-3-46L-4-2M5-46L6-2", line, 6) + ink("M-3-46L-4-3M5-46L6-3", "#d98f86", 2.8)) + ink("M-14-1L2-1" + ("" if dances else "M-4-1H12"), line, 3)
    body = curve([(-20, -62), (-6, -70), (14, -64), (34, -50), (44, -38), (30, -38), (8, -42), (-12, -46)], True)
    plumes = shape(curve([(18, -60), (40, -48), (50, -30), (38, -32), (22, -42)], True), "#c9d2da", line, wide=2.4)
    neck = [(-14, -60), (-26, -74), (-20, -92), (-28, -108)] if not dances else [(-14, -60), (-30, -72), (-34, -94), (-28, -114)]
    x, y = neck[-1]
    head = shape(poly((x - 6, y - 3), (x - 27, y + (4 if not dances else -8)), (x - 5, y + 4)), "#c9b26a", line, wide=2) + shape(ring(x, y, 8, 7), "#f7f4ec", line, wide=2.4) + shape(ring(x - 3.4, y, 4.2, 4), "#c4392c", None) + eye(x - 3, y - .5, 1.5)
    wing = lambda way, tilt: put(4, -60, shape(parts([(0, 0), (way * 22, -30), (way * 58, -44)], [(way * 58, -44), (way * 50, -28), (way * 54, -20), (way * 42, -12), (way * 40, -2), (way * 20, 6), (0, 8)]), grey, line, fade(dark, way * 58, -30, way * 16, -10, .95), wide=2.8), turn=tilt)
    return limbs + (wing(1, 16) if dances else "") + plumes + shape(body, grey, line, fade(dark, 0, -40, 0, -64, .8), wide=2.8) + ink(curve(neck), line, 12) + ink(curve(neck), dark, 7) + ink(curve([(a + 2.2, b) for a, b in neck]), "#f7f4ec", 3.6) + head + (wing(1, -34) if dances else "")


def saker(lifts=False):
    """Idleg shonkhor, on a stone."""
    back, pale, line = "#86603e", "#f1e2c4", "#2e1f16"
    stone = poly((-34, 0), (-30, -20), (-10, -32), (18, -30), (32, -14), (36, 0))
    body = curve([(-10, -76), (-16, -60), (-12, -40), (0, -30), (10, -40), (12, -62), (6, -76)], True)
    streaks = "".join(f"M{x} {y}v5" for x, y in ((-11, -62), (-6, -58), (-10, -52), (-4, -50), (-8, -44), (-3, -42), (0, -62)))
    fold = shape(curve([(2, -74), (14, -62), (18, -40), (20, -18), (10, -28), (2, -44)], True), back, line, fade("#4a3222", 18, -20, 6, -60, .9), wide=2.6)
    open_ = "".join(put(2, -70, shape(parts([(0, 0), (way * 20, -26), (way * 54, -30)], [(way * 54, -30), (way * 44, -16), (way * 40, -8), (way * 26, 2), (way * 8, 12), (0, 14)]), back, line, fade("#4a3222", way * 54, -30, way * 10, 0, .9), wide=2.6) + ink(f"M{way * 14}-6L{way * 40}-22M{way * 14} 2L{way * 34}-10", pale, 2)) for way in (-1, 1))
    head = shape(ring(-5, -82, 9, 9), "#e9d3aa", line, wide=2.6) + shape(curve([(-10, -88), (-2, -93), (6, -86), (4, -78), (0, -84)], True), back, None) + shape("M-12-84Q-21-82-18-75L-12-78Z", "#5a6470", line, wide=2) + ink("M-9-78L-10-71", "#4a3222", 2.6) + eye(-7, -84, 2.1)
    return shape(stone, "#a7a9b4", "#302e44", fade("#5c5a72", 34, 0, -8, -20, .9), wide=3.2) + (open_ if lifts else "") + shape(parts([(6, -40), (10, -18)], [(10, -18), (20, -16)], [(20, -16), (14, -44)]), back, line, wide=2.4) + shape(body, pale, line, wide=2.6) + ink(streaks, "#7a5232", 2.6) + ("" if lifts else fold) + ink("M-6-31v5M2-31v5", OCHRE, 4) + head


