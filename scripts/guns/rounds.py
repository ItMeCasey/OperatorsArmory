"""Every kind of round, loose and in its own box: looks, numbers, recipes and how often chests have them. The pictures are made in flat.py.

Only the calibers some gun in stats.py fires end up in the mod.
"""
import flat
from stats import GUNS

BOX = 128  # rounds in a box; Rounds.java has the same number
IRON, NUGGET, COPPER, POWDER = "minecraft:iron_ingot", "minecraft:iron_nugget", "minecraft:copper_ingot", "minecraft:gunpowder"
LEAD, GLOW, PAPER, GOLD = "minecraft:flint", "minecraft:glowstone_dust", "minecraft:paper", "minecraft:gold_nugget"


# what a batch of 16 of the plain round costs
COST = {"5.56x45": {COPPER: 2, POWDER: 2, NUGGET: 4}, "7.62x39": {IRON: 1, COPPER: 1, POWDER: 3}, "9x19": {COPPER: 2, POWDER: 1, NUGGET: 3}, "7.62x51": {COPPER: 3, POWDER: 4, NUGGET: 5},
        ".357 Magnum": {COPPER: 2, POWDER: 3, NUGGET: 4},
        "5.8x42": {COPPER: 2, POWDER: 2, IRON: 1}, ".338": {COPPER: 4, POWDER: 6, IRON: 1}, "9x39": {IRON: 1, COPPER: 2, POWDER: 3}, "4.6x30": {COPPER: 2, POWDER: 2, NUGGET: 4},
        ".45": {COPPER: 2, POWDER: 2, NUGGET: 4}, "12.7x99": {COPPER: 6, POWDER: 9, IRON: 2}, "5.8x21": {COPPER: 2, POWDER: 1, NUGGET: 4}, "12 gauge": {COPPER: 1, POWDER: 3, PAPER: 2, NUGGET: 6}}
# on top of that, by kind
MORE = {"ap": {IRON: 1, LEAD: 1}, "jhp": {COPPER: 1}, "subsonic": {NUGGET: 2}, "tracer": {GLOW: 1}, "match": {GOLD: 2}, "hot": {POWDER: 2}, "light": {}, "shot": {NUGGET: 3},
        "buck4": {NUGGET: 1}, "bird": {}, "slug": {LEAD: 1}, "apslug": {IRON: 1, LEAD: 1}, "flechette": {IRON: 1}}
# by kind: the bullet's shape, its color, and the colors of its tip and of the ring behind it. For shells the shape and the hull
LOOK = {"fmj": ("pointed", "copper"), "ap": ("pointed", "copper", "black"), "jhp": ("hollow", "copper", None, "green"), "subsonic": ("blunt", "steel", "blue"), "tracer": ("pointed", "copper", "orange"),
        "match": ("pointed", "silver"), "hot": ("pointed", "copper", None, "yellow"), "light": ("blunt", "steel", None, "cyan"), "shot": ("capsule", "purple"),
        "buck": ("crimp", "red"), "buck4": ("crimp", "green"), "bird": ("crimp", "blue"), "slug": ("slug", "white"), "apslug": ("sabot", "black"), "flechette": ("darts", "yellow")}
# the stripe on the box
STRIPE = {"fmj": "brass", "ap": "black", "jhp": "green", "subsonic": "blue", "tracer": "red", "match": "white", "hot": "orange", "light": "cyan", "shot": "purple"}
# the box of a caliber: its template and the color of the card
CARTON = {"5.56x45": ("slender", "olive"), "7.62x39": ("short", "kraft"), "9x19": ("pistol", "white"), "7.62x51": ("big", "navy"), ".357 Magnum": ("revolver", "slate"), "12 gauge": ("shell", "cream"),
          "5.8x42": ("slender", "kraft"), ".338": ("big", "slate"), "9x39": ("short", "olive"), "4.6x30": ("pistol", "navy"), ".45": ("pistol", "kraft"), "12.7x99": ("big", "olive"), "5.8x21": ("pistol", "olive")}

# caliber: the start of its ids, its title, and by kind: title, numbers. speed is the speed the damage is meant for, in m/s; the rest are
# explained in Round.java. The first kind is the plain one
CALIBERS = {
    ".338": ("338", ".338", {
        "fmj": ("FMJ", dict(damage=22, speed=880, penetration=.7, pierce=5, drag=.0006)),
        "ap": ("AP", dict(damage=20, speed=880, penetration=.95, pierce=6, drag=.0006, velocity=1.03, recoil=1.08, heat=1.35, wear=1.35)),
        "jhp": ("JHP", dict(damage=29.7, speed=880, penetration=0.17, pierce=2, drag=0.0006)),
        "subsonic": ("Subsonic", dict(damage=25.3, speed=880, penetration=0.45, pierce=3, drag=0.0006, velocity=.75, noise=0.45, recoil=.8)),
        "tracer": ("Tracer", dict(damage=22, speed=880, penetration=0.7, pierce=4, drag=0.0006, heat=1.1, tracer="#FF7A30"))}),
    "9x39": ("9x39", "9x39mm", {
        "fmj": ("FMJ", dict(damage=10.5, speed=290, penetration=.55, pierce=4, drag=.0009, noise=.5)),
        "ap": ("AP", dict(damage=9.5, speed=290, penetration=.85, pierce=5, drag=.0009, velocity=1.03, noise=.5, heat=1.3, wear=1.3)),
        "jhp": ("JHP", dict(damage=14.2, speed=290, penetration=0.14, pierce=2, drag=0.0009, noise=0.5)),
        "subsonic": ("Subsonic", dict(damage=12.1, speed=290, penetration=0.36, pierce=3, drag=0.0009, velocity=.75, noise=0.23, recoil=.8)),
        "tracer": ("Tracer", dict(damage=10.5, speed=290, penetration=0.55, pierce=4, drag=0.0009, heat=1.1, tracer="#FF7A30", noise=0.5))}),
    "4.6x30": ("46", "4.6x30mm", {
        "fmj": ("FMJ", dict(damage=6, speed=720, penetration=.65, pierce=4, drag=.0017)),
        "ap": ("AP", dict(damage=5.5, speed=720, penetration=.86, pierce=4, drag=.0016, velocity=1.04, recoil=1.08, heat=1.3, wear=1.3)),
        "jhp": ("JHP", dict(damage=8.1, speed=720, penetration=0.16, pierce=2, drag=0.0017)),
        "subsonic": ("Subsonic", dict(damage=6.9, speed=720, penetration=0.42, pierce=3, drag=0.0017, velocity=.75, noise=0.45, recoil=.8)),
        "tracer": ("Tracer", dict(damage=6, speed=720, penetration=0.65, pierce=3, drag=0.0017, heat=1.1, tracer="#FF7A30"))}),
    ".45": ("45", ".45", {
        "fmj": ("FMJ", dict(damage=8, speed=260, penetration=.22, pierce=2, drag=.0017, noise=.7)),
        "ap": ("AP", dict(damage=7, speed=260, penetration=.62, pierce=3, drag=.0015, velocity=1.1, recoil=1.1, noise=.7, heat=1.3, wear=1.3)),
        "jhp": ("JHP", dict(damage=10.8, speed=260, penetration=0.06, pierce=2, drag=0.0017, noise=0.7)),
        "subsonic": ("Subsonic", dict(damage=9.2, speed=260, penetration=0.14, pierce=2, drag=0.0017, velocity=.75, noise=0.32, recoil=.8)),
        "tracer": ("Tracer", dict(damage=8, speed=260, penetration=0.22, pierce=2, drag=0.0017, heat=1.1, tracer="#FF7A30", noise=0.7))}),
    "12.7x99": ("127", "12.7x99mm", {
        "fmj": ("FMJ", dict(damage=30, speed=890, penetration=.85, pierce=6, drag=.0005)),
        "ap": ("AP", dict(damage=28, speed=890, penetration=.99, pierce=6, drag=.0005, recoil=1.08, heat=1.35, wear=1.35)),
        "jhp": ("JHP", dict(damage=40.5, speed=890, penetration=0.21, pierce=3, drag=0.0005)),
        "subsonic": ("Subsonic", dict(damage=34.5, speed=890, penetration=0.55, pierce=4, drag=0.0005, velocity=.75, noise=0.45, recoil=.8)),
        "tracer": ("Tracer", dict(damage=30, speed=890, penetration=0.85, pierce=5, drag=0.0005, heat=1.1, tracer="#FF7A30"))}),
    "5.8x42": ("58", "5.8x42mm", {
        "fmj": ("FMJ", dict(damage=8.5, speed=930, penetration=.42, pierce=3, drag=.0012)),
        "ap": ("AP", dict(damage=7.5, speed=930, penetration=.83, pierce=4, drag=.0011, velocity=1.04, recoil=1.08, heat=1.35, wear=1.35)),
        "jhp": ("JHP", dict(damage=12, speed=930, penetration=.06, pierce=2, drag=.0015)),
        "subsonic": ("Subsonic", dict(damage=10, speed=930, penetration=.27, pierce=2, drag=.0009, velocity=.68, recoil=.8, noise=.38)),
        "tracer": ("Tracer", dict(damage=8.5, speed=930, penetration=.42, pierce=3, drag=.0012, heat=1.1, tracer="#6CFF4A"))}),
    "5.8x21": ("58x21", "5.8x21mm", {
        "fmj": ("FMJ", dict(damage=5.5, speed=480, penetration=.45, pierce=3, drag=.0015)),
        "jhp": ("JHP", dict(damage=8, speed=480, penetration=.1, pierce=1, drag=.0018, velocity=.98)),
        "ap": ("AP", dict(damage=4.5, speed=480, penetration=.8, pierce=4, drag=.0013, velocity=1.08, recoil=1.1, heat=1.3, wear=1.3)),
        "subsonic": ("Subsonic", dict(damage=7, speed=480, penetration=.22, pierce=1, drag=.0013, velocity=.68, recoil=.8, noise=.45)),
        "tracer": ("Tracer", dict(damage=5.5, speed=480, penetration=.45, pierce=3, drag=.0015, heat=1.1, tracer="#FF7A30"))}),
    "5.56x45": ("556", "5.56x45mm", {
        "fmj": ("FMJ", dict(damage=8, speed=880, penetration=.35, pierce=3, drag=.0011)),
        "ap": ("AP", dict(damage=7, speed=880, penetration=.8, pierce=4, drag=.0010, velocity=1.05, recoil=1.08, heat=1.35, wear=1.35)),
        "jhp": ("JHP", dict(damage=11.5, speed=880, penetration=.05, pierce=2, drag=.0014)),
        "subsonic": ("Subsonic", dict(damage=9.5, speed=880, penetration=.25, pierce=2, drag=.0009, velocity=.7, recoil=.8, noise=.38)),
        "tracer": ("Tracer", dict(damage=8, speed=880, penetration=.35, pierce=3, drag=.0011, heat=1.1, tracer="#FF7A30")),
        "match": ("Match", dict(damage=8.5, speed=880, penetration=.38, pierce=3, drag=.0008, velocity=1.03, accuracy=.6))}),
    "7.62x39": ("762", "7.62x39mm", {
        "fmj": ("FMJ", dict(damage=10.5, speed=715, penetration=.45, pierce=3, drag=.0013)),
        "ap": ("AP", dict(damage=9, speed=715, penetration=.85, pierce=5, drag=.0012, velocity=1.04, recoil=1.08, heat=1.35, wear=1.35)),
        "jhp": ("JHP", dict(damage=15, speed=715, penetration=.08, pierce=2, drag=.0017)),
        "subsonic": ("Subsonic", dict(damage=12.5, speed=715, penetration=.32, pierce=2, drag=.0010, velocity=.7, recoil=.8, noise=.38)),
        "tracer": ("Tracer", dict(damage=10.5, speed=715, penetration=.45, pierce=3, drag=.0013, heat=1.1, tracer="#6CFF4A"))}),
    "9x19": ("9", "9x19mm", {
        "fmj": ("FMJ", dict(damage=6, speed=360, penetration=.25, pierce=2, drag=.0016)),
        "jhp": ("JHP", dict(damage=8.5, speed=360, penetration=.08, pierce=1, drag=.0018, velocity=.98)),
        "ap": ("AP", dict(damage=5, speed=360, penetration=.7, pierce=3, drag=.0014, velocity=1.12, recoil=1.1, heat=1.3, wear=1.3)),
        "subsonic": ("Subsonic", dict(damage=7.5, speed=360, penetration=.22, pierce=1, drag=.0014, velocity=.8, recoil=.85, noise=.5)),
        "hot": ("+P", dict(damage=6.5, speed=360, penetration=.32, pierce=2, drag=.0016, velocity=1.15, recoil=1.3, noise=1.15, heat=1.4, wear=1.6)),
        "tracer": ("Tracer", dict(damage=6, speed=360, penetration=.25, pierce=2, drag=.0016, heat=1.1, tracer="#FF7A30"))}),
    "7.62x51": ("762x51", "7.62x51mm", {
        "fmj": ("FMJ", dict(damage=15, speed=840, penetration=.55, pierce=4, drag=.0009)),
        "ap": ("AP", dict(damage=13, speed=840, penetration=.92, pierce=6, drag=.0009, velocity=1.04, recoil=1.08, heat=1.35, wear=1.35)),
        "jhp": ("JHP", dict(damage=21, speed=840, penetration=.12, pierce=3, drag=.0012)),
        "subsonic": ("Subsonic", dict(damage=18, speed=840, penetration=.38, pierce=3, drag=.0007, velocity=.7, recoil=.75, noise=.38)),
        "tracer": ("Tracer", dict(damage=15, speed=840, penetration=.55, pierce=4, drag=.0009, heat=1.1, tracer="#FF7A30")),
        "match": ("Match", dict(damage=16, speed=840, penetration=.58, pierce=4, drag=.0006, velocity=1.03, accuracy=.55))}),
    ".357 Magnum": ("357", ".357 Magnum", {
        "fmj": ("FMJ", dict(damage=12, speed=440, penetration=.38, pierce=2, drag=.0015)),
        "jhp": ("JHP", dict(damage=17, speed=440, penetration=.1, pierce=1, drag=.0017)),
        "ap": ("AP", dict(damage=10, speed=440, penetration=.8, pierce=4, drag=.0013, velocity=1.06, recoil=1.1, heat=1.3, wear=1.3)),
        "hot": ("+P", dict(damage=13, speed=440, penetration=.45, pierce=2, drag=.0015, velocity=1.15, recoil=1.4, noise=1.15, heat=1.4, wear=1.6)),
        "light": ("Light Load", dict(damage=11, speed=440, penetration=.2, pierce=1, drag=.0016, velocity=.75, recoil=.5, noise=.6, heat=.7, wear=.6)),
        "shot": ("Shotshell", dict(damage=1.6, speed=440, penetration=.02, pierce=1, drag=.012, velocity=.85, recoil=.8, pellets=12, spread=320))}),
    # damage is for one pellet
    "12 gauge": ("12", "12 Gauge", {
        "buck": ("00 Buckshot", dict(damage=3.4, speed=400, penetration=.18, pierce=2, drag=.006, pellets=9, spread=130)),
        "buck4": ("No. 4 Buckshot", dict(damage=1.6, speed=400, penetration=.08, pierce=1, drag=.009, pellets=21, spread=190)),
        "bird": ("Birdshot", dict(damage=.8, speed=400, penetration=0, pierce=1, drag=.016, recoil=.7, noise=.9, heat=.8, pellets=30, spread=300)),
        "slug": ("Slug", dict(damage=23, speed=400, penetration=.45, pierce=3, drag=.0028, recoil=1.1, accuracy=.8)),
        "apslug": ("AP Slug", dict(damage=17, speed=400, penetration=.88, pierce=5, drag=.0018, velocity=1.2, recoil=1.15, accuracy=.6, heat=1.3, wear=1.3)),
        "flechette": ("Flechette", dict(damage=1.9, speed=400, penetration=.72, pierce=3, drag=.003, velocity=1.15, heat=1.15, wear=1.2, pellets=14, spread=110))})}

FIRED = {gun[0] for gun in GUNS.values()}


def stripe(kind, card):
    """Blue does not show on the blue box."""
    return "cyan" if (kind, card) == ("subsonic", "navy") else STRIPE[kind]


def pictures(caliber, kind):
    """The loose round and its box."""
    look, (shape, card) = LOOK[kind], CARTON[caliber]
    if caliber == "12 gauge":
        return flat.shell(*look), flat.box(shape, card, look[1], look[1])
    if kind == "tracer" and caliber == "7.62x39":
        look = (*look[:2], "lime")
    return flat.cartridge(caliber, *look), flat.box(shape, card, stripe(kind, card), look[1])


ROUNDS, TITLES, PICTURES, RECIPES, LOOT = {}, {}, {}, {}, {}
LIKE = {}  # the boxes another mod added, by the box each is a copy of
for caliber, (short, name, kinds) in CALIBERS.items():
    if caliber not in FIRED:
        continue
    for i, (kind, (title, numbers)) in enumerate(kinds.items()):
        loose, box = f"round_{short}_{kind}", f"box_{short}_{kind}"
        ROUNDS[loose] = (caliber, numbers)
        TITLES[loose], TITLES[box] = f"{name} {title}", f"{name} {title} Box"
        PICTURES[loose], PICTURES[box] = pictures(caliber, kind)
        cost = dict(COST[caliber])
        for item, more in MORE.get(kind, {}).items():
            cost[item] = cost.get(item, 0) + more
        RECIPES[loose] = (16, cost)
        RECIPES[box] = (1, {PAPER: 4, **{item: n * BOX // 16 + (4 if item == PAPER else 0) for item, n in cost.items()}})
        LOOT[loose] = (20, 10, 40) if i == 0 else (5, 8, 24)
        if i == 0:
            LOOT[box] = (2, 1, 1)
