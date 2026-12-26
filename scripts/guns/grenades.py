"""Hand grenades: models with and without the pin, numbers, recipes and how often chests have them."""
from parts import PARTS, b, part, s
from draw_colors import SMOKES

IRON, POWDER, NUGGET, GLOW, PAPER = "minecraft:iron_ingot", "minecraft:gunpowder", "minecraft:iron_nugget", "minecraft:glowstone_dust", "minecraft:paper"


def fuze(y, out, low):
    """The head a grenade is thrown with, standing at height y. The lever runs down in front of the body at z = -out to height low."""
    head = [b(.72, y - .15, y + .5, -.72, .72, "steel"), b(.95, y + .4, y + 1.5, -.95, .95, "gun2"), b(.5, y + 1.4, y + 1.75, -.5, .5, "steel")]
    lever = [b(.48, y + 1.5, y + 1.72, .3 - out, .7, "frame"), b(.48, y + .5, y + 1.6, .25 - out, .5 - out, "frame"), b(.48, low, y + .7, -out, .28 - out, "frame"), b(.3, low - .25, low + .1, -.1 - out, .2 - out, "frame")]
    pin = [b(1.45, y + .85, y + 1.08, -.12, .12, "steel"), *(b(.11, y + lo, y + hi, z0, z1, "brass", x=1.5) for lo, hi, z0, z1 in ((.75, .97, -.8, .8), (-1.05, -.83, -.8, .8), (-.95, .87, -.95, -.73), (-.95, .87, .73, .95)))]
    return head + lever, pin


def drum(r, y0, y1, m):
    """An upright can: a square and two plates that take its corners off."""
    k = r * .72
    return [b(r * .9, y0, y1, -r * .9, r * .9, m), b(r, y0 + .02, y1 - .02, -k, k, m), b(k, y0 + .04, y1 - .04, -r, r, m)]


def spots(r, y, w, h, m):
    """The same mark on all four sides."""
    return [*s(r, .07, y, y + h, -w, w, m), b(w, y, y + h, r - .02, r + .05, m), b(w, y, y + h, -r - .05, -r + .02, m)]


BALL = [b(2.0, .75, 4.05, -2.0, 2.0, "olive"), b(2.35, 1.25, 3.55, -1.5, 1.5, "olive"), b(1.5, 1.27, 3.53, -2.35, 2.35, "olive"), b(1.5, .2, 4.6, -1.5, 1.5, "olive"),
        *drum(2.4, 2.75, 3.05, "mark_yellow"), b(1.0, 0, .3, -1.0, 1.0, "olive2")]
TUBE = [*drum(1.7, .5, 6.4, "gun"), *drum(1.95, 0, .75, "gun2"), *drum(1.95, 6.1, 6.8, "gun2"), *drum(1.75, 5.35, 5.6, "lamp2"), *(x for y in (1.25, 2.6, 3.95) for x in spots(1.72, y, .42, .85, "black"))]

LITTLE = [b(1.45, .5, 3.0, -1.45, 1.45, "poly"), b(1.7, .9, 2.6, -1.05, 1.05, "poly"), b(1.05, .92, 2.58, -1.7, 1.7, "poly"), b(1.05, .1, 3.4, -1.05, 1.05, "poly"), *drum(1.76, 1.95, 2.2, "mark_yellow")]
STICK = [*drum(.75, 0, 7.2, "wood"), *drum(.95, 0, .7, "frame2"), *drum(.95, 6.7, 7.3, "frame2"), *drum(2.0, 7.2, 11.8, "olive"), *drum(2.12, 7.0, 7.5, "olive2"), *drum(2.12, 11.4, 11.9, "olive2"), *drum(2.05, 9.9, 10.25, "mark_yellow")]
EGG = [*drum(1.5, .3, 4.6, "frame"), *drum(1.9, .9, 3.9, "frame"), *drum(1.96, 2.2, 2.9, "mark_red"), *drum(1.1, 0, .4, "frame2"), *(x for y in (1.25, 3.2) for x in spots(1.9, y, .75, .3, "frame2"))]

KINDS = {"grenade_frag": ("Frag Grenade", BALL, fuze(4.6, 2.75, 1.9), dict(kind="frag", fuse=70, radius=8, damage=32, noise=96), (2, {IRON: 3, POWDER: 4, NUGGET: 2}), (5, 1, 3)),
         "grenade_mini": ("Mini Frag Grenade", LITTLE, fuze(3.4, 2.1, 1.3), dict(kind="frag", fuse=40, radius=5, damage=24, noise=72, speed=1.15), (3, {IRON: 2, POWDER: 3, NUGGET: 3}), (5, 1, 3)),
         "grenade_heavy": ("Heavy Stick Grenade", STICK, fuze(11.9, 2.4, 9.0), dict(kind="frag", fuse=100, radius=11, damage=46, noise=128, speed=.85), (1, {IRON: 3, POWDER: 5, "minecraft:stick": 1}), (2, 1, 1)),
         "grenade_impact": ("Impact Grenade", EGG, fuze(4.6, 2.3, 1.7), dict(kind="frag", fuse=100, radius=6, damage=28, noise=96, impact=True), (2, {IRON: 3, POWDER: 4, "minecraft:redstone": 1}), (3, 1, 2)),
         "grenade_flash": ("Flashbang", TUBE, fuze(6.8, 2.35, 3.2), dict(kind="flash", fuse=30, radius=16, duration=110, noise=64), (2, {IRON: 2, POWDER: 2, GLOW: 3, NUGGET: 2}), (4, 1, 3))}
for _color, (_title, _rgb) in SMOKES.items():
    _can = [*drum(1.95, .25, 7.3, "olive"), *drum(2.1, 0, .5, "olive2"), *drum(2.1, 7.0, 7.6, f"smoke_{_color}"), *drum(2.0, 4.6, 5.7, f"smoke_{_color}"), *(b(.3, 7.5, 7.68, z - .3, z + .3, "black", x=x) for x in (-1.3, 1.3) for z in (-1.0, 1.0))]
    KINDS[f"grenade_smoke_{_color}"] = (f"{_title} Smoke Grenade", _can, fuze(7.6, 2.45, 3.4), dict(kind="smoke", fuse=30, radius=5, duration=360, noise=12, color="#%02X%02X%02X" % _rgb),
                                        (2, {IRON: 2, POWDER: 2, PAPER: 2, f"minecraft:{_color}_dye": 1}), (4, 1, 3) if _color == "white" else (1, 1, 2))

_STICK = [*drum(.85, .25, 7.6, "frame"), *drum(1.0, 0, .5, "frame2"), *drum(1.0, 7.3, 7.9, "black"), *drum(.95, 2.4, 6.2, "bone"), *drum(1.02, 1.6, 2.1, "black")]
KINDS["grenade_ir_flare"] = ("Infrared Flare", _STICK, fuze(7.9, 1.4, 3.4), dict(kind="flare", fuse=10, radius=12, duration=2400, noise=0),
                             (4, {IRON: 1, "minecraft:glowstone_dust": 2, PAPER: 1}), (3, 2, 4))

for _name, _title, _mark, _color, _radius, _burns, _cost in (("road_flare", "Road Flare", "mark_red", "#FF3020", 14, 3600, {PAPER: 2, POWDER: 1, "minecraft:red_dye": 1}),
                                                             ("parachute_flare", "Parachute Flare Cartridge", "mark_yellow", "#FFE8C0", 32, 900, {IRON: 1, PAPER: 1, POWDER: 2, "minecraft:glowstone_dust": 1})):
    KINDS[f"grenade_{_name}"] = (_title, [*drum(.9, .25, 6.6, _mark), *drum(1.05, 0, .6, "brass"), *drum(.95, 6.4, 7.0, "black")], fuze(7.0, 1.4, 3.0),
                                 dict(kind="flare", fuse=10, radius=_radius, duration=_burns, noise=8, color=_color), (4, _cost), (3, 2, 4))

# the item as it is carried, and what is left of it once the pin is out. The hand keeps the lever down
LIVE = {}
for _name, (_title, _body, (_head, _rest), *_) in KINDS.items():
    part(_name, _title, "item", [*_body, *_head, *_rest]); LIVE[_name] = [*_body, *_head]
GRENADES = {n: k[3] for n, k in KINDS.items()}
RECIPES = {n: k[4] for n, k in KINDS.items()}
LOOT = {n: k[5] for n, k in KINDS.items()}
