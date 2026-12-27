"""Phase A — Batch A4 (6 guns):
- ha46  (Halcyon Ordnance HA-46, 4.6x30mm) Compact Pistol-Grip PDW
- ek46  (Eisenwerk EK-46,        4.6x30mm) Suppressed Covert Carbine
- tg46  (Tengoku Arms TG-46,     4.6x30mm) Machine Pistol
- lm92k (Longmen LM-92K,         5.8x21mm) Integrally Suppressed SMG
- lm05  (Longmen LM-05,          5.8x21mm) Bullpup Micro-SMG
- dh21  (Daehan DH-21,           5.8x21mm) Folding PDW Carbine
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
    add_curved_mag,
    add_ergo_grip,
    add_iron_sights,
    add_open_loop_x,
    add_pic_rail,
    add_rail_slots,
    add_stock_bullpup_tail,
    add_stock_pdw,
    add_stock_skeleton,
    add_trigger_guard_std,
)


def _ha46_receiver() -> MeshPart:
    p = MeshPart("ha46_receiver")
    # Sleek wedge-profile polymer PDW shell (TP9/MP7 vibe)
    p.add_beveled_box_z(-1.02, -1.05, -6.2, 1.02, 1.38, 4.8, 0.22, "polymer_fde")
    p.add_box(0.92, 0.15, -2.4, 1.12, 0.95, 0.6, "cavity")
    # Integrated small forward handstop
    p.add_beveled_box_z(-0.56, -2.05, -5.8, 0.56, -1.00, -4.4, 0.12, "rubber")
    # Slimmed top Picatinny rail for clean unobstructed Panel 04 sight line
    add_pic_rail(p, 0.48, 1.34, 1.66, -5.8, 3.8, base_mat="phosphate", tooth_mat="gunmetal")
    add_iron_sights(p, 1.64, 3.2, -5.2, height=0.78, mat="phosphate", hooded=False)
    add_ergo_grip(p, z_top=1.0, y_top=-0.95, length=5.0, rake=1.05, width=1.22, depth=1.95, mat="polymer_fde", cap_mat="rubber")
    add_trigger_guard_std(p, z_front=-2.4, z_back=0.8, y_top=-0.98, depth=1.78, mat="polymer_fde")
    # Sleek collapsible twin-wire PDW stock with rubber buttpad
    add_stock_pdw(p, z_front=4.6, y_top=0.92, length=8.6, mat="gunmetal", butt_mat="rubber")
    return p


def _ha46_barrel() -> MeshPart:
    p = MeshPart("ha46_barrel")
    add_barrel_detailed(p, y=0.32, z_start=0.0, z_end=-4.8, r_base=0.36, r_muzzle=0.32, mat="blued_steel", muzzle="flash_hider")
    return p


def _ha46_mag() -> MeshPart:
    p = MeshPart("ha46_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=1.55, width=0.92, cant=1.10, mat="phosphate", accent_mat="gunmetal")
    return p


def _ek46_receiver() -> MeshPart:
    p = MeshPart("ek46_receiver")
    # Covert suppressed carbine in matte phosphate + OD trim
    p.add_beveled_box_z(-1.06, -1.25, -7.2, 1.06, 1.38, 5.2, 0.18, "phosphate")
    p.add_box(0.96, 0.10, -2.6, 1.14, 0.92, 0.8, "cavity")
    p.add_beveled_box_z(-1.08, -1.18, -11.6, 1.08, 1.02, -6.8, 0.20, "od_green")
    add_rail_slots(p, 1.08, -0.52, 0.28, -11.0, -7.4, n_slots=3)
    add_pic_rail(p, 0.64, 1.36, 1.82, -11.2, 4.6, base_mat="gunmetal", tooth_mat="phosphate")
    add_iron_sights(p, 1.78, 3.8, -10.6, height=0.78, mat="phosphate", hooded=True)
    add_ergo_grip(p, z_top=1.6, y_top=-1.18, length=4.9, rake=1.35, width=1.24, depth=1.95, mat="rubber", panel_mat="od_green")
    add_trigger_guard_std(p, z_front=-1.8, z_back=1.4, y_top=-1.18, depth=1.78, mat="phosphate")
    add_stock_skeleton(p, z_front=5.0, y_top=0.88, length=9.8, mat="gunmetal")
    return p


def _ek46_barrel() -> MeshPart:
    p = MeshPart("ek46_barrel")
    add_barrel_detailed(p, y=0.22, z_start=0.0, z_end=-5.6, r_base=0.44, r_muzzle=0.40, mat="phosphate", segs=16, muzzle="suppressor", muzzle_mat="phosphate")
    return p


def _ek46_mag() -> MeshPart:
    p = MeshPart("ek46_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=6.4, depth=1.62, width=0.96, cant=0.95, mat="phosphate", accent_mat="gunmetal")
    return p


def _tg46_frame() -> MeshPart:
    p = MeshPart("tg46_frame")
    # Precision elongated machine pistol
    p.add_beveled_box_z(-0.88, 0.25, -7.8, 0.88, 1.68, 4.2, 0.14, "gunmetal")
    p.add_box(0.78, 0.88, -2.4, 0.96, 1.62, 0.6, "cavity")
    for zs in (-6.8, -6.2, -5.6, 2.0, 2.6, 3.2):
        p.add_box(-0.92, 0.48, zs, -0.84, 1.48, zs + 0.22, "cavity")
    p.add_beveled_box_z(-0.84, -0.88, -7.2, 0.84, 0.32, 4.0, 0.12, "phosphate")
    add_pic_rail(p, 0.56, -1.16, -0.84, -6.8, -2.8, n_teeth=4, base_mat="phosphate", tooth_mat="gunmetal")
    add_iron_sights(p, 1.66, 3.4, -7.0, height=0.56, mat="phosphate", accent_mat="amber")
    add_ergo_grip(p, z_top=1.3, y_top=-0.82, length=5.2, rake=1.28, width=1.22, depth=2.05, mat="rubber")
    add_trigger_guard_std(p, z_front=-2.4, z_back=1.2, y_top=-0.82, depth=1.78, mat="phosphate")
    return p


def _tg46_barrel() -> MeshPart:
    p = MeshPart("tg46_barrel")
    add_barrel_detailed(p, y=1.02, z_start=0.0, z_end=-6.8, r_base=0.34, r_muzzle=0.30, mat="steel", segs=12, muzzle="crown")
    return p


def _tg46_mag() -> MeshPart:
    p = MeshPart("tg46_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=6.8, depth=1.55, width=0.88, cant=1.50, mat="phosphate", accent_mat="gunmetal")
    return p


def _lm92k_receiver() -> MeshPart:
    p = MeshPart("lm92k_receiver")
    # Tubular stamped suppressed SMG with curved steel mag & wire stock
    p.add_oct_cyl_z(0.0, 0.55, -6.8, 5.2, 1.02, 1.02, "phosphate", segs=14, cap0=True, cap1=True)
    p.add_beveled_box_z(-0.88, -1.25, -4.8, 0.88, 0.25, 4.4, 0.14, "gunmetal")
    p.add_box(0.86, 0.35, -2.4, 1.12, 0.95, 0.6, "cavity")
    add_iron_sights(p, 1.52, 4.2, -5.8, height=0.72, mat="phosphate", hooded=True)
    add_ergo_grip(p, z_top=1.6, y_top=-1.18, length=4.8, rake=1.45, width=1.20, depth=1.88, mat="bakelite", finger_grooves=False)
    add_trigger_guard_std(p, z_front=-1.8, z_back=1.4, y_top=-1.18, depth=1.72, mat="phosphate")
    add_stock_pdw(p, z_front=4.8, y_top=0.85, length=9.2, mat="steel")
    return p


def _lm92k_barrel() -> MeshPart:
    p = MeshPart("lm92k_barrel")
    add_barrel_detailed(p, y=0.55, z_start=0.0, z_end=-9.2, r_base=0.92, r_muzzle=0.92, mat="phosphate", segs=16, muzzle="crown")
    return p


def _lm92k_mag() -> MeshPart:
    p = MeshPart("lm92k_mag")
    add_curved_mag(p, z_top=0.0, y_top=0.0, height=6.6, depth=1.65, width=0.92, curve=1.25, mat="gunmetal", rib_mat="phosphate")
    return p


def _lm05_receiver() -> MeshPart:
    p = MeshPart("lm05_receiver")
    # Compact bullpup micro-SMG with tall carry handle & sculpted rear buttstock tail
    p.add_beveled_box_z(-1.18, -1.68, -6.2, 1.18, 1.42, 5.4, 0.22, "polymer_tan")
    add_open_loop_x(p, [(-5.4, 1.38), (-4.6, 3.05), (4.6, 3.05), (5.4, 1.38)], -0.52, 0.52, "phosphate", half_w=0.22)
    add_pic_rail(p, 0.56, 3.16, 3.52, -4.4, 4.4, base_mat="phosphate", tooth_mat="gunmetal")
    add_iron_sights(p, 3.48, 3.8, -3.8, height=0.68, mat="phosphate", hooded=False)
    add_stock_bullpup_tail(p, z_front=5.2, y_top=1.40, y_bot=-1.64, length=3.0, width=2.28, mat="polymer_tan", butt_mat="rubber", cheek_mat="rubber")
    add_ergo_grip(p, z_top=-1.8, y_top=-1.60, length=4.8, rake=1.25, width=1.24, depth=1.88, mat="rubber", panel_mat="polymer_tan")
    add_trigger_guard_std(p, z_front=-4.8, z_back=-1.6, y_top=-1.62, depth=1.78, mat="polymer_tan")
    return p


def _lm05_barrel() -> MeshPart:
    p = MeshPart("lm05_barrel")
    add_barrel_detailed(p, y=0.22, z_start=0.0, z_end=-5.4, r_base=0.40, r_muzzle=0.35, mat="blued_steel", muzzle="flash_hider")
    return p


def _lm05_mag() -> MeshPart:
    p = MeshPart("lm05_mag")
    # Quad-stack chunky 50rd mag
    add_box_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=2.15, width=1.48, mat="phosphate", accent_mat="gunmetal")
    return p


def _dh21_receiver() -> MeshPart:
    p = MeshPart("dh21_receiver")
    # Compact modern M-LOK PDW carbine
    p.add_beveled_box_z(-1.04, -1.25, -4.8, 1.04, 1.32, 4.6, 0.18, "gunmetal")
    p.add_beveled_box_z(-1.02, -1.08, -10.8, 1.02, 1.12, -4.6, 0.18, "phosphate")
    add_rail_slots(p, 1.02, -0.45, 0.28, -10.2, -5.4, n_slots=3)
    add_pic_rail(p, 0.62, 1.24, 1.72, -10.4, 4.2, base_mat="phosphate", tooth_mat="steel")
    add_iron_sights(p, 1.68, 3.4, -9.8, height=0.76, mat="phosphate", hooded=False)
    add_ergo_grip(p, z_top=1.8, y_top=-1.18, length=4.8, rake=1.48, width=1.22, depth=1.92, mat="rubber")
    add_trigger_guard_std(p, z_front=-1.4, z_back=1.6, y_top=-1.18, depth=1.75, mat="phosphate")
    add_stock_skeleton(p, z_front=4.4, y_top=0.82, length=8.8, mat="phosphate")
    return p


def _dh21_barrel() -> MeshPart:
    p = MeshPart("dh21_barrel")
    add_barrel_detailed(p, y=0.25, z_start=0.0, z_end=-6.4, r_base=0.40, r_muzzle=0.35, mat="blued_steel", muzzle="brake")
    return p


def _dh21_mag() -> MeshPart:
    p = MeshPart("dh21_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=1.62, width=0.92, cant=0.65, mat="polymer_fde", accent_mat="rubber")
    return p


GUNS = [
    {
        "id": "ha46", "brand": "HALCYON ORDNANCE", "name": "HA-46",
        "caliber": "4.6x30", "caliber_label": "4.6×30mm",
        "modes": ["auto", "semi"], "reload": 36, "durability": 4600, "reliability": 1.3,
        "stats": {"ergonomics": 78, "vertical_recoil": 74, "horizontal_recoil": 140, "rpm": 950, "noise": 52, "weight": 1.55, "accuracy": 2.9, "velocity": 680},
        "mag_capacity": 20, "mag_weight": 0.14, "sight": (0.0, 2.08, 3.2),
        "parts": {
            "ha46_receiver": {"builder": _ha46_receiver, "role": "root", "title": "HA-46 Polymer Receiver"},
            "ha46_barrel": {"builder": _ha46_barrel, "role": "barrel", "offset": (0.0, 0.0, -6.0), "title": "HA-46 Barrel"},
            "ha46_mag": {"builder": _ha46_mag, "role": "mag", "offset": (0.0, -1.0, 1.9), "title": "HA-46 Flush Magazine"},
        },
    },
    {
        "id": "ek46", "brand": "EISENWERK", "name": "EK-46",
        "caliber": "4.6x30", "caliber_label": "4.6×30mm",
        "modes": ["auto", "semi"], "reload": 40, "durability": 5000, "reliability": 1.4,
        "stats": {"ergonomics": 64, "vertical_recoil": 68, "horizontal_recoil": 135, "rpm": 880, "noise": 28, "weight": 2.35, "accuracy": 2.3, "velocity": 700},
        "mag_capacity": 30, "mag_weight": 0.18, "sight": (0.0, 2.25, 3.8),
        "parts": {
            "ek46_receiver": {"builder": _ek46_receiver, "role": "root", "title": "EK-46 Receiver"},
            "ek46_barrel": {"builder": _ek46_barrel, "role": "barrel", "offset": (0.0, 0.0, -7.2), "title": "EK-46 Shrouded Suppressor", "tags": ["suppressor"]},
            "ek46_mag": {"builder": _ek46_mag, "role": "mag", "offset": (0.0, -1.2, 2.5), "title": "EK-46 30rd Magazine"},
        },
    },
    {
        "id": "tg46", "brand": "TENGOKU ARMS", "name": "TG-46",
        "caliber": "4.6x30", "caliber_label": "4.6×30mm",
        "modes": ["auto", "semi"], "reload": 34, "durability": 4400, "reliability": 1.3,
        "stats": {"ergonomics": 84, "vertical_recoil": 98, "horizontal_recoil": 175, "rpm": 1050, "noise": 54, "weight": 1.05, "accuracy": 3.4, "velocity": 650},
        "mag_capacity": 30, "mag_weight": 0.16, "sight": (0.0, 2.02, 3.4),
        "parts": {
            "tg46_frame": {"builder": _tg46_frame, "role": "root", "title": "TG-46 Machine Pistol Frame"},
            "tg46_barrel": {"builder": _tg46_barrel, "role": "barrel", "offset": (0.0, 0.0, -1.2), "title": "TG-46 Fluted Barrel"},
            "tg46_mag": {"builder": _tg46_mag, "role": "mag", "offset": (0.0, -0.8, 2.2), "title": "TG-46 30rd Magazine"},
        },
    },
    {
        "id": "lm92k", "brand": "LONGMEN", "name": "LM-92K",
        "caliber": "5.8x21", "caliber_label": "5.8×21mm",
        "modes": ["auto", "semi"], "reload": 38, "durability": 5200, "reliability": 1.5,
        "stats": {"ergonomics": 68, "vertical_recoil": 78, "horizontal_recoil": 140, "rpm": 820, "noise": 24, "weight": 2.15, "accuracy": 2.8, "velocity": 420},
        "mag_capacity": 30, "mag_weight": 0.18, "sight": (0.0, 1.98, 4.2),
        "parts": {
            "lm92k_receiver": {"builder": _lm92k_receiver, "role": "root", "title": "LM-92K Tubular Receiver"},
            "lm92k_barrel": {"builder": _lm92k_barrel, "role": "barrel", "offset": (0.0, 0.0, -6.8), "title": "LM-92K Integral Suppressor", "tags": ["suppressor"]},
            "lm92k_mag": {"builder": _lm92k_mag, "role": "mag", "offset": (0.0, -1.2, -3.2), "title": "LM-92K Curved Magazine"},
        },
    },
    {
        "id": "lm05", "brand": "LONGMEN", "name": "LM-05",
        "caliber": "5.8x21", "caliber_label": "5.8×21mm",
        "modes": ["auto", "burst", "semi"], "reload": 44, "durability": 5000, "reliability": 1.4,
        "stats": {"ergonomics": 70, "vertical_recoil": 72, "horizontal_recoil": 150, "rpm": 850, "noise": 44, "weight": 2.35, "accuracy": 2.6, "velocity": 480},
        "mag_capacity": 50, "mag_weight": 0.28, "sight": (0.0, 3.88, 3.8),
        "parts": {
            "lm05_receiver": {"builder": _lm05_receiver, "role": "root", "title": "LM-05 Bullpup Shell"},
            "lm05_barrel": {"builder": _lm05_barrel, "role": "barrel", "offset": (0.0, 0.0, -6.2), "title": "LM-05 Barrel"},
            "lm05_mag": {"builder": _lm05_mag, "role": "mag", "offset": (0.0, -1.6, 4.2), "title": "LM-05 50rd Quad-Stack"},
        },
    },
    {
        "id": "dh21", "brand": "DAEHAN", "name": "DH-21",
        "caliber": "5.8x21", "caliber_label": "5.8×21mm",
        "modes": ["auto", "semi"], "reload": 38, "durability": 5100, "reliability": 1.4,
        "stats": {"ergonomics": 72, "vertical_recoil": 70, "horizontal_recoil": 135, "rpm": 900, "noise": 46, "weight": 2.05, "accuracy": 2.5, "velocity": 495},
        "mag_capacity": 30, "mag_weight": 0.16, "sight": (0.0, 2.15, 3.4),
        "parts": {
            "dh21_receiver": {"builder": _dh21_receiver, "role": "root", "title": "DH-21 Receiver"},
            "dh21_barrel": {"builder": _dh21_barrel, "role": "barrel", "offset": (0.0, 0.0, -10.8), "title": "DH-21 Barrel"},
            "dh21_mag": {"builder": _dh21_mag, "role": "mag", "offset": (0.0, -1.2, -2.5), "title": "DH-21 Magazine"},
        },
    },
]


if __name__ == "__main__":
    register_gun_batch("batch_a4", GUNS)
