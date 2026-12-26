"""What is neither a gun part nor a round: the ammo box, the cleaning kit and the guide book. Their models, every recipe and the chest loot."""
import grenades
import melee
import rounds
from parts import LASERS, PARTS, b, part, s
from armor import GUARDS  # noqa: F401  its parts have to be there first
import carry  # noqa: F401  and these
from stats import MAGAZINES, PISTOL_LASERS, STATS, TAGS

part("ammo_box", "Ammo Box", "item", [
    b(2.6, 0, 3.6, -3.6, 3.6, "tan"), b(2.7, 3.2, 3.8, -3.7, 3.7, "tan"), b(.5, 3.7, 3.86, -3.7, 3.7, "tan2"), *s(2.6, .06, .5, .8, -2.6, -.6, "tan2"), *s(2.6, .06, 1.1, 1.4, -2.6, -1.2, "tan2"),
    *s(2.6, .06, 2.1, 2.8, .4, 2.6, "tan2"), *s(2.6, .06, 1.4, 1.7, 1.0, 2.6, "tan2"), b(1.6, 1.2, 2.4, 3.55, 3.68, "tan2"), b(1.6, 1.2, 2.4, -3.68, -3.55, "tan2")])
part("cleaning_kit", "Cleaning Kit", "item", [
    b(2.4, 0, 1.7, -3.8, 3.8, "olive"), b(2.5, 1.6, 2.5, -3.9, 3.9, "olive2"), *s(2.4, .16, 1.2, 1.9, -2.6, -1.9, "steel"), *s(2.4, .16, 1.2, 1.9, 1.9, 2.6, "steel"), b(.25, 2.4, 3.0, -1.4, -1.1, "frame2"), b(.25, 2.4, 3.0, 1.1, 1.4, "frame2"),
    b(.25, 2.9, 3.2, -1.4, 1.4, "frame2"), *s(2.4, .06, .4, .8, -.9, .9, "lamp2"), *s(2.4, .06, .1, 1.1, -.2, .2, "lamp2")])
part("armor_repair_kit", "Armor Repair Kit", "item", [
    b(2.6, 0, 2.0, -3.6, 3.6, "canvas"), b(2.7, 1.8, 2.4, -3.7, 3.7, "canvas2"), b(.5, 2.3, 2.6, -3.75, 3.75, "canvas3"), *s(2.6, .2, .5, 1.6, -2.8, -.6, "canvas2"), *s(2.6, .2, .5, 1.6, .6, 2.8, "canvas2"), *s(2.6, .26, 1.4, 1.75, -2.9, -.5, "canvas3"), *s(2.6, .26, 1.4, 1.75, .5, 2.9, "canvas3"),
    b(1.5, 2.3, 2.75, -1.9, -.7, "poly"), b(1.3, 2.7, 2.85, -1.7, -.9, "poly2"), b(.55, 2.3, 3.3, .9, 2.0, "steel"), b(.2, 2.3, 3.1, .3, .6, "red2"), b(.8, .7, 1.4, 3.5, 3.75, "steel"), b(.8, .7, 1.4, -3.75, -3.5, "steel")])
part("guide_book", "Operator's Armory Guide", "item", [
    b(.55, 0, 6.4, -2.4, 2.4, "gun2", x=0), b(.42, .2, 6.2, -2.5, 2.2, "paper"), b(.62, -.05, 6.45, 1.9, 2.5, "gun"), *s(.55, .06, 4.2, 4.9, -1.7, 1.3, "brass"), *s(.55, .06, 1.6, 1.9, -1.3, .9, "brass"), *s(.55, .06, 1.6, 3.6, -.35, -.05, "brass"),
    *s(.55, .06, 2.4, 2.7, -1.3, .9, "brass"), *s(.55, .07, 0, .7, -2.4, -1.7, "steel"), *s(.55, .07, 5.7, 6.4, -2.4, -1.7, "steel")])

IRON, NUGGET, COPPER, POWDER, PLANKS, STICK = "minecraft:iron_ingot", "minecraft:iron_nugget", "minecraft:copper_ingot", "minecraft:gunpowder", "#minecraft:planks", "minecraft:stick"
POLY, GLASS, REDSTONE = "minecraft:black_dye", "minecraft:glass_pane", "minecraft:redstone"
LEATHER, WOOL, STRING = "minecraft:leather", "#minecraft:wool", "minecraft:string"
# made at the workbench: how many, and what they cost
RECIPES = {
    **rounds.RECIPES, **grenades.RECIPES, **melee.RECIPES, "ammo_box": (1, {"minecraft:paper": 6, "minecraft:string": 1}), "cleaning_kit": (1, {"#minecraft:wool": 1, STICK: 2, IRON: 1, COPPER: 1}),
    "plate_carrier": (1, {LEATHER: 4, WOOL: 2, STRING: 4, IRON: 1}), "ballistic_helmet": (1, {LEATHER: 2, IRON: 4, STRING: 4, POLY: 1}), "plate_steel": (1, {IRON: 9}), "plate_poly": (1, {"minecraft:slime_ball": 3, STRING: 8, WOOL: 1}),
    "plate_ceramic": (1, {"minecraft:brick": 8, IRON: 3, WOOL: 1}), "plate_ceramic_heavy": (1, {"minecraft:brick": 12, "minecraft:diamond": 1, IRON: 4, WOOL: 1}),
    "soft_vest": (1, {LEATHER: 3, WOOL: 3, STRING: 6}), "assault_vest": (1, {LEATHER: 8, WOOL: 4, STRING: 8, IRON: 2}), "bump_helmet": (1, {POLY: 2, IRON: 1, LEATHER: 1}), "heavy_helmet": (1, {IRON: 9, LEATHER: 2, STRING: 2}),
    "combat_trousers": (1, {WOOL: 4, LEATHER: 2, STRING: 2}), "combat_boots": (1, {LEATHER: 4, POLY: 1, STRING: 1}), "side_plates_steel": (1, {IRON: 5}), "side_plates_ceramic": (1, {"minecraft:brick": 5, IRON: 2}),
    "neck_guard": (1, {LEATHER: 1, WOOL: 1, STRING: 3}), "shoulder_pads": (1, {LEATHER: 2, WOOL: 2, STRING: 4}), "groin_guard": (1, {LEATHER: 1, WOOL: 1, STRING: 3}), "magazine_pouch": (1, {LEATHER: 1, STRING: 1}), "shell_pouch": (1, {LEATHER: 1, STRING: 2}),
    "ear_plugs": (2, {"minecraft:sponge": 1}), "headset_top": (1, {IRON: 3, LEATHER: 2, REDSTONE: 4, "minecraft:amethyst_shard": 2}),
    "envg_goggles": (1, {IRON: 6, GLASS: 3, REDSTONE: 5, "minecraft:blaze_powder": 2, "minecraft:diamond": 2}),
    "grenade_pouch": (1, {LEATHER: 2, IRON: 1}), "night_vision": (1, {IRON: 3, GLASS: 2, REDSTONE: 3, "minecraft:ender_eye": 1}), "headlamp": (1, {IRON: 1, REDSTONE: 1, "minecraft:glowstone_dust": 2}), "ear_protection": (1, {IRON: 1, WOOL: 1, POLY: 1}),
    "visor": (1, {GLASS: 3, POLY: 1}), "face_shield": (1, {GLASS: 6, IRON: 3}), "neck_flap": (1, {LEATHER: 1, STRING: 2}), "thigh_guards": (1, {IRON: 2, POLY: 2, LEATHER: 1}), "knee_guards": (1, {IRON: 2, POLY: 1, LEATHER: 1}),
    "combat_shirt": (1, {WOOL: 3, STRING: 2}), "field_jacket": (1, {WOOL: 4, LEATHER: 1, STRING: 2}), "tactical_gloves": (1, {LEATHER: 2, STRING: 1}), "field_cap": (1, {WOOL: 1, STRING: 1}), "boonie_hat": (1, {WOOL: 2, STRING: 1}), "beanie": (1, {WOOL: 1, STRING: 2}),
    "laser_ir": (1, {IRON: 2, REDSTONE: 3, "minecraft:amethyst_shard": 2}), "pistol_laser_ir": (1, {IRON: 2, REDSTONE: 2, "minecraft:amethyst_shard": 2}), "weapon_light_ir": (1, {IRON: 2, REDSTONE: 2, "minecraft:glowstone_dust": 2}),
    "thermal_scope": (1, {IRON: 6, GLASS: 2, REDSTONE: 4, "minecraft:blaze_powder": 3, "minecraft:diamond": 2}), "thermal_clip": (1, {IRON: 4, GLASS: 1, REDSTONE: 3, "minecraft:blaze_powder": 2, "minecraft:diamond": 1}),
    "head_strap": (1, {LEATHER: 1, STRING: 2, IRON: 1}), "nvg_monocular": (1, {IRON: 2, GLASS: 1, REDSTONE: 1, "minecraft:spider_eye": 1}), "nvg_quad": (1, {IRON: 7, GLASS: 4, REDSTONE: 4, "minecraft:golden_carrot": 2, "minecraft:diamond": 2}),
    "thermal_goggle": (1, {IRON: 5, GLASS: 1, REDSTONE: 4, "minecraft:blaze_powder": 3, "minecraft:diamond": 2}), "fused_goggles": (1, {IRON: 8, GLASS: 4, REDSTONE: 6, "minecraft:blaze_powder": 4, "minecraft:diamond": 4, "minecraft:netherite_scrap": 1}),
    "night_clip": (1, {IRON: 4, GLASS: 2, REDSTONE: 2, "minecraft:golden_carrot": 1, "minecraft:diamond": 1}), "flare_gun": (1, {IRON: 4, POLY: 1}), "rangefinder": (1, {IRON: 3, GLASS: 2, REDSTONE: 3, "minecraft:amethyst_shard": 2}),
    "ir_strobe": (1, {IRON: 1, REDSTONE: 2, "minecraft:amethyst_shard": 1}), "ir_patch": (2, {"minecraft:leather": 1, "minecraft:glowstone_dust": 1}), "thermal_poncho": (1, {LEATHER: 4, WOOL: 4, IRON: 3, "minecraft:copper_ingot": 4}),
    "dh7_lower": (1, {IRON: 9, REDSTONE: 2}), "lm9_receiver": (1, {IRON: 8, POLY: 4, REDSTONE: 1}), "longmen_carrier": (1, {LEATHER: 4, WOOL: 4, IRON: 3}), "longmen_helmet": (1, {IRON: 7, POLY: 3}), "radio_pack": (1, {LEATHER: 2, WOOL: 2, STRING: 2}),
    "sr338_action": (1, {IRON: 16, REDSTONE: 2, "minecraft:diamond": 1}), "sr338_chassis": (1, {IRON: 8, POLY: 4}), "sr338_magazine": (1, {IRON: 3}), "ap50_action": (1, {IRON: 24, REDSTONE: 3, "minecraft:diamond": 3}), "ap50_chassis": (1, {IRON: 12, POLY: 4}), "ap50_magazine": (1, {IRON: 5}),
    "vs9_receiver": (1, {IRON: 9, REDSTONE: 2, "minecraft:diamond": 1}), "vs9_barrel": (1, {IRON: 7, WOOL: 2}), "vs9_magazine": (1, {IRON: 1, POLY: 1}), "iw7_lower": (1, {IRON: 12, REDSTONE: 2, "minecraft:diamond": 1}),
    "k46_receiver": (1, {IRON: 6, POLY: 4, REDSTONE: 2, "minecraft:diamond": 1}), "k46_magazine": (1, {IRON: 2, POLY: 1}), "m45_frame": (1, {IRON: 5, POLY: 2}), "m45_magazine": (1, {IRON: 2}),
    "hmg12_receiver": (1, {IRON: 32, REDSTONE: 4, "minecraft:diamond": 2}), "hmg12_box": (1, {IRON: 6}),
    "plate_level5_light": (1, {IRON: 6, "minecraft:diamond": 2, "minecraft:netherite_scrap": 1}), "side_plates_level5": (1, {IRON: 4, "minecraft:diamond": 2}), "assault_helmet": (1, {IRON: 9, POLY: 4, "minecraft:diamond": 2}),
    "juggernaut_vest": (1, {IRON: 32, LEATHER: 8, "minecraft:diamond": 4, "minecraft:netherite_scrap": 2}), "juggernaut_trousers": (1, {IRON: 20, LEATHER: 6, "minecraft:diamond": 2}), "smuggler_rig": (1, {LEATHER: 8, WOOL: 4, STRING: 6, IRON: 2}),
    "gas_mask": (1, {POLY: 3, GLASS: 1, IRON: 1}), "flak_vest": (1, {LEATHER: 4, IRON: 2, STRING: 3}), "steel_helmet": (1, {IRON: 5, LEATHER: 1}), "bastion_helmet": (1, {IRON: 16, LEATHER: 2, STRING: 2}), "ballistic_mask": (1, {IRON: 4, LEATHER: 1}),
    "gunner_rig": (1, {LEATHER: 6, WOOL: 3, STRING: 6, IRON: 1}), "marksman_rig": (1, {LEATHER: 4, WOOL: 2, STRING: 5}), "scout_armored_rig": (1, {LEATHER: 4, WOOL: 2, STRING: 4, IRON: 1}), "siege_armored_rig": (1, {LEATHER: 12, WOOL: 8, STRING: 12, IRON: 8}),
    "balaclava": (1, {WOOL: 1, STRING: 3}), "shemagh": (1, {WOOL: 2}), "ballistic_glasses": (1, {GLASS: 1, POLY: 1}), "ballistic_goggles": (1, {GLASS: 1, POLY: 1, STRING: 1}),
    "light_rig": (1, {LEATHER: 2, WOOL: 1, STRING: 3}), "assault_rig": (1, {LEATHER: 4, WOOL: 2, STRING: 5, IRON: 1}), "shell_rig": (1, {LEATHER: 3, WOOL: 1, STRING: 5}),
    "patrol_armored_rig": (1, {LEATHER: 6, WOOL: 3, STRING: 6, IRON: 1}), "breacher_armored_rig": (1, {LEATHER: 10, WOOL: 6, STRING: 10, IRON: 3}),
    "sling_bag": (1, {LEATHER: 2, WOOL: 2, STRING: 2}), "day_pack": (1, {LEATHER: 4, WOOL: 4, STRING: 4, IRON: 1}), "assault_pack": (1, {LEATHER: 7, WOOL: 6, STRING: 6, IRON: 2}), "field_rucksack": (1, {LEATHER: 12, WOOL: 8, STRING: 8, IRON: 4}), "expedition_pack": (1, {LEATHER: 16, WOOL: 12, STRING: 12, IRON: 6}),
    "secure_pouch": (1, {IRON: 6, REDSTONE: 2, "minecraft:ender_pearl": 1, "minecraft:diamond": 1}), "secure_case": (1, {IRON: 12, REDSTONE: 4, "minecraft:ender_eye": 1, "minecraft:diamond": 2}),
    "secure_container": (1, {IRON: 18, REDSTONE: 6, "minecraft:ender_eye": 2, "minecraft:diamond": 4, "minecraft:netherite_scrap": 1}),
    "armor_repair_kit": (1, {LEATHER: 1, STRING: 4, IRON: 2, "minecraft:brick": 2}),
    "sg8_receiver": (1, {IRON: 8, REDSTONE: 1}), "sg8_handguard_poly": (1, {IRON: 1, POLY: 2}), "sg8_handguard_rail": (1, {IRON: 3}), "sg8_magazine": (1, {IRON: 2}), "sg8_drum": (1, {IRON: 5, POLY: 1}),
    "k9_receiver": (1, {IRON: 4, POLY: 2, REDSTONE: 1}), "k9_barrel_short": (1, {IRON: 2}), "k9_barrel_long": (1, {IRON: 4}),
    "mg51_receiver": (1, {IRON: 14, REDSTONE: 2}), "mg51_barrel_short": (1, {IRON: 9}), "mg51_barrel_long": (1, {IRON: 12}), "mg51_box": (1, {IRON: 3}), "mg51_box_large": (1, {IRON: 6}),
    "linear_comp": (1, {IRON: 3}), "reflex_sight": (1, {IRON: 1, GLASS: 1, REDSTONE: 2}), "hand_stop": (1, {IRON: 1, POLY: 1}), "lm92_magazine_long": (1, {IRON: 2}), "zk47_magazine_long": (1, {IRON: 3}),
    "iw4_lower": (1, {IRON: 6, REDSTONE: 1}), "iw4_upper": (1, {IRON: 5}), "iw4_handle": (1, {IRON: 1}), "iw4_barrel_short": (1, {IRON: 5}), "iw4_barrel_long": (1, {IRON: 7}), "iw4_gas_block": (1, {IRON: 1}),
    "iw4_handguard_slotted": (1, {IRON: 3}), "iw4_handguard_quad": (1, {IRON: 4}), "iw4_tube": (1, {IRON: 2}), "iw4_stock_adjustable": (1, {IRON: 1, POLY: 2}), "iw4_stock_fixed": (1, {IRON: 2, POLY: 3}),
    "iw4_grip": (1, {IRON: 1, POLY: 1}), "iw4_magazine": (1, {IRON: 1, POLY: 1}), "iw4_brake": (1, {IRON: 2}),
    "zk47_receiver": (1, {IRON: 9, REDSTONE: 1}), "zk47_barrel": (1, {IRON: 7}), "zk47_gas_tube": (1, {IRON: 1, PLANKS: 1}), "zk47_handguard_wood": (1, {IRON: 1, PLANKS: 3}), "zk47_handguard_rail": (1, {IRON: 4}),
    "zk47_cover": (1, {IRON: 2}), "zk47_cover_rail": (1, {IRON: 3}), "zk47_stock_wood": (1, {IRON: 1, PLANKS: 4}), "zk47_stock_folding": (1, {IRON: 4}), "zk47_grip": (1, {IRON: 1, PLANKS: 1}), "zk47_magazine": (1, {IRON: 2}), "zk47_brake": (1, {IRON: 1}),
    "m9c_frame": (1, {IRON: 2, POLY: 2, REDSTONE: 1}), "m9c_slide": (1, {IRON: 4}), "m9c_barrel": (1, {IRON: 2}), "m9c_magazine": (1, {IRON: 1}),
    "suppressor": (1, {IRON: 5, "#minecraft:wool": 1}), "holo_sight": (1, {IRON: 2, GLASS: 1, REDSTONE: 2, "minecraft:gold_ingot": 1}), "scope": (1, {IRON: 4, GLASS: 3, "minecraft:amethyst_shard": 2}), "micro_dot": (1, {IRON: 1, GLASS: 1, REDSTONE: 1}),
    "rear_sight": (1, {IRON: 1}), "front_sight": (1, {IRON: 1}), **{name: (1, {IRON: 2, REDSTONE: 3, "minecraft:amethyst_shard": 1, f"minecraft:{color}_dye": 1}) for color, (name, _) in LASERS.items()}, "foregrip": (1, {IRON: 1, POLY: 1}), "weapon_light": (1, {IRON: 2, REDSTONE: 1, "minecraft:glowstone_dust": 2}),
    "pistol_light": (1, {IRON: 1, REDSTONE: 1, "minecraft:glowstone_dust": 1}), "rail_section_short": (1, {IRON: 1}), "rail_section_long": (1, {IRON: 2}),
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
    "lm95_receiver": (1, {IRON: 6, POLY: 4, REDSTONE: 1}), "lm95_barrel_short": (1, {IRON: 5}), "lm95_barrel_standard": (1, {IRON: 7}), "lm95_barrel_long": (1, {IRON: 9}), "lm95_handguard_poly": (1, {IRON: 1, POLY: 2}), "lm95_handguard_rail": (1, {IRON: 4}),
    "lm95_carry_handle": (1, {IRON: 2}), "lm95_rail_handle": (1, {IRON: 3}), "lm95_magazine": (1, {IRON: 1, POLY: 1}), "lm95_drum": (1, {IRON: 5}),
    "dh2_receiver": (1, {IRON: 8, REDSTONE: 1}), "dh2_rear_sight": (1, {IRON: 1}), "dh2_top_rail": (1, {IRON: 2}), "dh2_barrel_short": (1, {IRON: 5}), "dh2_barrel_standard": (1, {IRON: 7}), "dh2_handguard_poly": (1, {IRON: 1, POLY: 2}),
    "dh2_handguard_rail": (1, {IRON: 4}), "dh2_stock_folding": (1, {IRON: 2, POLY: 2}), "dh2_stock_adapter": (1, {IRON: 1}),
    "lm92_frame": (1, {IRON: 2, POLY: 2, REDSTONE: 1}), "lm92_slide": (1, {IRON: 4}), "lm92_barrel": (1, {IRON: 2}), "lm92_magazine": (1, {IRON: 1}),
    "flash_hider": (1, {IRON: 1}), "compensator": (1, {IRON: 2}), "suppressor_compact": (1, {IRON: 3, "#minecraft:wool": 1}), "bipod": (1, {IRON: 3}), "angled_grip": (1, {IRON: 1, POLY: 1}), "stubby_grip": (1, {IRON: 1, POLY: 1}),
    "tube_dot": (1, {IRON: 2, GLASS: 1, REDSTONE: 1}), "prism_scope": (1, {IRON: 3, GLASS: 2, "minecraft:amethyst_shard": 1}), "long_scope": (1, {IRON: 5, GLASS: 4, "minecraft:amethyst_shard": 3}), "magnifier": (1, {IRON: 2, GLASS: 2, "minecraft:amethyst_shard": 1}),
    **{f"pistol_{name}": (1, {IRON: 1, REDSTONE: 2, "minecraft:amethyst_shard": 1, f"minecraft:{color}_dye": 1}) for color, (name, _) in LASERS.items()}, "pistol_combo": (1, {IRON: 1, REDSTONE: 2, "minecraft:glowstone_dust": 1, "minecraft:amethyst_shard": 1}),
    "iw4_magazine_short": (1, {IRON: 1, POLY: 1}), "iw4_drum": (1, {IRON: 4, POLY: 1}), "zk47_drum": (1, {IRON: 5}), "m9c_magazine_long": (1, {IRON: 2}), "iw4_barrel_rifle": (1, {IRON: 8}), "iw4_handguard_long": (1, {IRON: 4}),
    "iw4_stock_skeleton": (1, {IRON: 2, POLY: 1}), "iw4_stock_precision": (1, {IRON: 3, POLY: 3})}

# (weight, least, most) in a chest that has something from this mod in it
LOOT_AMMO = {**rounds.LOOT, **grenades.LOOT, **melee.LOOT, "iw4_magazine": (8, 1, 2), "zk47_magazine": (8, 1, 2), "m9c_magazine": (8, 1, 2),
             "m9k_magazine": (6, 1, 2), "lm95_magazine": (6, 1, 2), "lm92_magazine": (6, 1, 2), "sg8_magazine": (5, 1, 2), "sg8_drum": (1, 1, 1), "mg51_box": (2, 1, 1), "mg51_box_large": (1, 1, 1), "lm92_magazine_long": (2, 1, 1), "zk47_magazine_long": (2, 1, 1), "ap30_magazine_short": (4, 1, 1), "iw10_magazine": (4, 1, 1), "iw60_box": (2, 1, 1), "iw4_drum": (1, 1, 1), "zk47_drum": (1, 1, 1), "m9c_magazine_long": (2, 1, 1), "cleaning_kit": (6, 1, 1), "armor_repair_kit": (4, 1, 1), "ammo_box": (4, 1, 1)}
LOOT_CHESTS = {"simple_dungeon": .3, "abandoned_mineshaft": .25, "pillager_outpost": .6, "village/village_weaponsmith": .5, "stronghold_corridor": .4, "desert_pyramid": .25, "jungle_temple": .25, "shipwreck_supply": .25,
               "underwater_ruin_big": .2, "woodland_mansion": .4, "bastion_other": .35, "bastion_treasure": .5, "nether_bridge": .3, "end_city_treasure": .5, "ancient_city": .35}


def loot(saved, samples):
    """The table for one chest that has something in it: ammunition, a loose part, and now and then a used gun."""
    def entry(name, weight, *more):
        return {"type": "minecraft:item", "name": f"oa:{name}", "weight": weight, **({"modifier": more[0]} if more else {})}
    parts = [n for n in STATS if n not in MAGAZINES or "loose" in TAGS.get(n, ())]
    plain = ("iw4_irons", "zk47", "m9c", "lm95", "dh2", "lm92", "g12_field", "m9k", "ap30_hunter", "r6")
    rare = ("night_clip", "thermal_poncho", "rangefinder", "thermal_scope", "thermal_clip", "nvg_quad", "thermal_goggle", "fused_goggles", "envg_goggles", "scope", "holo_sight", "suppressor", "long_scope", "prism_scope", "suppressor_compact", "suppressor_shotgun", "iw60_receiver", "night_vision", "plate_ceramic_heavy", "assault_vest", "heavy_helmet", "face_shield", "breacher_armored_rig", "field_rucksack", "expedition_pack", "secure_pouch", "secure_case", "secure_container")
    guns = [entry(t[0], 3 if k in plain else 1, {"type": "minecraft:set_components", "components": {
        "oa:parts": saved(t)["parts"], "oa:state": {"wear": .35 if k in plain else .2}}}) for k, t in samples.items()]
    count = lambda lo, hi: {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}
    return {"type": "minecraft:chest", "pools": [
        {"rolls": {"type": "minecraft:uniform", "min": 1, "max": 2}, "entries": [entry(n, w, count(lo, hi)) if hi > 1 else entry(n, w) for n, (w, lo, hi) in LOOT_AMMO.items()]},
        {"rolls": 1, "condition": {"type": "minecraft:random_chance", "chance": .5}, "entries": [entry(n, 1 if n.startswith("laser") or n in PISTOL_LASERS else 2 if n in rare else 4) for n in parts]},
        {"rolls": 1, "condition": {"type": "minecraft:random_chance", "chance": .07}, "entries": guns}], "random_sequence": "oa:chests/armory"}
