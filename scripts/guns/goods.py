"""What is not a gun part: rounds, the ammo box, the cleaning kit and the guide book. Their models, the rounds' numbers, every recipe and the chest loot."""
from parts import LASERS, PARTS, b, part, s, tube
from stats import MAGAZINES, PISTOL_LASERS, STATS, TAGS

R = 1.35  # rounds are drawn a little fatter than they are, or they would be needles


def cartridge(r, case, neck, bullet, tip, shell, head, band=None, blunt=False):
    """A round lying along -Z: case length, neck length, bullet length and half width of the tip."""
    r *= R; k = r * .82 if neck else r; z = case + neck
    e = [*tube(r * 1.02, -.16, 0, shell), *tube(r * .8, -.3, -.14, shell), *tube(r, -case, -.28, shell)]
    if neck:
        e += [*tube(r * .9, -case - .14, -case + .02, shell), *tube(k * .92, -z, -case - .1, shell)]
    if band:
        e += tube(k * .9, -z - .18, -z + .02, band)
    e += tube(k * .84, -z - bullet * .45, -z + .02, head)
    e += tube(k * (.7 if blunt else .6), -z - bullet * .75, -z - bullet * .43, head)
    return e + tube(k * (.5 if blunt else tip), -z - bullet, -z - bullet * .73, head)


def shell(hull, front):
    """A shotgun shell lying along -Z: a brass head and a plastic hull, folded shut or with a slug in it."""
    r = .62 * R
    return [*tube(r * 1.1, -.14, 0, "brass"), *tube(r * 1.02, -1.0, -.1, "brass"), *tube(r, -4.1, -.95, hull), *tube(r * .86, -4.4, -4.05, front)]


# id: title, caliber, model, numbers. speed is the speed the damage is meant for, in m/s; the rest are explained in Round.java
ROUNDS = {
    "round_556_fmj": ("5.56x45mm FMJ", "5.56x45", cartridge(.32, 2.35, .45, 1.1, .3, "brass", "copper"), dict(damage=8, speed=880, penetration=.35, drag=.0011)),
    "round_556_ap": ("5.56x45mm AP", "5.56x45", cartridge(.32, 2.35, .45, 1.1, .3, "brass", "black"), dict(damage=7, speed=880, penetration=.8, drag=.0010, velocity=1.05, heat=1.35, wear=1.35)),
    "round_556_subsonic": ("5.56x45mm Subsonic", "5.56x45", cartridge(.32, 2.35, .45, 1.0, .3, "brass", "steel", "blue", True), dict(damage=9.5, speed=880, penetration=.25, drag=.0009, velocity=.7, noise=.38)),
    "round_556_tracer": ("5.56x45mm Tracer", "5.56x45", cartridge(.32, 2.35, .45, 1.1, .3, "brass", "copper", "red2"), dict(damage=8, speed=880, penetration=.35, drag=.0011, heat=1.1, tracer="#FF7A30")),
    "round_762_fmj": ("7.62x39mm FMJ", "7.62x39", cartridge(.38, 2.0, .4, 1.15, .3, "gun2", "copper"), dict(damage=10.5, speed=715, penetration=.45, drag=.0013)),
    "round_9_fmj": ("9x19mm FMJ", "9x19", cartridge(.33, 1.27, 0, .7, .5, "brass", "copper", blunt=True), dict(damage=6, speed=360, penetration=.25, drag=.0016)),
    "round_9_jhp": ("9x19mm JHP", "9x19", cartridge(.33, 1.27, 0, .62, .6, "brass", "copper", blunt=True) + tube(.2, -1.92, -1.88, "black"), dict(damage=8.5, speed=360, penetration=.08, drag=.0018, velocity=.98)),
    "round_12_buck": ("12 Gauge 00 Buckshot", "12 gauge", shell("red2", "red2"), dict(damage=4, speed=400, penetration=.05, drag=.006, pellets=8, spread=110)),
    "round_12_slug": ("12 Gauge Slug", "12 gauge", shell("blue", "steel"), dict(damage=20, speed=440, penetration=.3, drag=.0028, velocity=1.1)),
    "round_762x51_fmj": ("7.62x51mm FMJ", "7.62x51", cartridge(.4, 2.75, .5, 1.25, .3, "brass", "copper"), dict(damage=14, speed=830, penetration=.5, drag=.0008)),
    "round_762x51_ap": ("7.62x51mm AP", "7.62x51", cartridge(.4, 2.75, .5, 1.25, .3, "brass", "black"), dict(damage=12.5, speed=830, penetration=.9, drag=.0008, velocity=1.03, heat=1.35, wear=1.35)),
    "round_357_fmj": (".357 Magnum FMJ", ".357 Magnum", cartridge(.32, 2.2, 0, .75, .5, "brass", "copper", blunt=True), dict(damage=10.5, speed=420, penetration=.35, drag=.0015)),
    "round_357_jhp": (".357 Magnum JHP", ".357 Magnum", cartridge(.32, 2.2, 0, .68, .6, "brass", "copper", blunt=True) + tube(.2, -2.9, -2.86, "black"), dict(damage=14, speed=420, penetration=.12, drag=.0017))}

for name, (title, _, boxes, _) in ROUNDS.items():
    part(name, title, "item", boxes)
part("ammo_box", "Ammo Box", "item", [
    b(2.6, 0, 3.6, -3.6, 3.6, "tan"), b(2.7, 3.2, 3.8, -3.7, 3.7, "tan"), b(.5, 3.7, 3.86, -3.7, 3.7, "tan2"), *s(2.6, .06, .5, .8, -2.6, -.6, "tan2"), *s(2.6, .06, 1.1, 1.4, -2.6, -1.2, "tan2"),
    *s(2.6, .06, 2.1, 2.8, .4, 2.6, "tan2"), *s(2.6, .06, 1.4, 1.7, 1.0, 2.6, "tan2"), b(1.6, 1.2, 2.4, 3.55, 3.68, "tan2"), b(1.6, 1.2, 2.4, -3.68, -3.55, "tan2")])
part("cleaning_kit", "Cleaning Kit", "item", [
    b(2.4, 0, 1.7, -3.8, 3.8, "olive"), b(2.5, 1.6, 2.5, -3.9, 3.9, "olive2"), *s(2.4, .16, 1.2, 1.9, -2.6, -1.9, "steel"), *s(2.4, .16, 1.2, 1.9, 1.9, 2.6, "steel"), b(.25, 2.4, 3.0, -1.4, -1.1, "frame2"), b(.25, 2.4, 3.0, 1.1, 1.4, "frame2"),
    b(.25, 2.9, 3.2, -1.4, 1.4, "frame2"), *s(2.4, .06, .4, .8, -.9, .9, "lamp2"), *s(2.4, .06, .1, 1.1, -.2, .2, "lamp2")])
part("guide_book", "Operator's Armory Guide", "item", [
    b(.55, 0, 6.4, -2.4, 2.4, "gun2", x=0), b(.42, .2, 6.2, -2.5, 2.2, "paper"), b(.62, -.05, 6.45, 1.9, 2.5, "gun"), *s(.55, .06, 4.2, 4.9, -1.7, 1.3, "brass"), *s(.55, .06, 1.6, 1.9, -1.3, .9, "brass"), *s(.55, .06, 1.6, 3.6, -.35, -.05, "brass"),
    *s(.55, .06, 2.4, 2.7, -1.3, .9, "brass"), *s(.55, .07, 0, .7, -2.4, -1.7, "steel"), *s(.55, .07, 5.7, 6.4, -2.4, -1.7, "steel")])

IRON, NUGGET, COPPER, POWDER, PLANKS, STICK = "minecraft:iron_ingot", "minecraft:iron_nugget", "minecraft:copper_ingot", "minecraft:gunpowder", "#minecraft:planks", "minecraft:stick"
POLY, GLASS, REDSTONE, LEAD = "minecraft:black_dye", "minecraft:glass_pane", "minecraft:redstone", "minecraft:flint"
# made at the workbench: how many, and what they cost
RECIPES = {
    "round_556_fmj": (16, {COPPER: 2, POWDER: 2, NUGGET: 4}), "round_556_ap": (16, {COPPER: 2, POWDER: 3, IRON: 1, LEAD: 1}), "round_556_subsonic": (16, {COPPER: 2, POWDER: 1, NUGGET: 6}),
    "round_556_tracer": (16, {COPPER: 2, POWDER: 2, NUGGET: 4, "minecraft:glowstone_dust": 1}), "round_762_fmj": (16, {IRON: 1, COPPER: 1, POWDER: 3}), "round_9_fmj": (20, {COPPER: 2, POWDER: 1, NUGGET: 4}),
    "round_9_jhp": (20, {COPPER: 3, POWDER: 1, NUGGET: 2}), "ammo_box": (1, {"minecraft:paper": 6, "minecraft:string": 1}), "cleaning_kit": (1, {"#minecraft:wool": 1, STICK: 2, IRON: 1, COPPER: 1}),
    "iw4_lower": (1, {IRON: 6, REDSTONE: 1}), "iw4_upper": (1, {IRON: 5}), "iw4_handle": (1, {IRON: 1}), "iw4_barrel_short": (1, {IRON: 5}), "iw4_barrel_long": (1, {IRON: 7}), "iw4_gas_block": (1, {IRON: 1}),
    "iw4_handguard_slotted": (1, {IRON: 3}), "iw4_handguard_quad": (1, {IRON: 4}), "iw4_tube": (1, {IRON: 2}), "iw4_stock_adjustable": (1, {IRON: 1, POLY: 2}), "iw4_stock_fixed": (1, {IRON: 2, POLY: 3}),
    "iw4_grip": (1, {IRON: 1, POLY: 1}), "iw4_magazine": (1, {IRON: 1, POLY: 1}), "iw4_brake": (1, {IRON: 2}),
    "zk47_receiver": (1, {IRON: 9, REDSTONE: 1}), "zk47_barrel": (1, {IRON: 7}), "zk47_gas_tube": (1, {IRON: 1, PLANKS: 1}), "zk47_handguard_wood": (1, {IRON: 1, PLANKS: 3}), "zk47_handguard_rail": (1, {IRON: 4}),
    "zk47_cover": (1, {IRON: 2}), "zk47_cover_rail": (1, {IRON: 3}), "zk47_stock_wood": (1, {IRON: 1, PLANKS: 4}), "zk47_stock_folding": (1, {IRON: 4}), "zk47_grip": (1, {IRON: 1, PLANKS: 1}), "zk47_magazine": (1, {IRON: 2}), "zk47_brake": (1, {IRON: 1}),
    "m9c_frame": (1, {IRON: 2, POLY: 2, REDSTONE: 1}), "m9c_slide": (1, {IRON: 4}), "m9c_barrel": (1, {IRON: 2}), "m9c_magazine": (1, {IRON: 1}),
    "suppressor": (1, {IRON: 5, "#minecraft:wool": 1}), "holo_sight": (1, {IRON: 2, GLASS: 1, REDSTONE: 2, "minecraft:gold_ingot": 1}), "scope": (1, {IRON: 4, GLASS: 3, "minecraft:amethyst_shard": 2}), "micro_dot": (1, {IRON: 1, GLASS: 1, REDSTONE: 1}),
    "rear_sight": (1, {IRON: 1}), "front_sight": (1, {IRON: 1}), **{name: (1, {IRON: 2, REDSTONE: 3, "minecraft:amethyst_shard": 1, f"minecraft:{color}_dye": 1}) for color, (name, _) in LASERS.items()}, "foregrip": (1, {IRON: 1, POLY: 1}), "weapon_light": (1, {IRON: 2, REDSTONE: 1, "minecraft:glowstone_dust": 2}),
    "pistol_light": (1, {IRON: 1, REDSTONE: 1, "minecraft:glowstone_dust": 1}), "rail_section_short": (1, {IRON: 1}), "rail_section_long": (1, {IRON: 2}),
    "round_12_buck": (8, {"minecraft:paper": 2, COPPER: 1, POWDER: 2, NUGGET: 6}), "round_12_slug": (8, {"minecraft:paper": 2, COPPER: 1, POWDER: 2, IRON: 1}), "round_762x51_fmj": (12, {COPPER: 3, POWDER: 3, NUGGET: 4}),
    "round_762x51_ap": (12, {COPPER: 3, POWDER: 4, IRON: 1, LEAD: 1}), "round_357_fmj": (12, {COPPER: 2, POWDER: 2, NUGGET: 3}), "round_357_jhp": (12, {COPPER: 3, POWDER: 2, NUGGET: 1}),
    "g12_receiver": (1, {IRON: 6, REDSTONE: 1}), "g12_barrel_short": (1, {IRON: 5}), "g12_barrel_long": (1, {IRON: 7}), "g12_tube_standard": (1, {IRON: 2}), "g12_tube_extended": (1, {IRON: 3}), "g12_pump_poly": (1, {IRON: 1, POLY: 1}),
    "g12_pump_wood": (1, {IRON: 1, PLANKS: 2}), "g12_pump_rail": (1, {IRON: 3}), "g12_stock_poly": (1, {IRON: 1, POLY: 3}), "g12_stock_wood": (1, {IRON: 1, PLANKS: 4}), "g12_stock_adapter": (1, {IRON: 2}), "g12_top_rail": (1, {IRON: 1}),
    "g12_shell_carrier": (1, {IRON: 1, "minecraft:leather": 1}), "choke_breacher": (1, {IRON: 2}), "suppressor_shotgun": (1, {IRON: 6, "#minecraft:wool": 2}),
    "m9k_receiver": (1, {IRON: 6, REDSTONE: 1}), "m9k_barrel_short": (1, {IRON: 3}), "m9k_barrel_long": (1, {IRON: 4}), "m9k_barrel_silent": (1, {IRON: 7, "#minecraft:wool": 1}), "m9k_handguard_poly": (1, {IRON: 1, POLY: 2}),
    "m9k_handguard_slotted": (1, {IRON: 2}), "m9k_handguard_quad": (1, {IRON: 3}), "m9k_stock_folding": (1, {IRON: 3}), "m9k_stock_pdw": (1, {IRON: 2, POLY: 1}), "m9k_stock_adapter": (1, {IRON: 1}), "m9k_magazine": (1, {IRON: 2}), "m9k_magazine_short": (1, {IRON: 1}),
    "ap30_action": (1, {IRON: 7, REDSTONE: 1}), "ap30_bolt": (1, {IRON: 3}), "ap30_barrel_short": (1, {IRON: 7}), "ap30_barrel_long": (1, {IRON: 9}), "ap30_chassis": (1, {IRON: 6, POLY: 2}), "ap30_chassis_walnut": (1, {IRON: 2, PLANKS: 6}),
    "ap30_stock": (1, {IRON: 3, POLY: 2}), "ap30_stock_adapter": (1, {IRON: 1}), "ap30_magazine": (1, {IRON: 2}), "ap30_magazine_short": (1, {IRON: 1}),
    "iw10_lower": (1, {IRON: 7, REDSTONE: 1}), "iw10_upper": (1, {IRON: 6}), "iw10_barrel_short": (1, {IRON: 6}), "iw10_barrel_long": (1, {IRON: 8}), "iw10_handguard_slotted": (1, {IRON: 4}), "iw10_handguard_quad": (1, {IRON: 5}),
    "iw10_magazine": (1, {IRON: 2, POLY: 1}), "iw10_magazine_short": (1, {IRON: 1, POLY: 1}),
    "iw60_receiver": (1, {IRON: 12, REDSTONE: 2}), "iw60_cover": (1, {IRON: 3}), "iw60_cover_rail": (1, {IRON: 4}), "iw60_barrel_short": (1, {IRON: 8}), "iw60_barrel_long": (1, {IRON: 10}), "iw60_handguard_poly": (1, {IRON: 2, POLY: 2}),
    "iw60_handguard_rail": (1, {IRON: 4}), "iw60_box": (1, {IRON: 3, "minecraft:leather": 1}), "iw60_box_large": (1, {IRON: 5, "minecraft:leather": 2}),
    "r6_frame": (1, {IRON: 4, REDSTONE: 1}), "r6_cylinder": (1, {IRON: 3}), "r6_cylinder_heavy": (1, {IRON: 4}), "r6_barrel_short": (1, {IRON: 1}), "r6_barrel_medium": (1, {IRON: 2}), "r6_barrel_long": (1, {IRON: 3}),
    "r6_grip_wood": (1, {IRON: 1, PLANKS: 1}), "r6_grip_rubber": (1, {IRON: 1, POLY: 1}),
    "flash_hider": (1, {IRON: 1}), "compensator": (1, {IRON: 2}), "suppressor_compact": (1, {IRON: 3, "#minecraft:wool": 1}), "bipod": (1, {IRON: 3}), "angled_grip": (1, {IRON: 1, POLY: 1}), "stubby_grip": (1, {IRON: 1, POLY: 1}),
    "tube_dot": (1, {IRON: 2, GLASS: 1, REDSTONE: 1}), "prism_scope": (1, {IRON: 3, GLASS: 2, "minecraft:amethyst_shard": 1}), "long_scope": (1, {IRON: 5, GLASS: 4, "minecraft:amethyst_shard": 3}), "magnifier": (1, {IRON: 2, GLASS: 2, "minecraft:amethyst_shard": 1}),
    **{f"pistol_{name}": (1, {IRON: 1, REDSTONE: 2, "minecraft:amethyst_shard": 1, f"minecraft:{color}_dye": 1}) for color, (name, _) in LASERS.items()}, "pistol_combo": (1, {IRON: 1, REDSTONE: 2, "minecraft:glowstone_dust": 1, "minecraft:amethyst_shard": 1}),
    "iw4_magazine_short": (1, {IRON: 1, POLY: 1}), "iw4_drum": (1, {IRON: 4, POLY: 1}), "zk47_drum": (1, {IRON: 5}), "m9c_magazine_long": (1, {IRON: 2}), "iw4_barrel_rifle": (1, {IRON: 8}), "iw4_handguard_long": (1, {IRON: 4}),
    "iw4_stock_skeleton": (1, {IRON: 2, POLY: 1}), "iw4_stock_precision": (1, {IRON: 3, POLY: 3})}

# (weight, least, most) in a chest that has something from this mod in it
LOOT_AMMO = {"round_556_fmj": (20, 10, 40), "round_556_ap": (5, 6, 18), "round_556_subsonic": (6, 8, 24), "round_556_tracer": (6, 8, 24), "round_762_fmj": (20, 10, 40), "round_9_fmj": (22, 12, 48), "round_9_jhp": (8, 8, 24),
             "iw4_magazine": (8, 1, 2), "zk47_magazine": (8, 1, 2), "m9c_magazine": (8, 1, 2),
             "round_12_buck": (18, 6, 20), "round_12_slug": (8, 4, 12), "round_762x51_fmj": (14, 6, 24), "round_762x51_ap": (4, 4, 12), "round_357_fmj": (14, 6, 24), "round_357_jhp": (6, 4, 16),
             "m9k_magazine": (6, 1, 2), "ap30_magazine_short": (4, 1, 1), "iw10_magazine": (4, 1, 1), "iw60_box": (2, 1, 1), "iw4_drum": (1, 1, 1), "zk47_drum": (1, 1, 1), "m9c_magazine_long": (2, 1, 1), "cleaning_kit": (6, 1, 1), "ammo_box": (4, 1, 1)}
LOOT_CHESTS = {"simple_dungeon": .3, "abandoned_mineshaft": .25, "pillager_outpost": .6, "village/village_weaponsmith": .5, "stronghold_corridor": .4, "desert_pyramid": .25, "jungle_temple": .25, "shipwreck_supply": .25,
               "underwater_ruin_big": .2, "woodland_mansion": .4, "bastion_other": .35, "bastion_treasure": .5, "nether_bridge": .3, "end_city_treasure": .5, "ancient_city": .35}


def loot(saved, samples):
    """The table for one chest that has something in it: ammunition, a loose part, and now and then a used gun."""
    def entry(name, weight, *more):
        return {"type": "minecraft:item", "name": f"oa:{name}", "weight": weight, **({"modifier": more[0]} if more else {})}
    parts = [n for n in STATS if n not in MAGAZINES or "loose" in TAGS.get(n, ())]
    plain = ("iw4_irons", "zk47", "m9c", "g12_field", "m9k", "ap30_hunter", "r6")
    rare = ("scope", "holo_sight", "suppressor", "long_scope", "prism_scope", "suppressor_compact", "suppressor_shotgun", "iw60_receiver")
    guns = [entry(t[0], 3 if k in plain else 1, {"type": "minecraft:set_components", "components": {
        "oa:parts": saved(t)["parts"], "oa:state": {"wear": .35 if k in plain else .2}}}) for k, t in samples.items()]
    count = lambda lo, hi: {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}
    return {"type": "minecraft:chest", "pools": [
        {"rolls": {"type": "minecraft:uniform", "min": 1, "max": 2}, "entries": [entry(n, w, count(lo, hi)) if hi > 1 else entry(n, w) for n, (w, lo, hi) in LOOT_AMMO.items()]},
        {"rolls": 1, "condition": {"type": "minecraft:random_chance", "chance": .5}, "entries": [entry(n, 1 if n.startswith("laser") or n in PISTOL_LASERS else 2 if n in rare else 4) for n in parts]},
        {"rolls": 1, "condition": {"type": "minecraft:random_chance", "chance": .07}, "entries": guns}], "random_sequence": "oa:chests/armory"}
