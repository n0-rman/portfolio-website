#!/usr/bin/env python3
"""Paints the game of the morin khuur in the manner of the wallpaper (tools/paint.py): desktop/art/khuur/*.webp, and writes where each listener
lies in things.webp to desktop/games/khuur/things.js.

    python tools/khuur.py                things, neck, bow, beads, medal
    python tools/khuur.py neck medal     only these
"""
import sys

from camp import BAY, HAIR, WHITE, ger
from ger import fiddle, hammers, horns, ring
from paint import (BROWN, CREAM, DEEP, FLAME, OCHRE, PINE, ROOT, RUST, SKY, SLATE,
                   camel, curve, fade, grain, ink, inside, mound, pack, paint, parts, peak, put, ribbon, shape, spot)
from race_things import FIELD, FOLK, disc, goat, ground, nag, poly, sheep
from steppe import WHO, front, musician

HIT, STRINGS = 130, (86, 42)                                # where the bow crosses the strings, and how low the thick one and the thin one lie


def on_grass(draw, wide, size, flip=False):
    return lambda: put(260, 320, ground(0, 0, wide) + draw(), size, flip=flip)


THINGS = {
    **{f"player-{n}": on_grass(lambda n=n: musician(.75 * n - 1.5), 62, 1.45) for n in range(5)}, "ger": on_grass(lambda: ger(4), 190, .86), "kid": on_grass(lambda: goat("#f3ead6", "#b3a88f"), 34, .92), "sheep": on_grass(lambda: sheep("#4a3a34"), 34, 1.12),
    "horse": on_grass(lambda: nag(*BAY), 70, 1.12), "foal": on_grass(lambda: nag(*WHITE), 70, .72), "camel": on_grass(lambda: put(-210, 0, camel("#c98548", "#94522a", "#57301a", saddle=False)), 150, .55), "calf": on_grass(lambda: put(-210, 0, camel("#dfb06a", "#b07a3e", "#6d4424", saddle=False)), 150, .33),
    "girl": on_grass(lambda: front(FOLK["girl"]), 26, .98), "grandma": on_grass(lambda: front(WHO["grandma"], hands=((-10, -58), (10, -58))), 30, 1.18),
}


def neck():
    """The instrument, laid down: at the left its body with the bridge, then the long neck; two strings of horsehair run over it."""
    wide, high = 1400, 128
    board = f"M150 18H{wide + 20}V110H150Z"
    body = parts([(-30, -6), (120, 2), (262, 22)], [(262, 22), (270, 64), (262, 106)], [(262, 106), (120, 126), (-30, 134)], [(-30, 134), (-30, -6)])
    out = [shape(board, "#6d341f", HAIR, fade("#3a1810", 0, 112, 0, 40, .9), wide=4), "".join(hammers(300, y, wide - 290, 7, "#c98a3e", 2.2) for y in (21, 100)),
           shape(body, "#c9652c", BROWN, fade(RUST, 0, 132, 0, 40, .9), wide=4.4), inside(body, ink("M-30 12L120 17L250 35M-30 116L120 111L250 93", OCHRE, 4)), horns(26, 60, 26, OCHRE, 4), horns(208, 62, 17, OCHRE, 3.4),
           shape(poly((66, 30), (78, 27), (80, 101), (66, 98)), "#e9c48a", BROWN, fade("#a5622a", 82, 100, 68, 50, .8), wide=3.4)]
    for y, thick in ((STRINGS[1], 3), (STRINGS[0], 5)):
        out.append(ink(f"M-20 {y + (64 - y) * .3:.0f}L72 {y}H{wide + 20}", HAIR, thick + 3.4) + ink(f"M-20 {y + (64 - y) * .3:.0f}L72 {y}H{wide + 20}", "#f7ecd0", thick))
    return wide, high, "".join(out)


def bow():
    """It crosses the strings; its middle is at 30, 120."""
    stick = curve([(17, 12), (9, 60), (7, 120), (9, 180), (17, 228)])
    return 60, 240, (ink("M33 20V220", HAIR, 12) + ink("M33 20V220", "#fdf6e4", 7.4) + ink("M31 24V216", "#cdbb92", 1.4) + ink(stick, HAIR, 10) + ink(stick, "#c4501c", 5) + shape(poly((8, 6), (40, 10), (40, 24), (14, 26)), OCHRE, HAIR, wide=3) + shape(poly((14, 214), (40, 216), (40, 230), (8, 234)), OCHRE, HAIR, wide=3))


def beads():
    """What comes along the strings: a red knot for the thick one, a blue flower for the thin one."""
    knot = shape(poly((32, 6), (58, 32), (32, 58), (6, 32)), "#d2482c", "#48121a", fade("#7c1f26", 44, 56, 26, 14, .9), wide=4) + shape(poly((32, 20), (44, 32), (32, 44), (20, 32)), OCHRE, "#48121a", wide=2.6)
    petals = "".join(put(32, 32, shape(ring(0, -15, 9, 11), "#3f93c8", "#143b5c", fade("#174a70", 4, -4, -2, -20, .8), wide=3.2), turn=45 * n) for n in range(8))
    return [knot, petals + shape(ring(32, 32, 9.5, 9.5), CREAM, "#143b5c", wide=3)]


def medal():
    """0: practice, the fiddle against the ger. 1: the horse's head before the hills. 2: the same with a khadag, for whom everybody listened."""
    head = lambda size, y: put(92, y, fiddle(), size)
    hills = lambda sky, tone: f'<path d="{FIELD}" fill="{sky}"/>' + grain(FIELD, fade(tone, 0, 20, 0, 110, .9)) + peak(50, 132, 84, 70, "violet", 7, .3) + peak(152, 132, 80, 58, "gold", 4) + mound([(0, 134), (60, 124), (130, 128), (200, 136)], 200, 5, wide=3)
    leant = put(60, 156, ger(4), .3) + put(136, 160, fiddle(), .56, turn=14)
    silk = ribbon([(92, 74), (118, 84), (128, 108), (152, 118), (170, 108)], 17, SKY, "#143b5c", "#174a70") + ribbon([(92, 74), (70, 90), (66, 116), (44, 128), (30, 120)], 17, "#5fa8cf", "#143b5c", "#174a70")
    return [disc("#94a6ae", ("#e3eaea", SKY), "#8dbcbb", SLATE) + inside(FIELD, hills("#8dbcbb", DEEP), leant), disc("#3f8f74", (CREAM, OCHRE), "#f6dca0", PINE) + inside(FIELD, hills("#f6dca0", OCHRE), head(.8, 184)),
            disc(RUST, (OCHRE, CREAM), "#f6c26a", BROWN, spot("#fbe3a0", 100, 84, 62, 1)) + inside(FIELD, hills("#f6c26a", FLAME), head(.8, 184)) + silk]


if __name__ == "__main__":
    (ROOT / "desktop" / "art" / "khuur").mkdir(exist_ok=True)
    chosen, layers = sys.argv[1:], {"neck": neck, "bow": bow, "beads": lambda: (64, 64, beads()), "medal": lambda: (200, 200, medal())}
    if not chosen or "things" in chosen:
        lines = ",\n".join(f"  '{name}': {spot}" for name, spot in pack(THINGS, (520, 400), (260, 320), "khuur/things").items())
        (ROOT / "desktop" / "games" / "khuur" / "things.js").write_text(f"""/* Written by tools/khuur.py. Where the bow crosses the strings, and how low the thick and the thin string lie in neck.webp; then where each
   picture is in things.webp, x, y, width and height with 2 pixels a unit, and its corner as seen from its foot. */
export const HIT = {HIT}, STRINGS = {list(STRINGS)};
export const THINGS = {{
{lines},
}};
""")
    if chosen != ["things"]:
        paint({f"khuur/{name}": layer for name, layer in layers.items()}, [f"khuur/{name}" for name in chosen if name in layers], 2, 2)
