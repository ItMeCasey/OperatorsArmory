"""Phase A — Batch A2 (5 guns):
- lm88  (Longmen LM-88,        5.8x42mm)   Precision Bullpup DMR
- lm191 (Longmen LM-191,       5.8x42mm)   Conventional Modular Carbine
- nv338 (Nordvik NV-338,       .338 Lapua) Folding Skeleton Chassis Sniper
- br338 (Bramwell Arms BR-338, .338 Lapua) Heavy Walnut Precision Rifle
- ha338 (Halcyon Ordnance HA-338, .338 Lapua) Semi-Auto .338 DMR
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
    add_bipod_folded,
    add_box_mag,
    add_curved_mag,
    add_ergo_grip,
    add_iron_sights,
    add_pic_rail,
    add_rail_slots,
    add_stock_ar,
    add_stock_bullpup_tail,
    add_stock_precision,
    add_stock_skeleton,
    add_stock_wood,
    add_trigger_guard_std,
)


def _lm88_receiver() -> MeshPart:
    p = MeshPart("lm88_receiver")
    # Sleek long bullpup DMR hull in matte gunmetal with walnut cheekpiece & sculpted buttstock tail
    p.add_beveled_box_z(-1.18, -1.78, -9.2, 1.18, 1.38, 9.2, 0.22, "phosphate")
    p.add_beveled_box_z(-1.26, -0.45, 3.2, 1.26, 1.56, 8.9, 0.22, "wood")
    add_stock_bullpup_tail(p, z_front=9.0, y_top=1.42, y_bot=-1.76, length=3.6, width=2.34, mat="wood", butt_mat="rubber", cheek_mat="rubber")
    # Slotted slim forend shroud
    p.add_beveled_box_z(-1.08, -1.55, -13.4, 1.08, 0.92, -8.8, 0.18, "gunmetal")
    add_rail_slots(p, 1.08, -0.82, -0.10, -13.0, -9.2, n_slots=3)
    # Full Picatinny optic rail & backup irons
    add_pic_rail(p, 0.68, 1.36, 1.82, -8.2, 3.6, base_mat="gunmetal", tooth_mat="steel")
    add_iron_sights(p, 1.80, 3.0, -7.8, height=0.80, mat="phosphate", hooded=False)
    # Ergonomic wood-panel grip + open guard + bipod
    add_ergo_grip(p, z_top=-2.0, y_top=-1.70, length=5.0, rake=1.55, width=1.28, depth=1.98, mat="wood", cap_mat="phosphate")
    add_trigger_guard_std(p, z_front=-5.2, z_back=-1.8, y_top=-1.72, depth=1.78, mat="phosphate")
    add_bipod_folded(p, z_mount=-12.2, y_mount=-1.52, mat="phosphate")
    return p


def _lm88_barrel() -> MeshPart:
    p = MeshPart("lm88_barrel")
    add_barrel_detailed(p, y=0.38, z_start=0.0, z_end=-16.5, r_base=0.58, r_muzzle=0.44, mat="blued_steel", segs=16, fluted=True, muzzle="brake")
    return p


def _lm88_mag() -> MeshPart:
    p = MeshPart("lm88_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=3.8, depth=2.35, width=1.12, mat="phosphate", accent_mat="gunmetal")
    return p


def _lm191_receiver() -> MeshPart:
    p = MeshPart("lm191_receiver")
    # Modern conventional modular AR-style upper/lower in gunmetal + polymer_tan
    p.add_beveled_box_z(-1.12, -1.52, -5.2, 1.12, 1.32, 4.8, 0.18, "gunmetal")
    p.add_beveled_box_z(-1.18, -2.35, -4.6, 1.18, -1.25, -1.2, 0.12, "phosphate")
    p.add_box(1.02, -0.05, -2.8, 1.20, 0.85, 0.8, "cavity")
    # Slim M-LOK tan handguard
    p.add_beveled_box_z(-1.08, -1.18, -16.8, 1.08, 1.18, -5.0, 0.22, "polymer_tan")
    add_rail_slots(p, 1.08, -0.52, 0.25, -16.0, -6.2, n_slots=6)
    # Continuous full-length top Picatinny rail + iron sights
    add_pic_rail(p, 0.66, 1.24, 1.72, -16.4, 4.4, base_mat="gunmetal", tooth_mat="phosphate")
    add_iron_sights(p, 1.68, 3.6, -15.6, height=0.80, mat="phosphate", hooded=False)
    # Grip + open trigger guard + collapsible tan stock
    add_ergo_grip(p, z_top=2.4, y_top=-1.45, length=5.0, rake=1.65, width=1.28, depth=2.0, mat="polymer_tan", cap_mat="rubber")
    add_trigger_guard_std(p, z_front=-1.1, z_back=2.1, y_top=-1.48, depth=1.78, mat="phosphate")
    add_stock_ar(p, z_front=4.6, y_top=0.82, length=10.6, mat="polymer_tan", tube_mat="gunmetal")
    return p


def _lm191_barrel() -> MeshPart:
    p = MeshPart("lm191_barrel")
    add_barrel_detailed(p, y=0.35, z_start=0.0, z_end=-14.2, r_base=0.52, r_muzzle=0.40, mat="blued_steel", muzzle="flash_hider")
    return p


def _lm191_mag() -> MeshPart:
    p = MeshPart("lm191_mag")
    add_curved_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=2.45, width=1.16, curve=1.25, mat="polymer_tan", rib_mat="gunmetal")
    return p


def _nv338_action() -> MeshPart:
    p = MeshPart("nv338_action")
    # Nordic precision tubular bolt action inside minimalist gunmetal aluminum chassis
    p.add_oct_cyl_z(0.0, 0.32, -5.8, 5.6, 1.28, 1.28, "blued_steel", segs=16, cap0=True, cap1=True)
    p.add_box(1.12, -0.18, -3.2, 1.32, 0.88, 1.4, "cavity")
    p.add_oct_cyl_z(0.55, 0.32, -2.9, 1.2, 0.60, 0.60, "steel", segs=12)
    # Swept stainless bolt handle & teardrop knob
    p.add_box(0.85, 0.05, 1.6, 2.05, 0.42, 2.1, "steel")
    p.add_oct_cyl_z(2.12, 0.22, 1.5, 2.2, 0.38, 0.38, "rubber", segs=10)
    # Sleek aluminum chassis forend with M-LOK slots
    p.add_beveled_box_z(-1.26, -1.78, -16.8, 1.26, -0.15, 5.4, 0.22, "gunmetal")
    add_rail_slots(p, 1.26, -1.25, -0.58, -16.0, -5.8, n_slots=6)
    # Full Picatinny optic rail & backup irons
    add_pic_rail(p, 0.78, 1.46, 1.96, -16.0, 5.2, base_mat="phosphate", tooth_mat="steel")
    add_iron_sights(p, 1.92, 4.4, -15.2, height=0.80, mat="phosphate", hooded=False)
    # Folding skeleton chassis stock
    add_stock_skeleton(p, z_front=5.2, y_top=0.82, length=11.4, mat="gunmetal")
    add_ergo_grip(p, z_top=2.8, y_top=-1.70, length=5.2, rake=1.45, width=1.34, depth=2.0, mat="rubber")
    add_trigger_guard_std(p, z_front=-0.8, z_back=2.5, y_top=-1.72, depth=1.85, mat="phosphate")
    add_bipod_folded(p, z_mount=-15.2, y_mount=-1.78, mat="phosphate")
    return p


def _nv338_barrel() -> MeshPart:
    p = MeshPart("nv338_barrel")
    add_barrel_detailed(p, y=0.35, z_start=0.0, z_end=-24.5, r_base=0.88, r_muzzle=0.66, mat="steel", segs=16, fluted=True, muzzle="brake")
    return p


def _nv338_mag() -> MeshPart:
    p = MeshPart("nv338_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=4.6, depth=3.6, width=1.38, mat="phosphate", accent_mat="gunmetal")
    return p


def _br338_action() -> MeshPart:
    p = MeshPart("br338_action")
    # Classic Bramwell heavy walnut Monte Carlo precision rifle
    p.add_oct_cyl_z(0.0, 0.35, -5.6, 5.4, 1.24, 1.24, "blued_steel", segs=16, cap0=True, cap1=True)
    p.add_box(1.10, -0.15, -3.0, 1.28, 0.85, 1.2, "cavity")
    p.add_oct_cyl_z(0.50, 0.35, -2.8, 1.0, 0.56, 0.56, "steel", segs=12)
    p.add_box(0.85, 0.08, 1.5, 1.98, 0.42, 2.0, "steel")
    # Full deep walnut Monte Carlo chassis stock with forend tip
    p.add_beveled_box_z(-1.28, -1.85, -15.4, 1.28, 0.15, 5.4, 0.28, "wood")
    p.add_beveled_box_z(-1.18, -1.55, -16.8, 1.18, 0.08, -15.2, 0.22, "rubber")
    add_stock_wood(p, z_front=4.8, y_top=0.65, length=12.4, drop=1.45, width=1.96, mat="wood", butt_mat="rubber", cheek_riser=True)
    add_pic_rail(p, 0.72, 1.44, 1.90, -5.0, 4.8, base_mat="blued_steel", tooth_mat="gunmetal")
    add_iron_sights(p, 1.86, 4.0, -4.4, height=0.78, mat="blued_steel", hooded=False)
    add_trigger_guard_std(p, z_front=-0.2, z_back=3.2, y_top=-1.75, depth=1.78, mat="blued_steel", trig_mat="brass")
    return p


def _br338_barrel() -> MeshPart:
    p = MeshPart("br338_barrel")
    add_barrel_detailed(p, y=0.38, z_start=0.0, z_end=-25.5, r_base=0.92, r_muzzle=0.68, mat="steel", segs=16, fluted=True, muzzle="brake")
    return p


def _br338_mag() -> MeshPart:
    p = MeshPart("br338_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=3.8, depth=3.5, width=1.32, mat="blued_steel", accent_mat="gunmetal")
    return p


def _ha338_receiver() -> MeshPart:
    p = MeshPart("ha338_receiver")
    # Semi-auto billet .338 DMR in FDE + gunmetal
    p.add_beveled_box_z(-1.32, -1.68, -6.2, 1.32, 1.56, 5.6, 0.22, "polymer_fde")
    p.add_box(1.18, 0.05, -3.2, 1.40, 1.05, 1.6, "cavity")
    p.add_box(0.95, 0.12, -2.8, 1.32, 0.90, 0.2, "steel")
    # Long octagonal free-float DMR handguard
    p.add_beveled_box_z(-1.26, -1.28, -20.4, 1.26, 1.42, -5.8, 0.30, "gunmetal")
    add_rail_slots(p, 1.26, -0.58, 0.32, -19.5, -6.8, n_slots=7)
    add_pic_rail(p, 0.78, 1.40, 1.92, -20.0, 5.2, base_mat="phosphate", tooth_mat="gunmetal")
    add_iron_sights(p, 1.88, 4.4, -19.2, height=0.82, mat="phosphate", hooded=False)
    add_stock_precision(p, z_front=5.4, y_top=1.08, length=11.8, mat="polymer_fde", accent_mat="gunmetal")
    add_ergo_grip(p, z_top=3.2, y_top=-1.58, length=5.2, rake=1.65, width=1.36, depth=2.08, mat="rubber", panel_mat="polymer_fde")
    add_trigger_guard_std(p, z_front=-0.4, z_back=2.9, y_top=-1.60, depth=1.82, mat="phosphate")
    add_bipod_folded(p, z_mount=-18.8, y_mount=-1.30, mat="phosphate")
    return p


def _ha338_barrel() -> MeshPart:
    p = MeshPart("ha338_barrel")
    add_barrel_detailed(p, y=0.32, z_start=0.0, z_end=-23.5, r_base=0.86, r_muzzle=0.64, mat="blued_steel", segs=16, fluted=True, muzzle="brake")
    return p


def _ha338_mag() -> MeshPart:
    p = MeshPart("ha338_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=5.4, depth=3.8, width=1.42, mat="gunmetal", accent_mat="phosphate")
    return p


GUNS = [
    {
        "id": "lm88", "brand": "LONGMEN", "name": "LM-88",
        "caliber": "5.8x42", "caliber_label": "5.8×42mm",
        "modes": ["semi"], "reload": 52, "durability": 5400, "reliability": 1.4,
        "stats": {"ergonomics": 42, "vertical_recoil": 115, "horizontal_recoil": 195, "rpm": 420, "noise": 82, "weight": 4.2, "accuracy": 1.05, "velocity": 950},
        "mag_capacity": 10, "mag_weight": 0.18, "sight": (0.0, 2.28, 3.0),
        "parts": {
            "lm88_receiver": {"builder": _lm88_receiver, "role": "root", "title": "LM-88 Bullpup Receiver"},
            "lm88_barrel": {"builder": _lm88_barrel, "role": "barrel", "offset": (0.0, 0.0, -13.0), "title": "LM-88 Heavy Barrel"},
            "lm88_mag": {"builder": _lm88_mag, "role": "mag", "offset": (0.0, -1.7, 7.2), "title": "LM-88 10rd Magazine"},
        },
    },
    {
        "id": "lm191", "brand": "LONGMEN", "name": "LM-191",
        "caliber": "5.8x42", "caliber_label": "5.8×42mm",
        "modes": ["auto", "semi"], "reload": 46, "durability": 5200, "reliability": 1.3,
        "stats": {"ergonomics": 52, "vertical_recoil": 94, "horizontal_recoil": 215, "rpm": 750, "noise": 76, "weight": 3.2, "accuracy": 1.45, "velocity": 900},
        "mag_capacity": 30, "mag_weight": 0.14, "sight": (0.0, 2.15, 3.6),
        "parts": {
            "lm191_receiver": {"builder": _lm191_receiver, "role": "root", "title": "LM-191 Receiver"},
            "lm191_barrel": {"builder": _lm191_barrel, "role": "barrel", "offset": (0.0, 0.0, -16.4), "title": "LM-191 Barrel"},
            "lm191_mag": {"builder": _lm191_mag, "role": "mag", "offset": (0.0, -2.0, -2.9), "title": "LM-191 Magazine"},
        },
    },
    {
        "id": "nv338", "brand": "NORDVIK", "name": "NV-338",
        "caliber": ".338", "caliber_label": ".338 Lapua",
        "modes": ["bolt"], "reload": 58, "durability": 3200, "reliability": 1.6, "cycle": 22,
        "stats": {"ergonomics": 24, "vertical_recoil": 350, "horizontal_recoil": 155, "rpm": 120, "noise": 98, "weight": 6.4, "accuracy": 0.52, "velocity": 910},
        "mag_capacity": 5, "mag_weight": 0.32, "sight": (0.0, 2.40, 4.4),
        "parts": {
            "nv338_action": {"builder": _nv338_action, "role": "root", "title": "NV-338 Folding Chassis"},
            "nv338_barrel": {"builder": _nv338_barrel, "role": "barrel", "offset": (0.0, 0.0, -5.6), "title": "NV-338 Fluted Barrel"},
            "nv338_mag": {"builder": _nv338_mag, "role": "mag", "offset": (0.0, -1.7, -2.5), "title": "NV-338 Magazine"},
        },
    },
    {
        "id": "br338", "brand": "BRAMWELL ARMS", "name": "BR-338",
        "caliber": ".338", "caliber_label": ".338 Lapua",
        "modes": ["bolt"], "reload": 62, "durability": 3800, "reliability": 1.7, "cycle": 24,
        "stats": {"ergonomics": 28, "vertical_recoil": 340, "horizontal_recoil": 145, "rpm": 110, "noise": 96, "weight": 6.1, "accuracy": 0.55, "velocity": 900},
        "mag_capacity": 5, "mag_weight": 0.30, "sight": (0.0, 2.32, 4.0),
        "parts": {
            "br338_action": {"builder": _br338_action, "role": "root", "title": "BR-338 Walnut Stock"},
            "br338_barrel": {"builder": _br338_barrel, "role": "barrel", "offset": (0.0, 0.0, -5.4), "title": "BR-338 Stainless Barrel"},
            "br338_mag": {"builder": _br338_mag, "role": "mag", "offset": (0.0, -1.75, -2.4), "title": "BR-338 Magazine"},
        },
    },
    {
        "id": "ha338", "brand": "HALCYON ORDNANCE", "name": "HA-338",
        "caliber": ".338", "caliber_label": ".338 Lapua",
        "modes": ["semi"], "reload": 60, "durability": 3000, "reliability": 1.3,
        "stats": {"ergonomics": 22, "vertical_recoil": 360, "horizontal_recoil": 180, "rpm": 260, "noise": 100, "weight": 6.8, "accuracy": 0.65, "velocity": 890},
        "mag_capacity": 10, "mag_weight": 0.44, "sight": (0.0, 2.36, 4.4),
        "parts": {
            "ha338_receiver": {"builder": _ha338_receiver, "role": "root", "title": "HA-338 Billet Receiver"},
            "ha338_barrel": {"builder": _ha338_barrel, "role": "barrel", "offset": (0.0, 0.0, -6.0), "title": "HA-338 Fluted Barrel"},
            "ha338_mag": {"builder": _ha338_mag, "role": "mag", "offset": (0.0, -1.65, -2.9), "title": "HA-338 10rd Magazine"},
        },
    },
]


if __name__ == "__main__":
    register_gun_batch("batch_a2", GUNS)
