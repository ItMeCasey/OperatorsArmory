"""Phase B — Batch B3 (8 guns):
.30-06:   ga06, rm06, br06, iw06
5.7x28mm: ha57, ek57, dh57, tg57
"""
from __future__ import annotations

import pathlib
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from obj_pipeline.expansion.engine import register_gun_batch
from obj_pipeline.expansion.archetypes import (
    build_ar_pattern,
    build_bolt_rifle_pattern,
    build_bullpup_pattern,
    build_pistol_pattern,
    make_gun_def,
)
from obj_pipeline.mesh import MeshPart
from obj_pipeline.expansion.primitives import (
    add_barrel_detailed,
    add_box_mag,
    add_iron_sights,
    add_open_loop_x,
    add_stock_wood,
    add_trigger_guard_std,
)


def _bar_br06():
    def rec():
        p = MeshPart("br06_rec")
        p.add_beveled_box_z(-1.18, -1.28, -5.8, 1.18, 1.38, 5.2, 0.18, "blued_steel")
        # Side machined lightening panels & receiver rivets
        p.add_box(-1.22, -0.68, -4.6, -1.12, 0.15, 2.8, "cavity")
        for rz in (-5.0, -0.2, 4.2):
            p.add_box(-1.26, -0.92, rz - 0.12, 1.26, -0.68, rz + 0.12, "steel")
        # Ejection port & chunky bolt handle
        p.add_box(1.06, 0.15, -2.4, 1.24, 1.05, 1.2, "cavity")
        p.add_oct_cyl_z(1.42, 0.56, -1.6, -1.0, 0.24, 0.24, "steel", segs=10)
        # Sculpted ribbed walnut BAR forend with twin steel barrel bands
        p.add_beveled_box_z(-1.26, -1.32, -15.6, 1.26, 0.35, -5.6, 0.26, "wood")
        for gz in (-14.2, -12.6, -11.0, -9.4, -7.8):
            p.add_box(-1.30, -0.96, gz - 0.18, 1.30, -0.24, gz + 0.18, "wood")
        for bz in (-15.0, -8.8):
            p.add_beveled_box_z(-1.32, -1.38, bz - 0.32, 1.32, 0.56, bz + 0.32, 0.12, "phosphate")
        # Top carry handle with contoured grip sleeve
        add_open_loop_x(p, [(-5.4, 1.36), (-4.8, 3.05), (-1.4, 3.05), (-0.8, 1.36)], -0.38, 0.38, "phosphate", half_w=0.18)
        p.add_oct_cyl_z(0.0, 3.05, -4.4, -1.8, 0.30, 0.30, "wood", segs=10, cap0=True, cap1=True)
        add_iron_sights(p, 1.36, 4.2, -5.2, height=0.80, mat="blued_steel", hooded=True)
        add_stock_wood(p, z_front=4.8, y_top=0.68, length=12.6, drop=2.25, width=1.92, mat="wood", butt_mat="steel")
        add_trigger_guard_std(p, z_front=-0.6, z_back=2.8, y_top=-1.24, depth=1.82, mat="blued_steel")
        return p

    def brl():
        p = MeshPart("br06_brl")
        add_barrel_detailed(p, y=0.35, z_start=0.0, z_end=-21.5, r_base=0.68, r_muzzle=0.54, mat="blued_steel", segs=14, muzzle="flash_hider")
        # Underbarrel BAR gas cylinder & regulator nut
        p.add_oct_cyl_z(0.0, -0.78, -14.2, -0.2, 0.36, 0.36, "phosphate", segs=10, cap0=True, cap1=True)
        p.add_beveled_box_z(-0.48, -1.16, -15.0, 0.48, 0.72, -13.9, 0.10, "phosphate")
        return p

    def mag():
        p = MeshPart("br06_mag")
        add_box_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=3.4, width=1.34, mat="blued_steel", accent_mat="gunmetal")
        return p

    return rec, brl, mag, (0.0, 0.0, -5.8), (0.0, -1.24, -2.6), (0.0, 1.84, 4.2)


def _garand_ga06():
    def rec():
        p = MeshPart("ga06_rec")
        p.add_beveled_box_z(-1.08, -1.12, -5.2, 1.08, 1.18, 4.6, 0.16, "phosphate")
        # Open-top receiver bridge, gleaming bolt & op-rod handle
        p.add_box(0.92, 0.25, -2.4, 1.12, 1.24, 1.8, "cavity")
        p.add_box(0.55, 0.35, -2.0, 0.96, 1.02, 0.8, "steel")
        p.add_oct_cyl_z(1.26, 0.38, -2.0, -1.4, 0.20, 0.20, "steel", segs=8)
        # Full walnut stock + upper handguard cover + twin steel barrel bands
        p.add_beveled_box_z(-1.16, -1.28, -16.8, 1.16, 0.42, -5.0, 0.26, "wood")
        p.add_beveled_box_z(-0.98, 0.38, -16.2, 0.98, 1.14, -5.2, 0.22, "wood")
        for bz in (-16.2, -10.4):
            p.add_beveled_box_z(-1.22, -1.34, bz - 0.28, 1.22, 1.18, bz + 0.28, 0.12, "phosphate")
        # Rear aperture sight ears + elevation knob
        p.add_oct_cyl_z(-0.94, 1.32, 3.0, 3.6, 0.22, 0.22, "steel", segs=10, cap0=True, cap1=True)
        add_stock_wood(p, z_front=4.2, y_top=0.45, length=12.6, drop=2.25, width=1.84, mat="wood", butt_mat="steel")
        add_trigger_guard_std(p, z_front=-0.2, z_back=3.2, y_top=-1.18, depth=1.75, mat="phosphate")
        add_iron_sights(p, 1.18, 3.4, -16.0, height=0.76, mat="phosphate", hooded=True)
        return p

    def brl():
        p = MeshPart("ga06_brl")
        add_barrel_detailed(p, y=0.48, z_start=0.0, z_end=-19.5, r_base=0.56, r_muzzle=0.46, mat="phosphate", segs=14, muzzle="crown")
        p.add_oct_cyl_z(0.0, -0.35, -18.2, -10.8, 0.36, 0.36, "phosphate", segs=10)
        return p

    def mag():
        p = MeshPart("ga06_clip")
        add_box_mag(p, z_top=0.0, y_top=0.0, height=1.8, depth=3.2, width=1.22, mat="phosphate", accent_mat="brass")
        return p

    return rec, brl, mag, (0.0, 0.0, -5.2), (0.0, -1.16, -2.2), (0.0, 1.62, 3.4)


GUNS = [
    # .30-06 (4)
    make_gun_def("ga06", "GARRISON", "GA-06", ".30-06", ".30-06", ["semi"], 46, 6800, 2.1,
                 {"ergonomics": 34, "vertical_recoil": 225, "horizontal_recoil": 235, "rpm": 300, "noise": 88, "weight": 4.3, "accuracy": 1.6, "velocity": 850},
                 8, 0.14, *_garand_ga06(), mag_suffix="clip"),
    make_gun_def("rm06", "REDMESA ARMS", "RM-06", ".30-06", ".30-06", ["bolt"], 58, 6200, 2.1,
                 {"ergonomics": 40, "vertical_recoil": 280, "horizontal_recoil": 150, "rpm": 100, "noise": 88, "weight": 3.7, "accuracy": 0.95, "velocity": 860},
                 5, 0.18, *build_bolt_rifle_pattern(stock_kind="wood", stock_mat="wood", barrel_mat="blued_steel", barrel_len=21.5, barrel_r=0.60, fluted=False, muzzle="crown", mag_height=2.2),
                 cycle=22, root_suffix="action"),
    make_gun_def("br06", "BRAMWELL ARMS", "BR-06", ".30-06", ".30-06", ["auto", "semi"], 68, 7200, 1.9,
                 {"ergonomics": 16, "vertical_recoil": 215, "horizontal_recoil": 320, "rpm": 500, "noise": 92, "weight": 8.4, "accuracy": 2.1, "velocity": 855},
                 20, 0.42, *_bar_br06()),
    make_gun_def("iw06", "IRONWORKS", "IW-06", ".30-06", ".30-06", ["semi"], 54, 4600, 1.3,
                 {"ergonomics": 30, "vertical_recoil": 205, "horizontal_recoil": 230, "rpm": 280, "noise": 90, "weight": 5.1, "accuracy": 0.85, "velocity": 845},
                 10, 0.34, *build_ar_pattern(body_mat="phosphate", hg_mat="gunmetal", stock_kind="precision", stock_mat="polymer_fde", mag_style="box", mag_mat="phosphate", hg_len=12.8, barrel_len=18.5, barrel_r=0.64, fluted=True, muzzle="brake", bipod=True, mag_depth=3.3)),
    # 5.7x28mm (4)
    make_gun_def("ha57", "HALCYON ORDNANCE", "HA-57", "5.7x28", "5.7×28mm", ["auto", "semi"], 46, 5200, 1.5,
                 {"ergonomics": 72, "vertical_recoil": 58, "horizontal_recoil": 125, "rpm": 900, "noise": 50, "weight": 2.6, "accuracy": 2.3, "velocity": 715},
                 50, 0.34, *build_bullpup_pattern(hull_mat="phosphate", top_mat="gunmetal", mag_style="top_p90", barrel_len=7.6, barrel_r=0.40, muzzle="flash_hider", hull_len=9.6)),
    make_gun_def("ek57", "EISENWERK", "EK-57", "5.7x28", "5.7×28mm", ["semi"], 34, 4800, 1.4,
                 {"ergonomics": 82, "vertical_recoil": 92, "horizontal_recoil": 130, "rpm": 460, "noise": 44, "weight": 0.74, "accuracy": 2.9, "velocity": 650},
                 20, 0.12, *build_pistol_pattern(slide_mat="gunmetal", frame_mat="od_green", grip_mat="rubber", slide_len=6.6, barrel_len=6.0, barrel_r=0.34, mag_d=1.82),
                 root_suffix="frame"),
    make_gun_def("dh57", "DAEHAN", "DH-57", "5.7x28", "5.7×28mm", ["auto", "semi"], 42, 5000, 1.4,
                 {"ergonomics": 68, "vertical_recoil": 64, "horizontal_recoil": 130, "rpm": 880, "noise": 52, "weight": 2.1, "accuracy": 2.2, "velocity": 740},
                 30, 0.16, *build_ar_pattern(body_mat="gunmetal", hg_mat="phosphate", stock_kind="skeleton", stock_mat="phosphate", mag_style="stick", mag_mat="polymer_fde", hg_len=9.4, barrel_len=11.4, barrel_r=0.38, muzzle="flash_hider")),
    make_gun_def("tg57", "TENGOKU ARMS", "TG-57", "5.7x28", "5.7×28mm", ["auto", "semi"], 34, 4600, 1.3,
                 {"ergonomics": 84, "vertical_recoil": 102, "horizontal_recoil": 165, "rpm": 1050, "noise": 46, "weight": 0.92, "accuracy": 3.2, "velocity": 640},
                 28, 0.15, *build_pistol_pattern(slide_mat="blued_steel", frame_mat="polymer_tan", grip_mat="rubber", slide_len=7.4, barrel_len=6.8, barrel_r=0.34, mag_h=6.8, mag_d=1.78),
                 root_suffix="frame"),
]


if __name__ == "__main__":
    register_gun_batch("batch_b3", GUNS)
