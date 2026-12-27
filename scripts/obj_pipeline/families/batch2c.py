"""Batch 2C — Shotguns & LMGs / HMGs (34 parts):
g12 (13), sg8 (5), iw60 (9), mg51 (5), hmg12 (2).

Authentic silhouettes: 12ga pump with wood/poly furniture & red-brass side saddle,
box/drum-fed SG-8, belt-fed IW-60/MG-51/HMG-12 with brass belt links & heavy ammo boxes.
"""
from __future__ import annotations

from ..mesh import MeshPart


# =============================================================================
# GARRISON G-12 (12ga pump-action shotgun — Hero Quality Pass)
# =============================================================================

def _add_hollow_trigger_guard_x(p: MeshPart, z_front: float, z_rear: float, y_top: float, y_bot: float,
                                xh: float, thick: float = 0.28, mat: str = "phosphate") -> None:
    """Build a crisp open hollow trigger guard from convex segments (guaranteed outward normals)."""
    z_f_bot = z_front + 0.55
    z_r_bot = z_rear - 0.55
    # Front downward strut
    p.add_prism_x([
        (z_front, y_top), (z_f_bot, y_bot),
        (z_f_bot + thick * 0.85, y_bot), (z_front + thick, y_top),
    ], -xh, xh, mat)
    # Bottom horizontal strap
    p.add_box(-xh, y_bot, z_f_bot, xh, y_bot + thick, z_r_bot, mat)
    # Rear upward strut
    p.add_prism_x([
        (z_r_bot, y_bot), (z_rear, y_top),
        (z_rear - thick, y_top), (z_r_bot - thick * 0.85, y_bot),
    ], -xh, xh, mat)


def _add_curved_trigger_x(p: MeshPart, z_base: float, y_top: float, y_bot: float,
                          xh: float = 0.14, mat: str = "steel") -> None:
    """Curved machined trigger shoe seated inside an open trigger guard."""
    ym = (y_top + y_bot) * 0.5
    p.add_prism_x([
        (z_base - 0.16, y_top), (z_base + 0.16, y_top),
        (z_base + 0.08, ym), (z_base - 0.20, ym),
    ], -xh, xh, mat)
    p.add_prism_x([
        (z_base - 0.20, ym), (z_base + 0.08, ym),
        (z_base + 0.28, y_bot), (z_base - 0.02, y_bot),
    ], -xh, xh, mat)


def build_g12_receiver() -> MeshPart:
    p = MeshPart("g12_receiver")
    # Sleek chamfered blued-steel receiver body (X: ±1.22, Y: -2.08..1.46, Z: -6.50..6.02)
    p.add_beveled_box_z(-1.22, -2.08, -6.50, 1.22, 1.46, 6.02, 0.36, "blued_steel")
    # Raised rounded top sighting deck / low-profile sight plane
    p.add_beveled_box_z(-0.78, 1.40, -6.48, 0.78, 1.56, 5.80, 0.16, "phosphate")
    # Shallow sighting groove shoulders along top deck (clean Panel 04 sight line)
    p.add_box(-0.62, 1.53, -6.30, -0.26, 1.63, 5.60, "blued_steel")
    p.add_box(0.26, 1.53, -6.30, 0.62, 1.63, 5.60, "blued_steel")
    # Low-profile rear ghost-ring / notch sight ears at rear of top deck
    p.add_box(-0.56, 1.58, 4.95, -0.20, 1.82, 5.45, "phosphate")
    p.add_box(0.20, 1.58, 4.95, 0.56, 1.82, 5.45, "phosphate")
    # Machined barrel collar shoulder ring on front face
    p.add_oct_cyl_z(0.0, 0.0, -6.68, -6.28, 0.98, 1.04, "phosphate", segs=16, cap0=True, cap1=False)
    # Recessed right-side ejection port (+X) with gleaming brushed-steel bolt body
    p.add_box(1.16, -0.52, -4.10, 1.25, 0.78, 0.60, "cavity", skip=("nx",))
    # Port chamfer frame lip (top/bottom/front/rear)
    p.add_box(1.20, 0.76, -4.18, 1.29, 0.90, 0.68, "gunmetal")
    p.add_box(1.20, -0.64, -4.18, 1.29, -0.50, 0.68, "gunmetal")
    p.add_box(1.20, -0.52, -4.22, 1.29, 0.78, -4.08, "gunmetal")
    p.add_box(1.20, -0.52, 0.58, 1.29, 0.78, 0.72, "gunmetal")
    # Gleaming machined steel bolt carrier + extractor notch
    p.add_beveled_box_z(1.19, -0.42, -3.92, 1.31, 0.68, 0.05, 0.06, "steel")
    p.add_box(1.29, -0.02, -3.65, 1.35, 0.24, -1.85, "gunmetal")  # extractor cut
    # Trigger plate assembly (sleek lower housing)
    p.add_beveled_box_z(-0.76, -2.30, -0.85, 0.76, -2.02, 3.65, 0.14, "phosphate")
    # Open hollow trigger guard loop
    _add_hollow_trigger_guard_x(p, z_front=-0.55, z_rear=3.20, y_top=-2.12, y_bot=-4.02, xh=0.30, thick=0.28, mat="phosphate")
    # Curved trigger shoe
    _add_curved_trigger_x(p, z_base=1.65, y_top=-2.20, y_bot=-3.42, xh=0.13, mat="steel")
    # Cross-bolt safety button (rear of trigger guard) with amber/red indicator ring
    p.add_oct_cyl_y(0.0, 2.95, -2.72, -2.62, 0.18, 0.18, "phosphate", segs=10)
    p.add_box(-0.42, -2.86, 2.74, 0.42, -2.54, 3.06, "steel")
    p.add_box(0.38, -2.84, 2.76, 0.45, -2.56, 3.04, "laser_lens")
    # Action release tab (front-left of trigger guard)
    p.add_beveled_box_z(-0.56, -2.88, -0.92, -0.24, -2.32, -0.45, 0.06, "steel")
    # Bottom loading port recess + steel shell lifter ramp
    p.add_box(-0.84, -2.14, -5.15, 0.84, -1.96, -1.05, "cavity", skip=("py",))
    p.add_beveled_box_z(-0.62, -2.10, -4.65, 0.62, -1.98, -1.45, 0.06, "steel")
    # Receiver takedown pins (machined steel heads on both sides)
    for z_pin in (-0.30, 3.15):
        p.add_oct_cyl_z(0.0, -1.35, z_pin - 0.16, z_pin + 0.16, 0.22, 0.22, "steel", segs=8, cap0=True, cap1=True)
        # Side pin bosses
        p.add_box(-1.29, -1.55, z_pin - 0.20, -1.19, -1.15, z_pin + 0.20, "steel")
        p.add_box(1.19, -1.55, z_pin - 0.20, 1.29, -1.15, z_pin + 0.20, "steel")
    # Rear tang slope mating cleanly into stock socket
    p.add_prism_x([
        (5.40, 1.38), (6.12, 1.02), (6.12, -1.65), (5.40, -1.92),
    ], -0.88, 0.88, "blued_steel")
    return p


def build_g12_barrel_long() -> MeshPart:
    """Long 28-inch field barrel: 16-sided steel, ventilated rib w/ open posts, amber/brass bead."""
    p = MeshPart("g12_barrel_long")
    # Heavy chamber section -> tapered field barrel (16-sided circular)
    p.add_oct_cyl_z(0.0, 0.0, -3.60, 0.10, 0.80, 0.84, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -18.50, -3.60, 0.70, 0.78, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -34.95, -18.50, 0.64, 0.70, "blued_steel", segs=16, cap0=False, cap1=False)
    # Smooth beveled muzzle crown with dark recessed bore
    p.add_oct_cyl_z(0.0, 0.0, -35.25, -34.95, 0.60, 0.66, "blued_steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -35.02, -34.40, 0.69, 0.69, "phosphate", segs=16, cap0=False, cap1=True)
    # Ventilated top rib with real cut-through posts (clean daylight gaps)
    p.add_beveled_box_z(-0.30, 1.12, -34.85, 0.30, 1.38, -0.50, 0.06, "phosphate")
    for z in (-33.0, -29.8, -26.6, -23.4, -20.2, -17.0, -13.8, -10.6, -7.4, -4.2, -1.4):
        p.add_box(-0.22, 0.60, z, 0.22, 1.15, z + 0.68, "blued_steel")
    # Crisp amber fiber-optic / brass front bead sight on pedestal
    p.add_box(-0.16, 1.36, -34.72, 0.16, 1.56, -34.25, "phosphate")
    p.add_oct_cyl_y(0.0, -34.48, 1.54, 1.78, 0.16, 0.16, "amber", segs=10, cap0=False, cap1=True)
    # Barrel hanger ring down around magazine tube
    p.add_beveled_box_z(-0.62, -1.96, -15.85, 0.62, -0.58, -14.55, 0.14, "blued_steel")
    p.add_oct_cyl_z(0.0, -1.65, -15.85, -14.55, 0.78, 0.78, "phosphate", segs=14, cap0=True, cap1=True)
    return p


def build_g12_barrel_short() -> MeshPart:
    """Compact 18.5-inch tactical/breacher barrel (shared by g12 & sg8): 16-sided steel + fiber bead."""
    p = MeshPart("g12_barrel_short")
    # Stepped chamber collar -> smooth 16-sided cylindrical barrel
    p.add_oct_cyl_z(0.0, 0.0, -3.40, 0.10, 0.80, 0.84, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -24.75, -3.40, 0.70, 0.77, "blued_steel", segs=16, cap0=False, cap1=False)
    # Smooth muzzle crown ring & recessed dark bore
    p.add_oct_cyl_z(0.0, 0.0, -25.09, -24.75, 0.64, 0.72, "blued_steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -24.82, -24.15, 0.76, 0.76, "phosphate", segs=16, cap0=False, cap1=True)
    # Sleek ramped front sight pedestal + bright amber fiber-optic bead
    p.add_prism_x([
        (-24.65, 0.65), (-23.15, 0.65), (-23.95, 1.38), (-24.55, 1.38),
    ], -0.22, 0.22, "phosphate")
    p.add_oct_cyl_z(0.0, 1.50, -24.55, -24.02, 0.15, 0.15, "amber", segs=10, cap0=True, cap1=True)
    # Subtle rear barrel hanger lug / clamp collar (sits neatly ahead of sg8 handguard too)
    p.add_beveled_box_z(-0.58, -1.78, -15.80, 0.58, -0.58, -14.62, 0.14, "blued_steel")
    p.add_oct_cyl_z(0.0, -1.65, -15.80, -14.62, 0.74, 0.74, "phosphate", segs=14, cap0=True, cap1=True)
    return p


def build_g12_tube_standard() -> MeshPart:
    """14-sided circular magazine tube with knurled end cap & sling swivel stud."""
    p = MeshPart("g12_tube_standard")
    p.add_oct_cyl_z(0.0, 0.0, -17.25, 0.10, 0.58, 0.58, "blued_steel", segs=14, cap0=False, cap1=False)
    # Knurled magazine end cap (3 stepped grip rings)
    p.add_oct_cyl_z(0.0, 0.0, -18.08, -17.25, 0.70, 0.72, "phosphate", segs=14, cap0=True, cap1=True)
    for z_ring in (-17.92, -17.64, -17.36):
        p.add_oct_cyl_z(0.0, 0.0, z_ring - 0.08, z_ring + 0.08, 0.76, 0.76, "gunmetal", segs=14, cap0=True, cap1=True)
    # Sling swivel stud on end cap face
    p.add_oct_cyl_z(0.0, 0.0, -18.38, -18.05, 0.14, 0.16, "steel", segs=8, cap0=True, cap1=False)
    return p


def build_g12_tube_extended() -> MeshPart:
    """Extended 14-sided circular magazine tube with knurled cap & twin-ring barrel clamp."""
    p = MeshPart("g12_tube_extended")
    p.add_oct_cyl_z(0.0, 0.0, -23.75, 0.10, 0.58, 0.58, "blued_steel", segs=14, cap0=False, cap1=False)
    # Coupling collar at standard tube length
    p.add_oct_cyl_z(0.0, 0.0, -17.60, -16.85, 0.70, 0.70, "phosphate", segs=14, cap0=True, cap1=True)
    # Knurled end cap + sling stud
    p.add_oct_cyl_z(0.0, 0.0, -24.58, -23.75, 0.70, 0.72, "phosphate", segs=14, cap0=True, cap1=True)
    for z_ring in (-24.42, -24.14, -23.86):
        p.add_oct_cyl_z(0.0, 0.0, z_ring - 0.08, z_ring + 0.08, 0.76, 0.76, "gunmetal", segs=14, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, 0.0, -24.88, -24.55, 0.14, 0.16, "steel", segs=8, cap0=True, cap1=False)
    # Tactical barrel-to-tube clamp with steel hex cross-bolt
    p.add_beveled_box_z(-0.92, -0.68, -21.85, 0.92, 2.38, -20.65, 0.24, "phosphate")
    p.add_box(-1.02, 0.65, -21.48, 1.02, 1.02, -21.02, "steel")  # cross-bolt
    return p


def build_g12_pump_wood() -> MeshPart:
    """Contoured classic walnut corncob pump grip with recessed rings & steel action bars."""
    p = MeshPart("g12_pump_wood")
    # Sleek rounded/chamfered walnut body (X: ±1.28, Y: -0.92..0.82)
    p.add_beveled_box_z(-1.26, -0.92, -8.85, 1.26, 0.80, 0.15, 0.44, "wood")
    # Flared front & rear handstop caps
    p.add_beveled_box_z(-1.36, -0.98, -9.28, 1.36, 0.86, -8.78, 0.44, "wood")
    p.add_beveled_box_z(-1.34, -0.96, 0.08, 1.34, 0.84, 0.56, 0.42, "wood")
    # Forend steel nut cap at front
    p.add_oct_cyl_z(0.0, 0.0, -9.52, -9.22, 0.82, 0.86, "phosphate", segs=14, cap0=True, cap1=False)
    # Crisp circumferential grip grooves
    for z in (-8.2, -7.1, -6.0, -4.9, -3.8, -2.7, -1.6, -0.5):
        p.add_beveled_box_z(-1.32, -0.96, z, 1.32, 0.42, z + 0.34, 0.26, "cavity")
    # Twin gleaming machined steel action bars sliding into receiver
    p.add_box(-0.98, 0.24, 0.48, -0.78, 0.58, 2.05, "steel")
    p.add_box(0.78, 0.24, 0.48, 0.98, 0.58, 2.05, "steel")
    return p


def build_g12_pump_poly() -> MeshPart:
    """Contoured ribbed polymer tactical pump grip with handstops & twin steel action bars."""
    p = MeshPart("g12_pump_poly")
    # Sleek ergonomic polymer body (X: ±1.28, Y: -0.94..0.82)
    p.add_beveled_box_z(-1.26, -0.94, -8.85, 1.26, 0.80, 0.15, 0.40, "phosphate")
    # Flared front & rear handstops
    p.add_beveled_box_z(-1.38, -1.04, -9.32, 1.38, 0.88, -8.78, 0.40, "phosphate")
    p.add_beveled_box_z(-1.36, -1.02, 0.08, 1.36, 0.86, 0.56, 0.38, "phosphate")
    # 8 raised ribbed rubber grip bands wrapping sides & bottom
    for z in (-8.2, -7.1, -6.0, -4.9, -3.8, -2.7, -1.6, -0.5):
        p.add_beveled_box_z(-1.32, -1.00, z, 1.32, 0.44, z + 0.42, 0.24, "rubber")
    # Twin gleaming machined steel action bars sliding into receiver
    p.add_box(-0.98, 0.24, 0.48, -0.78, 0.58, 2.05, "steel")
    p.add_box(0.78, 0.24, 0.48, 0.98, 0.58, 2.05, "steel")
    return p


def build_g12_pump_rail() -> MeshPart:
    """Tactical ribbed polymer pump with slotted bottom & side Picatinny rails."""
    p = build_g12_pump_poly()
    p.name = "g12_pump_rail"
    # Slotted bottom Picatinny rail (7 real teeth)
    p.add_beveled_box_z(-0.88, -1.32, -8.65, 0.88, -0.92, -0.35, 0.10, "gunmetal")
    for z in (-8.3, -7.1, -5.9, -4.7, -3.5, -2.3, -1.1):
        p.add_box(-0.94, -1.52, z, 0.94, -1.28, z + 0.62, "phosphate")
    # Short right & left side rail panels
    p.add_box(1.24, -0.45, -7.8, 1.48, 0.18, -3.8, "gunmetal")
    p.add_box(-1.48, -0.45, -7.8, -1.24, 0.18, -3.8, "gunmetal")
    return p


def _build_g12_stock(name: str, body_mat: str, stud_mat: str) -> MeshPart:
    p = MeshPart(name)
    # Sleek contoured pistol-grip wrist neck tapering out of receiver tang
    p.add_prism_x([
        (-0.18, -1.25), (1.30, -1.65), (3.40, -2.35),
        (3.40, 0.72), (1.30, 0.88), (-0.18, 0.92),
    ], -0.94, 0.94, body_mat)
    # Graceful angled comb & buttstock widening subtly toward recoil pad
    p.add_prism_x([
        (3.25, -2.30), (8.20, -3.55), (14.32, -5.25),
        (14.32, 0.58), (8.20, 0.70), (3.25, 0.72),
    ], -1.08, 1.08, body_mat)
    # Subtle side cheek swell
    p.add_beveled_box_z(-1.14, -1.85, 6.40, 1.14, 0.42, 12.60, 0.28, body_mat)
    # Dark spacer trim line + textured rubber recoil pad
    p.add_beveled_box_z(-1.10, -5.32, 14.28, 1.10, 0.64, 14.48, 0.16, "cavity")
    p.add_beveled_box_z(-1.14, -5.42, 14.46, 1.14, 0.70, 15.14, 0.26, "rubber")
    # Horizontal recoil pad traction ribs
    for y in (-4.8, -3.8, -2.8, -1.8, -0.8, 0.1):
        p.add_box(-1.02, y, 15.08, 1.02, y + 0.26, 15.22, "phosphate")
    # Bottom sling swivel stud near toe
    p.add_oct_cyl_y(0.0, 12.20, -5.35, -4.65, 0.16, 0.16, stud_mat, segs=8, cap0=True, cap1=False)
    return p


def build_g12_stock_wood() -> MeshPart:
    return _build_g12_stock("g12_stock_wood", "wood", "brass")


def build_g12_stock_poly() -> MeshPart:
    return _build_g12_stock("g12_stock_poly", "phosphate", "steel")


def build_g12_stock_adapter() -> MeshPart:
    """Sleek AR-buffer-tube adapter block with castle nut & steel sling loop."""
    p = MeshPart("g12_stock_adapter")
    p.add_beveled_box_z(-1.16, -2.02, -0.08, 1.16, 1.24, 3.20, 0.26, "phosphate")
    p.add_oct_cyl_z(0.0, 0.70, 3.15, 3.72, 0.92, 0.92, "gunmetal", segs=12, cap0=False, cap1=True)
    # Recessed steel sling loop
    p.add_box(-1.26, -0.85, 2.05, -1.12, -0.25, 2.75, "steel")
    p.add_box(1.12, -0.85, 2.05, 1.26, -0.25, 2.75, "steel")
    return p


def build_g12_top_rail() -> MeshPart:
    """Low-profile full-length Picatinny rail with 9 crisp recoil slots & mounting screws."""
    p = MeshPart("g12_top_rail")
    p.add_beveled_box_z(-0.98, -0.06, -6.08, 0.98, 0.30, 5.08, 0.10, "phosphate")
    for z in (-5.75, -4.50, -3.25, -2.00, -0.75, 0.50, 1.75, 3.00, 4.25):
        p.add_beveled_box_z(-1.08, 0.26, z, 1.08, 0.58, z + 0.68, 0.08, "gunmetal")
    # 4 machined steel mounting screws
    for z in (-4.8, -1.6, 1.6, 4.0):
        p.add_oct_cyl_y(0.0, z, 0.56, 0.64, 0.16, 0.16, "steel", segs=8)
    return p


def build_g12_shell_carrier() -> MeshPart:
    """6-shell tactical side saddle with 12-sided crimson/brass shells & primer pockets."""
    p = MeshPart("g12_shell_carrier")
    # Contoured aluminum backing plate & elastic retaining loops
    p.add_beveled_box_z(-0.24, -1.24, -3.30, 0.12, 0.86, 3.30, 0.10, "phosphate")
    for z in (-2.65, -1.59, -0.53, 0.53, 1.59, 2.65):
        # Elastic loop strap wrapping cleanly around each shell
        p.add_beveled_box_z(-0.92, -0.45, z - 0.38, -0.18, 0.32, z + 0.38, 0.04, "rubber")
        # 12-sided crimson hull
        p.add_oct_cyl_y(-0.56, z, -1.18, 0.88, 0.32, 0.32, "laser_lens", segs=12, cap0=True, cap1=False)
        # 12-sided brass head & flared rim
        p.add_oct_cyl_y(-0.56, z, 0.88, 1.44, 0.33, 0.33, "brass", segs=12, cap0=False, cap1=True)
        p.add_oct_cyl_y(-0.56, z, 1.42, 1.54, 0.36, 0.36, "brass", segs=12, cap0=True, cap1=True)
        # Dark recessed primer pocket on base
        p.add_oct_cyl_y(-0.56, z, 1.52, 1.57, 0.11, 0.11, "steel", segs=8, cap0=False, cap1=True)
    return p


# =============================================================================
# VOLGA SG-8 (12ga box/drum-fed tactical AK/Saiga shotgun — Hero Quality Pass)
# =============================================================================

def build_sg8_receiver() -> MeshPart:
    p = MeshPart("sg8_receiver")
    # Sleek stamped-steel lower receiver (X: ±1.24, Y: -2.42..0.95, Z: -6.50..6.02)
    p.add_beveled_box_z(-1.24, -2.42, -6.50, 1.24, 0.95, 6.02, 0.24, "phosphate")
    # Ribbed AK/Saiga stamped top dust cover
    p.add_beveled_box_z(-1.16, 0.88, -4.60, 1.16, 1.72, 5.88, 0.34, "gunmetal")
    for z_rib in (-2.40, 0.10, 2.60):
        p.add_beveled_box_z(-1.02, 1.66, z_rib, 1.02, 1.84, z_rib + 0.56, 0.10, "phosphate")
    # Low-profile AK rear sight block at front of receiver (clean U-notch sight line)
    p.add_beveled_box_z(-0.92, 0.92, -6.48, 0.92, 1.78, -4.55, 0.18, "phosphate")
    p.add_box(-0.62, 1.72, -5.65, -0.22, 1.98, -4.85, "gunmetal")
    p.add_box(0.22, 1.72, -5.65, 0.62, 1.98, -4.85, "gunmetal")
    # Right-side recessed ejection port + gleaming steel bolt carrier + charging handle
    p.add_box(1.16, -0.05, -4.15, 1.28, 1.08, 0.25, "cavity", skip=("nx",))
    p.add_beveled_box_z(1.20, 0.12, -3.90, 1.33, 0.92, -0.25, 0.06, "steel")
    # Swept AK charging handle knob protruding from right side
    p.add_oct_cyl_x_approx(p, 1.28, 2.25, 0.52, -3.15, 0.18, "steel") if False else None
    p.add_beveled_box_z(1.28, 0.36, -3.38, 2.20, 0.68, -2.92, 0.10, "steel")
    p.add_beveled_box_z(2.02, 0.26, -3.52, 2.34, 0.78, -2.78, 0.10, "phosphate")
    # Iconic AK-style right-side stamped safety selector lever
    p.add_oct_cyl_z(0.0, -0.78, -0.20, 0.20, 0.18, 0.18, "steel", segs=8)
    p.add_prism_x([
        (-2.55, -0.18), (3.15, -0.62), (3.25, -1.08), (-2.45, -0.62),
    ], 1.22, 1.34, "gunmetal")
    p.add_box(1.28, -0.92, -2.55, 1.48, -0.58, -1.95, "phosphate")  # thumb shelf
    # Stamped steel trunnion rivets (front 3 per side, rear 2 per side)
    for z_riv, y_riv in ((-5.85, -0.25), (-5.85, -1.35), (-5.10, -0.80), (4.85, -0.55), (4.85, -1.60)):
        p.add_box(-1.30, y_riv - 0.14, z_riv - 0.14, -1.21, y_riv + 0.14, z_riv + 0.14, "steel")
        p.add_box(1.21, y_riv - 0.14, z_riv - 0.14, 1.30, y_riv + 0.14, z_riv + 0.14, "steel")
    # Flared tactical magazine well
    p.add_beveled_box_z(-1.30, -3.72, -4.65, 1.30, -2.30, -0.35, 0.20, "gunmetal")
    # Magazine release paddle behind magwell
    p.add_beveled_box_z(-0.34, -3.45, -0.40, 0.34, -2.35, -0.02, 0.06, "steel")
    # Open hollow trigger guard loop + curved steel trigger
    _add_hollow_trigger_guard_x(p, z_front=0.05, z_rear=2.95, y_top=-2.40, y_bot=-4.18, xh=0.30, thick=0.28, mat="phosphate")
    _add_curved_trigger_x(p, z_base=1.55, y_top=-2.48, y_bot=-3.62, xh=0.13, mat="steel")
    # Rear buffer-tube adapter collar mating cleanly with iw4_tube
    p.add_oct_cyl_z(0.0, -0.30, 5.75, 6.18, 0.96, 1.04, "gunmetal", segs=12, cap0=False, cap1=True)
    return p


def build_sg8_handguard_poly() -> MeshPart:
    """Sleek contoured AK/Saiga tactical polymer handguard with vented slots & gas block."""
    p = MeshPart("sg8_handguard_poly")
    # Lower contoured handguard body (X: ±1.32, Y: -2.05..0.55)
    p.add_beveled_box_z(-1.32, -2.05, -8.20, 1.32, 0.55, 0.05, 0.34, "phosphate")
    # Upper gas-tube shroud enclosing top line
    p.add_beveled_box_z(-0.96, 0.50, -8.10, 0.96, 1.48, 0.05, 0.28, "gunmetal")
    # Raised gas block collar wrapping cleanly onto g12_barrel_short
    p.add_beveled_box_z(-0.98, -0.65, -9.15, 0.98, 1.42, -8.15, 0.24, "phosphate")
    p.add_oct_cyl_z(0.0, 0.98, -9.35, -8.10, 0.48, 0.48, "gunmetal", segs=12, cap0=True, cap1=False)
    # Front & rear steel retaining ferrules
    p.add_beveled_box_z(-1.36, -2.08, -8.38, 1.36, 0.60, -8.02, 0.32, "gunmetal")
    # 3 elongated ventilation cooling slots per side
    for z in (-7.20, -5.00, -2.80):
        p.add_box(1.26, -1.05, z, 1.36, -0.18, z + 1.40, "cavity", skip=("nx",))
        p.add_box(-1.36, -1.05, z, -1.26, -0.18, z + 1.40, "cavity", skip=("px",))
    # Lower molded grip ribs
    for z in (-7.40, -6.10, -4.80, -3.50, -2.20, -0.90):
        p.add_box(-1.12, -2.14, z, 1.12, -2.02, z + 0.42, "rubber")
    return p


def build_sg8_handguard_rail() -> MeshPart:
    """Tactical AK/Saiga handguard with slotted bottom & side Picatinny rails."""
    p = build_sg8_handguard_poly()
    p.name = "sg8_handguard_rail"
    # Slotted bottom Picatinny rail
    p.add_beveled_box_z(-0.88, -2.38, -7.95, 0.88, -2.02, -0.35, 0.10, "gunmetal")
    for z in (-7.6, -6.4, -5.2, -4.0, -2.8, -1.6):
        p.add_box(-0.94, -2.58, z, 0.94, -2.34, z + 0.62, "phosphate")
    # Left & right side Picatinny rails
    p.add_box(1.28, -0.88, -7.30, 1.54, -0.25, -2.50, "gunmetal")
    p.add_box(-1.54, -0.88, -7.30, -1.28, -0.25, -2.50, "gunmetal")
    return p


def build_sg8_magazine() -> MeshPart:
    """Curved 8-round detachable 12-gauge box magazine with ribs, floorplate & locking lugs."""
    p = MeshPart("sg8_magazine")
    # Subtle forward AK/Saiga magazine curve swept from top feed tower to floorplate
    p.add_beveled_box_z(-1.08, -1.45, -1.68, 1.08, 0.42, 1.68, 0.20, "phosphate")
    p.add_prism_x([
        (-1.68, -1.40), (1.68, -1.40), (1.42, -3.40), (-1.94, -3.40),
    ], -1.06, 1.06, "phosphate")
    p.add_prism_x([
        (-1.94, -3.40), (1.42, -3.40), (1.05, -5.25), (-2.31, -5.25),
    ], -1.06, 1.06, "phosphate")
    # Horizontal reinforcing ribs on left & right sides
    for y_r, z_off in ((-1.95, -0.08), (-2.95, -0.22), (-3.95, -0.40), (-4.75, -0.54)):
        p.add_box(-1.14, y_r - 0.14, -1.65 + z_off, 1.14, y_r + 0.14, 1.50 + z_off, "gunmetal")
    # Flared rubber floorplate angled to match bottom curve
    p.add_prism_x([
        (-2.42, -5.22), (1.16, -5.22), (1.12, -5.72), (-2.46, -5.72),
    ], -1.16, 1.16, "rubber")
    # Steel front/rear locking lugs at top
    p.add_box(-0.55, 0.10, -1.86, 0.55, 0.42, -1.64, "steel")
    p.add_box(-0.48, -0.20, 1.64, 0.48, 0.18, 1.88, "steel")
    # Top crimson/brass 12ga shell peeking inside feed lips
    p.add_oct_cyl_z(0.0, 0.30, -1.45, 0.65, 0.30, 0.30, "laser_lens", segs=10, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.30, 0.65, 1.15, 0.31, 0.31, "brass", segs=10, cap0=False, cap1=True)
    return p


def build_sg8_drum() -> MeshPart:
    """Iconic 20-round circular 16-sided ribbed drum magazine with steel winding wheel."""
    p = MeshPart("sg8_drum")
    # Tapered feed tower into sg8_receiver magwell
    p.add_beveled_box_z(-1.04, -1.85, -1.64, 1.04, 1.85, 1.64, 0.20, "phosphate")
    # Main 16-sided circular drum body
    p.add_oct_cyl_z(0.0, -3.50, -1.96, 1.96, 2.72, 2.72, "phosphate", segs=16, cap0=True, cap1=True)
    # Chamfered front & rear rim rings
    p.add_oct_cyl_z(0.0, -3.50, -2.10, -1.82, 2.86, 2.86, "gunmetal", segs=16, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, -3.50, 1.82, 2.10, 2.86, 2.86, "gunmetal", segs=16, cap0=True, cap1=True)
    # Radial stiffening ribs on front & rear drum faces (4 cross ribs)
    p.add_box(-2.45, -3.68, -2.16, 2.45, -3.32, 2.16, "phosphate")
    p.add_box(-0.18, -5.95, -2.16, 0.18, -1.05, 2.16, "phosphate")
    # Bright machined steel central winding wheel/hub + pivot bolt
    p.add_oct_cyl_z(0.0, -3.50, -2.24, -2.06, 1.48, 1.48, "steel", segs=14, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -3.50, 2.06, 2.24, 1.48, 1.48, "steel", segs=14, cap0=False, cap1=True)
    p.add_oct_cyl_z(0.0, -3.50, -2.32, -2.20, 0.42, 0.42, "gunmetal", segs=10, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -3.50, 2.20, 2.32, 0.42, 0.42, "gunmetal", segs=10, cap0=False, cap1=True)
    # Knurled winding lever tab on front face
    p.add_beveled_box_z(-0.22, -4.65, -2.34, 0.22, -3.50, -2.14, 0.06, "gunmetal")
    return p


# =============================================================================
# IRONWORKS IW-60 (5.56x45mm SAW / LMG — Hero Quality Pass)
# =============================================================================

def _add_slotted_pic_rail_lmg(p: MeshPart, x_hw: float, y_base: float, y_top: float,
                              z0: float, z1: float, n_teeth: int,
                              base_mat: str = "phosphate", tooth_mat: str = "gunmetal") -> None:
    """Slotted Picatinny rail with real machined recoil teeth."""
    p.add_beveled_box_z(-x_hw, y_base, z0, x_hw, y_base + (y_top - y_base) * 0.48, z1, 0.08, base_mat)
    span = z1 - z0 - 0.30
    step = span / max(n_teeth, 1)
    tw = step * 0.56
    for i in range(n_teeth):
        tz = z0 + 0.15 + i * step
        p.add_box(-x_hw - 0.05, y_base + (y_top - y_base) * 0.44, tz,
                  x_hw + 0.05, y_top, tz + tw, tooth_mat)


def _add_brass_ammo_belt(p: MeshPart, x_base: float, y_bot: float, y_top: float,
                         z_center: float, n_rounds: int = 6,
                         round_r: float = 0.19, round_len: float = 2.05,
                         x_curve: float = 0.42) -> None:
    """Draped curved linked brass cartridge ammo belt with pointed bullets & steel links."""
    import math
    z0 = z_center + round_len * 0.5
    z1 = z_center - round_len * 0.32
    z_tip = z_center - round_len * 0.62
    for i in range(n_rounds):
        t = i / max(n_rounds - 1, 1)
        yy = y_bot + (y_top - y_bot) * t
        # Smooth outward bow mid-drape curving inward toward feed tray
        xx = x_base - math.sin(t * math.pi) * x_curve + t * 0.28
        # Brass cartridge case (10-sided)
        p.add_oct_cyl_z(xx, yy, z1, z0, round_r, round_r, "brass", segs=10, cap0=False, cap1=True)
        # Pointed copper/amber spitzer bullet tip
        p.add_oct_cyl_z(xx, yy, z_tip, z1, round_r * 0.24, round_r * 0.88, "amber", segs=10, cap0=True, cap1=False)
        # Dark steel disintegrating belt link clamping center of cartridge
        p.add_beveled_box_z(xx - round_r * 1.18, yy - round_r * 1.05, z_center - 0.30,
                            xx + round_r * 1.18, yy + round_r * 1.05, z_center + 0.30, 0.05, "gunmetal")


def build_iw60_receiver() -> MeshPart:
    """IRONWORKS IW-60 (5.56x45mm SAW) heavy stamped-steel belt-fed receiver."""
    p = MeshPart("iw60_receiver")
    # Sleek chamfered heavy stamped receiver body
    p.add_beveled_box_z(-1.74, -2.72, -8.55, 1.74, 1.32, 9.68, 0.32, "gunmetal")
    # Stamped side stiffening ribs & rivet rows (left & right)
    for z_rib in (-6.8, -1.8, 4.4):
        p.add_box(-1.82, -2.35, z_rib, -1.68, 0.95, z_rib + 0.42, "phosphate")
        p.add_box(1.68, -2.35, z_rib, 1.82, 0.95, z_rib + 0.42, "phosphate")
    for z_riv, y_riv in ((-7.8, 0.45), (-7.8, -0.85), (-7.8, -1.95), (7.6, 0.45), (7.6, -0.85), (7.6, -1.95)):
        p.add_box(-1.82, y_riv - 0.14, z_riv - 0.14, -1.70, y_riv + 0.14, z_riv + 0.14, "steel")
        p.add_box(1.70, y_riv - 0.14, z_riv - 0.14, 1.82, y_riv + 0.14, z_riv + 0.14, "steel")
    # Right-side recessed ejection port with chamfered frame & hinged dust cover
    p.add_box(1.66, -0.78, -5.25, 1.84, 0.65, -0.35, "cavity", skip=("nx",))
    p.add_box(1.72, 0.62, -5.32, 1.88, 0.78, -0.28, "phosphate")
    p.add_box(1.72, -0.92, -5.32, 1.88, -0.76, -0.28, "phosphate")
    p.add_beveled_box_z(1.76, -1.68, -5.18, 1.90, -0.88, -0.42, 0.05, "phosphate")  # dropped dust cover
    # Exposed steel bolt carrier inside ejection port
    p.add_beveled_box_z(1.58, -0.62, -4.95, 1.78, 0.48, -1.25, 0.06, "steel")
    # Left-side open feed tray channel + machined steel feed tray pawls
    p.add_box(-1.84, 0.05, -5.45, -1.62, 1.12, -1.65, "cavity", skip=("px",))
    for z_pawl in (-4.8, -3.55, -2.3):
        p.add_box(-1.88, 0.85, z_pawl - 0.18, -1.58, 1.18, z_pawl + 0.18, "steel")
    # Linked 5.56 brass cartridges seated horizontally in feed tray
    for i in range(4):
        zz = -4.9 + i * 0.88
        p.add_oct_cyl_z(-1.76, 0.52, zz - 0.20, zz + 0.20, 0.20, 0.20, "brass", segs=8, cap0=True, cap1=True)
    # Right-side swept reciprocating charging handle + knurled knob
    p.add_box(1.72, -0.32, 2.35, 2.68, 0.34, 2.95, "steel")
    p.add_oct_cyl_z(2.68, 0.02, 2.15, 3.25, 0.36, 0.36, "phosphate", segs=12, cap0=True, cap1=True)
    # Cross-bolt safety button with amber/red indicator
    p.add_box(-1.84, -2.42, 4.95, 1.84, -1.96, 5.42, "steel")
    p.add_box(1.78, -2.36, 5.02, 1.88, -2.02, 5.36, "laser_lens")
    # Heavy rear buffer backplate & collar meeting iw4_tube
    p.add_beveled_box_z(-1.78, -2.55, 8.92, 1.78, 1.42, 9.72, 0.26, "phosphate")
    p.add_oct_cyl_z(0.0, 0.0, 9.52, 9.86, 1.04, 1.04, "steel", segs=12, cap0=False, cap1=True)
    # Lower trigger housing + TRUE OPEN hollow trigger guard + curved steel trigger
    p.add_beveled_box_z(-0.88, -2.92, 0.85, 0.88, -2.62, 6.25, 0.14, "phosphate")
    _add_hollow_trigger_guard_x(p, z_front=1.55, z_rear=5.65, y_top=-2.65, y_bot=-4.42, xh=0.38, thick=0.30, mat="phosphate")
    _add_curved_trigger_x(p, z_base=3.45, y_top=-2.75, y_bot=-3.92, xh=0.16, mat="steel")
    return p


def build_iw60_cover() -> MeshPart:
    """Hinged stamped-steel SAW top feed cover with hinge knuckle, dual latches & rear drum sight."""
    p = MeshPart("iw60_cover")
    # Main contoured hinged feed cover
    p.add_beveled_box_z(-1.58, -0.05, -12.88, 1.58, 1.24, 0.30, 0.30, "phosphate")
    # Stamped cover stiffening ribs
    for z_r in (-10.8, -7.8, -4.8):
        p.add_box(-1.38, 1.18, z_r, 1.38, 1.34, z_r + 0.56, "gunmetal")
    # Front hinge knuckle & gleaming steel pivot pin
    p.add_beveled_box_z(-1.12, -0.18, -13.35, 1.12, 0.92, -12.65, 0.16, "gunmetal")
    p.add_oct_cyl_y(0.0, -13.05, -0.22, 0.96, 0.24, 0.24, "steel", segs=10) if False else None
    p.add_box(-1.26, 0.22, -13.22, 1.26, 0.58, -12.86, "steel")
    # Rear dual spring-loaded cover latch tabs
    p.add_beveled_box_z(-1.66, 0.24, -0.45, -1.28, 0.92, 0.42, 0.08, "steel")
    p.add_beveled_box_z(1.28, 0.24, -0.45, 1.66, 0.92, 0.42, 0.08, "steel")
    # Adjustable rear aperture sight with protective ears
    p.add_beveled_box_z(-0.86, 1.20, -2.55, 0.86, 1.78, -0.25, 0.14, "gunmetal")
    p.add_box(-0.78, 1.72, -1.95, -0.34, 2.38, -0.75, "phosphate")
    p.add_box(0.34, 1.72, -1.95, 0.78, 2.38, -0.75, "phosphate")
    p.add_box(-0.34, 1.88, -1.65, 0.34, 2.18, -1.15, "steel")
    return p


def build_iw60_cover_rail() -> MeshPart:
    """Hinged SAW top feed cover with full-length slotted Picatinny rail."""
    p = MeshPart("iw60_cover_rail")
    p.add_beveled_box_z(-1.58, -0.05, -12.88, 1.58, 1.16, 0.30, 0.28, "gunmetal")
    p.add_box(-1.26, 0.22, -13.22, 1.26, 0.58, -12.86, "steel")
    p.add_beveled_box_z(-1.66, 0.24, -0.45, -1.28, 0.92, 0.42, 0.08, "steel")
    p.add_beveled_box_z(1.28, 0.24, -0.45, 1.66, 0.92, 0.42, 0.08, "steel")
    _add_slotted_pic_rail_lmg(p, x_hw=1.06, y_base=1.10, y_top=1.62, z0=-12.50, z1=-0.20, n_teeth=10,
                              base_mat="phosphate", tooth_mat="gunmetal")
    return p


def _build_iw60_barrel(name: str, length: float, gas_len: float, sight_z: float, handle_z: float) -> MeshPart:
    """16-sided heavy fluted SAW barrel with quick-change collar, gas regulator, sight tower & carry handle."""
    import math
    p = MeshPart(name)
    # Quick-change barrel collar & locking latch lever at rear
    p.add_oct_cyl_z(0.0, 0.0, -2.40, 0.20, 1.12, 1.12, "gunmetal", segs=16, cap0=True, cap1=False)
    p.add_box(-1.38, -0.18, -1.75, -1.04, 0.24, -0.45, "steel")  # QCB release latch
    # Smooth 16-sided heavy barrel tube
    p.add_oct_cyl_z(0.0, 0.0, -length + 0.78, -2.35, 0.86, 0.94, "phosphate", segs=16, cap0=False, cap1=False)
    # 6 longitudinal cooling flutes ahead of gas block
    for i in range(6):
        ang = math.radians(i * 60.0 + 30.0)
        fx, fy = math.cos(ang) * 0.88, math.sin(ang) * 0.88
        p.add_box(fx - 0.10, fy - 0.10, -length + 1.8, fx + 0.10, fy + 0.10, sight_z + 1.4, "cavity")
    # Threaded muzzle collar & steel crown with dark bore
    p.add_oct_cyl_z(0.0, 0.0, -length, -length + 0.82, 0.94, 0.94, "steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    # Heavy 12-sided gas regulator cylinder underneath + numbered adjuster knob
    p.add_oct_cyl_z(0.0, -1.35, -gas_len, -1.0, 0.54, 0.54, "blued_steel", segs=12, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -1.35, -gas_len - 0.55, -gas_len, 0.62, 0.62, "steel", segs=12, cap0=True, cap1=True)
    # Open-ear triangular front sight tower + bright amber fiber-optic post
    p.add_beveled_box_z(-0.74, -1.65, sight_z - 0.85, 0.74, 0.92, sight_z + 0.95, 0.16, "phosphate")
    p.add_prism_x([
        (sight_z - 0.75, 0.78), (sight_z + 0.85, 0.78),
        (sight_z + 0.52, 2.75), (sight_z - 0.48, 2.75),
    ], -0.64, -0.34, "phosphate")
    p.add_prism_x([
        (sight_z - 0.75, 0.78), (sight_z + 0.85, 0.78),
        (sight_z + 0.52, 2.75), (sight_z - 0.48, 2.75),
    ], 0.34, 0.64, "phosphate")
    p.add_box(-0.14, 1.05, sight_z - 0.14, 0.14, 2.38, sight_z + 0.14, "amber")
    # Angled folding carry handle with steel yoke & ribbed polymer grip sleeve
    p.add_box(-0.24, 0.95, handle_z - 0.38, 0.24, 2.52, handle_z + 0.38, "steel")
    p.add_oct_cyl_z(0.0, 2.48, handle_z + 0.15, handle_z + 4.35, 0.48, 0.48, "polymer_fde", segs=12, cap0=True, cap1=True)
    for z_g in (handle_z + 0.85, handle_z + 1.85, handle_z + 2.85, handle_z + 3.85):
        p.add_oct_cyl_z(0.0, 2.48, z_g - 0.12, z_g + 0.12, 0.53, 0.53, "gunmetal", segs=12, cap0=True, cap1=True)
    return p


def build_iw60_barrel_long() -> MeshPart:
    return _build_iw60_barrel("iw60_barrel_long", length=24.38, gas_len=15.6, sight_z=-15.35, handle_z=-6.2)


def build_iw60_barrel_short() -> MeshPart:
    return _build_iw60_barrel("iw60_barrel_short", length=18.96, gas_len=13.2, sight_z=-12.95, handle_z=-5.6)


def build_iw60_handguard_poly() -> MeshPart:
    """Contoured ventilated SAW barrel shroud / heatshield with steel bands & bipod lug."""
    p = MeshPart("iw60_handguard_poly")
    p.add_beveled_box_z(-1.72, -3.02, -11.45, 1.72, 0.72, 0.08, 0.38, "phosphate")
    # Front & rear steel retaining ferrules
    p.add_beveled_box_z(-1.78, -3.08, -11.62, 1.78, 0.78, -11.12, 0.36, "gunmetal")
    p.add_beveled_box_z(-1.78, -3.08, -0.45, 1.78, 0.78, 0.08, 0.36, "gunmetal")
    # 4 crisp recessed ventilation cooling slots per side
    for z in (-10.3, -7.8, -5.3, -2.8):
        p.add_box(1.66, -1.65, z, 1.76, -0.35, z + 1.45, "cavity", skip=("nx",))
        p.add_box(-1.76, -1.65, z, -1.66, -0.35, z + 1.45, "cavity", skip=("px",))
    # Molded lower grip ribs + steel bipod mounting lug underneath
    for z in (-9.6, -7.6, -5.6, -3.6, -1.6):
        p.add_box(-1.26, -3.14, z, 1.26, -2.98, z + 0.56, "rubber")
    p.add_beveled_box_z(-0.88, -3.32, -8.35, 0.88, -2.96, -6.85, 0.14, "steel")
    return p


def build_iw60_handguard_rail() -> MeshPart:
    """Tactical SAW handguard with slotted side & bottom Picatinny rails."""
    p = build_iw60_handguard_poly()
    p.name = "iw60_handguard_rail"
    # Slotted bottom Picatinny rail
    _add_slotted_pic_rail_lmg(p, x_hw=0.92, y_base=-3.42, y_top=-3.00, z0=-10.9, z1=-1.2, n_teeth=7,
                              base_mat="gunmetal", tooth_mat="phosphate")
    # Left & right side rail strips with recoil lugs
    for side in (-1.0, 1.0):
        x0, x1 = min(side * 1.70, side * 2.10), max(side * 1.70, side * 2.10)
        p.add_beveled_box_z(x0, -1.55, -10.8, x1, -0.45, -1.2, 0.12, "gunmetal")
    return p


def _build_lmg_ammo_box(name: str, y_bot: float, z_hw: float, belt_top: float,
                        n_rounds: int = 6, round_r: float = 0.20, round_len: float = 2.05) -> MeshPart:
    """Robust ribbed OD-green ammo box with chamfered lid, steel latch clasp & draped linked brass belt."""
    p = MeshPart(name)
    xh = 2.02
    # Main stamped OD-green box body
    p.add_beveled_box_z(-xh, y_bot, -z_hw, xh, -0.25, z_hw, 0.28, "od_green")
    # Chamfered reinforced top rim/lid lip
    p.add_beveled_box_z(-xh - 0.10, -0.78, -z_hw - 0.10, xh + 0.10, -0.20, z_hw + 0.10, 0.20, "phosphate")
    # 3 vertical stamped stiffening ribs on left & right box walls
    for z_r in (-z_hw * 0.55, 0.0, z_hw * 0.55):
        p.add_box(-xh - 0.08, y_bot + 0.55, z_r - 0.24, xh + 0.08, -0.82, z_r + 0.24, "od_green")
    # Steel front/rear hinged latch clasps
    p.add_box(-0.68, -1.35, -z_hw - 0.16, 0.68, -0.32, -z_hw + 0.06, "steel")
    p.add_box(-0.68, -1.35, z_hw - 0.06, 0.68, -0.32, z_hw + 0.16, "steel")
    # Bottom skid strip
    p.add_beveled_box_z(-xh + 0.18, y_bot - 0.16, -z_hw + 0.18, xh - 0.18, y_bot + 0.04, z_hw - 0.18, 0.10, "gunmetal")
    # Feed chute throat collar on left side
    p.add_beveled_box_z(-xh - 0.26, -0.62, -1.35, -xh + 0.10, 0.12, 1.35, 0.10, "gunmetal")
    # Draped curved linked brass cartridge ammo belt rising cleanly into receiver feed tray!
    _add_brass_ammo_belt(p, x_base=-xh - 0.12, y_bot=-0.10, y_top=belt_top,
                         z_center=0.0, n_rounds=n_rounds, round_r=round_r, round_len=round_len,
                         x_curve=0.40)
    return p


def build_iw60_box() -> MeshPart:
    return _build_lmg_ammo_box("iw60_box", y_bot=-5.45, z_hw=2.82, belt_top=2.85,
                               n_rounds=6, round_r=0.19, round_len=2.05)


def build_iw60_box_large() -> MeshPart:
    return _build_lmg_ammo_box("iw60_box_large", y_bot=-7.35, z_hw=3.25, belt_top=2.85,
                               n_rounds=6, round_r=0.19, round_len=2.05)


# =============================================================================
# NORDVIK MG-51 (7.62x51mm GPMG) & LONGMEN HMG-12 (12.7x99mm HMG — Hero Pass)
# =============================================================================

def build_mg51_receiver() -> MeshPart:
    """NORDVIK MG-51 (7.62x51mm GPMG) heavy belt-fed receiver with hinged cover, rail & heatshield."""
    p = MeshPart("mg51_receiver")
    # Heavy chamfered blued-steel GPMG receiver body
    p.add_beveled_box_z(-1.92, -2.72, -12.55, 1.92, 1.48, 8.62, 0.34, "blued_steel")
    # Forward ventilated barrel shroud/heatshield section with real recessed cooling slots
    for z_s in (-11.6, -9.6, -7.6):
        p.add_box(1.84, -1.15, z_s, 1.98, 0.55, z_s + 1.25, "cavity", skip=("nx",))
        p.add_box(-1.98, -1.15, z_s, -1.84, 0.55, z_s + 1.25, "cavity", skip=("px",))
    # Hinged top feed cover with front hinge knuckle & rear dual latch buttons
    p.add_beveled_box_z(-1.68, 1.38, -11.40, 1.68, 1.88, 5.80, 0.20, "phosphate")
    p.add_box(-1.35, 1.48, -11.65, 1.35, 1.82, -11.25, "steel")
    p.add_beveled_box_z(-1.78, 1.25, 5.15, -1.35, 1.78, 5.90, 0.08, "steel")
    p.add_beveled_box_z(1.35, 1.25, 5.15, 1.78, 1.78, 5.90, 0.08, "steel")
    # Full-length slotted Picatinny rail on top of feed cover (11 recoil teeth!)
    _add_slotted_pic_rail_lmg(p, x_hw=1.08, y_base=1.82, y_top=2.24, z0=-10.80, z1=5.20, n_teeth=11,
                              base_mat="phosphate", tooth_mat="gunmetal")
    # Right-side recessed ejection port + steel bolt carrier + dust lip
    p.add_box(1.84, -0.58, -5.60, 2.02, 0.92, -0.80, "cavity", skip=("nx",))
    p.add_box(1.88, 0.88, -5.68, 2.06, 1.04, -0.72, "phosphate")
    p.add_box(1.88, -0.72, -5.68, 2.06, -0.56, -0.72, "phosphate")
    p.add_beveled_box_z(1.76, -0.45, -5.25, 1.96, 0.78, -1.45, 0.06, "steel")
    # Swept charging handle on right side + knurled steel knob
    p.add_box(1.90, -0.22, 1.45, 2.86, 0.36, 2.05, "steel")
    p.add_oct_cyl_z(2.86, 0.08, 1.25, 2.28, 0.38, 0.38, "phosphate", segs=12, cap0=True, cap1=True)
    # Left-side feed tray pawls + seated 7.62 linked brass rounds
    for z_pawl in (-4.8, -3.4, -2.0):
        p.add_box(-2.06, 0.95, z_pawl - 0.18, -1.78, 1.28, z_pawl + 0.18, "steel")
    for i in range(4):
        zz = -4.9 + i * 0.92
        p.add_oct_cyl_z(-1.94, 0.62, zz - 0.22, zz + 0.22, 0.22, 0.22, "brass", segs=8, cap0=True, cap1=True)
    # Stamped steel trunnion & rear rivets
    for z_riv, y_riv in ((-11.8, 0.85), (-11.8, -1.35), (-6.3, 0.65), (-6.3, -1.45), (7.4, 0.65), (7.4, -1.45)):
        p.add_box(-2.00, y_riv - 0.15, z_riv - 0.15, -1.86, y_riv + 0.15, z_riv + 0.15, "steel")
        p.add_box(1.86, y_riv - 0.15, z_riv - 0.15, 2.00, y_riv + 0.15, z_riv + 0.15, "steel")
    # Heavy rear buffer plate + collar mating cleanly with iw4_tube (y=-0.4, z=8.6)
    p.add_beveled_box_z(-1.86, -2.55, 7.95, 1.86, 1.48, 8.70, 0.26, "phosphate")
    p.add_oct_cyl_z(0.0, -0.40, 8.48, 8.90, 1.08, 1.08, "steel", segs=12, cap0=False, cap1=True)
    # Classic GPMG rear clubfoot collar shroud extension
    p.add_prism_x([
        (7.85, -2.42), (9.85, -2.12), (9.85, 1.32), (7.85, 1.46),
    ], -1.62, 1.62, "phosphate")
    p.add_box(-1.68, -1.45, 8.75, 1.68, 0.72, 9.25, "gunmetal")
    # Integrated heavy forward GPMG vented handguard shroud skirt wrapping under barrel seam
    p.add_beveled_box_z(-1.76, -2.62, -13.15, 1.76, -1.35, -6.20, 0.22, "phosphate")
    for z_v in (-12.2, -10.4, -8.6, -6.8):
        p.add_box(-1.82, -2.35, z_v, 1.82, -1.78, z_v + 0.85, "cavity")
    # TRUE OPEN hollow trigger guard + curved steel trigger shoe
    p.add_beveled_box_z(-0.88, -2.88, 0.80, 0.88, -2.60, 5.75, 0.14, "phosphate")
    _add_hollow_trigger_guard_x(p, z_front=1.40, z_rear=5.25, y_top=-2.62, y_bot=-4.32, xh=0.38, thick=0.30, mat="phosphate")
    _add_curved_trigger_x(p, z_base=3.20, y_top=-2.72, y_bot=-3.82, xh=0.16, mat="steel")
    return p


def build_hmg12_receiver() -> MeshPart:
    """LONGMEN HMG-12 (12.7x99mm) massive reinforced .50 cal HMG receiver with heavy
    perforated barrel cooling jacket, armored trunnion & dual spade-grip rear frame."""
    import math
    p = build_mg51_receiver()
    p.name = "hmg12_receiver"
    # Beefed-up .50 cal trunnion reinforcement jacket & steel cross-bolts
    p.add_beveled_box_z(-2.26, -1.75, -13.20, 2.26, 1.92, -5.80, 0.34, "phosphate")
    for z_b in (-12.0, -9.4, -6.8):
        p.add_box(-2.34, -0.35, z_b - 0.22, 2.34, 0.08, z_b + 0.22, "steel")
    # Iconic heavy .50 BMG perforated cylindrical barrel cooling jacket extending forward
    p.add_oct_cyl_z(0.0, 0.0, -18.80, -12.40, 1.56, 1.62, "phosphate", segs=16, cap0=True, cap1=False)
    for z_r in (-18.4, -15.6, -12.8):
        p.add_oct_cyl_z(0.0, 0.0, z_r - 0.18, z_r + 0.18, 1.66, 1.66, "gunmetal", segs=16, cap0=True, cap1=True)
    # Recessed perforated cooling ports around jacket
    for z_p in (-17.5, -16.1, -14.5, -13.3):
        for i in range(6):
            ang = math.radians(i * 60.0 + 30.0)
            px, py = math.cos(ang) * 1.56, math.sin(ang) * 1.56
            p.add_box(px - 0.22, py - 0.22, z_p - 0.38, px + 0.22, py + 0.22, z_p + 0.38, "cavity")
    # Heavy-duty top carry handle arching over the forward trunnion
    p.add_box(-0.28, 1.85, -11.0, 0.28, 3.22, -10.2, "steel")
    p.add_box(-0.28, 1.85, -6.8, 0.28, 3.22, -6.0, "steel")
    p.add_oct_cyl_z(0.0, 3.22, -10.85, -6.15, 0.48, 0.48, "rubber", segs=12, cap0=True, cap1=True)
    # Oversized .50 cal charging handle knob
    p.add_oct_cyl_z(2.86, 0.08, 1.05, 2.55, 0.52, 0.52, "steel", segs=12, cap0=True, cap1=True)
    # Heavy armored rear receiver backplate + bold dual rear SPADE GRIPS & butterfly trigger bar
    p.add_beveled_box_z(-2.12, -2.62, 7.60, 2.12, 1.68, 9.25, 0.28, "gunmetal")
    # Upper and lower steel spade-grip yoke crossbars extending wide clear of center mount
    p.add_beveled_box_z(-3.45, 0.85, 8.65, 3.45, 1.42, 9.35, 0.14, "steel")
    p.add_beveled_box_z(-3.45, -2.55, 8.65, 3.45, -1.98, 9.35, 0.14, "steel")
    for side in (-1.0, 1.0):
        hx = side * 3.18
        # Steel elbow brackets joining backplate to spade handle posts
        p.add_box(min(side * 1.95, hx), 0.72, 8.35, max(side * 1.95, hx), 1.24, 9.15, "phosphate")
        p.add_box(min(side * 1.95, hx), -2.42, 8.35, max(side * 1.95, hx), -1.90, 9.15, "phosphate")
        # Contoured vertical spade grip handles with ribbed rubber sleeves & steel endcaps
        p.add_oct_cyl_y(hx, 9.25, -2.18, 1.05, 0.48, 0.48, "rubber", segs=12, cap0=True, cap1=True)
        for ry in (-1.65, -1.05, -0.45, 0.15, 0.65):
            p.add_oct_cyl_y(hx, 9.25, ry - 0.10, ry + 0.10, 0.53, 0.53, "phosphate", segs=12, cap0=True, cap1=True)
        p.add_oct_cyl_y(hx, 9.25, -2.42, -2.14, 0.56, 0.56, "steel", segs=12, cap0=True, cap1=False)
        p.add_oct_cyl_y(hx, 9.25, 0.98, 1.28, 0.56, 0.56, "steel", segs=12, cap0=False, cap1=True)
    # Center twin-wing thumb-butterfly trigger bar + pivot pin between spade grips
    p.add_beveled_box_z(-1.62, -1.32, 9.25, 1.62, -0.15, 9.72, 0.14, "steel")
    p.add_beveled_box_z(-1.72, -0.78, 9.52, 1.72, 0.34, 9.88, 0.10, "amber")
    p.add_oct_cyl_z(0.0, -0.74, 9.22, 9.95, 0.24, 0.24, "phosphate", segs=10, cap0=True, cap1=True)
    return p


def _build_mg51_barrel(name: str, length: float, sight_z: float) -> MeshPart:
    """16-sided heavy fluted GPMG/HMG barrel with quick-change collar, gas block & front sight tower."""
    import math
    p = MeshPart(name)
    # Heavy quick-change barrel collar & locking handle
    p.add_oct_cyl_z(0.0, 0.0, -2.50, 0.25, 1.24, 1.24, "phosphate", segs=16, cap0=True, cap1=False)
    p.add_box(-1.58, -0.22, -1.85, -1.16, 0.26, -0.55, "steel")
    # Smooth 16-sided heavy cylindrical barrel
    p.add_oct_cyl_z(0.0, 0.0, -length + 0.72, -2.45, 0.94, 1.02, "blued_steel", segs=16, cap0=False, cap1=False)
    # 6 longitudinal cooling flutes
    for i in range(6):
        ang = math.radians(i * 60.0 + 30.0)
        fx, fy = math.cos(ang) * 0.96, math.sin(ang) * 0.96
        p.add_box(fx - 0.12, fy - 0.12, -length + 1.4, fx + 0.12, fy + 0.12, -3.2, "cavity")
    # Threaded muzzle collar & dark recessed bore
    p.add_oct_cyl_z(0.0, 0.0, -length, -length + 0.76, 1.00, 1.00, "steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    # Heavy gas regulator cylinder underneath
    p.add_oct_cyl_z(0.0, -1.32, sight_z - 0.4, -2.2, 0.56, 0.56, "phosphate", segs=12, cap0=True, cap1=False)
    # Open-ear front sight tower + bright amber fiber-optic post
    p.add_beveled_box_z(-0.78, -1.62, sight_z - 0.85, 0.78, 1.02, sight_z + 0.90, 0.16, "phosphate")
    p.add_prism_x([
        (sight_z - 0.70, 0.92), (sight_z + 0.80, 0.92),
        (sight_z + 0.50, 2.48), (sight_z - 0.45, 2.48),
    ], -0.68, -0.36, "phosphate")
    p.add_prism_x([
        (sight_z - 0.70, 0.92), (sight_z + 0.80, 0.92),
        (sight_z + 0.50, 2.48), (sight_z - 0.45, 2.48),
    ], 0.36, 0.68, "phosphate")
    p.add_box(-0.15, 1.15, sight_z - 0.15, 0.15, 2.18, sight_z + 0.15, "amber")
    return p


def build_mg51_barrel_long() -> MeshPart:
    return _build_mg51_barrel("mg51_barrel_long", length=20.10, sight_z=-15.6)


def build_mg51_barrel_short() -> MeshPart:
    return _build_mg51_barrel("mg51_barrel_short", length=14.10, sight_z=-10.6)


def build_mg51_box() -> MeshPart:
    return _build_lmg_ammo_box("mg51_box", y_bot=-4.32, z_hw=2.55, belt_top=2.45,
                               n_rounds=6, round_r=0.22, round_len=2.25)


def build_mg51_box_large() -> MeshPart:
    return _build_lmg_ammo_box("mg51_box_large", y_bot=-5.92, z_hw=3.35, belt_top=2.45,
                               n_rounds=6, round_r=0.22, round_len=2.25)


def build_hmg12_box() -> MeshPart:
    return _build_lmg_ammo_box("hmg12_box", y_bot=-4.55, z_hw=2.85, belt_top=2.55,
                               n_rounds=5, round_r=0.30, round_len=2.75)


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
