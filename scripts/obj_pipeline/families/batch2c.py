"""Batch 2C — Shotguns & LMGs / HMGs (34 parts):
g12 (13), sg8 (5), iw60 (9), mg51 (5), hmg12 (2).

Authentic silhouettes: 12ga pump with wood/poly furniture & red-brass side saddle,
box/drum-fed SG-8, belt-fed IW-60/MG-51/HMG-12 with brass belt links & heavy ammo boxes.
"""
from __future__ import annotations

from ..mesh import MeshPart


# =============================================================================
# GARRISON G-12 (12ga pump-action shotgun)
# =============================================================================

def build_g12_receiver() -> MeshPart:
    p = MeshPart("g12_receiver")
    p.add_beveled_box_z(-1.38, -2.15, -6.50, 1.38, 1.56, 6.02, 0.44, "blued_steel")
    # Recessed chrome bolt in side ejection port
    p.add_box(1.28, -0.55, -3.95, 1.44, 0.85, 0.35, "cavity", skip=("nx",))
    p.add_box(1.34, -0.35, -3.65, 1.48, 0.65, -0.05, "steel", skip=("nx",))
    # Trigger guard & safety button
    p.add_prism_x([
        (-0.80, -4.25), (2.40, -4.25), (3.10, -3.60), (3.10, -2.10),
        (2.75, -2.10), (2.75, -3.45), (2.25, -3.92), (-0.80, -3.92)
    ], -0.36, 0.36, "phosphate")
    p.add_prism_x([(1.15, -3.68), (1.48, -3.60), (1.58, -2.35), (1.25, -2.35)], -0.18, 0.18, "steel")
    # Bottom loading port recess
    p.add_box(-0.92, -2.22, -4.85, 0.92, -2.05, -1.10, "cavity", skip=("py",))
    return p


def build_g12_barrel_long() -> MeshPart:
    """Long 28-inch field barrel with ventilated top rib & brass bead."""
    p = MeshPart("g12_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -35.25, 0.1, 0.82, 0.86, "blued_steel", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    # Ventilated rib posts + flat sighting rail
    p.add_box(-0.34, 1.15, -34.95, 0.34, 1.44, -0.45, "phosphate")
    for z in (-32.0, -27.5, -23.0, -18.5, -14.0, -9.5, -5.0):
        p.add_box(-0.28, 0.72, z, 0.28, 1.18, z + 0.75, "blued_steel")
    # Brass front bead
    p.add_oct_cyl_y(0.0, -34.75, 1.42, 1.66, 0.18, 0.18, "brass", segs=6, cap0=False, cap1=True)
    # Barrel hanger ring down to magazine tube
    p.add_box(-0.62, -1.96, -15.8, 0.62, -0.65, -14.6, "blued_steel")
    return p


def build_g12_barrel_short() -> MeshPart:
    """Compact 18.5-inch tactical/breacher cylinder-bore barrel."""
    p = MeshPart("g12_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -25.09, 0.1, 0.84, 0.86, "blued_steel", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_box(-0.36, 0.78, -24.6, 0.36, 1.48, -23.6, "steel")
    p.add_box(-0.62, -1.96, -15.8, 0.62, -0.65, -14.6, "blued_steel")
    return p


def build_g12_tube_standard() -> MeshPart:
    p = MeshPart("g12_tube_standard")
    p.add_oct_cyl_z(0.0, 0.0, -18.10, 0.1, 0.72, 0.72, "blued_steel", segs=8, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -18.10, -16.95, 0.86, 0.86, "phosphate", segs=8, cap0=True, cap1=True)
    return p


def build_g12_tube_extended() -> MeshPart:
    p = MeshPart("g12_tube_extended")
    p.add_oct_cyl_z(0.0, 0.0, -24.60, 0.1, 0.72, 0.72, "blued_steel", segs=8, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -24.60, -23.45, 0.86, 0.86, "phosphate", segs=8, cap0=True, cap1=True)
    # Barrel-to-tube tactical clamp
    p.add_beveled_box_z(-1.18, -0.75, -21.8, 1.18, 1.04, -20.5, 0.22, "phosphate")
    return p


def build_g12_pump_wood() -> MeshPart:
    p = MeshPart("g12_pump_wood")
    p.add_beveled_box_z(-1.82, -1.32, -9.35, 1.82, 1.08, 0.55, 0.58, "wood")
    for z in (-8.2, -6.5, -4.8, -3.1, -1.4):
        p.add_box(-1.86, -1.05, z, 1.86, 0.45, z + 0.38, "cavity")
    # Action bars into receiver
    p.add_box(-1.05, 0.35, 0.45, -0.82, 0.72, 1.58, "steel")
    p.add_box(0.82, 0.35, 0.45, 1.05, 0.72, 1.58, "steel")
    return p


def build_g12_pump_poly() -> MeshPart:
    p = MeshPart("g12_pump_poly")
    p.add_beveled_box_z(-1.82, -1.32, -9.35, 1.82, 1.08, 0.55, 0.52, "phosphate")
    for z in (-8.2, -6.5, -4.8, -3.1, -1.4):
        p.add_box(-1.86, -1.05, z, 1.86, 0.45, z + 0.38, "rubber")
    p.add_box(-1.05, 0.35, 0.45, -0.82, 0.72, 1.58, "steel")
    p.add_box(0.82, 0.35, 0.45, 1.05, 0.72, 1.58, "steel")
    return p


def build_g12_pump_rail() -> MeshPart:
    p = build_g12_pump_poly()
    p.name = "g12_pump_rail"
    p.add_beveled_box_z(-1.08, -1.84, -8.85, 1.08, -1.28, -0.15, 0.14, "gunmetal")
    return p


def build_g12_stock_wood() -> MeshPart:
    p = MeshPart("g12_stock_wood")
    p.add_prism_x([
        (-0.10, -1.45), (3.40, -2.55), (14.40, -5.35), (14.40, 0.75),
        (3.40, 0.92), (-0.10, 0.96)
    ], -1.32, 1.32, "wood")
    p.add_beveled_box_z(-1.35, -5.55, 14.35, 1.35, 0.92, 15.06, 0.30, "rubber")
    return p


def build_g12_stock_poly() -> MeshPart:
    p = MeshPart("g12_stock_poly")
    p.add_prism_x([
        (-0.10, -1.45), (3.40, -2.55), (14.40, -5.35), (14.40, 0.75),
        (3.40, 0.92), (-0.10, 0.96)
    ], -1.32, 1.32, "phosphate")
    p.add_beveled_box_z(-1.35, -5.55, 14.35, 1.35, 0.92, 15.06, 0.30, "rubber")
    return p


def build_g12_stock_adapter() -> MeshPart:
    p = MeshPart("g12_stock_adapter")
    p.add_beveled_box_z(-1.32, -2.10, -0.08, 1.32, 1.28, 3.58, 0.28, "phosphate")
    return p


def build_g12_top_rail() -> MeshPart:
    p = MeshPart("g12_top_rail")
    p.add_beveled_box_z(-1.10, -0.08, -6.08, 1.10, 0.44, 5.08, 0.14, "phosphate")
    for z in (-5.6, -3.4, -1.2, 1.0, 3.2):
        p.add_box(-1.18, 0.38, z, 1.18, 0.74, z + 0.96, "phosphate", skip=("ny",))
    return p


def build_g12_shell_carrier() -> MeshPart:
    """6-shell side saddle showing crimson-amber hulls & brass rims."""
    p = MeshPart("g12_shell_carrier")
    p.add_beveled_box_z(-0.32, -1.25, -3.28, 0.04, 0.85, 3.28, 0.10, "phosphate")
    for z in (-2.65, -1.58, -0.52, 0.54, 1.60, 2.66):
        p.add_oct_cyl_y(-0.62, z, -1.15, 0.95, 0.34, 0.34, "laser_lens", segs=8, cap0=False, cap1=True)
        p.add_oct_cyl_y(-0.62, z, 0.95, 1.48, 0.35, 0.35, "brass", segs=8, cap0=False, cap1=True)
    return p


# =============================================================================
# VOLGA SG-8 (12ga box/drum-fed tactical shotgun)
# =============================================================================

def build_sg8_receiver() -> MeshPart:
    p = MeshPart("sg8_receiver")
    p.add_beveled_box_z(-1.50, -2.50, -6.50, 1.50, 1.88, 6.02, 0.32, "phosphate")
    p.add_box(1.42, -0.25, -3.95, 1.56, 1.05, 0.15, "cavity", skip=("nx",))
    p.add_box(1.46, 0.0, -3.65, 1.58, 0.80, -0.35, "steel", skip=("nx",))
    p.add_beveled_box_z(-1.42, -3.75, -5.20, 1.42, -2.40, -0.35, 0.22, "gunmetal")
    p.add_prism_x([
        (-0.30, -4.30), (2.40, -4.30), (3.10, -3.55), (3.10, -2.40),
        (2.75, -2.40), (2.75, -3.45), (2.25, -3.95), (-0.30, -3.95)
    ], -0.36, 0.36, "phosphate")
    return p


def build_sg8_handguard_poly() -> MeshPart:
    p = MeshPart("sg8_handguard_poly")
    p.add_beveled_box_z(-1.80, -2.32, -8.38, 1.80, 0.88, 0.02, 0.44, "phosphate")
    for z in (-7.2, -5.0, -2.8):
        p.add_box(1.74, -0.95, z, 1.84, 0.05, z + 1.0, "cavity", skip=("nx",))
        p.add_box(-1.84, -0.95, z, -1.74, 0.05, z + 1.0, "cavity", skip=("px",))
    return p


def build_sg8_handguard_rail() -> MeshPart:
    p = build_sg8_handguard_poly()
    p.name = "sg8_handguard_rail"
    p.add_beveled_box_z(-1.08, -2.76, -8.25, 1.08, -2.28, -0.15, 0.14, "gunmetal")
    return p


def build_sg8_magazine() -> MeshPart:
    p = MeshPart("sg8_magazine")
    p.add_beveled_box_z(-1.26, -4.35, -1.82, 1.26, 0.28, 1.82, 0.24, "phosphate")
    p.add_beveled_box_z(-1.28, -4.40, -1.85, 1.28, -3.95, 1.85, 0.20, "rubber")
    return p


def build_sg8_drum() -> MeshPart:
    p = MeshPart("sg8_drum")
    p.add_beveled_box_z(-1.12, -2.50, -1.70, 1.12, 1.98, 1.70, 0.22, "phosphate")
    p.add_oct_cyl_z(0.0, -3.45, -2.08, 2.08, 2.75, 2.75, "phosphate", segs=12, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, -3.45, -2.12, -2.02, 1.55, 1.55, "steel", segs=10, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -3.45, 2.02, 2.12, 1.55, 1.55, "steel", segs=10, cap0=False, cap1=True)
    return p


# =============================================================================
# IRONWORKS IW-60 (5.56x45mm SAW / LMG)
# =============================================================================

def build_iw60_receiver() -> MeshPart:
    p = MeshPart("iw60_receiver")
    p.add_beveled_box_z(-1.92, -2.85, -8.55, 1.92, 1.38, 9.68, 0.34, "gunmetal")
    # Heavy stamped side rails & ejection chute
    p.add_box(1.88, -0.75, -5.20, 2.18, 0.65, -0.35, "cavity", skip=("nx",))
    # Visible brass ammo belt links entering left feed tray!
    p.add_beveled_box_z(-2.05, 0.10, -5.20, -1.75, 0.95, -2.05, 0.10, "brass")
    # Trigger housing
    p.add_prism_x([
        (1.60, -4.35), (5.20, -4.35), (5.95, -3.60), (5.95, -2.70),
        (5.55, -2.70), (5.55, -3.45), (5.05, -4.00), (1.60, -4.00)
    ], -0.44, 0.44, "phosphate")
    # Heavy rear buffer plate
    p.add_beveled_box_z(-1.82, -2.55, 8.95, 1.82, 1.48, 9.72, 0.28, "phosphate")
    # Charging handle on right side
    p.add_box(1.90, -0.25, 2.15, 2.75, 0.45, 3.35, "steel")
    return p


def build_iw60_cover() -> MeshPart:
    p = MeshPart("iw60_cover")
    p.add_beveled_box_z(-1.68, -0.05, -12.88, 1.68, 1.38, 0.28, 0.32, "phosphate")
    p.add_beveled_box_z(-0.88, 1.34, -2.40, 0.88, 2.28, -0.20, 0.16, "steel")
    return p


def build_iw60_cover_rail() -> MeshPart:
    p = MeshPart("iw60_cover_rail")
    p.add_beveled_box_z(-1.68, -0.05, -12.88, 1.68, 1.24, 0.28, 0.28, "gunmetal")
    p.add_beveled_box_z(-1.14, 1.20, -12.50, 1.14, 1.58, -0.20, 0.14, "phosphate")
    return p


def build_iw60_barrel_long() -> MeshPart:
    p = MeshPart("iw60_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -23.6, 0.1, 0.92, 0.98, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -24.38, -23.6, 0.98, 0.98, "steel", segs=8, cap0=True, cap1=False)
    # Heavy gas regulator tube underneath
    p.add_oct_cyl_z(0.0, -1.35, -15.6, -1.0, 0.54, 0.54, "blued_steel", segs=6, cap0=True, cap1=False)
    # Front sight tower
    p.add_prism_x([(-16.2, 0.5), (-14.5, 0.5), (-14.8, 2.68), (-15.8, 2.68)], -0.68, 0.68, "phosphate")
    # Angled carry handle
    p.add_box(-0.42, 1.05, -6.4, 0.42, 2.45, -5.6, "steel")
    p.add_oct_cyl_z(0.0, 2.38, -5.8, -1.8, 0.44, 0.44, "polymer_fde", segs=6, cap0=True, cap1=True)
    return p


def build_iw60_barrel_short() -> MeshPart:
    p = MeshPart("iw60_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -18.2, 0.1, 0.92, 0.98, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -18.96, -18.2, 0.98, 0.98, "steel", segs=8, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -1.35, -13.2, -1.0, 0.54, 0.54, "blued_steel", segs=6, cap0=True, cap1=False)
    p.add_prism_x([(-13.8, 0.5), (-12.1, 0.5), (-12.4, 2.68), (-13.4, 2.68)], -0.68, 0.68, "phosphate")
    p.add_box(-0.42, 1.05, -5.8, 0.42, 2.45, -5.0, "steel")
    p.add_oct_cyl_z(0.0, 2.38, -5.2, -1.4, 0.44, 0.44, "polymer_fde", segs=6, cap0=True, cap1=True)
    return p


def build_iw60_handguard_poly() -> MeshPart:
    p = MeshPart("iw60_handguard_poly")
    p.add_beveled_box_z(-1.84, -3.08, -11.45, 1.84, 0.72, 0.02, 0.42, "phosphate")
    for z in (-10.2, -7.8, -5.4, -3.0):
        p.add_box(1.78, -1.55, z, 1.87, -0.45, z + 1.05, "cavity", skip=("nx",))
        p.add_box(-1.87, -1.55, z, -1.78, -0.45, z + 1.05, "cavity", skip=("px",))
    return p


def build_iw60_handguard_rail() -> MeshPart:
    p = build_iw60_handguard_poly()
    p.name = "iw60_handguard_rail"
    p.add_beveled_box_z(1.78, -1.85, -11.2, 2.18, -0.15, -0.4, 0.14, "gunmetal")
    p.add_beveled_box_z(-2.18, -1.85, -11.2, -1.78, -0.15, -0.4, 0.14, "gunmetal")
    return p


def build_iw60_box() -> MeshPart:
    p = MeshPart("iw60_box")
    p.add_beveled_box_z(-2.22, -5.52, -2.95, 2.05, -0.25, 2.75, 0.32, "od_green")
    # Brass cartridge belt rising to feed tray
    p.add_beveled_box_z(-2.42, -0.40, -1.65, -1.85, 2.75, 1.35, 0.12, "brass")
    return p


def build_iw60_box_large() -> MeshPart:
    p = MeshPart("iw60_box_large")
    p.add_beveled_box_z(-2.25, -7.52, -3.35, 2.08, -0.25, 3.15, 0.34, "od_green")
    p.add_beveled_box_z(-2.42, -0.40, -1.85, -1.85, 2.75, 1.55, 0.12, "brass")
    return p


# =============================================================================
# NORDVIK MG-51 (7.62x51mm GPMG) & LONGMEN HMG-12 (12.7x99mm HMG)
# =============================================================================

def build_mg51_receiver() -> MeshPart:
    p = MeshPart("mg51_receiver")
    p.add_beveled_box_z(-2.15, -2.85, -12.55, 2.15, 1.75, 8.55, 0.38, "blued_steel")
    p.add_beveled_box_z(-1.18, 1.65, -10.80, 1.18, 1.94, 5.20, 0.14, "phosphate")
    p.add_box(2.08, -0.55, -5.60, 2.42, 0.95, -0.80, "cavity", skip=("nx",))
    p.add_beveled_box_z(-2.26, 0.25, -5.20, -1.90, 1.15, -1.80, 0.12, "brass")
    p.add_prism_x([
        (1.40, -4.25), (4.80, -4.25), (5.50, -3.55), (5.50, -2.75),
        (5.15, -2.75), (5.15, -3.45), (4.65, -3.92), (1.40, -3.92)
    ], -0.44, 0.44, "phosphate")
    return p


def build_hmg12_receiver() -> MeshPart:
    p = build_mg51_receiver()
    p.name = "hmg12_receiver"
    # Beefed-up .50 cal top spade/trunnion reinforcement ribs
    p.add_beveled_box_z(-2.28, 0.85, -12.40, 2.28, 1.95, -6.20, 0.28, "phosphate")
    return p


def build_mg51_barrel_long() -> MeshPart:
    p = MeshPart("mg51_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -20.10, 0.1, 0.96, 0.96, "blued_steel", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_prism_x([(-16.5, 0.65), (-14.8, 0.65), (-15.2, 2.08), (-16.1, 2.08)], -0.58, 0.58, "phosphate")
    return p


def build_mg51_barrel_short() -> MeshPart:
    p = MeshPart("mg51_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -14.10, 0.1, 0.96, 0.96, "blued_steel", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_prism_x([(-11.5, 0.65), (-9.8, 0.65), (-10.2, 2.08), (-11.1, 2.08)], -0.58, 0.58, "phosphate")
    return p


def build_mg51_box() -> MeshPart:
    p = MeshPart("mg51_box")
    p.add_beveled_box_z(-2.18, -4.32, -2.65, 2.04, -0.15, 2.45, 0.30, "od_green")
    p.add_beveled_box_z(-2.38, -0.35, -1.55, -1.85, 2.24, 1.35, 0.12, "brass")
    return p


def build_mg51_box_large() -> MeshPart:
    p = MeshPart("mg51_box_large")
    p.add_beveled_box_z(-2.22, -5.92, -3.45, 2.06, -0.15, 3.25, 0.32, "od_green")
    p.add_beveled_box_z(-2.38, -0.35, -1.85, -1.85, 2.24, 1.55, 0.12, "brass")
    return p


def build_hmg12_box() -> MeshPart:
    p = build_mg51_box()
    p.name = "hmg12_box"
    return p


PARTS = {
    "g12_receiver": build_g12_receiver,
    "g12_barrel_long": build_g12_barrel_long,
    "g12_barrel_short": build_g12_barrel_short,
    "g12_tube_standard": build_g12_tube_standard,
    "g12_tube_extended": build_g12_tube_extended,
    "g12_pump_wood": build_g12_pump_wood,
    "g12_pump_poly": build_g12_pump_poly,
    "g12_pump_rail": build_g12_pump_rail,
    "g12_stock_wood": build_g12_stock_wood,
    "g12_stock_poly": build_g12_stock_poly,
    "g12_stock_adapter": build_g12_stock_adapter,
    "g12_top_rail": build_g12_top_rail,
    "g12_shell_carrier": build_g12_shell_carrier,
    "sg8_receiver": build_sg8_receiver,
    "sg8_handguard_poly": build_sg8_handguard_poly,
    "sg8_handguard_rail": build_sg8_handguard_rail,
    "sg8_magazine": build_sg8_magazine,
    "sg8_drum": build_sg8_drum,
    "iw60_receiver": build_iw60_receiver,
    "iw60_cover": build_iw60_cover,
    "iw60_cover_rail": build_iw60_cover_rail,
    "iw60_barrel_long": build_iw60_barrel_long,
    "iw60_barrel_short": build_iw60_barrel_short,
    "iw60_handguard_poly": build_iw60_handguard_poly,
    "iw60_handguard_rail": build_iw60_handguard_rail,
    "iw60_box": build_iw60_box,
    "iw60_box_large": build_iw60_box_large,
    "mg51_receiver": build_mg51_receiver,
    "mg51_barrel_long": build_mg51_barrel_long,
    "mg51_barrel_short": build_mg51_barrel_short,
    "mg51_box": build_mg51_box,
    "mg51_box_large": build_mg51_box_large,
    "hmg12_receiver": build_hmg12_receiver,
    "hmg12_box": build_hmg12_box,
}

WEAPONS = [
    {"id": "g12",   "brand": "GARRISON",  "name": "G-12",   "caliber": "12 gauge",      "build": "g12",   "budget_tris": 1500},
    {"id": "sg8",   "brand": "VOLGA",     "name": "SG-8",   "caliber": "12 gauge",      "build": "sg8",   "budget_tris": 1550},
    {"id": "iw60",  "brand": "IRONWORKS", "name": "IW-60",  "caliber": "5.56\u00d745mm","build": "iw60",  "budget_tris": 1800},
    {"id": "mg51",  "brand": "NORDVIK",   "name": "MG-51",  "caliber": "7.62\u00d751mm","build": "mg51",  "budget_tris": 1800},
    {"id": "hmg12", "brand": "LONGMEN",   "name": "HMG-12", "caliber": "12.7\u00d799mm","build": "hmg12", "budget_tris": 1800},
]
