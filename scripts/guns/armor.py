"""Armor, built from parts the way the guns are. Imported by draw.py, so that its parts are in PARTS before anything is drawn.

1 unit is one pixel of the player's skin, so the worn model needs no scaling. Boxes are measured from between the feet, +Y up, -Z the front, +X the wearer's
right. The chest is x -4..4, y 12..24, z -2..2 and the head x -4..4, y 24..32, z -4..4. The jacket layer of a skin reaches .25 further, its hat layer .5.
"""
from parts import CHOICES, PARTS, b, part, tree
from stats import FIELD, STATS, TAGS

# worn: the slot. guard: level, places it covers, damage it takes before its level is gone
GUARDS = {}
# where things go. The same place on every vest, so that a pair of anything fits them all
FRONT, BACK = ("plate", ("chest",)), ("plate", ("back",))
VEST = dict(sides=((4.5, 15.8, 0), "side_plate"), neck=((0, 23.0, -2.85), "neck_guard"), shoulders=((4.1, 24.2, 0), "shoulder_pads"))
POUCHES = {f"pouch_{i + 1}": ((x, 15.7, -4.3), "pouch") for i, x in enumerate((2.7, .9, -.9, -2.7))}
FIELD += ["plate", "side_plate"]
# how high the origin of a piece is; ArmorLayer.java has the same numbers
MIDDLE = {"head": 28, "chest": 18, "legs": 7, "feet": 3}


def armor(name, title, slot, boxes, sockets=None, stats=None, guard=None, tags=(), **k):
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
    if tags:
        TAGS[name] = tags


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
      dict(front=((0, 18.0, -3.1), *FRONT), back=((0, 18.0, 3.1), *BACK), **VEST, **POUCHES), stats=dict(armor=1, weight=1.6), worn="chest")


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
plate("plate_level5_light", "Light Level 5 Plate", "gun", "black", _label("paper", "red"), .34, stats=dict(armor=3, weight=2.6), guard=(5, ("chest", "back"), 170))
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
armor("ballistic_helmet", "Ballistic Helmet", "root", _shell, dict(mount=((0, 31.3, -5.8), "goggles"), lamp=((5.6, 29.4, -2.6), "headlamp"), ears=((5.25, 28.3, 1.25), "ear_protection"), visor=((0, 29.3, -5.5), "visor"), nape=((0, 25.4, 5.1), "neck_flap")), stats=dict(armor=2, weight=1.4), worn="head", guard=(2, ("head",), 160))


# ================================================================= Soft vest
def _soft(k):
    """The front (k = -1) or back (k = 1): one smooth panel, with the seams and the straps that close it."""
    def f(hw, y0, y1, near, far, m, x=0.0):
        return b(hw, y0, y1, *sorted((k * near, k * far)), m, x=x)
    e = [f(3.85, 13.0, 20.6, 2.3, 3.0, "navy"), f(3.3, 20.5, 22.2, 2.3, 2.95, "navy"), f(3.9, 12.8, 13.2, 2.3, 3.08, "navy2"), f(.07, 13.3, 21.9, 2.9, 3.1, "navy2", 2.5), f(.07, 13.3, 21.9, 2.9, 3.1, "navy2", -2.5),
         f(3.35, 20.4, 20.7, 2.9, 3.06, "navy2")]
    for x in (2.75, -2.75):
        e += [f(.85, 21.8, 24.2, 2.25, 2.8, "navy", x), f(.7, 21.0, 22.9, 2.75, 3.0, "navy2", x)]
    if k < 0:  # loops for two pouches, a tab for a name, the zip
        e += [f(3.6, y, y + .6, 2.95, 3.14, "navy2") for y in (14.0, 15.3)] + [f(.09, y + .04, y + .56, 3.05, 3.24, "black", x) for y in (14.0, 15.3) for x in (-2.7, -1.35, 0, 1.35, 2.7)]
        e += [f(1.0, 18.9, 19.8, 2.95, 3.16, "black", 1.2), f(.8, 19.1, 19.6, 3.1, 3.24, "paper", 1.2), f(.55, 18.9, 19.8, 2.95, 3.14, "navy2", -1.4)]
    else:
        e += [f(2.0, 18.0, 19.6, 2.95, 3.14, "black"), f(1.7, 18.4, 19.2, 3.1, 3.22, "paper"), f(.8, 21.4, 21.9, 2.9, 3.3, "navy2")]
    return e


armor("soft_vest", "Soft Vest", "root", [*_soft(1), *pair(.2, 13.2, 19.4, -2.7, 2.7, "navy", 4.15), *[q for y in (14.0, 16.4) for q in pair(.14, y, y + 1.3, -3.1, 2.4, "navy2", 4.36)], *[q for y in (14.0, 16.4) for q in pair(.45, y, y + 1.3, -3.2, -2.8, "navy2", 3.8)],
    *[q for y in (14.35, 16.75) for q in pair(.16, y, y + .6, -2.6, -1.6, "black", 4.42)], *pair(.85, 23.9, 24.4, -2.6, 2.6, "navy", 2.75), *pair(.9, 24.2, 24.55, -1.1, 1.1, "navy2", 2.75), *_soft(-1)],
    dict(pouch_1=((1.9, 15.3, -3.4), "pouch"), pouch_2=((-1.9, 15.3, -3.4), "pouch")), stats=dict(armor=3, weight=2.2), worn="chest", guard=(2, ("chest", "back", "sides"), 220))

# ================================================================= Assault vest
_GREEN = {"canvas": "ranger", "canvas2": "ranger2", "canvas3": "ranger3"}


def _dyed(boxes):
    return [dict(x, m=_GREEN.get(x["m"], x["m"])) for x in boxes]


def _heavy(k):
    """What the assault vest has over the carrier: the soft armor reaches around the plate, down over the belly and up to the neck."""
    def f(hw, y0, y1, near, far, m, x=0.0):
        return b(hw, y0, y1, *sorted((k * near, k * far)), m, x=x)
    e = [f(4.15, 12.2, 21.2, 2.3, 2.95, "ranger"), f(3.6, 21.1, 23.3, 2.3, 2.9, "ranger"), f(4.0, 11.4, 13.4, 2.6, 3.3, "ranger"), f(4.05, 11.2, 11.6, 2.55, 3.36, "ranger3"), f(3.6, 12.2, 12.8, 3.2, 3.44, "ranger2")]
    e += [f(.09, 12.24, 12.76, 3.38, 3.56, "ranger3", x) for x in (-2.7, -1.35, 0, 1.35, 2.7)]
    e += [f(2.0, 22.6, 23.9, 2.8, 3.3, "ranger"), f(2.05, 23.6, 23.95, 2.75, 3.36, "ranger3")]
    return e


_wings = [*pair(.3, 12.2, 20.4, -2.9, 2.9, "ranger", 4.3), *pair(.16, 12.0, 12.4, -2.95, 2.95, "ranger3", 4.5), *pair(.16, 20.1, 20.5, -2.95, 2.95, "ranger3", 4.5)]
for _y in (13.1, 14.6, 16.1, 17.6):
    _wings += [*pair(.12, _y, _y + .7, -2.7, 2.7, "ranger2", 4.62), *[q for z in (-1.8, -.6, .6, 1.8) for q in pair(.1, _y + .04, _y + .66, z - .1, z + .1, "ranger3", 4.74)]]
_wings += [*pair(1.05, 23.8, 24.5, -2.9, 2.9, "ranger", 3.05), *pair(1.15, 24.2, 24.75, -1.9, 1.9, "ranger3", 3.05), *pair(.5, 13.4, 18.6, -3.5, -2.7, "ranger", 4.0), *pair(.34, 14.4, 17.6, -3.66, -3.3, "black", 4.0), *pair(.5, 13.4, 18.6, 2.7, 3.5, "ranger", 4.0)]
armor("assault_vest", "Assault Vest", "root", [*_heavy(1), *_dyed(_panel(1)), *_wings, *_heavy(-1), *_dyed(_panel(-1))],
      dict(front=((0, 18.0, -3.1), *FRONT), back=((0, 18.0, 3.1), *BACK), **VEST, groin=((0, 11.6, -3.2), "groin_guard"), **POUCHES, pouch_5=((.9, 15.7, 4.3), "pouch"), pouch_6=((-.9, 15.7, 4.3), "pouch")), stats=dict(armor=3, weight=4.2), worn="chest", guard=(2, ("chest", "back", "sides"), 320))

# ================================================================= Bump helmet
_bump = [
    b(4.85, 30.6, 32.6, -4.9, 4.9, "poly2"), b(4.4, 32.5, 33.2, -4.4, 4.4, "poly2"), b(3.5, 33.1, 33.55, -3.5, 3.5, "poly2"), b(4.8, 29.7, 30.8, -5.0, -4.6, "poly2"), b(4.85, 29.45, 29.8, -5.1, -4.58, "black"),
    b(4.85, 27.2, 30.8, 4.6, 5.0, "poly2"), b(4.88, 26.95, 27.3, 4.58, 5.06, "black"), *pair(.2, 29.4, 30.8, -4.9, 4.9, "poly2", 4.8), *pair(.2, 27.3, 29.5, 1.4, 4.9, "poly2", 4.8), *pair(.23, 29.15, 29.45, -4.85, 1.4, "black", 4.8),
    *pair(.23, 27.0, 27.35, 1.35, 4.9, "black", 4.8), *pair(.23, 27.2, 29.3, 1.15, 1.45, "black", 4.8),
    *[q for z in (-3.0, -.6, 1.8) for q in pair(.45, 33.4, 33.66, z, z + 1.3, "black", 1.6)], b(.45, 32.9, 33.62, -4.1, -2.4, "black"), *[q for z in (-2.6, .2, 3.0) for q in pair(.1, 31.4, 32.2, z - .7, z + .7, "black", 4.84)],  # vents
    *pair(.2, 29.7, 30.6, -3.4, 2.8, "gun2", 5.05), *pair(.1, 29.95, 30.4, -3.0, 2.4, "black", 5.26), b(.95, 30.4, 32.3, -5.25, -4.85, "gun2"), b(.55, 30.8, 31.9, -5.4, -5.1, "black"),
    b(1.3, 28.0, 29.6, 4.95, 5.4, "black"), b(.6, 28.4, 29.2, 5.3, 5.6, "steel"),  # the dial that fits it to the head
    *pair(.1, 24.4, 29.2, -1.0, -.5, "black", 4.66), *pair(.1, 24.2, 27.4, 1.6, 2.1, "black", 4.66, (-34, 27.4, 1.8)), *pair(.12, 23.75, 24.4, -4.6, .2, "black", 4.66), *pair(.16, 24.2, 24.95, -1.2, -.4, "gun2", 4.7), b(4.72, 23.75, 24.35, -4.76, -4.58, "black"), b(1.3, 23.6, 24.6, -4.92, -4.6, "poly2")]
armor("bump_helmet", "Bump Helmet", "root", _bump, dict(mount=((0, 31.3, -5.6), "goggles"), lamp=((5.4, 30.15, -2.6), "headlamp"), ears=((5.25, 28.3, 1.25), "ear_protection")), stats=dict(armor=1, weight=.7), worn="head")

# ================================================================= Heavy helmet
_heavy_helmet = [
    b(5.25, 30.6, 32.9, -5.3, 5.3, "ranger4"), b(4.8, 32.8, 33.7, -4.8, 4.8, "ranger4"), b(3.9, 33.6, 34.25, -3.9, 3.9, "ranger4"), b(2.4, 34.2, 34.5, -2.4, 2.4, "ranger4"),
    b(5.2, 29.3, 30.9, -5.55, -4.6, "ranger4"), b(5.3, 28.9, 29.5, -5.75, -4.62, "gun2"), b(4.9, 28.75, 29.0, -5.6, -4.6, "black"),  # brow band
    b(5.2, 24.7, 30.9, 4.6, 5.5, "ranger4"), b(4.9, 24.9, 27.4, 5.3, 5.95, "ranger4"), b(5.25, 24.4, 24.9, 4.6, 6.0, "gun2"),
    *pair(.36, 24.9, 30.9, -2.4, 5.3, "ranger4", 4.98), *pair(.36, 28.2, 30.9, -5.4, -2.3, "ranger4", 4.98), *pair(.4, 24.5, 24.95, -2.45, 5.2, "gun2", 4.98), *pair(.4, 24.9, 28.4, -2.65, -2.3, "gun2", 4.98), *pair(.4, 27.95, 28.3, -5.4, -2.3, "gun2", 4.98),
    *pair(.3, 25.4, 28.0, -.9, 3.0, "ranger4", 5.45), *pair(.2, 26.0, 27.4, 0, 2.1, "black", 5.66), *[q for y in (26.2, 26.7, 27.1) for q in pair(.1, y, y + .18, .2, 1.9, "gun2", 5.86)],  # over the ears
    *pair(.34, 29.0, 30.4, -4.2, -2.8, "gun2", 5.5), *pair(.2, 29.35, 30.05, -3.85, -3.15, "steel", 5.8),  # hinges for a face shield
    *pair(.22, 31.4, 32.0, -3.8, 4.4, "gun2", 5.34), *[q for z in (-3.4, 0, 3.8) for q in pair(.14, 31.55, 31.85, z, z + .35, "steel", 5.52)], b(1.2, 30.6, 32.6, -5.75, -5.2, "gun2"), b(.75, 31.0, 32.2, -5.92, -5.6, "black"), b(.35, 31.4, 31.9, -6.02, -5.8, "steel"),
    b(.5, 33.9, 34.62, -4.2, 4.2, "gun2"), b(3.0, 28.4, 30.2, 5.4, 5.7, "ranger3"), b(2.0, 28.7, 29.9, 5.6, 5.85, "ranger2"),
    *pair(.14, 23.7, 25.2, -2.2, -1.2, "black", 4.75), *pair(.14, 23.7, 24.4, -4.7, -1.2, "black", 4.75), b(4.85, 23.7, 24.4, -4.9, -4.6, "black"), b(2.0, 23.4, 24.9, -5.15, -4.62, "ranger3")]
armor("heavy_helmet", "Heavy Helmet", "root", _heavy_helmet, dict(visor=((0, 29.0, -5.7), "face_shield"), lamp=((5.7, 31.7, -2.6), "headlamp"), ears=((5.25, 28.3, 1.25), "ear_protection")), stats=dict(armor=3, weight=3.4), worn="head", guard=(3, ("head",), 300))


# ================================================================= Combat trousers and boots
def _legs(boxes):
    """Boxes of the right leg, and the same on the left. The leg is x -.1..3.9 on the right, and z -2..2."""
    right = [dict(x, bone="right_leg") for x in boxes]
    left = [dict(x, a=(-x["b"][0], *x["a"][1:]), b=(-x["a"][0], *x["b"][1:]), rot=x["rot"] and (*x["rot"][:2], (-x["rot"][2][0], *x["rot"][2][1:])), bone="left_leg") for x in boxes]
    return right + left


def _leg(x0, x1, y0, y1, z0, z1, m, tilt=None):
    return b((x1 - x0) / 2, y0, y1, z0, z1, m, tilt, x=(x0 + x1) / 2)


_trouser = [
    _leg(-.12, 4.32, 1.4, 12.1, -2.42, 2.42, "khaki"), _leg(-.12, 4.42, 1.2, 2.2, -2.52, 2.52, "khaki2"),
    _leg(4.2, 4.95, 6.3, 9.7, -1.7, 1.7, "khaki"), _leg(4.2, 5.05, 9.0, 9.95, -1.8, 1.8, "khaki2"), _leg(4.9, 5.12, 9.2, 9.6, -.3, .3, "black"), _leg(4.8, 5.02, 6.6, 8.9, -.12, .12, "khaki2"),  # cargo pocket
    _leg(.4, 3.7, 3.6, 6.6, -2.66, -2.3, "khaki2"), _leg(.6, 3.5, 5.0, 5.2, -2.72, -2.5, "khaki3"), _leg(.6, 3.5, 4.3, 4.5, -2.72, -2.5, "khaki3"),  # knee
    _leg(2.3, 4.25, 10.0, 10.3, -2.54, -2.3, "khaki3"), _leg(.6, 3.4, 9.6, 11.3, 2.3, 2.6, "khaki2"), _leg(.6, 3.4, 10.9, 11.4, 2.4, 2.68, "khaki3"),  # pockets
    _leg(4.3, 4.44, 2.2, 6.2, -.1, .1, "khaki3"), _leg(4.3, 4.44, 10.0, 12.0, -.1, .1, "khaki3")]
_belt = [b(4.4, 11.9, 13.2, -2.5, 2.5, "khaki"), b(4.5, 12.2, 13.0, -2.62, 2.62, "black"), b(.75, 12.05, 13.15, -2.84, -2.5, "gun2"), b(.45, 12.35, 12.85, -2.94, -2.7, "steel"), *[q for z in (-2.7, 2.42) for q in pair(.2, 12.0, 13.25, z, z + .28, "khaki3", 2.6)],
         *pair(.16, 12.0, 13.25, -.25, .25, "khaki3", 4.5)]
armor("combat_trousers", "Combat Trousers", "root", [*[dict(x, bone="body") for x in _belt], *_legs(_trouser)], dict(thighs=((2.0, 9.0, -2.5), "thigh_guards"), knees=((2.0, 5.0, -2.75), "knee_guards")), stats=dict(armor=2, weight=.9), worn="legs")
_boot = [
    _leg(-.14, 4.5, .55, 5.3, -2.62, 2.62, "suede"), _leg(-.14, 4.62, -.02, .6, -3.3, 2.8, "black"), _leg(-.05, 4.45, .5, 2.2, -3.25, -2.4, "suede"), _leg(.1, 4.3, 2.0, 2.7, -2.95, -2.4, "suede"), _leg(-.1, 4.55, .55, 1.3, -3.32, -2.7, "suede2"),
    _leg(-.14, 4.6, 5.1, 5.7, -2.72, 2.72, "suede2"), _leg(1.2, 3.0, 2.2, 5.5, -2.85, -2.5, "suede2"), *[_leg(.9, 3.3, y, y + .28, -2.98, -2.6, "black") for y in (2.5, 3.2, 3.9, 4.6)], _leg(-.1, 4.58, .55, 2.6, 2.4, 2.78, "suede2"), _leg(1.4, 2.8, 4.6, 6.0, 2.6, 2.86, "suede2"),
    *[_leg(-.1, 4.68, 0, .3, z, z + .5, "gun2") for z in (-2.9, -1.7, -.5, .7, 1.9)], _leg(4.4, 4.62, 2.8, 4.6, -1.2, 1.2, "suede2")]
armor("combat_boots", "Combat Boots", "root", _legs(_boot), stats=dict(armor=1, weight=.8), worn="feet")


def both(boxes, x, bones=None):
    """The part on the right as it is drawn, and its mirror image on the left. x: how far right of the middle its socket is."""
    left = [dict(q, a=(-2 * x - q["b"][0], *q["a"][1:]), b=(-2 * x - q["a"][0], *q["b"][1:]), rot=q["rot"] and (q["rot"][0], q["rot"][1] * (1 if q["rot"][0] == "x" else -1), (-2 * x - q["rot"][2][0], *q["rot"][2][1:]))) for q in boxes]
    return [dict(q, **({"bone": "right_" + bones} if bones else {})) for q in boxes] + [dict(q, **({"bone": "left_" + bones} if bones else {})) for q in left]


# ================================================================= Protection that mounts on a vest
def side_plates(name, title, m, edge, **k):
    armor(name, title, "side_plate", both([b(.2, -1.9, 1.8, -2.3, 2.3, "canvas", x=.1), b(.16, -1.5, 2.1, -2.0, 2.0, m, x=.22), b(.18, 1.85, 2.2, -2.04, 2.04, edge, x=.22), b(.14, -1.8, .9, -2.35, 2.35, "canvas2", x=.36),
        *[b(.08, y, y + .5, -2.2, 2.2, "canvas3", x=.52) for y in (-1.5, -.4)], *[b(.08, .3, 2.3, z - .25, z + .25, "canvas3", x=.5) for z in (-1.3, 1.3)]], 4.5), **k)


side_plates("side_plates_steel", "Steel Side Plates", "steel", "gun2", stats=dict(armor=0, weight=1.6), guard=(3, ("sides",), 400))
side_plates("side_plates_level5", "Level 5 Side Plates", "gun", "black", stats=dict(armor=0, weight=1.1), guard=(5, ("sides",), 110))
side_plates("side_plates_ceramic", "Ceramic Side Plates", "poly", "black", stats=dict(armor=0, weight=1.1), guard=(4, ("sides",), 160))
armor("neck_guard", "Neck Guard", "neck_guard", [
    b(3.5, -.5, .95, -1.5, .15, "canvas"), b(3.55, .75, 1.1, -1.55, .1, "canvas3"), b(1.2, -.9, .6, -1.62, -1.2, "canvas2"), b(.5, -.5, .1, -1.75, -1.5, "black"),  # front
    b(3.5, -.5, .95, 5.55, 7.2, "canvas"), b(3.55, .75, 1.1, 5.6, 7.25, "canvas3"), b(1.4, -.9, .5, 6.95, 7.3, "canvas2"),
    *pair(.5, 1.4, 2.2, -1.3, 7.0, "canvas", 4.5), *pair(.6, 2.0, 2.4, -1.35, 7.05, "canvas3", 4.5), *pair(.7, -.3, 1.6, -1.1, .3, "canvas", 3.9), *pair(.7, -.3, 1.6, 5.4, 6.8, "canvas", 3.9), *pair(.1, 1.5, 1.9, .4, 1.6, "black", 5.0)],
    stats=dict(armor=0, weight=.5), guard=(2, ("neck",), 160))
_pad = [b(.8, -.5, .02, -1.2, 1.2, "canvas3", x=.6), b(1.65, -.1, .75, -2.45, 2.45, "canvas", x=2.8), b(1.2, .65, 1.0, -1.9, 1.9, "canvas2", x=2.8), b(.3, -4.6, .5, -2.5, 2.5, "canvas", x=4.35), b(.18, -4.0, -.4, -2.0, 2.0, "canvas2", x=4.7), b(.36, -4.8, -4.4, -2.55, 2.55, "canvas3", x=4.36),
        b(1.9, -2.6, .2, -2.62, -2.2, "canvas", x=2.6), b(1.9, -2.6, .2, 2.2, 2.62, "canvas", x=2.6), b(1.95, -2.75, -2.4, -2.68, -2.2, "canvas3", x=2.6), b(1.95, -2.75, -2.4, 2.2, 2.68, "canvas3", x=2.6),
        *[b(.1, y, y + .5, -1.8, 1.8, "canvas3", x=4.86) for y in (-3.4, -2.2, -1.0)], b(2.1, -4.2, -3.7, -2.3, 2.3, "canvas3", x=2.1)]
armor("shoulder_pads", "Shoulder Pads", "shoulder_pads", both(_pad, 4.1, "arm"), stats=dict(armor=0, weight=.9), guard=(2, ("sides",), 200))
armor("groin_guard", "Groin Guard", "groin_guard", [
    b(2.5, -2.2, .3, -.35, .3, "ranger"), b(2.0, -3.3, -2.1, -.35, .28, "ranger"), b(1.3, -4.1, -3.2, -.34, .26, "ranger"), b(2.56, -.1, .4, -.42, .34, "ranger3"), b(1.34, -4.25, -3.95, -.4, .3, "ranger3"),
    *[b(2.1, y, y + .6, -.5, -.2, "ranger2") for y in (-1.0, -2.0)], *[b(.09, y + .04, y + .56, -.62, -.4, "ranger3", x=x) for y in (-1.0, -2.0) for x in (-1.4, 0, 1.4)]],
    stats=dict(armor=0, weight=.7), guard=(2, ("groin",), 180))


# ================================================================= Pouches: the same on both sides, so that they also go on a back
def pouch(name, title, boxes, tag, slots=2):
    armor(name, title, "pouch", boxes, stats=dict(armor=0, weight=.15, pouch=slots), tags=(tag,))


pouch("magazine_pouch", "Magazine Pouch", [b(.68, -1.5, 1.95, -.42, .42, "gun2"), b(.72, 1.7, 2.05, -.46, .46, "black"), b(.1, 1.0, 2.1, -.5, .5, "black"),  # the magazines in it
    b(.84, -1.9, .9, -.72, .72, "canvas"), b(.88, -2.0, -1.6, -.76, .76, "canvas3"), b(.88, .6, .95, -.76, .76, "canvas2"), b(.3, -1.5, 2.2, -.84, .84, "canvas2"), b(.34, 1.9, 2.3, -.86, .86, "canvas3"), b(.2, .1, .5, -.94, .94, "black")], "holds_magazines")
pouch("shell_pouch", "Round Pouch", [b(.84, -1.7, 1.0, -.6, .6, "canvas"), b(.88, -1.8, -1.45, -.66, .66, "canvas3"), *[b(.22, -.2, 1.3, -.76, .76, "red2", x=x) for x in (-.54, 0, .54)], *[b(.25, 1.2, 1.7, -.78, .78, "brass", x=x) for x in (-.54, 0, .54)],
    b(.88, .3, .75, -.86, .86, "canvas3"), b(.88, -.9, -.5, -.68, .68, "canvas2")], "holds_rounds")
pouch("grenade_pouch", "Grenade Pouch", [b(.8, -1.7, 1.0, -.66, .66, "olive"), b(.7, -1.9, -1.6, -.58, .58, "olive2"), b(.84, .4, 1.5, -.72, .72, "olive2"), b(.7, 1.4, 1.75, -.6, .6, "olive2"), b(.24, -.5, 1.0, -.8, .8, "canvas3"), b(.16, -.3, .05, -.86, .86, "steel")], "holds_grenades")


# ================================================================= On helmets
def _stowed(boxes):
    """Goggles are drawn in front of the eyes and stored swung up by a quarter turn; AssembledModel.java swings them down."""
    return [dict(q, a=(q["a"][0], -q["b"][2], q["a"][1]), b=(q["b"][0], -q["a"][2], q["b"][1])) for q in boxes]


armor("night_vision", "Night Vision Goggles", "goggles", _stowed([
    b(.7, -.6, .6, -.7, .2, "gun2"), b(.45, -.45, .45, -1.9, -.6, "black"), b(.5, -2.9, .3, -2.2, -1.5, "gun2"), b(2.3, -3.1, -2.5, -2.4, -1.4, "gun2"), b(.35, -.2, .5, -2.3, -1.4, "steel"),
    *pair(.85, -4.4, -2.7, -3.0, -.9, "gun2", 1.75), *pair(.95, -4.5, -2.6, -3.5, -2.9, "black", 1.75), *pair(.62, -4.17, -2.93, -3.62, -3.4, "mark_green", 1.75), *pair(.95, -4.5, -2.6, -1.2, -.8, "black", 1.75), *pair(.25, -2.75, -2.4, -2.5, -1.9, "steel", 1.75), b(.3, -3.0, -2.35, -1.9, -1.5, "red2")]),
    stats=dict(armor=0, weight=.6), tags=("goggles",))
def _tube(x, r, z0=-3.5, m="gun2", lens="mark_green"):
    """One tube of a goggle: the eyepiece, the body and the glass in front."""
    return [b(r, -3.55 - r, -3.55 + r, z0, -.9, m, x=x), b(r + .1, -3.65 - r, -3.45 + r, z0 - .5, z0 + .1, "black", x=x), b(r - .3, -3.25 - r, -3.85 + r, z0 - .62, z0 - .4, lens, x=x), b(r + .1, -3.65 - r, -3.45 + r, -1.2, -.8, "black", x=x)]


def goggles(name, title, weight, boxes, *tags):
    armor(name, title, "goggles", _stowed([b(.7, -.6, .6, -.7, .2, "gun2"), b(.45, -.45, .45, -1.9, -.6, "black"), b(.5, -2.9, .3, -2.2, -1.5, "gun2"), *boxes]), stats=dict(armor=0, weight=weight), tags=("goggles", *tags))


goggles("nvg_monocular", "Night Vision Monocular", .35, [*_tube(1.75, .9, -3.3), b(1.2, -3.1, -2.5, -2.4, -1.4, "gun2", x=.9)], "mono")
goggles("nvg_quad", "Quad Night Vision Goggles", .95, [b(3.7, -3.1, -2.5, -2.4, -1.4, "gun2"), *[q for x in (1.15, 3.35) for side in (x, -x) for q in _tube(side, .8, -3.4 if x < 2 else -2.9)]], "quad")
goggles("thermal_goggle", "Halcyon T2 Thermal Monocular", .7, [b(1.3, -5.0, -2.2, -3.6, -.9, "olive", x=1.75), b(1.4, -5.1, -4.6, -3.7, -1.0, "olive2", x=1.75), *_tube(1.75, .85, -4.0, "olive", "black"), b(1.2, -3.1, -2.5, -2.4, -1.4, "olive2", x=.6)], "thermal")
goggles("fused_goggles", "Halcyon Spectre Fused Goggles", 1.1, [b(3.9, -3.2, -2.4, -2.4, -1.3, "olive2"), *[q for side in (2.0, -2.0) for q in [*_tube(side, 1.15, -3.6, "olive", "mark_green"), b(.45, -2.3, -1.5, -3.8, -2.0, "olive2", x=side), b(.25, -2.15, -1.65, -3.95, -3.75, "black", x=side)]], b(.8, -2.4, -1.4, -3.0, -1.6, "gun2")], "thermal", "fused")
armor("head_strap", "Goggle Head Strap", "root", [b(4.75, 30.2, 31.0, -4.95, -4.55, "black"), *pair(.2, 30.2, 31.0, -4.9, 4.9, "black", 4.6), b(4.75, 30.2, 31.0, 4.55, 4.95, "black"), b(.45, 31.0, 32.75, -4.95, -4.6, "black"), b(.45, 32.45, 32.8, -4.9, 4.9, "black"), b(1.0, 30.0, 31.4, -5.45, -4.9, "gun2"), *pair(.2, 27.6, 30.4, .9, 1.6, "black", 4.7)],
      dict(mount=((0, 31.0, -5.6), "goggles"), ears=((5.25, 28.3, 1.25), "ear_protection")), stats=dict(armor=0, weight=.2), worn="head")
armor("ir_strobe", "Infrared Strobe", "headlamp", [b(.55, -.3, .6, -.6, .6, "tan2", x=.3), b(.4, .6, .95, -.45, .45, "lens", x=.3), b(.6, -.4, -.25, -.65, .65, "black", x=.3)], stats=dict(armor=0, weight=.1), tags=("ir_strobe",))
armor("ir_patch", "Infrared Patch", "headlamp", [b(.12, -.9, .9, -1.1, 1.1, "black", x=.12), b(.04, -.6, .6, -.8, .8, "tan2", x=.26), b(.03, -.2, .2, -.5, .5, "bone", x=.31)], stats=dict(armor=0, weight=.05), tags=("ir_patch",))
def lighter(name, title, like, colors, weight=.9):
    """The same piece from a maker who builds it lighter."""
    PARTS[name] = dict(PARTS[like], title=title, boxes=[dict(x, m=colors.get(x["m"], x["m"])) for x in PARTS[like]["boxes"]])
    STATS[name] = dict(STATS[like], weight=round(STATS[like]["weight"] * weight, 2))
    for table in (GUARDS, TAGS):
        if like in table:
            table[name] = table[like]


lighter("longmen_carrier", "Longmen Plate Carrier", "plate_carrier", {"khaki": "olive", "khaki2": "olive2", "ranger": "olive", "ranger2": "olive2", "coyote": "olive", "coyote2": "olive2"})
lighter("longmen_helmet", "Longmen Helmet", "heavy_helmet", {"ranger": "olive", "ranger2": "olive2", "gun": "olive", "gun2": "olive2", "tan": "olive", "tan2": "olive2"})
armor("headlamp", "Headlamp", "headlamp", [b(.3, -.35, .35, -.9, 1.3, "gun2", x=.1), b(.42, -.5, .5, -1.5, .7, "gun2", x=.5), b(.5, -.58, .58, -1.9, -1.4, "black", x=.5), b(.36, -.42, .42, -1.98, -1.8, "lamp2", x=.5), b(.36, -.4, .4, .6, 1.0, "black", x=.5), b(.14, .4, .66, -.6, .2, "red2", x=.5)],
      stats=dict(armor=0, weight=.15), tags=("headlamp",))
armor("ear_protection", "Stillwell H1 Headset", "ear_protection", both([b(.3, -2.6, .4, -2.4, .6, "black", x=.05), b(.35, -2.4, .2, -2.2, .4, "olive2", x=.55), b(.2, -2.0, -.2, -1.8, 0, "olive", x=1.0), b(.14, -1.4, -.8, -1.2, -.6, "black", x=1.2), b(.16, -.1, 1.2, -1.1, -.7, "gun2", x=.35), b(.1, -2.3, -1.9, -3.6, -2.1, "black", x=.6)], 5.25),
      stats=dict(armor=0, weight=.3), tags=("ear_protection", "ears_2"))
armor("ear_plugs", "Stillwell Foam Earplugs", "ear_protection", both([b(.25, -2.3, -1.6, -.5, .2, "tan", x=.0), b(.12, -2.1, -1.8, -.3, 0, "tan2", x=.3), b(.08, -2.0, -1.88, .1, 3.7, "gun2", x=.1), b(.08, -1.9, .1, -.08, .08, "gun2", x=.0)], 5.25) + [b(5.4, -2.0, -1.88, 3.6, 3.76, "gun2", x=-5.25)],
      stats=dict(armor=0, weight=.01), tags=("ear_protection", "ears_1"))
lighter("headset_top", "Aurel A7 Headset", "ear_protection", {"black": "gun2", "olive": "tan", "olive2": "tan2", "gun2": "gun"}, .9)
TAGS["headset_top"] = ("ear_protection", "ears_3")
lighter("envg_goggles", "Aurel E9 Enhanced Goggles", "fused_goggles", {"olive": "tan", "olive2": "tan2", "olive3": "tan", "gun2": "gun"}, .8)
TAGS["envg_goggles"] = ("goggles", "enhanced")
armor("visor", "Ballistic Visor", "visor", [b(4.75, -.45, .35, -.5, .15, "black"), b(4.7, -3.3, -.3, -.42, -.2, "lens"), b(4.75, -3.5, -3.2, -.48, -.15, "black"), *pair(.12, -3.3, .1, -.4, 2.0, "lens", 5.0), *pair(.16, -.4, .3, -.4, 3.4, "black", 5.0), *pair(.15, -3.5, -3.2, -.4, 2.0, "black", 5.0), *pair(.2, -3.5, .2, -.52, -.1, "black", 4.9)],
      stats=dict(armor=0, weight=.4), guard=(1, ("face",), 90), tags=("visor",))
armor("face_shield", "Face Shield", "face_shield", [b(5.3, -.6, .5, -.8, .1, "gun2"), b(5.1, -4.3, -.4, -.7, -.35, "lens"), b(5.3, -5.0, -4.2, -.82, -.2, "gun2"), *pair(.35, -4.9, .3, -.84, -.15, "gun2", 5.1), *pair(.15, -4.4, .1, -.5, 2.9, "lens", 5.55), *pair(.2, -4.95, -4.25, -.5, 3.0, "gun2", 5.55), *pair(.22, -.5, .4, -.5, 3.0, "gun2", 5.58),
      *pair(.4, -.4, 1.3, 1.7, 2.9, "gun2", 5.9), *pair(.15, .1, .9, 2.0, 2.6, "steel", 6.35)], stats=dict(armor=0, weight=1.3), guard=(3, ("face",), 220), tags=("visor",))
armor("neck_flap", "Neck Flap", "neck_flap", [b(4.6, -2.5, .2, -.25, .3, "canvas"), b(4.0, -3.6, -2.3, -.2, .28, "canvas"), b(4.05, -3.8, -3.4, -.26, .34, "canvas3"), b(4.65, -.2, .3, -.3, .36, "canvas3"), *pair(.2, -2.3, .2, -2.9, .1, "canvas", 4.75), *[b(3.8, y, y + .35, .2, .42, "canvas2") for y in (-1.0, -2.1)], b(.9, -3.0, -2.2, .2, .48, "canvas3")],
      stats=dict(armor=0, weight=.4), guard=(2, ("neck",), 140))

# ================================================================= On trousers
armor("thigh_guards", "Thigh Guards", "thigh_guards", both([b(1.75, -1.5, 2.1, -.5, .15, "poly"), b(1.4, -2.1, -1.4, -.48, .15, "poly"), b(1.35, -1.1, 1.6, -.72, -.4, "poly2"), b(1.1, -.9, 1.3, -.8, -.6, "poly"), *[b(2.4, y, y + .5, -.12, 5.1, "black") for y in (-1.1, 1.0)], *[b(.35, y - .1, y + .6, -.62, -.3, "gun2", x=1.6) for y in (-1.1, 1.0)]], 2.0, "leg"),
      stats=dict(armor=0, weight=1.0), guard=(2, ("thighs",), 200))
armor("knee_guards", "Knee Guards", "knee_guards", both([b(1.85, -1.5, 1.4, -.55, .3, "poly"), b(1.5, 1.3, 2.0, -.5, .3, "poly"), b(1.4, -2.7, -1.4, -.5, .3, "poly"), b(1.45, -.95, 1.0, -.95, -.45, "poly2"), b(1.05, -.6, .7, -1.15, -.85, "poly"), b(1.1, -2.4, -1.6, -.68, -.4, "poly2"), *[b(2.42, y, y + .45, .12, 5.3, "black") for y in (-1.7, .9)]], 2.0, "leg"),
      stats=dict(armor=0, weight=.7), guard=(2, ("shins",), 220))


# ================================================================= Flak vest, the old kind: stops fragments and little else
armor("flak_vest", "Flak Vest", "root", [dict(q, m={"navy": "olive", "navy2": "olive2"}.get(q["m"], q["m"])) for q in [*_soft(1), *pair(.2, 13.2, 19.4, -2.7, 2.7, "navy", 4.15), *pair(.9, 24.2, 24.55, -1.1, 1.1, "navy2", 2.75), *_soft(-1)]],
      stats=dict(armor=1, weight=1.8), worn="chest", guard=(1, ("chest", "back", "sides"), 260))

# ================================================================= Old steel helmet
armor("steel_helmet", "Old Steel Helmet", "root", [
    b(4.9, 31.0, 33.0, -4.9, 4.9, "olive"), b(4.3, 33.0, 33.9, -4.3, 4.3, "olive"), b(3.0, 33.9, 34.4, -3.0, 3.0, "olive"), b(5.4, 30.5, 31.1, -5.6, 5.6, "olive2"),
    *pair(.3, 28.6, 30.6, -1.0, 3.4, "olive2", 5.0), b(4.9, 29.4, 30.6, 4.7, 5.3, "olive2"), *pair(.12, 23.8, 28.8, -1.9, -1.3, "tan2", 4.75), b(4.8, 23.6, 24.1, -4.9, -4.55, "tan2"), *pair(.2, 31.6, 32.1, -.4, .4, "steel", 5.0)],
    stats=dict(armor=1, weight=1.5), worn="head", guard=(1, ("head",), 260))

# ================================================================= Bastion helmet, level 4: stops most things, weighs for it, and takes no ears or lamp
armor("bastion_helmet", "Bastion Helmet", "root", [*[dict(q, m={"ranger4": "gun", "ranger3": "gun2", "ranger2": "gun2"}.get(q["m"], q["m"])) for q in _heavy_helmet],
    b(5.5, 31.0, 33.2, -5.55, 5.55, "gun2"), b(4.2, 33.9, 35.0, -4.4, 4.4, "gun"), *pair(.5, 24.6, 29.6, -3.2, 4.4, "gun2", 5.75)],
    dict(visor=((0, 29.0, -5.7), "face_shield")), stats=dict(armor=4, weight=5.6), worn="head", guard=(4, ("head",), 340))

# ================================================================= Ballistic mask, hung on a helmet
armor("ballistic_mask", "Ballistic Mask", ("visor", "face_shield"), [
    b(4.6, -5.4, -.4, -.75, -.25, "gun"), b(3.6, -6.4, -5.3, -.7, -.25, "gun2"), *pair(1.3, -2.3, -1.2, -.86, -.6, "black", 1.9), *pair(1.5, -1.2, -.9, -.95, -.6, "gun2", 1.9), b(.5, -3.9, -1.4, -1.15, -.7, "gun2"),
    *[b(1.6, y, y + .2, -.9, -.7, "black") for y in (-5.2, -4.7, -4.2)], b(4.7, -.5, .3, -.8, .1, "gun2"), *pair(.15, -1.6, -.6, -.4, 2.6, "black", 4.75)],
    stats=dict(armor=0, weight=1.1), guard=(2, ("face",), 160), tags=("visor",))

# ================================================================= Builds
def dressed(name, **usual):
    """A way to build this piece: every socket can be given a part, or None for nothing."""
    return lambda **parts: tree(name, **{k: tree(v) for k, v in {**usual, **parts}.items() if v})


plate_carrier = dressed("plate_carrier", front="plate_ceramic", back="plate_ceramic")
# level 4 gear
lighter("assault_helmet", "Assault Helmet", "bastion_helmet", {"gun": "gun2"}, 3.0 / 5.6)
lighter("juggernaut_vest", "Juggernaut Vest", "assault_vest", {k: v for k, v in (("khaki", "gun"), ("khaki2", "gun2"), ("ranger", "gun"), ("ranger2", "gun2"), ("olive", "gun"), ("olive2", "gun2"))}, 1)
PARTS["juggernaut_vest"]["sockets"] = {k: v for k, v in PARTS["juggernaut_vest"]["sockets"].items() if k.startswith("pouch")}
STATS["juggernaut_vest"] = dict(armor=5, weight=16.0)
GUARDS["juggernaut_vest"] = (5, ("chest", "back", "sides", "neck", "groin"), 600)
lighter("juggernaut_trousers", "Juggernaut Leg Armor", "combat_trousers", {"khaki": "gun", "khaki2": "gun2", "ranger": "gun", "ranger2": "gun2", "olive": "gun", "olive2": "gun2"}, 1)
STATS["juggernaut_trousers"] = dict(armor=3, weight=9.0)
GUARDS["juggernaut_trousers"] = (5, ("thighs", "shins"), 500)
PLATES = ("plate_level5_light", "plate_ceramic", "plate_steel", "plate_poly", "plate_ceramic_heavy", None)
SIDES, POUCH = (None, "side_plates_level5", "side_plates_steel", "side_plates_ceramic"), (None, "magazine_pouch", "shell_pouch", "grenade_pouch")
_vest = dict(front=PLATES, back=PLATES, sides=SIDES, neck=(None, "neck_guard"), shoulders=(None, "shoulder_pads"), **{f"pouch_{i}": POUCH for i in range(1, 5)})
PROTECTORS = ("ear_protection", "ear_plugs", "headset_top")
_ears = dict(lamp=(None, "headlamp", "ir_strobe", "ir_patch"), ears=(None, *PROTECTORS))
_goggles = dict(mount=(None, "night_vision", "nvg_monocular", "nvg_quad", "thermal_goggle", "fused_goggles", "envg_goggles"), **_ears)
CHOICES |= {name: (dressed(name), choices) for name, choices in {
    "soft_vest": dict(pouch_1=POUCH, pouch_2=POUCH), "plate_carrier": _vest, "assault_vest": dict(_vest, groin=(None, "groin_guard"), pouch_5=POUCH, pouch_6=POUCH), "bump_helmet": _goggles,
    "ballistic_helmet": dict(_goggles, visor=(None, "visor", "ballistic_mask"), nape=(None, "neck_flap")), "heavy_helmet": dict(_ears, visor=(None, "face_shield", "ballistic_mask")),
    "flak_vest": {}, "steel_helmet": {}, "assault_helmet": dict(visor=(None, "face_shield", "ballistic_mask")), "juggernaut_vest": {f"pouch_{i}": POUCH for i in range(1, 7)}, "juggernaut_trousers": {}, "longmen_carrier": _vest, "longmen_helmet": dict(_ears, visor=(None, "face_shield", "ballistic_mask")), "head_strap": dict(mount=_goggles["mount"], ears=(None, *PROTECTORS)), "bastion_helmet": dict(visor=(None, "face_shield", "ballistic_mask")),
    "combat_trousers": dict(thighs=(None, "thigh_guards"), knees=(None, "knee_guards")), "combat_boots": {}}.items()}
ARMORS = {**{f"strap_{e}": tree("head_strap", ears=tree(e)) for e in ("ear_protection", "ear_plugs", "headset_top")}, "strobe_helmet": dressed("ballistic_helmet")(mount="night_vision", lamp="ir_strobe"), "patch_helmet": dressed("ballistic_helmet")(mount="night_vision", lamp="ir_patch"), "lamp_helmet": dressed("ballistic_helmet")(lamp="headlamp"), "assault_helmet": tree("assault_helmet"), "juggernaut_vest": tree("juggernaut_vest"), "juggernaut_trousers": tree("juggernaut_trousers"), "longmen_carrier": dressed("longmen_carrier")(front="plate_ceramic", back="plate_ceramic"), "longmen_helmet": tree("longmen_helmet"), **{f"head_strap_{g}": tree("head_strap", mount=tree(g)) for g in ("nvg_monocular", "nvg_quad", "thermal_goggle", "fused_goggles", "envg_goggles")}, "flak_vest": tree("flak_vest"), "steel_helmet": tree("steel_helmet"), "bastion_helmet": tree("bastion_helmet"), "bastion_helmet_mask": dressed("bastion_helmet")(visor="ballistic_mask"), "soft_vest": tree("soft_vest"), "plate_carrier": plate_carrier(), "plate_carrier_loaded": plate_carrier(sides="side_plates_ceramic", pouch_1="magazine_pouch", pouch_2="magazine_pouch", pouch_3="magazine_pouch", pouch_4="grenade_pouch"),
          "assault_vest": dressed("assault_vest")(front="plate_ceramic_heavy", back="plate_ceramic_heavy", sides="side_plates_steel", neck="neck_guard", shoulders="shoulder_pads", groin="groin_guard", pouch_1="magazine_pouch", pouch_2="magazine_pouch",
                                                  pouch_3="shell_pouch", pouch_4="grenade_pouch", pouch_5="magazine_pouch", pouch_6="magazine_pouch"),
          "bump_helmet": tree("bump_helmet"), "bump_helmet_night": dressed("bump_helmet")(mount="night_vision", ears="ear_protection"), "ballistic_helmet": tree("ballistic_helmet"),
          "ballistic_helmet_visor": dressed("ballistic_helmet")(mount="night_vision", lamp="headlamp", ears="ear_protection", visor="visor", nape="neck_flap"), "heavy_helmet": tree("heavy_helmet"),
          "heavy_helmet_shield": dressed("heavy_helmet")(visor="face_shield", lamp="headlamp", ears="ear_protection"), "combat_trousers": tree("combat_trousers"),
          "combat_trousers_guards": dressed("combat_trousers")(thighs="thigh_guards", knees="knee_guards"), "combat_boots": tree("combat_boots")}
