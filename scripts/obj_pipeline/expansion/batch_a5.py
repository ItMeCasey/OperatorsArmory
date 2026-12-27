"""Phase A — Batch A5 (6 guns):
- zk47u (Zarya ZK-47U,       7.62x39mm) Compact Krinkov Carbine
- sk762 (Sokol Mash SK-762,  7.62x39mm) RPK-Style Heavy Squad Rifle
- zr15  (Zarya ZR-15,        7.62x39mm) Wood Semi-Auto Carbine (SKS-style)
- vl9   (Volga VL-9,         9x39mm)    Skeleton-Stock Marksman Rifle (VSS-style)
- sk9   (Sokol Mash SK-9,    9x39mm)    Bullpup Assault Rifle (Groza-style)
- kw9   (Korsar Works KW-9,  9x39mm)    Compact Side-Folding Carbine (9A-91-style)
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
    add_drum_mag,
    add_ergo_grip,
    add_iron_sights,
    add_open_loop_x,
    add_pic_rail,
    add_stock_bullpup_tail,
    add_stock_thumbhole,
    add_stock_triangle,
    add_stock_wood,
    add_trigger_guard_std,
)


def _zk47u_receiver() -> MeshPart:
    p = MeshPart("zk47u_receiver")
    # Classic stamped-steel short AK Krinkov receiver
    p.add_beveled_box_z(-1.08, -1.05, -5.6, 1.08, 1.25, 5.4, 0.14, "blued_steel")
    p.add_beveled_box_z(-1.02, 0.95, -5.2, 1.02, 1.72, 5.2, 0.22, "gunmetal")  # ribbed dust cover
    p.add_box(0.96, 0.25, -2.2, 1.16, 1.05, 1.2, "cavity")
    p.add_oct_cyl_z(1.42, 0.65, -1.6, -1.1, 0.24, 0.24, "steel", segs=8)  # charging handle
    # Short wood Krinkov handguards
    p.add_beveled_box_z(-1.12, -0.92, -10.8, 1.12, 0.42, -5.4, 0.20, "wood")
    p.add_beveled_box_z(-1.02, 0.45, -10.4, 1.02, 1.38, -5.4, 0.18, "wood")
    add_iron_sights(p, 1.65, 3.8, -10.2, height=0.82, mat="phosphate", hooded=True)
    # Bakelite grip + stamped triangle folding stock
    add_ergo_grip(p, z_top=2.4, y_top=-1.02, length=4.9, rake=1.55, width=1.24, depth=1.95, mat="bakelite", finger_grooves=False)
    add_trigger_guard_std(p, z_front=-0.8, z_back=2.1, y_top=-1.02, depth=1.78, mat="blued_steel")
    add_stock_triangle(p, z_front=5.2, y_top=1.08, length=9.6, mat="phosphate")
    return p


def _zk47u_barrel() -> MeshPart:
    p = MeshPart("zk47u_barrel")
    add_barrel_detailed(p, y=0.22, z_start=0.0, z_end=-7.4, r_base=0.46, r_muzzle=0.42, mat="blued_steel", muzzle="booster", muzzle_mat="phosphate")
    return p


def _zk47u_mag() -> MeshPart:
    p = MeshPart("zk47u_mag")
    add_curved_mag(p, z_top=0.0, y_top=0.0, height=6.4, depth=2.65, width=1.22, curve=2.15, mat="bakelite", rib_mat="phosphate", n_segs=6)
    return p


def _sk762_receiver() -> MeshPart:
    p = MeshPart("sk762_receiver")
    # Heavy RPK-style stamped squad rifle
    p.add_beveled_box_z(-1.14, -1.12, -6.2, 1.14, 1.32, 5.8, 0.16, "blued_steel")
    p.add_beveled_box_z(-1.08, 1.02, -5.8, 1.08, 1.82, 5.6, 0.24, "gunmetal")
    p.add_box(1.02, 0.28, -2.4, 1.22, 1.12, 1.4, "cavity")
    p.add_oct_cyl_z(1.48, 0.68, -1.6, -1.1, 0.26, 0.26, "steel", segs=8)
    # Thick wood squad rifle handguard + gas tube
    p.add_beveled_box_z(-1.24, -1.05, -13.6, 1.24, 0.48, -5.8, 0.22, "wood")
    p.add_oct_cyl_z(0.0, 1.15, -13.6, -5.6, 0.48, 0.48, "blued_steel", segs=12)
    add_iron_sights(p, 1.78, 3.8, -12.6, height=0.88, mat="phosphate", hooded=True)
    add_ergo_grip(p, z_top=2.8, y_top=-1.08, length=5.0, rake=1.65, width=1.28, depth=2.0, mat="bakelite")
    add_trigger_guard_std(p, z_front=-0.8, z_back=2.4, y_top=-1.08, depth=1.82, mat="blued_steel")
    # Clubfoot RPK walnut stock
    add_stock_wood(p, z_front=5.6, y_top=0.88, length=11.8, drop=2.15, width=1.92, mat="wood", butt_mat="steel")
    add_bipod_folded(p, z_mount=-12.8, y_mount=-0.92, mat="phosphate")
    return p


def _sk762_barrel() -> MeshPart:
    p = MeshPart("sk762_barrel")
    add_barrel_detailed(p, y=0.28, z_start=0.0, z_end=-19.5, r_base=0.64, r_muzzle=0.52, mat="blued_steel", segs=14, muzzle="flash_hider")
    # Front sight tower welded cleanly onto barrel
    p.add_beveled_box_z(-0.34, 0.72, -18.2, 0.34, 1.62, -17.1, 0.06, "phosphate")
    p.add_box(-0.08, 1.56, -17.8, 0.08, 2.08, -17.45, "steel")
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * 0.28, s * 0.42))
        p.add_box(x0, 1.56, -17.9, x1, 2.18, -17.35, "phosphate")
    return p


def _sk762_mag() -> MeshPart:
    p = MeshPart("sk762_mag")
    add_drum_mag(p, z_c=0.0, y_c=-3.4, radius=2.75, thickness=2.65, mat="phosphate", accent_mat="gunmetal")
    return p


def _zr15_receiver() -> MeshPart:
    p = MeshPart("zr15_receiver")
    # Classic SKS-style full-walnut semi-auto carbine
    p.add_beveled_box_z(-1.02, -0.95, -5.2, 1.02, 1.18, 4.8, 0.16, "blued_steel")
    p.add_box(0.88, 0.25, -2.4, 1.08, 1.08, 1.6, "cavity")
    p.add_box(0.62, 0.35, -2.0, 0.98, 0.96, 1.0, "steel")  # gleaming bolt carrier
    # Long smooth continuous walnut stock & forend
    p.add_beveled_box_z(-1.12, -1.25, -16.8, 1.12, 0.25, 4.8, 0.26, "wood")
    add_stock_wood(p, z_front=4.2, y_top=0.45, length=12.4, drop=2.25, width=1.78, mat="wood", butt_mat="steel")
    add_trigger_guard_std(p, z_front=-0.2, z_back=3.2, y_top=-1.18, depth=1.72, mat="blued_steel")
    add_iron_sights(p, 1.18, 1.4, -20.6, height=0.78, mat="blued_steel", hooded=True)
    return p


def _zr15_barrel() -> MeshPart:
    p = MeshPart("zr15_barrel")
    add_barrel_detailed(p, y=0.52, z_start=0.0, z_end=-18.5, r_base=0.48, r_muzzle=0.38, mat="blued_steel", segs=14, muzzle="crown")
    return p


def _zr15_mag() -> MeshPart:
    p = MeshPart("zr15_mag")
    # Flush internal 10rd hinged box mag
    add_box_mag(p, z_top=0.0, y_top=0.0, height=2.1, depth=3.2, width=1.18, mat="blued_steel", accent_mat="gunmetal")
    return p


def _vl9_receiver() -> MeshPart:
    p = MeshPart("vl9_receiver")
    # Iconic VSS Vintorez silhouette: thumbhole walnut stock + milled receiver + integral can
    p.add_beveled_box_z(-1.02, -0.95, -5.8, 1.02, 1.18, 4.8, 0.14, "phosphate")
    p.add_beveled_box_z(-0.96, 0.92, -5.4, 0.96, 1.56, 4.6, 0.22, "gunmetal")
    # Milled receiver side lightening panels & rivet pins
    p.add_box(-1.06, -0.45, -4.4, -0.98, 0.15, -1.6, "cavity")
    p.add_box(0.98, -0.45, -4.4, 1.06, 0.15, -1.6, "cavity")
    for rz in (-4.8, 3.6):
        p.add_box(-1.08, -0.58, rz - 0.10, 1.08, -0.38, rz + 0.10, "steel")
    # Ejection port with steel bolt carrier & charging handle knob
    p.add_box(0.88, 0.22, -2.2, 1.06, 0.96, 1.1, "cavity")
    p.add_box(0.92, 0.30, -1.9, 1.12, 0.82, -0.3, "steel")
    p.add_oct_cyl_z(1.28, 0.56, -1.4, -0.9, 0.20, 0.20, "steel", segs=8)
    # Dust-cover stiffening ribs & AK-style sweeping safety selector
    for rz in (0.6, 1.8, 3.0):
        p.add_box(-0.98, 1.10, rz - 0.12, 0.98, 1.38, rz + 0.12, "phosphate")
    p.add_prism_x([(-0.4, -0.22), (3.4, 0.12), (3.4, 0.48), (-0.4, 0.14)], 1.02, 1.16, "steel")
    # Side rail optic dovetail
    p.add_beveled_box_z(-1.18, 0.05, -1.6, -1.00, 0.65, 3.2, 0.06, "gunmetal")
    add_iron_sights(p, 1.54, 3.4, -17.5, height=0.72, mat="phosphate", hooded=True)
    add_stock_thumbhole(p, z_front=4.4, y_top=0.88, length=12.4, mat="wood", butt_mat="rubber")
    add_trigger_guard_std(p, z_front=-0.8, z_back=2.4, y_top=-0.95, depth=1.72, mat="phosphate")
    return p


def _vl9_barrel() -> MeshPart:
    p = MeshPart("vl9_barrel")
    add_barrel_detailed(p, y=0.35, z_start=0.0, z_end=-14.6, r_base=0.92, r_muzzle=0.92, mat="phosphate", segs=16, muzzle="crown")
    # Machined suppressor expansion rings & front mounting collar
    p.add_oct_cyl_z(0.0, 0.35, -0.9, 0.1, 0.98, 0.98, "blued_steel", segs=16, cap0=True, cap1=True)
    for z in (-3.8, -7.2, -10.6, -13.6):
        p.add_oct_cyl_z(0.0, 0.35, z - 0.16, z + 0.16, 0.96, 0.96, "gunmetal", segs=16, cap0=True, cap1=True)
    return p


def _vl9_mag() -> MeshPart:
    p = MeshPart("vl9_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=4.4, depth=2.35, width=1.12, cant=-0.45, mat="bakelite", accent_mat="phosphate")
    return p


def _sk9_receiver() -> MeshPart:
    p = MeshPart("sk9_receiver")
    # Groza-style bullpup 9x39mm assault rifle with OD hull, tall carry handle & sculpted tail
    p.add_beveled_box_z(-1.12, -1.45, -5.8, 1.12, 1.32, 5.6, 0.20, "od_green")
    p.add_box(1.02, 0.15, 2.2, 1.20, 0.98, 5.0, "cavity")
    add_open_loop_x(p, [(-5.0, 1.30), (-4.2, 3.25), (4.6, 3.25), (5.4, 1.30)], -0.46, 0.46, "phosphate", half_w=0.20)
    add_iron_sights(p, 3.35, 4.0, -3.6, height=0.72, mat="phosphate", hooded=True)
    add_stock_bullpup_tail(p, z_front=5.4, y_top=1.30, y_bot=-1.42, length=3.0, width=2.22, mat="od_green", butt_mat="rubber", cheek_mat="rubber")
    # Angled bullpup magwell skirt guiding forward-curved magazine cleanly
    p.add_prism_x([(3.2, -1.35), (6.0, -1.35), (5.7, -2.02), (2.9, -2.02)], -0.88, 0.88, "phosphate")
    add_ergo_grip(p, z_top=-2.0, y_top=-1.40, length=4.9, rake=1.35, width=1.24, depth=1.92, mat="bakelite", finger_grooves=False)
    add_trigger_guard_std(p, z_front=-5.2, z_back=-1.8, y_top=-1.42, depth=1.78, mat="phosphate")
    return p


def _sk9_barrel() -> MeshPart:
    p = MeshPart("sk9_barrel")
    add_barrel_detailed(p, y=0.25, z_start=0.0, z_end=-7.8, r_base=0.86, r_muzzle=0.86, mat="phosphate", segs=16, muzzle="crown")
    return p


def _sk9_mag() -> MeshPart:
    p = MeshPart("sk9_mag")
    add_curved_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=2.35, width=1.16, curve=1.45, mat="phosphate", rib_mat="gunmetal")
    return p


def _kw9_receiver() -> MeshPart:
    p = MeshPart("kw9_receiver")
    # Compact 9A-91 style militia/spec-ops carbine with sculpted stamped detail
    p.add_beveled_box_z(-1.02, -1.05, -5.8, 1.02, 1.25, 4.6, 0.14, "phosphate")
    # Raised dust-cover ridge & receiver rivets
    p.add_beveled_box_z(-0.88, 1.05, -5.4, 0.88, 1.48, 4.2, 0.14, "gunmetal")
    for rz in (-4.8, -0.4, 3.6):
        p.add_box(-1.08, -0.58, rz - 0.10, 1.08, -0.38, rz + 0.10, "steel")
    # Ribbed polymer handguard with side cooling vents & front steel retainer band
    p.add_beveled_box_z(-0.98, -0.82, -10.8, 0.98, 0.98, -5.6, 0.16, "rubber")
    for zs in (-9.8, -8.4, -7.0):
        p.add_box(-1.02, -0.32, zs, -0.90, 0.36, zs + 0.72, "cavity")
        p.add_box(0.90, -0.32, zs, 1.02, 0.36, zs + 0.72, "cavity")
    p.add_beveled_box_z(-1.02, -0.86, -10.95, 1.02, 1.02, -10.45, 0.10, "phosphate")
    # Ejection port + exposed steel bolt handle
    p.add_box(0.94, 0.18, -2.4, 1.12, 0.92, 0.8, "cavity")
    p.add_oct_cyl_z(1.26, 0.56, -1.5, -1.0, 0.20, 0.20, "steel", segs=8)
    add_iron_sights(p, 1.46, 3.6, -10.2, height=0.72, mat="phosphate", hooded=True)
    add_ergo_grip(p, z_top=1.8, y_top=-1.00, length=4.8, rake=1.48, width=1.22, depth=1.92, mat="rubber", finger_grooves=True)
    add_trigger_guard_std(p, z_front=-1.4, z_back=1.6, y_top=-1.02, depth=1.72, mat="phosphate")
    # Top-folding wire stock with hinge knuckle & rubberized rear buttpad
    p.add_beveled_box_z(-0.78, 0.42, 4.4, 0.78, 1.18, 5.15, 0.12, "blued_steel")
    add_open_loop_x(p, [(4.6, 0.85), (12.8, 0.85), (12.8, -1.85), (11.8, -1.85)], -0.32, 0.32, "steel", half_w=0.18)
    p.add_beveled_box_z(-0.56, -2.02, 12.68, 0.56, 1.02, 13.18, 0.10, "rubber")
    return p


def _kw9_barrel() -> MeshPart:
    p = MeshPart("kw9_barrel")
    add_barrel_detailed(p, y=0.22, z_start=0.0, z_end=-7.2, r_base=0.72, r_muzzle=0.72, mat="gunmetal", segs=16, muzzle="crown")
    p.add_oct_cyl_z(0.0, 0.22, -4.6, -4.1, 0.78, 0.78, "phosphate", segs=16, cap0=True, cap1=True)
    return p


def _kw9_mag() -> MeshPart:
    p = MeshPart("kw9_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=2.15, width=1.08, mat="phosphate", accent_mat="gunmetal")
    return p


GUNS = [
    {
        "id": "zk47u", "brand": "ZARYA", "name": "ZK-47U",
        "caliber": "7.62x39", "caliber_label": "7.62×39mm",
        "modes": ["auto", "semi"], "reload": 46, "durability": 6400, "reliability": 1.9,
        "stats": {"ergonomics": 56, "vertical_recoil": 135, "horizontal_recoil": 310, "rpm": 680, "noise": 88, "weight": 2.8, "accuracy": 3.4, "velocity": 650},
        "mag_capacity": 30, "mag_weight": 0.32, "sight": (0.0, 2.08, 3.8),
        "parts": {
            "zk47u_receiver": {"builder": _zk47u_receiver, "role": "root", "title": "ZK-47U Stamped Receiver"},
            "zk47u_barrel": {"builder": _zk47u_barrel, "role": "barrel", "offset": (0.0, 0.0, -5.6), "title": "ZK-47U Short Barrel"},
            "zk47u_mag": {"builder": _zk47u_mag, "role": "mag", "offset": (0.0, -1.0, -2.6), "title": "ZK-47U Bakelite Magazine"},
        },
    },
    {
        "id": "sk762", "brand": "SOKOL MASH", "name": "SK-762",
        "caliber": "7.62x39", "caliber_label": "7.62×39mm",
        "modes": ["auto", "semi"], "reload": 64, "durability": 7800, "reliability": 2.1,
        "stats": {"ergonomics": 22, "vertical_recoil": 115, "horizontal_recoil": 285, "rpm": 600, "noise": 86, "weight": 4.9, "accuracy": 2.1, "velocity": 745},
        "mag_capacity": 75, "mag_weight": 1.05, "sight": (0.0, 2.22, 3.8),
        "parts": {
            "sk762_receiver": {"builder": _sk762_receiver, "role": "root", "title": "SK-762 Squad Receiver"},
            "sk762_barrel": {"builder": _sk762_barrel, "role": "barrel", "offset": (0.0, 0.0, -6.2), "title": "SK-762 Heavy Barrel"},
            "sk762_mag": {"builder": _sk762_mag, "role": "mag", "offset": (0.0, -1.1, -2.8), "title": "SK-762 75rd Drum"},
        },
    },
    {
        "id": "zr15", "brand": "ZARYA", "name": "ZR-15",
        "caliber": "7.62x39", "caliber_label": "7.62×39mm",
        "modes": ["semi"], "reload": 38, "durability": 7200, "reliability": 2.2,
        "stats": {"ergonomics": 46, "vertical_recoil": 120, "horizontal_recoil": 265, "rpm": 380, "noise": 80, "weight": 3.85, "accuracy": 2.2, "velocity": 735},
        "mag_capacity": 10, "mag_weight": 0.18, "sight": (0.0, 1.62, 1.4),
        "parts": {
            "zr15_receiver": {"builder": _zr15_receiver, "role": "root", "title": "ZR-15 Walnut Carbine"},
            "zr15_barrel": {"builder": _zr15_barrel, "role": "barrel", "offset": (0.0, 0.0, -5.2), "title": "ZR-15 Carbine Barrel"},
            "zr15_mag": {"builder": _zr15_mag, "role": "mag", "offset": (0.0, -1.2, -2.6), "title": "ZR-15 10rd Magazine"},
        },
    },
    {
        "id": "vl9", "brand": "VOLGA", "name": "VL-9",
        "caliber": "9x39", "caliber_label": "9×39mm",
        "modes": ["semi", "auto"], "reload": 48, "durability": 4800, "reliability": 1.6,
        "stats": {"ergonomics": 52, "vertical_recoil": 92, "horizontal_recoil": 200, "rpm": 650, "noise": 22, "weight": 2.6, "accuracy": 1.9, "velocity": 295},
        "mag_capacity": 10, "mag_weight": 0.18, "sight": (0.0, 1.96, 3.4),
        "parts": {
            "vl9_receiver": {"builder": _vl9_receiver, "role": "root", "title": "VL-9 Marksman Receiver"},
            "vl9_barrel": {"builder": _vl9_barrel, "role": "barrel", "offset": (0.0, 0.0, -5.8), "title": "VL-9 Integral Suppressor", "tags": ["suppressor"]},
            "vl9_mag": {"builder": _vl9_mag, "role": "mag", "offset": (0.0, -0.95, -2.8), "title": "VL-9 10rd Magazine"},
        },
    },
    {
        "id": "sk9", "brand": "SOKOL MASH", "name": "SK-9",
        "caliber": "9x39", "caliber_label": "9×39mm",
        "modes": ["auto", "semi"], "reload": 50, "durability": 4600, "reliability": 1.5,
        "stats": {"ergonomics": 56, "vertical_recoil": 98, "horizontal_recoil": 220, "rpm": 720, "noise": 28, "weight": 2.75, "accuracy": 2.4, "velocity": 290},
        "mag_capacity": 20, "mag_weight": 0.24, "sight": (0.0, 3.76, 4.4),
        "parts": {
            "sk9_receiver": {"builder": _sk9_receiver, "role": "root", "title": "SK-9 Bullpup Receiver"},
            "sk9_barrel": {"builder": _sk9_barrel, "role": "barrel", "offset": (0.0, 0.0, -5.8), "title": "SK-9 Suppressed Barrel", "tags": ["suppressor"]},
            "sk9_mag": {"builder": _sk9_mag, "role": "mag", "offset": (0.0, -1.9, 4.4), "title": "SK-9 20rd Magazine"},
        },
    },
    {
        "id": "kw9", "brand": "KORSAR WORKS", "name": "KW-9",
        "caliber": "9x39", "caliber_label": "9×39mm",
        "modes": ["auto", "semi"], "reload": 44, "durability": 4400, "reliability": 1.4,
        "stats": {"ergonomics": 68, "vertical_recoil": 108, "horizontal_recoil": 230, "rpm": 800, "noise": 36, "weight": 2.1, "accuracy": 2.8, "velocity": 280},
        "mag_capacity": 20, "mag_weight": 0.22, "sight": (0.0, 1.66, 3.8),
        "parts": {
            "kw9_receiver": {"builder": _kw9_receiver, "role": "root", "title": "KW-9 Compact Receiver"},
            "kw9_barrel": {"builder": _kw9_barrel, "role": "barrel", "offset": (0.0, 0.0, -5.8), "title": "KW-9 Shrouded Barrel"},
            "kw9_mag": {"builder": _kw9_mag, "role": "mag", "offset": (0.0, -1.0, -2.5), "title": "KW-9 20rd Magazine"},
        },
    },
]


if __name__ == "__main__":
    register_gun_batch("batch_a5", GUNS)
