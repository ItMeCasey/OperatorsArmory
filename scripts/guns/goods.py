"""What is neither a gun part nor a round: the ammo box, the cleaning kit and the guide book. Their models, every recipe and the chest loot."""
import rounds
from parts import LASERS, PARTS, b, part, s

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
    **rounds.RECIPES, "ammo_box": (1, {"minecraft:paper": 6, "minecraft:string": 1}), "cleaning_kit": (1, {"#minecraft:wool": 1, STICK: 2, IRON: 1, COPPER: 1}),
    "iw4_lower": (1, {IRON: 6, REDSTONE: 1}), "iw4_upper": (1, {IRON: 5}), "iw4_handle": (1, {IRON: 1}), "iw4_barrel_short": (1, {IRON: 5}), "iw4_barrel_long": (1, {IRON: 7}), "iw4_gas_block": (1, {IRON: 1}),
    "iw4_handguard_slotted": (1, {IRON: 3}), "iw4_handguard_quad": (1, {IRON: 4}), "iw4_tube": (1, {IRON: 2}), "iw4_stock_adjustable": (1, {IRON: 1, POLY: 2}), "iw4_stock_fixed": (1, {IRON: 2, POLY: 3}),
    "iw4_grip": (1, {IRON: 1, POLY: 1}), "iw4_magazine": (1, {IRON: 1, POLY: 1}), "iw4_brake": (1, {IRON: 2}),
    "zk47_receiver": (1, {IRON: 9, REDSTONE: 1}), "zk47_barrel": (1, {IRON: 7}), "zk47_gas_tube": (1, {IRON: 1, PLANKS: 1}), "zk47_handguard_wood": (1, {IRON: 1, PLANKS: 3}), "zk47_handguard_rail": (1, {IRON: 4}),
    "zk47_cover": (1, {IRON: 2}), "zk47_cover_rail": (1, {IRON: 3}), "zk47_stock_wood": (1, {IRON: 1, PLANKS: 4}), "zk47_stock_folding": (1, {IRON: 4}), "zk47_grip": (1, {IRON: 1, PLANKS: 1}), "zk47_magazine": (1, {IRON: 2}), "zk47_brake": (1, {IRON: 1}),
    "m9c_frame": (1, {IRON: 2, POLY: 2, REDSTONE: 1}), "m9c_slide": (1, {IRON: 4}), "m9c_barrel": (1, {IRON: 2}), "m9c_magazine": (1, {IRON: 1}),
    "suppressor": (1, {IRON: 5, "#minecraft:wool": 1}), "holo_sight": (1, {IRON: 2, GLASS: 1, REDSTONE: 2, "minecraft:gold_ingot": 1}), "scope": (1, {IRON: 4, GLASS: 3, "minecraft:amethyst_shard": 2}), "micro_dot": (1, {IRON: 1, GLASS: 1, REDSTONE: 1}),
    "rear_sight": (1, {IRON: 1}), "front_sight": (1, {IRON: 1}), **{name: (1, {IRON: 2, REDSTONE: 3, "minecraft:amethyst_shard": 1, f"minecraft:{color}_dye": 1}) for color, (name, _) in LASERS.items()}, "foregrip": (1, {IRON: 1, POLY: 1}), "weapon_light": (1, {IRON: 2, REDSTONE: 1, "minecraft:glowstone_dust": 2}),
    "pistol_light": (1, {IRON: 1, REDSTONE: 1, "minecraft:glowstone_dust": 1}), "rail_section_short": (1, {IRON: 1}), "rail_section_long": (1, {IRON: 2})}

# (weight, least, most) in a chest that has something from this mod in it
LOOT_AMMO = {**rounds.LOOT, "iw4_magazine": (8, 1, 2), "zk47_magazine": (8, 1, 2), "m9c_magazine": (8, 1, 2), "cleaning_kit": (6, 1, 1), "ammo_box": (4, 1, 1)}
LOOT_CHESTS = {"simple_dungeon": .3, "abandoned_mineshaft": .25, "pillager_outpost": .6, "village/village_weaponsmith": .5, "stronghold_corridor": .4, "desert_pyramid": .25, "jungle_temple": .25, "shipwreck_supply": .25,
               "underwater_ruin_big": .2, "woodland_mansion": .4, "bastion_other": .35, "bastion_treasure": .5, "nether_bridge": .3, "end_city_treasure": .5, "ancient_city": .35}


def loot(saved, samples):
    """The table for one chest that has something in it: ammunition, a loose part, and now and then a used gun."""
    def entry(name, weight, *more):
        return {"type": "minecraft:item", "name": f"oa:{name}", "weight": weight, **({"modifier": more[0]} if more else {})}
    parts = [n for n in PARTS if PARTS[n]["slot"] != "item" and "magazine" not in n]
    guns = [entry(t[0], 3 if k in ("iw4_irons", "zk47", "m9c") else 1, {"type": "minecraft:set_components", "components": {
        "oa:parts": saved(t)["parts"], "oa:state": {"wear": .35 if k in ("iw4_irons", "zk47", "m9c") else .2}}}) for k, t in samples.items()]
    count = lambda lo, hi: {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}
    return {"type": "minecraft:chest", "pools": [
        {"rolls": {"type": "minecraft:uniform", "min": 1, "max": 2}, "entries": [entry(n, w, count(lo, hi)) if hi > 1 else entry(n, w) for n, (w, lo, hi) in LOOT_AMMO.items()]},
        {"rolls": 1, "condition": {"type": "minecraft:random_chance", "chance": .5}, "entries": [entry(n, 1 if n.startswith("laser") else 2 if n in ("scope", "holo_sight", "suppressor") else 4) for n in parts]},
        {"rolls": 1, "condition": {"type": "minecraft:random_chance", "chance": .07}, "entries": guns}], "random_sequence": "oa:chests/armory"}
