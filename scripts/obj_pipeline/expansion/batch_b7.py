"""Phase B — Batch B7 (8 guns):
20 gauge:  br20, rm20, ib20, kw20
.410 bore: rm410, sk410, br410, ga410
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
    build_ak_pattern,
    build_lever_pattern,
    build_revolver_pattern,
    build_shotgun_pattern,
    make_gun_def,
)

GUNS = [
    # 20 gauge (4)
    make_gun_def("br20", "BRAMWELL ARMS", "BR-20", "20 gauge", "20 gauge", ["semi"], 26, 6800, 2.4,
                 {"ergonomics": 56, "vertical_recoil": 240, "horizontal_recoil": 165, "rpm": 260, "noise": 76, "weight": 2.85, "accuracy": 5.8, "velocity": 395},
                 2, 0.08, *build_shotgun_pattern(style="over_under", rec_mat="steel", furn_mat="wood", barrel_len=22.0, barrel_r=0.54),
                 mag_tags=["loose"], mag_suffix="chambers"),
    make_gun_def("rm20", "REDMESA ARMS", "RM-20", "20 gauge", "20 gauge", ["pump"], 13, 6200, 2.1,
                 {"ergonomics": 52, "vertical_recoil": 235, "horizontal_recoil": 160, "rpm": 135, "noise": 76, "weight": 2.95, "accuracy": 5.6, "velocity": 400},
                 5, 0.24, *build_shotgun_pattern(style="pump", rec_mat="blued_steel", furn_mat="wood", barrel_len=21.5, barrel_r=0.54, tube_len=14.0),
                 cycle=10, mag_tags=["loose"], mag_suffix="tube"),
    make_gun_def("ib20", "IBERIA ARSENAL", "IB-20", "20 gauge", "20 gauge", ["semi"], 13, 5200, 1.9,
                 {"ergonomics": 54, "vertical_recoil": 215, "horizontal_recoil": 150, "rpm": 240, "noise": 74, "weight": 3.0, "accuracy": 5.9, "velocity": 405},
                 6, 0.26, *build_shotgun_pattern(style="pump", rec_mat="gunmetal", furn_mat="od_green", barrel_len=20.0, barrel_r=0.54, tube_len=14.8),
                 mag_tags=["loose"], mag_suffix="tube"),
    make_gun_def("kw20", "KORSAR WORKS", "KW-20", "20 gauge", "20 gauge", ["semi"], 26, 5000, 2.0,
                 {"ergonomics": 76, "vertical_recoil": 295, "horizontal_recoil": 210, "rpm": 260, "noise": 82, "weight": 1.95, "accuracy": 11.5, "velocity": 360},
                 2, 0.08, *build_shotgun_pattern(style="sawn", rec_mat="phosphate", furn_mat="wood", barrel_len=11.5, barrel_r=0.54),
                 mag_tags=["loose"], mag_suffix="chambers"),
    # .410 bore (4)
    make_gun_def("rm410", "REDMESA ARMS", "RM-410", ".410 bore", ".410 bore", ["semi"], 24, 7000, 2.4,
                 {"ergonomics": 68, "vertical_recoil": 125, "horizontal_recoil": 95, "rpm": 240, "noise": 62, "weight": 2.2, "accuracy": 6.0, "velocity": 385},
                 2, 0.06, *build_shotgun_pattern(style="over_under", rec_mat="blued_steel", furn_mat="wood", barrel_len=20.5, barrel_r=0.40),
                 mag_tags=["loose"], mag_suffix="chambers"),
    make_gun_def("sk410", "SOKOL MASH", "SK-410", ".410 bore", ".410 bore", ["semi"], 42, 5800, 1.9,
                 {"ergonomics": 56, "vertical_recoil": 115, "horizontal_recoil": 120, "rpm": 320, "noise": 64, "weight": 3.1, "accuracy": 5.8, "velocity": 390},
                 10, 0.22, *build_ak_pattern(body_mat="phosphate", cover_mat="gunmetal", hg_mat="rubber", stock_kind="triangle", grip_mat="rubber", mag_mat="phosphate", mag_style="box", barrel_len=16.5, barrel_r=0.42, muzzle="crown")),
    make_gun_def("br410", "BRAMWELL ARMS", "BR-410", ".410 bore", ".410 bore", ["double"], 12, 6200, 2.2,
                 {"ergonomics": 62, "vertical_recoil": 135, "horizontal_recoil": 105, "rpm": 190, "noise": 64, "weight": 2.6, "accuracy": 6.2, "velocity": 375},
                 5, 0.24, *build_revolver_pattern(frame_mat="brass", grip_mat="wood", barrel_len=10.8, barrel_r=0.62, underlug=True, cyl_len=3.2, cyl_r=1.28, vented_rib=True),
                 mag_tags=["loose", "cylinder"], root_suffix="frame", mag_suffix="cyl"),
    make_gun_def("ga410", "GARRISON", "GA-410", ".410 bore", ".410 bore", ["semi"], 12, 6800, 2.3,
                 {"ergonomics": 66, "vertical_recoil": 118, "horizontal_recoil": 92, "rpm": 165, "noise": 62, "weight": 2.45, "accuracy": 5.9, "velocity": 385},
                 6, 0.18, *build_lever_pattern(rec_mat="blued_steel", stock_mat="wood", barrel_len=16.5, barrel_r=0.40, octagonal=False, big_loop=False),
                 mag_tags=["loose"], mag_suffix="tube"),
]


if __name__ == "__main__":
    register_gun_batch("batch_b7", GUNS)
