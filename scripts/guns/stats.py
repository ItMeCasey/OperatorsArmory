"""What each part does to the gun. The part a gun is built on has the starting numbers; every other part changes them.

ergonomics: added up. recoil: percent of the root's recoil, added up. weight: kg. accuracy: MOA, set by the barrel, changed by the rest.
velocity: m/s, set by the barrel. noise: percent of the root's radius in blocks, added up.
pattern: percent wider or tighter that pellets spread, added up. heat: percent more or less that a shot heats the gun, added up.
"""
from parts import LASERS, PARTS

PISTOL_LASERS = [n for n in PARTS if n.startswith("pistol_laser")]

REQUIRED = {"iw4_lower": ("upper", "grip", "tube"), "iw4_upper": ("barrel", "handle"), "iw4_barrel_short": ("gas",), "iw4_barrel_long": ("gas",),
            "zk47_receiver": ("barrel", "gas_tube", "cover", "grip"), "m9c_frame": ("slide",), "m9c_slide": ("barrel",),
            "iw4_barrel_rifle": ("gas",), "g12_receiver": ("barrel", "shell_tube"), "g12_tube_standard": ("pump",), "g12_tube_extended": ("pump",), "m9k_receiver": ("barrel", "handle", "grip"),
            "ap30_action": ("barrel", "bolt", "chassis"), "ap30_chassis": ("grip",), "iw10_lower": ("upper", "grip", "tube"), "iw10_upper": ("barrel", "handle"), "iw10_barrel_short": ("gas",), "iw10_barrel_long": ("gas",),
            "sg8_receiver": ("barrel", "grip"), "dh7_lower": ("upper", "grip", "tube"), "lm9_receiver": ("barrel",), "k9_receiver": ("barrel",), "mg51_receiver": ("barrel", "grip"),
            "lm95_receiver": ("barrel",), "dh2_receiver": ("barrel", "grip"), "lm92_frame": ("slide",), "lm92_slide": ("barrel",),
            "iw60_receiver": ("cover", "barrel", "grip", "tube"), "r6_frame": ("barrel", "cylinder", "grip")}
# what comes off without a workbench
FIELD = ["iw4_mag", "zk47_mag", "m9c_mag", "m9k_mag", "ap30_mag", "iw10_mag", "iw60_box", "lm95_mag", "lm92_mag", "sg8_mag", "mg51_box", "muzzle", "shotgun_muzzle", "pistol_optic", "rail", "rail_top", "rail_side", "rail_under", "pistol_rail"]


def root(ergonomics, vertical, horizontal, rpm, noise, weight):
    return dict(ergonomics=ergonomics, vertical_recoil=vertical, horizontal_recoil=horizontal, rpm=rpm, noise=noise, weight=weight)


# what each gun fires, its modes, how long a reload takes, how many shots wear it out and how well it takes neglect. A pump or a bolt also has
# how long working it takes. Where rounds go in one at a time, the reload is the time for one
GUNS = {"iw4_lower": ("5.56x45", ("auto", "semi"), 46, 4500, 1.0), "zk47_receiver": ("7.62x39", ("auto", "semi"), 54, 6500, 1.8), "m9c_frame": ("9x19", ("semi",), 34, 4000, 1.2),
        "g12_receiver": ("12 gauge", ("pump",), 14, 3000, 1.6, 11), "m9k_receiver": ("9x19", ("auto", "burst", "semi"), 42, 5000, 1.2), "ap30_action": ("7.62x51", ("bolt",), 50, 3500, 1.5, 20),
        "iw10_lower": ("7.62x51", ("semi",), 50, 4000, 1.0), "iw60_receiver": ("5.56x45", ("auto",), 120, 9000, 1.2), "r6_frame": (".357 Magnum", ("double",), 12, 5000, 2.0),
        "lm95_receiver": ("5.8x42", ("auto", "semi"), 56, 5500, 1.4), "dh2_receiver": ("5.56x45", ("auto", "burst", "semi"), 46, 5500, 1.4), "lm92_frame": ("5.8x21", ("semi",), 34, 4500, 1.3),
        "sg8_receiver": ("12 gauge", ("semi",), 40, 2500, 2.2), "k9_receiver": ("9x19", ("auto", "semi"), 36, 4000, 1.4), "mg51_receiver": ("7.62x51", ("auto",), 130, 10000, 1.1),
        "dh7_lower": ("7.62x51", ("auto", "semi"), 52, 4500, 1.2), "lm9_receiver": ("5.8x42", ("semi",), 54, 5000, 1.4)}
# what each magazine takes and holds
GUNS |= {"sr338_action": (".338", ("bolt",), 60, 3000, 1.5, 24), "ap50_action": ("12.7x99", ("bolt",), 80, 2000, 1.5, 30), "vs9_receiver": ("9x39", ("auto", "semi"), 52, 4500, 1.4),
         "iw7_lower": ("7.62x51", ("auto", "semi"), 50, 5000, 1.0), "k46_receiver": ("4.6x30", ("auto", "semi"), 38, 4500, 1.3), "m45_frame": (".45", ("semi",), 36, 5000, 1.0),
         "hmg12_receiver": ("12.7x99", ("auto",), 160, 8000, 1.1)}
MAGAZINES = {"iw4_magazine": ("5.56x45", 30), "zk47_magazine": ("7.62x39", 30), "m9c_magazine": ("9x19", 17),
             "iw4_magazine_short": ("5.56x45", 20), "iw4_drum": ("5.56x45", 60), "zk47_drum": ("7.62x39", 75), "m9c_magazine_long": ("9x19", 33), "g12_tube_standard": ("12 gauge", 5), "g12_tube_extended": ("12 gauge", 8),
             "m9k_magazine": ("9x19", 30), "m9k_magazine_short": ("9x19", 20), "ap30_magazine": ("7.62x51", 10), "ap30_magazine_short": ("7.62x51", 5), "iw10_magazine": ("7.62x51", 20), "iw10_magazine_short": ("7.62x51", 10),
             "iw60_box": ("5.56x45", 100), "iw60_box_large": ("5.56x45", 200), "r6_cylinder": (".357 Magnum", 6), "r6_cylinder_heavy": (".357 Magnum", 6),
             "lm95_magazine": ("5.8x42", 30), "lm95_drum": ("5.8x42", 75), "lm92_magazine": ("5.8x21", 20), "lm92_magazine_long": ("5.8x21", 30), "zk47_magazine_long": ("7.62x39", 45),
             "sg8_magazine": ("12 gauge", 5), "sg8_drum": ("12 gauge", 12), "mg51_box": ("7.62x51", 50), "mg51_box_large": ("7.62x51", 100)}
# loose: rounds go in one at a time and it stays on the gun. cylinder: rounds are fired right from it, without a chamber
TAGS = {"night_clip": ("night_sight",), "laser_ir": ("laser",), "pistol_laser_ir": ("laser",), "weapon_light_ir": ("laser",), "thermal_scope": ("thermal",), "thermal_clip": ("thermal", "clip"), "lm95_receiver": ("bullpup",), "lm9_receiver": ("bullpup",), **{name: ("laser",) for name, _ in LASERS.values()}, "weapon_light": ("light",), "pistol_light": ("light",), "suppressor": ("suppressor",),
        **{name: ("laser",) for name in PISTOL_LASERS}, "pistol_combo": ("light", "laser"), "suppressor_compact": ("suppressor",), "suppressor_shotgun": ("suppressor",), "m9k_barrel_silent": ("suppressor",),
        "g12_tube_standard": ("loose",), "g12_tube_extended": ("loose",), "r6_cylinder": ("loose", "cylinder"), "r6_cylinder_heavy": ("loose", "cylinder"), "bipod": ("bipod",), "magnifier": ("magnifier",),
        **{f"g12_pump_{k}": ("pump",) for k in ("poly", "wood", "rail")}, "ap30_bolt": ("bolt",), "iw60_cover": ("cover",), "iw60_cover_rail": ("cover",)}
# sights built into a part, for when nothing better is mounted: x, y, z of the eye
SIGHTS = {"zk47_receiver": (0, 2.74, -4.6), "m9c_slide": (0, 2.09, 3.3), "iw4_upper": (0, 3.6, 4),
          "g12_receiver": (0, 1.74, 4.3), "m9k_receiver": (0, 3.4, 4), "ap30_action": (0, 3.4, 4), "iw10_upper": (0, 3.6, 4), "iw60_cover": (0, 1.78, -1.6), "iw60_cover_rail": (0, 3.1, -1.6), "r6_frame": (0, 1.98, 5.4),
          "lm95_carry_handle": (0, 3.6, 14.3), "lm95_rail_handle": (0, 3.9, 14.6), "lm92_slide": (0, 2.29, 3.5), "dh2_rear_sight": (0, 1.45, 1.4),
          "sg8_receiver": (0, 2.5, 4.8), "k9_receiver": (0, 2.4, 3.8), "mg51_receiver": (0, 2.6, 4.6)}


def mod(weight, ergonomics=0, recoil=0, accuracy=0, velocity=0, noise=0, pattern=0, heat=0):
    return {k: v for k, v in dict(weight=weight, ergonomics=ergonomics, recoil=recoil, accuracy=accuracy, velocity=velocity, noise=noise, pattern=pattern, heat=heat).items() if v}


STATS = {
    "dh7_lower": root(32, 230, 300, 600, 90, .6), "lm9_receiver": root(40, 130, 230, 450, 80, 2.0),
    "night_clip": mod(.5, -5),
    "laser_ir": mod(.19, 2), "pistol_laser_ir": mod(.1, -1), "weapon_light_ir": mod(.14, -1), "thermal_scope": mod(.9, -9), "thermal_clip": mod(.6, -6),
    "sg8_receiver": root(30, 350, 240, 220, 82, 2.0), "sg8_handguard_poly": mod(.3, 4), "sg8_handguard_rail": mod(.4, 2, -3), "sg8_magazine": mod(.3, -3), "sg8_drum": mod(1.0, -12),
    "k9_receiver": root(70, 105, 190, 950, 52, 1.1), "k9_barrel_short": mod(.2, 6, 6, 3.6, 350, 6), "k9_barrel_long": mod(.45, -2, -8, 2.6, 400),
    "mg51_receiver": root(14, 150, 300, 750, 92, 4.6), "mg51_barrel_short": mod(1.6, 4, 4, 2.4, 780, 8, 0, -10), "mg51_barrel_long": mod(2.3, -6, -8, 1.6, 860, 0, 0, -20), "mg51_box": mod(1.6, -8), "mg51_box_large": mod(3.0, -18),
    "linear_comp": mod(.16, -1, -4, 0, 0, -18), "reflex_sight": mod(.08), "hand_stop": mod(.04, 6, -2), "lm92_magazine_long": mod(.18, -2), "zk47_magazine_long": mod(.48, -7),
    "iw4_lower": root(35, 94, 255, 800, 72, .38), "iw4_upper": mod(.55), "iw4_handle": mod(.04, 1), "iw4_barrel_short": mod(.62, 6, 4, 1.9, 790, 8), "iw4_barrel_long": mod(.78, 0, 0, 1.3, 880),
    "iw4_gas_block": mod(.08), "iw4_handguard_slotted": mod(.27, 7, -4), "iw4_handguard_quad": mod(.36, 3, -6, -.05), "iw4_tube": mod(.12), "iw4_stock_adjustable": mod(.25, 8, -18),
    "iw4_stock_fixed": mod(.42, 3, -25), "iw4_grip": mod(.09, 6), "iw4_magazine": mod(.13, -2),
    "zk47_receiver": root(32, 128, 326, 600, 82, .95), "zk47_barrel": mod(.7, 0, 0, 2.6, 715), "zk47_gas_tube": mod(.2), "zk47_handguard_wood": mod(.28, 4), "zk47_handguard_rail": mod(.42, 6, -3),
    "zk47_cover": mod(.2), "zk47_cover_rail": mod(.35), "zk47_stock_wood": mod(.48, 3, -20), "zk47_stock_folding": mod(.52, 6, -12), "zk47_grip": mod(.1, 6), "zk47_magazine": mod(.33, -3), "zk47_brake": mod(.07, 0, -7),
    "m9c_frame": root(80, 110, 160, 450, 44, .2), "m9c_slide": mod(.36), "m9c_barrel": mod(.13, 0, 0, 3.4, 360), "m9c_magazine": mod(.1, 4),
    "iw4_brake": mod(.1, -2, -8, 0, 0, 10), "suppressor": mod(.45, -8, -10, 0, 10, -55), "holo_sight": mod(.32, -1), "scope": mod(.55, -5, 0, -.1), "micro_dot": mod(.05, -1), "rear_sight": mod(.05), "front_sight": mod(.04),
    **{name: mod(.19, 2) for name, _ in LASERS.values()}, "foregrip": mod(.09, 4, -5), "weapon_light": mod(.14, -1), "pistol_light": mod(.1, -1),
    "rail_section_short": mod(.05), "rail_section_long": mod(.09),
    # a shotgun kicks hardest and scatters; its long barrel keeps the pellets closer
    "g12_receiver": root(38, 330, 210, 120, 80, 1.5), "g12_barrel_short": mod(.85, 4, 4, 9, 400, 5, 10), "g12_barrel_long": mod(1.15, -4, -4, 6, 420, 0, -20), "g12_tube_standard": mod(.28), "g12_tube_extended": mod(.4, -4),
    "g12_pump_poly": mod(.22, 5), "g12_pump_wood": mod(.28, 3, -3), "g12_pump_rail": mod(.32, 3), "g12_stock_poly": mod(.55, 7, -18), "g12_stock_wood": mod(.75, 4, -24), "g12_stock_adapter": mod(.12), "g12_top_rail": mod(.09),
    "g12_shell_carrier": mod(.1, 3), "choke_breacher": mod(.13, 0, -6, 0, 0, 6, 25), "suppressor_shotgun": mod(.8, -10, -12, 0, 0, -45, -8),
    "m9k_receiver": root(50, 62, 120, 800, 48, 1.5), "m9k_barrel_short": mod(.32, 5, 0, 3.0, 370, 5), "m9k_barrel_long": mod(.42, 0, 0, 2.4, 400), "m9k_barrel_silent": mod(.75, -4, -8, 2.7, 300, -55),
    "m9k_handguard_poly": mod(.15, 6), "m9k_handguard_slotted": mod(.2, 5, -3), "m9k_handguard_quad": mod(.3, 2, -5), "m9k_stock_folding": mod(.4, 6, -15), "m9k_stock_pdw": mod(.3, 9, -11), "m9k_stock_adapter": mod(.08),
    "m9k_magazine": mod(.17, -1), "m9k_magazine_short": mod(.12, 2),
    "ap30_action": root(28, 300, 140, 200, 86, 1.6), "ap30_bolt": mod(.35), "ap30_barrel_short": mod(1.2, 3, 3, .9, 820, 5), "ap30_barrel_long": mod(1.6, -2, 0, .6, 870), "ap30_chassis": mod(1.5, 4, -8, -.05), "ap30_chassis_walnut": mod(1.3, 14, -16),
    "ap30_stock": mod(.8, 3, -22, -.05), "ap30_stock_adapter": mod(.1), "ap30_magazine": mod(.28, -3), "ap30_magazine_short": mod(.18),
    "iw10_lower": root(30, 165, 250, 450, 84, .5), "iw10_upper": mod(.7), "iw10_barrel_short": mod(.9, 4, 4, 1.4, 780, 6), "iw10_barrel_long": mod(1.15, -1, 0, 1.0, 830), "iw10_handguard_slotted": mod(.38, 6, -4), "iw10_handguard_quad": mod(.48, 3, -6),
    "iw10_magazine": mod(.23, -3), "iw10_magazine_short": mod(.16),
    # built to keep firing: heavy, slow to handle and slow to heat
    "iw60_receiver": root(18, 105, 270, 700, 78, 2.9) | {"heat": -55}, "iw60_cover": mod(.35), "iw60_cover_rail": mod(.45), "iw60_barrel_short": mod(1.3, 5, 4, 2.6, 810, 6, 0, 8), "iw60_barrel_long": mod(1.7, 0, 0, 2.1, 870),
    "iw60_handguard_poly": mod(.35, 4), "iw60_handguard_rail": mod(.5, 2, -4), "iw60_box": mod(.55, -4), "iw60_box_large": mod(1.0, -9),
    "r6_frame": root(70, 270, 170, 170, 60, .55), "r6_cylinder": mod(.24), "r6_cylinder_heavy": mod(.32, -2, -6), "r6_barrel_short": mod(.15, 6, 6, 3.9, 370, 8), "r6_barrel_medium": mod(.25, 0, 0, 2.9, 420), "r6_barrel_long": mod(.38, -5, -8, 2.2, 455),
    "r6_grip_wood": mod(.12, 6, -4), "r6_grip_rubber": mod(.1, 4, -10),
    "flash_hider": mod(.07, 0, -3, 0, 0, -8), "compensator": mod(.11, -2, -12, 0, 0, 14), "suppressor_compact": mod(.28, -4, -6, 0, 0, -42), "bipod": mod(.35, -4), "angled_grip": mod(.08, 6, -3), "stubby_grip": mod(.06, 5, -3),
    "tube_dot": mod(.15, -1), "prism_scope": mod(.38, -3), "long_scope": mod(.75, -8, 0, -.15), "magnifier": mod(.26, -3), **{name: mod(.05, 2) for name in PISTOL_LASERS}, "pistol_combo": mod(.12, 1),
    "iw4_magazine_short": mod(.1), "iw4_drum": mod(.9, -9), "zk47_drum": mod(1.1, -10), "m9c_magazine_long": mod(.15, 1), "iw4_barrel_rifle": mod(.95, -4, -2, .95, 930, -4), "iw4_handguard_long": mod(.35, 5, -5),
    "lm95_receiver": root(46, 100, 240, 650, 74, 1.9), "lm95_barrel_short": mod(.55, 5, 4, 2.3, 790, 8), "lm95_barrel_standard": mod(.72, 0, 0, 1.6, 930), "lm95_barrel_long": mod(1.1, -5, -5, 1.2, 970), "lm95_handguard_poly": mod(.2, 4, -3),
    "lm95_handguard_rail": mod(.32, 2, -5), "lm95_carry_handle": mod(.25), "lm95_rail_handle": mod(.3, -1), "lm95_magazine": mod(.14, -2), "lm95_drum": mod(.95, -10),
    "dh2_receiver": root(38, 98, 250, 750, 74, 1.3), "dh2_rear_sight": mod(.08), "dh2_top_rail": mod(.12), "dh2_barrel_short": mod(.72, 6, 4, 2.0, 800, 8), "dh2_barrel_standard": mod(.9, 0, 0, 1.4, 900), "dh2_handguard_poly": mod(.24, 3, -4),
    "dh2_handguard_rail": mod(.42, 2, -6, -.05), "dh2_stock_folding": mod(.45, 6, -20), "dh2_stock_adapter": mod(.08),
    "lm92_frame": root(72, 105, 150, 450, 46, .26), "lm92_slide": mod(.4), "lm92_barrel": mod(.14, 0, 0, 3.2, 480), "lm92_magazine": mod(.12, 2),
    "iw4_stock_skeleton": mod(.18, 10, -14), "iw4_stock_precision": mod(.6, 0, -28, -.05)}

# guns made on another's platform, and what only they take
STATS |= {
    "sr338_action": root(18, 380, 170, 120, 100, 3.6), "ap50_action": root(6, 520, 260, 80, 128, 9.0), "vs9_receiver": root(50, 100, 220, 800, 40, 1.4), "iw7_lower": root(36, 184, 240, 650, 88, .7),
    "k46_receiver": root(72, 90, 160, 950, 56, 1.1), "m45_frame": root(70, 170, 210, 380, 34, .4), "hmg12_receiver": root(2, 290, 420, 500, 128, 9.5),
    "vs9_barrel": dict(weight=.9, accuracy=2.8, velocity=290, noise=-55),
}
for _new, _like in {"sr338_chassis": "ap30_chassis", "ap50_chassis": "ap30_chassis", "sr338_magazine": "ap30_magazine_short", "ap50_magazine": "ap30_magazine", "vs9_magazine": "zk47_magazine",
                    "k46_magazine": "m9c_magazine_long", "m45_magazine": "m9c_magazine", "hmg12_box": "mg51_box"}.items():
    STATS[_new] = dict(STATS[_like])
MAGAZINES |= {"sr338_magazine": (".338", 5), "ap50_magazine": ("12.7x99", 5), "vs9_magazine": ("9x39", 20), "k46_magazine": ("4.6x30", 40), "m45_magazine": (".45", 12), "hmg12_box": ("12.7x99", 50)}
TAGS["vs9_barrel"] = ("suppressor",)
# Magazine material tags for foley sound selection (metal, polymer, bakelite, wood, drum, box)
MAG_MATERIALS = {
    "metal": ("ap30_magazine", "ap30_magazine_short", "ap50_magazine", "iw10_magazine", "iw10_magazine_short",
              "m45_magazine", "m9c_magazine", "m9c_magazine_long", "m9k_magazine", "m9k_magazine_short",
              "sg8_magazine", "sr338_magazine", "zk47_magazine", "zk47_magazine_long"),
    "polymer": ("iw4_magazine", "iw4_magazine_short", "k46_magazine", "lm92_magazine", "lm92_magazine_long",
                "lm95_magazine", "vs9_magazine"),
    "bakelite": (),
    "wood": (),
    "drum": ("iw4_drum", "lm95_drum", "sg8_drum", "zk47_drum"),
    "box": ("hmg12_box", "iw60_box", "iw60_box_large", "mg51_box", "mg51_box_large"),
}
for _mat, _parts in MAG_MATERIALS.items():
    for _p in _parts:
        TAGS[_p] = (*TAGS.get(_p, ()), f"mag_{_mat}")
# Muzzle character tags for shot sound modulation
for _p in ("suppressor_compact",):
    TAGS[_p] = (*TAGS.get(_p, ()), "suppressor_compact")
for _p in ("suppressor_shotgun",):
    TAGS[_p] = (*TAGS.get(_p, ()), "suppressor_shotgun")
for _p in ("iw4_brake", "zk47_brake", "compensator", "choke_breacher"):
    TAGS[_p] = (*TAGS.get(_p, ()), "muzzle_brake")
for _p in ("linear_comp", "flash_hider"):
    TAGS[_p] = (*TAGS.get(_p, ()), "muzzle_soft")
for _new, _like in {"sr338_action": "ap30_action", "ap50_action": "ap30_action", "vs9_receiver": "zk47_receiver", "iw7_lower": "iw10_lower", "k46_receiver": "k9_receiver", "m45_frame": "m9c_frame",
                    "hmg12_receiver": "mg51_receiver"}.items():
    for _table in (SIGHTS, TAGS, REQUIRED):
        if _like in _table:
            _table[_new] = _table[_like]
REQUIRED["vs9_receiver"] = "barrel", "cover", "grip"
FIELD += ["sr338_mag", "ap50_mag", "vs9_mag", "k46_mag", "m45_mag", "hmg12_box"]
