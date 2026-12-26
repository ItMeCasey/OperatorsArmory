"""Rigs, armored rigs, backpacks and secure containers: what there is to carry things in. An armored rig is a vest; the rest has its own places on the body.

The boxes of a rig or backpack are in three groups, because it is worn over anything from a shirt to a loaded vest: front and rear move out by as much as
the vest is thick, and straps, which go over the shoulders and around the sides, get longer. ArmorLayer.java does that.
"""
from armor import ARMORS, BACK, FRONT, MIDDLE, PLATES, SIDES, VEST, _panel, _sides, armor, dressed, pair
from parts import CHOICES, b, tree

MIDDLE |= {"rig": 18, "back": 18, "secure": 0}
CARRY = []


def _pockets(weight, pockets, **more):
    """How many pockets a part has for magazines, rounds, grenades and anything; the game reads them as stats."""
    return dict(more, weight=weight, **{f"pocket_{k}": v for k, v in pockets.items()})


def _on(bone, boxes):
    return [dict(x, bone=bone) for x in boxes]


def carry(name, title, worn, weight, pockets, boxes):
    armor(name, title, "root", boxes, stats=_pockets(weight, pockets), worn=worn, clothes=True)
    CARRY.append(name)


def armored(name, title, boxes, sockets, stats, pockets, **k):
    armor(name, title, "root", boxes, sockets, stats=_pockets(pockets=pockets, **stats), worn="chest", **k)


def recolored(boxes, colors):
    return [dict(x, m=colors.get(x["m"], x["m"])) for x in boxes]


# ================================================================= Pockets on the front. z: how far out the panel is that they sit on
def _magazine(x, y, z, m, hw=.74, tall=3.9):
    """Open at the top, with the magazine looking out and a cord over it."""
    return [b(hw, y, y + tall, z - 1.25, z, m + "", x=x), b(hw + .05, y - .1, y + .35, z - 1.32, z, m + "2", x=x), b(hw + .05, y + tall - .55, y + tall, z - 1.32, z, m + "2", x=x),
            b(hw - .16, y + tall - .1, y + tall + 1.0, z - 1.06, z - .16, "poly", x=x), b(hw - .1, y + tall + .8, y + tall + 1.1, z - 1.12, z - .1, "poly2", x=x),
            b(.13, y + .5, y + tall + 1.2, z - 1.4, z - 1.2, m + "3", x=x), b(.13, y + tall + 1.05, y + tall + 1.22, z - 1.35, z, m + "3", x=x), b(.26, y + 1.5, y + 2.0, z - 1.5, z - 1.3, "gun2", x=x),
            *[b(.1, y + .6, y + tall - .7, z - 1.31, z - 1.2, m + "2", x=x + q) for q in (-hw + .14, hw - .14)]]


def _flap(x, y, z, m, hw=1.0, tall=2.6, deep=1.2):
    """A closed pocket for anything."""
    return [b(hw, y, y + tall, z - deep, z, m, x=x), b(hw + .06, y + tall * .55, y + tall + .12, z - deep - .12, z, m + "2", x=x), b(hw + .04, y - .08, y + .22, z - deep - .06, z, m + "2", x=x),
            b(.24, y + tall * .3, y + tall * .75, z - deep - .22, z - deep - .05, m + "3", x=x), b(.3, y + tall * .42, y + tall * .58, z - deep - .3, z - deep - .15, "gun2", x=x)]


def _grenade(x, y, z, m):
    return [b(.62, y, y + 2.1, z - 1.3, z, m, x=x), b(.66, y - .08, y + .3, z - 1.36, z, m + "2", x=x), b(.5, y + 1.9, y + 2.6, z - 1.15, z - .15, "olive2", x=x), b(.22, y + 2.5, y + 3.0, z - .86, z - .44, "steel", x=x),
            b(.15, y + 1.0, y + 2.75, z - 1.44, z - 1.22, m + "3", x=x), b(.15, y + 2.6, y + 2.76, z - 1.4, z, m + "3", x=x)]


def _shells(x, y, z, m, n, color="red2"):
    """A card with shells in loops, brass up."""
    e = [b(n * .28 + .14, y, y + 2.3, z - .2, z, m + "2", x=x), b(n * .28 + .18, y + .7, y + 1.45, z - .86, z - .1, m + "3", x=x)]
    for i in range(n):
        at = x + (i - (n - 1) / 2) * .56
        e += [b(.22, y + .15, y + 1.9, z - .74, z - .2, color, x=at), b(.24, y + 1.85, y + 2.35, z - .78, z - .16, "brass", x=at)]
    return e


def _harness(m, x=2.35, wide=.62):
    """Straps over the shoulders that cross in the back, and one around the body."""
    front = [*pair(wide, 19.6, 24.3, -2.86, -2.42, m, x), *pair(wide - .3, 19.9, 24.0, -2.96, -2.8, m + "3", x), *pair(wide + .1, 19.9, 20.7, -3.06, -2.42, "gun2", x), *pair(wide - .22, 20.1, 20.5, -3.14, -2.9, "black", x)]
    rear = [*pair(wide, 20.4, 24.3, 2.42, 2.8, m, x), b(2.9, 19.3, 21.0, 2.42, 2.86, m), b(2.5, 19.6, 20.7, 2.8, 2.96, m + "3"), *pair(.42, 14.6, 19.5, 2.42, 2.74, m + "3", 1.5), b(4.3, 14.2, 15.3, 2.42, 2.78, m + "2"), b(.6, 14.05, 15.45, 2.7, 3.02, "gun2")]
    straps = [*pair(wide, 24.2, 24.56, -2.6, 2.6, m, x), *pair(wide + .16, 24.4, 24.72, -1.5, 1.5, m + "2", x), *pair(.16, 14.2, 15.3, -2.6, 2.6, m + "2", 4.32), *pair(.1, 14.45, 15.05, -.9, .1, "gun2", 4.44)]
    return front, rear, straps


def rig(name, title, weight, pockets, m, front, x=2.35):
    f, r, s = _harness(m, x)
    panel = [b(4.24, 13.3, 18.4, -2.84, -2.42, m), b(4.3, 13.1, 13.55, -2.92, -2.42, m + "2"), b(4.3, 18.1, 18.5, -2.92, -2.42, m + "2"), *[b(4.26, y, y + .5, -2.95, -2.8, m + "2") for y in (14.4, 15.8, 17.1)]]
    carry(name, title, "rig", weight, pockets, [*_on("rear", r), *_on("straps", s), *_on("front", [*f, *panel, *front(-2.84)])])


rig("light_rig", "Light Chest Rig", .7, dict(magazines=3, grenades=1, anything=2), "khaki", lambda z: [
    *_magazine(1.62, 13.5, z, "khaki"), *_magazine(0, 13.5, z, "khaki"), *_magazine(-1.62, 13.5, z, "khaki"), *_grenade(3.35, 14.2, z, "khaki"), *_flap(-3.4, 13.7, z, "khaki", .84, 3.4, 1.15), b(1.1, 18.4, 19.5, z - .3, z + .2, "khaki2"), b(.8, 18.6, 19.3, z - .4, z - .2, "paper")])
rig("assault_rig", "Assault Chest Rig", 1.1, dict(magazines=4, grenades=2, anything=4), "ranger", lambda z: [
    *[q for x in (2.4, .8, -.8, -2.4) for q in _magazine(x, 13.3, z, "ranger", .72)], *[q for x in (3.88, -3.88) for q in _grenade(x, 13.6, z + .1, "ranger")],
    b(3.5, 18.3, 21.6, z - .16, z + .3, "ranger"), *_flap(1.72, 19.0, z - .1, "ranger", 1.6, 2.5, .8), *_flap(-1.9, 19.0, z - .1, "ranger", 1.0, 2.9, 1.0), b(.36, 19.4, 22.5, z - 1.0, z - .2, "poly", x=-3.25), b(.1, 22.4, 24.9, z - .7, z - .5, "black", x=-3.4), b(.2, 22.4, 22.8, z - .8, z - .4, "gun2", x=-3.05)], 3.0)
rig("shell_rig", "Shotgunner's Rig", .9, dict(rounds=4, grenades=1, anything=3), "canvas", lambda z: [
    *[q for i, x in enumerate((2.75, .92, -.92, -2.75)) for q in _shells(x, 15.7, z, "canvas", 3, ("red2", "red2", "blue", "red2")[i])], *_flap(2.6, 13.2, z, "canvas", 1.5, 2.3, 1.3), *_flap(-.7, 13.2, z, "canvas", 1.5, 2.3, 1.3), *_grenade(-3.3, 13.2, z, "canvas"),
    b(1.9, 18.4, 21.0, z - .1, z + .3, "canvas"), *_flap(0, 18.7, z - .05, "canvas", 1.5, 2.1, .7)], 2.9)


rig("gunner_rig", "Machine Gunner's Rig", 1.5, dict(magazines=3, grenades=1, anything=5), "ranger", lambda z: [
    *[q for x in (2.75, 0, -2.75) for q in _flap(x, 13.2, z, "ranger", 1.3, 4.4, 1.7)], *_flap(1.6, 18.6, z - .05, "ranger", 1.2, 2.2, .8), *_flap(-1.6, 18.6, z - .05, "ranger", 1.2, 2.2, .8)])
rig("smuggler_rig", "Smuggler's Rig", 1.4, dict(magazines=4, anything=8), "canvas", lambda z: [
    *[q for x in (2.4, .8, -.8, -2.4) for q in _magazine(x, 13.3, z, "canvas", .72)], *_flap(2.6, 18.6, z - .05, "canvas", 1.3, 2.4, .9), *_flap(0, 18.6, z - .05, "canvas", 1.1, 2.4, .9), *_flap(-2.6, 18.6, z - .05, "canvas", 1.3, 2.4, .9)])
rig("marksman_rig", "Marksman's Rig", .9, dict(magazines=6, anything=2), "khaki", lambda z: [
    *[q for x in (3.35, 2.0, .67, -.67, -2.0, -3.35) for q in _magazine(x, 13.4, z, "khaki", .56)], *_flap(0, 18.6, z - .05, "khaki", 2.2, 2.2, .7)])


# ================================================================= Armored rigs: a vest with plates and the pockets of a rig
_KHAKI = {"canvas": "khaki", "canvas2": "khaki2", "canvas3": "khaki3"}
_CLOTH = {"canvas": "cloth", "canvas2": "cloth2", "canvas3": "cloth3"}
_front = -4.08
armored("patrol_armored_rig", "Patrol Armored Rig", [*recolored([*_panel(1), *_sides, *_panel(-1)], _KHAKI),
    *[q for x in (1.7, 0, -1.7) for q in _magazine(x, 13.4, _front, "khaki", .76)], *_grenade(3.25, 13.9, _front + .1, "khaki"), *_flap(-3.3, 13.6, _front + .1, "khaki", .82, 3.2, 1.1), b(1.25, 19.4, 21.8, -3.7, -2.7, "khaki2"), b(.95, 20.6, 21.4, -3.8, -3.6, "paper")],
    dict(front=((0, 18.0, -3.1), *FRONT), back=((0, 18.0, 3.1), *BACK)), dict(armor=1, weight=2.1), dict(magazines=3, grenades=1, anything=2))
armored("breacher_armored_rig", "Breacher Armored Rig", [*recolored([*_panel(1), *_sides, *_panel(-1)], _CLOTH), *pair(.2, 17.9, 21.6, -2.3, 2.3, "cloth", 4.2), *pair(.24, 21.3, 21.7, -2.35, 2.35, "cloth3", 4.2),
    *[q for x in (2.4, .8, -.8, -2.4) for q in _magazine(x, 13.2, _front, "cloth", .72)], *[q for x in (3.75, -3.75) for q in _grenade(x, 13.6, _front + .5, "cloth")],
    *_flap(0, 18.9, -3.74, "cloth", 1.2, 2.6, .9), b(3.2, 14.0, 17.6, 4.0, 5.3, "cloth"), b(3.26, 16.4, 17.8, 4.0, 5.42, "cloth2"), b(3.24, 13.9, 14.3, 4.0, 5.36, "cloth2"), *pair(.24, 15.2, 16.9, 5.3, 5.52, "cloth3", 1.7), *pair(.32, 15.6, 16.0, 5.4, 5.6, "gun2", 1.7)],
    dict(front=((0, 18.0, -3.1), *FRONT), back=((0, 18.0, 3.1), *BACK), **VEST), dict(armor=3, weight=3.4), dict(magazines=4, grenades=2, anything=4), guard=(2, ("chest", "back", "sides"), 220))
armored("scout_armored_rig", "Scout Armored Rig", [*recolored(_panel(1), _KHAKI), *recolored(_panel(-1), _KHAKI), *[q for x in (.9, -.9) for q in _magazine(x, 13.4, _front, "khaki", .76)]],
    dict(front=((0, 18.0, -3.1), *FRONT)), dict(armor=0, weight=1.2), dict(magazines=2, anything=2))
armored("siege_armored_rig", "Siege Armored Rig", [*recolored([*_panel(1), *_sides, *_panel(-1)], _CLOTH), *pair(.6, 23.6, 24.8, -2.9, 2.9, "cloth2", 3.2), b(2.6, 22.6, 25.0, 2.3, 3.4, "cloth"), b(2.4, 9.8, 13.4, -3.2, -2.3, "cloth"),
    *[q for x in (2.4, .8, -.8, -2.4) for q in _magazine(x, 13.2, _front, "cloth", .72)], *[q for x in (3.75, -3.75) for q in _grenade(x, 13.6, _front + .5, "cloth")], *_flap(1.6, 18.9, -3.74, "cloth", 1.3, 2.6, .9), *_flap(-1.6, 18.9, -3.74, "cloth", 1.3, 2.6, .9)],
    dict(front=((0, 18.0, -3.1), *FRONT), back=((0, 18.0, 3.1), *BACK), **VEST), dict(armor=4, weight=6.2), dict(magazines=4, grenades=3, anything=6), guard=(3, ("chest", "back", "sides"), 300))


CHOICES |= {"patrol_armored_rig": (dressed("patrol_armored_rig"), dict(front=PLATES, back=PLATES)),
            "breacher_armored_rig": (dressed("breacher_armored_rig"), dict(front=PLATES, back=PLATES, sides=SIDES, neck=(None, "neck_guard"), shoulders=(None, "shoulder_pads")))}
CHOICES |= {"scout_armored_rig": (dressed("scout_armored_rig"), dict(front=PLATES)),
            "siege_armored_rig": (dressed("siege_armored_rig"), dict(front=PLATES, back=PLATES, sides=SIDES, neck=(None, "neck_guard"), shoulders=(None, "shoulder_pads")))}
ARMORS |= {"gunner_rig": tree("gunner_rig"), "marksman_rig": tree("marksman_rig"), "scout_armored_rig": tree("scout_armored_rig", front=tree("plate_poly")),
           "siege_armored_rig": tree("siege_armored_rig", front=tree("plate_ceramic_heavy"), back=tree("plate_ceramic_heavy"))}
ARMORS |= {"patrol_armored_rig": tree("patrol_armored_rig", front=tree("plate_steel"), back=tree("plate_steel")),
           "breacher_armored_rig": tree("breacher_armored_rig", front=tree("plate_ceramic"), back=tree("plate_ceramic"), sides=tree("side_plates_steel"), neck=tree("neck_guard"), shoulders=tree("shoulder_pads"))}


# ================================================================= Backpacks
def _carried(m, x=3.25, low=14.5):
    """The straps of a backpack: down the front and over the shoulders."""
    front = [*pair(.56, low, 24.3, -2.74, -2.36, m + "2", x), *pair(.34, low - .4, 19.0, -2.84, -2.6, m + "3", x), *pair(.66, 18.6, 19.3, -2.94, -2.4, "gun2", x), b(x, 20.6, 21.05, -2.78, -2.5, m + "3"), b(.5, 20.5, 21.15, -2.92, -2.6, "gun2")]
    straps = [*pair(.56, 24.24, 24.62, -2.5, 2.7, m + "2", x), *pair(.18, low - .3, low + .5, -2.6, 2.7, m + "3", 4.3)]
    return [*_on("front", front), *_on("straps", straps)]


def _webbing(hw, ys, z, m, step=1.3):
    n = int(hw // step)
    return [q for y in ys for q in (b(hw, y, y + .6, z, z + .16, m + "2"), *[b(.08, y + .04, y + .56, z + .1, z + .26, m + "3", x=i * step) for i in range(-n, n + 1)])]


def _pull(x, y, z):
    return [b(.09, y - .8, y, z, z + .14, "black", x=x), b(.14, y - 1.0, y - .6, z, z + .2, "gun2", x=x)]


carry("sling_bag", "Sling Bag", "back", .5, dict(anything=9), [
    *[dict(x, bone="front", rot=("z", 38, (0, 19.2, 0))) for x in (b(.62, 12.9, 25.5, -2.78, -2.4, "cloth2"), b(.72, 18.6, 19.8, -2.92, -2.4, "gun2"))],
    *_on("straps", [b(.62, 24.2, 24.56, -2.6, 2.7, "cloth2", x=-3.4), b(.18, 14.0, 15.2, -2.6, 2.7, "cloth3", x=4.3)]),
    *_on("rear", [b(2.7, 14.0, 21.0, 2.4, 4.7, "cloth"), b(2.2, 20.8, 22.2, 2.4, 4.4, "cloth"), b(2.76, 13.8, 14.4, 2.4, 4.8, "cloth2"), b(2.2, 14.8, 18.4, 4.6, 5.5, "cloth"), b(2.26, 17.6, 18.6, 4.5, 5.62, "cloth2"), *pair(.1, 14.2, 21.4, 4.6, 4.82, "cloth3", 2.5),
        b(2.4, 20.0, 20.3, 4.5, 4.84, "black"), *_pull(1.7, 20.1, 4.8), b(.7, 15.6, 16.6, 5.4, 5.6, "paper"), b(.55, 21.9, 24.2, 2.4, 3.0, "cloth2", x=-3.0)])])
carry("day_pack", "Day Pack", "back", .9, dict(anything=18), [*_carried("navy"), *_on("rear", [
    b(3.5, 12.6, 21.8, 2.9, 5.8, "navy"), b(3.0, 21.6, 23.2, 2.9, 5.4, "navy"), b(3.3, 12.8, 22.6, 2.4, 3.0, "navy2"), b(3.56, 12.4, 13.1, 2.8, 5.9, "navy2"), b(2.8, 13.4, 17.6, 5.7, 6.9, "navy"), b(2.4, 17.4, 18.0, 5.7, 6.6, "navy"), b(2.86, 13.2, 13.7, 5.7, 7.0, "navy2"),
    *pair(.12, 13.2, 21.9, 5.2, 5.96, "navy2", 3.3), b(3.1, 21.3, 21.6, 5.4, 6.0, "black"), *_pull(2.3, 21.4, 5.9), b(2.5, 16.9, 17.15, 6.7, 7.02, "black"), *_pull(-1.7, 17.0, 6.95), b(1.1, 18.8, 20.4, 5.75, 5.98, "navy2"), b(.85, 19.1, 20.1, 5.9, 6.06, "paper"),
    *pair(.5, 13.4, 17.4, 3.2, 5.3, "navy2", 3.8), *pair(.32, 17.2, 19.4, 3.6, 4.9, "steel", 3.78), b(.8, 23.1, 23.5, 3.0, 3.4, "navy2"), b(.8, 23.4, 24.2, 3.0, 3.24, "navy2")])])
carry("assault_pack", "Assault Pack", "back", 1.4, dict(anything=27), [*_carried("ranger"), *_on("rear", [
    b(4.0, 12.0, 22.6, 2.9, 6.4, "ranger"), b(3.6, 22.4, 24.0, 2.9, 5.9, "ranger"), b(3.7, 12.2, 23.4, 2.4, 3.0, "ranger3"), b(4.06, 11.8, 12.5, 2.8, 6.5, "ranger2"), *_webbing(3.6, (20.0, 21.2), 6.4, "ranger"),
    b(3.3, 12.6, 18.8, 6.3, 7.7, "ranger"), b(3.36, 12.4, 13.0, 6.3, 7.8, "ranger2"), b(3.0, 18.6, 19.3, 6.3, 7.3, "ranger"), *_webbing(3.1, (13.6, 14.9, 16.2), 7.7, "ranger"), b(3.1, 18.2, 18.45, 7.4, 7.84, "black"), *_pull(2.4, 18.3, 7.75),
    *pair(.62, 12.4, 17.8, 3.3, 5.9, "ranger", 4.5), *pair(.68, 16.6, 18.0, 3.2, 6.0, "ranger2", 4.5), *pair(.12, 14.2, 17.4, 4.4, 4.9, "ranger3", 5.16), *pair(.12, 15.2, 15.8, 4.3, 5.0, "gun2", 5.24),
    *pair(.3, 18.8, 22.9, 6.0, 6.62, "ranger3", 3.3), *pair(.4, 20.7, 21.2, 6.4, 6.76, "gun2", 3.3), b(1.0, 23.9, 24.3, 3.0, 3.4, "ranger3"), b(1.0, 24.2, 25.0, 3.0, 3.24, "ranger3"), b(1.3, 22.8, 23.7, 5.8, 6.0, "black")])])
carry("radio_pack", "Field Radio Pack", "back", .6, dict(anything=12), [*_carried("ranger"), *_on("rear", [
    b(3.2, 14.0, 22.0, 2.9, 5.4, "olive"), b(3.26, 21.6, 22.4, 2.8, 5.5, "olive2"), b(3.26, 13.8, 14.6, 2.8, 5.5, "olive2"), *pair(.8, 16.0, 19.4, 5.4, 6.2, "olive2", 1.5),
    b(.16, 22.4, 29.0, 4.2, 4.5, "black", x=2.4), b(.5, 22.0, 23.0, 3.9, 4.8, "gun2", x=2.4), b(1.0, 20.2, 21.0, 5.4, 5.7, "black", x=-1.6)])])
carry("field_rucksack", "Field Rucksack", "back", 2.4, dict(anything=36), [*_carried("canvas", 3.25, 13.6), *_on("rear", [
    b(4.4, 11.0, 23.4, 3.1, 7.2, "canvas"), b(4.46, 10.8, 11.6, 3.0, 7.3, "canvas2"), b(4.1, 11.4, 24.0, 2.4, 3.2, "canvas3"), *pair(.24, 10.4, 25.6, 2.6, 3.1, "gun2", 4.2), b(4.4, 25.2, 25.6, 2.6, 3.0, "gun2"), b(4.4, 10.3, 10.7, 2.6, 3.0, "gun2"),
    b(4.6, 23.2, 25.2, 3.1, 7.6, "canvas"), b(4.66, 22.8, 23.5, 3.1, 7.76, "canvas2"), b(3.6, 24.6, 25.7, 3.6, 7.0, "canvas"), b(3.1, 25.2, 25.45, 6.8, 7.12, "black"), *_pull(2.3, 25.3, 7.05),
    b(3.4, 11.4, 17.0, 7.1, 8.7, "canvas"), b(3.5, 15.6, 17.3, 7.0, 8.86, "canvas2"), *pair(.3, 11.2, 23.4, 7.1, 7.44, "canvas3", 2.2), *pair(.3, 12.0, 16.0, 8.7, 8.98, "canvas3", 2.0), *pair(.42, 14.2, 14.9, 8.85, 9.1, "gun2", 2.0), *pair(.42, 19.4, 20.1, 7.3, 7.58, "gun2", 2.2),
    *pair(.85, 11.4, 17.4, 3.6, 6.8, "canvas", 5.15), *pair(.92, 15.9, 17.6, 3.5, 6.95, "canvas2", 5.15), *pair(.14, 13.4, 16.6, 4.9, 5.5, "canvas3", 6.05), *pair(.14, 14.4, 15.0, 4.8, 5.6, "gun2", 6.14), *pair(.12, 18.2, 22.6, 4.7, 5.3, "canvas3", 4.46),
    # the bedroll under it
    b(4.9, 8.5, 10.2, 3.5, 6.4, "olive"), b(4.86, 8.2, 10.5, 3.9, 6.0, "olive"), *pair(.12, 8.7, 10.0, 4.0, 5.9, "olive2", 4.94), *pair(.3, 8.05, 10.65, 3.35, 6.56, "canvas3", 2.6)])])
carry("expedition_pack", "Expedition Pack", "back", 3.2, dict(anything=45), [*_carried("ranger", 3.3, 13.0), *_on("rear", [
    b(4.7, 10.2, 24.4, 3.2, 7.8, "ranger"), b(4.76, 10.0, 10.9, 3.1, 7.9, "ranger2"), b(4.3, 10.8, 25.0, 2.4, 3.3, "ranger3"),
    # external frame rails and crossbars
    *pair(.26, 9.4, 26.8, 2.6, 3.15, "gun2", 4.55), b(4.75, 26.2, 26.7, 2.6, 3.1, "gun2"), b(4.75, 9.3, 9.8, 2.6, 3.1, "gun2"), b(4.6, 17.8, 18.2, 2.6, 3.05, "gun2"),
    # floating top lid and sleeping mat lashed above
    b(4.9, 24.0, 26.2, 3.2, 8.1, "ranger"), b(4.96, 23.6, 24.3, 3.2, 8.26, "ranger2"), b(3.8, 25.8, 27.0, 3.7, 7.5, "ranger"), b(3.3, 26.3, 26.55, 7.3, 7.62, "black"), *_pull(2.4, 26.4, 7.55),
    b(4.6, 27.0, 28.8, 3.6, 6.6, "canvas"), b(4.56, 26.7, 29.1, 4.0, 6.2, "canvas"), *pair(.14, 27.2, 28.6, 4.1, 6.1, "canvas2", 4.64), *pair(.32, 26.6, 29.2, 3.45, 6.75, "ranger3", 2.4),
    # large front bellows pockets + webbing
    b(3.7, 10.8, 17.4, 7.7, 9.5, "ranger"), b(3.8, 16.0, 17.7, 7.6, 9.66, "ranger2"), *_webbing(3.3, (12.0, 13.4, 14.8), 9.5, "ranger"),
    b(3.5, 18.2, 23.2, 7.7, 9.0, "ranger2"), b(3.6, 22.0, 23.4, 7.6, 9.15, "ranger3"), b(3.2, 22.6, 22.85, 8.85, 9.2, "black"), *_pull(-2.3, 22.7, 9.1),
    *pair(.32, 10.6, 24.4, 7.7, 8.05, "ranger3", 2.3), *pair(.32, 11.4, 16.6, 9.5, 9.78, "ranger3", 2.1), *pair(.44, 14.0, 14.7, 9.65, 9.9, "gun2", 2.1), *pair(.44, 19.8, 20.5, 8.95, 9.2, "gun2", 2.3),
    # tall dual-tier side sustainment pouches
    *pair(.95, 10.8, 17.8, 3.7, 7.3, "ranger", 5.5), *pair(1.02, 16.3, 18.0, 3.6, 7.45, "ranger2", 5.5), *pair(.14, 12.8, 17.0, 5.2, 5.8, "ranger3", 6.45), *pair(.14, 13.9, 14.6, 5.1, 5.9, "gun2", 6.54),
    *pair(.8, 18.6, 23.4, 3.9, 6.9, "ranger", 5.35), *pair(.86, 22.2, 23.6, 3.8, 7.05, "ranger2", 5.35), *pair(.12, 19.6, 22.8, 5.1, 5.7, "ranger3", 6.2), *pair(.12, 20.6, 21.2, 5.0, 5.8, "gun2", 6.3),
    # bottom bedroll
    b(5.1, 7.8, 9.6, 3.6, 6.8, "olive"), b(5.06, 7.5, 9.9, 4.0, 6.4, "olive"), *pair(.12, 8.0, 9.4, 4.1, 6.3, "olive2", 5.14), *pair(.32, 7.35, 10.05, 3.45, 6.96, "ranger3", 2.8)])])

# ================================================================= Secure containers. Nobody sees them worn
carry("secure_pouch", "Secure Pouch", "secure", .3, dict(anything=2), [
    b(2.6, 0, 3.6, -.9, .9, "poly"), b(2.4, 3.4, 4.2, -.8, .8, "poly"), b(2.66, -.08, .4, -.96, .96, "black"), b(2.3, 3.0, 3.3, -1.02, -.8, "steel"), b(.3, 2.8, 3.5, -1.16, -.9, "gun2", x=1.8), b(1.3, .9, 2.2, -1.0, -.8, "poly2"), b(.9, 1.3, 1.8, -1.08, -.9, "blue"),
    *pair(.12, .3, 3.8, -1.0, 1.0, "poly2", 2.62), b(1.0, 4.1, 4.4, -.4, .4, "black"), *pair(.2, 4.0, 5.0, -.3, .3, "black", .9), b(1.1, 4.9, 5.2, -.3, .3, "black")])
carry("secure_case", "Secure Case", "secure", .8, dict(anything=4), [
    b(3.6, 0, 2.2, -2.4, 2.4, "gun2"), b(3.66, 1.9, 2.4, -2.46, 2.46, "black"), b(3.6, 2.3, 3.6, -2.4, 2.4, "gun2"), b(3.2, 3.5, 3.9, -2.0, 2.0, "gun2"), *[q for z in (-1.4, 0, 1.4) for q in (b(3.3, 3.8, 4.02, z - .22, z + .22, "poly2"),)],
    *pair(.55, 1.2, 3.0, -2.75, -2.35, "steel", 2.4), *pair(.4, 1.5, 2.2, -2.86, -2.7, "gun", 2.4), b(1.0, 1.4, 3.0, -2.72, -2.35, "black"), *[b(.18, 1.9, 2.5, -2.84, -2.65, "steel", x=x) for x in (-.6, -.2, .2, .6)], b(1.2, 2.5, 2.9, -3.3, -3.0, "poly"), *pair(.2, 2.4, 3.0, -3.3, -2.4, "steel", 1.2),
    *[q for z in (-2.3, 2.3) for q in pair(.35, -.1, 3.7, z - .25, z + .25, "poly", 3.45)]])
carry("secure_container", "Secure Container", "secure", 1.5, dict(anything=6), [
    b(4.2, .3, 4.4, -2.9, 2.9, "gun"), b(4.3, 4.1, 4.6, -3.0, 3.0, "gun2"), b(4.2, 4.5, 6.0, -2.9, 2.9, "gun"), b(3.7, 5.9, 6.3, -2.4, 2.4, "gun2"), *[q for z in (-2.8, 2.8) for q in pair(.45, 0, 6.2, z - .35, z + .35, "gun2", 4.05)],
    b(1.35, 1.4, 3.9, -3.2, -2.8, "black"), b(1.0, 2.7, 3.6, -3.3, -3.1, "blue"), *[b(.2, 1.6 + r * .5, 1.95 + r * .5, -3.32, -3.1, "steel", x=x) for r in (0, 1) for x in (-.7, 0, .7)], *pair(.5, 3.4, 5.4, -3.3, -2.85, "steel", 2.7), *pair(.34, 3.7, 4.3, -3.42, -3.2, "gun2", 2.7),
    b(1.7, 6.9, 7.3, -.35, .35, "poly"), *pair(.25, 6.1, 7.3, -.3, .3, "steel", 1.6), *pair(.16, 1.6, 3.4, -1.7, 1.7, "gun2", 4.25), b(2.2, 6.2, 6.44, -1.9, -1.2, "red2"), b(2.2, 6.2, 6.44, 1.2, 1.9, "red2")])
