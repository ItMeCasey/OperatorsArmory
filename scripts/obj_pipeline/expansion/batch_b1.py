"""Phase B — Batch B1 (8 guns):
5.45x39mm:  zk74, zk74u, sk74, vl74
7.62x54mmR: vl63, zr91, sk54, kw54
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
from obj_pipeline.expansion.archetypes import (
    build_ak_pattern,
    build_bolt_rifle_pattern,
    build_bullpup_pattern,
    make_gun_def,
)
from obj_pipeline.expansion.primitives import (
    add_barrel_detailed,
    add_belt_box,
    add_bipod_folded,
    add_box_mag,
    add_ergo_grip,
    add_iron_sights,
    add_open_loop_x,
    add_pic_rail,
    add_stock_thumbhole,
    add_stock_wood,
    add_trigger_guard_std,
)


def _svd_vl63():
    def rec():
        p = MeshPart("vl63_rec")
        p.add_beveled_box_z(-1.02, -0.98, -5.8, 1.02, 1.24, 5.2, 0.14, "phosphate")
        p.add_beveled_box_z(-0.96, 0.94, -5.4, 0.96, 1.62, 5.0, 0.22, "gunmetal")
        p.add_box(0.88, 0.22, -2.2, 1.06, 0.98, 1.2, "cavity")
        p.add_oct_cyl_z(1.36, 0.62, -1.6, -1.1, 0.22, 0.22, "steel", segs=8)
        # Long slotted wood SVD handguard
        p.add_beveled_box_z(-1.08, -0.88, -16.8, 1.08, 0.85, -5.6, 0.20, "wood")
        for zs in (-15.4, -13.4, -11.4, -9.4, -7.4):
            p.add_box(-1.12, -0.25, zs, -0.92, 0.45, zs + 1.1, "cavity")
            p.add_box(0.92, -0.25, zs, 1.12, 0.45, zs + 1.1, "cavity")
        add_iron_sights(p, 1.60, 3.6, -16.0, height=0.76, mat="phosphate", hooded=False)
        add_stock_thumbhole(p, z_front=4.8, y_top=0.88, length=12.6, mat="wood", butt_mat="rubber")
        add_trigger_guard_std(p, z_front=-0.8, z_back=2.4, y_top=-0.98, depth=1.78, mat="phosphate")
        return p

    def brl():
        p = MeshPart("vl63_brl")
        add_barrel_detailed(p, y=0.35, z_start=0.0, z_end=-21.5, r_base=0.56, r_muzzle=0.44, mat="blued_steel", segs=14, muzzle="flash_hider")
        return p

    def mag():
        p = MeshPart("vl63_mag")
        add_box_mag(p, z_top=0.0, y_top=0.0, height=4.4, depth=3.2, width=1.18, mat="phosphate", accent_mat="gunmetal")
        return p

    return rec, brl, mag, (0.0, 0.0, -5.8), (0.0, -0.98, -2.8), (0.0, 2.02, 3.6)


def _pkm_sk54():
    def rec():
        p = MeshPart("sk54_rec")
        p.add_beveled_box_z(-1.38, -1.48, -8.2, 1.38, 1.56, 6.2, 0.20, "phosphate")
        p.add_beveled_box_z(-1.32, 1.18, -7.8, 1.32, 2.05, 5.8, 0.22, "gunmetal")
        # Stamped feed-cover stiffening ribs, rear hinge latch & receiver reinforcement rivets
        for rz in (-5.6, -3.6, -1.6, 0.4, 2.4, 4.2):
            p.add_box(-1.26, 1.98, rz - 0.14, 1.26, 2.16, rz + 0.14, "phosphate")
        p.add_beveled_box_z(-0.56, 1.96, 4.6, 0.56, 2.38, 5.8, 0.10, "steel")
        for rz in (-6.8, -4.4, 1.6, 4.8):
            p.add_box(-1.46, -0.82, rz - 0.12, 1.46, -0.58, rz + 0.12, "steel")
        # Ejection port & heavy reciprocating charging handle knob
        p.add_box(1.24, 0.15, -3.2, 1.46, 1.05, 1.8, "cavity")
        p.add_oct_cyl_z(1.62, 0.56, -1.2, -0.5, 0.26, 0.26, "steel", segs=10)
        # Heavy top carry handle with rubber sleeve
        add_open_loop_x(p, [(-6.8, 1.98), (-6.2, 3.65), (-2.2, 3.65), (-1.6, 1.98)], -0.44, 0.44, "phosphate", half_w=0.20)
        p.add_oct_cyl_z(0.0, 3.65, -5.6, -2.8, 0.34, 0.34, "rubber", segs=10, cap0=True, cap1=True)
        add_iron_sights(p, 2.14, 4.6, -7.2, height=0.86, mat="phosphate", hooded=True)
        add_ergo_grip(p, z_top=3.2, y_top=-1.42, length=5.0, rake=1.65, width=1.34, depth=2.05, mat="wood", finger_grooves=False)
        add_trigger_guard_std(p, z_front=-0.4, z_back=2.9, y_top=-1.44, depth=1.84, mat="phosphate")
        add_stock_wood(p, z_front=5.8, y_top=0.88, length=12.2, drop=2.15, width=1.96, mat="wood", butt_mat="steel")
        add_bipod_folded(p, z_mount=-7.8, y_mount=-1.48, mat="phosphate")
        return p

    def brl():
        p = MeshPart("sk54_brl")
        add_barrel_detailed(p, y=0.38, z_start=0.0, z_end=-21.5, r_base=0.72, r_muzzle=0.56, mat="blued_steel", segs=16, fluted=True, muzzle="flash_hider")
        # Underbarrel PKM gas tube & gas regulator collar
        p.add_oct_cyl_z(0.0, -0.78, -14.8, -0.1, 0.38, 0.38, "phosphate", segs=12, cap0=True, cap1=True)
        p.add_beveled_box_z(-0.56, -1.24, -15.4, 0.56, 0.92, -14.2, 0.12, "phosphate")
        return p

    def mag():
        p = MeshPart("sk54_box")
        add_belt_box(p, z_c=0.0, y_top=0.0, height=5.8, width=4.6, depth=4.0, mat="od_green")
        return p

    return rec, brl, mag, (0.0, 0.0, -8.0), (0.0, -1.48, -3.2), (0.0, 2.48, 4.6)


GUNS = [
    # 5.45x39mm (4)
    make_gun_def("zk74", "ZARYA", "ZK-74", "5.45x39", "5.45×39mm", ["auto", "semi"], 48, 6200, 1.8,
                 {"ergonomics": 44, "vertical_recoil": 102, "horizontal_recoil": 240, "rpm": 650, "noise": 78, "weight": 3.3, "accuracy": 2.2, "velocity": 880},
                 30, 0.24, *build_ak_pattern(hg_mat="wood", stock_kind="wood", grip_mat="bakelite", mag_mat="bakelite", barrel_len=14.8, muzzle="brake")),
    make_gun_def("zk74u", "ZARYA", "ZK-74U", "5.45x39", "5.45×39mm", ["auto", "semi"], 44, 6000, 1.8,
                 {"ergonomics": 58, "vertical_recoil": 112, "horizontal_recoil": 265, "rpm": 700, "noise": 84, "weight": 2.7, "accuracy": 3.1, "velocity": 735},
                 30, 0.24, *build_ak_pattern(hg_mat="wood", stock_kind="triangle", grip_mat="bakelite", mag_mat="bakelite", hg_len=5.0, barrel_len=8.4, muzzle="booster")),
    make_gun_def("sk74", "SOKOL MASH", "SK-74", "5.45x39", "5.45×39mm", ["auto", "semi"], 46, 5800, 1.7,
                 {"ergonomics": 52, "vertical_recoil": 92, "horizontal_recoil": 220, "rpm": 650, "noise": 76, "weight": 3.5, "accuracy": 1.9, "velocity": 890},
                 30, 0.22, *build_ak_pattern(body_mat="phosphate", cover_mat="phosphate", hg_mat="od_green", stock_kind="ar", stock_mat="od_green", grip_mat="rubber", mag_mat="phosphate", rail=True, barrel_len=14.6, muzzle="brake")),
    make_gun_def("vl74", "VOLGA", "VL-74", "5.45x39", "5.45×39mm", ["auto", "semi"], 50, 5600, 1.6,
                 {"ergonomics": 54, "vertical_recoil": 90, "horizontal_recoil": 210, "rpm": 650, "noise": 74, "weight": 3.2, "accuracy": 2.0, "velocity": 885},
                 30, 0.24, *build_bullpup_pattern(hull_mat="od_green", top_mat="phosphate", grip_mat="bakelite", mag_mat="bakelite", barrel_len=12.4, carry_handle=True)),
    # 7.62x54mmR (4)
    make_gun_def("vl63", "VOLGA", "VL-63", "7.62x54R", "7.62×54mmR", ["semi"], 52, 5200, 1.7,
                 {"ergonomics": 34, "vertical_recoil": 195, "horizontal_recoil": 240, "rpm": 320, "noise": 88, "weight": 4.3, "accuracy": 1.15, "velocity": 830},
                 10, 0.28, *_svd_vl63()),
    make_gun_def("zr91", "ZARYA", "ZR-91", "7.62x54R", "7.62×54mmR", ["bolt"], 58, 7200, 2.3,
                 {"ergonomics": 28, "vertical_recoil": 290, "horizontal_recoil": 160, "rpm": 95, "noise": 90, "weight": 4.1, "accuracy": 1.35, "velocity": 865},
                 5, 0.16, *build_bolt_rifle_pattern(stock_kind="wood", stock_mat="wood", barrel_mat="blued_steel", barrel_len=23.5, barrel_r=0.58, fluted=False, muzzle="crown", mag_height=2.1, fore_len=17.2),
                 cycle=22, root_suffix="action"),
    make_gun_def("sk54", "SOKOL MASH", "SK-54", "7.62x54R", "7.62×54mmR", ["auto"], 120, 9200, 1.8,
                 {"ergonomics": 12, "vertical_recoil": 155, "horizontal_recoil": 310, "rpm": 650, "noise": 94, "weight": 7.5, "accuracy": 2.2, "velocity": 825},
                 100, 2.4, *_pkm_sk54(), mag_suffix="box"),
    make_gun_def("kw54", "KORSAR WORKS", "KW-54", "7.62x54R", "7.62×54mmR", ["bolt"], 54, 5800, 2.0,
                 {"ergonomics": 42, "vertical_recoil": 320, "horizontal_recoil": 185, "rpm": 105, "noise": 96, "weight": 3.4, "accuracy": 2.1, "velocity": 790},
                 5, 0.16, *build_bolt_rifle_pattern(stock_kind="wood", stock_mat="bakelite", barrel_mat="blued_steel", barrel_len=13.5, barrel_r=0.56, fluted=False, muzzle="crown", mag_height=2.1, fore_len=10.2),
                 cycle=20, root_suffix="action"),
]


if __name__ == "__main__":
    register_gun_batch("batch_b1", GUNS)
