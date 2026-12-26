"""How every item lies when it is set down in the world: its real size and which way it rests. Written to placed.json for whatever sets items down.

Lengths are in blocks. To draw an item: turn its model by rotation (X, Y, Z, as in a display) around its origin, which is a part's mounting seam or the
middle of a box of rounds or a flat picture, scale it, then move it by offset. It then stands on the middle of the spot and size is its box.
What can carry other parts has "assembled": its offset and size are those of the bare part, and a whole one needs them from its own bounds.
"""
import math

import numpy as np

import cartons
import rounds
from draw import CORNERS
from parts import PARTS

UNIT = 1.5  # centimeters
# below this many centimeters things are shown larger than they are, the smaller the more, or a round could not be seen. The same in the other mods' sets
TRUE_FROM, SHRINK = 30, .6
WORN = .9375  # armor is modeled on the player, who is drawn this much smaller
SMALLER = {"combat_shirt": .55, "field_jacket": .55, "tactical_gloves": .6, "shoulder_pads": .7}  # wide apart when worn, closer together when set down

FRONT, BACK, SIDE, FLAT = (0, 180, 0), (-90, 180, 0), (0, -90, 90), (0, 0, 90)  # facing the viewer; on its back; a gun on its left side, muzzle to the right; a blade on its side
UPRIGHT = {"holo_sight", "scope", "tube_dot", "prism_scope", "long_scope", "magnifier", "micro_dot", "rear_sight", "front_sight", "iw4_handle", "rail_section_short", "rail_section_long", "g12_top_rail", "r6_cylinder", "r6_cylinder_heavy"}
STANDING = {"side_plates_steel", "side_plates_ceramic", "neck_guard", "ear_protection", "ear_plugs", "headset_top", "visor", "night_vision", "headlamp", "neck_flap"}  # add-ons that stand on their own
TURNS = {"bipod": BACK, "iw4_drum": BACK, "zk47_drum": BACK, "grenade_heavy": FLAT, "guide_book": (0, 90, 90)}
LENGTH = {".338": 9.0, "9x39": 5.6, "4.6x30": 3.8, ".45": 3.2, "12.7x99": 10.0, "5.8x42": 5.8, "5.8x21": 3.4, "5.56x45": 5.7, "7.62x39": 5.6, "9x19": 3.0, "7.62x51": 7.1, ".357 Magnum": 4.0, "12 gauge": 7.0}  # of a round, in centimeters


def rotation(rx, ry, rz):
    def m(a, d):
        c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); i, j = [(1, 2), (2, 0), (0, 1)][a]
        q = np.eye(3); q[i, i], q[i, j], q[j, i], q[j, j] = c, -s, s, c
        return q
    return m(0, rx) @ m(1, ry) @ m(2, rz)


def shown(cm):
    return cm if cm >= TRUE_FROM else TRUE_FROM * (cm / TRUE_FROM) ** SHRINK


def turn(n):
    p = PARTS[n]
    if n in TURNS:
        return TURNS[n]
    if p.get("worn") == "back":
        return 0, 0, 0  # standing, with its pockets to the viewer
    if "armor" in p:
        upright = p.get("worn") in ("head", "hat", "face", "eyes", "feet", "secure") or n in STANDING
        return FRONT if upright else BACK
    if p["slot"] == "item":
        size = np.ptp(CORNERS[n], 0)
        return FLAT if size[1] > 2.2 * size[0] and size[1] > 10 else FRONT
    return (0, 90, 0) if n in UPRIGHT else SIDE


def scale(n):
    p = PARTS[n]
    if "armor" in p:
        return SMALLER.get(n, WORN)
    cm = np.ptp(CORNERS[n], 0).max() * UNIT
    return UNIT * .16 * (1 if p["slot"] == "root" else shown(cm) / cm)


def place(points, k, rot):
    q = points @ rotation(*rot).T * k / 16; a, b = q.min(0), q.max(0)
    v = lambda x: [round(float(i), 4) + 0. for i in x]
    return {"rotation": list(rot), "scale": round(float(k), 4), "offset": v([-(a[0] + b[0]) / 2, -a[1], -(a[2] + b[2]) / 2]), "size": v(b - a)}


def flat(n, picture):
    """The picture of a loose round lying on its back, one pixel thick."""
    cm = LENGTH[rounds.ROUNDS[n][0]]
    y, x = np.nonzero(picture[..., 3]); w = 16 / picture.shape[0]
    x0, x1, y0, y1 = x.min() * w - 8, (x.max() + 1) * w - 8, 8 - (y.max() + 1) * w, 8 - y.min() * w
    return place(np.array([(a, b, c) for a in (x0, x1) for b in (y0, y1) for c in (-.5, .5)]), shown(cm) * .16 / math.hypot(x1 - x0, y1 - y0), (-90, 0, 0))  # it is drawn from corner to corner


def carton(n):
    p = cartons.CORNERS[n]; cm = np.ptp(p, 0).max() * UNIT
    return place(p, shown(cm) / cm * UNIT * .16, (0, 0, 0))


def placed():
    parts = {n: place(CORNERS[n], scale(n), turn(n)) | ({"assembled": True} if PARTS[n]["slot"] == "root" and "clothes" not in PARTS[n] else {}) for n in PARTS}
    return parts | {n: carton(n) if n in cartons.BOXES else flat(n, q) for n, q in rounds.PICTURES.items()}
