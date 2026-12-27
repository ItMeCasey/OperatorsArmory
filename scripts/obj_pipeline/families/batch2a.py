"""Batch 2A / Batch 5 (Final Hero Quality Pass) — AR / BR / DMR siblings (30 parts):
iw10 (9), iw7 (1), dh2 (10), dh7 (1), lm95 (10 -> 11 w/ lm9), lm9 (1).

All parts use exact local socket coordinates from data/oa/gun_part/*.json.
Hero craft standards:
  - 16-sided circular barrels/tubes/knobs, 12-sided hardware pins/assist/rounds
  - Crisp Picatinny rail teeth, M-LOK / cooling vent slots, chamfered edges
  - Hollow trigger guards + curved trigger shoes
  - Ribbed magazines with visible brass top cartridges (zero flat slabs)
  - Positive signed volume, zero inverted winding, UVs clamped [0.004, 0.996]
"""
from __future__ import annotations

import math

from ..mesh import MeshPart


# =============================================================================
# Local helpers
# =============================================================================

def _add_brass_round_z(p: MeshPart, cx: float, cy: float, z0: float, z1: float,
                       r: float = 0.24, segs: int = 12) -> None:
    """Visible brass top cartridge nested inside magazine feed lips."""
    body_z0 = z0 + (z1 - z0) * 0.34
    p.add_oct_cyl_z(cx, cy, body_z0, z1, r, r, "brass", segs=segs, cap0=True, cap1=True)
    p.add_oct_cyl_z(cx, cy, z0 + (z1 - z0) * 0.16, body_z0, r * 0.68, r, "brass", segs=segs, cap0=True, cap1=False)
    p.add_oct_cyl_z(cx, cy, z0, z0 + (z1 - z0) * 0.16, r * 0.22, r * 0.68, "amber", segs=segs, cap0=True, cap1=False)


def _add_picatinny_teeth_y(p: MeshPart, x_half: float, y_base: float, y_top: float,
                           z_start: float, z_end: float, count: int,
                           mat: str = "phosphate", duty: float = 0.52) -> None:
    """Evenly spaced crisp Picatinny rail cross-slots facing +Y or -Y."""
    if count <= 0:
        return
    span = z_end - z_start
    step = span / count
    tooth_len = step * duty
    skip = ("ny",) if y_top > y_base else ("py",)
    y0, y1 = (y_base, y_top) if y_top > y_base else (y_top, y_base)
    for i in range(count):
        tz0 = z_start + i * step
        tz1 = tz0 + tooth_len
        p.add_box(-x_half, y0, tz0, x_half, y1, tz1, mat, skip=skip)


def _add_picatinny_teeth_x(p: MeshPart, x_base: float, x_top: float, y_half: float,
                           z_start: float, z_end: float, count: int,
                           mat: str = "phosphate", duty: float = 0.52) -> None:
    """Evenly spaced crisp Picatinny rail cross-slots facing +X or -X."""
    if count <= 0:
        return
    span = z_end - z_start
    step = span / count
    tooth_len = step * duty
    skip = ("nx",) if x_top > x_base else ("px",)
    x0, x1 = (x_base, x_top) if x_top > x_base else (x_top, x_base)
    for i in range(count):
        tz0 = z_start + i * step
        tz1 = tz0 + tooth_len
        p.add_box(x0, -y_half, tz0, x1, y_half, tz1, mat, skip=skip)


def _add_flutes_z(p: MeshPart, cx: float, cy: float, z0: float, z1: float,
                  r_outer: float, flute_count: int = 6, flute_r: float = 0.085,
                  mat: str = "cavity") -> None:
    """Subtle dark raised/recessed barrel flutes suggesting precision fluting."""
    for i in range(flute_count):
        ang = 2.0 * math.pi * i / flute_count + math.pi / flute_count
        fx = cx + math.cos(ang) * (r_outer - flute_r * 0.25)
        fy = cy + math.sin(ang) * (r_outer - flute_r * 0.25)
        p.add_oct_cyl_z(fx, fy, z0, z1, flute_r, flute_r, mat, segs=6, cap0=True, cap1=True)


def _add_curved_trigger(p: MeshPart, z_top: float, y_top: float,
                        depth: float = 0.96, curve: float = 0.32,
                        x_half: float = 0.18, mat: str = "steel") -> None:
    """Crisp curved match trigger shoe hanging cleanly inside a hollow guard."""
    p.add_prism_x([
        (z_top - 0.14, y_top),
        (z_top + 0.16, y_top),
        (z_top + 0.06, y_top - depth * 0.45),
        (z_top - curve + 0.22, y_top - depth * 0.85),
        (z_top - curve + 0.04, y_top - depth),
        (z_top - curve - 0.12, y_top - depth * 0.92),
        (z_top - 0.16, y_top - depth * 0.45),
    ], -x_half, x_half, mat)


def _add_pin_x(p: MeshPart, y: float, z: float, x_half: float,
               r: float = 0.22, mat: str = "steel") -> None:
    """Cross-receiver takedown/pivot pin with machined heads."""
    # Axis is X: build short bevelled box-oct approximation via prism_x
    pts = [
        (z + math.cos(2 * math.pi * i / 8) * r,
         y + math.sin(2 * math.pi * i / 8) * r)
        for i in range(8)
    ]
    p.add_prism_x(pts, -x_half, x_half, mat)


def _add_selector_lever(p: MeshPart, side: float, y: float, z: float,
                        mat_hub: str = "phosphate", mat_lever: str = "steel") -> None:
    """Low-profile ambi selector drum + crisp beveled throw lever."""
    x0 = side * 1.32
    x1 = side * 1.66
    pts = [(z + math.cos(2 * math.pi * i / 10) * 0.30,
            y + math.sin(2 * math.pi * i / 10) * 0.30) for i in range(10)]
    p.add_prism_x(pts, min(x0, x1), max(x0, x1), mat_hub)
    lx0 = side * 1.48
    lx1 = side * 1.78
    p.add_prism_x([
        (z - 0.10, y - 0.14),
        (z + 0.92, y - 0.10),
        (z + 0.98, y + 0.12),
        (z - 0.10, y + 0.16),
    ], min(lx0, lx1), max(lx0, lx1), mat_lever)


# =============================================================================
# IRONWORKS IW-10 & IW-7 (7.62x51mm heavy AR-10 / battle rifle)
# =============================================================================

def build_iw10_lower() -> MeshPart:
    p = MeshPart("iw10_lower")
    # Heavy sculpted billet rear receiver deck
    p.add_beveled_box_z(-1.42, -3.02, -1.65, 1.42, -1.18, 6.10, 0.30, "gunmetal", cap0=False, cap1=False)
    # Recessed lower lightening flats (left/right)
    p.add_box(1.38, -2.58, 0.15, 1.47, -1.60, 4.35, "phosphate", skip=("nx",))
    p.add_box(-1.47, -2.58, 0.15, -1.38, -1.60, 4.35, "phosphate", skip=("px",))
    # Elongated 7.62x51 magwell block
    p.add_beveled_box_z(-1.60, -4.68, -7.12, 1.60, -1.18, -1.35, 0.32, "gunmetal", cap0=True, cap1=True)
    # Front magwell grip serrations
    for y in (-4.18, -3.70, -3.22, -2.74, -2.26):
        p.add_box(-1.05, y, -7.24, 1.05, y + 0.22, -7.06, "phosphate", skip=("pz",))
    # Flared beveled bottom magwell funnel lip
    p.add_prism_z([
        (-1.62, -4.92), (1.62, -4.92), (1.78, -4.45), (-1.78, -4.45)
    ], -7.28, -1.28, "phosphate")
    # Rear buffer tower rising smoothly into iw4_tube
    p.add_beveled_box_z(-1.46, -2.65, 5.45, 1.46, 0.56, 7.04, 0.30, "gunmetal", cap0=False, cap1=True)
    # Castle-nut transition ring at buffer seam
    p.add_oct_cyl_z(0.0, -0.05, 6.72, 7.06, 1.02, 1.02, "phosphate", segs=12, cap0=False, cap1=True)
    # Hollow trigger guard loop (3 convex bars) + curved match trigger shoe
    p.add_prism_x([
        (-1.42, -3.86), (-1.42, -4.22), (-0.42, -4.52), (-0.36, -4.16),
    ], -0.36, 0.36, "phosphate")
    p.add_box(-0.36, -4.52, -0.44, 0.36, -4.16, 2.00, "phosphate")
    p.add_prism_x([
        (1.78, -4.16), (2.00, -4.48), (2.58, -3.90), (2.58, -2.85),
        (2.22, -2.85), (2.22, -3.72),
    ], -0.36, 0.36, "phosphate")
    _add_curved_trigger(p, z_top=0.88, y_top=-2.88, depth=1.08, curve=0.34, x_half=0.18, mat="steel")
    # Ambi safety selectors with hubs + magazine release fence + bolt catch paddle
    _add_selector_lever(p, 1.0, -1.78, 2.55)
    _add_selector_lever(p, -1.0, -1.78, 2.55)
    p.add_beveled_box_z(1.48, -2.56, -2.75, 1.72, -1.96, -1.52, 0.08, "gunmetal")
    p.add_box(1.62, -2.42, -2.52, 1.82, -2.08, -1.92, "steel", skip=("nx",))
    # Left-side bolt catch paddle
    p.add_beveled_box_z(-1.78, -2.30, -2.35, -1.48, -1.16, -1.55, 0.08, "steel")
    # Takedown & pivot pins
    _add_pin_x(p, -2.13, -6.52, 1.66, r=0.22, mat="steel")
    _add_pin_x(p, -1.85, 5.24, 1.62, r=0.22, mat="steel")
    # Trigger & hammer axis pins
    _add_pin_x(p, -2.25, 0.90, 1.48, r=0.12, mat="steel")
    _add_pin_x(p, -2.08, -0.58, 1.48, r=0.12, mat="steel")
    return p


def build_iw7_lower() -> MeshPart:
    """Heavier flared battle-rifle lower with slab-side lightening ribs & reinforced fence."""
    p = build_iw10_lower()
    p.name = "iw7_lower"
    # Reinforced heavy magwell side apron plates
    p.add_beveled_box_z(-1.74, -4.16, -7.24, 1.74, -1.92, -1.98, 0.22, "phosphate")
    # Recessed slab-side lightening channel + dual machined steel ribs
    p.add_box(1.70, -3.72, -6.68, 1.79, -2.38, -2.72, "gunmetal", skip=("nx",))
    p.add_box(-1.79, -3.72, -6.68, -1.70, -2.38, -2.72, "gunmetal", skip=("px",))
    p.add_box(-1.82, -3.32, -6.48, 1.82, -3.04, -2.85, "steel", skip=("py", "ny"))
    p.add_box(-1.82, -2.80, -6.48, 1.82, -2.52, -2.85, "steel", skip=("py", "ny"))
    # Oversized winter/battle trigger-guard skirt accent
    p.add_box(-0.46, -4.60, -0.42, 0.46, -4.40, 1.98, "gunmetal")
    # Amber selector safe/fire witness dots
    p.add_box(1.43, -1.62, 1.96, 1.50, -1.44, 2.14, "amber", skip=("nx",))
    p.add_box(-1.50, -1.62, 1.96, -1.43, -1.44, 2.14, "amber", skip=("px",))
    return p


def build_iw10_upper() -> MeshPart:
    p = MeshPart("iw10_upper")
    # Sleek chamfered AR-10 billet upper receiver
    p.add_beveled_box_z(-1.46, -0.10, -7.78, 1.46, 2.48, 6.78, 0.38, "gunmetal")
    # Side lightening contour strips
    p.add_box(-1.50, 0.16, -7.30, -1.42, 0.52, 5.80, "phosphate", skip=("px",))
    p.add_box(-1.50, 1.72, -7.30, -1.42, 2.08, 5.60, "phosphate", skip=("px",))
    p.add_box(1.42, 1.72, -7.30, 1.50, 2.08, -0.35, "phosphate", skip=("nx",))
    # Continuous full-length heavy Picatinny rail + 11 crisp teeth
    p.add_beveled_box_z(-1.14, 2.34, -7.76, 1.14, 2.76, 6.50, 0.14, "phosphate")
    _add_picatinny_teeth_y(p, 1.22, 2.68, 3.04, -7.50, 6.32, count=11, mat="phosphate", duty=0.54)
    # Elongated 7.62 ejection port pocket
    p.add_box(1.38, 0.58, -5.20, 1.50, 1.84, -0.20, "cavity", skip=("nx",))
    # Machined steel bolt carrier inside port + gas-key scallop
    p.add_box(1.44, 0.86, -4.90, 1.55, 1.58, -0.58, "steel", skip=("nx",))
    p.add_box(1.50, 1.06, -4.15, 1.58, 1.38, -2.55, "brass", skip=("nx",))
    p.add_box(1.48, 1.20, -1.95, 1.57, 1.44, -1.05, "cavity", skip=("nx",))
    # Hinged dust cover strip tucked below ejection port
    p.add_beveled_box_z(1.44, 0.12, -5.18, 1.62, 0.56, -0.26, 0.06, "phosphate")
    p.add_oct_cyl_z(1.56, 0.54, -5.24, -0.20, 0.08, 0.08, "steel", segs=8, cap0=True, cap1=True)
    # Sculpted beefy brass deflector wedge
    p.add_prism_x([
        (-0.08, 0.68), (1.12, 0.68), (1.46, 1.98), (0.06, 2.02)
    ], 1.34, 2.22, "gunmetal", cap0=False, cap1=True)
    # 12-sided cylindrical forward assist + angled plunger head
    p.add_oct_cyl_z(1.78, 1.30, 2.35, 4.95, 0.44, 0.50, "phosphate", segs=12, cap0=True, cap1=True)
    p.add_oct_cyl_z(1.86, 1.32, 4.90, 5.45, 0.50, 0.36, "steel", segs=12, cap0=True, cap1=True)
    # Rear charging-handle latch recess boss
    p.add_beveled_box_z(-1.12, 1.92, 6.20, 1.12, 2.48, 6.84, 0.14, "phosphate")
    return p


def build_iw10_barrel_long() -> MeshPart:
    p = MeshPart("iw10_barrel_long")
    # 16-sided chamber collar & precision fluted long barrel
    p.add_oct_cyl_z(0.0, 0.0, -10.4, 0.2, 0.96, 1.06, "phosphate", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -10.8, -10.4, 0.80, 0.96, "phosphate", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -26.25, -10.8, 0.70, 0.80, "phosphate", segs=16, cap0=False, cap1=False)
    _add_flutes_z(p, 0.0, 0.0, -25.1, -13.6, 0.74, flute_count=6, flute_r=0.075, mat="cavity")
    # Machined gas-block journal collar
    p.add_oct_cyl_z(0.0, 0.0, -11.4, -10.6, 0.88, 0.88, "gunmetal", segs=16, cap0=True, cap1=True)
    # Threaded stainless muzzle crown & dark bore recess
    p.add_oct_cyl_z(0.0, 0.0, -27.09, -26.25, 0.80, 0.82, "steel", segs=16, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -27.14, -27.04, 0.42, 0.42, "cavity", segs=12, cap0=True, cap1=False)
    return p


def build_iw10_barrel_short() -> MeshPart:
    p = MeshPart("iw10_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -9.6, 0.2, 0.96, 1.06, "phosphate", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -10.0, -9.6, 0.80, 0.96, "phosphate", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -20.85, -10.0, 0.70, 0.80, "phosphate", segs=16, cap0=False, cap1=False)
    _add_flutes_z(p, 0.0, 0.0, -19.8, -12.0, 0.74, flute_count=6, flute_r=0.075, mat="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -10.6, -9.8, 0.88, 0.88, "gunmetal", segs=16, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, 0.0, -21.68, -20.85, 0.80, 0.82, "steel", segs=16, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -21.73, -21.63, 0.42, 0.42, "cavity", segs=12, cap0=True, cap1=False)
    return p


def build_iw10_handguard_slotted() -> MeshPart:
    p = MeshPart("iw10_handguard_slotted")
    # Sleek chamfered free-float M-LOK tube
    p.add_beveled_box_z(-1.74, -1.50, -18.92, 1.74, 1.48, 0.04, 0.52, "gunmetal", cap0=True, cap1=False)
    # Heavy barrel-nut mounting collar + cross-bolts
    p.add_beveled_box_z(-1.86, -1.58, -1.65, 1.86, 1.56, 0.08, 0.48, "phosphate", cap0=True, cap1=False)
    _add_pin_x(p, -0.92, -0.82, 1.92, r=0.16, mat="steel")
    _add_pin_x(p, 0.82, -0.82, 1.92, r=0.16, mat="steel")
    # Continuous top Picatinny rail + 14 crisp teeth
    p.add_beveled_box_z(-1.14, 1.38, -18.88, 1.14, 1.66, 0.04, 0.14, "phosphate", cap0=True, cap1=False)
    _add_picatinny_teeth_y(p, 1.22, 1.60, 1.86, -18.60, -0.50, count=14, mat="phosphate", duty=0.52)
    # 5 crisp M-LOK slots per side + bottom vents
    for z0, z1 in [(-17.8, -15.4), (-14.6, -12.2), (-11.4, -9.0), (-8.2, -5.8), (-5.0, -2.6)]:
        p.add_box(1.70, -0.40, z0, 1.80, 0.40, z1, "cavity", skip=("nx",))
        p.add_box(-1.80, -0.40, z0, -1.70, 0.40, z1, "cavity", skip=("px",))
        p.add_box(-0.42, -1.56, z0, 0.42, -1.44, z1, "cavity", skip=("py",))
    # Front QD sling sockets
    p.add_oct_cyl_z(1.72, 0.0, -18.4, -18.1, 0.16, 0.16, "steel", segs=8, cap0=True, cap1=True)
    _add_pin_x(p, 0.0, -18.0, 1.84, r=0.22, mat="steel")
    # Beveled front muzzle collar cap
    p.add_beveled_box_z(-1.70, -1.46, -19.00, 1.70, 1.44, -18.45, 0.46, "phosphate", cap0=True, cap1=False)
    return p


def build_iw10_handguard_quad() -> MeshPart:
    p = MeshPart("iw10_handguard_quad")
    p.add_beveled_box_z(-1.70, -1.46, -13.92, 1.70, 1.46, 0.04, 0.42, "gunmetal", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.84, -1.56, -1.65, 1.84, 1.54, 0.08, 0.40, "phosphate", cap0=True, cap1=False)
    _add_pin_x(p, -0.88, -0.82, 1.92, r=0.16, mat="steel")
    _add_pin_x(p, 0.82, -0.82, 1.92, r=0.16, mat="steel")
    # 4-sided Picatinny rails
    p.add_beveled_box_z(-1.14, 1.38, -13.88, 1.14, 1.66, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.12, -1.74, -13.88, 1.12, -1.40, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(1.48, -1.08, -13.88, 2.02, 1.08, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(-2.02, -1.08, -13.88, -1.48, 1.08, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    _add_picatinny_teeth_y(p, 1.22, 1.60, 1.85, -13.6, -1.8, count=9, mat="phosphate", duty=0.50)
    _add_picatinny_teeth_y(p, 1.20, -1.68, -1.94, -13.6, -1.8, count=9, mat="phosphate", duty=0.50)
    _add_picatinny_teeth_x(p, 1.96, 2.26, 0.98, -13.6, -1.8, count=9, mat="phosphate", duty=0.50)
    _add_picatinny_teeth_x(p, -1.96, -2.26, 0.98, -13.6, -1.8, count=9, mat="phosphate", duty=0.50)
    p.add_beveled_box_z(-1.68, -1.44, -14.00, 1.68, 1.44, -13.48, 0.38, "phosphate", cap0=True, cap1=False)
    return p


def build_iw10_magazine() -> MeshPart:
    """Straight 20-rd waffle-ribbed 7.62x51 magazine with brass top round."""
    p = MeshPart("iw10_magazine")
    p.add_beveled_box_z(-1.18, -6.82, -2.65, 1.18, 1.88, 2.22, 0.24, "phosphate")
    # Vertical waffle stiffening ribs on both sides
    for z in (-1.75, -0.75, 0.25, 1.25):
        p.add_box(1.14, -6.48, z - 0.16, 1.26, 1.20, z + 0.16, "gunmetal", skip=("nx",))
        p.add_box(-1.26, -6.48, z - 0.16, -1.14, 1.20, z + 0.16, "gunmetal", skip=("px",))
    # Horizontal reinforcing bands
    for y in (-5.6, -3.9, -2.2, -0.5):
        p.add_box(-1.28, y, -2.42, 1.28, y + 0.34, 2.02, "gunmetal")
    # Front spine bevel ridge
    p.add_box(-0.55, -6.58, -2.78, 0.55, 1.25, -2.60, "gunmetal", skip=("pz",))
    # Molded rubber floorplate + pull tab
    p.add_beveled_box_z(-1.28, -7.14, -2.92, 1.28, -6.66, 2.34, 0.20, "rubber")
    p.add_box(-0.72, -7.24, -1.05, 0.72, -7.08, 0.85, "steel", skip=("py",))
    # Steel feed lips + visible 7.62x51 brass top cartridge
    p.add_box(-1.08, 1.48, -2.45, -0.72, 2.00, 1.95, "steel")
    p.add_box(0.72, 1.48, -2.45, 1.08, 2.00, 1.95, "steel")
    _add_brass_round_z(p, 0.0, 1.72, -2.25, 1.55, r=0.28, segs=12)
    return p


def build_iw10_magazine_short() -> MeshPart:
    """Compact 10-rd DMR 7.62x51 waffle-ribbed magazine with brass top round."""
    p = MeshPart("iw10_magazine_short")
    p.add_beveled_box_z(-1.18, -3.66, -2.55, 1.18, 1.88, 2.22, 0.24, "phosphate")
    for z in (-1.65, -0.65, 0.35, 1.25):
        p.add_box(1.14, -3.38, z - 0.16, 1.26, 1.20, z + 0.16, "gunmetal", skip=("nx",))
        p.add_box(-1.26, -3.38, z - 0.16, -1.14, 1.20, z + 0.16, "gunmetal", skip=("px",))
    for y in (-2.55, -0.95):
        p.add_box(-1.28, y, -2.35, 1.28, y + 0.34, 2.00, "gunmetal")
    p.add_beveled_box_z(-1.28, -3.96, -2.74, 1.28, -3.52, 2.34, 0.20, "rubber")
    p.add_box(-1.08, 1.48, -2.38, -0.72, 2.00, 1.95, "steel")
    p.add_box(0.72, 1.48, -2.38, 1.08, 2.00, 1.95, "steel")
    _add_brass_round_z(p, 0.0, 1.72, -2.18, 1.55, r=0.28, segs=12)
    return p


# =============================================================================
# DAEHAN DH-2 & DH-7 (K2 / SCAR-inspired modern piston rifles)
# =============================================================================

def build_dh2_receiver() -> MeshPart:
    p = MeshPart("dh2_receiver")
    # Monolithic stepped upper receiver body in satin anodized gunmetal
    p.add_beveled_box_z(-1.42, -0.10, -6.08, 1.42, 2.38, 7.12, 0.40, "gunmetal")
    # Upper stepped shoulder rail deck (SCAR/K2 silhouette)
    p.add_beveled_box_z(-1.12, 2.24, -6.02, 1.12, 2.52, 7.02, 0.16, "phosphate")
    _add_picatinny_teeth_y(p, 1.14, 2.48, 2.74, -5.85, -0.45, count=5, mat="phosphate", duty=0.52)
    # Recessed side lightening panel steps
    p.add_box(-1.48, 0.42, -5.30, -1.38, 1.56, 5.20, "phosphate", skip=("px",))
    p.add_box(1.38, 0.42, 0.35, 1.48, 1.56, 5.20, "phosphate", skip=("nx",))
    # Lower receiver deck & slightly tapered magwell
    p.add_beveled_box_z(-1.38, -2.95, -1.45, 1.38, -0.05, 7.16, 0.30, "phosphate")
    p.add_beveled_box_z(-1.46, -4.18, -5.65, 1.46, -0.10, -1.25, 0.28, "gunmetal")
    # Front magwell grip ribs
    for y in (-3.65, -3.15, -2.65, -2.15):
        p.add_box(-0.92, y, -5.76, 0.92, y + 0.18, -5.58, "phosphate", skip=("pz",))
    # Flared magwell funnel lip
    p.add_prism_z([
        (-1.48, -4.22), (1.48, -4.22), (1.60, -3.86), (-1.60, -3.86)
    ], -5.78, -1.16, "phosphate")
    # Hollow trigger guard (3 convex bars) + curved trigger shoe
    p.add_box(-0.34, -3.86, -1.30, 0.34, -3.56, 1.94, "phosphate")
    p.add_prism_x([
        (1.76, -3.56), (1.94, -3.86), (2.44, -3.32), (2.12, -3.22),
    ], -0.34, 0.34, "phosphate")
    p.add_box(-0.34, -3.32, 2.12, 0.34, -2.65, 2.44, "phosphate")
    _add_curved_trigger(p, z_top=0.88, y_top=-2.58, depth=0.90, curve=0.28, x_half=0.18, mat="steel")
    # Ambi selector levers, bolt catch, takedown pins
    _add_selector_lever(p, 1.0, -1.68, 2.75)
    _add_selector_lever(p, -1.0, -1.68, 2.75)
    p.add_beveled_box_z(-1.66, -1.96, -2.10, -1.36, -0.96, -1.32, 0.08, "steel")
    _add_pin_x(p, -1.92, -5.18, 1.54, r=0.20, mat="steel")
    _add_pin_x(p, -1.78, 5.75, 1.48, r=0.20, mat="steel")
    # Ejection port, bolt carrier, brass lip, dust cover, brass deflector
    p.add_box(1.36, 0.62, -3.65, 1.48, 1.72, 0.05, "cavity", skip=("nx",))
    p.add_box(1.42, 0.88, -3.40, 1.54, 1.48, -0.40, "steel", skip=("nx",))
    p.add_box(1.48, 1.04, -2.85, 1.56, 1.32, -1.65, "brass", skip=("nx",))
    p.add_beveled_box_z(1.42, 0.28, -3.62, 1.56, 0.58, -0.02, 0.05, "phosphate")
    p.add_prism_x([(0.12, 0.72), (0.95, 0.72), (1.22, 1.76), (0.20, 1.78)], 1.34, 1.98, "gunmetal", cap0=False, cap1=True)
    # 12-sided reciprocating side charging handle stalk + knurled knob
    p.add_box(1.38, 1.14, -2.25, 2.48, 1.48, -1.65, "phosphate")
    p.add_oct_cyl_z(2.14, 1.31, -2.42, -1.48, 0.34, 0.34, "steel", segs=12, cap0=True, cap1=True)
    p.add_oct_cyl_z(2.44, 1.31, -2.30, -1.60, 0.38, 0.30, "phosphate", segs=12, cap0=True, cap1=True)
    return p


def build_dh7_lower() -> MeshPart:
    """Distinct DAEHAN OD-green 7.62x51 battle-rifle lower (SCAR/K2 styling)."""
    p = build_iw10_lower()
    p.name = "dh7_lower"
    # Full OD-green lower receiver body wrapping into the magwell & buffer tower
    p.add_beveled_box_z(-1.60, -2.92, -1.45, 1.60, -1.16, 6.20, 0.22, "od_green")
    p.add_beveled_box_z(-1.54, -2.50, 5.55, 1.54, 0.46, 6.95, 0.24, "od_green")
    # Distinct OD-green flared magwell apron & funnel skirt
    p.add_beveled_box_z(-1.76, -4.42, -7.24, 1.76, -1.55, -1.45, 0.24, "od_green")
    p.add_beveled_box_z(-1.82, -5.32, -7.38, 1.82, -4.42, -1.32, 0.24, "od_green")
    # Recessed grip ribs along magwell skirt
    for y in (-3.95, -3.45, -2.95, -2.45):
        p.add_box(-1.84, y, -6.60, 1.84, y + 0.16, -2.45, "phosphate", skip=("py", "ny"))
    # Front OD-green contoured guard cheek + steel cross-pin accents
    p.add_box(-1.18, -4.55, -7.42, 1.18, -2.10, -7.20, "phosphate", skip=("pz",))
    _add_pin_x(p, -2.13, -6.52, 1.86, r=0.22, mat="steel")
    _add_pin_x(p, -1.85, 5.24, 1.72, r=0.22, mat="steel")
    # OD-green winter trigger-guard lip
    p.add_box(-0.46, -4.60, -0.40, 0.46, -4.40, 1.98, "od_green")
    # Selector witness dots
    p.add_box(1.58, -1.60, 1.98, 1.66, -1.42, 2.16, "amber", skip=("nx",))
    p.add_box(-1.66, -1.60, 1.98, -1.58, -1.42, 2.16, "amber", skip=("px",))
    return p


def build_dh2_barrel_standard() -> MeshPart:
    p = MeshPart("dh2_barrel_standard")
    # 16-sided blued-steel piston barrel
    p.add_oct_cyl_z(0.0, 0.0, -12.6, 0.1, 0.78, 0.86, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -24.1, -12.6, 0.58, 0.66, "blued_steel", segs=16, cap0=False, cap1=False)
    # Threaded stainless crown & dark bore recess
    p.add_oct_cyl_z(0.0, 0.0, -24.8, -24.1, 0.70, 0.70, "steel", segs=16, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -24.85, -24.75, 0.34, 0.34, "cavity", segs=12, cap0=True, cap1=False)
    # Iconic Daehan piston gas block + hooded front iron sight tower
    p.add_prism_x([(-13.8, -0.15), (-12.2, -0.15), (-12.5, 2.86), (-13.5, 2.86)], -0.78, 0.78, "phosphate")
    # 12-sided adjustable gas regulator knob protruding forward
    p.add_oct_cyl_z(0.0, 1.48, -14.35, -12.2, 0.38, 0.42, "steel", segs=12, cap0=True, cap1=True)
    # Protective sight hood ring + center post
    p.add_closed_frame_z(-0.56, 2.02, 0.56, 2.94, -0.34, 2.20, 0.34, 2.74, -13.65, -12.35, "phosphate")
    p.add_box(-0.08, 2.18, -13.15, 0.08, 2.66, -12.85, "steel", skip=("ny",))
    # Bayonet lug underneath gas block
    p.add_beveled_box_z(-0.42, -1.02, -13.65, 0.42, -0.58, -12.45, 0.10, "phosphate")
    return p


def build_dh2_barrel_short() -> MeshPart:
    p = MeshPart("dh2_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -9.8, 0.1, 0.78, 0.86, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -16.4, -9.8, 0.58, 0.66, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -17.07, -16.4, 0.70, 0.70, "steel", segs=16, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -17.12, -17.02, 0.34, 0.34, "cavity", segs=12, cap0=True, cap1=False)
    p.add_prism_x([(-12.6, -0.15), (-11.0, -0.15), (-11.3, 2.86), (-12.3, 2.86)], -0.78, 0.78, "phosphate")
    p.add_oct_cyl_z(0.0, 1.48, -13.15, -11.0, 0.38, 0.42, "steel", segs=12, cap0=True, cap1=True)
    p.add_closed_frame_z(-0.56, 2.02, 0.56, 2.94, -0.34, 2.20, 0.34, 2.74, -12.45, -11.15, "phosphate")
    p.add_box(-0.08, 2.18, -11.95, 0.08, 2.66, -11.65, "steel", skip=("ny",))
    return p


def build_dh2_handguard_poly() -> MeshPart:
    """Rounded ribbed Daehan polymer handguard with cooling vents & steel ferrule."""
    p = MeshPart("dh2_handguard_poly")
    # Tapered chamfered OD-green shell
    p.add_beveled_box_z(-1.66, -1.62, -12.25, 1.66, 1.38, 0.02, 0.58, "od_green")
    # Raised polymer grip ribs framing side vents
    for z in (-11.2, -9.0, -6.8, -4.6, -2.4):
        p.add_box(-1.74, -0.82, z, -1.60, 0.68, z + 0.78, "cavity", skip=("px",))
        p.add_box(1.60, -0.82, z, 1.74, 0.68, z + 0.78, "cavity", skip=("nx",))
        p.add_box(-0.76, 1.32, z, 0.76, 1.44, z + 0.62, "cavity", skip=("ny",))
        p.add_box(-0.62, -1.68, z, 0.62, -1.56, z + 0.62, "cavity", skip=("py",))
    # Subtle rear heat-shield collar
    p.add_beveled_box_z(-1.72, -1.68, -0.85, 1.72, 1.44, 0.04, 0.48, "phosphate")
    # Machined steel front ferrule & sling loop lug
    p.add_beveled_box_z(-1.54, -1.48, -12.36, 1.54, 1.28, -11.68, 0.46, "phosphate")
    _add_pin_x(p, -0.85, -11.98, 1.66, r=0.14, mat="steel")
    return p


def build_dh2_handguard_rail() -> MeshPart:
    p = MeshPart("dh2_handguard_rail")
    p.add_beveled_box_z(-1.58, -1.65, -12.28, 1.58, 1.42, 0.02, 0.38, "gunmetal")
    p.add_beveled_box_z(-1.68, -1.72, -1.35, 1.68, 1.48, 0.04, 0.36, "phosphate")
    _add_pin_x(p, -0.85, -0.68, 1.74, r=0.14, mat="steel")
    p.add_beveled_box_z(-1.08, 1.36, -12.20, 1.08, 1.70, 0.02, 0.14, "phosphate")
    p.add_beveled_box_z(-1.08, -2.14, -12.20, 1.08, -1.58, 0.02, 0.14, "phosphate")
    p.add_beveled_box_z(1.42, -0.96, -12.20, 1.90, 0.96, 0.02, 0.14, "phosphate")
    p.add_beveled_box_z(-1.90, -0.96, -12.20, -1.42, 0.96, 0.02, 0.14, "phosphate")
    _add_picatinny_teeth_y(p, 1.14, 1.64, 1.85, -11.9, -1.6, count=8, mat="phosphate", duty=0.52)
    _add_picatinny_teeth_y(p, 1.14, -2.08, -2.32, -11.9, -1.6, count=8, mat="phosphate", duty=0.52)
    _add_picatinny_teeth_x(p, 1.84, 2.12, 0.88, -11.9, -1.6, count=8, mat="phosphate", duty=0.52)
    _add_picatinny_teeth_x(p, -1.84, -2.12, 0.88, -11.9, -1.6, count=8, mat="phosphate", duty=0.52)
    return p


def build_dh2_rear_sight() -> MeshPart:
    p = MeshPart("dh2_rear_sight")
    p.add_beveled_box_z(-0.92, 0.0, -2.35, 0.92, 0.92, 2.95, 0.20, "phosphate")
    _add_pin_x(p, 0.44, 1.85, 1.02, r=0.14, mat="steel")
    # Hollow peep aperture frame + protective ears
    p.add_closed_frame_z(-0.88, 0.90, 0.88, 2.02, -0.44, 1.16, 0.44, 1.76, -0.28, 0.56, "steel")
    # 12-sided rotary windage dial
    p.add_oct_cyl_z(1.06, 1.24, 0.10, 0.88, 0.28, 0.28, "steel", segs=12, cap0=True, cap1=True)
    return p


def build_dh2_top_rail() -> MeshPart:
    p = MeshPart("dh2_top_rail")
    p.add_beveled_box_z(-1.10, 0.0, -7.58, 1.10, 0.48, 3.58, 0.14, "phosphate")
    _add_picatinny_teeth_y(p, 1.18, 0.44, 0.78, -7.35, 3.35, count=10, mat="phosphate", duty=0.52)
    _add_pin_x(p, 0.24, -5.2, 1.16, r=0.12, mat="steel")
    _add_pin_x(p, 0.24, 1.6, 1.16, r=0.12, mat="steel")
    return p


def build_dh2_stock_adapter() -> MeshPart:
    p = MeshPart("dh2_stock_adapter")
    p.add_beveled_box_z(-1.32, -1.48, -0.08, 1.32, 1.98, 1.98, 0.28, "phosphate")
    p.add_oct_cyl_y(1.24, 0.95, -1.35, 1.88, 0.30, 0.30, "steel", segs=12, cap0=True, cap1=True)
    p.add_box(-1.38, -0.35, 0.48, -1.24, 0.35, 1.38, "steel", skip=("px",))
    return p


def build_dh2_stock_folding() -> MeshPart:
    """Side-folding SCAR/K2-inspired skeleton stock with adjustable cheek riser."""
    p = MeshPart("dh2_stock_folding")
    # Heavy machined hinge knuckle + low-glare gunmetal vertical pin (no loud amber glint)
    p.add_beveled_box_z(-1.30, -1.45, -0.08, 1.35, 1.95, 1.55, 0.30, "phosphate")
    p.add_oct_cyl_y(1.36, 0.75, -1.30, 1.82, 0.30, 0.30, "gunmetal", segs=12, cap0=True, cap1=True)
    # Tapered upper spine arm
    p.add_prism_x([
        (1.42, -0.78), (10.55, -1.28), (10.55, 1.05), (1.42, 1.38)
    ], -1.04, 1.04, "od_green")
    # Angled lower skeleton strut creating crisp hollow window
    p.add_prism_x([
        (1.42, -1.25), (10.55, -4.58), (10.55, -3.52), (1.42, -0.45)
    ], -0.82, 0.82, "od_green")
    # Adjustable cheek riser saddle
    p.add_beveled_box_z(-1.14, 0.95, 3.15, 1.14, 1.72, 9.65, 0.30, "rubber")
    p.add_box(-1.18, 0.52, 4.10, 1.18, 0.98, 4.65, "phosphate")
    p.add_box(-1.18, 0.52, 8.20, 1.18, 0.98, 8.75, "phosphate")
    # Steel rear sling loop cross-bar
    p.add_box(-0.98, -2.58, 9.95, 0.98, -2.26, 10.35, "steel")
    # Ribbed molded rubber buttpad
    p.add_beveled_box_z(-1.18, -4.78, 10.45, 1.18, 1.25, 11.46, 0.30, "rubber")
    for y in (-4.1, -3.1, -2.1, -1.1, -0.1):
        p.add_box(-1.02, y, 11.40, 1.02, y + 0.36, 11.54, "phosphate", skip=("nz",))
    return p


# =============================================================================
# LONGMEN LM-95 & LM-9 (QBZ-95 bullpup, 5.8x42mm)
# =============================================================================

def build_lm95_receiver() -> MeshPart:
    """Authentic sleek QBZ-95 bullpup shell with proper forward trigger guard & curved trigger."""
    p = MeshPart("lm95_receiver")
    # Streamlined beveled main bullpup chassis
    p.add_beveled_box_z(-1.66, -3.10, -0.95, 1.66, 1.90, 21.30, 0.56, "od_green")
    # Side polymer stiffening ribs running along receiver flanks
    for y in (-2.12, -1.42):
        p.add_box(1.58, y, 3.20, 1.72, y + 0.24, 19.60, "od_green", skip=("nx",))
        p.add_box(-1.72, y, 3.20, -1.58, y + 0.24, 19.60, "od_green", skip=("px",))
    # Subtle rear cheek-weld contour hump
    p.add_beveled_box_z(-1.38, 1.70, 14.80, 1.38, 2.22, 21.18, 0.36, "rubber")
    # Upper dust-cover / ejection port pocket near rear cheek weld
    p.add_box(1.56, -0.58, 12.2, 1.72, 0.88, 16.0, "cavity", skip=("nx",))
    p.add_box(1.62, -0.32, 12.5, 1.74, 0.58, 15.6, "steel", skip=("nx",))
    p.add_box(1.66, -0.14, 13.1, 1.76, 0.36, 14.6, "brass", skip=("nx",))
    # Rear molded ribbed rubber buttpad
    p.add_beveled_box_z(-1.62, -4.40, 21.15, 1.62, 1.75, 22.16, 0.44, "rubber")
    for y in (-3.6, -2.5, -1.4, -0.3, 0.8):
        p.add_box(-1.34, y, 22.10, 1.34, y + 0.34, 22.24, "phosphate", skip=("nz",))
    # Ergonomic forward pistol grip well ahead of rear magwell
    p.add_swept_chamfer_x([
        (-0.80, 2.20, -2.20, 1.05),
        (-0.20, 2.45, -4.35, 1.08),
        (0.55, 3.05, -6.45, 1.10),
    ], "od_green", ch=0.26)
    # Grip front finger grooves
    for y, z in [(-3.3, -0.38), (-4.4, -0.02), (-5.5, 0.36)]:
        p.add_box(-0.92, y - 0.16, z - 0.18, 0.92, y + 0.16, z + 0.12, "phosphate")
    # Proper forward hollow trigger guard loop (3 convex bars) ahead of pistol grip
    p.add_box(-0.38, -5.80, -3.58, 0.38, -2.95, -3.12, "od_green")
    p.add_box(-0.38, -6.08, -3.35, 0.38, -5.62, -0.05, "od_green")
    p.add_prism_x([
        (-0.28, -5.64), (0.04, -6.06), (0.36, -5.58), (0.28, -4.92), (-0.24, -4.92),
    ], -0.38, 0.38, "od_green")
    # Curved steel trigger shoe properly inside hollow trigger guard loop
    _add_curved_trigger(p, z_top=-1.82, y_top=-3.10, depth=1.55, curve=0.36, x_half=0.18, mat="steel")
    # Rear magazine well funnel lip & steel magazine release paddle
    p.add_beveled_box_z(-1.58, -4.55, 8.95, 1.58, -2.95, 13.05, 0.28, "phosphate")
    p.add_beveled_box_z(-0.55, -4.95, 13.00, 0.55, -3.95, 13.55, 0.12, "steel")
    # Selector switch & takedown pins
    _add_selector_lever(p, -1.0, -0.82, 18.60, mat_hub="phosphate", mat_lever="steel")
    _add_pin_x(p, -1.45, 7.65, 1.74, r=0.18, mat="steel")
    _add_pin_x(p, -1.45, 19.65, 1.74, r=0.18, mat="steel")
    return p


def build_lm9_receiver() -> MeshPart:
    p = build_lm95_receiver()
    p.name = "lm9_receiver"
    # Modernized LM-9 top gunmetal reinforcement rail boss + side cocking track
    p.add_beveled_box_z(-1.32, 1.76, 0.20, 1.32, 2.28, 17.50, 0.22, "gunmetal")
    p.add_box(1.58, 0.92, 3.20, 1.72, 1.24, 10.60, "phosphate", skip=("nx",))
    return p


def build_lm95_barrel_standard() -> MeshPart:
    p = MeshPart("lm95_barrel_standard")
    p.add_oct_cyl_z(0.0, 0.0, -14.2, 0.1, 0.64, 0.72, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -15.0, -14.2, 0.74, 0.74, "steel", segs=16, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -15.05, -14.95, 0.34, 0.34, "cavity", segs=12, cap0=True, cap1=False)
    # Gas block collar + bayonet lug
    p.add_oct_cyl_z(0.0, 0.0, -10.8, -9.2, 0.80, 0.80, "phosphate", segs=12, cap0=True, cap1=True)
    p.add_beveled_box_z(-0.48, 0.48, -10.8, 0.48, 1.12, -9.2, 0.12, "phosphate")
    p.add_beveled_box_z(-0.36, -0.95, -10.5, 0.36, -0.58, -9.5, 0.08, "phosphate")
    return p


def build_lm95_barrel_short() -> MeshPart:
    p = MeshPart("lm95_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -10.7, 0.1, 0.64, 0.72, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -11.5, -10.7, 0.74, 0.74, "steel", segs=16, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -11.55, -11.45, 0.34, 0.34, "cavity", segs=12, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -8.3, -6.9, 0.80, 0.80, "phosphate", segs=12, cap0=True, cap1=True)
    p.add_beveled_box_z(-0.48, 0.48, -8.2, 0.48, 1.12, -6.8, 0.12, "phosphate")
    return p


def build_lm95_barrel_long() -> MeshPart:
    p = MeshPart("lm95_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -20.2, 0.1, 0.66, 0.74, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -21.0, -20.2, 0.74, 0.74, "steel", segs=16, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -21.05, -20.95, 0.34, 0.34, "cavity", segs=12, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -12.8, -10.8, 0.82, 0.82, "phosphate", segs=12, cap0=True, cap1=True)
    p.add_beveled_box_z(-0.48, 0.48, -12.6, 0.48, 1.12, -10.8, 0.12, "phosphate")
    p.add_beveled_box_z(-0.36, -0.95, -12.2, 0.36, -0.58, -11.2, 0.08, "phosphate")
    return p


def build_lm95_handguard_poly() -> MeshPart:
    p = MeshPart("lm95_handguard_poly")
    # Tapered sleek OD-green QBZ-95 polymer forend
    p.add_beveled_box_z(-1.52, -1.78, -8.55, 1.52, 1.46, 0.05, 0.48, "od_green")
    # Front integrated vertical handstop / ergonomic curved hook
    p.add_beveled_box_z(-1.08, -2.36, -8.66, 1.08, -1.55, -7.25, 0.28, "od_green")
    # 4 recessed cooling vents along both sides
    for z in (-7.6, -5.8, -4.0, -2.2):
        p.add_box(1.46, -0.45, z, 1.56, 0.55, z + 0.92, "cavity", skip=("nx",))
        p.add_box(-1.56, -0.45, z, -1.46, 0.55, z + 0.92, "cavity", skip=("px",))
    # Bottom anti-slip grip ribs
    for z in (-6.4, -4.8, -3.2, -1.6):
        p.add_box(-1.05, -1.86, z, 1.05, -1.74, z + 0.48, "phosphate", skip=("py",))
    # Front steel ferrule collar
    p.add_beveled_box_z(-1.38, -1.56, -8.62, 1.38, 1.32, -8.08, 0.38, "phosphate")
    return p


def build_lm95_handguard_rail() -> MeshPart:
    p = MeshPart("lm95_handguard_rail")
    p.add_beveled_box_z(-1.56, -1.82, -8.55, 1.56, 1.46, 0.05, 0.38, "gunmetal")
    p.add_beveled_box_z(-1.08, -2.35, -8.40, 1.08, -1.78, -0.20, 0.14, "phosphate")
    p.add_beveled_box_z(1.48, -0.88, -8.40, 1.80, 0.88, -0.20, 0.14, "phosphate")
    p.add_beveled_box_z(-1.80, -0.88, -8.40, -1.48, 0.88, -0.20, 0.14, "phosphate")
    _add_picatinny_teeth_y(p, 1.12, -2.28, -2.56, -8.2, -0.5, count=6, mat="phosphate", duty=0.52)
    _add_picatinny_teeth_x(p, 1.74, 2.02, 0.82, -8.2, -0.5, count=6, mat="phosphate", duty=0.52)
    _add_picatinny_teeth_x(p, -1.74, -2.02, 0.82, -8.2, -0.5, count=6, mat="phosphate", duty=0.52)
    return p


def build_lm95_carry_handle() -> MeshPart:
    """High iconic QBZ-95 bullpup carry handle bridge with charging handle & hooded sight."""
    p = MeshPart("lm95_carry_handle")
    # Swept front & rear riser pillars
    p.add_prism_x([(-1.20, -0.05), (1.35, -0.05), (2.25, 2.55), (-0.15, 2.55)], -0.78, 0.78, "phosphate")
    p.add_prism_x([(12.60, -0.05), (15.35, -0.05), (14.40, 2.55), (11.80, 2.55)], -0.78, 0.78, "phosphate")
    # Elevated bridge spine
    p.add_beveled_box_z(-0.88, 2.45, -1.10, 0.88, 3.45, 15.20, 0.24, "phosphate")
    # Subtle side lightening bevels along carry handle spine
    p.add_box(0.84, 2.74, 2.50, 0.92, 3.16, 11.70, "gunmetal", skip=("nx",))
    p.add_box(-0.92, 2.74, 2.50, -0.84, 3.16, 11.70, "gunmetal", skip=("px",))
    # Integrated reciprocating charging handle nested inside front carry handle arch
    p.add_oct_cyl_y(0.0, 5.20, 0.65, 2.42, 0.34, 0.34, "steel", segs=12, cap0=True, cap1=True)
    p.add_oct_cyl_y(0.0, 5.20, 0.45, 0.95, 0.42, 0.34, "phosphate", segs=12, cap0=True, cap1=True)
    # Hooded front sight tower with center post
    p.add_closed_frame_z(-0.62, 3.38, 0.62, 4.18, -0.34, 3.55, 0.34, 3.98, -1.55, -0.95, "steel")
    p.add_box(-0.07, 3.52, -1.35, 0.07, 3.92, -1.15, "steel", skip=("ny",))
    # High-contrast open rear peep-sight aperture ring + 12-sided elevation drum (clear Panel 04)
    p.add_beveled_box_z(-0.82, 3.38, 13.80, 0.82, 3.66, 15.55, 0.12, "phosphate")
    p.add_closed_frame_z(-0.62, 3.62, 0.62, 4.38, -0.26, 3.80, 0.26, 4.22, 14.35, 15.10, "steel")
    # Dark interior aperture bevel ring + bright amber contrast alignment pips flanking peep hole
    p.add_box(-0.58, 3.96, 14.32, -0.34, 4.06, 15.14, "amber")
    p.add_box(0.34, 3.96, 14.32, 0.58, 4.06, 15.14, "amber")
    p.add_oct_cyl_z(0.92, 3.74, 14.35, 14.95, 0.26, 0.26, "steel", segs=12, cap0=True, cap1=True)
    return p


def build_lm95_rail_handle() -> MeshPart:
    p = MeshPart("lm95_rail_handle")
    p.add_prism_x([(-1.20, -0.05), (1.35, -0.05), (2.25, 2.55), (-0.15, 2.55)], -0.82, 0.82, "gunmetal")
    p.add_prism_x([(12.60, -0.05), (15.35, -0.05), (14.40, 2.55), (11.80, 2.55)], -0.82, 0.82, "gunmetal")
    p.add_beveled_box_z(-1.14, 2.45, -1.50, 1.14, 3.25, 15.50, 0.20, "phosphate")
    _add_picatinny_teeth_y(p, 1.19, 3.20, 3.52, -1.2, 15.1, count=12, mat="phosphate", duty=0.52)
    # Reciprocating steel charging handle inside arch
    p.add_oct_cyl_y(0.0, 5.20, 0.65, 2.42, 0.34, 0.34, "steel", segs=12, cap0=True, cap1=True)
    p.add_oct_cyl_y(0.0, 5.20, 0.45, 0.95, 0.42, 0.34, "phosphate", segs=12, cap0=True, cap1=True)
    p.add_closed_frame_z(-0.62, 3.38, 0.62, 4.25, -0.34, 3.58, 0.34, 4.05, -1.55, -0.95, "steel")
    p.add_box(-0.07, 3.54, -1.35, 0.07, 3.94, -1.15, "steel", skip=("ny",))
    return p


def build_lm95_magazine() -> MeshPart:
    """Strongly curved 5.8x42mm ribbed polymer bullpup magazine with brass top round."""
    p = MeshPart("lm95_magazine")
    sections = [
        (-1.45, 1.45, 1.68, 0.92),
        (-1.58, 1.38, -0.75, 1.00),
        (-1.95, 1.05, -3.35, 1.04),
        (-2.55, 0.45, -5.95, 1.06),
        (-3.20, -0.20, -8.10, 1.08),
    ]
    p.add_swept_chamfer_x(sections, "od_green", ch=0.24)
    # Horizontal molded polymer stiffening ribs following the curve
    for zf, zb, y, xh in [
        (-1.60, 1.36, -1.25, 1.07),
        (-1.92, 1.06, -3.05, 1.11),
        (-2.38, 0.60, -4.95, 1.13),
        (-2.88, 0.10, -6.85, 1.14),
    ]:
        p.add_swept_rect_x([
            (zf + 0.14, zb - 0.14, y - 0.18, xh),
            (zf + 0.14, zb - 0.14, y + 0.18, xh),
        ], "phosphate")
    # Molded rubber floorplate + pull tab
    p.add_swept_chamfer_x([
        (-3.30, -0.30, -8.00, 1.12),
        (-3.38, -0.38, -8.46, 1.14),
    ], "rubber", ch=0.22)
    # Steel feed lips + visible 5.8x42mm brass top cartridge
    p.add_box(-0.88, 1.28, -1.28, -0.58, 1.72, 1.25, "steel")
    p.add_box(0.58, 1.28, -1.28, 0.88, 1.72, 1.25, "steel")
    _add_brass_round_z(p, 0.0, 1.50, -1.18, 1.12, r=0.24, segs=12)
    return p


def build_lm95_drum() -> MeshPart:
    """Heavy 75-rd LM-95 support drum magazine with steel center hubs & brass round."""
    p = MeshPart("lm95_drum")
    p.add_beveled_box_z(-1.02, -3.10, -1.45, 1.02, 1.68, 1.45, 0.24, "phosphate")
    p.add_box(-0.88, 1.28, -1.28, -0.58, 1.72, 1.25, "steel")
    p.add_box(0.58, 1.28, -1.28, 0.88, 1.72, 1.25, "steel")
    _add_brass_round_z(p, 0.0, 1.50, -1.18, 1.12, r=0.24, segs=12)
    # 16-sided ribbed drum housing
    p.add_oct_cyl_z(0.0, -5.20, -2.18, 2.18, 3.30, 3.30, "od_green", segs=16, cap0=True, cap1=True)
    # Front/rear concentric stamped steel hub plates + winding key
    p.add_oct_cyl_z(0.0, -5.20, -2.26, -2.12, 1.88, 1.88, "steel", segs=16, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -5.20, 2.12, 2.26, 1.88, 1.88, "steel", segs=16, cap0=False, cap1=True)
    p.add_box(-1.12, -5.42, -2.38, 1.12, -4.98, -2.20, "phosphate")
    return p


PARTS = {
    "iw10_lower": build_iw10_lower,
    "iw7_lower": build_iw7_lower,
    "iw10_upper": build_iw10_upper,
    "iw10_barrel_long": build_iw10_barrel_long,
    "iw10_barrel_short": build_iw10_barrel_short,
    "iw10_handguard_slotted": build_iw10_handguard_slotted,
    "iw10_handguard_quad": build_iw10_handguard_quad,
    "iw10_magazine": build_iw10_magazine,
    "iw10_magazine_short": build_iw10_magazine_short,
    "dh2_receiver": build_dh2_receiver,
    "dh7_lower": build_dh7_lower,
    "dh2_barrel_standard": build_dh2_barrel_standard,
    "dh2_barrel_short": build_dh2_barrel_short,
    "dh2_handguard_poly": build_dh2_handguard_poly,
    "dh2_handguard_rail": build_dh2_handguard_rail,
    "dh2_rear_sight": build_dh2_rear_sight,
    "dh2_top_rail": build_dh2_top_rail,
    "dh2_stock_adapter": build_dh2_stock_adapter,
    "dh2_stock_folding": build_dh2_stock_folding,
    "lm95_receiver": build_lm95_receiver,
    "lm9_receiver": build_lm9_receiver,
    "lm95_barrel_standard": build_lm95_barrel_standard,
    "lm95_barrel_short": build_lm95_barrel_short,
    "lm95_barrel_long": build_lm95_barrel_long,
    "lm95_handguard_poly": build_lm95_handguard_poly,
    "lm95_handguard_rail": build_lm95_handguard_rail,
    "lm95_carry_handle": build_lm95_carry_handle,
    "lm95_rail_handle": build_lm95_rail_handle,
    "lm95_magazine": build_lm95_magazine,
    "lm95_drum": build_lm95_drum,
}

WEAPONS = [
    {"id": "iw10", "brand": "IRONWORKS", "name": "IW-10", "caliber": "7.62\u00d751mm", "build": "iw10", "budget_tris": 3200},
    {"id": "iw7",  "brand": "IRONWORKS", "name": "IW-7",  "caliber": "7.62\u00d751mm", "build": "iw7",  "budget_tris": 3200},
    {"id": "dh2",  "brand": "DAEHAN",    "name": "DH-2",  "caliber": "5.56\u00d745mm", "build": "dh2",  "budget_tris": 3200},
    {"id": "dh7",  "brand": "DAEHAN",    "name": "DH-7",  "caliber": "7.62\u00d751mm", "build": "dh7",  "budget_tris": 3200},
    {"id": "lm95", "brand": "LONGMEN",   "name": "LM-95", "caliber": "5.8\u00d742mm",  "build": "lm95", "budget_tris": 3200},
    {"id": "lm9",  "brand": "LONGMEN",   "name": "LM-9",  "caliber": "5.8\u00d742mm",  "build": "lm9",  "budget_tris": 3200},
]
