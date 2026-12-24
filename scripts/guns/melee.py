"""Melee weapons: models, numbers, recipes and how often chests have them. A blade points up, its edge to the front (-Z), and the hand is at the origin."""
import math

from grenades import drum
from parts import b, part, s


def curve(y, z, pieces, hw, m, out=0.0):
    """Boxes end to end, each leaning further forward: (length, degrees, front, back). out moves them toward the front, for an edge. Returns them and where they end."""
    made = []
    for length, lean, front, back in pieces:
        made.append(b(hw, y - .15, y + length + .25, z - front - out, z + back, m, tilt=(lean, y, z)))
        y, z = y + length * math.cos(math.radians(lean)), z - length * math.sin(math.radians(lean))
    return made, (y, z)


def wrap(y0, y1, r, m, step=1.1, h=.4):
    """Raised bands around a grip."""
    return [b(r[0], y0 + i * step, y0 + i * step + h, -r[1], r[1], m) for i in range(int((y1 - y0) / step) + 1)]


KNIFE = [b(.8, -4.0, 3.1, -1.05, 1.05, "poly"), *wrap(-3.3, 2.2, (.9, 1.18), "black"), b(.72, -5.0, -3.9, -1.0, 1.0, "gun2"), b(.95, 3.0, 3.65, -2.1, 1.75, "gun2"),
         b(.34, 3.6, 12.2, -.95, 1.2, "gun"), b(.3, 12.1, 13.5, -.95, .75, "gun"), b(.28, 13.4, 14.6, -.85, .3, "gun"), *(b(.3, 4.7 + i * .95, 5.2 + i * .95, 1.1, 1.5, "gun2") for i in range(4)),
         b(.2, 3.9, 12.3, -1.55, -.85, "edge"), b(.18, 12.2, 13.7, -1.45, -.8, "edge"), b(.16, 13.6, 14.8, -1.2, -.7, "edge"), b(.15, 14.5, 15.6, -.9, -.1, "edge"), *s(.34, .06, 4.6, 11.0, .05, .5, "black")]

_BLADE = [(2.3, 6, 1.15, .95), (2.2, 22, 1.05, .9), (2.0, 42, .9, .8), (1.8, 62, .7, .65), (1.6, 80, .42, .42)]
KARAMBIT = [b(.42, -6.5, -5.95, -1.2, 1.2, "gun2"), b(.42, -4.35, -3.8, -1.2, 1.2, "gun2"), b(.42, -6.2, -4.1, -1.65, -1.05, "gun2"), b(.42, -6.2, -4.1, 1.05, 1.65, "gun2"),
            b(.78, -3.9, 3.0, -1.0, 1.05, "tan"), *wrap(-3.0, 2.0, (.86, 1.14), "tan2", 1.6, .5), *s(.78, .1, -2.6, -2.1, -.25, .25, "steel"), *s(.78, .1, 1.3, 1.8, -.25, .25, "steel"), b(.6, 2.9, 3.5, -1.3, 1.25, "gun2"),
            *curve(3.4, 0, _BLADE, .32, "gun")[0], *curve(3.6, 0, [(n, d, f, -f + .35) for n, d, f, _ in _BLADE], .18, "edge", .4)[0]]

PUSH = [b(.95, -1.0, .9, -2.9, 2.9, "poly"), *(b(1.05, -1.08, .98, z - .22, z + .22, "black") for z in (-1.9, -.65, .65, 1.9)), b(.6, .8, 2.6, -.95, .95, "gun2"), b(.72, 2.5, 3.1, -1.75, 1.75, "gun2"),
        *(b(.34, 3.0 + i * 1.5, 4.6 + i * 1.5, -w, w, "gun") for i, w in enumerate((1.25, 1.0, .72, .42))), *(b(.18, 3.05 + i * 1.5, 4.7 + i * 1.5, -w - .42, w + .42, "edge") for i, w in enumerate((1.25, 1.0, .72, .42))),
        b(.16, 9.0, 9.9, -.35, .35, "edge"), b(.42, 3.0, 6.6, -.22, .22, "gun2")]

TOMAHAWK = [b(.68, -5.0, 14.6, -.85, .85, "poly"), *wrap(-4.2, 3.0, (.78, .98), "black"), b(.8, -5.7, -4.8, -1.05, 1.05, "gun2"), b(.95, 11.7, 15.3, -1.25, 1.3, "gun2"), *s(.95, .1, 13.0, 13.9, -.4, .4, "steel"),
            b(.6, 12.0, 15.1, -2.9, -1.1, "gun"), b(.48, 11.5, 15.7, -4.1, -2.8, "gun"), b(.34, 11.0, 16.2, -4.9, -4.0, "gun"), b(.18, 10.7, 16.5, -5.5, -4.75, "edge"),
            b(.6, 12.7, 14.7, 1.2, 2.6, "gun"), b(.44, 12.95, 14.4, 2.5, 3.8, "gun"), b(.28, 13.2, 14.1, 3.7, 4.8, "gun"), b(.16, 13.4, 13.9, 4.7, 5.5, "edge")]

MACHETE = [b(.82, -4.6, 3.2, -1.1, 1.1, "wood"), b(.84, -5.2, -4.1, -1.5, 1.05, "wood"), *(x for y in (-3.0, -.6, 1.8) for x in s(.82, .1, y, y + .55, -.28, .28, "brass")), b(.95, 3.1, 3.7, -1.35, 1.3, "gun2"),
           b(.3, 3.6, 12.0, -1.1, 1.15, "gun"), b(.3, 11.9, 19.6, -1.55, 1.2, "gun"), b(.29, 19.5, 24.6, -1.95, 1.15, "gun"), b(.27, 24.5, 25.8, -1.85, .55, "gun"), b(.25, 25.7, 26.7, -1.6, -.15, "gun"),
           b(.18, 4.4, 12.1, -1.6, -1.0, "edge"), b(.18, 11.8, 19.7, -2.05, -1.4, "edge"), b(.18, 19.4, 24.9, -2.45, -1.8, "edge"), b(.17, 24.8, 26.1, -2.3, -1.7, "edge"), b(.16, 26.0, 27.1, -2.0, -.7, "edge"), *s(.3, .05, 5.0, 23.5, .55, .95, "gun2")]

SHOVEL = [*drum(.82, -4.4, 19.4, "olive"), *wrap(-3.4, 3.2, (.92, .92), "black"), b(2.3, -6.2, -5.2, -.7, .7, "poly"), b(.5, -5.6, -4.2, -.6, .6, "gun2"), *drum(1.05, 17.6, 19.6, "gun2"), b(1.25, 19.3, 20.6, -.8, .8, "gun2"),
          b(3.1, 20.4, 27.0, -.28, .28, "olive2"), b(2.6, 26.9, 28.7, -.27, .27, "olive2"), b(1.7, 28.6, 30.1, -.26, .26, "olive2"), b(.5, 20.4, 27.6, -.55, .55, "olive"), b(3.25, 20.2, 20.9, -.5, .5, "olive"),
          *(b(.22, 21.0, 27.1, -.16, .16, "edge", x=x) for x in (-3.25, 3.25)), *(b(.35, 26.8, 28.9, -.15, .15, "edge", x=x) for x in (-2.75, 2.75)), *(b(.5, 28.5, 30.3, -.14, .14, "edge", x=x) for x in (-1.6, 1.6)), b(1.3, 30.0, 30.7, -.14, .14, "edge")]

_bar, _end = curve(22.6, 0, [(1.7, 20, .78, .78), (1.7, 55, .76, .76), (1.7, 92, .74, .74), (1.6, 118, .66, .6)], .78, "handle")
CROWBAR = [b(.8, -6.4, 22.7, -.8, .8, "handle"), *wrap(-4.0, 3.4, (.9, .9), "black"), b(.86, 20.6, 21.6, -.86, .86, "gun2"), b(.72, -8.2, -6.2, -.62, .62, "gun2"), b(.95, -9.6, -8.0, -.36, .4, "steel", tilt=(-14, -8, 0)), *_bar,
           *(b(.3, _end[0] - .2, _end[0] + 2.2, _end[1] - .45, _end[1] + .4, "steel", tilt=(128, *_end), x=x) for x in (-.5, .5))]

HAMMER = [*drum(.92, -6.6, 31.0, "wood"), *wrap(-5.4, 4.2, (1.02, 1.02), "black", 1.2, .5), *drum(1.15, -7.4, -6.4, "gun2"), *drum(1.2, 28.0, 31.2, "gun2"), b(1.9, 31.0, 35.4, -3.4, 3.4, "gun"), b(2.2, 30.7, 35.7, -5.0, -3.2, "gun2"), b(2.2, 30.7, 35.7, 3.2, 5.0, "gun2"),
          b(1.8, 31.1, 35.3, -5.35, -4.9, "steel"), b(1.8, 31.1, 35.3, 4.9, 5.35, "steel"), *s(1.9, .1, 32.0, 34.4, -2.0, 2.0, "mark_yellow"), b(.7, 35.3, 35.9, -.6, .6, "wood2")]

BATON = [*drum(.95, -5.0, 4.6, "poly"), *wrap(-4.2, 3.4, (1.02, 1.02), "black", .95, .45), *drum(1.1, -5.7, -4.9, "gun2"), *drum(1.1, 4.4, 5.2, "gun2"), *drum(.68, 5.1, 13.6, "gun"), *drum(.76, 12.8, 13.7, "gun2"), *drum(.5, 13.6, 21.6, "steel"), *drum(.82, 21.4, 23.0, "gun2")]

IRON, NUGGET, STICK, PLANKS, POLY, LEATHER = "minecraft:iron_ingot", "minecraft:iron_nugget", "minecraft:stick", "#minecraft:planks", "minecraft:black_dye", "minecraft:leather"


def numbers(damage, speed, reach, durability, tool, /, **heavy):
    return {"damage": damage, "speed": speed, "reach": reach, "durability": durability, **({"tool": tool} if tool else {}), "heavy": heavy}


# name: title, boxes, numbers, what it costs, (weight, least, most) in chests, and how the hand holds it: turn and size in the first and the third person
KINDS = {
    "knife_combat": ("Combat Knife", KNIFE, numbers(5, 2.2, 2.8, 400, "sword", blow="stab", damage=9, windup=8, reach=3, behind=2.5, pierce=.25, knockback=.2), {IRON: 3, POLY: 1}, (5, 1, 1), ((-22, 14, 0), .72, (12, 0, 0), .56)),
    "knife_karambit": ("Karambit", KARAMBIT, numbers(4, 2.8, 2.5, 320, "sword", blow="stab", damage=7, windup=6, reach=2.7, behind=3.5, pierce=.1, knockback=.1), {IRON: 3, "minecraft:yellow_dye": 1}, (3, 1, 1), ((-14, 14, 0), .8, (12, 0, 0), .62)),
    "knife_push": ("Push Dagger", PUSH, numbers(4, 2.5, 2.4, 320, "sword", blow="stab", damage=9, windup=7, reach=2.7, behind=2, pierce=.7, knockback=.1), {IRON: 2, POLY: 1}, (3, 1, 1), ((-68, 14, 0), .84, (-80, 0, 0), .66)),
    "tomahawk": ("Tactical Tomahawk", TOMAHAWK, numbers(7, 1.3, 3, 450, "axe", blow="overhead", damage=13, windup=11, reach=3.2, pierce=.3, knockback=.4), {IRON: 4, POLY: 1}, (3, 1, 1), ((-20, 14, 0), .66, (12, 0, 0), .52)),
    "machete": ("Machete", MACHETE, numbers(6, 1.7, 3.3, 450, "sword", blow="overhead", damage=11, windup=10, reach=3.5, pierce=.1, knockback=.3), {IRON: 4, PLANKS: 1}, (4, 1, 1), ((-24, 14, 0), .56, (12, 0, 0), .46)),
    "entrenching_shovel": ("Entrenching Shovel", SHOVEL, numbers(6, 1.2, 3.2, 450, "shovel", blow="overhead", damage=10, windup=11, reach=3.4, pierce=.1, knockback=.8, stun=16), {IRON: 4, STICK: 1, POLY: 1}, (4, 1, 1), ((-24, 14, 0), .52, (12, 0, 0), .44)),
    "crowbar": ("Crowbar", CROWBAR, numbers(6, 1.3, 3.1, 600, None, blow="overhead", damage=10, windup=11, reach=3.3, pierce=.2, knockback=.5, stun=20, doors="pry"), {IRON: 5, "minecraft:red_dye": 1}, (4, 1, 1), ((-24, 14, 0), .54, (12, 0, 0), .44)),
    "sledgehammer": ("Sledgehammer", HAMMER, numbers(10, .7, 3.3, 700, None, blow="overhead", damage=20, windup=18, reach=3.5, pierce=.5, knockback=1.5, stun=30, doors="break"), {IRON: 9, STICK: 2}, (2, 1, 1), ((-24, 14, 0), .5, (12, 0, 0), .42)),
    "baton": ("Telescoping Baton", BATON, numbers(4, 2.0, 3.1, 500, None, blow="overhead", damage=6, windup=7, reach=3.2, knockback=.6, stun=30), {IRON: 3, POLY: 1}, (4, 1, 1), ((-24, 14, 0), .62, (12, 0, 0), .5))}

for _name, (_title, _boxes, *_) in KINDS.items():
    part(_name, _title, "item", _boxes)
MELEE = {n: k[2] for n, k in KINDS.items()}
RECIPES = {n: (1, k[3]) for n, k in KINDS.items()}
LOOT = {n: k[4] for n, k in KINDS.items()}
HOLDS = {n: k[5] for n, k in KINDS.items()}
# the game's own groups, which decide what can be enchanted onto what
TAGS = {"swords": ["machete"], "axes": ["tomahawk"], "shovels": ["entrenching_shovel"], "enchantable/melee_weapon": ["knife_combat", "knife_karambit", "knife_push"],
        "enchantable/durability": ["knife_combat", "knife_karambit", "knife_push", "crowbar", "sledgehammer", "baton"], "enchantable/weapon": ["crowbar", "sledgehammer", "baton"]}
