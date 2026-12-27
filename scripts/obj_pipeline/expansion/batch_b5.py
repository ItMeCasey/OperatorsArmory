"""Phase B — Batch B5 (8 guns):
.44 Magnum:  rm44, br44, tg44, ga44
.38 Special: ga38, kw38, rm38, br38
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
    build_lever_pattern,
    build_revolver_pattern,
    make_gun_def,
)

GUNS = [
    # .44 Magnum (4)
    make_gun_def("rm44", "REDMESA ARMS", "RM-44", ".44 Magnum", ".44 Magnum", ["double"], 12, 5600, 2.2,
                 {"ergonomics": 58, "vertical_recoil": 310, "horizontal_recoil": 180, "rpm": 160, "noise": 66, "weight": 1.55, "accuracy": 2.2, "velocity": 460},
                 6, 0.28, *build_revolver_pattern(frame_mat="blued_steel", grip_mat="wood", barrel_len=10.6, barrel_r=0.60, underlug=True, cyl_len=2.85, cyl_r=1.32, vented_rib=True),
                 mag_tags=["loose", "cylinder"], root_suffix="frame", mag_suffix="cyl"),
    make_gun_def("br44", "BRAMWELL ARMS", "BR-44", ".44 Magnum", ".44 Magnum", ["semi"], 14, 6800, 2.3,
                 {"ergonomics": 54, "vertical_recoil": 210, "horizontal_recoil": 135, "rpm": 135, "noise": 72, "weight": 3.1, "accuracy": 1.85, "velocity": 540},
                 10, 0.26, *build_lever_pattern(rec_mat="brass", stock_mat="wood", barrel_len=18.2, barrel_r=0.52, octagonal=True, big_loop=True),
                 mag_tags=["loose"], mag_suffix="tube"),
    make_gun_def("tg44", "TENGOKU ARMS", "TG-44", ".44 Magnum", ".44 Magnum", ["double"], 12, 5800, 2.2,
                 {"ergonomics": 62, "vertical_recoil": 295, "horizontal_recoil": 170, "rpm": 175, "noise": 64, "weight": 1.48, "accuracy": 2.0, "velocity": 445},
                 6, 0.28, *build_revolver_pattern(frame_mat="steel", grip_mat="rubber", barrel_len=9.6, barrel_r=0.60, underlug=True, cyl_len=2.85, cyl_r=1.32, vented_rib=True),
                 mag_tags=["loose", "cylinder"], root_suffix="frame", mag_suffix="cyl"),
    make_gun_def("ga44", "GARRISON", "GA-44", ".44 Magnum", ".44 Magnum", ["semi"], 14, 6400, 2.1,
                 {"ergonomics": 58, "vertical_recoil": 195, "horizontal_recoil": 130, "rpm": 220, "noise": 70, "weight": 2.85, "accuracy": 1.95, "velocity": 520},
                 8, 0.24, *build_lever_pattern(rec_mat="blued_steel", stock_mat="wood", barrel_len=15.6, barrel_r=0.50, octagonal=False, big_loop=False),
                 mag_tags=["loose"], mag_suffix="tube"),
    # .38 Special (4)
    make_gun_def("ga38", "GARRISON", "GA-38", ".38 Special", ".38 Special", ["double"], 11, 6400, 2.3,
                 {"ergonomics": 78, "vertical_recoil": 145, "horizontal_recoil": 110, "rpm": 210, "noise": 48, "weight": 0.96, "accuracy": 2.8, "velocity": 290},
                 6, 0.20, *build_revolver_pattern(frame_mat="blued_steel", grip_mat="wood", barrel_len=6.4, barrel_r=0.52, underlug=False, cyl_len=2.45, cyl_r=1.10, vented_rib=True),
                 mag_tags=["loose", "cylinder"], root_suffix="frame", mag_suffix="cyl"),
    make_gun_def("kw38", "KORSAR WORKS", "KW-38", ".38 Special", ".38 Special", ["double"], 12, 5200, 2.0,
                 {"ergonomics": 88, "vertical_recoil": 175, "horizontal_recoil": 130, "rpm": 210, "noise": 52, "weight": 0.62, "accuracy": 3.8, "velocity": 255},
                 5, 0.16, *build_revolver_pattern(frame_mat="blued_steel", grip_mat="rubber", barrel_len=4.6, barrel_r=0.50, underlug=False, snub=True, cyl_len=2.25, cyl_r=1.04),
                 mag_tags=["loose", "cylinder"], root_suffix="frame", mag_suffix="cyl"),
    make_gun_def("rm38", "REDMESA ARMS", "RM-38", ".38 Special", ".38 Special", ["semi"], 13, 6800, 2.3,
                 {"ergonomics": 64, "vertical_recoil": 98, "horizontal_recoil": 85, "rpm": 160, "noise": 50, "weight": 2.6, "accuracy": 2.1, "velocity": 360},
                 10, 0.22, *build_lever_pattern(rec_mat="brass", stock_mat="wood", barrel_len=14.4, barrel_r=0.44, octagonal=True, big_loop=True),
                 mag_tags=["loose"], mag_suffix="tube"),
    make_gun_def("br38", "BRAMWELL ARMS", "BR-38", ".38 Special", ".38 Special", ["double"], 11, 6200, 2.3,
                 {"ergonomics": 72, "vertical_recoil": 125, "horizontal_recoil": 95, "rpm": 200, "noise": 46, "weight": 1.24, "accuracy": 1.9, "velocity": 310},
                 6, 0.22, *build_revolver_pattern(frame_mat="steel", grip_mat="wood", barrel_len=8.2, barrel_r=0.54, underlug=True, cyl_len=2.45, cyl_r=1.12, vented_rib=True),
                 mag_tags=["loose", "cylinder"], root_suffix="frame", mag_suffix="cyl"),
]


if __name__ == "__main__":
    register_gun_batch("batch_b5", GUNS)
