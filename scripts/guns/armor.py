"""Armor, built from parts the way the guns are. Imported by draw.py, so that its parts are in PARTS before anything is drawn.

1 unit is one pixel of the player's skin, so the worn model needs no scaling. Boxes are measured from between the feet, +Y up, -Z the front, +X the wearer's
right. The chest is x -4..4, y 12..24, z -2..2 and the head x -4..4, y 24..32, z -4..4. The jacket layer of a skin reaches .25 further, its hat layer .5.
"""
from parts import CHOICES, b, part, tree
from stats import STATS

# worn: the slot. guard: level, places it covers, damage it takes before its level is gone
GUARDS = {}
# how high the origin of a piece is; ArmorLayer.java has the same numbers
MIDDLE = {"head": 28, "chest": 18}


def armor(name, title, slot, boxes, sockets=None, stats=None, guard=None, **k):
    """A part of a piece of armor. A socket is (place, what it takes, which places on the body a part there covers)."""
    if "worn" in k:
        up = MIDDLE[k["worn"]]
        down = lambda p: (p[0], p[1] - up, p[2])
        boxes = [dict(x, a=down(x["a"]), b=down(x["b"]), rot=x["rot"] and (*x["rot"][:2], down(x["rot"][2]))) for x in boxes]
        sockets = {key: (down(v[0]), *v[1:]) for key, v in (sockets or {}).items()}
    part(name, title, slot, boxes, {key: v[:2] for key, v in (sockets or {}).items()}, armor=True, covers={key: v[2] for key, v in (sockets or {}).items() if len(v) > 2}, **k)
    STATS[name] = stats
    if guard:
        GUARDS[name] = guard


def pair(hw, y0, y1, z0, z1, m, x, tilt=None):
    """The same box on the right and on the left."""
    return [b(hw, y0, y1, z0, z1, m, tilt, x=x), b(hw, y0, y1, z0, z1, m, tilt, x=-x)]


# ================================================================= Plate carrier
def _panel(k):
    """The front (k = -1) or back (k = 1) of the carrier: a panel, a pocket the plate stands in, and a flap over its lower half."""
    def f(hw, y0, y1, near, far, m, x=0.0):  # near and far: how far out from the middle of the body
        return b(hw, y0, y1, *sorted((k * near, k * far)), m, x=x)
    e = [f(3.7, 13.7, 22.3, 2.3, 2.78, "canvas"), f(3.0, 22.2, 23.2, 2.3, 2.72, "canvas"), f(3.72, 13.5, 14.3, 2.7, 3.6, "canvas2")]
    for x in (3.5, -3.5):
        e += [f(.26, 13.9, 21.4, 2.7, 3.56, "canvas2", x), f(.2, 21.3, 21.9, 2.7, 3.2, "canvas2", x)]
    e += [f(3.55, 13.8, 18.5, 3.45, 3.8, "canvas"), f(3.6, 18.2, 18.55, 3.5, 3.86, "canvas2")]
    for y in (14.3, 15.6, 16.9):  # webbing, stitched down every few pixels
        e.append(f(3.4, y, y + .7, 3.7, 3.98, "canvas2"))
        e += [f(.09, y + .04, y + .66, 3.9, 4.1, "canvas3", x) for x in (-2.7, -1.62, -.54, .54, 1.62, 2.7)]
    for x in (1.75, -1.75):  # straps that hold the plate in
        e += [f(.42, 18.3, 22.7, 3.42, 3.66, "canvas3", x), f(.42, 22.4, 22.75, 2.6, 3.66, "canvas3", x), f(.55, 18.9, 19.9, 3.55, 3.86, "black", x), f(.3, 19.15, 19.65, 3.8, 3.93, "gun2", x)]
    for x in (3.1, -3.1):  # shoulder straps
        e += [f(.8, 21.9, 24.2, 2.2, 2.66, "canvas", x), f(.62, 21.5, 23.5, 2.6, 2.86, "canvas3", x)]
    if k < 0:
        e += [f(.5, 21.9, 22.6, 2.74, 3.05, "black", 3.1), f(.5, 21.9, 22.6, 2.74, 3.05, "black", -3.1)]
    else:  # the handle to drag its wearer by
        e += [f(.3, 22.3, 23.3, 2.7, 3.3, "canvas3", .95), f(.3, 22.3, 23.3, 2.7, 3.3, "canvas3", -.95), f(1.2, 22.7, 23.25, 3.1, 3.5, "black")]
    return e


_sides = [*pair(.16, 13.8, 17.8, -2.7, 2.7, "canvas", 4.2), *pair(.12, 13.6, 13.95, -2.75, 2.75, "canvas3", 4.24), *pair(.12, 17.6, 17.95, -2.75, 2.75, "canvas3", 4.24)]
for _y in (14.3, 15.6, 16.7):
    _sides += [*pair(.1, _y, _y + .6, -2.5, 2.5, "canvas2", 4.34), *[q for z in (-1.5, 0, 1.5) for q in pair(.1, _y + .04, _y + .56, z - .1, z + .1, "canvas3", 4.44)]]
_sides += [*pair(.45, 14.2, 17.4, -3.3, -2.3, "canvas", 3.95), *pair(.45, 14.2, 17.4, 2.3, 3.3, "canvas", 3.95), *pair(.3, 14.9, 16.7, -3.45, -3.1, "black", 3.95),
           *pair(.85, 23.9, 24.35, -2.5, 2.5, "canvas", 3.1), *pair(.95, 24.1, 24.55, -1.7, 1.7, "canvas3", 3.1)]
armor("plate_carrier", "Plate Carrier", "root", [*_panel(1), *_sides, *_panel(-1)],
      dict(front=((0, 18.0, -3.1), "plate", ("chest",)), back=((0, 18.0, 3.1), "plate", ("back",))), stats=dict(armor=1, weight=1.6), worn="chest")


def plate(name, title, m, edge, mark, thick=.3, **k):
    """Shooter's cut: the upper corners are off, so that a stock fits the shoulder. The same on both sides, it goes in front or in the back."""
    t = thick
    armor(name, title, "plate", [
        b(3.05, -3.7, 2.2, -t, t, m), b(2.65, 2.1, 3.0, -t, t, m), b(2.15, 2.9, 3.8, -t, t, m), b(3.12, -3.75, -3.35, -t + .06, t - .06, edge), b(3.12, -3.4, 2.05, -t + .1, t - .1, edge),
        b(2.72, 2.2, 3.05, -t + .1, t - .1, edge), b(2.22, 3.0, 3.88, -t + .1, t - .1, edge), *mark(t)], **k)


def _label(m, stripe):
    return lambda t: [b(.85, 1.0, 2.7, -t - .05, t + .05, m), b(.7, 2.0, 2.35, -t - .08, t + .08, stripe), b(.55, 1.35, 1.6, -t - .08, t + .08, "black")]


plate("plate_steel", "Steel Plate", "steel", "gun2", lambda t: [b(.3, 3.05, 3.5, -t - .06, t + .06, "black"), *pair(.22, 1.6, 2.0, -t - .06, t + .06, "gun2", 2.5), b(.8, 1.3, 2.2, -t - .04, t + .04, "gun")],
      stats=dict(armor=2, weight=3.4), guard=(3, ("chest", "back"), 700))
plate("plate_poly", "Polyethylene Plate", "bone", "bone2", _label("blue", "paper"), .36, stats=dict(armor=2, weight=1.2), guard=(3, ("chest", "back"), 180))
plate("plate_ceramic", "Ceramic Plate", "poly", "black", _label("paper", "olive"), .32, stats=dict(armor=2, weight=2.4), guard=(4, ("chest", "back"), 260))
plate("plate_ceramic_heavy", "Heavy Ceramic Plate", "olive2", "black", _label("paper", "handle"), .4, stats=dict(armor=3, weight=3.6), guard=(5, ("chest", "back"), 340))

# ================================================================= Ballistic helmet
_shell = [
    b(4.95, 30.9, 32.7, -5.0, 5.0, "shell"), b(4.5, 32.6, 33.4, -4.5, 4.5, "shell"), b(3.6, 33.3, 33.85, -3.6, 3.6, "shell"),  # crown
    b(4.9, 29.5, 31.0, -5.15, -4.6, "shell"), b(4.5, 29.15, 29.6, -5.55, -4.65, "shell"), b(4.6, 29.0, 29.25, -5.6, -4.62, "canvas3"),  # brow
    b(4.95, 25.4, 31.0, 4.6, 5.15, "shell"), b(4.6, 25.5, 27.6, 5.0, 5.4, "shell"), b(4.7, 25.15, 25.5, 4.62, 5.3, "canvas3"),  # nape
    *pair(.24, 28.4, 31.0, -5.0, 5.0, "shell", 4.86), *pair(.24, 26.6, 28.5, -.7, 5.0, "shell", 4.86), *pair(.24, 25.7, 26.7, 1.2, 5.0, "shell", 4.86),  # sides, cut up toward the front
    *pair(.27, 28.15, 28.45, -4.95, -.6, "canvas3", 4.87), *pair(.27, 26.35, 26.65, -.75, 1.2, "canvas3", 4.87), *pair(.27, 25.4, 25.75, 1.15, 4.9, "canvas3", 4.87), *pair(.27, 26.5, 28.3, -.95, -.65, "canvas3", 4.87),
    # rails for what clips on at the ears
    *pair(.22, 28.9, 29.9, -3.4, 3.2, "gun2", 5.2), *pair(.12, 29.15, 29.65, -3.0, 2.8, "black", 5.4), *pair(.18, 27.9, 29.0, 1.4, 3.0, "gun2", 5.2), *[q for z in (-3.1, -.2, 2.8) for q in pair(.1, 29.25, 29.55, z, z + .3, "steel", 5.48)],
    # the mount for goggles
    b(1.0, 30.2, 32.4, -5.45, -4.95, "gun2"), b(.62, 30.6, 32.0, -5.62, -5.3, "black"), b(.3, 31.0, 31.6, -5.72, -5.5, "steel"), b(1.25, 30.0, 30.4, -5.4, -4.95, "gun2"),
    # patches things stick to, and the counterweight
    *pair(.1, 30.2, 32.2, 0, 3.6, "canvas3", 5.0), b(2.3, 33.8, 33.98, -2.6, 2.6, "canvas3"), b(2.4, 28.2, 30.8, 5.1, 5.35, "canvas3"), b(1.5, 28.6, 30.4, 5.3, 6.0, "canvas2"), b(1.55, 29.9, 30.5, 5.35, 6.1, "canvas3"),
    *pair(.14, 30.5, 30.9, -4.3, -3.9, "steel", 5.05), *pair(.14, 27.1, 27.5, 3.9, 4.3, "steel", 5.05),
    # chin strap
    *pair(.1, 24.4, 28.4, -1.3, -.75, "black", 4.68), *pair(.1, 24.2, 26.6, 1.3, 1.85, "black", 4.68, (-38, 26.6, 1.6)), *pair(.12, 23.75, 24.4, -4.6, .2, "black", 4.68), *pair(.16, 24.2, 24.95, -1.4, -.6, "gun2", 4.72),
    b(4.75, 23.75, 24.35, -4.78, -4.58, "black"), b(1.5, 23.6, 24.6, -4.95, -4.6, "canvas3")]
armor("ballistic_helmet", "Ballistic Helmet", "root", _shell, stats=dict(armor=2, weight=1.4), worn="head", guard=(2, ("head",), 160))


def plate_carrier(front="plate_ceramic", back="plate_ceramic"):
    return tree("plate_carrier", **{k: tree(v) for k, v in dict(front=front, back=back).items() if v})


def ballistic_helmet():
    return tree("ballistic_helmet")


PLATES = ("plate_ceramic", "plate_steel", "plate_poly", "plate_ceramic_heavy")
ARMORS = {"plate_carrier": plate_carrier(), "plate_carrier_heavy": plate_carrier("plate_ceramic_heavy", "plate_ceramic_heavy"), "ballistic_helmet": ballistic_helmet()}
CHOICES |= {"plate_carrier": (plate_carrier, dict(front=(*PLATES, None), back=(*PLATES, None))), "ballistic_helmet": (ballistic_helmet, {})}
