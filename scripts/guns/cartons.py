"""The boxes of rounds as models, after their flat pictures: the card, tape in the color of the kind, and the round on the front in relief. In a slot
the picture is still used. The front looks to +z, the origin is the middle, 1 unit = 15 mm."""
import numpy as np

import draw
import flat
import rounds

# card and bullets have the fourth of a color's five shades, tape and print one between the third and fourth
draw.MATERIALS.update({f"card_{k}": (v[3], 4, 1.0, "") for k, v in flat.COLORS.items()} | {f"dim_{k}": (v[2], 3, .7, "") for k, v in flat.COLORS.items()} | {f"ink_{k}": (tuple((p + q) // 2 for p, q in zip(v[2], v[3])), 3, .5, "") for k, v in flat.COLORS.items()}
                      | {"case": ((226, 194, 62), 6, 1.1, ""), "case2": ((190, 152, 44), 5, .9, "")})
# by template: length, height, depth, where the lid starts, or no lid
SHAPES = {"slender": (10, 6.4, 5.8, 4.3), "short": (10, 6.4, 6.2, 4.3), "pistol": (8.6, 3.8, 5.6, None), "big": (12.6, 7.4, 7.2, None), "revolver": (10, 6.0, 6.0, 4.0), "shell": (12, 10.4, 9.0, None)}
# the round on the front: length of the case and of the bullet, and how thick it is
ROUND = {"5.56x45": (4.0, 2.0, 1.1), "7.62x39": (3.6, 2.0, 1.4), "9x19": (2.6, 1.5, 1.4), "7.62x51": (5.8, 2.8, 2.0), ".357 Magnum": (4.2, 1.5, 1.4), "12 gauge": (2.0, 5.2, 3.4), "5.8x42": (4.2, 2.2, 1.2), "5.8x21": (2.4, 1.7, 1.2), ".338": (6.4, 3.2, 2.2), "9x39": (3.6, 2.4, 1.6), "4.6x30": (2.4, 1.6, 1.0), ".45": (2.4, 1.6, 1.7), "12.7x99": (6.8, 3.4, 2.6)}
BOXES, CORNERS = {}, {}


def c(x0, x1, y0, y1, z0, z1, m):
    return dict(a=(x0, y0, z0), b=(x1, y1, z1), m=m, rot=None)


def carton(caliber, kind):
    look, (shape, card) = rounds.LOOK[kind], rounds.CARTON[caliber]
    stripe = look[1] if caliber == "12 gauge" else rounds.stripe(kind, card); long, high, deep, lid = SHAPES[shape]; x, z = long / 2, deep / 2; f = z + .1
    e = [c(-x, x, 0, lid or high, -z, z, f"card_{card}")]
    if lid:  # reaches over the sides, with a dark gap under it
        e += [c(-x - .04, x + .04, lid - .3, lid, -z - .04, z + .04, f"dim_{card}"), c(-x - .2, x + .2, lid, high, -z - .2, z + .2, f"card_{card}")]
    o = .2 if lid else 0
    e += [c(-x - o - .06, x + o + .06, high - 1.5, high + .06, -.85, .85, f"ink_{stripe}")]  # tape over the top and down both ends
    low = lid - .5 if lid else high * .62; mid = low / 2 + .15; case, bullet, r = ROUND[caliber]; r /= 2; a = -(case + bullet) / 2
    e += [c(-x + .5, x - .4, mid - .2, min(mid + r + .45, low), z - .1, f - .04, f"ink_{stripe}"), c(x - 2.3, x - .6, .35, .8, z - .1, f - .02, f"ink_{stripe}")]
    shown = []
    if caliber == "12 gauge":
        shown += [c(a, a + .4, mid - r - .12, mid + r + .12, z - .1, f + .3, "case2"), c(a + .3, a + case, mid - r, mid + r, z - .1, f + .24, "case"), c(a + case, a + case + bullet, mid - r + .05, mid + r - .05, z - .1, f + .2, f"ink_{look[1]}"),
              c(a + case + bullet - .1, a + case + bullet + .25, mid - r + .4, mid + r - .4, z - .1, f + .14, f"dim_{look[1]}")]
    else:
        neck = .14 if caliber in ("9x19", ".357 Magnum") else .5; k = r if neck < .2 else r * .7; b = a + case; tip = look[2] if len(look) > 2 and look[2] else look[1]
        shown += [c(a, a + .3, mid - r - .06, mid + r + .06, z - .1, f + .26, "case2"), c(a + .25, b - neck, mid - r, mid + r, z - .1, f + .22, "case"), c(b - neck - .05, b, mid - k, mid + k, z - .1, f + .18, "case")]
        band = look[3] if len(look) > 3 and look[3] else look[1]
        shown += [c(b, b + .4, mid - k + .05, mid + k - .05, z - .1, f + .16, f"ink_{band}"), c(b + .4, b + bullet * .6, mid - k + .05, mid + k - .05, z - .1, f + .15, f"ink_{look[1]}"),
              c(b + bullet * .6 - .05, b + bullet * (.8 if look[0] in ("hollow", "blunt") else 1), mid - k * .55, mid + k * .55, z - .1, f + .12, f"ink_{tip}")]
    line = .16  # a dark line around it
    e += [dict(q, a=(q["a"][0] - line, q["a"][1] - line, z - .1), b=(q["b"][0] + line, q["b"][1] + line, f), m="black") for q in shown] + shown
    h = min(low - .5, high * .5); w = z * .62  # the label on both ends
    for s in (-1, 1):
        def side(d, y0, y1, z0, z1, m):
            e.append(c(*sorted((s * (x - .1), s * (x + d))), y0, y1, z0, z1, m))
        side(.05, .5, h + .5, -w, w, f"dim_{card}"); side(.09, .5 + h * .36, .5 + h * .62, -w * .6, w * .25, "case"); side(.1, .5 + h * .4, .5 + h * .58, w * .25, w * .62, f"card_{look[1]}")
    return e


for caliber, (short, _, kinds) in rounds.CALIBERS.items():
    if caliber in rounds.FIRED:
        for kind in kinds:
            n, e = f"box_{short}_{kind}", carton(caliber, kind); p = np.array([q for x in e for q in (x["a"], x["b"])], float); mid = (p.min(0) + p.max(0)) / 2
            CORNERS[n], BOXES[n] = p - mid, [dict(x, a=tuple(x["a"] - mid), b=tuple(x["b"] - mid)) for x in e]
for _name, _like in rounds.LIKE.items():
    BOXES[_name], CORNERS[_name] = BOXES[_like], CORNERS[_like]
assert set(BOXES) == {n for n in rounds.PICTURES if n.startswith("box_")}
