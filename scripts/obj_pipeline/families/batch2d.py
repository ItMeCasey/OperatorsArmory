"""Batch 2D — Precision Rifles & Sidearms (36 parts):
ap30 (10), ap50 (3), sr338 (3), m9c (5), lm92 (5), m45 (2), r6 (8).

Authentic silhouettes: cylindrical bolt actions with swept bolt handle, walnut &
chassis sniper stocks, compact semi-auto pistols with serrated slides, and the R6
revolver with 6-chamber brass-rimmed cylinder & curved wood/rubber grips.
"""
from __future__ import annotations

from ..mesh import MeshPart


# =============================================================================
# APEX AP-30 / AP-50 & NORDVIK SR-338 (Precision bolt-action rifles)
# =============================================================================

def build_ap30_action() -> MeshPart:
    p = MeshPart("ap30_action")
    # Cylindrical machined steel receiver ring
    p.add_oct_cyl_z(0.0, 0.25, -5.58, 6.02, 1.38, 1.38, "blued_steel", segs=10, cap0=True, cap1=True)
    # Full-length top Picatinny scope rail
    p.add_beveled_box_z(-1.02, 1.38, -5.35, 1.02, 1.84, 5.85, 0.14, "phosphate")
    # Right-side open loading/ejection port
    p.add_box(1.18, -0.25, -3.55, 1.44, 0.85, 1.20, "cavity", skip=("nx",))
    # Integrated lower recoil lug & trigger housing
    p.add_beveled_box_z(-1.26, -2.05, -4.95, 1.26, -0.35, 4.90, 0.20, "phosphate")
    p.add_prism_x([
        (1.65, -3.72), (4.65, -3.72), (5.25, -3.05), (5.25, -1.95),
        (4.92, -1.95), (4.92, -2.95), (4.50, -3.40), (1.65, -3.40)
    ], -0.34, 0.34, "phosphate")
    p.add_prism_x([(3.10, -3.15), (3.42, -3.08), (3.50, -2.05), (3.20, -2.05)], -0.16, 0.16, "steel")
    return p


def build_ap50_action() -> MeshPart:
    p = build_ap30_action()
    p.name = "ap50_action"
    p.add_beveled_box_z(-1.58, -1.25, -5.55, 1.58, 1.35, -3.20, 0.28, "phosphate")
    return p


def build_sr338_action() -> MeshPart:
    p = build_ap30_action()
    p.name = "sr338_action"
    return p


def build_ap30_bolt() -> MeshPart:
    """Machined stainless steel bolt body with swept tactical handle knob."""
    p = MeshPart("ap30_bolt")
    p.add_oct_cyl_z(0.0, 0.0, -1.45, 2.25, 0.72, 0.72, "steel", segs=8, cap0=True, cap1=True)
    # Swept downward bolt handle shaft
    p.add_prism_x([(-0.45, -0.15), (0.65, -0.15), (1.45, -2.25), (0.85, -2.25)], 0.55, 2.35, "steel")
    # Oversized knurled tactical bolt knob
    p.add_oct_cyl_z(2.25, -2.25, 0.70, 1.65, 0.44, 0.44, "phosphate", segs=8, cap0=True, cap1=True)
    return p


def build_ap30_barrel_long() -> MeshPart:
    p = MeshPart("ap30_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -6.5, 0.1, 0.90, 0.94, "blued_steel", segs=10, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -31.8, -6.5, 0.64, 0.84, "blued_steel", segs=10, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -32.51, -31.8, 0.70, 0.70, "steel", segs=10, cap0=True, cap1=False)
    return p


def build_ap30_barrel_short() -> MeshPart:
    p = MeshPart("ap30_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -6.0, 0.1, 0.90, 0.94, "blued_steel", segs=10, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -26.4, -6.0, 0.64, 0.84, "blued_steel", segs=10, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -27.09, -26.4, 0.70, 0.70, "steel", segs=10, cap0=True, cap1=False)
    return p


def build_ap30_chassis() -> MeshPart:
    """Modern CNC aluminum sniper chassis with vented forend."""
    p = MeshPart("ap30_chassis")
    p.add_beveled_box_z(-1.46, -1.65, -17.35, 1.46, 0.85, 8.35, 0.34, "od_green")
    p.add_beveled_box_z(-1.54, -3.25, -5.80, 1.54, -0.95, 0.20, 0.26, "phosphate")
    # Vented M-LOK style forend slots
    for z in (-15.8, -13.0, -10.2, -7.4):
        p.add_box(1.40, -0.85, z, 1.50, -0.05, z + 1.55, "cavity", skip=("nx",))
        p.add_box(-1.50, -0.85, z, -1.40, -0.05, z + 1.55, "cavity", skip=("px",))
    # Rear raised bedding shoulders
    p.add_beveled_box_z(-1.44, 0.55, 5.20, 1.44, 1.32, 8.35, 0.24, "gunmetal")
    return p


def build_ap50_chassis() -> MeshPart:
    p = build_ap30_chassis()
    p.name = "ap50_chassis"
    return p


def build_sr338_chassis() -> MeshPart:
    p = build_ap30_chassis()
    p.name = "sr338_chassis"
    return p


def build_ap30_chassis_walnut() -> MeshPart:
    """Classic full-length carved walnut hunting rifle stock."""
    p = MeshPart("ap30_chassis_walnut")
    # Forend & action bed
    p.add_beveled_box_z(-1.42, -1.85, -17.35, 1.42, 0.48, 5.40, 0.46, "wood")
    # Pistol grip wrist flowing into Monte Carlo buttstock
    p.add_prism_x([
        (3.80, -2.55), (7.20, -4.95), (9.60, -2.85), (20.80, -5.45),
        (20.80, 0.45), (10.50, 0.35), (6.50, -0.45), (3.80, 0.35)
    ], -1.36, 1.36, "wood")
    p.add_beveled_box_z(-1.40, -5.58, 20.75, 1.40, 0.50, 21.68, 0.30, "rubber")
    return p


def build_ap30_magazine() -> MeshPart:
    p = MeshPart("ap30_magazine")
    p.add_beveled_box_z(-1.12, -4.15, -2.22, 1.12, 1.52, 2.22, 0.22, "phosphate")
    p.add_beveled_box_z(-1.18, -4.45, -2.28, 1.18, -4.05, 2.28, 0.16, "rubber")
    return p


def build_ap30_magazine_short() -> MeshPart:
    p = MeshPart("ap30_magazine_short")
    p.add_beveled_box_z(-1.12, -1.85, -2.22, 1.12, 1.52, 2.22, 0.22, "phosphate")
    p.add_beveled_box_z(-1.18, -2.15, -2.28, 1.18, -1.75, 2.28, 0.16, "rubber")
    return p


def build_sr338_magazine() -> MeshPart:
    p = build_ap30_magazine_short()
    p.name = "sr338_magazine"
    return p


def build_ap50_magazine() -> MeshPart:
    p = build_ap30_magazine()
    p.name = "ap50_magazine"
    return p


def build_ap30_stock() -> MeshPart:
    """Folding precision sniper buttstock with raised cheek riser & recoil pad."""
    p = MeshPart("ap30_stock")
    p.add_beveled_box_z(-1.26, -1.25, -0.05, 1.38, 1.18, 1.85, 0.24, "phosphate")
    p.add_prism_x([
        (1.65, -0.85), (13.35, -0.85), (13.35, -4.55), (10.50, -4.55), (6.50, -2.35), (1.65, -1.15)
    ], -1.12, 1.12, "od_green")
    # Adjustable cheek riser
    p.add_beveled_box_z(-1.18, 0.85, 3.80, 1.18, 2.18, 11.40, 0.30, "rubber")
    # Thick rubber buttpad
    p.add_beveled_box_z(-1.32, -4.78, 13.30, 1.32, 1.25, 14.26, 0.28, "rubber")
    return p


def build_ap30_stock_adapter() -> MeshPart:
    p = MeshPart("ap30_stock_adapter")
    p.add_beveled_box_z(-1.40, -0.40, 0.0, 1.40, 0.84, 1.18, 0.24, "phosphate")
    return p


# =============================================================================
# MAREK M9C, M45 & LONGMEN LM-92 (Compact tactical semi-auto pistols)
# =============================================================================

def build_m9c_frame() -> MeshPart:
    p = MeshPart("m9c_frame")
    # Lower dust cover rail frame
    p.add_beveled_box_z(-1.22, -1.78, -7.45, 1.22, -0.35, 4.95, 0.20, "polymer_fde")
    # Angled textured grip
    p.add_swept_chamfer_x([
        (0.55, 4.10, -0.40, 1.20),
        (1.05, 4.45, -3.45, 1.24),
        (1.65, 4.95, -6.58, 1.26),
    ], "polymer_fde", ch=0.22)
    # Squared tactical trigger guard
    p.add_prism_x([
        (-2.90, -0.45), (-2.90, -3.45), (0.85, -3.45), (0.85, -3.05),
        (-2.45, -3.05), (-2.45, -0.45)
    ], -0.42, 0.42, "polymer_fde")
    p.add_prism_x([(-0.95, -2.55), (-0.65, -2.50), (-0.55, -0.85), (-0.85, -0.85)], -0.18, 0.18, "steel")
    # Flared magwell lip
    p.add_beveled_box_z(-1.32, -6.68, 1.55, 1.32, -6.15, 5.01, 0.16, "phosphate")
    return p


def build_m45_frame() -> MeshPart:
    p = build_m9c_frame()
    p.name = "m45_frame"
    return p


def build_m9c_slide() -> MeshPart:
    p = MeshPart("m9c_slide")
    p.add_beveled_box_z(-1.34, 0.0, -7.84, 1.34, 1.90, 3.58, 0.30, "blued_steel")
    # Ejection port & stainless barrel hood glint
    p.add_box(1.18, 0.72, -3.55, 1.36, 1.88, -0.35, "steel", skip=("nx",))
    # Rear cocking serrations
    for z in (1.45, 2.05, 2.65):
        p.add_box(-1.36, 0.25, z, 1.36, 1.65, z + 0.24, "cavity")
    # White-dot front & rear iron sights
    p.add_box(-0.28, 1.86, -7.45, 0.28, 2.12, -6.85, "steel")
    p.add_box(-0.72, 1.86, 2.75, 0.72, 2.12, 3.35, "phosphate")
    return p


def build_m9c_barrel() -> MeshPart:
    p = MeshPart("m9c_barrel")
    p.add_oct_cyl_z(0.0, 0.0, -7.48, 0.85, 0.54, 0.54, "steel", segs=8, cap0=True, cap1=True)
    return p


def build_m9c_magazine() -> MeshPart:
    p = MeshPart("m9c_magazine")
    p.add_swept_rect_x([
        (-1.45, 1.35, 5.00, 0.98),
        (-2.15, 1.15, -0.55, 1.04),
    ], "blued_steel")
    p.add_swept_rect_x([(-2.34, 1.62, -0.65, 1.24), (-2.34, 1.62, -1.14, 1.24)], "rubber")
    return p


def build_m45_magazine() -> MeshPart:
    p = build_m9c_magazine()
    p.name = "m45_magazine"
    return p


def build_m9c_magazine_long() -> MeshPart:
    p = MeshPart("m9c_magazine_long")
    p.add_swept_rect_x([
        (-1.45, 1.35, 5.00, 0.98),
        (-2.30, 2.55, -4.85, 1.06),
    ], "blued_steel")
    p.add_swept_rect_x([(-2.34, 2.64, -4.80, 1.24), (-2.34, 2.64, -5.34, 1.24)], "rubber")
    return p


def build_lm92_frame() -> MeshPart:
    p = MeshPart("lm92_frame")
    p.add_beveled_box_z(-1.32, -1.95, -5.75, 1.32, -0.35, 5.35, 0.24, "phosphate")
    p.add_swept_chamfer_x([
        (0.80, 4.45, -0.45, 1.26),
        (1.30, 4.85, -3.85, 1.30),
        (1.90, 5.35, -7.35, 1.32),
    ], "phosphate", ch=0.24)
    p.add_prism_x([
        (-2.65, -0.45), (-2.65, -3.55), (0.95, -3.55), (0.95, -3.15),
        (-2.20, -3.15), (-2.20, -0.45)
    ], -0.42, 0.42, "phosphate")
    return p


def build_lm92_slide() -> MeshPart:
    p = MeshPart("lm92_slide")
    p.add_beveled_box_z(-1.46, 0.0, -6.32, 1.46, 2.08, 3.88, 0.34, "gunmetal")
    p.add_box(1.30, 0.80, -3.20, 1.48, 2.04, -0.25, "steel", skip=("nx",))
    p.add_box(-0.28, 2.04, -6.00, 0.28, 2.34, -5.35, "steel")
    p.add_box(-0.74, 2.04, 3.05, 0.74, 2.34, 3.65, "phosphate")
    return p


def build_lm92_barrel() -> MeshPart:
    p = MeshPart("lm92_barrel")
    p.add_oct_cyl_z(0.0, 0.0, -6.58, 0.85, 0.56, 0.56, "steel", segs=8, cap0=True, cap1=True)
    return p


def build_lm92_magazine() -> MeshPart:
    p = MeshPart("lm92_magazine")
    p.add_swept_rect_x([(-1.45, 1.35, 5.38, 1.02), (-2.20, 1.80, -0.70, 1.08)], "phosphate")
    p.add_swept_rect_x([(-2.28, 1.90, -0.70, 1.30), (-2.28, 1.90, -1.22, 1.30)], "rubber")
    return p


def build_lm92_magazine_long() -> MeshPart:
    p = MeshPart("lm92_magazine_long")
    p.add_swept_rect_x([(-1.45, 1.35, 5.38, 1.02), (-2.25, 2.28, -2.55, 1.08)], "phosphate")
    p.add_swept_rect_x([(-2.28, 2.36, -2.55, 1.30), (-2.28, 2.36, -3.06, 1.30)], "rubber")
    return p


# =============================================================================
# MAREK R6 (.357 Magnum Revolver)
# =============================================================================

def build_r6_frame() -> MeshPart:
    p = MeshPart("r6_frame")
    # Classic revolver top strap & rear sight bridge above cylinder window
    p.add_beveled_box_z(-1.12, 1.15, -0.88, 1.12, 2.02, 4.95, 0.24, "blued_steel")
    # Bottom frame strap beneath cylinder window
    p.add_beveled_box_z(-1.12, -2.95, -0.88, 1.12, -2.20, 4.95, 0.20, "blued_steel")
    # Standing breech / rear recoil shield
    p.add_beveled_box_z(-1.48, -2.85, 3.85, 1.48, 1.75, 6.45, 0.36, "blued_steel")
    # Exposed cocking hammer spur
    p.add_prism_x([(5.20, 0.55), (6.50, 0.65), (7.95, 1.95), (7.10, 2.05)], -0.34, 0.34, "steel")
    # Curved trigger guard
    p.add_prism_x([
        (0.50, -4.95), (3.65, -4.95), (4.55, -3.85), (4.55, -2.45),
        (4.15, -2.45), (4.15, -3.70), (3.45, -4.55), (0.50, -4.55)
    ], -0.38, 0.38, "blued_steel")
    p.add_prism_x([(2.15, -4.15), (2.48, -4.08), (2.55, -2.60), (2.22, -2.60)], -0.18, 0.18, "steel")
    return p


def build_r6_cylinder() -> MeshPart:
    """6-chamber fluted revolver cylinder with brass cartridge rims on rear face."""
    p = MeshPart("r6_cylinder")
    p.add_oct_cyl_z(0.0, 0.0, -0.05, 3.86, 1.54, 1.54, "blued_steel", segs=12, cap0=True, cap1=True)
    # 6 brass .357 cartridge rims peeking from the chambers
    import math
    for i in range(6):
        ang = math.radians(i * 60.0 + 30.0)
        cx, cy = math.cos(ang) * 0.88, math.sin(ang) * 0.88
        p.add_oct_cyl_z(cx, cy, 3.84, 3.88, 0.36, 0.36, "brass", segs=6, cap0=False, cap1=True)
    return p


def build_r6_cylinder_heavy() -> MeshPart:
    p = build_r6_cylinder()
    p.name = "r6_cylinder_heavy"
    return p


def build_r6_barrel_short() -> MeshPart:
    p = MeshPart("r6_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -4.29, 0.1, 0.80, 0.80, "blued_steel", segs=8, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_beveled_box_z(-0.56, -1.72, -4.22, 0.56, -0.35, 0.05, 0.16, "blued_steel")
    p.add_prism_x([(-4.22, 0.72), (-2.90, 0.72), (-3.90, 1.92), (-4.22, 1.92)], -0.24, 0.24, "amber")
    return p


def build_r6_barrel_medium() -> MeshPart:
    p = MeshPart("r6_barrel_medium")
    p.add_oct_cyl_z(0.0, 0.0, -6.83, 0.1, 0.80, 0.80, "blued_steel", segs=8, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_beveled_box_z(-0.56, -1.72, -6.75, 0.56, -0.35, 0.05, 0.16, "blued_steel")
    p.add_prism_x([(-6.75, 0.72), (-5.20, 0.72), (-6.35, 1.92), (-6.75, 1.92)], -0.24, 0.24, "amber")
    return p


def build_r6_barrel_long() -> MeshPart:
    p = MeshPart("r6_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -10.22, 0.1, 0.82, 0.82, "blued_steel", segs=8, cap0=True, cap1=False, lens_cap0="cavity")
    # Classic Python-style full underlug & ventilated top rib
    p.add_beveled_box_z(-0.58, -2.10, -10.15, 0.58, -0.35, 0.05, 0.18, "blued_steel")
    p.add_box(-0.34, 1.15, -10.05, 0.34, 1.50, -0.35, "blued_steel")
    for z in (-8.5, -6.0, -3.5, -1.2):
        p.add_box(-0.30, 0.70, z, 0.30, 1.20, z + 0.85, "blued_steel")
    p.add_prism_x([(-10.10, 1.45), (-8.70, 1.45), (-9.80, 1.95), (-10.10, 1.95)], -0.24, 0.24, "amber")
    return p


def build_r6_grip_wood() -> MeshPart:
    p = MeshPart("r6_grip_wood")
    p.add_swept_chamfer_x([
        (-1.25, 1.65, 0.70, 1.12),
        (-0.55, 2.35, -2.45, 1.18),
        (0.35, 3.40, -6.18, 1.22),
    ], "wood", ch=0.30)
    return p


def build_r6_grip_rubber() -> MeshPart:
    p = MeshPart("r6_grip_rubber")
    p.add_swept_chamfer_x([
        (-1.25, 1.65, 0.70, 1.12),
        (-0.55, 2.35, -2.45, 1.18),
        (0.35, 3.40, -6.18, 1.22),
    ], "rubber", ch=0.30)
    return p


PARTS = {
    "ap30_action": build_ap30_action,
    "ap50_action": build_ap50_action,
    "sr338_action": build_sr338_action,
    "ap30_bolt": build_ap30_bolt,
    "ap30_barrel_long": build_ap30_barrel_long,
    "ap30_barrel_short": build_ap30_barrel_short,
    "ap30_chassis": build_ap30_chassis,
    "ap50_chassis": build_ap50_chassis,
    "sr338_chassis": build_sr338_chassis,
    "ap30_chassis_walnut": build_ap30_chassis_walnut,
    "ap30_magazine": build_ap30_magazine,
    "ap30_magazine_short": build_ap30_magazine_short,
    "sr338_magazine": build_sr338_magazine,
    "ap50_magazine": build_ap50_magazine,
    "ap30_stock": build_ap30_stock,
    "ap30_stock_adapter": build_ap30_stock_adapter,
    "m9c_frame": build_m9c_frame,
    "m45_frame": build_m45_frame,
    "m9c_slide": build_m9c_slide,
    "m9c_barrel": build_m9c_barrel,
    "m9c_magazine": build_m9c_magazine,
    "m45_magazine": build_m45_magazine,
    "m9c_magazine_long": build_m9c_magazine_long,
    "lm92_frame": build_lm92_frame,
    "lm92_slide": build_lm92_slide,
    "lm92_barrel": build_lm92_barrel,
    "lm92_magazine": build_lm92_magazine,
    "lm92_magazine_long": build_lm92_magazine_long,
    "r6_frame": build_r6_frame,
    "r6_cylinder": build_r6_cylinder,
    "r6_cylinder_heavy": build_r6_cylinder_heavy,
    "r6_barrel_short": build_r6_barrel_short,
    "r6_barrel_medium": build_r6_barrel_medium,
    "r6_barrel_long": build_r6_barrel_long,
    "r6_grip_wood": build_r6_grip_wood,
    "r6_grip_rubber": build_r6_grip_rubber,
}

WEAPONS = [
    {"id": "ap30",  "brand": "APEX",    "name": "AP-30",  "caliber": "7.62\u00d751mm", "build": "ap30",  "budget_tris": 1650},
    {"id": "ap50",  "brand": "APEX",    "name": "AP-50",  "caliber": "12.7\u00d799mm", "build": "ap50",  "budget_tris": 1700},
    {"id": "sr338", "brand": "NORDVIK", "name": "SR-338", "caliber": ".338 Lapua",     "build": "sr338", "budget_tris": 1650},
    {"id": "m9c",   "brand": "MAREK",   "name": "M9C",    "caliber": "9\u00d719mm",    "build": "m9c",   "budget_tris": 950},
    {"id": "lm92",  "brand": "LONGMEN", "name": "LM-92",  "caliber": "5.8\u00d721mm",  "build": "lm92",  "budget_tris": 950},
    {"id": "m45",   "brand": "MAREK",   "name": "M45",    "caliber": ".45 ACP",        "build": "m45",   "budget_tris": 950},
    {"id": "r6",    "brand": "MAREK",   "name": "R6",     "caliber": ".357 Magnum",    "build": "r6",    "budget_tris": 950},
]
