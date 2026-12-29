"""The people of Steppe Explorer, their homes, and what they do. Everybody looks at us and is 110 high, on y = 0."""
import math

from camp import HAIR, SKIN, cos, ger, glasses, limb, sin
from ger import box, fiddle, horns, ring
from paint import BROWN, CREAM, FLAME, LEAF, OCHRE, OLIVE, PINE, RUST, SKY, curve, fade, grain, ink, inside, parts, put, ribbon, shape, spot
from race_things import FOLK, ground, poly
from steppe_animals import eye

SHADOW = "#5d7690"                                          # on snow


FOX = dict(FOLK["wine"], coat="#4a4a52", dark="#26262e", sash="#c4532c", trim="#c9a05a", head="#d8842f", line="#1a1a20", kind="fox")
# three bands that go down the chest in steps: blue for the sky, black for the earth, red for the strength of the clan
STEPS = "".join(ink(f"M-13 {-83 + a}H1V{-70 + a}H18", tone, 4.4) for a, tone in ((0, "#2f7fae"), (4.4, "#1c1a22"), (8.8, "#c4392c")))
ATLAS = "".join(ink("".join(f"M{x} {y}L{x + 4} {y + 9}L{x} {y + 18}L{x - 4} {y + 9}Z" for y in range(-92 + a, 0, 26)), tone, 2.8) for x, tone, a in ((-24, "#c4392c", 0), (-14, "#2f7fae", 12), (-4, "#5c2146", 0), (6, "#c4392c", 12), (16, "#2f7f5e", 0), (26, "#5c2146", 12)))
WHO = {
    # whoever plays: a Buryat with glasses and curls. Grandma is one, too: over the robe she wears the waistcoat of a married woman
    "me": dict(FOLK["blue"], sash="#e88a3c", head="#2f5fa8", kind="buryat", hat="buryat", chest=STEPS, glasses=True),
    "grandma": dict(FOLK["wine"], sash="#8e2f3c", head="#2f5fa8", kind="buryat-old", old=True, sleeve="#3f8d74", chest=ink("M0-92V-12", "#e8b13c", 3.4) + "".join(f'<circle cx="0" cy="{y}" r="2.6" fill="#fbf4e2" stroke="#3a0f18" stroke-width="1.4"/>' for y in (-80, -70, -60))),
    "herder": dict(FOLK["olive"], kind="man", head="#3a5a78"), "girl": FOLK["girl"], "musician": dict(FOLK["wine"], kind="man"),
    "cameleer": dict(FOLK["gold"], kind="woman", head="#3f8d74"), "hunter": FOX, "reindeer": dict(FOLK["teal"], kind="man", head="#7a4a28"),
    "tuva": dict(FOLK["brown"], coat="#7a4426", dark="#40210f", sash="#c4453c", trim="#d9a83e", head="#26222a", line="#241410", kind="tuva", cloth=ink(ring(-9, -70, 5, 5), "#d9a83e", 1.8) + ink(ring(9, -36, 5, 5), "#d9a83e", 1.8) + ink(ring(-9, -28, 5, 5), "#d9a83e", 1.8)),
    "buryat": dict(FOLK["blue"], sash="#e88a3c", head="#2f5fa8", kind="buryat", chest=STEPS), "buryat-woman": dict(FOLK["plum"], sash="#e8b13c", head="#c4453c", kind="buryat-woman", chest=STEPS, flare=3),
    "dukha": dict(FOLK["rose"], kind="woman", head="#7a5aa0"), "oirat": dict(FOLK["red"], coat="#b8321f", dark="#5f1510", sash="#2f7fae", head="#2f5fa8", kind="torguud", flare=5), "oirat-man": dict(FOLK["navy"], kind="man", head="#2f5fa8"),
    "kyrgyz": dict(FOLK["wine"], coat="#2f6a5a", dark="#15392f", sash="#2a2a30", trim="#d9a83e", head="#fbf6e8", line="#12251f", kind="elechek"), "kyrgyz-man": dict(FOLK["grey"], coat="#4a4a5a", dark="#24242e", sash="#8e2f24", trim="#d9c9a0", kind="kalpak", old=True),
    "uyghur": dict(FOLK["red"], coat="#e8b13c", dark="#a5432f", sash="#5c2146", trim="#fbf4e2", head="#8e2f3c", kind="doppa-woman", flare=9, cloth=ATLAS), "uyghur-old": dict(FOLK["grey"], coat="#3f6a7a", dark="#1c3640", sash="#e8b13c", head="#1f5a44", kind="doppa-old", old=True),
    "uyghur-man": dict(FOLK["wine"], coat="#efe6d0", dark="#b09c74", sash="#3a74a8", trim="#3a74a8", head="#26222a", line="#4a3a2c", kind="doppa"), "uyghur-young": dict(FOLK["olive"], coat="#8e4a2f", dark="#4a2414", sash="#efe6d0", head="#5c2146", kind="doppa"),
}


fringe = lambda y: shape(curve([(-13, y + 2), (-13, y - 9), (0, y - 15), (13, y - 9), (13, y + 2), (8, y - 6), (-8, y - 6)], True), HAIR, None)
plaits = lambda y, low, tone, hair=HAIR: "".join(ink(curve([(x * 12, y + 2), (x * 15, y + 18), (x * 13, y + low)]), hair, 6.4) + ink(f"M{x * 13 - 3} {y + low}h6", tone, 4) for x in (-1, 1))
beard = lambda y: shape(curve([(-11, y + 4), (-9, y + 18), (0, y + 27), (9, y + 18), (11, y + 4), (4, y + 7), (-4, y + 7)], True), "#f3eee0", "#8a8272", wide=2)


def tuvan_cap(y, back, tone, line, head):
    return (head + shape(parts([(-13, y - 7), (-12, y - 17), (0, y - 21), (12, y - 17), (13, y - 7)], [(13, y - 7), (-13, y - 7)]), tone, line, wide=2.4) + shape(parts([(-17, y - 14), (0, y - 10), (17, y - 14)], [(17, y - 14), (15, y - 4)], [(15, y - 4), (0, y - 2), (-15, y - 4)], [(-15, y - 4), (-17, y - 14)]), "#26222a", line, wide=2.4)
            + ink(f"M0 {y - 21}V{y - 29}", OCHRE, 3) + f'<circle cx="0" cy="{y - 31}" r="3.6" fill="#c4392c" stroke="{line}" stroke-width="1.8"/>' + ink(curve([(-2, y - 28), (-14, y - 18), (-19, y + 2)]), "#c4392c", 2.4))


def buryat_hat(y, back, tone, line, head):
    """A pointed crown, sewn in lines, over an upturned brim; the red tassel stands for the rays of the sun."""
    y -= 5
    crown = parts([(-13, y - 10), (-7, y - 26), (0, y - 40)], [(0, y - 40), (7, y - 26), (13, y - 10)], [(13, y - 10), (-13, y - 10)])
    return (head + shape(crown, tone, line, wide=2.6) + inside(crown, *(ink(f"M-14 {y - k}Q0 {y - k + 4} 14 {y - k}", CREAM, 1.4) for k in (15, 21, 27))) + ink(f"M-2 {y - 38}L-11 {y - 18}M2 {y - 38}L11 {y - 18}M0 {y - 38}V{y - 17}", "#c4392c", 2.8)
            + shape(parts([(-19, y - 17), (0, y - 10), (19, y - 17)], [(19, y - 17), (15, y - 4)], [(15, y - 4), (0, y - 1), (-15, y - 4)], [(-15, y - 4), (-19, y - 17)]), "#26222a", line, wide=2.4) + f'<circle cx="0" cy="{y - 42}" r="3.4" fill="#e8b13c" stroke="{line}" stroke-width="1.8"/>')


def small_hat(y, back, tone, line, head):
    return plaits(y, 44, "#e8b13c") + head + shape(parts([(-13, y - 5), (-12, y - 18), (12, y - 18), (13, y - 5)], [(13, y - 5), (0, y - 9), (-13, y - 5)]), tone, line, wide=2.4) + ink(f"M-13 {y - 8}Q0 {y - 12} 13 {y - 8}", OCHRE, 3) + ink(f"M0 {y - 18}q10-6 13 6M0 {y - 18}q7-3 9 8", "#c4392c", 2.6)


def doppa(y, back, tone, line, head):
    top = parts([(-14, y - 5), (-11, y - 18)], [(-11, y - 18), (0, y - 24), (11, y - 18)], [(11, y - 18), (14, y - 5)], [(14, y - 5), (0, y - 9), (-14, y - 5)])
    return head + shape(top, tone, line, wide=2.4) + inside(top, ink(f"M0 {y - 24}V{y - 8}", line, 1.6), *(ink(curve([(x - 4, y - 10), (x, y - 17), (x + 4, y - 10)]), CREAM, 1.8) for x in (-7, 7)), ink(f"M-14 {y - 7}Q0 {y - 11} 14 {y - 7}", CREAM, 1.8))


def kalpak(y, back, tone, line, head):
    """Ak kalpak: white felt, four sides, high as a mountain with snow on it."""
    y -= 5
    top = parts([(-15, y - 9), (-12, y - 26), (-5, y - 38)], [(-5, y - 38), (0, y - 41), (5, y - 38)], [(5, y - 38), (12, y - 26), (15, y - 9)], [(15, y - 9), (-15, y - 9)])
    return head + shape(top, "#fbf6e8", line, fade("#b7a98c", 15, y - 8, -4, y - 28, .7), wide=2.6) + ink(f"M0 {y - 40}V{y - 10}M-12 {y - 20}q5-7 9 0M3 {y - 20}q5-7 9 0", "#2a2a30", 1.8) + shape(parts([(-19, y - 14), (0, y - 9), (19, y - 14)], [(19, y - 14), (16, y - 4)], [(16, y - 4), (0, y - 2), (-16, y - 4)], [(-16, y - 4), (-19, y - 14)]), "#26222a", line, wide=2.2) + ink(f"M0 {y - 41}q7 3 6 14", "#2a2a30", 2.4)


def elechek(y, back, tone, line, head):
    """Metres of white cloth, wound round the head."""
    wound = parts([(-17, y - 3), (-20, y - 17), (-15, y - 31), (0, y - 36), (15, y - 31), (20, y - 17), (17, y - 3)], [(17, y - 3), (0, y - 9), (-17, y - 3)])
    under = shape(curve([(-14, y - 4), (-15, y + 12), (0, y + 24), (15, y + 12), (14, y - 4), (9, y + 9), (0, y + 13), (-9, y + 9)], True), tone, line, wide=2.4)
    return head + under + shape(wound, tone, line, fade("#b7a98c", 18, y - 4, -4, y - 24, .8), wide=2.6) + ink(f"M-19 {y - 12}Q0 {y - 19} 19 {y - 14}M-19 {y - 20}Q0 {y - 27} 18 {y - 23}M-15 {y - 28}Q0 {y - 33} 13 {y - 31}", "#a89a80", 1.7) + ink(f"M-15 {y - 7}Q0 {y - 13} 15 {y - 7}", "#c4392c", 2.8)


def buryat_old(y, back, tone, line, head):
    """Grey plaits, and coral and silver beside the face."""
    jewels = "" if back else "".join(ink(f"M{x * 15} {y + 1}V{y + 13}", "#e9ecec", 3.4) + f'<circle cx="{x * 15}" cy="{y + 15}" r="3.4" fill="#c4392c" stroke="{line}" stroke-width="1.5"/>' for x in (-1, 1))
    return plaits(y, 34, "#c4392c", "#8f8c88") + buryat_hat(y, back, tone, line, head) + jewels


HATS = {
    "buryat-old": buryat_old,
    "bare": lambda y, back, tone, line, head: head + ("" if back else fringe(y)), "tuva": tuvan_cap, "buryat": buryat_hat, "buryat-woman": lambda y, back, tone, line, head: plaits(y, 40, "#c4392c") * (not back) + buryat_hat(y, back, tone, line, head) + plaits(y, 40, "#c4392c") * back,
    "torguud": small_hat, "doppa": doppa, "doppa-old": lambda y, *rest: doppa(y, *rest) + beard(y), "doppa-woman": lambda y, back, tone, line, head: plaits(y, 50, "#e8b13c") * (not back) + doppa(y, back, tone, line, head) + plaits(y, 50, "#e8b13c") * back, "kalpak": kalpak, "elechek": elechek,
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
    if who.get("glasses") and not back:
        looks += glasses((-5.2, 5.2), y, 10)
    if kind == "fox":
        flaps = "".join(shape(curve([(x * 9, y - 8), (x * 18, y - 2), (x * 17, y + 13), (x * 9, y + 10)], True), tone, "#5a2f12", wide=2.4) for x in (-1, 1))
        return hair + looks + flaps + shape(curve([(-17, y - 5), (-13, y - 17), (0, y - 23), (13, y - 17), (17, y - 5), (0, y - 9)], True), tone, "#5a2f12", fade("#7a3a10", 12, y, -4, y - 20, .8), wide=2.8)
    if kind in HATS:
        return HATS[kind](y, back, tone, line, hair + looks)
    return (hair + looks + shape(parts([(-13, y - 7), (-8, y - 19), (0, y - 31)], [(0, y - 31), (8, y - 19), (13, y - 7)], [(13, y - 7), (-13, y - 7)]), tone, line, wide=2.6)
            + shape(curve([(-17, y - 6), (0, y - 12), (17, y - 6), (16, y - 1), (0, y - 5), (-16, y - 1)], True), "#7a4a28", HAIR, wide=2.4) + f'<circle cx="0" cy="{y - 32}" r="3" fill="{RUST}"/>')


def front(who, t=0.0, back=False, hands=None, held="", boots=True):
    """Somebody who looks at us, or walks away from us, at the time t of a step pair; 110 high, on y = 0. `held` is drawn before the hands."""
    line, coat, dark, step = who["line"], who["coat"], who["dark"], sin(t)
    up = 1.6 * abs(cos(t)) if hands is None else 0
    feet = "".join(shape(parts([(x - 6, -19 - high), (x - 8, -2 - high)], [(x - 8, -2 - high), (x + 8, -2 - high)], [(x + 8, -2 - high), (x + 6, -19 - high)]), "#4a2a1c", HAIR, wide=2.6) for x, high in ((-8, 7 * max(0, step)), (8, 7 * max(0, -step)))) if boots else ""
    low = 23 + who.get("flare", 0)
    robe = parts([(-14, -84), (-17, -56), (-low, -12)], [(-low, -12), (0, -8), (low, -12)], [(low, -12), (17, -56), (14, -84)], [(14, -84), (0, -90), (-14, -84)])
    body = shape(robe, coat, line, fade(dark, 24, -10, -6, -60, .95), wide=3) + inside(robe, who.get("cloth", ""), ink("M-40-15Q0-10 40-15", who["trim"], 4.4), ink("M-22-54Q0-48 22-54", who["sash"], 9), "" if back else who.get("chest") or ink(curve([(-2, -90), (3, -80), (13, -74), (14, -56)]), who["trim"], 3.6)) + ink("M-17-58Q0-53 17-58M-17.500-50Q0-45 17.500-50", line, 1.8)
    left, right = hands or ((-21, -46 + 6 * step), (21, -46 - 6 * step))
    arms = "".join(limb([(x * 13, -79), ((x * 13 + hand[0]) / 2 + x * 5, (-79 + hand[1]) / 2 + 3), hand], 9.4, who.get("sleeve", coat), line) + (shape(ring(x * 14, -76, 7.4, 8), who["sleeve"], line, wide=2.4) if "sleeve" in who else "") + f'<circle cx="{hand[0]}" cy="{hand[1]:.1f}" r="4.8" fill="{SKIN}" stroke="{line}" stroke-width="2.4"/>' for x, hand in ((-1, left), (1, right)))
    return feet + put(0, -up, (arms + body if back else body + held + arms) + bonnet(who, -99, back))


def hunter(lifts=False):
    """Burkitshi: a coat of dark cloth, a hat of fox fur, and the eagle on the thick glove."""
    eagle = (shape(parts([(0, 0), (-13, -14), (-12, -34), (-2, -46)], [(-2, -46), (10, -38), (13, -16), (9, 14)], [(9, 14), (0, 0)]), "#5e3a22", "#24140c", fade("#24140c", 10, 6, -4, -30, .8), wide=2.8)
             + shape(curve([(-8, -44), (-6, -55), (3, -57), (8, -48), (4, -40), (-4, -39)], True), "#c08a3e", "#24140c", wide=2.4) + shape("M-7-50L-15-46L-7-43Z", OCHRE, "#24140c", wide=2) + f'<circle cx="-2" cy="-50" r="1.7" fill="{HAIR}"/>' + ink("M-6-30Q-2-18-6-8M2-32Q6-18 3-4", "#8a5a34", 2.4))
    if lifts:
        eagle = "".join(put(-2, -34, shape(parts([(0, 0), (x * 16, -26), (x * 42, -34)], [(x * 42, -34), (x * 38, -20), (x * 32, -8), (x * 20, 4), (0, 14)]), "#5e3a22", "#24140c", fade("#24140c", x * 40, -30, x * 8, 0, .8), wide=2.6) + ink(f"M{x * 12}-8L{x * 32}-24M{x * 12} 0L{x * 27}-12", "#8a5a34", 2)) for x in (-1, 1)) + eagle
    return front(FOX, hands=((-31, -70), (20, -47)), held=limb([(-24, -68), (-34, -72)], 13, "#8a5a34", "#3a1f10") + put(-34, -76, eagle))


def musician(playing):
    """He sits on the grass, the morin khuur between his knees."""
    who = WHO["musician"]
    knees = parts([(-15, -58), (-33, -18), (-36, -2)], [(-36, -2), (0, 3), (36, -2)], [(36, -2), (33, -18), (15, -58)], [(15, -58), (-15, -58)])
    robe = shape(knees, who["coat"], who["line"], fade(who["dark"], 34, 0, -10, -44, .95), wide=3) + inside(knees, ink("M-38-4Q0 1 38-4", who["trim"], 4))
    hand, x = lambda x, y: f'<circle cx="{x}" cy="{y}" r="4.8" fill="{SKIN}" stroke="{who["line"]}" stroke-width="2.4"/>', 26 - 9 * playing
    return (inside("M-80-200H80V-6H-80Z", put(0, 26, front(who, hands=((-20, -78), (x, -46)), boots=False))) + robe + put(-9, -3, fiddle(), .52, turn=-7)
            + ink(f"M{x} -18L{x - 50} -25", BROWN, 4) + ink(f"M{x} -15L{x - 50} -22", CREAM, 1.6) + hand(-20, -54) + hand(x, -19))


# ---------- what they play ----------
def igil():
    """Two strings of horsehair on a body like a pear, and a horse's head on the neck."""
    body = curve([(-9, -78), (-20, -58), (-27, -30), (-15, -6), (0, 3), (15, -6), (27, -30), (20, -58), (9, -78)], True)
    head = curve([(-5, -166), (-9, -184), (-3, -198), (8, -200), (22, -186), (30, -178), (25, -171), (12, -174), (7, -164)], True)
    return (shape("M-8-60L-6-168H6L8-60Z", "#b8803e", HAIR, wide=4.4) + ink("M-17-152L17-146M-17-140L17-134", BROWN, 5.4) + shape(head, "#c98a45", BROWN, wide=3.2) + ink("M5-199L7-209L12-199", BROWN, 3.4) + eye(13, -187, 2.2)
            + shape(body, "#e0a85a", BROWN, fade(RUST, 26, 0, -8, -50, .8), wide=4) + ink("M-3-164L-4-16M3-164L4-16", CREAM, 1.8) + ink("M-11-21H11", BROWN, 5))


def lute(long, wide, tone, head=""):
    """A plucked or bowed lute that stands on y = 0: how long its neck, how wide its body."""
    body = curve([(-5, -74), (-wide * .72, -52), (-wide, -26), (-wide * .6, -5), (0, 2), (wide * .6, -5), (wide, -26), (wide * .72, -52), (5, -74)], True)
    return shape(f"M-5-60L-4 {-long}H4L5-60Z", "#7a3a20", HAIR, wide=3.8) + ink(f"M-12 {-long + 8}H4M-4 {-long + 18}H12", BROWN, 4.4) + head + shape(body, tone, BROWN, fade(RUST, wide, 0, -8, -50, .8), wide=3.6) + ink(f"M-2 {-long + 4}L-2-14M2 {-long + 4}L2-14", CREAM, 1.6) + ink("M-9-18H9", BROWN, 4.4)


def seated(who, hands, thing="", over=""):
    """Somebody who sits with crossed legs: where the hands are, what is held, and what goes over it all."""
    knees = parts([(-15, -52), (-36, -20), (-38, -3)], [(-38, -3), (0, 4), (38, -3)], [(38, -3), (36, -20), (15, -52)], [(15, -52), (-15, -52)])
    robe = shape(knees, who["coat"], who["line"], fade(who["dark"], 34, 0, -10, -40, .95), wide=3) + inside(knees, who.get("cloth", ""), ink("M-40-5Q0 2 40-5", who["trim"], 4))
    hand = lambda x, y: f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.8" fill="{SKIN}" stroke="{who["line"]}" stroke-width="2.4"/>'
    return inside("M-90-220H90V-8H-90Z", put(0, 30, front(who, hands=tuple((x, y - 30) for x, y in hands), boots=False))) + robe + thing + "".join(hand(*at) for at in hands) + over


def bow(x, y, long=56, rise=-8):
    return ink(f"M{x} {y}L{x - long} {y + rise}", BROWN, 4) + ink(f"M{x} {y + 3}L{x - long} {y + rise + 3}", CREAM, 1.6)


def throat_singer(t):
    x = 28 - 11 * t
    return seated(WHO["tuva"], ((-19, -56), (x, -20)), put(-9, -3, igil(), .54, turn=-7), bow(x, -20) + f'<circle cx="{x}" cy="-20" r="4.8" fill="{SKIN}" stroke="#241410" stroke-width="2.4"/>') + (ink("M-4-64q4 4 8 0", "#7c1f26", 3.4) if t else "")


def tovshuur(t):
    return seated(WHO["oirat-man"], ((-37, -62), (15, -25 - 7 * t)), put(17, -14, lute(116, 21, "#c9652c", ink(curve([(0, -114), (-6, -124), (2, -132), (10, -126)]), BROWN, 5)), .72, turn=-52))


def biyelgee(k):
    """She dances half sitting; the shoulders and the hands tell of work in the ger."""
    poses = [((-42, -86), (34, -58)), ((-36, -104), (40, -78)), ((-34, -58), (42, -86)), ((-40, -78), (36, -104))]
    feet = "".join(shape(parts([(x - 7, -20), (x - 8, -2)], [(x - 8, -2), (x + 8, -2)], [(x + 8, -2), (x + 7, -20)]), "#4a2a1c", HAIR, wide=2.6) for x in (-19, 19))
    return feet + put(0, 13, front(WHO["oirat"], hands=poses[k], boots=False), turn=(-3, 0, 3, 0)[k])


def milking(t, deer):
    """She milks a reindeer cow."""
    pail = shape(parts([(-9, -15), (-7, 0)], [(-7, 0), (7, 0)], [(7, 0), (9, -15)], [(9, -15), (-9, -15)]), "#c98a4a", BROWN, wide=2.6) + shape(ring(0, -15, 9, 3), "#fffdf4", BROWN, wide=2.2)
    return put(0, -9, deer, 1.1) + put(35, 5, seated(WHO["dukha"], ((-25, -33 - 5 * t), (-13, -29 + 5 * t))), .92) + put(12, 4, pail)


def felt_maker(t):
    """A shyrdak lies before her: horns of felt, cut out of two colours and sewn into one another."""
    rug = poly((-66, -16), (66, -16), (84, 26), (-84, 26))
    edge = "".join(shape(poly((x, y), (x + 9, y), (x + 4.5, y + (8 if y < 0 else -8))), CREAM, None) for y in (-15, 25) for x in range(-78, 78, 13))
    field = poly((-54, -7), (54, -7), (66, 17), (-66, 17))
    x, y = 20 + 9 * t, -22 - 17 * t
    return (put(0, -14, seated(WHO["kyrgyz"], ((-18, -14), (x, y)))) + shape(rug, "#a82f2a", "#3a0f16", wide=3.2) + inside(rug, edge, shape(field, "#2f5f8a", "#f3ead2", wide=2.6), "".join(horns(a, 4, 13, "#f3ead2", 4.4) for a in (-40, 0, 40)))
            + ink(curve([(x, y - 14), (x + 6, y + 6), (12, -8)]), "#fbf4e2", 1.8))


def muqam(t):
    """Three on the supa, the raised place before the house: satar, dap and dutar."""
    deck = poly((-128, -30), (128, -30), (140, 0), (-140, 0))
    base = shape(poly((-140, 0), (140, 0), (136, 24), (-136, 24)), "#c99a62", "#4a2f1c", fade("#7a4f2c", 0, 26, 0, 2, .8), wide=3.4) + shape(deck, "#b8321f", "#4a1216", wide=3.4) + inside(deck, ink("M-130-24H130M-138-5H138", OCHRE, 3), *(horns(x, -14, 11, OCHRE, 2.6) for x in range(-112, 113, 28)))
    satar = put(-88, -10, seated(WHO["uyghur-old"], ((-17, -72), (22 - 11 * t, -26)), put(-8, -2, lute(208, 17, "#c98a45"), .62, turn=-5), bow(22 - 11 * t, -26, 50)))
    dap = put(0, -12, seated(WHO["uyghur-man"], ((1, -40), (34 - 6 * t, -50)), shape(ring(18, -52, 20, 21), "#f3e6c8", BROWN, fade("#b98f52", 36, -36, 10, -60, .7), wide=4.6) + ink(ring(18, -52, 15, 16), "#c4453c", 1.6, 'stroke-dasharray="2 7"')))
    dutar = put(88, -10, seated(WHO["uyghur-young"], ((38, -64), (-13, -24 - 6 * t)), put(-15, -13, lute(186, 21, "#e0a85a"), .6, turn=52)))
    return base + satar + dutar + dap


def atlas_dancer(k):
    poses = [((-26, -122), (40, -84)), ((-40, -100), (30, -118)), ((-40, -84), (26, -122)), ((-30, -118), (40, -100))]
    return front(WHO["uyghur"], (k / 4 + .1), k == 2, poses[k])


STUDS = "#e8e2cc"


def wrestler(k, tones=("#2c2b33", "#c4453c", "#2f7fae")):
    """A bökh of Inner Mongolia comes in with the leaps of a deer: a jacket of leather with studs, wide trousers, and the jangga round his neck."""
    jacket, sash, over = tones
    left, right = [(0, 13), (6, 6), (13, 0), (6, 6)][k]
    def leg(x, high):
        d = parts([(x * 3, -54), (x * 27, -44 - high * .5), (x * 25, -20 - high), (x * 18, -13 - high)], [(x * 18, -13 - high), (x * 7, -13 - high)], [(x * 7, -13 - high), (x * 3, -34)], [(x * 3, -34), (x * 3, -54)])
        return shape(parts([(x * 7, -16 - high), (x * 7, -2 - high)], [(x * 7, -2 - high), (x * 23, -2 - high)], [(x * 23, -2 - high), (x * 18, -16 - high)]), "#4a2a1c", HAIR, wide=2.6) + shape(d, "#f3ead2", "#4a3a2c", fade("#b7a682", x * 24, -14, x * 4, -50, .8), wide=3) + inside(d, shape(curve([(x * 7, -52), (x * 24, -40 - high * .5), (x * 20, -24 - high), (x * 9, -28 - high)], True), over, "#143b5c", wide=2), horns(x * 15, -36 - high * .7, 8, OCHRE, 2.2))
    chest = parts([(-14, -86), (-13, -52)], [(-13, -52), (13, -52)], [(13, -52), (14, -86)], [(14, -86), (0, -91), (-14, -86)])
    sides = "".join(shape(parts([(x * 7, -90), (x * 16, -86), (x * 15, -52)], [(x * 15, -52), (x * 8, -52)], [(x * 8, -52), (x * 7, -90)]), jacket, HAIR, wide=2.4) + "".join(f'<circle cx="{x * 11.4:.1f}" cy="{y}" r="1.7" fill="{STUDS}"/>' for y in range(-82, -52, 8)) for x in (-1, 1))
    lift = [(-8, 10), (4, 4), (10, -8), (4, 4)][k]
    arms = "".join(limb([(x * 14, -82), (x * 30, -84 + n * .4), (x * 46, -86 - n)], 9, SKIN, HAIR) + limb([(x * 14, -82), (x * 24, -83 + n * .2)], 11, jacket, HAIR) for x, n in ((-1, lift[0]), (1, lift[1])))
    silks = "".join(ink(curve([(x * .5, -90), (x, -78), (x * 1.1, -66 + abs(x) * .3)]), tone, 4.6) for x, tone in ((-15, "#2f7fae"), (-10, "#e8b13c"), (-5, "#c4453c"), (0, "#4f9a5c"), (5, "#fbf4e2"), (10, "#2f7fae"), (15, "#c4453c")))
    belt = shape(parts([(-16, -58), (0, -53), (16, -58)], [(16, -58), (16, -48)], [(16, -48), (0, -44), (-16, -48)], [(-16, -48), (-16, -58)]), sash, HAIR, wide=2.4)
    return leg(-1, left) + leg(1, right) + arms + shape(chest, SKIN, HAIR, wide=2.8) + sides + belt + silks + bonnet(dict(line=HAIR, head=HAIR, kind="bare"), -100, False)


def grapple(t):
    """Two of them hold each other by the jacket."""
    def one(jacket, trousers, patch, low):
        lean = 3 * (1 if t else -1)
        leg = lambda hip, knee, foot, tone: limb([hip, knee, foot], 15, tone, "#4a3a2c") + shape(ring(foot[0] + 3, foot[1] + 5, 9, 5), "#4a2a1c", HAIR, wide=2.4)
        back = limb([(-40, -50), (-22 + lean, -72 - low), (-12 + lean, -83 - low)], 23, jacket, HAIR)
        studs = "".join(f'<circle cx="{-36 + 7 * i + lean * i / 4:.0f}" cy="{-56 - 7 * i - low * i / 4:.0f}" r="1.8" fill="{STUDS}"/>' for i in range(4))
        return (leg((-40, -46), (-30, -26), (-22 - 5 * t, -6), trousers) + leg((-42, -46), (-54, -24), (-58 + 5 * t, -6), trousers) + shape(ring(-46, -34, 9, 11), patch, None) + back + studs + ink("M-50-51L-31-45", patch, 6)
                + limb([(-14 + lean, -82 - low), (2, -92 - low), (16, -80)], 8.6, SKIN, HAIR) + limb([(-14 + lean, -82 - low), (-6, -86 - low)], 11, jacket, HAIR) + put(-4 + lean, -96 - low, shape(ring(0, 0, 11, 11.5), SKIN, HAIR, wide=2.6) + shape(curve([(-11, 2), (-11, -8), (0, -13), (10, -8), (4, -5), (-4, -3)], True), HAIR, None)))
    return put(0, 0, one("#6a3a22", "#e8dcc0", "#4f9a5c", 4), flip=True) + one("#2c2b33", "#f3ead2", "#c4453c", -3)


def dancer(man, back, t):
    """One of the ring: the hands are in those of the neighbours."""
    return put(0, -5 * t, front(WHO["buryat" if man else "buryat-woman"], .25 + .5 * t, back, ((-36, -58), (36, -58))))


def fire(k):
    wave = lambda i: 5 * math.sin(math.tau * (k / 4 + i / 3))
    flame = lambda w, h, tone, line: shape(parts([(-w, -8), (-w * .9, -h * .45), (-w * .3 + wave(0), -h * .66), (wave(1), -h)], [(wave(1), -h), (w * .4, -h * .62), (w * .5 + wave(2) * .5, -h * .8), (w, -h * .34), (w * .9, -8)], [(w * .9, -8), (0, 0), (-w, -8)]), tone, line, wide=3)
    logs = "".join(ink(f"M{a} {b}L{c} {d}", BROWN, 13) + ink(f"M{a} {b}L{c} {d}", "#8a5a34", 7) for a, b, c, d in ((-34, 0, 22, -12), (34, 0, -22, -12), (-20, 4, 22, 4)))
    return grain(ring(0, -4, 74, 26), spot("#f6b24a", 0, -4, 72, .8)) + logs + flame(24, 78, FLAME, "#8e2f24") + flame(13, 44, OCHRE, None)


# ---------- where they live ----------
def log_yurt(door_tone="#c4702f"):
    """Bulgaahan, the wooden yurt of the Buryats: eight walls of logs, and grass on the roof."""
    line, tone = "#2e1c12", "#8a5a34"
    corners = [(-118, -6), (-58, 14), (58, 14), (118, -6)]
    out = ground(0, 8, 142)
    for (a, y1), (b, y2), shade in zip(corners, corners[1:], ("#6e4628", tone, "#5a3820")):
        out += shape(poly((a, y1), (b, y2), (b, y2 - 74), (a, y1 - 74)), shade, None) + "".join(ink(f"M{a} {y1 - 9 * k - 5}L{b} {y2 - 9 * k - 5}", line, 1.9) for k in range(8)) + ink(f"M{a} {y1}L{b} {y2}", line, 3.4)
    ends = "".join(shape(ring(x, y - 9 * k - 5, 4.6, 4.4, 8), "#c99a62", line, wide=1.7) for x, y in corners for k in range(8))
    door = box(-20, -46, 40, 58)
    out += ends + shape(door, door_tone, line, fade(line, 20, 10, -10, -40, .8), wide=3.4) + ink("M0-46V12M-13-20h5M8-20h5", line, 2.4)
    roof = parts([(-136, -78), (-60, -122), (-24, -146)], [(-24, -146), (0, -141), (24, -146)], [(24, -146), (60, -122), (136, -78)], [(136, -78), (64, -56), (-64, -56), (-136, -78)])
    blades = "".join(ink(f"M{x} {y}l{-3 + x % 7} -11", PINE, 2.2) for x, y in ((-104, -88), (-84, -104), (-66, -86), (-52, -112), (-36, -76), (-20, -100), (-6, -122), (12, -84), (26, -112), (44, -92), (58, -110), (78, -84), (98, -90), (-92, -74), (0, -66), (66, -68)))
    return out + shape(roof, "#7fa84a", line, fade(PINE, 120, -60, -20, -130, .9), wide=4) + blades + ink("M-130-76Q-64-52 0-52T130-76", "#6e4628", 5) + shape(poly((-24, -144), (24, -144), (15, -158), (-15, -158)), tone, line, wide=3)


def grandmas_home():
    """Bulgaahan with a blue door, and the milk can beside it."""
    can = shape(parts([(-17, -30), (-15, -6), (-9, 0)], [(-9, 0), (9, 0)], [(9, 0), (15, -6), (17, -30)], [(17, -30), (-17, -30)]), "#b8c4c6", "#2f3b40", fade("#5c6d74", 14, 0, -6, -24, .8), wide=3) + shape(ring(0, -30, 17, 5), CREAM, "#2f3b40", wide=2.6)
    return log_yurt(SKY) + put(-152, 10, can)


def serge():
    """Three posts for the horses of guests, with silk round them."""
    post = lambda x, h: ink(f"M{x} 0V{-h}", BROWN, 13) + ink(f"M{x}-1V{-h + 1}", "#b8803e", 8) + ink("".join(f"M{x - 6} {-h * k}h12" for k in (.42, .66, .86)), BROWN, 3.4) + shape(poly((x - 7, -h), (x + 7, -h), (x, -h - 13)), "#c4453c", BROWN, wide=2.6)
    silk = lambda x, y, tone: ribbon([(x + 5, y), (x + 15, y + 5), (x + 20, y + 18), (x + 26, y + 26)], 9, tone, "#143b5c", "#174a70")
    return ground(0, 0, 60) + post(-34, 104) + post(0, 128) + post(34, 104) + silk(-34, -62, SKY) + silk(0, -78, "#fbf4e2") + silk(34, -62, "#e8b13c")


def mud_house():
    """Walls of sun-dried brick, a flat roof, a carved door, and vines on a trellis in front."""
    line, wall = "#4a2f1c", "#dcb27a"
    front_ = poly((-150, 0), (150, 0), (150, -92), (-150, -92))
    roof = poly((-156, -92), (156, -92), (136, -116), (-136, -116))
    bricks = "".join(ink(f"M{x} {y}h{w}", "#b98a54", 1.8) for x, y, w in ((-140, -20, 22), (-108, -34, 18), (-136, -66, 24), (112, -18, 24), (96, -74, 20), (118, -52, 20), (-96, -78, 18), (60, -80, 16)))
    windows = "".join(shape(parts([(x - 15, -28), (x - 15, -58)], [(x - 15, -58), (x, -70), (x + 15, -58)], [(x + 15, -58), (x + 15, -28)], [(x + 15, -28), (x - 15, -28)]), "#2f7f8e", line, wide=3) + ink(f"M{x} -66V-28M{x - 15} -46H{x + 15}", "#e8d9b0", 2.2) for x in (-88, 84))
    door = shape(parts([(-24, 0), (-24, -56)], [(-24, -56), (0, -74), (24, -56)], [(24, -56), (24, 0)], [(24, 0), (-24, 0)]), "#8a4a26", line, fade("#4a2414", 24, 0, -10, -50, .8), wide=3.6) + ink("M0-70V0", line, 2.4) + horns(-12, -34, 9, OCHRE, 2) + horns(12, -34, 9, OCHRE, 2)
    vine = "".join(shape(ring(x, y, 13, 8, 7), tone, PINE, wide=2) for x, y, tone in ((-138, -120, LEAF), (-112, -126, OLIVE), (-86, -120, "#7aa545"), (-60, -127, LEAF), (-34, -121, OLIVE), (-8, -127, "#7aa545"), (18, -121, LEAF), (44, -127, OLIVE), (70, -121, "#7aa545"), (96, -127, LEAF), (122, -120, OLIVE), (144, -124, LEAF)))
    grapes = "".join("".join(f'<circle cx="{x + a}" cy="{-106 + b}" r="3.6" fill="#7a4a86" stroke="#33183a" stroke-width="1.4"/>' for a, b in ((-4, 0), (4, 0), (0, 5), (-2, 10), (2, 10), (0, 15))) for x in (-124, -46, 34, 108))
    return ground(0, 2, 170, "#8a5a2a") + shape(front_, wall, line, fade("#a5713c", 150, 0, 20, -70, .8), wide=4) + bricks + windows + door + shape(roof, "#eccd98", line, wide=4) + ink("M-148 0V-118M-52 2V-118M52 2V-118M148 0V-118", line, 7) + ink("M-148-1V-117M-52 1V-117M52 1V-117M148-1V-117", "#a8703a", 3.4) + ink("M-156-116H156", line, 7) + ink("M-155-116H155", "#a8703a", 3.4) + vine + grapes


def khiimori(k):
    """Wind horses before the door: five colours between two poles."""
    out = ground(0, 0, 56) + "".join(ink(f"M{x} 0V-140", BROWN, 7) + ink(f"M{x}-1V-139", "#d9a85c", 3.4) + shape(poly((x - 5, -140), (x + 5, -140), (x, -154)), OCHRE, BROWN, wide=2.2) for x in (-46, 46)) + ink(curve([(-46, -128), (0, -118), (46, -128)]), BROWN, 2.6)
    for i, tone in enumerate(("#2f7fae", "#fbf4e2", "#c4453c", "#4f9a5c", "#e8b13c")):
        x, y, wave = -38 + i * 16, -121 + (4 - abs(i - 2) * 2.4), 4 * math.sin(math.tau * (k / 4 + i * .2))
        flag = parts([(x - 7, y - 2), (x + 7, y - 2)], [(x + 7, y - 2), (x + 9 + wave * .5, y + 16), (x + 7 + wave, y + 36)], [(x + 7 + wave, y + 36), (x - 7 + wave, y + 36)], [(x - 7 + wave, y + 36), (x - 5 + wave * .5, y + 16), (x - 7, y - 2)])
        ink_ = "#4a3a2c"
        out += shape(flag, tone, ink_, wide=2.2) + put(x + wave * .5, y + 18, ink("M-4 5L-3 0H2L4 5M-3 0L-5-5L-7-3M2 0L5-3", ink_, 1.7))
    return out


def home(who):
    """Whose ger it is one sees from afar: the felt, the band under the roof, the door, and what is sewn on."""
    line = BROWN
    row = lambda y, xs, size, tone, wide: "".join(horns(x, y, size, tone, wide) for x in xs)
    looks = {
        "herder": dict(felt="#d6c7a8", shade="#8a7652", band="#7a4a28", door="#3f8d74", wood="#1d5147", flap="#8a5a34", dark="#4a2a16", sign="".join(shape(poly((x, y), (x + a, y - 4), (x + a + 4, y + b), (x + 3, y + b + 3)), tone, "#5a4a3c", wide=2.2) + ink(f"M{x + 5} {y + 5}l{a - 6}-3M{x + 7} {y + b - 3}l{a - 6}-3", "#8a7652", 1.6, 'stroke-dasharray="4 4"') for x, y, a, b, tone in ((-104, -108, 30, 18, "#b79a6a"), (62, -122, 24, 16, "#e6dabc"), (84, -44, 30, 22, "#b79a6a")))),
        "musician": dict(band="#b8321f", door=SKY, wood="#174a70", flap="#b8321f", dark="#48121a", sign=row(-32, (-114, -66, 66, 114), 20, "#b8321f", 5) + row(-104, (-76, 76), 26, "#d9a23a", 5)),
        "cameleer": dict(felt="#efdcae", shade="#b98f52", band=OCHRE, door="#c4453c", wood="#7c1f26", flap="#d8762f", dark="#7a3312", sign=ink("M-150-30Q0-6 -30-10M150-30Q90-14 32-11", "#c98f3e", 5, 'stroke-dasharray="1 13"') + ink("M-148-46Q-90-30-32-28M148-46Q90-30 32-28", "#c4453c", 3.4)),
        "tuva": dict(felt="#d9d0bd", shade="#8a8272", band="#4a3a34", door="#3a6a9a", wood="#1c3a5c", flap="#8a8272", dark="#3a342c", sign=ink("M-40-138L-120-92M40-138L120-92M-14-137L-52-64M14-137L52-64", "#4a3a34", 3.4)),
        "oirat": dict(felt="#f3ead2", shade="#a89878", band="#c4453c", door="#c4453c", wood="#6a1f1c", flap="#c4453c", dark="#4a1216", sign=ink("M-162-58Q-90-40-30-37M162-58Q90-40 30-37", "#2f7fae", 4) + row(-104, (-76, 76), 24, "#c4453c", 4.6)),
        "kyrgyz": dict(felt="#efe9dc", shade="#a39c90", band="#a82f2a", door="#a82f2a", wood="#4a1216", flap="#efe9dc", dark="#5a544a", sign=ink("M-38-138L-116-84L-156-20M38-138L116-84L156-20M-116-84L-70-20M116-84L70-20", "#a82f2a", 4.6) + row(-32, (-120, 120), 20, "#a82f2a", 4.6)),
        "inner": dict(band="#2f6fae", door="#3f8d54", wood="#1d4a2c", flap="#2f6fae", sign=put(0, 0, ink("M-150-70Q-90-52-30-50M150-70Q90-52 30-50", "#2f6fae", 6) + row(-104, (-78, 78), 28, "#2f6fae", 5.4)) + row(-30, (-112, -70, 70, 112), 18, "#2f6fae", 4.4)),
        "hunter": dict(felt="#cdc3b4", shade="#7f7264", band="#7a2030", door="#8e2f24", wood="#48121a", flap="#7a2030", dark="#3a0f16",
                       sign=ink("M-160-14Q-90 6-30 9M160-14Q90 6 30 9", "#7a2030", 9) + row(-34, (-126, -84, -46, 46, 84, 126), 19, "#7a2030", 5) + row(-104, (-84, -30, 30, 84), 24, "#2f2a30", 5)),
    }
    out = ger(4, **looks[who])
    if who in ("hunter", "kyrgyz"):                         # the roof of a kiiz ui and of a boz ui is higher and rounder
        out = f'<g transform="scale(.96 {1.2 if who == "hunter" else 1.3})">{out}</g>'
    if who == "herder":                                     # and power from the sun for lamp and telephone
        panel = poly((188, -44), (246, -52), (256, -14), (196, -6))
        out += ink("M224-30L232 6M196-8L190 6", line, 5) + shape(panel, "#2a4a80", "#16243c", fade("#16243c", 250, -10, 200, -40, .8), wide=3) + inside(panel, ink("M207-50L215 0M227-54L236 0M180-26L260-36", "#9fc0dc", 1.8))
    return ground(0, 6, 190) + out


def urts():
    """The tent of the reindeer herders: poles, and canvas around them."""
    cone = parts([(-9, -128), (-38, -62), (-62, 0)], [(-62, 0), (0, 9), (62, 0)], [(62, 0), (38, -62), (9, -128)], [(9, -128), (-9, -128)])
    poles = "M-26-166L10-118M-8-172L2-118M12-172L-4-118M30-164L-10-118"
    return (ground(0, 2, 78, SHADOW) + ink(poles, BROWN, 7) + ink(poles, "#b8692c", 3) + shape(cone, "#efe2c2", "#5a4a3c", fade("#a08c68", 62, 0, -10, -60, .95), wide=4) + inside(cone, ink("M-3-128L-24 8M8-128L36 6", "#8d7a5a", 2.4))
            + shape(parts([(-2, -66), (-17, 6)], [(-17, 6), (14, 6)], [(14, 6), (-2, -66)]), "#4a3428", "#2a1b18", wide=3))
