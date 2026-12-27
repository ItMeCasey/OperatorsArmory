"""Phase B — Batch B6 (8 guns):
.22 LR:   tg22, rm22, ha22, kw22
10 gauge: ga10, rm10, sk10, ib10g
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
    build_lever_pattern,
    build_pistol_pattern,
    build_shotgun_pattern,
    make_gun_def,
)

def _kw22_pocket():
    base_rec, base_brl, base_mag, bo, mo, so = build_pistol_pattern(
        slide_mat="blued_steel", frame_mat="gunmetal", grip_mat="wood",
        pocket=True, barrel_len=3.6, barrel_r=0.28, mag_h=3.6, mag_d=1.24, mag_w=0.72,
    )

    def rec():
        p = base_rec()
        p.name = "kw22_frame"
        # Crisp rear slide serrations, tiny exposed hammer spur & brass grip medallions
        for s in (-1.0, 1.0):
            x0, x1 = sorted((s * 0.68, s * 0.80))
            for zs in (0.6, 1.05, 1.5, 1.95):
                p.add_box(x0, 0.20, zs, x1, 0.88, zs + 0.16, "cavity")
            p.add_box(x0, -2.0, 1.65, x1, -1.68, 1.98, "brass")
        p.add_prism_x([(1.9, 0.28), (2.5, 0.92), (2.8, 0.68), (2.1, 0.08)], -0.22, 0.22, "steel")
        return p

    def brl():
        p = base_brl()
        p.name = "kw22_barrel"
        p.add_oct_cyl_z(0.0, 0.26, -3.72, -3.48, 0.34, 0.34, "steel", segs=12, cap0=True, cap1=False)
        return p

    return rec, brl, base_mag, bo, mo, so


def _sk10_tactical():
    base_rec, base_brl, base_mag, bo, mo, so = build_shotgun_pattern(
        style="box", rec_mat="gunmetal", furn_mat="rubber", barrel_len=19.5, barrel_r=0.72,
    )

    def rec():
        p = base_rec()
        p.name = "sk10_receiver"
        # Side cooling vents, oversized charging handle & extended magwell funnel
        for s in (-1.0, 1.0):
            x0, x1 = sorted((s * 1.18, s * 1.32))
            for zv in (-11.6, -9.8, -8.0, -6.2):
                p.add_box(x0, -0.55, zv, x1, 0.25, zv + 0.95, "cavity")
        p.add_oct_cyl_z(1.52, 0.42, -1.4, -0.7, 0.30, 0.30, "steel", segs=10)
        p.add_beveled_box_z(-1.12, -2.15, -4.6, 1.12, -1.18, -1.2, 0.14, "phosphate")
        return p

    def brl():
        p = base_brl()
        p.name = "sk10_barrel"
        p.add_beveled_box_z(-0.82, 0.72, -14.2, 0.82, 1.48, -4.8, 0.16, "phosphate")
        return p

    return rec, brl, base_mag, bo, mo, so


def _ib10g_heavy_shotgun():
    """Heavy 10-gauge semi-auto tactical shotgun (replaces mismatched lever-action)."""
    base_rec, base_brl, base_mag, bo, mo, so = build_shotgun_pattern(
        style="pump", rec_mat="gunmetal", furn_mat="od_green",
        barrel_len=20.5, barrel_r=0.76, tube_len=15.5,
    )

    def rec():
        p = base_rec()
        p.name = "ib10g_receiver"
        # Heavy bolt handle, tactical receiver heat ribs & side shell-holder rack
        p.add_oct_cyl_z(1.54, 0.46, -1.4, -0.8, 0.30, 0.30, "steel", segs=10)
        p.add_beveled_box_z(-1.38, -0.35, -3.6, -1.14, 0.85, 2.2, 0.10, "phosphate")
        for zs in (-3.0, -1.7, -0.4, 0.9):
            p.add_oct_cyl_y(-1.42, zs, -0.25, 0.78, 0.28, 0.28, "amber", segs=10, cap0=True, cap1=True)
        return p

    def brl():
        p = base_brl()
        p.name = "ib10g_barrel"
        # Heavy ventilated barrel shroud & clamp band
        p.add_beveled_box_z(-0.86, 0.76, -14.4, 0.86, 1.56, -4.8, 0.16, "phosphate")
        p.add_beveled_box_z(-0.84, -1.18, -17.0, 0.84, 1.24, -15.8, 0.12, "gunmetal")
        return p

    return rec, brl, base_mag, bo, mo, so


GUNS = [
    # .22 LR (4)
    make_gun_def("tg22", "TENGOKU ARMS", "TG-22", ".22 LR", ".22 LR", ["semi"], 28, 6800, 1.8,
                 {"ergonomics": 90, "vertical_recoil": 32, "horizontal_recoil": 42, "rpm": 520, "noise": 24, "weight": 0.92, "accuracy": 2.2, "velocity": 335},
                 10, 0.08, *build_pistol_pattern(slide_mat="blued_steel", frame_mat="phosphate", grip_mat="wood", slide_len=7.2, barrel_len=6.8, barrel_r=0.36, tubular=True, mag_h=4.8, mag_d=1.42, mag_w=0.82),
                 root_suffix="frame"),
    make_gun_def("rm22", "REDMESA ARMS", "RM-22", ".22 LR", ".22 LR", ["semi"], 34, 7200, 1.9,
                 {"ergonomics": 72, "vertical_recoil": 24, "horizontal_recoil": 34, "rpm": 460, "noise": 26, "weight": 2.25, "accuracy": 1.65, "velocity": 380},
                 10, 0.08, *build_bolt_rifle_pattern(stock_kind="wood", stock_mat="wood", barrel_mat="blued_steel", barrel_len=16.5, barrel_r=0.40, fluted=False, muzzle="crown", mag_depth=1.8, mag_height=1.6, fore_len=11.6),
                 root_suffix="receiver"),
    make_gun_def("ha22", "HALCYON ORDNANCE", "HA-22", ".22 LR", ".22 LR", ["semi"], 34, 5800, 1.6,
                 {"ergonomics": 78, "vertical_recoil": 20, "horizontal_recoil": 30, "rpm": 480, "noise": 12, "weight": 1.85, "accuracy": 1.55, "velocity": 320},
                 25, 0.14, *build_ar_pattern(body_mat="od_green", hg_mat="gunmetal", stock_kind="skeleton", stock_mat="gunmetal", mag_style="stick", mag_mat="phosphate", hg_len=8.4, barrel_len=10.8, barrel_r=0.58, muzzle="suppressor"),
                 barrel_tags=["suppressor"]),
    make_gun_def("kw22", "KORSAR WORKS", "KW-22", ".22 LR", ".22 LR", ["semi"], 26, 5200, 1.5,
                 {"ergonomics": 94, "vertical_recoil": 38, "horizontal_recoil": 48, "rpm": 480, "noise": 28, "weight": 0.42, "accuracy": 4.0, "velocity": 295},
                 8, 0.06, *_kw22_pocket(),
                 root_suffix="frame"),
    # 10 gauge (4)
    make_gun_def("ga10", "GARRISON", "GA-10", "10 gauge", "10 gauge", ["semi"], 32, 6400, 2.3,
                 {"ergonomics": 34, "vertical_recoil": 460, "horizontal_recoil": 290, "rpm": 220, "noise": 92, "weight": 4.4, "accuracy": 6.8, "velocity": 395},
                 2, 0.10, *build_shotgun_pattern(style="double", rec_mat="blued_steel", furn_mat="wood", barrel_len=24.0, barrel_r=0.72),
                 mag_tags=["loose"], mag_suffix="chambers"),
    make_gun_def("rm10", "REDMESA ARMS", "RM-10", "10 gauge", "10 gauge", ["pump"], 15, 6200, 2.1,
                 {"ergonomics": 28, "vertical_recoil": 440, "horizontal_recoil": 280, "rpm": 100, "noise": 90, "weight": 4.6, "accuracy": 6.2, "velocity": 405},
                 5, 0.34, *build_shotgun_pattern(style="pump", rec_mat="phosphate", furn_mat="wood", barrel_len=25.5, barrel_r=0.76, tube_len=17.2),
                 cycle=13, mag_tags=["loose"], mag_suffix="tube"),
    make_gun_def("sk10", "SOKOL MASH", "SK-10", "10 gauge", "10 gauge", ["semi"], 46, 4800, 1.8,
                 {"ergonomics": 24, "vertical_recoil": 410, "horizontal_recoil": 270, "rpm": 200, "noise": 92, "weight": 4.9, "accuracy": 6.5, "velocity": 400},
                 5, 0.38, *_sk10_tactical(),
                 mag_suffix="mag"),
    make_gun_def("ib10g", "IBERIA ARSENAL", "IB-10G", "10 gauge", "10 gauge", ["semi"], 15, 6000, 2.0,
                 {"ergonomics": 32, "vertical_recoil": 430, "horizontal_recoil": 280, "rpm": 130, "noise": 92, "weight": 4.3, "accuracy": 7.4, "velocity": 390},
                 5, 0.32, *_ib10g_heavy_shotgun(),
                 mag_tags=["loose"], mag_suffix="tube"),
]


if __name__ == "__main__":
    register_gun_batch("batch_b6", GUNS)
