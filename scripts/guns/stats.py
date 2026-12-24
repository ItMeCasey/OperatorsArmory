"""What each part does to the gun. The part a gun is built on has the starting numbers; every other part changes them.

ergonomics: added up. recoil: percent of the root's recoil, added up. weight: kg. accuracy: MOA, set by the barrel, changed by the rest.
velocity: m/s, set by the barrel. noise: percent of the root's radius in blocks, added up.
"""
from parts import LASERS

REQUIRED = {"iw4_lower": ("upper", "grip", "tube"), "iw4_upper": ("barrel", "handle"), "iw4_barrel_short": ("gas",), "iw4_barrel_long": ("gas",),
            "zk47_receiver": ("barrel", "gas_tube", "cover", "grip"), "m9c_frame": ("slide",), "m9c_slide": ("barrel",)}
# what comes off without a workbench
FIELD = ("iw4_mag", "zk47_mag", "m9c_mag", "muzzle", "pistol_optic", "rail", "rail_top", "rail_side", "rail_under", "pistol_rail")


def root(ergonomics, vertical, horizontal, rpm, noise, weight):
    return dict(ergonomics=ergonomics, vertical_recoil=vertical, horizontal_recoil=horizontal, rpm=rpm, noise=noise, weight=weight)


# what a magazine holds, by its slot; what each gun fires, how fast it can, how long a reload takes, how many shots wear it out and how well it takes neglect
GUNS = {"iw4_lower": ("5.56x45", ("auto", "semi"), 46, 4500, 1.0), "zk47_receiver": ("7.62x39", ("auto", "semi"), 54, 6500, 1.8), "m9c_frame": ("9x19", ("semi",), 34, 4000, 1.2)}
MAGAZINES = {"iw4_magazine": ("5.56x45", 30), "zk47_magazine": ("7.62x39", 30), "m9c_magazine": ("9x19", 17)}
TAGS = {**{name: ("laser",) for name, _ in LASERS.values()}, "weapon_light": ("light",), "pistol_light": ("light",), "suppressor": ("suppressor",)}
# sights built into a part, for when nothing better is mounted: x, y, z of the eye
SIGHTS = {"zk47_receiver": (0, 2.74, -4.6), "m9c_slide": (0, 2.09, 3.3), "iw4_upper": (0, 3.6, 4)}


def mod(weight, ergonomics=0, recoil=0, accuracy=0, velocity=0, noise=0):
    return {k: v for k, v in dict(weight=weight, ergonomics=ergonomics, recoil=recoil, accuracy=accuracy, velocity=velocity, noise=noise).items() if v}


STATS = {
    "iw4_lower": root(35, 94, 255, 800, 72, .38), "iw4_upper": mod(.55), "iw4_handle": mod(.04, 1), "iw4_barrel_short": mod(.62, 6, 4, 1.9, 790, 8), "iw4_barrel_long": mod(.78, 0, 0, 1.3, 880),
    "iw4_gas_block": mod(.08), "iw4_handguard_slotted": mod(.27, 7, -4), "iw4_handguard_quad": mod(.36, 3, -6, -.05), "iw4_tube": mod(.12), "iw4_stock_adjustable": mod(.25, 8, -18),
    "iw4_stock_fixed": mod(.42, 3, -25), "iw4_grip": mod(.09, 6), "iw4_magazine": mod(.13, -2),
    "zk47_receiver": root(32, 128, 326, 600, 82, .95), "zk47_barrel": mod(.7, 0, 0, 2.6, 715), "zk47_gas_tube": mod(.2), "zk47_handguard_wood": mod(.28, 4), "zk47_handguard_rail": mod(.42, 6, -3),
    "zk47_cover": mod(.2), "zk47_cover_rail": mod(.35), "zk47_stock_wood": mod(.48, 3, -20), "zk47_stock_folding": mod(.52, 6, -12), "zk47_grip": mod(.1, 6), "zk47_magazine": mod(.33, -3), "zk47_brake": mod(.07, 0, -7),
    "m9c_frame": root(80, 110, 160, 450, 44, .2), "m9c_slide": mod(.36), "m9c_barrel": mod(.13, 0, 0, 3.4, 360), "m9c_magazine": mod(.1, 4),
    "iw4_brake": mod(.1, -2, -8, 0, 0, 10), "suppressor": mod(.45, -8, -10, 0, 10, -55), "holo_sight": mod(.32, -1), "scope": mod(.55, -5, 0, -.1), "micro_dot": mod(.05, -1), "rear_sight": mod(.05), "front_sight": mod(.04),
    **{name: mod(.19, 2) for name, _ in LASERS.values()}, "foregrip": mod(.09, 4, -5), "weapon_light": mod(.14, -1), "pistol_light": mod(.1, -1),
    "rail_section_short": mod(.05), "rail_section_long": mod(.09)}
