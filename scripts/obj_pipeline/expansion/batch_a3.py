"""Phase A — Batch A3 (6 guns):
- rm357 (Redmesa Arms RM-357,   .357 Magnum) Lever-Action Carbine
- tg357 (Tengoku Arms TG-357,   .357 Magnum) Heavy Vented-Rib Revolver
- kw357 (Korsar Works KW-357,   .357 Magnum) Snub-Nose Pocket Revolver
- ek45  (Eisenwerk EK-45,       .45 ACP)     Polymer Tactical .45 Pistol
- ha45  (Halcyon Ordnance HA-45,.45 ACP)     Angled-Mag Vector-Style SMG
- ga45  (Garrison GA-45,        .45 ACP)     Classic Wood-Furniture SMG
"""
from __future__ import annotations

import pathlib
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from obj_pipeline.mesh import MeshPart
from obj_pipeline.expansion.engine import register_gun_batch
from obj_pipeline.expansion.primitives import (
    add_barrel_detailed,
    add_box_mag,
    add_ergo_grip,
    add_iron_sights,
    add_pic_rail,
    add_revolver_cylinder,
    add_stock_pdw,
    add_stock_wood,
    add_trigger_guard_lever,
    add_trigger_guard_std,
)


def _rm357_receiver() -> MeshPart:
    p = MeshPart("rm357_receiver")
    # Classic glowing brass lever-action receiver
    p.add_beveled_box_z(-0.98, -1.35, -3.6, 0.98, 1.32, 3.2, 0.16, "brass")
    p.add_box(0.86, 0.15, -2.2, 1.05, 0.98, 1.6, "cavity")
    p.add_beveled_box_z(-0.34, 1.15, 2.2, 0.34, 1.98, 3.2, 0.06, "blued_steel")  # exposed hammer
    # Walnut forend with brass barrel band
    p.add_beveled_box_z(-1.02, -1.25, -13.4, 1.02, 0.15, -3.6, 0.22, "wood")
    p.add_beveled_box_z(-1.08, -1.32, -12.6, 1.08, 0.98, -11.4, 0.12, "brass")
    # Classic walnut straight-grip rifle stock + brass buttplate
    add_stock_wood(p, z_front=2.8, y_top=0.58, length=12.6, drop=2.25, width=1.68, mat="wood", butt_mat="brass")
    # Big-loop Western lever action guard
    add_trigger_guard_lever(p, z_front=-1.2, z_back=2.6, y_top=-1.28, depth=2.05, mat="blued_steel", trig_mat="brass")
    add_iron_sights(p, 1.28, 1.4, -18.8, height=0.72, mat="blued_steel", accent_mat="brass")
    return p


def _rm357_barrel() -> MeshPart:
    p = MeshPart("rm357_barrel")
    # Octagonal blued-steel carbine barrel
    add_barrel_detailed(p, y=0.62, z_start=0.0, z_end=-16.4, r_base=0.52, r_muzzle=0.44, mat="blued_steel", segs=8, muzzle="crown")
    return p


def _rm357_tube() -> MeshPart:
    p = MeshPart("rm357_tube")
    p.add_oct_cyl_z(0.0, -0.52, -15.6, 0.0, 0.42, 0.42, "blued_steel", segs=12, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, -0.52, -15.9, -15.2, 0.48, 0.48, "brass", segs=12, cap0=True, cap1=True)
    return p


def _tg357_frame() -> MeshPart:
    p = MeshPart("tg357_frame")
    # Sleek r6-proportioned stainless target revolver frame
    p.add_beveled_box_z(-0.76, 1.34, -2.6, 0.76, 1.88, 2.2, 0.14, "steel")  # slim top strap
    p.add_beveled_box_z(-0.74, -1.56, -2.6, 0.74, -1.04, 2.2, 0.12, "steel")  # slim bottom strap
    p.add_beveled_box_z(-0.82, -1.52, -2.8, 0.82, 1.84, -1.62, 0.16, "steel")  # front crane post
    p.add_beveled_box_z(-0.84, -1.56, 1.48, 0.84, 1.88, 2.65, 0.22, "steel")  # rounded recoil shield
    # Exposed target hammer
    p.add_prism_x([(1.95, 1.32), (2.72, 2.38), (3.25, 2.02), (2.35, 0.96)], -0.22, 0.22, "phosphate")
    # Low adjustable target rear sight notch
    add_iron_sights(p, 1.84, 1.75, -2.25, height=0.44, mat="phosphate", accent_mat="amber")
    # Contoured rubber target grip + open trigger guard
    add_ergo_grip(p, z_top=2.05, y_top=-1.00, length=5.1, rake=1.82, width=1.22, depth=1.92, mat="rubber", finger_grooves=True)
    add_trigger_guard_std(p, z_front=-1.7, z_back=1.45, y_top=-1.48, depth=1.58, mat="steel", trig_mat="phosphate")
    return p


def _tg357_barrel() -> MeshPart:
    p = MeshPart("tg357_barrel")
    # Heavy stainless full-underlug vented-rib barrel
    add_barrel_detailed(p, y=0.52, z_start=0.20, z_end=-8.6, r_base=0.60, r_muzzle=0.56, mat="steel", segs=16, muzzle="crown")
    p.add_beveled_box_z(-0.48, -0.58, -8.45, 0.48, 0.36, 0.20, 0.12, "steel")  # full underlug
    p.add_oct_cyl_z(0.0, -0.34, -7.8, 0.18, 0.18, 0.18, "phosphate", segs=10)  # ejector rod
    p.add_beveled_box_z(-0.34, 1.06, -8.45, 0.34, 1.44, 0.20, 0.08, "steel")  # top rib
    for zv in (-1.6, -4.0, -6.4):
        p.add_box(-0.38, 1.12, zv - 0.65, 0.38, 1.38, zv + 0.65, "cavity")
    p.add_beveled_box_z(-0.14, 1.40, -8.42, 0.14, 1.78, -7.25, 0.04, "phosphate")
    p.add_box(-0.07, 1.56, -8.44, 0.07, 1.79, -8.12, "amber")
    return p


def _tg357_cyl() -> MeshPart:
    p = MeshPart("tg357_cyl")
    add_revolver_cylinder(p, y=0.14, z_c=0.0, length=2.95, radius=1.24, mat="steel", brass_rims=True)
    return p


def _kw357_frame() -> MeshPart:
    p = MeshPart("kw357_frame")
    # Sleek r6-proportioned compact .357 blued revolver frame
    p.add_beveled_box_z(-0.70, 1.18, -2.3, 0.70, 1.66, 2.0, 0.14, "blued_steel")
    p.add_beveled_box_z(-0.68, -1.42, -2.3, 0.68, -0.94, 2.0, 0.12, "blued_steel")
    p.add_beveled_box_z(-0.76, -1.38, -2.5, 0.76, 1.62, -1.42, 0.14, "blued_steel")
    p.add_beveled_box_z(-0.78, -1.42, 1.24, 0.78, 1.66, 2.32, 0.20, "blued_steel")
    p.add_prism_x([(1.65, 1.15), (2.35, 2.05), (2.82, 1.72), (2.05, 0.85)], -0.20, 0.20, "phosphate")
    add_iron_sights(p, 1.62, 1.55, -2.05, height=0.38, mat="blued_steel", accent_mat="amber")
    # Contoured walnut boot grip
    add_ergo_grip(p, z_top=1.68, y_top=-0.88, length=4.2, rake=1.58, width=1.14, depth=1.74, mat="wood", finger_grooves=False)
    add_trigger_guard_std(p, z_front=-1.45, z_back=1.22, y_top=-1.34, depth=1.48, mat="blued_steel", trig_mat="steel")
    return p


def _kw357_barrel() -> MeshPart:
    p = MeshPart("kw357_barrel")
    # Balanced 4" full-underlug ventilated-rib barrel
    add_barrel_detailed(p, y=0.46, z_start=0.20, z_end=-6.4, r_base=0.54, r_muzzle=0.50, mat="blued_steel", segs=16, muzzle="crown")
    p.add_beveled_box_z(-0.42, -0.52, -6.28, 0.42, 0.30, 0.20, 0.10, "blued_steel")  # full underlug
    p.add_oct_cyl_z(0.0, -0.28, -5.6, 0.18, 0.17, 0.17, "steel", segs=10)  # ejector rod
    p.add_beveled_box_z(-0.30, 0.94, -6.28, 0.30, 1.28, 0.20, 0.06, "blued_steel")  # top rib
    for zv in (-1.6, -3.9):
        p.add_box(-0.34, 1.00, zv - 0.55, 0.34, 1.22, zv + 0.55, "cavity")
    # Crisp low ramp front sight welded onto rib
    p.add_beveled_box_z(-0.13, 1.24, -6.25, 0.13, 1.60, -5.18, 0.04, "blued_steel")
    p.add_box(-0.07, 1.40, -6.26, 0.07, 1.61, -5.94, "amber")
    return p


def _kw357_cyl() -> MeshPart:
    p = MeshPart("kw357_cyl")
    add_revolver_cylinder(p, y=0.10, z_c=0.0, length=2.45, radius=1.12, mat="blued_steel", brass_rims=True)
    return p


def _ek45_frame() -> MeshPart:
    p = MeshPart("ek45_frame")
    # Square-slide polymer tactical .45 pistol
    p.add_beveled_box_z(-0.98, 0.25, -6.2, 0.98, 1.92, 4.4, 0.14, "phosphate")  # heavy slide
    p.add_box(0.86, 0.95, -2.4, 1.06, 1.85, 0.9, "cavity")  # ejection port
    # Rear slide serrations
    for zs in (1.8, 2.35, 2.9, 3.45):
        p.add_box(-1.03, 0.45, zs, -0.94, 1.72, zs + 0.24, "cavity")
        p.add_box(0.94, 0.45, zs, 1.03, 1.72, zs + 0.24, "cavity")
    # Polymer lower frame with dust-cover Picatinny rail
    p.add_beveled_box_z(-0.94, -0.95, -6.0, 0.94, 0.35, 4.2, 0.12, "polymer_fde")
    add_pic_rail(p, 0.62, -1.25, -0.90, -5.8, -2.6, n_teeth=3, base_mat="polymer_fde", tooth_mat="rubber")
    add_iron_sights(p, 1.88, 3.6, -5.6, height=0.58, mat="phosphate", accent_mat="steel")
    add_ergo_grip(p, z_top=1.5, y_top=-0.85, length=5.4, rake=1.45, width=1.42, depth=2.32, mat="polymer_fde", cap_mat="rubber")
    add_trigger_guard_std(p, z_front=-2.4, z_back=1.4, y_top=-0.88, depth=1.82, mat="polymer_fde")
    return p


def _ek45_barrel() -> MeshPart:
    p = MeshPart("ek45_barrel")
    add_barrel_detailed(p, y=1.18, z_start=0.0, z_end=-5.6, r_base=0.46, r_muzzle=0.42, mat="steel", segs=12, muzzle="crown")
    return p


def _ek45_mag() -> MeshPart:
    p = MeshPart("ek45_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=1.95, width=1.12, cant=1.55, mat="phosphate", accent_mat="rubber")
    return p


def _ha45_receiver() -> MeshPart:
    p = MeshPart("ha45_receiver")
    # Vector-style low-bore-axis swept housing SMG with forward-angled magwell & Super V recoil block
    p.add_beveled_box_z(-1.26, -0.35, -8.8, 1.26, 1.68, 5.2, 0.18, "polymer_tan")
    # Angled forward-sweeping Vector magwell aligned cleanly with forward-cant (-Z) magazine
    p.add_prism_x([(-6.8, -0.35), (-2.2, -0.35), (-3.8, -4.45), (-8.4, -4.45)], -1.16, 1.16, "polymer_tan")
    # Recessed lower Super V recoil system housing & angled rail shroud
    p.add_beveled_box_z(-1.22, -2.15, -9.2, 1.22, -0.25, -5.8, 0.16, "gunmetal")
    p.add_box(-0.98, -3.85, -8.65, 0.98, -2.10, -7.05, "phosphate")
    p.add_box(1.16, 0.25, -2.8, 1.36, 1.18, 0.6, "cavity")
    add_pic_rail(p, 0.72, 1.64, 2.12, -8.4, 4.8, base_mat="phosphate", tooth_mat="gunmetal")
    add_iron_sights(p, 2.08, 4.0, -7.8, height=0.82, mat="phosphate", hooded=False)
    add_ergo_grip(p, z_top=2.2, y_top=-0.35, length=5.0, rake=1.55, width=1.28, depth=2.0, mat="rubber", panel_mat="polymer_tan")
    add_trigger_guard_std(p, z_front=-1.4, z_back=2.0, y_top=-0.35, depth=1.78, mat="polymer_tan")
    add_stock_pdw(p, z_front=5.0, y_top=1.02, length=9.6, mat="gunmetal")
    return p


def _ha45_barrel() -> MeshPart:
    p = MeshPart("ha45_barrel")
    add_barrel_detailed(p, y=-0.85, z_start=0.0, z_end=-5.8, r_base=0.46, r_muzzle=0.42, mat="blued_steel", muzzle="crown")
    return p


def _ha45_mag() -> MeshPart:
    p = MeshPart("ha45_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=7.4, depth=1.82, width=1.02, cant=-1.85, mat="phosphate", accent_mat="gunmetal")
    return p


def _ga45_receiver() -> MeshPart:
    p = MeshPart("ga45_receiver")
    # Classic Thompson-inspired wood-furniture .45 SMG
    p.add_beveled_box_z(-1.12, -0.85, -5.8, 1.12, 1.38, 6.2, 0.14, "blued_steel")
    p.add_box(1.02, 0.12, -2.6, 1.20, 0.92, 0.6, "cavity")
    p.add_oct_cyl_z(0.0, 1.56, 1.8, 2.5, 0.28, 0.28, "steel", segs=10)  # top actuator knob
    # Rich walnut vertical foregrip
    p.add_beveled_box_z(-0.98, -0.78, -11.2, 0.98, 0.08, -5.6, 0.14, "blued_steel")
    add_ergo_grip(p, z_top=-9.6, y_top=-0.78, length=4.6, rake=-0.65, width=1.22, depth=1.78, mat="wood", finger_grooves=True)
    # Classic walnut grip + fixed walnut buttstock
    add_ergo_grip(p, z_top=2.4, y_top=-0.82, length=5.0, rake=1.85, width=1.28, depth=2.0, mat="wood", finger_grooves=True)
    add_trigger_guard_std(p, z_front=-1.4, z_back=2.1, y_top=-0.82, depth=1.78, mat="blued_steel", trig_mat="steel")
    add_stock_wood(p, z_front=5.8, y_top=0.35, length=11.6, drop=2.65, width=1.74, mat="wood", butt_mat="steel")
    add_iron_sights(p, 1.36, 4.8, -14.8, height=0.78, mat="blued_steel", accent_mat="brass")
    return p


def _ga45_barrel() -> MeshPart:
    p = MeshPart("ga45_barrel")
    add_barrel_detailed(p, y=0.38, z_start=0.0, z_end=-12.8, r_base=0.52, r_muzzle=0.46, mat="blued_steel", muzzle="compensator" if False else "brake")
    # Classic cooling fins along barrel
    for zf in (-2.0, -3.1, -4.2, -5.3, -6.4, -7.5):
        p.add_oct_cyl_z(0.0, 0.38, zf - 0.18, zf + 0.18, 0.68, 0.68, "blued_steel", segs=12)
    return p


def _ga45_mag() -> MeshPart:
    p = MeshPart("ga45_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=7.6, depth=1.95, width=1.06, mat="blued_steel", accent_mat="gunmetal")
    return p


GUNS = [
    {
        "id": "rm357", "brand": "REDMESA ARMS", "name": "RM-357",
        "caliber": ".357 Magnum", "caliber_label": ".357 Magnum",
        "modes": ["semi"], "reload": 14, "durability": 6800, "reliability": 2.3,
        "stats": {"ergonomics": 56, "vertical_recoil": 170, "horizontal_recoil": 115, "rpm": 140, "noise": 68, "weight": 2.9, "accuracy": 1.9, "velocity": 530},
        "mag_capacity": 8, "mag_weight": 0.24, "sight": (0.0, 1.72, 1.4),
        "parts": {
            "rm357_receiver": {"builder": _rm357_receiver, "role": "root", "title": "RM-357 Brass Receiver"},
            "rm357_barrel": {"builder": _rm357_barrel, "role": "barrel", "offset": (0.0, 0.0, -3.6), "title": "RM-357 Octagonal Barrel"},
            "rm357_tube": {"builder": _rm357_tube, "role": "mag", "offset": (0.0, 0.0, -3.6), "title": "RM-357 Tube Magazine", "tags": ["loose"]},
        },
    },
    {
        "id": "tg357", "brand": "TENGOKU ARMS", "name": "TG-357",
        "caliber": ".357 Magnum", "caliber_label": ".357 Magnum",
        "modes": ["double"], "reload": 12, "durability": 5800, "reliability": 2.2,
        "stats": {"ergonomics": 68, "vertical_recoil": 230, "horizontal_recoil": 140, "rpm": 190, "noise": 62, "weight": 1.35, "accuracy": 2.1, "velocity": 460},
        "mag_capacity": 6, "mag_weight": 0.26, "sight": (0.0, 2.38, 1.6),
        "parts": {
            "tg357_frame": {"builder": _tg357_frame, "role": "root", "title": "TG-357 Stainless Frame"},
            "tg357_barrel": {"builder": _tg357_barrel, "role": "barrel", "offset": (0.0, 0.0, -3.1), "title": "TG-357 Vented Barrel"},
            "tg357_cyl": {"builder": _tg357_cyl, "role": "mag", "offset": (0.0, 0.0, -0.1), "title": "TG-357 Cylinder", "tags": ["loose", "cylinder"]},
        },
    },
    {
        "id": "kw357", "brand": "KORSAR WORKS", "name": "KW-357",
        "caliber": ".357 Magnum", "caliber_label": ".357 Magnum",
        "modes": ["double"], "reload": 13, "durability": 4800, "reliability": 1.9,
        "stats": {"ergonomics": 82, "vertical_recoil": 310, "horizontal_recoil": 190, "rpm": 180, "noise": 66, "weight": 0.68, "accuracy": 4.2, "velocity": 340},
        "mag_capacity": 5, "mag_weight": 0.18, "sight": (0.0, 2.02, 1.4),
        "parts": {
            "kw357_frame": {"builder": _kw357_frame, "role": "root", "title": "KW-357 Snub Frame"},
            "kw357_barrel": {"builder": _kw357_barrel, "role": "barrel", "offset": (0.0, 0.0, -2.4), "title": "KW-357 Snub Barrel"},
            "kw357_cyl": {"builder": _kw357_cyl, "role": "mag", "offset": (0.0, 0.0, -0.1), "title": "KW-357 Cylinder", "tags": ["loose", "cylinder"]},
        },
    },
    {
        "id": "ek45", "brand": "EISENWERK", "name": "EK-45",
        "caliber": ".45", "caliber_label": ".45 ACP",
        "modes": ["semi"], "reload": 36, "durability": 5600, "reliability": 1.4,
        "stats": {"ergonomics": 74, "vertical_recoil": 155, "horizontal_recoil": 185, "rpm": 410, "noise": 36, "weight": 0.88, "accuracy": 2.9, "velocity": 280},
        "mag_capacity": 12, "mag_weight": 0.14, "sight": (0.0, 2.25, 3.6),
        "parts": {
            "ek45_frame": {"builder": _ek45_frame, "role": "root", "title": "EK-45 Tactical Frame"},
            "ek45_barrel": {"builder": _ek45_barrel, "role": "barrel", "offset": (0.0, 0.0, -1.2), "title": "EK-45 Threaded Barrel"},
            "ek45_mag": {"builder": _ek45_mag, "role": "mag", "offset": (0.0, -0.8, 2.6), "title": "EK-45 Magazine"},
        },
    },
    {
        "id": "ha45", "brand": "HALCYON ORDNANCE", "name": "HA-45",
        "caliber": ".45", "caliber_label": ".45 ACP",
        "modes": ["auto", "burst", "semi"], "reload": 42, "durability": 4800, "reliability": 1.2,
        "stats": {"ergonomics": 64, "vertical_recoil": 78, "horizontal_recoil": 175, "rpm": 1200, "noise": 44, "weight": 2.7, "accuracy": 2.6, "velocity": 300},
        "mag_capacity": 25, "mag_weight": 0.22, "sight": (0.0, 2.58, 4.0),
        "parts": {
            "ha45_receiver": {"builder": _ha45_receiver, "role": "root", "title": "HA-45 Low-Bore Receiver"},
            "ha45_barrel": {"builder": _ha45_barrel, "role": "barrel", "offset": (0.0, 0.0, -8.4), "title": "HA-45 Barrel"},
            "ha45_mag": {"builder": _ha45_mag, "role": "mag", "offset": (0.0, -4.4, -6.1), "title": "HA-45 Angled Magazine"},
        },
    },
    {
        "id": "ga45", "brand": "GARRISON", "name": "GA-45",
        "caliber": ".45", "caliber_label": ".45 ACP",
        "modes": ["auto", "semi"], "reload": 48, "durability": 6400, "reliability": 1.9,
        "stats": {"ergonomics": 42, "vertical_recoil": 115, "horizontal_recoil": 225, "rpm": 700, "noise": 48, "weight": 4.6, "accuracy": 2.5, "velocity": 310},
        "mag_capacity": 30, "mag_weight": 0.34, "sight": (0.0, 1.82, 4.8),
        "parts": {
            "ga45_receiver": {"builder": _ga45_receiver, "role": "root", "title": "GA-45 Receiver"},
            "ga45_barrel": {"builder": _ga45_barrel, "role": "barrel", "offset": (0.0, 0.0, -5.8), "title": "GA-45 Finned Barrel"},
            "ga45_mag": {"builder": _ga45_mag, "role": "mag", "offset": (0.0, -0.85, -3.8), "title": "GA-45 Stick Magazine"},
        },
    },
]


if __name__ == "__main__":
    register_gun_batch("batch_a3", GUNS)
