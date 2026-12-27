"""Phase B — Batch B2 (8 guns):
.300 Blackout: ha300, iw300, dh300, br300
6.5 Creedmoor: ap65, nv65, rm65, tg65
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
    make_gun_def,
)

GUNS = [
    # .300 Blackout (4)
    make_gun_def("ha300", "HALCYON ORDNANCE", "HA-300", ".300 BLK", ".300 Blackout", ["auto", "semi"], 44, 4800, 1.3,
                 {"ergonomics": 68, "vertical_recoil": 82, "horizontal_recoil": 185, "rpm": 800, "noise": 24, "weight": 2.1, "accuracy": 2.1, "velocity": 320},
                 30, 0.16, *build_ar_pattern(body_mat="polymer_tan", hg_mat="polymer_tan", stock_kind="pdw", stock_mat="steel", mag_mat="phosphate", hg_len=8.2, barrel_len=9.6, barrel_r=0.72, muzzle="suppressor"),
                 barrel_tags=["suppressor"]),
    make_gun_def("iw300", "IRONWORKS", "IW-300", ".300 BLK", ".300 Blackout", ["auto", "semi"], 44, 4800, 1.2,
                 {"ergonomics": 62, "vertical_recoil": 92, "horizontal_recoil": 205, "rpm": 780, "noise": 68, "weight": 2.5, "accuracy": 2.2, "velocity": 620},
                 30, 0.16, *build_ar_pattern(body_mat="phosphate", hg_mat="gunmetal", stock_kind="skeleton", stock_mat="gunmetal", mag_mat="polymer_fde", hg_len=7.4, barrel_len=8.6, barrel_r=0.48, muzzle="flash_hider")),
    make_gun_def("dh300", "DAEHAN", "DH-300", ".300 BLK", ".300 Blackout", ["auto", "semi"], 46, 5200, 1.4,
                 {"ergonomics": 58, "vertical_recoil": 86, "horizontal_recoil": 195, "rpm": 720, "noise": 66, "weight": 2.8, "accuracy": 1.9, "velocity": 650},
                 30, 0.16, *build_ar_pattern(body_mat="gunmetal", hg_mat="polymer_fde", stock_kind="ar", stock_mat="polymer_fde", mag_mat="phosphate", hg_len=9.6, barrel_len=10.8, barrel_r=0.50, muzzle="brake")),
    make_gun_def("br300", "BRAMWELL ARMS", "BR-300", ".300 BLK", ".300 Blackout", ["bolt"], 48, 5600, 1.9,
                 {"ergonomics": 48, "vertical_recoil": 135, "horizontal_recoil": 120, "rpm": 120, "noise": 28, "weight": 2.9, "accuracy": 1.1, "velocity": 325},
                 10, 0.18, *build_bolt_rifle_pattern(stock_kind="wood", stock_mat="wood", barrel_mat="blued_steel", barrel_len=14.8, barrel_r=0.64, fluted=False, muzzle="suppressor", mag_depth=2.5, mag_height=3.6, fore_len=11.4),
                 cycle=18, root_suffix="action", barrel_tags=["suppressor"]),
    # 6.5 Creedmoor (4)
    make_gun_def("ap65", "APEX", "AP-65", "6.5 CM", "6.5 Creedmoor", ["bolt"], 52, 3800, 1.6,
                 {"ergonomics": 28, "vertical_recoil": 240, "horizontal_recoil": 130, "rpm": 125, "noise": 88, "weight": 5.2, "accuracy": 0.48, "velocity": 835},
                 10, 0.28, *build_bolt_rifle_pattern(stock_kind="chassis", stock_mat="gunmetal", barrel_mat="steel", barrel_len=23.0, barrel_r=0.78, fluted=True, muzzle="brake", bipod=True),
                 cycle=20, root_suffix="action"),
    make_gun_def("nv65", "NORDVIK", "NV-65", "6.5 CM", "6.5 Creedmoor", ["semi"], 54, 4000, 1.3,
                 {"ergonomics": 30, "vertical_recoil": 180, "horizontal_recoil": 205, "rpm": 320, "noise": 86, "weight": 4.9, "accuracy": 0.68, "velocity": 820},
                 20, 0.30, *build_ar_pattern(body_mat="gunmetal", hg_mat="od_green", stock_kind="precision", stock_mat="od_green", mag_style="box", mag_mat="phosphate", hg_len=14.2, barrel_len=20.0, barrel_r=0.62, fluted=True, muzzle="brake", bipod=True, mag_depth=3.0)),
    make_gun_def("rm65", "REDMESA ARMS", "RM-65", "6.5 CM", "6.5 Creedmoor", ["bolt"], 56, 4800, 1.9,
                 {"ergonomics": 42, "vertical_recoil": 250, "horizontal_recoil": 135, "rpm": 115, "noise": 86, "weight": 3.8, "accuracy": 0.72, "velocity": 830},
                 5, 0.20, *build_bolt_rifle_pattern(stock_kind="monte_carlo", stock_mat="wood", barrel_mat="blued_steel", barrel_len=21.0, barrel_r=0.62, fluted=False, muzzle="crown", mag_height=2.2),
                 cycle=20, root_suffix="action"),
    make_gun_def("tg65", "TENGOKU ARMS", "TG-65", "6.5 CM", "6.5 Creedmoor", ["bolt"], 54, 3600, 1.6,
                 {"ergonomics": 32, "vertical_recoil": 235, "horizontal_recoil": 125, "rpm": 115, "noise": 88, "weight": 5.0, "accuracy": 0.50, "velocity": 845},
                 10, 0.28, *build_bullpup_pattern(hull_mat="od_green", top_mat="gunmetal", mag_style="box", barrel_len=22.0, barrel_r=0.72, fluted=True, muzzle="brake", bipod=True, hull_len=12.4, precision_stock=True),
                 cycle=20, root_suffix="action"),
]


if __name__ == "__main__":
    register_gun_batch("batch_b2", GUNS)
