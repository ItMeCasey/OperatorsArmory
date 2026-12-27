"""Phase A — Batch A1 (6 guns):
- br55   (Bramwell Arms BR-55,   5.56x45mm)  Bullpup Assault Rifle
- ek9    (Eisenwerk EK-9,        9x19mm)     Roller-Delayed SMG
- rm870  (Redmesa Arms RM-870,   12 gauge)   Double-Barrel Coach Gun
- ib101  (Iberia Arsenal IB-101, 12 gauge)   Semi-Auto Tube Tactical Shotgun
- lm50   (Longmen LM-50,         12.7x99mm)  Bullpup Anti-Materiel Rifle
- sk50   (Sokol Mash SK-50,      12.7x99mm)  Anti-Materiel Semi-Auto DMR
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
    add_curved_trigger,
    add_ergo_grip,
    add_iron_sights,
    add_open_loop_x,
    add_pic_rail,
    add_rail_slots,
    add_shotgun_double_barrels,
    add_stock_ar,
    add_stock_bullpup_tail,
    add_stock_pdw,
    add_stock_precision,
    add_stock_wood,
    add_trigger_guard_std,
)


# ---------------------------------------------------------------------------
# 1. BR-55 (Bramwell Arms, 5.56x45mm) — OD Green Bullpup Assault Rifle
# ---------------------------------------------------------------------------
def _br55_receiver() -> MeshPart:
    p = MeshPart("br55_receiver")
    # Sculpted OD green monolithic bullpup shell extending cleanly behind grip
    p.add_beveled_box_z(-1.32, -2.05, -7.8, 1.32, 1.65, 8.8, 0.24, "od_green")
    # Upper machined gunmetal trunnion & receiver spine
    p.add_beveled_box_z(-1.12, 0.85, -8.4, 1.12, 2.05, 8.4, 0.16, "gunmetal")
    # Recessed right-side ejection port & contoured bullpup buttstock tail with cheek riser & ribbed buttpad
    p.add_box(1.18, 0.35, 3.8, 1.38, 1.30, 6.4, "cavity")
    add_stock_bullpup_tail(p, z_front=8.6, y_top=1.62, y_bot=-2.02, length=3.4, width=2.48, mat="od_green", butt_mat="rubber", cheek_mat="rubber")
    # Angled bullpup magwell skirt guiding forward-curved magazine cleanly
    p.add_prism_x([(4.6, -1.92), (7.8, -1.92), (7.4, -2.68), (4.3, -2.68)], -0.96, 0.96, "phosphate")
    # Elevated full-length Picatinny optic rail & backup iron sights
    add_pic_rail(p, 0.72, 2.02, 2.48, -7.4, 4.0, base_mat="phosphate", tooth_mat="gunmetal")
    add_iron_sights(p, 2.46, 3.4, -7.0, height=0.82, mat="phosphate", hooded=True)
    # Forward sculpted handguard lip + side cooling vents
    p.add_beveled_box_z(-1.22, -1.92, -10.8, 1.22, 0.95, -7.6, 0.18, "od_green")
    add_rail_slots(p, 1.22, -1.15, -0.35, -10.5, -4.5, n_slots=4)
    # Forward bullpup grip & huge open trigger guard knuckle bow
    add_ergo_grip(p, z_top=-2.4, y_top=-1.95, length=5.2, rake=1.45, width=1.32, depth=2.0, mat="rubber", panel_mat="od_green")
    add_open_loop_x(
        p,
        [(-5.6, -1.95), (-5.2, -3.95), (-4.0, -4.25), (-2.3, -4.25), (-2.1, -1.95)],
        -0.42, 0.42, "od_green", half_w=0.18,
    )
    add_curved_trigger(p, -3.6, -1.90, drop=1.45, mat="steel")
    # Side charging handle knob
    p.add_oct_cyl_z(-1.52, 1.22, -6.2, -5.0, 0.24, 0.24, "steel", segs=10)
    return p


def _br55_barrel() -> MeshPart:
    p = MeshPart("br55_barrel")
    add_barrel_detailed(p, y=0.55, z_start=0.0, z_end=-12.8, r_base=0.54, r_muzzle=0.40, mat="blued_steel", muzzle="flash_hider")
    p.add_beveled_box_z(-0.52, 0.85, -3.2, 0.52, 1.95, -1.8, 0.08, "phosphate")
    return p


def _br55_mag() -> MeshPart:
    p = MeshPart("br55_mag")
    add_curved_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=2.55, width=1.18, curve=1.35, mat="phosphate", rib_mat="gunmetal")
    return p


# ---------------------------------------------------------------------------
# 2. EK-9 (Eisenwerk, 9x19mm) — Roller-Delayed SMG
# ---------------------------------------------------------------------------
def _ek9_receiver() -> MeshPart:
    p = MeshPart("ek9_receiver")
    # Sleek stamped-steel boxy upper receiver
    p.add_beveled_box_z(-1.05, -0.45, -7.8, 1.05, 1.48, 6.2, 0.16, "phosphate")
    # Iconic tubular cocking tube seated flush along top of receiver in dark phosphate
    p.add_oct_cyl_z(0.0, 1.34, -13.0, 0.6, 0.48, 0.48, "phosphate", segs=14, cap0=True, cap1=True)
    # Angled cocking handle locked on left slot
    p.add_box(-1.06, 1.18, -11.4, -0.42, 1.50, -10.8, "gunmetal")
    p.add_oct_cyl_z(-1.20, 1.34, -11.3, -10.9, 0.22, 0.22, "rubber", segs=10)
    # Contoured triangular polymer forend
    p.add_beveled_box_z(-1.08, -1.12, -12.6, 1.08, 0.92, -6.2, 0.20, "rubber")
    # Lower polymer trigger housing & flared magwell
    p.add_beveled_box_z(-0.96, -2.05, -6.0, 0.96, -0.35, 5.4, 0.14, "gunmetal")
    p.add_beveled_box_z(-1.02, -2.75, -5.8, 1.02, -1.75, -3.4, 0.12, "phosphate")
    # Recessed ejection port
    p.add_box(0.96, 0.10, -2.6, 1.12, 0.96, 0.8, "cavity")
    # Low top rail & iconic hooded ring front sight + rear drum aperture
    add_pic_rail(p, 0.62, 1.44, 1.82, -2.2, 3.8, base_mat="phosphate", tooth_mat="gunmetal")
    add_iron_sights(p, 1.78, 4.8, -12.4, height=0.92, mat="phosphate", hooded=True)
    # Ergonomic contoured grip + open hollow trigger guard
    add_ergo_grip(p, z_top=1.2, y_top=-1.92, length=4.9, rake=1.55, width=1.24, depth=1.95, mat="rubber", finger_grooves=True)
    add_trigger_guard_std(p, z_front=-2.3, z_back=0.8, y_top=-1.95, depth=1.78, mat="phosphate")
    # Collapsing twin-rail PDW stock
    add_stock_pdw(p, z_front=5.8, y_top=0.85, length=9.6, mat="steel")
    return p


def _ek9_barrel() -> MeshPart:
    p = MeshPart("ek9_barrel")
    add_barrel_detailed(p, y=0.45, z_start=0.0, z_end=-6.4, r_base=0.42, r_muzzle=0.38, mat="blued_steel", muzzle="crown")
    return p


def _ek9_mag() -> MeshPart:
    p = MeshPart("ek9_mag")
    add_curved_mag(p, z_top=0.0, y_top=0.0, height=7.4, depth=1.75, width=0.98, curve=1.55, mat="gunmetal", rib_mat="phosphate", n_segs=6)
    return p


# ---------------------------------------------------------------------------
# 3. RM-870 (Redmesa Arms, 12 gauge) — Double-Barrel Coach Gun
# ---------------------------------------------------------------------------
def _rm870_receiver() -> MeshPart:
    p = MeshPart("rm870_receiver")
    # Classic wide side-by-side blued-steel break-action boxlock receiver
    p.add_beveled_box_z(-1.38, -1.05, -2.8, 1.38, 1.15, 2.2, 0.22, "blued_steel")
    # Brass hinge pin & top lever latch
    p.add_oct_cyl_z(0.0, -0.35, -2.4, -1.9, 1.44, 0.0, "steel", segs=6)  # small accent
    p.add_beveled_box_z(-0.34, 1.05, 0.6, 0.34, 1.38, 3.4, 0.08, "steel")
    # Exposed twin side hammers (iconic coach gun silhouette)
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * 0.68, s * 1.02))
        p.add_prism_x([(0.6, 0.85), (1.4, 2.15), (2.2, 1.72), (1.3, 0.55)], x0, x1, "steel")
    # Beavertail walnut forend cradle
    p.add_beveled_box_z(-1.32, -1.18, -11.4, 1.32, -0.05, -2.6, 0.24, "wood")
    # Classic sculpted walnut English straight-grip stock
    add_stock_wood(p, z_front=1.8, y_top=0.55, length=12.4, drop=2.65, width=1.82, mat="wood", butt_mat="brass")
    # Open trigger guard with twin triggers
    add_trigger_guard_std(p, z_front=-0.8, z_back=2.4, y_top=-0.95, depth=1.65, mat="blued_steel", trig_mat="brass")
    add_curved_trigger(p, 0.2, -0.92, drop=1.18, mat="brass")
    add_curved_trigger(p, 1.1, -0.92, drop=1.15, mat="brass")
    return p


def _rm870_barrel() -> MeshPart:
    p = MeshPart("rm870_barrel")
    add_shotgun_double_barrels(p, y=0.38, z_start=0.0, z_end=-19.5, r=0.62, over_under=False, mat="blued_steel", rib_mat="gunmetal")
    return p


def _rm870_chambers() -> MeshPart:
    p = MeshPart("rm870_chambers")
    for s in (-1.0, 1.0):
        bx = s * 0.60
        p.add_oct_cyl_z(bx, 0.38, -2.2, 0.0, 0.54, 0.54, "amber", segs=12, cap0=True, cap1=True)
        p.add_oct_cyl_z(bx, 0.38, -0.15, 0.28, 0.58, 0.58, "brass", segs=12, cap0=True, cap1=True)
    return p


# ---------------------------------------------------------------------------
# 4. IB-101 (Iberia Arsenal, 12 gauge) — Semi-Auto Tube Tactical Shotgun
# ---------------------------------------------------------------------------
def _ib101_receiver() -> MeshPart:
    p = MeshPart("ib101_receiver")
    # Sleek alloy semi-auto shotgun receiver
    p.add_beveled_box_z(-1.14, -1.25, -5.2, 1.14, 1.48, 4.6, 0.20, "gunmetal")
    # Recessed ejection port + gleaming bolt carrier
    p.add_box(1.02, -0.15, -2.6, 1.22, 0.85, 1.6, "cavity")
    p.add_box(0.84, -0.02, -2.3, 1.14, 0.72, 0.4, "steel")
    # Charging handle
    p.add_oct_cyl_z(1.42, 0.36, -1.2, -0.7, 0.26, 0.26, "steel", segs=10)
    # Top Picatinny rail & ghost ring iron sights
    add_pic_rail(p, 0.68, 1.44, 1.88, -4.6, 3.8, base_mat="phosphate", tooth_mat="gunmetal")
    add_iron_sights(p, 1.84, 3.0, -18.5, height=0.88, mat="phosphate", hooded=False)
    # Polymer tactical handguard covering gas pistons
    p.add_beveled_box_z(-1.18, -1.38, -14.8, 1.18, 0.68, -4.8, 0.22, "polymer_fde")
    add_rail_slots(p, 1.18, -0.82, 0.05, -14.0, -5.8, n_slots=5)
    # Ergonomic pistol grip + open trigger guard + collapsing stock
    add_ergo_grip(p, z_top=3.0, y_top=-1.18, length=5.0, rake=1.8, width=1.30, depth=2.0, mat="rubber", panel_mat="polymer_fde")
    add_trigger_guard_std(p, z_front=-1.2, z_back=2.1, y_top=-1.18, depth=1.78, mat="phosphate")
    add_stock_ar(p, z_front=4.5, y_top=0.85, length=11.0, mat="polymer_fde", tube_mat="gunmetal")
    return p


def _ib101_barrel() -> MeshPart:
    p = MeshPart("ib101_barrel")
    add_barrel_detailed(p, y=0.68, z_start=0.0, z_end=-19.2, r_base=0.68, r_muzzle=0.58, mat="blued_steel", muzzle="crown")
    # Ventilated barrel heat shield
    p.add_beveled_box_z(-0.74, 0.72, -13.6, 0.74, 1.42, -5.0, 0.14, "phosphate")
    # Barrel clamp tying tube to barrel near muzzle
    p.add_beveled_box_z(-0.76, -1.08, -16.8, 0.76, 1.18, -15.6, 0.12, "gunmetal")
    return p


def _ib101_tube() -> MeshPart:
    p = MeshPart("ib101_tube")
    p.add_oct_cyl_z(0.0, -0.58, -14.2, 0.0, 0.56, 0.56, "phosphate", segs=14, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, -0.58, -14.5, -13.8, 0.62, 0.62, "steel", segs=14, cap0=True, cap1=True)
    return p


# ---------------------------------------------------------------------------
# 5. LM-50 (Longmen, 12.7x99mm) — Bullpup Anti-Materiel Rifle
# ---------------------------------------------------------------------------
def _lm50_receiver() -> MeshPart:
    p = MeshPart("lm50_receiver")
    # Massive monolithic bullpup steel chassis with sculpted ergonomic rear tail
    p.add_beveled_box_z(-1.68, -2.05, -12.0, 1.68, 1.92, 9.8, 0.28, "phosphate")
    # OD green upper shroud panels & recessed ejection port
    p.add_beveled_box_z(-1.74, -0.65, -11.2, 1.74, 1.25, 9.2, 0.22, "od_green")
    p.add_box(1.58, 0.15, 2.6, 1.82, 1.28, 7.6, "cavity")
    # Heavy elevated Picatinny optic rail & backup irons
    add_pic_rail(p, 0.92, 1.88, 2.48, -11.2, 8.6, base_mat="gunmetal", tooth_mat="steel")
    add_iron_sights(p, 2.44, 7.8, -10.8, height=0.90, mat="phosphate", hooded=False)
    # Rounded heavy anti-materiel buttstock tail with cheek riser, ribbed recoil pad & monopod
    add_stock_bullpup_tail(p, z_front=9.6, y_top=1.88, y_bot=-2.02, length=3.8, width=3.12, mat="phosphate", butt_mat="rubber", cheek_mat="rubber")
    p.add_oct_cyl_z(0.0, -3.55, 9.6, 10.6, 0.42, 0.42, "steel", segs=10)
    # Carry handle bridge on top-front
    add_open_loop_x(p, [(-9.5, 2.38), (-8.8, 4.10), (-3.8, 4.10), (-3.1, 2.38)], -0.48, 0.48, "phosphate", half_w=0.22)
    # Ergonomic grip + open guard + folded bipod
    add_ergo_grip(p, z_top=-5.6, y_top=-1.95, length=5.4, rake=1.55, width=1.42, depth=2.15, mat="rubber", panel_mat="od_green")
    add_trigger_guard_std(p, z_front=-8.8, z_back=-5.2, y_top=-1.95, depth=1.92, mat="gunmetal")
    add_bipod_folded(p, z_mount=-11.2, y_mount=-1.98, mat="phosphate")
    return p


def _lm50_barrel() -> MeshPart:
    p = MeshPart("lm50_barrel")
    add_barrel_detailed(
        p, y=0.35, z_start=0.0, z_end=-23.5, r_base=1.08, r_muzzle=0.78,
        mat="blued_steel", segs=16, fluted=True, muzzle="wedge_brake", muzzle_mat="phosphate",
    )
    return p


def _lm50_mag() -> MeshPart:
    p = MeshPart("lm50_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=4.6, width=1.78, mat="gunmetal", accent_mat="phosphate")
    return p


# ---------------------------------------------------------------------------
# 6. SK-50 (Sokol Mash, 12.7x99mm) — Anti-Materiel Semi-Auto DMR
# ---------------------------------------------------------------------------
def _sk50_receiver() -> MeshPart:
    p = MeshPart("sk50_receiver")
    # Long slab-side conventional anti-materiel receiver with twin spring housings
    p.add_beveled_box_z(-1.58, -1.68, -9.2, 1.58, 1.72, 8.8, 0.24, "gunmetal")
    # Twin side recoil buffer tubes (iconic semi-auto .50 silhouette)
    for s in (-1.0, 1.0):
        rx = s * 1.48
        p.add_oct_cyl_z(rx, 0.25, -8.8, 8.2, 0.36, 0.36, "phosphate", segs=10, cap0=True, cap1=True)
    # Recessed right ejection port & heavy steel bolt handle
    p.add_box(1.42, 0.15, -3.2, 1.66, 1.25, 2.8, "cavity")
    p.add_oct_cyl_z(2.15, 0.55, 0.8, 1.35, 0.34, 0.34, "steel", segs=10)
    # Full-length heavy slotted Picatinny rail + irons
    add_pic_rail(p, 0.88, 1.68, 2.24, -8.8, 7.6, base_mat="phosphate", tooth_mat="gunmetal")
    add_iron_sights(p, 2.20, 6.8, -8.2, height=0.88, mat="phosphate", hooded=False)
    # Skeletonized steel DMR stock with adjustable cheek riser
    add_stock_precision(p, z_front=8.6, y_top=1.18, length=12.6, mat="rubber", accent_mat="gunmetal")
    # Ergonomic grip + open guard + heavy bipod
    add_ergo_grip(p, z_top=4.6, y_top=-1.60, length=5.3, rake=1.70, width=1.42, depth=2.12, mat="rubber")
    add_trigger_guard_std(p, z_front=1.4, z_back=4.8, y_top=-1.62, depth=1.92, mat="phosphate")
    add_bipod_folded(p, z_mount=-8.6, y_mount=-1.62, mat="phosphate")
    return p


def _sk50_barrel() -> MeshPart:
    p = MeshPart("sk50_barrel")
    add_barrel_detailed(
        p, y=0.32, z_start=0.0, z_end=-27.5, r_base=1.06, r_muzzle=0.76,
        mat="blued_steel", segs=16, fluted=True, muzzle="wedge_brake", muzzle_mat="gunmetal",
    )
    return p


def _sk50_mag() -> MeshPart:
    p = MeshPart("sk50_mag")
    add_box_mag(p, z_top=0.0, y_top=0.0, height=5.4, depth=4.4, width=1.74, mat="phosphate", accent_mat="gunmetal")
    return p


GUNS = [
    {
        "id": "br55", "brand": "BRAMWELL ARMS", "name": "BR-55",
        "caliber": "5.56x45", "caliber_label": "5.56×45mm",
        "modes": ["auto", "burst", "semi"], "reload": 48, "durability": 5200, "reliability": 1.3,
        "stats": {"ergonomics": 48, "vertical_recoil": 88, "horizontal_recoil": 220, "rpm": 720, "noise": 74, "weight": 3.4, "accuracy": 1.5, "velocity": 890},
        "mag_capacity": 30, "mag_weight": 0.14,
        "sight": (0.0, 2.95, 3.4),
        "parts": {
            "br55_receiver": {"builder": _br55_receiver, "role": "root", "title": "BR-55 Receiver"},
            "br55_barrel": {"builder": _br55_barrel, "role": "barrel", "offset": (0.0, 0.0, -9.8), "title": "BR-55 Barrel"},
            "br55_mag": {"builder": _br55_mag, "role": "mag", "offset": (0.0, -2.4, 6.1), "title": "BR-55 Magazine"},
        },
    },
    {
        "id": "ek9", "brand": "EISENWERK", "name": "EK-9",
        "caliber": "9x19", "caliber_label": "9×19mm",
        "modes": ["auto", "burst", "semi"], "reload": 40, "durability": 5800, "reliability": 1.5,
        "stats": {"ergonomics": 62, "vertical_recoil": 68, "horizontal_recoil": 150, "rpm": 800, "noise": 50, "weight": 2.5, "accuracy": 2.4, "velocity": 400},
        "mag_capacity": 30, "mag_weight": 0.17,
        "sight": (0.0, 2.25, 4.8),
        "parts": {
            "ek9_receiver": {"builder": _ek9_receiver, "role": "root", "title": "EK-9 Receiver"},
            "ek9_barrel": {"builder": _ek9_barrel, "role": "barrel", "offset": (0.0, 0.0, -7.8), "title": "EK-9 Barrel"},
            "ek9_mag": {"builder": _ek9_mag, "role": "mag", "offset": (0.0, -2.2, -4.6), "title": "EK-9 Curved Magazine"},
        },
    },
    {
        "id": "rm870", "brand": "REDMESA ARMS", "name": "RM-870",
        "caliber": "12 gauge", "caliber_label": "12 gauge",
        "modes": ["semi"], "reload": 28, "durability": 6200, "reliability": 2.4,
        "stats": {"ergonomics": 52, "vertical_recoil": 360, "horizontal_recoil": 220, "rpm": 260, "noise": 84, "weight": 2.9, "accuracy": 7.5, "velocity": 395},
        "mag_capacity": 2, "mag_weight": 0.08,
        "sight": (0.0, 1.48, 2.4),
        "parts": {
            "rm870_receiver": {"builder": _rm870_receiver, "role": "root", "title": "RM-870 Break Action"},
            "rm870_barrel": {"builder": _rm870_barrel, "role": "barrel", "offset": (0.0, 0.0, -2.4), "title": "RM-870 Twin Barrels"},
            "rm870_chambers": {"builder": _rm870_chambers, "role": "mag", "offset": (0.0, 0.0, -2.4), "title": "RM-870 Twin Chambers", "tags": ["loose"]},
        },
    },
    {
        "id": "ib101", "brand": "IBERIA ARSENAL", "name": "IB-101",
        "caliber": "12 gauge", "caliber_label": "12 gauge",
        "modes": ["semi"], "reload": 14, "durability": 4800, "reliability": 1.9,
        "stats": {"ergonomics": 42, "vertical_recoil": 310, "horizontal_recoil": 200, "rpm": 210, "noise": 82, "weight": 3.8, "accuracy": 6.2, "velocity": 415},
        "mag_capacity": 7, "mag_weight": 0.35,
        "sight": (0.0, 2.35, 3.0),
        "parts": {
            "ib101_receiver": {"builder": _ib101_receiver, "role": "root", "title": "IB-101 Receiver"},
            "ib101_barrel": {"builder": _ib101_barrel, "role": "barrel", "offset": (0.0, 0.0, -5.0), "title": "IB-101 Barrel"},
            "ib101_tube": {"builder": _ib101_tube, "role": "mag", "offset": (0.0, 0.0, -5.0), "title": "IB-101 Tube Magazine", "tags": ["loose"]},
        },
    },
    {
        "id": "lm50", "brand": "LONGMEN", "name": "LM-50",
        "caliber": "12.7x99", "caliber_label": "12.7×99mm",
        "modes": ["bolt"], "reload": 78, "durability": 2600, "reliability": 1.5, "cycle": 28,
        "stats": {"ergonomics": 14, "vertical_recoil": 490, "horizontal_recoil": 240, "rpm": 65, "noise": 126, "weight": 11.4, "accuracy": 0.75, "velocity": 890},
        "mag_capacity": 5, "mag_weight": 0.52,
        "sight": (0.0, 2.95, 7.8),
        "parts": {
            "lm50_receiver": {"builder": _lm50_receiver, "role": "root", "title": "LM-50 Bullpup Chassis"},
            "lm50_barrel": {"builder": _lm50_barrel, "role": "barrel", "offset": (0.0, 0.0, -11.6), "title": "LM-50 Fluted Barrel"},
            "lm50_mag": {"builder": _lm50_mag, "role": "mag", "offset": (0.0, -1.9, 6.2), "title": "LM-50 Magazine"},
        },
    },
    {
        "id": "sk50", "brand": "SOKOL MASH", "name": "SK-50",
        "caliber": "12.7x99", "caliber_label": "12.7×99mm",
        "modes": ["semi"], "reload": 86, "durability": 2400, "reliability": 1.4,
        "stats": {"ergonomics": 8, "vertical_recoil": 540, "horizontal_recoil": 280, "rpm": 95, "noise": 130, "weight": 13.8, "accuracy": 0.9, "velocity": 860},
        "mag_capacity": 10, "mag_weight": 0.68,
        "sight": (0.0, 2.68, 6.8),
        "parts": {
            "sk50_receiver": {"builder": _sk50_receiver, "role": "root", "title": "SK-50 Receiver"},
            "sk50_barrel": {"builder": _sk50_barrel, "role": "barrel", "offset": (0.0, 0.0, -9.0), "title": "SK-50 Heavy Barrel"},
            "sk50_mag": {"builder": _sk50_mag, "role": "mag", "offset": (0.0, -1.6, -3.8), "title": "SK-50 Magazine"},
        },
    },
]


if __name__ == "__main__":
    register_gun_batch("batch_a1", GUNS)
