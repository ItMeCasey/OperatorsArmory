"""Phase B — Batch B4 (8 guns):
10mm Auto: ib10, tg10, iw10m, ek10
.50 AE:    mr50, tg50, rm50, kw50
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
    build_pistol_pattern,
    make_gun_def,
)

def _mr50_ported_pistol():
    """Distinct heavy .50 AE ported-comp tactical magnum pistol (breaks clone with tg50)."""
    base_rec, base_brl, base_mag, bo, mo, so = build_pistol_pattern(
        slide_mat="gunmetal", frame_mat="phosphate", grip_mat="rubber",
        slide_len=7.4, barrel_len=9.6, barrel_r=0.58, deagle=False, mag_d=2.25,
    )

    def rec():
        p = base_rec()
        p.name = "mr50_frame"
        # Heavy extended tactical dust-cover rail & side lightening bevels
        p.add_beveled_box_z(-0.98, -0.82, -7.2, 0.98, -0.45, -3.4, 0.10, "phosphate")
        for z_t in (-6.6, -5.6, -4.6):
            p.add_box(-0.92, -0.96, z_t, 0.92, -0.78, z_t + 0.36, "gunmetal")
        # Side slide lightening cuts + extended beaver-tail tang + brass grip screws
        for s in (-1.0, 1.0):
            x0, x1 = sorted((s * 0.94, s * 1.08))
            for zc in (-5.6, -4.5):
                p.add_box(x0, 0.35, zc, x1, 0.72, zc + 0.56, "cavity")
            p.add_box(x0, -2.15, 2.2, x1, -1.75, 2.6, "brass")
            p.add_box(x0, -4.45, 2.7, x1, -4.05, 3.1, "brass")
        p.add_beveled_box_z(-0.78, -0.35, 3.8, 0.78, 0.18, 5.1, 0.12, "steel")
        return p

    def brl():
        p = base_brl()
        p.name = "mr50_barrel"
        # Bold ported rectangular .50 AE muzzle compensator sleeve
        p.add_beveled_box_z(-0.88, -0.52, -9.8, 0.88, 1.06, -6.8, 0.16, "phosphate")
        for zp in (-9.1, -8.3, -7.5):
            p.add_box(-0.62, 0.92, zp, 0.62, 1.12, zp + 0.34, "cavity")
            p.add_box(-0.94, 0.08, zp, -0.80, 0.58, zp + 0.34, "cavity")
            p.add_box(0.80, 0.08, zp, 0.94, 0.58, zp + 0.34, "cavity")
        return p

    return rec, brl, base_mag, bo, mo, so


GUNS = [
    # 10mm Auto (4)
    make_gun_def("ib10", "IBERIA ARSENAL", "IB-10", "10mm", "10mm Auto", ["semi"], 34, 5200, 1.4,
                 {"ergonomics": 76, "vertical_recoil": 165, "horizontal_recoil": 175, "rpm": 430, "noise": 44, "weight": 0.96, "accuracy": 2.8, "velocity": 390},
                 15, 0.14, *build_pistol_pattern(slide_mat="phosphate", frame_mat="polymer_fde", grip_mat="rubber", slide_len=6.4, barrel_len=5.8, barrel_r=0.42),
                 root_suffix="frame"),
    make_gun_def("tg10", "TENGOKU ARMS", "TG-10", "10mm", "10mm Auto", ["semi"], 36, 5400, 1.5,
                 {"ergonomics": 70, "vertical_recoil": 150, "horizontal_recoil": 160, "rpm": 410, "noise": 46, "weight": 1.18, "accuracy": 2.1, "velocity": 425},
                 15, 0.14, *build_pistol_pattern(slide_mat="steel", frame_mat="blued_steel", grip_mat="wood", slide_len=7.8, barrel_len=7.2, barrel_r=0.42, barrel_mat="steel"),
                 root_suffix="frame"),
    make_gun_def("iw10m", "IRONWORKS", "IW-10M", "10mm", "10mm Auto", ["auto", "semi"], 42, 5000, 1.3,
                 {"ergonomics": 60, "vertical_recoil": 88, "horizontal_recoil": 170, "rpm": 780, "noise": 52, "weight": 2.8, "accuracy": 2.1, "velocity": 445},
                 30, 0.24, *build_ar_pattern(body_mat="gunmetal", hg_mat="phosphate", stock_kind="ar", stock_mat="rubber", mag_style="stick", mag_mat="phosphate", hg_len=9.2, barrel_len=11.0, barrel_r=0.46, muzzle="brake")),
    make_gun_def("ek10", "EISENWERK", "EK-10", "10mm", "10mm Auto", ["auto", "burst", "semi"], 44, 5800, 1.5,
                 {"ergonomics": 56, "vertical_recoil": 92, "horizontal_recoil": 175, "rpm": 800, "noise": 54, "weight": 2.95, "accuracy": 2.2, "velocity": 430},
                 30, 0.26, *build_ar_pattern(body_mat="phosphate", hg_mat="rubber", stock_kind="skeleton", stock_mat="phosphate", mag_style="stick", mag_mat="gunmetal", hg_len=8.4, barrel_len=9.6, barrel_r=0.48, muzzle="flash_hider")),
    # .50 AE (4)
    make_gun_def("mr50", "MAREK", "MR-50", ".50 AE", ".50 AE", ["semi"], 42, 4200, 1.3,
                 {"ergonomics": 52, "vertical_recoil": 340, "horizontal_recoil": 220, "rpm": 210, "noise": 68, "weight": 1.98, "accuracy": 2.6, "velocity": 470},
                 7, 0.22, *_mr50_ported_pistol(),
                 root_suffix="frame"),
    make_gun_def("tg50", "TENGOKU ARMS", "TG-50", ".50 AE", ".50 AE", ["semi"], 42, 4400, 1.4,
                 {"ergonomics": 50, "vertical_recoil": 325, "horizontal_recoil": 205, "rpm": 200, "noise": 66, "weight": 2.05, "accuracy": 2.4, "velocity": 475},
                 7, 0.22, *build_pistol_pattern(slide_mat="steel", frame_mat="steel", grip_mat="wood", slide_len=8.2, barrel_len=8.8, barrel_r=0.56, deagle=True, mag_d=2.25),
                 root_suffix="frame"),
    make_gun_def("rm50", "REDMESA ARMS", "RM-50", ".50 AE", ".50 AE", ["semi"], 48, 4800, 1.6,
                 {"ergonomics": 42, "vertical_recoil": 265, "horizontal_recoil": 190, "rpm": 240, "noise": 72, "weight": 3.4, "accuracy": 1.8, "velocity": 540},
                 7, 0.22, *build_bolt_rifle_pattern(stock_kind="wood", stock_mat="wood", barrel_mat="blued_steel", barrel_len=16.5, barrel_r=0.68, fluted=True, muzzle="brake", mag_depth=2.4, mag_height=3.6, fore_len=11.8),
                 root_suffix="receiver"),
    make_gun_def("kw50", "KORSAR WORKS", "KW-50", ".50 AE", ".50 AE", ["semi"], 44, 3800, 1.2,
                 {"ergonomics": 54, "vertical_recoil": 350, "horizontal_recoil": 235, "rpm": 230, "noise": 74, "weight": 2.4, "accuracy": 3.1, "velocity": 460},
                 10, 0.28, *build_ar_pattern(body_mat="phosphate", hg_mat="od_green", stock_kind="pdw", stock_mat="steel", mag_style="stick", mag_mat="gunmetal", hg_len=6.8, barrel_len=8.4, barrel_r=0.56, muzzle="brake")),
]


if __name__ == "__main__":
    register_gun_batch("batch_b4", GUNS)
