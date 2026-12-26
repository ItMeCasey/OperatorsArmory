"""Batch 2E — Remaining Shared Attachments (40 parts):
- Optics: holo_sight, reflex_sight, tube_dot, prism_scope, scope, long_scope,
          thermal_scope, magnifier, night_clip, thermal_clip, front_sight, rear_sight
- Muzzle: suppressor, suppressor_compact, suppressor_shotgun, flash_hider,
          compensator, linear_comp, choke_breacher
- Grips/Rails: angled_grip, stubby_grip, hand_stop, bipod, rail_section_long
- Laser/Light variants: laser_blue, laser_cyan, laser_green, laser_ir, laser_purple,
          laser_yellow, pistol_combo, pistol_light, pistol_laser, pistol_laser_*,
          weapon_light_ir

All parts match exact data/oa/gun_part/*.json socket/rail coordinate spaces.
"""
from __future__ import annotations

from ..mesh import MeshPart


# =============================================================================
# OPTICS & IRON SIGHTS
# =============================================================================

def build_holo_sight() -> MeshPart:
    """EOTech-style boxy hooded holographic sight."""
    p = MeshPart("holo_sight")
    p.add_beveled_box_z(-1.42, 0.0, -2.18, 1.42, 0.88, 1.98, 0.16, "phosphate")
    # Hooded outer protective aluminum arch
    p.add_closed_frame_z(-1.72, 0.82, 1.72, 3.48, -1.28, 1.18, 1.28, 3.12, -1.90, 1.65, "gunmetal")
    p.add_quad_lens_z(-1.28, 1.18, 1.28, 3.12, -1.65, -1.0, "optic_front")
    p.add_quad_lens_z(-1.28, 1.18, 1.28, 3.12, 1.35, 1.0, "optic_rear")
    # Side battery hump & amber button accent
    p.add_beveled_box_z(1.40, 0.82, -1.95, 1.82, 1.65, 0.85, 0.14, "phosphate")
    p.add_box(-1.60, 0.35, 1.05, -1.40, 0.72, 1.65, "amber", skip=("px",))
    return p


def build_reflex_sight() -> MeshPart:
    """Open micro RMR-style reflex sight."""
    p = MeshPart("reflex_sight")
    p.add_beveled_box_z(-1.24, 0.0, -0.98, 1.24, 0.45, 0.98, 0.14, "phosphate")
    p.add_closed_frame_z(-1.34, 0.42, 1.34, 2.12, -1.06, 0.65, 1.06, 1.88, -0.45, 0.25, "gunmetal")
    p.add_quad_lens_z(-1.06, 0.65, 1.06, 1.88, -0.20, -1.0, "optic_front")
    p.add_quad_lens_z(-1.06, 0.65, 1.06, 1.88, 0.05, 1.0, "optic_rear")
    return p


def build_tube_dot() -> MeshPart:
    """CompM4 / Aimpoint PRO-style closed 30mm tube red dot on riser."""
    p = MeshPart("tube_dot")
    p.add_beveled_box_z(-1.12, 0.0, -1.65, 1.12, 1.32, 1.65, 0.18, "phosphate")
    p.add_oct_cyl_z(0.0, 2.42, -2.58, 2.18, 1.28, 1.28, "gunmetal", segs=10, cap0=True, cap1=True,
                    lens_cap0="optic_front", lens_cap1="optic_rear")
    # Windage/elevation capped turrets
    p.add_oct_cyl_y(0.0, 0.0, 3.35, 3.74, 0.38, 0.38, "phosphate", segs=6, cap0=False, cap1=True)
    p.add_box(1.18, 2.10, -0.38, 1.88, 2.75, 0.38, "phosphate")
    p.add_box(-1.52, 2.15, -0.25, -1.24, 2.65, 0.25, "amber", skip=("px",))
    return p


def build_prism_scope() -> MeshPart:
    """ACOG-style 4x fixed prism combat optic with fiber optic top bar."""
    p = MeshPart("prism_scope")
    p.add_beveled_box_z(-1.05, 0.0, -2.90, 1.05, 1.15, 2.90, 0.18, "phosphate")
    p.add_oct_cyl_z(0.0, 2.18, -4.58, 3.68, 1.28, 1.06, "gunmetal", segs=10, cap0=True, cap1=True,
                    lens_cap0="optic_front", lens_cap1="optic_rear")
    # Iconic fiber optic light-gathering tube along top
    p.add_beveled_box_z(-0.24, 3.18, -3.40, 0.24, 3.48, 1.80, 0.08, "amber")
    p.add_oct_cyl_y(0.0, -0.80, 3.12, 3.48, 0.36, 0.36, "phosphate", segs=6, cap0=False, cap1=True)
    return p


def build_scope() -> MeshPart:
    """1-6x / 3-9x LPVO tactical variable scope with sleek 16-sided tube, rings & turrets."""
    p = MeshPart("scope")
    # Machined cantilever rail base with recoil clamp bolts
    p.add_beveled_box_z(-1.02, 0.0, -4.35, 1.02, 0.58, 4.35, 0.14, "phosphate")
    for z_bolt in (-2.9, 2.9):
        p.add_box(-1.14, 0.14, z_bolt - 0.22, 1.14, 0.46, z_bolt + 0.22, "steel")
    # Dual sculpted scope mount rings with chamfered top straps & cross-bolts
    for z0, z1 in ((-3.55, -1.95), (1.95, 3.55)):
        p.add_beveled_box_z(-1.04, 0.52, z0, 1.04, 1.56, z1, 0.18, "phosphate")
        p.add_oct_cyl_z(0.0, 2.02, z0, z1, 1.10, 1.10, "phosphate", segs=16, cap0=True, cap1=True)
        # Side steel ring clamping screws
        p.add_box(-1.18, 1.88, (z0 + z1) * 0.5 - 0.16, 1.18, 2.16, (z0 + z1) * 0.5 + 0.16, "steel")
    # Smooth 16-sided main tube + flared objective & ocular bells
    p.add_oct_cyl_z(0.0, 2.02, -4.20, 3.90, 0.88, 0.88, "gunmetal", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 2.02, -7.52, -4.20, 1.32, 0.88, "gunmetal", segs=16, cap0=True, cap1=False, lens_cap0="optic_front")
    # Subtle objective lens bevel ring
    p.add_oct_cyl_z(0.0, 2.02, -7.60, -7.28, 1.36, 1.36, "phosphate", segs=16, cap0=False, cap1=True)
    # Flared ocular bell + magnification zoom ring & throw lever
    p.add_oct_cyl_z(0.0, 2.02, 3.90, 6.62, 0.96, 1.18, "gunmetal", segs=16, cap0=False, cap1=True, lens_cap1="optic_rear")
    p.add_oct_cyl_z(0.0, 2.02, 3.55, 4.18, 1.08, 1.08, "rubber", segs=16, cap0=True, cap1=True)
    p.add_box(-0.14, 2.98, 3.68, 0.14, 3.48, 4.02, "steel")  # throw lever
    # Knurled target elevation & windage turrets + brass/steel caps
    p.add_oct_cyl_y(0.0, 0.0, 2.75, 3.42, 0.50, 0.50, "phosphate", segs=12, cap0=False, cap1=True)
    p.add_oct_cyl_y(0.0, 0.0, 3.40, 3.50, 0.42, 0.42, "steel", segs=12, cap0=False, cap1=True)
    p.add_beveled_box_z(0.84, 1.62, -0.44, 1.78, 2.42, 0.44, 0.12, "phosphate")
    p.add_box(1.74, 1.78, -0.28, 1.88, 2.26, 0.28, "steel")
    return p


def build_long_scope() -> MeshPart:
    """High-magnification 5-25x56 long-range precision sniper scope with heavy rings & turrets."""
    p = MeshPart("long_scope")
    # Heavy one-piece tactical unimount base with 3 steel cross-bolts
    p.add_beveled_box_z(-1.14, 0.0, -5.25, 1.14, 0.68, 4.85, 0.16, "phosphate")
    for z_bolt in (-3.6, -0.2, 3.2):
        p.add_box(-1.26, 0.18, z_bolt - 0.24, 1.26, 0.52, z_bolt + 0.24, "steel")
    # Heavy dual 34mm scope rings with side hex bolts
    for z0, z1 in ((-4.35, -2.35), (2.15, 4.15)):
        p.add_beveled_box_z(-1.20, 0.62, z0, 1.20, 1.82, z1, 0.20, "phosphate")
        p.add_oct_cyl_z(0.0, 2.38, z0, z1, 1.30, 1.30, "phosphate", segs=16, cap0=True, cap1=True)
        p.add_box(-1.38, 2.22, (z0 + z1) * 0.5 - 0.20, 1.38, 2.54, (z0 + z1) * 0.5 + 0.20, "steel")
    # Smooth 16-sided 34mm main tube
    p.add_oct_cyl_z(0.0, 2.38, -5.20, 4.45, 1.04, 1.04, "gunmetal", segs=16, cap0=False, cap1=False)
    # Huge flared 56mm objective bell + sunshade rim ring
    p.add_oct_cyl_z(0.0, 2.38, -11.62, -5.20, 1.88, 1.04, "gunmetal", segs=16, cap0=True, cap1=False, lens_cap0="optic_front")
    p.add_oct_cyl_z(0.0, 2.38, -11.72, -11.15, 1.94, 1.94, "phosphate", segs=16, cap0=False, cap1=True)
    # Ocular bell + ribbed diopter/zoom ring & throw lever
    p.add_oct_cyl_z(0.0, 2.38, 4.45, 8.92, 1.14, 1.38, "gunmetal", segs=16, cap0=False, cap1=True, lens_cap1="optic_rear")
    p.add_oct_cyl_z(0.0, 2.38, 4.35, 5.15, 1.24, 1.24, "rubber", segs=16, cap0=True, cap1=True)
    p.add_box(-0.16, 3.52, 4.55, 0.16, 4.08, 4.92, "steel")
    # Saddle block housing
    p.add_beveled_box_z(-1.14, 1.32, -1.08, 1.14, 3.42, 1.08, 0.16, "gunmetal")
    # Tall knurled ballistic elevation turret with bright zero-stop steel ring
    p.add_oct_cyl_y(0.0, 0.0, 3.35, 4.38, 0.64, 0.64, "phosphate", segs=14, cap0=False, cap1=True)
    p.add_oct_cyl_y(0.0, 0.0, 3.35, 3.56, 0.69, 0.69, "steel", segs=14, cap0=False, cap1=True)
    p.add_oct_cyl_y(0.0, 0.0, 4.34, 4.48, 0.48, 0.48, "steel", segs=12, cap0=False, cap1=True)
    # Right windage turret + left parallax dial
    p.add_beveled_box_z(0.98, 1.88, -0.58, 2.04, 2.88, 0.58, 0.14, "phosphate")
    p.add_box(1.98, 2.08, -0.34, 2.14, 2.68, 0.34, "steel")
    p.add_beveled_box_z(-1.90, 1.98, -0.50, -0.98, 2.78, 0.50, 0.14, "phosphate")
    p.add_box(-2.00, 2.14, -0.30, -1.84, 2.62, 0.30, "steel")
    return p


def build_thermal_scope() -> MeshPart:
    """Boxy tactical thermal imaging optic with germanium front lens."""
    p = MeshPart("thermal_scope")
    p.add_beveled_box_z(-1.12, 0.0, -3.10, 1.12, 0.96, 2.90, 0.16, "phosphate")
    p.add_beveled_box_z(-1.50, 0.92, -4.58, 1.50, 3.45, 2.40, 0.28, "gunmetal")
    p.add_oct_cyl_z(0.0, 2.18, -4.62, -3.40, 1.08, 1.08, "amber", segs=10, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 2.18, 2.25, 3.72, 1.12, 0.98, "rubber", segs=10, cap0=False, cap1=True, lens_cap1="optic_rear")
    return p


def build_magnifier() -> MeshPart:
    p = MeshPart("magnifier")
    p.add_beveled_box_z(-1.02, 0.0, -1.25, 1.02, 1.25, 1.25, 0.16, "phosphate")
    p.add_oct_cyl_z(0.0, 2.28, -2.32, 2.12, 1.04, 1.04, "gunmetal", segs=10, cap0=True, cap1=True,
                    lens_cap0="optic_front", lens_cap1="optic_rear")
    return p


def build_night_clip() -> MeshPart:
    p = MeshPart("night_clip")
    p.add_beveled_box_z(-1.08, 0.0, -1.65, 1.08, 0.92, 1.45, 0.16, "phosphate")
    p.add_beveled_box_z(-1.28, 0.88, -2.74, 1.28, 3.18, 1.78, 0.28, "od_green")
    p.add_oct_cyl_z(0.0, 2.02, -2.76, -2.10, 0.94, 0.94, "optic_front", segs=8, cap0=True, cap1=False)
    return p


def build_thermal_clip() -> MeshPart:
    p = MeshPart("thermal_clip")
    p.add_beveled_box_z(-1.08, 0.0, -1.65, 1.08, 0.92, 1.45, 0.16, "phosphate")
    p.add_beveled_box_z(-1.22, 0.88, -2.52, 1.22, 3.12, 1.88, 0.26, "gunmetal")
    p.add_oct_cyl_z(0.0, 2.00, -2.55, -1.95, 0.88, 0.88, "amber", segs=8, cap0=True, cap1=False)
    return p


def build_front_sight() -> MeshPart:
    p = MeshPart("front_sight")
    p.add_beveled_box_z(-1.06, 0.0, -0.58, 1.06, 0.48, 0.68, 0.12, "phosphate")
    p.add_closed_frame_z(-0.78, 0.45, 0.78, 1.82, -0.44, 0.65, 0.44, 1.62, -0.35, 0.35, "steel")
    p.add_box(-0.12, 0.65, -0.12, 0.12, 1.42, 0.12, "amber")
    return p


def build_rear_sight() -> MeshPart:
    p = MeshPart("rear_sight")
    p.add_beveled_box_z(-1.06, 0.0, -0.78, 1.06, 0.48, 0.78, 0.12, "phosphate")
    p.add_closed_frame_z(-0.88, 0.45, 0.88, 1.82, -0.46, 0.68, 0.46, 1.62, -0.32, 0.32, "steel")
    return p


# =============================================================================
# MUZZLE DEVICES & SUPPRESSORS
# =============================================================================

def build_suppressor() -> MeshPart:
    p = MeshPart("suppressor")
    p.add_oct_cyl_z(0.0, 0.0, -9.04, 0.05, 0.90, 0.92, "phosphate", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -1.25, 0.0, 0.94, 0.94, "steel", segs=10, cap0=False, cap1=False)
    return p


def build_suppressor_compact() -> MeshPart:
    p = MeshPart("suppressor_compact")
    p.add_oct_cyl_z(0.0, 0.0, -4.92, 0.05, 0.98, 1.02, "phosphate", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -0.95, 0.0, 1.04, 1.04, "steel", segs=10, cap0=False, cap1=False)
    return p


def build_suppressor_shotgun() -> MeshPart:
    """Salvo 12-style tall rectangular offset shotgun suppressor."""
    p = MeshPart("suppressor_shotgun")
    p.add_beveled_box_z(-1.36, -0.98, -11.62, 1.36, 2.08, 0.05, 0.34, "phosphate")
    p.add_oct_cyl_z(0.0, 0.0, -11.64, -11.20, 0.68, 0.68, "cavity", segs=8, cap0=True, cap1=False)
    return p


def build_flash_hider() -> MeshPart:
    p = MeshPart("flash_hider")
    p.add_oct_cyl_z(0.0, 0.0, -1.05, 0.05, 0.72, 0.72, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -2.88, -1.05, 0.76, 0.72, "phosphate", segs=6, cap0=True, cap1=False, lens_cap0="cavity")
    return p


def build_compensator() -> MeshPart:
    p = MeshPart("compensator")
    p.add_oct_cyl_z(0.0, 0.0, -0.95, 0.05, 0.88, 0.82, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -2.20, -0.95, 0.56, 0.56, "cavity", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -2.75, -2.20, 0.96, 0.96, "phosphate", segs=8, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -3.35, -2.75, 0.56, 0.56, "cavity", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -3.72, -3.35, 0.94, 0.96, "steel", segs=8, cap0=True, cap1=False, lens_cap0="cavity")
    return p


def build_linear_comp() -> MeshPart:
    p = MeshPart("linear_comp")
    p.add_oct_cyl_z(0.0, 0.0, -3.54, 0.05, 1.06, 0.98, "gunmetal", segs=8, cap0=True, cap1=False, lens_cap0="cavity")
    return p


def build_choke_breacher() -> MeshPart:
    p = MeshPart("choke_breacher")
    p.add_oct_cyl_z(0.0, 0.0, -2.15, 0.05, 1.02, 0.96, "blued_steel", segs=8, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -3.08, -2.15, 1.10, 1.02, "steel", segs=6, cap0=True, cap1=False, lens_cap0="cavity")
    return p


# =============================================================================
# GRIPS, BIPOD & RAIL
# =============================================================================

def build_angled_grip() -> MeshPart:
    p = MeshPart("angled_grip")
    p.add_beveled_box_z(-0.96, -0.58, -2.58, 0.96, 0.05, 1.90, 0.16, "polymer_fde")
    p.add_prism_x([(-2.55, -0.55), (-1.45, -2.98), (0.85, -1.55), (1.88, -0.55)], -0.94, 0.94, "polymer_fde")
    return p


def build_stubby_grip() -> MeshPart:
    p = MeshPart("stubby_grip")
    p.add_beveled_box_z(-0.96, -0.60, -1.08, 0.96, 0.05, 1.08, 0.18, "phosphate")
    p.add_oct_cyl_y(0.0, 0.0, -2.75, -0.58, 0.86, 0.92, "polymer_fde", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_y(0.0, 0.0, -3.12, -2.68, 0.92, 0.86, "rubber", segs=8, cap0=True, cap1=False)
    return p


def build_hand_stop() -> MeshPart:
    p = MeshPart("hand_stop")
    p.add_beveled_box_z(-0.94, -0.45, -0.78, 0.94, 0.05, 0.78, 0.14, "phosphate")
    p.add_prism_x([(-0.55, -0.42), (0.55, -0.42), (0.15, -1.56), (-0.35, -1.56)], -0.72, 0.72, "rubber")
    return p


def build_bipod() -> MeshPart:
    """Harris-style tactical bipod: pivot cradle, steel lock knob, external coil springs,
    telescoping cylindrical legs, detent collars & rubberized foot pads."""
    import math
    p = MeshPart("bipod")
    # Rail/swivel clamp base + angled cradle saddle
    p.add_beveled_box_z(-1.42, -0.78, -1.16, 1.42, 0.08, 1.16, 0.20, "phosphate")
    p.add_beveled_box_z(-1.10, -1.48, -0.92, 1.10, -0.72, 0.92, 0.16, "gunmetal")
    # Cross-bolt rail clamp & knurled cant lock lever at rear
    p.add_box(-1.58, -0.52, -0.22, 1.58, -0.18, 0.22, "steel")
    p.add_oct_cyl_z(0.0, -1.10, 0.88, 1.48, 0.30, 0.30, "steel", segs=10, cap0=True, cap1=True)
    # Pivot hinge ears & steel cross-axle
    for sx in (-1.18, 1.18):
        p.add_box(sx - 0.18, -1.68, -0.62, sx + 0.18, -0.82, 0.62, "phosphate")
    # Deployed splayed legs (upper outer tube + telescoping lower tube + coil springs + feet)
    for side in (-1.0, 1.0):
        # Upper fixed strut from pivot (x=±1.02, y=-1.30) to collar (x=±2.48, y=-5.95)
        x_top = side * 1.02
        x_mid = side * 2.48
        x_bot = side * 3.55
        p.add_prism_z([
            (x_top - 0.32, -1.24), (x_top + 0.32, -1.24),
            (x_mid + 0.30, -5.95), (x_mid - 0.30, -5.95),
        ], -0.34, 0.34, "blued_steel")
        # Mid detent locking collar & spring release button
        p.add_beveled_box_z(x_mid - 0.44, -6.32, -0.44, x_mid + 0.44, -5.62, 0.44, 0.12, "phosphate")
        p.add_box(x_mid + side * 0.38, -6.12, -0.18, x_mid + side * 0.56, -5.80, 0.18, "steel")
        # Lower telescoping inner stainless-accent leg down to foot
        p.add_prism_z([
            (x_mid - 0.22, -6.20), (x_mid + 0.22, -6.20),
            (x_bot + 0.20, -9.28), (x_bot - 0.20, -9.28),
        ], -0.24, 0.24, "steel")
        # External return coil spring (6 crisp steel coil rings parallel to upper leg)
        for k in range(6):
            t = 0.14 + k * 0.12
            sx_c = x_top + (x_mid - x_top) * t - side * 0.46
            sy_c = -1.28 + (-5.95 + 1.28) * t
            p.add_beveled_box_z(sx_c - 0.18, sy_c - 0.10, -0.18, sx_c + 0.18, sy_c + 0.10, 0.18, 0.04, "steel")
        # Canted heavy ribbed rubber foot pad
        p.add_beveled_box_z(x_bot - 0.48, -9.82, -0.78, x_bot + 0.48, -9.18, 0.78, 0.18, "rubber")
        p.add_beveled_box_z(x_bot - 0.38, -9.90, -0.62, x_bot + 0.38, -9.76, 0.62, 0.10, "phosphate")
    return p


def build_rail_section_long() -> MeshPart:
    p = MeshPart("rail_section_long")
    p.add_prism_z([
        (-1.12, -0.04), (1.12, -0.04), (1.12, 0.48),
        (0.90, 0.72), (-0.90, 0.72), (-1.12, 0.48)
    ], -4.88, 4.88, "phosphate")
    for z in (-4.4, -2.4, -0.4, 1.6, 3.6):
        p.add_box(-1.16, 0.68, z, 1.16, 0.94, z + 0.92, "phosphate", skip=("ny",))
    return p


# =============================================================================
# LASERS & LIGHTS
# =============================================================================

def _make_peq_laser(name: str, body_mat: str, lens_mat: str = "laser_lens") -> MeshPart:
    p = MeshPart(name)
    p.add_beveled_box_z(-0.90, 0.0, -1.96, 0.78, 1.54, 1.84, 0.20, body_mat)
    p.add_box(-0.62, -0.05, -1.72, 0.62, 0.22, 1.56, "phosphate", skip=("py",))
    p.add_box(-1.14, 0.48, -0.62, -0.88, 1.14, 0.82, "rubber", skip=("px",))
    p.add_oct_cyl_z(-0.08, 1.08, -2.18, -1.90, 0.38, 0.38, "phosphate", segs=6, cap0=True, cap1=False, lens_cap0=lens_mat)
    p.add_oct_cyl_z(-0.08, 0.50, -2.12, -1.90, 0.25, 0.25, "steel", segs=6, cap0=True, cap1=False)
    return p


def build_weapon_light_ir() -> MeshPart:
    p = MeshPart("weapon_light_ir")
    p.add_beveled_box_z(-0.58, -0.80, -1.20, 0.58, 0.05, 1.20, 0.16, "phosphate")
    p.add_oct_cyl_z(0.0, -1.10, -2.52, 2.25, 0.62, 0.62, "od_green", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, -1.10, -3.82, -2.42, 0.90, 0.76, "phosphate", segs=8, cap0=True, cap1=False, lens_cap0="laser_lens")
    p.add_oct_cyl_z(0.0, -1.10, 2.18, 2.74, 0.56, 0.62, "rubber", segs=8, cap0=False, cap1=True)
    return p


def build_pistol_light() -> MeshPart:
    p = MeshPart("pistol_light")
    p.add_beveled_box_z(-1.18, -1.85, -2.62, 1.18, 0.04, 1.58, 0.24, "phosphate")
    p.add_oct_cyl_z(0.0, -0.92, -2.64, -1.60, 0.84, 0.84, "gunmetal", segs=8, cap0=True, cap1=False, lens_cap0="light_lens")
    return p


def build_pistol_combo() -> MeshPart:
    p = build_pistol_light()
    p.name = "pistol_combo"
    p.add_beveled_box_z(-0.92, -2.58, -2.10, 0.92, -1.80, 1.05, 0.18, "phosphate")
    p.add_oct_cyl_z(0.0, -2.20, -2.24, -2.06, 0.30, 0.30, "laser_lens", segs=6, cap0=True, cap1=False)
    return p


def _make_pistol_laser(name: str, body_mat: str, lens_mat: str = "laser_lens") -> MeshPart:
    p = MeshPart(name)
    p.add_beveled_box_z(-1.14, -1.56, -1.82, 1.14, 0.04, 1.32, 0.22, body_mat)
    p.add_oct_cyl_z(0.0, -0.82, -1.84, -1.40, 0.38, 0.38, "phosphate", segs=6, cap0=True, cap1=False, lens_cap0=lens_mat)
    return p


PARTS = {
    "holo_sight": build_holo_sight,
    "reflex_sight": build_reflex_sight,
    "tube_dot": build_tube_dot,
    "prism_scope": build_prism_scope,
    "scope": build_scope,
    "long_scope": build_long_scope,
    "thermal_scope": build_thermal_scope,
    "magnifier": build_magnifier,
    "night_clip": build_night_clip,
    "thermal_clip": build_thermal_clip,
    "front_sight": build_front_sight,
    "rear_sight": build_rear_sight,
    "suppressor": build_suppressor,
    "suppressor_compact": build_suppressor_compact,
    "suppressor_shotgun": build_suppressor_shotgun,
    "flash_hider": build_flash_hider,
    "compensator": build_compensator,
    "linear_comp": build_linear_comp,
    "choke_breacher": build_choke_breacher,
    "angled_grip": build_angled_grip,
    "stubby_grip": build_stubby_grip,
    "hand_stop": build_hand_stop,
    "bipod": build_bipod,
    "rail_section_long": build_rail_section_long,
    "laser_blue": lambda: _make_peq_laser("laser_blue", "gunmetal", "optic_front"),
    "laser_cyan": lambda: _make_peq_laser("laser_cyan", "gunmetal", "optic_front"),
    "laser_green": lambda: _make_peq_laser("laser_green", "od_green", "amber"),
    "laser_ir": lambda: _make_peq_laser("laser_ir", "phosphate", "cavity"),
    "laser_purple": lambda: _make_peq_laser("laser_purple", "blued_steel", "laser_lens"),
    "laser_yellow": lambda: _make_peq_laser("laser_yellow", "polymer_fde", "amber"),
    "weapon_light_ir": build_weapon_light_ir,
    "pistol_light": build_pistol_light,
    "pistol_combo": build_pistol_combo,
    "pistol_laser": lambda: _make_pistol_laser("pistol_laser", "phosphate", "laser_lens"),
    "pistol_laser_blue": lambda: _make_pistol_laser("pistol_laser_blue", "gunmetal", "optic_front"),
    "pistol_laser_cyan": lambda: _make_pistol_laser("pistol_laser_cyan", "gunmetal", "optic_front"),
    "pistol_laser_green": lambda: _make_pistol_laser("pistol_laser_green", "od_green", "amber"),
    "pistol_laser_ir": lambda: _make_pistol_laser("pistol_laser_ir", "phosphate", "cavity"),
    "pistol_laser_purple": lambda: _make_pistol_laser("pistol_laser_purple", "blued_steel", "laser_lens"),
    "pistol_laser_yellow": lambda: _make_pistol_laser("pistol_laser_yellow", "polymer_fde", "amber"),
}

WEAPONS = []
