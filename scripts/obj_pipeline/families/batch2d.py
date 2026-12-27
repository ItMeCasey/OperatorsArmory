"""Batch 2D — Precision Rifles & Sidearms (36 parts):
ap30 (10), ap50 (3), sr338 (3), m9c (5), lm92 (5), m45 (2), r6 (8).

Authentic silhouettes: cylindrical bolt actions with swept bolt handle, walnut &
chassis sniper stocks, compact semi-auto pistols with serrated slides, and the R6
revolver with 6-chamber brass-rimmed cylinder & curved wood/rubber grips.
"""
from __future__ import annotations

from ..mesh import MeshPart


# =============================================================================
# APEX AP-30 / AP-50 & NORDVIK SR-338 (Precision bolt-action rifles — Hero Pass)
# =============================================================================

def _add_precision_pic_rail(p: MeshPart, x_hw: float, y_base: float, y_top: float,
                            z0: float, z1: float, n_teeth: int,
                            base_mat: str = "phosphate", tooth_mat: str = "gunmetal") -> None:
    """Slotted Picatinny rail with crisp machined recoil teeth."""
    p.add_beveled_box_z(-x_hw, y_base, z0, x_hw, y_base + (y_top - y_base) * 0.48, z1, 0.08, base_mat)
    span = z1 - z0 - 0.30
    step = span / max(n_teeth, 1)
    tw = step * 0.56
    for i in range(n_teeth):
        tz = z0 + 0.15 + i * step
        p.add_box(-x_hw - 0.05, y_base + (y_top - y_base) * 0.44, tz,
                  x_hw + 0.05, y_top, tz + tw, tooth_mat)


def build_ap30_action() -> MeshPart:
    """APEX AP-30 (7.62x51mm) sleek cylindrical machined bolt-action receiver."""
    p = MeshPart("ap30_action")
    # Smooth 16-sided cylindrical machined blued-steel receiver ring
    p.add_oct_cyl_z(0.0, 0.25, -5.58, 6.02, 1.24, 1.24, "blued_steel", segs=16, cap0=True, cap1=True)
    # Front barrel nut collar & machined recoil lug flange sealing flush to barrel
    p.add_oct_cyl_z(0.0, 0.25, -5.85, -5.20, 1.32, 1.32, "phosphate", segs=16, cap0=True, cap1=True)
    p.add_beveled_box_z(-1.30, -1.65, -5.55, 1.30, 0.90, -4.90, 0.16, "phosphate")
    # Full-length top Picatinny scope rail with 11 real recoil slots
    _add_precision_pic_rail(p, x_hw=0.98, y_base=1.32, y_top=1.78, z0=-5.35, z1=5.75, n_teeth=11,
                            base_mat="phosphate", tooth_mat="gunmetal")
    # Right-side recessed loading/ejection port with chamfered lip & visible bolt raceway
    p.add_box(1.10, -0.25, -3.55, 1.28, 0.85, 1.20, "cavity", skip=("nx",))
    p.add_box(1.16, 0.82, -3.62, 1.32, 0.98, 1.28, "gunmetal")
    p.add_box(1.16, -0.40, -3.62, 1.32, -0.24, 1.28, "gunmetal")
    # Exposed gleaming stainless steel bolt body inside the open port
    p.add_oct_cyl_z(0.48, 0.28, -3.35, 1.05, 0.62, 0.62, "steel", segs=12, cap0=True, cap1=True)
    # Left-side bolt release tab + rear safety selector lever with bright red indicator dot
    p.add_beveled_box_z(-1.38, -0.15, 2.35, -1.16, 0.42, 3.45, 0.06, "steel")
    p.add_beveled_box_z(1.06, 0.35, 4.35, 1.36, 0.82, 5.15, 0.06, "steel")
    p.add_box(1.30, 0.48, 4.55, 1.40, 0.68, 4.82, "laser_lens")
    # Sleek lower action bed & trigger housing
    p.add_beveled_box_z(-1.14, -2.02, -4.95, 1.14, -0.40, 4.90, 0.18, "phosphate")
    # Action bedding cross-pins
    for z_pin in (-4.10, 4.05):
        p.add_box(-1.20, -1.55, z_pin - 0.16, 1.20, -1.23, z_pin + 0.16, "steel")
    # Magazine release paddle ahead of trigger guard
    p.add_beveled_box_z(-0.28, -3.28, 0.55, 0.28, -2.00, 0.96, 0.06, "steel")
    # TRUE OPEN hollow trigger guard loop + curved machined steel trigger shoe
    _add_open_loop_x(p, [
        (1.60, -1.96),
        (1.75, -3.42),
        (2.18, -3.76),
        (4.65, -3.76),
        (5.16, -3.22),
        (5.26, -1.96),
    ], -0.34, 0.34, "phosphate", half_w=0.18)
    _add_open_loop_x(p, [
        (3.30, -1.96),
        (3.16, -2.74),
        (3.42, -3.32),
    ], -0.15, 0.15, "steel", half_w=0.12)
    return p


def build_ap50_action() -> MeshPart:
    """APEX AP-50 (12.7x99mm) heavy Barrett-style anti-materiel reinforced receiver."""
    p = build_ap30_action()
    p.name = "ap50_action"
    # Heavy reinforced .50 BMG upper/trunnion jacket & cooling collar
    p.add_beveled_box_z(-1.58, -1.42, -8.40, 1.58, 1.54, -2.60, 0.30, "phosphate")
    p.add_oct_cyl_z(0.0, 0.25, -9.85, -8.25, 1.32, 1.44, "gunmetal", segs=16, cap0=True, cap1=True)
    # Heavy side stiffening rails & oversized steel cross-bolts
    for side in (-1.0, 1.0):
        x0, x1 = min(side * 1.24, side * 1.50), max(side * 1.24, side * 1.50)
        p.add_beveled_box_z(x0, -0.88, -8.10, x1, 0.98, -3.20, 0.10, "gunmetal")
    for z_b in (-7.20, -5.40, -3.60):
        p.add_box(-1.66, -0.34, z_b - 0.18, 1.66, 0.06, z_b + 0.18, "steel")
    # Reinforced heavy scope rail extension
    _add_precision_pic_rail(p, x_hw=1.10, y_base=1.46, y_top=1.82, z0=-8.25, z1=-5.25, n_teeth=3,
                            base_mat="phosphate", tooth_mat="steel")
    # Iconic Barrett-style folding carry handle mounted off right-side bracket
    p.add_box(1.38, 0.72, -6.70, 2.02, 1.18, -6.10, "steel")
    p.add_box(1.38, 0.72, -3.90, 2.02, 1.18, -3.30, "steel")
    p.add_oct_cyl_z(2.04, 0.96, -6.55, -3.45, 0.38, 0.38, "rubber", segs=12, cap0=True, cap1=True)
    return p


def build_sr338_action() -> MeshPart:
    """NORDVIK SR-338 (.338 Lapua) sleek faceted Nordic magnum precision action."""
    p = build_ap30_action()
    p.name = "sr338_action"
    # Brushed steel machined Nordic side-shoulder accents & recoil lug
    p.add_beveled_box_z(-1.34, -0.45, -5.95, 1.34, 1.00, -4.75, 0.18, "steel")
    for side in (-1.0, 1.0):
        x0, x1 = min(side * 1.16, side * 1.32), max(side * 1.16, side * 1.32)
        p.add_beveled_box_z(x0, 0.42, -4.65, x1, 0.98, 4.95, 0.10, "steel")
    return p


def build_ap30_bolt() -> MeshPart:
    """Machined 16-sided stainless steel bolt body with flutes, shroud, swept handle & knurled knob."""
    p = MeshPart("ap30_bolt")
    # Smooth 16-sided cylindrical stainless steel bolt body
    p.add_oct_cyl_z(0.0, 0.0, -1.65, 2.35, 0.68, 0.68, "steel", segs=16, cap0=True, cap1=True)
    # Recessed longitudinal bolt raceway flutes (4 crisp grooves)
    for ang_deg in (45, 135, 225, 315):
        import math
        rad = math.radians(ang_deg)
        fx, fy = math.cos(rad) * 0.64, math.sin(rad) * 0.64
        p.add_box(fx - 0.08, fy - 0.08, -1.35, fx + 0.08, fy + 0.08, 1.85, "gunmetal")
    # Rear machined bolt shroud & cocking piece indicator pin
    p.add_oct_cyl_z(0.0, 0.0, 2.25, 2.88, 0.78, 0.70, "phosphate", segs=14, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, 0.12, 2.80, 3.16, 0.22, 0.22, "steel", segs=10, cap0=False, cap1=True)
    # Collar base where handle joins bolt body
    p.add_oct_cyl_z(0.0, 0.0, 0.45, 1.25, 0.78, 0.78, "steel", segs=14, cap0=True, cap1=True)
    # Swept tactical bolt handle arm (smooth angled convex segment)
    p.add_prism_x([
        (0.55, 0.05), (1.18, 0.05), (1.72, -1.85), (1.18, -1.98),
    ], 0.56, 2.38, "steel")
    # Oversized knurled cylindrical tactical bolt knob (3 stepped grip rings)
    p.add_oct_cyl_z(2.42, -1.96, 0.96, 1.98, 0.44, 0.46, "phosphate", segs=14, cap0=True, cap1=True)
    for z_ring in (1.14, 1.46, 1.78):
        p.add_oct_cyl_z(2.42, -1.96, z_ring - 0.09, z_ring + 0.09, 0.52, 0.52, "gunmetal", segs=14, cap0=True, cap1=True)
    # Endcap bevel accent
    p.add_oct_cyl_z(2.42, -1.96, 1.96, 2.04, 0.32, 0.32, "steel", segs=10, cap0=False, cap1=True)
    return p


def _build_fluted_precision_barrel(name: str, length: float) -> MeshPart:
    """16-sided heavy fluted precision barrel with chamber collar, longitudinal flutes,
    and chamfered multi-port precision muzzle brake with recessed dark bore."""
    import math
    p = MeshPart(name)
    # Heavy chamber cylinder -> gradual precision taper (16-sided)
    p.add_oct_cyl_z(0.0, 0.0, -6.40, 0.15, 0.90, 0.96, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -length + 2.85, -6.40, 0.66, 0.86, "blued_steel", segs=16, cap0=False, cap1=False)
    # 6 crisp longitudinal barrel flutes along the free-floated span
    z_flute0 = -length + 4.40
    z_flute1 = -8.20
    for i in range(6):
        ang = math.radians(i * 60.0 + 30.0)
        fx, fy = math.cos(ang) * 0.69, math.sin(ang) * 0.69
        p.add_box(fx - 0.11, fy - 0.11, z_flute0, fx + 0.11, fy + 0.11, z_flute1, "cavity")
    # Threaded muzzle shoulder collar
    z_m0 = -length + 2.85
    p.add_oct_cyl_z(0.0, 0.0, z_m0 - 0.35, z_m0 + 0.15, 0.78, 0.72, "phosphate", segs=16, cap0=True, cap1=True)
    # Sleek chamfered dual-baffle precision muzzle brake (tank-style angled ports!)
    zb = z_m0 - 0.35
    p.add_beveled_box_z(-0.88, -0.76, zb - 2.35, 0.88, 0.76, zb, 0.22, "phosphate")
    # Dual side expansion baffle chambers (real recessed dark cavities)
    for z_port in (zb - 0.85, zb - 1.78):
        p.add_box(0.45, -0.52, z_port, 0.92, 0.52, z_port + 0.54, "cavity", skip=("nx",))
        p.add_box(-0.92, -0.52, z_port, -0.45, 0.52, z_port + 0.54, "cavity", skip=("px",))
    # Machined steel muzzle crown ring & deep dark recessed bore
    p.add_oct_cyl_z(0.0, 0.0, zb - 2.52, zb - 2.30, 0.62, 0.66, "steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, zb - 2.53, zb - 2.40, 0.38, 0.38, "cavity", segs=12, cap0=True, cap1=False)
    return p


def build_ap30_barrel_long() -> MeshPart:
    return _build_fluted_precision_barrel("ap30_barrel_long", 32.50)


def build_ap30_barrel_short() -> MeshPart:
    return _build_fluted_precision_barrel("ap30_barrel_short", 27.08)


def _build_precision_chassis(name: str, body_mat: str, accent_mat: str = "gunmetal",
                             heavy_forend: bool = False) -> MeshPart:
    """Sleek CNC aluminum precision chassis with M-LOK slots, ARCA rail, flared magwell & hinge block."""
    p = MeshPart(name)
    xh = 1.46 if heavy_forend else 1.38
    # Main beveled chassis bed & free-floated forend
    p.add_beveled_box_z(-xh, -1.58, -17.35, xh, 0.82, 8.38, 0.32, body_mat)
    # Tapered front chamfered forend nose cap
    p.add_beveled_box_z(-xh + 0.14, -1.42, -17.85, xh - 0.14, 0.68, -17.25, 0.24, accent_mat)
    # Crisp bottom ARCA / Picatinny bipod rail strip with slots
    p.add_beveled_box_z(-0.92, -1.86, -16.85, 0.92, -1.52, -6.45, 0.12, accent_mat)
    for z_slot in (-15.8, -13.6, -11.4, -9.2, -7.2):
        p.add_box(-0.76, -1.94, z_slot, 0.76, -1.78, z_slot + 1.05, "cavity")
    # Sculpted flared magazine well + front barricade stop teeth
    p.add_beveled_box_z(-xh - 0.08, -3.22, -5.85, xh + 0.08, -0.95, 0.25, 0.26, "phosphate")
    p.add_beveled_box_z(-xh - 0.12, -3.40, -5.92, xh + 0.12, -3.14, 0.32, 0.20, accent_mat)
    for y_t in (-2.95, -2.35, -1.75):
        p.add_box(-0.96, y_t, -6.08, 0.96, y_t + 0.24, -5.80, "steel")  # barricade stop
    # Vented M-LOK / weight-reduction slots along both forend sides
    for z in (-16.1, -13.3, -10.5, -7.7):
        p.add_box(xh - 0.06, -0.82, z, xh + 0.05, 0.04, z + 1.85, "cavity", skip=("nx",))
        p.add_box(-xh - 0.05, -0.82, z, -xh + 0.06, 0.04, z + 1.85, "cavity", skip=("px",))
    # Optional heavy anti-materiel side rail panels on AP-50
    if heavy_forend:
        for side in (-1.0, 1.0):
            x0, x1 = min(side * xh, side * (xh + 0.24)), max(side * xh, side * (xh + 0.24))
            p.add_beveled_box_z(x0, -0.68, -15.9, x1, 0.14, -7.2, 0.08, "phosphate")
            p.add_beveled_box_z(x0, 0.62, -16.8, x1, 1.15, -5.6, 0.10, "gunmetal")
    # Action bedding bolts on chassis sides
    for z_bolt in (-4.4, 3.8):
        p.add_box(-xh - 0.06, -0.45, z_bolt - 0.20, xh + 0.06, -0.05, z_bolt + 0.20, "steel")
    # Rear raised bedding shoulders + QD sling cups + folding hinge interface block
    p.add_beveled_box_z(-xh + 0.04, 0.52, 5.20, xh - 0.04, 1.32, 8.42, 0.22, accent_mat)
    p.add_oct_cyl_z(-xh + 0.02, -0.25, 6.65, 7.25, 0.28, 0.28, "steel", segs=10, cap0=True, cap1=True)
    p.add_oct_cyl_z(xh - 0.02, -0.25, 6.65, 7.25, 0.28, 0.28, "steel", segs=10, cap0=True, cap1=True)
    return p


def build_ap30_chassis() -> MeshPart:
    return _build_precision_chassis("ap30_chassis", "od_green", accent_mat="gunmetal", heavy_forend=False)


def build_ap50_chassis() -> MeshPart:
    """Heavy Barrett/M107-inspired reinforced anti-materiel chassis with extended ventilated
    forend shroud, heavy side rails, and rear monopod frame accent."""
    p = _build_precision_chassis("ap50_chassis", "phosphate", accent_mat="gunmetal", heavy_forend=True)
    # Extended heavy vented anti-materiel barrel shroud envelope (distinct silhouette vs ap30!)
    p.add_beveled_box_z(-1.58, -1.25, -22.20, 1.58, 1.25, -16.80, 0.34, "phosphate")
    for z_s in (-21.4, -19.6, -17.8):
        p.add_box(1.52, -0.58, z_s, 1.62, 0.58, z_s + 1.05, "cavity", skip=("nx",))
        p.add_box(-1.62, -0.58, z_s, -1.52, 0.58, z_s + 1.05, "cavity", skip=("px",))
    # Heavy steel front nose band
    p.add_beveled_box_z(-1.62, -1.30, -22.35, 1.62, 1.30, -21.75, 0.30, "gunmetal")
    # Distinct polymer_fde desert cheek/panel contrast accents along chassis body
    for side in (-1.0, 1.0):
        x0, x1 = min(side * 1.44, side * 1.54), max(side * 1.44, side * 1.54)
        p.add_beveled_box_z(x0, -0.82, -5.20, x1, 0.25, 4.80, 0.06, "polymer_tan")
    return p


def build_sr338_chassis() -> MeshPart:
    """Sleek Nordic gunmetal & matte charcoal precision chassis (distinct from ap30 OD-green!)."""
    p = _build_precision_chassis("sr338_chassis", "gunmetal", accent_mat="steel", heavy_forend=False)
    # Contrasting rubberized cheek/forend grip inserts & sleek side accent flutes
    for side in (-1.0, 1.0):
        x0, x1 = min(side * 1.36, side * 1.44), max(side * 1.36, side * 1.44)
        p.add_beveled_box_z(x0, -1.18, -14.8, x1, -0.32, -8.2, 0.06, "rubber")
        p.add_beveled_box_z(x0, -0.92, -4.60, x1, 0.18, 4.20, 0.06, "steel")
    # Sleek tapered extended forend nose cap
    p.add_beveled_box_z(-1.26, -1.28, -19.20, 1.26, 0.42, -17.60, 0.28, "steel")
    return p


def build_ap30_chassis_walnut() -> MeshPart:
    """Classic full-length carved walnut hunting rifle stock with Monte Carlo cheek swell."""
    p = MeshPart("ap30_chassis_walnut")
    p.add_beveled_box_z(-1.38, -1.82, -17.35, 1.38, 0.52, 5.45, 0.44, "wood")
    # Dark schnabel forend tip accent
    p.add_beveled_box_z(-1.26, -1.68, -18.05, 1.26, 0.44, -17.25, 0.36, "phosphate")
    # Brass front sling swivel stud
    p.add_oct_cyl_y(0.0, -15.6, -2.18, -1.75, 0.16, 0.16, "brass", segs=10, cap0=True, cap1=False)
    # Pistol grip wrist flowing into Monte Carlo buttstock
    p.add_prism_x([
        (3.80, -2.55), (7.20, -4.95), (9.60, -2.85), (20.80, -5.45),
        (20.80, 0.45), (10.50, 0.35), (6.50, -0.45), (3.80, 0.35)
    ], -1.32, 1.32, "wood")
    # Raised Monte Carlo cheek swell
    p.add_beveled_box_z(-1.40, -1.45, 10.6, 1.40, 0.48, 17.8, 0.36, "wood")
    # Textured rubber recoil pad with horizontal traction ribs
    p.add_beveled_box_z(-1.36, -5.58, 20.72, 1.36, 0.50, 21.68, 0.30, "rubber")
    for y_r in (-4.9, -3.9, -2.9, -1.9, -0.9, 0.0):
        p.add_box(-1.20, y_r, 21.62, 1.20, y_r + 0.24, 21.74, "phosphate")
    p.add_oct_cyl_y(0.0, 18.4, -5.32, -4.75, 0.16, 0.16, "brass", segs=10, cap0=True, cap1=False)
    return p


def _build_precision_box_mag(name: str, y_bot: float, z_hw: float, x_hw: float,
                             n_ribs: int = 2, cal_r: float = 0.28, body_mat: str = "phosphate") -> MeshPart:
    """Sculpted ribbed detachable steel box magazine with flared floorplate & visible brass round."""
    p = MeshPart(name)
    # Beveled main mag body
    p.add_beveled_box_z(-x_hw, y_bot, -z_hw, x_hw, 1.54, z_hw, 0.20, body_mat)
    # Recessed vertical stamped stiffening ribs on both sides
    for i in range(n_ribs):
        z_r = -z_hw * 0.45 + (i * (z_hw * 0.90) / max(n_ribs - 1, 1)) if n_ribs > 1 else 0.0
        p.add_box(-x_hw - 0.08, y_bot + 0.45, z_r - 0.28, x_hw + 0.08, 0.85, z_r + 0.28, "gunmetal")
    # Front/rear steel locking lips / ribs
    p.add_box(-0.56, 0.45, -z_hw - 0.10, 0.56, 1.15, -z_hw + 0.04, "steel")
    p.add_box(-0.56, 0.25, z_hw - 0.04, 0.56, 1.15, z_hw + 0.10, "steel")
    # Flared rubberized/steel baseplate floorplate bumper
    p.add_beveled_box_z(-x_hw - 0.10, y_bot - 0.34, -z_hw - 0.12, x_hw + 0.10, y_bot + 0.10, z_hw + 0.12, 0.14, "rubber")
    p.add_box(-x_hw * 0.72, y_bot - 0.38, -z_hw * 0.76, x_hw * 0.72, y_bot - 0.30, z_hw * 0.76, "steel")
    # Top visible brass cartridge + pointed copper/amber bullet peeking inside feed lips
    p.add_oct_cyl_z(0.0, 1.48, -z_hw * 0.18, z_hw * 0.80, cal_r, cal_r, "brass", segs=12, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, 1.48, -z_hw * 0.78, -z_hw * 0.18, cal_r * 0.24, cal_r * 0.82, "amber", segs=10, cap0=True, cap1=False)
    return p


def build_ap30_magazine() -> MeshPart:
    return _build_precision_box_mag("ap30_magazine", y_bot=-4.15, z_hw=2.18, x_hw=1.06, n_ribs=2, cal_r=0.26)


def build_ap30_magazine_short() -> MeshPart:
    return _build_precision_box_mag("ap30_magazine_short", y_bot=-1.92, z_hw=2.18, x_hw=1.06, n_ribs=2, cal_r=0.26)


def build_sr338_magazine() -> MeshPart:
    return _build_precision_box_mag("sr338_magazine", y_bot=-2.65, z_hw=2.34, x_hw=1.10, n_ribs=2, cal_r=0.31)


def build_ap50_magazine() -> MeshPart:
    return _build_precision_box_mag("ap50_magazine", y_bot=-4.65, z_hw=2.52, x_hw=1.24, n_ribs=3, cal_r=0.38, body_mat="gunmetal")


def build_ap30_stock() -> MeshPart:
    """Folding precision sniper buttstock: hinge knuckle, skeletonized frame cutout,
    adjustable cheek riser on twin steel posts, knurled wheels & ribbed rubber buttpad."""
    p = MeshPart("ap30_stock")
    # Folding hinge knuckle block with steel vertical pivot pin (zero gap to chassis!)
    p.add_beveled_box_z(-1.26, -1.25, -0.18, 1.32, 1.18, 1.95, 0.24, "phosphate")
    p.add_oct_cyl_y(1.24, 0.72, -1.32, 1.24, 0.28, 0.28, "steel", segs=12, cap0=True, cap1=True)
    # Upper cheek-rail beam & lower angled bag-rider strut forming an OPEN skeletonized frame!
    p.add_beveled_box_z(-1.06, -0.35, 1.70, 1.06, 0.92, 13.38, 0.24, "od_green")
    p.add_prism_x([
        (1.68, -1.15), (6.50, -2.55), (10.50, -4.52), (13.36, -4.52),
        (13.36, -3.38), (10.30, -3.38), (6.30, -1.45), (1.68, -0.25),
    ], -0.98, 0.98, "od_green")
    # Rear vertical buttplate spine closing the open triangle frame
    p.add_beveled_box_z(-1.10, -4.65, 12.15, 1.10, 1.06, 13.38, 0.20, "od_green")
    # Twin steel vertical guide posts holding the adjustable cheek riser
    for z_post in (5.60, 9.60):
        p.add_oct_cyl_y(0.0, z_post, 0.65, 1.50, 0.24, 0.24, "steel", segs=10, cap0=False, cap1=False)
    # Knurled cheek-riser locking thumbwheel on right side
    p.add_oct_cyl_z(1.16, 0.35, 7.20, 7.98, 0.42, 0.42, "steel", segs=12, cap0=True, cap1=True)
    # Contoured adjustable rubberized cheek riser
    p.add_beveled_box_z(-1.14, 1.18, 3.85, 1.14, 2.24, 11.45, 0.34, "rubber")
    # Steel buttpad adjustment plate + thick ribbed rubber recoil pad
    p.add_beveled_box_z(-1.24, -4.72, 13.28, 1.24, 1.18, 13.56, 0.20, "phosphate")
    p.add_beveled_box_z(-1.30, -4.82, 13.54, 1.30, 1.24, 14.34, 0.28, "rubber")
    for y_r in (-4.2, -3.2, -2.2, -1.2, -0.2, 0.6):
        p.add_box(-1.12, y_r, 14.28, 1.12, y_r + 0.24, 14.42, "phosphate")
    # Bottom monopod / bag-rider hook & QD sling cup
    p.add_beveled_box_z(-0.56, -4.96, 10.65, 0.56, -4.45, 12.25, 0.10, "phosphate")
    p.add_oct_cyl_z(-1.04, -3.95, 12.38, 12.96, 0.26, 0.26, "steel", segs=10, cap0=True, cap1=True)
    return p


def build_ap30_stock_adapter() -> MeshPart:
    p = MeshPart("ap30_stock_adapter")
    p.add_beveled_box_z(-1.32, -0.45, -0.05, 1.32, 0.88, 1.22, 0.22, "phosphate")
    p.add_oct_cyl_y(1.22, 0.62, -0.52, 0.94, 0.26, 0.26, "steel", segs=12, cap0=True, cap1=True)
    return p


# =============================================================================
# MAREK M9C, M45 & LONGMEN LM-92 (Hero-quality tactical semi-auto pistols)
# =============================================================================

def _add_bar_x(p: MeshPart, z0: float, y0: float, z1: float, y1: float,
               x0: float, x1: float, mat: str, half_w: float = 0.22) -> None:
    """Convex extruded strut segment along (z0, y0) -> (z1, y1) across [x0, x1]."""
    import math
    dz, dy = z1 - z0, y1 - y0
    length = math.hypot(dz, dy)
    if length < 1e-5:
        return
    nz, ny = -dy / length * half_w, dz / length * half_w
    pts = [
        (z0 + nz, y0 + ny),
        (z1 + nz, y1 + ny),
        (z1 - nz, y1 - ny),
        (z0 - nz, y0 - ny),
    ]
    p.add_prism_x(pts, x0, x1, mat)


def _add_open_loop_x(p: MeshPart, path_zy: list[tuple[float, float]],
                     x0: float, x1: float, mat: str, half_w: float = 0.22) -> None:
    """Build a TRUE hollow open loop (trigger guard, hammer ring, etc.) from convex struts."""
    for i in range(len(path_zy) - 1):
        z0, y0 = path_zy[i]
        z1, y1 = path_zy[i + 1]
        _add_bar_x(p, z0, y0, z1, y1, x0, x1, mat, half_w=half_w)


def _add_notched_rear_sight(p: MeshPart, y_base: float, z0: float, z1: float,
                            outer_hw: float, notch_hw: float, height: float,
                            body_mat: str, dot_mat: str = "steel", dot_inset_y: float = 0.22) -> None:
    """Crisp dovetail U-notch rear sight with left/right blades and bright rear dots."""
    # Dovetail base bridge
    p.add_beveled_box_z(-outer_hw - 0.08, y_base - 0.04, z0 - 0.06, outer_hw + 0.08, y_base + 0.14, z1 + 0.06, 0.06, body_mat)
    # Left & right sight blades leaving real open center notch [-notch_hw, +notch_hw]
    p.add_beveled_box_z(-outer_hw, y_base + 0.10, z0, -notch_hw, y_base + height, z1, 0.05, body_mat)
    p.add_beveled_box_z(notch_hw, y_base + 0.10, z0, outer_hw, y_base + height, z1, 0.05, body_mat)
    # Bright rear-facing sight dots on left & right blades (+Z face)
    dcx = (outer_hw + notch_hw) * 0.5
    dcy = y_base + height - dot_inset_y
    p.add_box(-dcx - 0.09, dcy - 0.09, z1 - 0.02, -dcx + 0.09, dcy + 0.09, z1 + 0.04, dot_mat)
    p.add_box(dcx - 0.09, dcy - 0.09, z1 - 0.02, dcx + 0.09, dcy + 0.09, z1 + 0.04, dot_mat)


def _add_front_blade_sight(p: MeshPart, y_base: float, z0: float, z1: float,
                           hw: float, height: float, body_mat: str, dot_mat: str = "amber") -> None:
    """Crisp ramped front blade sight with shooter-facing bright dot (+Z face)."""
    p.add_prism_x([
        (z0, y_base - 0.04),
        (z1, y_base - 0.04),
        (z1, y_base + height),
        (z0 + (z1 - z0) * 0.35, y_base + height),
    ], -hw, hw, body_mat)
    dcy = y_base + height - 0.16
    p.add_box(-hw * 0.62, dcy - 0.08, z1 - 0.02, hw * 0.62, dcy + 0.08, z1 + 0.04, dot_mat)


def build_m9c_frame() -> MeshPart:
    """MAREK M9C Glock-style beveled polymer duty frame with open trigger guard & controls."""
    p = MeshPart("m9c_frame")
    # Main upper polymer chassis & dust cover
    p.add_beveled_box_z(-1.24, -1.56, -7.42, 1.24, -0.35, 4.92, 0.24, "polymer_fde")
    # Exposed steel slide rail guide strips along frame top
    for sx in (-1.27, 1.27):
        x0, x1 = (sx - 0.08, sx + 0.08)
        p.add_box(x0, -0.50, -5.60, x1, -0.33, -3.50, "steel")
        p.add_box(x0, -0.50, 1.95, x1, -0.33, 3.85, "steel")
    # Tapered underbarrel Picatinny rail spine + 3 cross-lugs with recessed grooves
    p.add_beveled_box_z(-1.02, -1.78, -7.30, 1.02, -1.48, -3.55, 0.14, "polymer_fde")
    for z_lug in (-6.85, -5.85, -4.85):
        p.add_beveled_box_z(-0.98, -1.96, z_lug, 0.98, -1.74, z_lug + 0.56, 0.08, "polymer_fde")
    for z_slot in (-6.28, -5.28):
        p.add_box(-0.92, -1.84, z_slot, 0.92, -1.70, z_slot + 0.42, "cavity")
    # Rear sculpted beavertail tang sweep
    p.add_prism_x([
        (3.60, -1.42), (5.05, -1.18), (5.42, -0.52), (4.65, -0.34), (3.60, -0.34)
    ], -1.04, 1.04, "polymer_fde")
    # Contoured ergonomic grip with palm swell (multi-station swept chamfer)
    p.add_swept_chamfer_x([
        (0.58, 4.18, -0.40, 1.18),
        (0.88, 4.46, -1.75, 1.24),
        (1.06, 4.60, -3.05, 1.30),
        (1.22, 4.74, -4.35, 1.28),
        (1.42, 4.86, -5.55, 1.24),
        (1.62, 4.98, -6.54, 1.22),
    ], "polymer_fde", ch=0.28)
    # Recessed stippled dark rubber grip wrap panels (left & right palm swell)
    for side in (-1.0, 1.0):
        xs = (side * 1.18, side * 1.33)
        x0, x1 = min(xs), max(xs)
        p.add_prism_x([
            (1.45, -1.55), (3.85, -1.55), (4.35, -5.65), (1.95, -5.65)
        ], x0, x1, "rubber")
    # Frontstrap finger groove humps
    for fy, fz in ((-2.25, 0.72), (-3.55, 0.98), (-4.85, 1.24)):
        p.add_beveled_box_z(-0.82, fy - 0.34, fz - 0.14, 0.82, fy + 0.34, fz + 0.24, 0.14, "polymer_fde")
    # Dark rubber backstrap textured spine ribs
    for ry, rz in ((-2.10, 4.46), (-3.10, 4.58), (-4.10, 4.70), (-5.10, 4.82)):
        p.add_box(-0.78, ry - 0.16, rz - 0.08, 0.78, ry + 0.16, rz + 0.14, "rubber")
    # Flared beveled magwell collar + dark hollow interior lip
    p.add_beveled_box_z(-1.34, -6.68, 1.48, 1.34, -6.12, 5.04, 0.20, "phosphate")
    p.add_box(-1.04, -6.70, 1.78, 1.04, -6.30, 4.74, "cavity")
    # TRUE OPEN tactical trigger guard (hollow multi-segment loop)
    _add_open_loop_x(p, [
        (-3.28, -1.42),
        (-3.18, -3.18),
        (-2.82, -3.48),
        (0.62, -3.48),
        (0.96, -3.02),
        (1.08, -1.62),
    ], -0.44, 0.44, "polymer_fde", half_w=0.22)
    # Trigger guard front grip checkering face
    p.add_box(-0.40, -3.28, -3.42, 0.40, -1.66, -3.26, "phosphate")
    # Curved trigger shoe + center Glock-style safety blade inside the open loop
    _add_open_loop_x(p, [
        (-0.82, -1.35),
        (-0.72, -2.18),
        (-0.98, -2.86),
    ], -0.20, 0.20, "phosphate", half_w=0.14)
    p.add_box(-0.07, -2.56, -0.96, 0.07, -1.80, -0.68, "steel")
    # Takedown latch tabs (left & right), slide stop lever (left), mag release button (left)
    p.add_box(-1.36, -1.16, -2.75, 1.36, -0.82, -2.20, "phosphate")
    p.add_beveled_box_z(-1.42, -0.92, -0.35, -1.20, -0.52, 1.55, 0.06, "phosphate")
    p.add_box(-1.44, -0.96, 0.65, -1.24, -0.48, 1.48, "steel")
    p.add_beveled_box_z(-1.42, -2.55, 0.72, -1.16, -1.92, 1.58, 0.08, "phosphate")
    # Frame locking cross-pins (steel)
    for py, pz in ((-0.92, -1.55), (-0.98, 0.28), (-1.22, 3.68)):
        p.add_box(-1.29, py - 0.12, pz - 0.12, 1.29, py + 0.12, pz + 0.12, "steel")
    return p


def build_m45_frame() -> MeshPart:
    """MAREK M45 Classic 1911 full-steel frame: beavertail, skeletonized hammer, thumb safety, wood grips."""
    p = MeshPart("m45_frame")
    # Full-length blued-steel frame & classic long dust cover
    p.add_beveled_box_z(-1.20, -1.54, -7.42, 1.20, -0.35, 4.78, 0.22, "blued_steel")
    # Brushed steel machined frame flats (left & right heritage contrast)
    for side in (-1.0, 1.0):
        x0, x1 = (side * 1.18, side * 1.24) if side > 0 else (side * 1.24, side * 1.18)
        p.add_box(x0, -1.32, -5.25, x1, -0.54, 4.10, "steel")
    # Tapered scalloped 1911 dust cover nose + light tactical rail notch
    p.add_beveled_box_z(-0.98, -1.74, -7.30, 0.98, -1.46, -3.55, 0.16, "blued_steel")
    for z_lug in (-6.65, -5.45):
        p.add_beveled_box_z(-0.92, -1.90, z_lug, 0.92, -1.70, z_lug + 0.62, 0.08, "blued_steel")
    # Iconic swept extended BEAVERTAIL grip safety (rear tang curve)
    p.add_prism_x([
        (3.80, -1.72), (5.55, -1.45), (6.32, -0.68), (5.85, -0.28), (4.20, -0.34), (3.80, -0.34)
    ], -0.94, 0.94, "steel")
    # Grip safety pivot & raised memory bump
    p.add_beveled_box_z(-0.82, -2.55, 4.45, 0.82, -1.35, 5.20, 0.16, "steel")
    # Exposed SKELETONIZED 1911 cocked hammer (true open ring loop + checkered spur)
    _add_open_loop_x(p, [
        (3.92, 0.12),
        (4.85, 0.15),
        (5.48, 0.82),
        (5.05, 1.38),
        (4.25, 1.10),
        (3.92, 0.42),
    ], -0.28, 0.28, "steel", half_w=0.14)
    # Hammer spur checkering ribs
    for hz, hy in ((5.18, 1.28), (5.42, 1.48), (5.64, 1.66)):
        p.add_box(-0.30, hy - 0.10, hz - 0.10, 0.30, hy + 0.10, hz + 0.14, "phosphate")
    # Ambidextrous extended 1911 thumb safety paddles (left + right)
    for side in (-1.0, 1.0):
        xs = (side * 1.12, side * 1.46)
        x0, x1 = min(xs), max(xs)
        p.add_beveled_box_z(x0, -0.86, 2.72, x1, -0.44, 4.38, 0.08, "steel")
        p.add_box(x0, -0.68, 3.85, x1, -0.36, 4.42, "blued_steel")
    # Straighter classic 1911 steel grip chassis
    p.add_swept_chamfer_x([
        (0.75, 4.30, -0.40, 1.14),
        (1.05, 4.55, -2.50, 1.16),
        (1.38, 4.78, -4.60, 1.16),
        (1.66, 4.98, -6.54, 1.18),
    ], "blued_steel", ch=0.20)
    # Ribbed mainspring housing backstrap
    for my, mz in ((-2.25, 4.58), (-3.05, 4.66), (-3.85, 4.74), (-4.65, 4.82), (-5.45, 4.90), (-6.15, 4.96)):
        p.add_box(-0.76, my - 0.18, mz - 0.10, 0.76, my + 0.18, mz + 0.14, "phosphate")
    # Classic chamfered ROSEWOOD/WALNUT grip panels + 4 brass/steel slotted grip screws
    for side in (-1.0, 1.0):
        in_x = side * 1.12
        out_x = side * 1.38
        x0, x1 = min(in_x, out_x), max(in_x, out_x)
        p.add_prism_x([
            (1.18, -1.25), (4.22, -1.25), (4.76, -6.02), (1.76, -6.02)
        ], x0, x1, "wood")
        # Beveled crown outer face on wood grip panel
        cx0, cx1 = min(side * 1.34, side * 1.44), max(side * 1.34, side * 1.44)
        p.add_prism_x([
            (1.42, -1.55), (3.98, -1.55), (4.48, -5.72), (2.02, -5.72)
        ], cx0, cx1, "wood")
        # 2 machined brass grip screw bushings per side
        sx0, sx1 = min(side * 1.40, side * 1.49), max(side * 1.40, side * 1.49)
        for sy, sz in ((-2.28, 2.86), (-5.06, 3.24)):
            p.add_box(sx0, sy - 0.24, sz - 0.24, sx1, sy + 0.24, sz + 0.24, "brass")
            p.add_box(sx0, sy - 0.05, sz - 0.20, sx1, sy + 0.05, sz + 0.20, "cavity")
    # Flared brushed-steel 1911 magwell funnel collar
    p.add_beveled_box_z(-1.34, -6.68, 1.48, 1.34, -6.16, 5.04, 0.22, "steel")
    p.add_box(-1.02, -6.70, 1.78, 1.02, -6.32, 4.74, "cavity")
    # TRUE OPEN classic rounded 1911 trigger guard (hollow 6-segment loop)
    _add_open_loop_x(p, [
        (-3.20, -1.42),
        (-3.16, -2.72),
        (-2.60, -3.40),
        (0.28, -3.46),
        (0.92, -2.92),
        (1.06, -1.55),
    ], -0.40, 0.40, "blued_steel", half_w=0.20)
    # Match skeletonized brushed-steel 1911 trigger shoe inside open loop
    p.add_beveled_box_z(-0.22, -2.96, -1.08, 0.22, -1.36, -0.78, 0.05, "steel")
    for ty in (-1.78, -2.26, -2.68):
        p.add_box(-0.24, ty - 0.10, -1.02, 0.24, ty + 0.10, -0.84, "cavity")
    # Long 1911 slide stop lever + round checkered mag release button + steel frame pins
    p.add_beveled_box_z(-1.40, -0.98, -1.95, -1.16, -0.58, 1.25, 0.06, "steel")
    p.add_box(-1.44, -1.02, 0.55, -1.20, -0.52, 1.18, "blued_steel")
    p.add_beveled_box_z(-1.40, -2.52, 0.68, -1.14, -1.94, 1.30, 0.10, "steel")
    for py, pz in ((-0.92, -1.35), (-0.98, 2.25), (-1.22, 3.85)):
        p.add_box(-1.28, py - 0.11, pz - 0.11, 1.28, py + 0.11, pz + 0.11, "steel")
    return p


def build_m9c_slide() -> MeshPart:
    """Detailed chamfered bevel-top steel slide: front/rear serrations, ejection port, 3-dot sights."""
    p = MeshPart("m9c_slide")
    # Main slide body (lower vertical walls + beveled upper chamfer deck)
    p.add_beveled_box_z(-1.34, 0.0, -7.84, 1.34, 1.32, 3.58, 0.16, "blued_steel")
    p.add_prism_z([
        (-1.34, 1.20), (1.34, 1.20),
        (1.06, 1.90), (-1.06, 1.90),
    ], -7.84, 3.58, "blued_steel")
    # Rear flat slide backplate (phosphate contrast)
    p.add_beveled_box_z(-1.08, 0.18, 3.48, 1.08, 1.72, 3.62, 0.12, "phosphate")
    # Front cocking serrations (4 crisp recessed grooves)
    for z in (-6.52, -5.96, -5.40, -4.84):
        p.add_box(-1.37, 0.22, z, -1.24, 1.24, z + 0.22, "cavity")
        p.add_box(1.24, 0.22, z, 1.37, 1.24, z + 0.22, "cavity")
    # Subtle 1911 slide front rounding/scallop cuts near muzzle (recoil-spring channel scallops)
    p.add_prism_z([
        (-1.30, 1.18), (1.30, 1.18),
        (0.92, 1.94), (-0.92, 1.94),
    ], -7.90, -6.58, "blued_steel")
    for side in (-1.0, 1.0):
        sx0, sx1 = min(side * 1.18, side * 1.36), max(side * 1.18, side * 1.36)
        # Angled scallop relief strip along lower front flank near muzzle
        p.add_box(sx0, 0.04, -7.82, sx1, 0.36, -6.68, "cavity")
        p.add_box(sx0, 0.32, -7.80, sx1, 0.48, -6.72, "steel")
    # Rear cocking serrations (6 crisp recessed grooves)
    for z in (0.62, 1.08, 1.54, 2.00, 2.46, 2.92):
        p.add_box(-1.37, 0.22, z, -1.24, 1.24, z + 0.20, "cavity")
        p.add_box(1.24, 0.22, z, 1.37, 1.24, z + 0.20, "cavity")
    # Lowered/recessed ejection port with thin dark frame & gleaming proud steel barrel hood
    p.add_box(1.16, 0.78, -3.52, 1.36, 1.88, -0.34, "cavity")
    p.add_beveled_box_z(-0.28, 0.92, -3.34, 1.38, 1.92, -0.52, 0.08, "steel")
    # External extractor claw strip along right rear of ejection port
    p.add_beveled_box_z(1.22, 0.94, -0.36, 1.39, 1.28, 1.10, 0.05, "steel")
    p.add_box(1.28, 1.06, -0.32, 1.40, 1.16, 0.05, "cavity")
    # Crisp U-notch 3-dot rear sight + front blade sight with bright amber dot
    _add_notched_rear_sight(p, y_base=1.88, z0=2.58, z1=3.34, outer_hw=0.78, notch_hw=0.26,
                            height=0.34, body_mat="phosphate", dot_mat="steel", dot_inset_y=0.14)
    _add_front_blade_sight(p, y_base=1.88, z0=-7.52, z1=-6.82, hw=0.18, height=0.32,
                           body_mat="phosphate", dot_mat="amber")
    return p


def build_m9c_barrel() -> MeshPart:
    p = MeshPart("m9c_barrel")
    # Chamber lug block seated under ejection port
    p.add_beveled_box_z(-0.56, -0.48, -1.65, 0.56, 0.54, 0.88, 0.14, "steel")
    # 16-sided machined steel barrel tube with dark recessed muzzle bore crown
    p.add_oct_cyl_z(0.0, 0.0, -7.48, -1.60, 0.54, 0.54, "steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    # Polished muzzle crown collar ring
    p.add_oct_cyl_z(0.0, 0.0, -7.50, -7.24, 0.56, 0.56, "steel", segs=16, cap0=False, cap1=False)
    return p


def build_m9c_magazine() -> MeshPart:
    p = MeshPart("m9c_magazine")
    p.add_swept_chamfer_x([
        (-1.42, 1.32, 4.98, 0.96),
        (-2.12, 1.12, -0.52, 1.02),
    ], "blued_steel", ch=0.16)
    # Contoured extended polymer/rubber baseplate bumper
    p.add_swept_chamfer_x([
        (-2.36, 1.66, -0.52, 1.24),
        (-2.36, 1.66, -1.14, 1.24),
    ], "rubber", ch=0.18)
    p.add_box(-0.78, -1.16, -2.02, 0.78, -1.06, 1.32, "phosphate")
    return p


def build_m45_magazine() -> MeshPart:
    p = MeshPart("m45_magazine")
    p.add_swept_chamfer_x([
        (-1.38, 1.28, 4.98, 0.88),
        (-2.08, 1.08, -0.50, 0.94),
    ], "steel", ch=0.14)
    # Classic thick rubber slam-pad bumper baseplate
    p.add_swept_chamfer_x([
        (-2.34, 1.62, -0.50, 1.20),
        (-2.34, 1.62, -1.14, 1.20),
    ], "rubber", ch=0.18)
    p.add_box(-0.72, -1.16, -1.94, 0.72, -1.04, 1.24, "brass")
    return p


def build_m9c_magazine_long() -> MeshPart:
    """Sleek parallel-walled 33-round 9x19mm extended stick magazine (shared by m9c & k9)."""
    p = MeshPart("m9c_magazine_long")
    # Constant front-to-back depth (~2.30) sweeping smoothly rearward along the grip angle
    p.add_swept_chamfer_x([
        (-1.26, 1.04, 4.98, 0.88),
        (-0.84, 1.46, 1.60, 0.88),
        (-0.42, 1.88, -1.78, 0.88),
        (-0.02, 2.28, -4.82, 0.88),
    ], "blued_steel", ch=0.14)
    # Subtle side reinforcing ribs / witness strip for authentic extended 9mm stick-mag look
    for y_rib in (0.40, -1.00, -2.40, -3.80):
        t = (4.98 - y_rib) / (4.98 - (-4.82))
        z0 = -1.26 + t * (1.24)
        z1 = 1.04 + t * (1.24)
        p.add_beveled_box_z(-0.92, y_rib - 0.14, z0 + 0.18, 0.92, y_rib + 0.14, z1 - 0.18, 0.05, "phosphate")
    # Recessed lower steel collar + slim rubberized baseplate bumper (no bell-bottom flare!)
    p.add_swept_chamfer_x([
        (-0.06, 2.32, -4.78, 0.94),
        (0.02, 2.40, -5.08, 0.94),
    ], "phosphate", ch=0.12)
    p.add_swept_chamfer_x([
        (-0.10, 2.46, -5.04, 1.02),
        (-0.06, 2.50, -5.44, 1.02),
    ], "rubber", ch=0.14)
    return p


def build_lm92_frame() -> MeshPart:
    """LONGMEN LM-92 sleek modern tactical polymer service pistol frame."""
    p = MeshPart("lm92_frame")
    # Sculpted angular polymer lower chassis + angled dust cover
    p.add_beveled_box_z(-1.32, -1.68, -5.72, 1.32, -0.35, 5.32, 0.26, "phosphate")
    # Front tapered underbarrel rail spine + 2 Picatinny cross-lugs
    p.add_beveled_box_z(-1.08, -1.88, -5.58, 1.08, -1.58, -3.05, 0.14, "phosphate")
    for z_lug in (-5.20, -4.18):
        p.add_beveled_box_z(-1.02, -2.04, z_lug, 1.02, -1.84, z_lug + 0.56, 0.08, "gunmetal")
    p.add_box(-0.96, -1.94, -4.60, 0.96, -1.80, -4.22, "cavity")
    # Exposed steel slide rail inserts
    for side in (-1.0, 1.0):
        x0, x1 = min(side * 1.24, side * 1.36), max(side * 1.24, side * 1.36)
        p.add_box(x0, -0.50, -4.20, x1, -0.34, -2.40, "steel")
        p.add_box(x0, -0.50, 2.10, x1, -0.34, 4.10, "steel")
    # Sculpted rear tang & thumb-rest index ledges
    p.add_prism_x([
        (4.10, -1.52), (5.52, -1.25), (5.76, -0.56), (5.05, -0.34), (4.10, -0.34)
    ], -1.12, 1.12, "phosphate")
    # Ergonomic swept polymer grip with subtle OD-green/rubber side panels
    p.add_swept_chamfer_x([
        (0.82, 4.46, -0.44, 1.24),
        (1.06, 4.68, -2.10, 1.30),
        (1.28, 4.86, -3.80, 1.34),
        (1.52, 5.06, -5.50, 1.30),
        (1.80, 5.32, -7.28, 1.28),
    ], "phosphate", ch=0.28)
    for side in (-1.0, 1.0):
        xs = (side * 1.22, side * 1.37)
        x0, x1 = min(xs), max(xs)
        p.add_prism_x([
            (1.62, -1.75), (4.22, -1.75), (4.76, -6.28), (2.22, -6.28)
        ], x0, x1, "rubber")
    # Frontstrap traction grooves + rear backstrap ribs
    for fy, fz in ((-2.45, 1.02), (-3.85, 1.24), (-5.25, 1.46)):
        p.add_beveled_box_z(-0.88, fy - 0.30, fz - 0.14, 0.88, fy + 0.30, fz + 0.20, 0.12, "gunmetal")
    for ry, rz in ((-2.25, 4.70), (-3.25, 4.82), (-4.25, 4.94), (-5.25, 5.06), (-6.25, 5.18)):
        p.add_box(-0.82, ry - 0.16, rz - 0.08, 0.82, ry + 0.16, rz + 0.14, "rubber")
    # Flared gunmetal magwell collar
    p.add_beveled_box_z(-1.42, -7.42, 1.66, 1.42, -6.92, 5.40, 0.22, "gunmetal")
    p.add_box(-1.08, -7.44, 1.98, 1.08, -7.08, 5.10, "cavity")
    # TRUE OPEN angled tactical trigger guard (hollow 5-segment loop)
    _add_open_loop_x(p, [
        (-2.88, -1.56),
        (-2.72, -3.28),
        (-2.22, -3.62),
        (0.76, -3.62),
        (1.18, -3.12),
        (1.30, -1.68),
    ], -0.46, 0.46, "phosphate", half_w=0.22)
    # Curved steel trigger shoe inside open loop
    _add_open_loop_x(p, [
        (-0.62, -1.48),
        (-0.48, -2.35),
        (-0.78, -3.02),
    ], -0.22, 0.22, "steel", half_w=0.14)
    # Ambidextrous controls (takedown tabs, slide catch, safety/decocker, mag release)
    p.add_box(-1.44, -1.24, -2.55, 1.44, -0.88, -1.98, "gunmetal")
    for side in (-1.0, 1.0):
        xs = (side * 1.24, side * 1.48)
        x0, x1 = min(xs), max(xs)
        p.add_beveled_box_z(x0, -0.96, -0.30, x1, -0.54, 1.45, 0.06, "steel")
        p.add_beveled_box_z(x0, -0.98, 2.75, x1, -0.52, 4.10, 0.07, "gunmetal")
    p.add_beveled_box_z(-1.46, -2.62, 0.90, -1.18, -1.98, 1.72, 0.08, "steel")
    return p


def build_lm92_slide() -> MeshPart:
    """Aggressive beveled gunmetal slide with lightening cuts, angled serrations & contrast sights."""
    p = MeshPart("lm92_slide")
    # Trapezoidal aggressive modern slide body
    p.add_beveled_box_z(-1.46, 0.0, -6.32, 1.46, 1.38, 3.88, 0.20, "gunmetal")
    p.add_prism_z([
        (-1.46, 1.26), (1.46, 1.26),
        (1.12, 2.08), (-1.12, 2.08),
    ], -6.32, 3.88, "gunmetal")
    # Forward slide lightening cuts exposing machined steel barrel flanks
    for side in (-1.0, 1.0):
        xs = (side * 1.44, side * 1.48)
        x0, x1 = min(xs), max(xs)
        p.add_box(x0, 0.44, -5.28, x1, 1.12, -3.65, "cavity")
        ix0, ix1 = min(side * 1.46, side * 1.50), max(side * 1.46, side * 1.50)
        p.add_box(ix0, 0.54, -5.12, ix1, 1.02, -3.82, "steel")
    # Rear aggressive cocking serrations (5 deep grooves per side)
    for z in (0.72, 1.24, 1.76, 2.28, 2.80):
        p.add_box(-1.49, 0.24, z, -1.32, 1.34, z + 0.22, "cavity")
        p.add_box(1.32, 0.24, z, 1.49, 1.34, z + 0.22, "cavity")
    # Recessed ejection port + gleaming proud steel barrel hood + amber loaded-chamber indicator
    p.add_box(1.20, 0.80, -3.18, 1.48, 2.04, -0.24, "cavity")
    p.add_beveled_box_z(-0.34, 0.96, -3.00, 1.50, 2.10, -0.42, 0.08, "steel")
    p.add_box(1.26, 1.02, -0.26, 1.50, 1.32, 0.92, "steel")
    p.add_box(-0.22, 2.02, -0.28, 0.22, 2.16, 0.08, "amber")
    # Subtle rear slide cap & bobbed hammer peak
    p.add_beveled_box_z(-1.14, 0.20, 3.78, 1.14, 1.82, 3.92, 0.14, "phosphate")
    p.add_box(-0.28, 0.55, 3.84, 0.28, 1.36, 4.18, "steel")
    # Raised contrast U-notch rear sight + front amber dot blade sight
    _add_notched_rear_sight(p, y_base=2.06, z0=2.94, z1=3.70, outer_hw=0.80, notch_hw=0.28,
                            height=0.36, body_mat="phosphate", dot_mat="steel", dot_inset_y=0.14)
    _add_front_blade_sight(p, y_base=2.06, z0=-6.06, z1=-5.32, hw=0.19, height=0.34,
                           body_mat="phosphate", dot_mat="amber")
    return p


def build_lm92_barrel() -> MeshPart:
    p = MeshPart("lm92_barrel")
    p.add_beveled_box_z(-0.60, -0.52, -1.50, 0.60, 0.58, 0.88, 0.14, "steel")
    p.add_oct_cyl_z(0.0, 0.0, -6.58, -1.45, 0.57, 0.57, "steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -6.60, -6.32, 0.60, 0.60, "steel", segs=16, cap0=False, cap1=False)
    return p


def build_lm92_magazine() -> MeshPart:
    p = MeshPart("lm92_magazine")
    p.add_swept_chamfer_x([
        (-1.42, 1.32, 5.36, 1.00),
        (-2.18, 1.78, -0.68, 1.06),
    ], "phosphate", ch=0.16)
    p.add_swept_chamfer_x([
        (-2.30, 1.94, -0.66, 1.30),
        (-2.30, 1.94, -1.22, 1.30),
    ], "rubber", ch=0.18)
    p.add_box(-0.82, -1.24, -1.96, 0.82, -1.14, 1.62, "gunmetal")
    return p


def build_lm92_magazine_long() -> MeshPart:
    p = MeshPart("lm92_magazine_long")
    p.add_swept_chamfer_x([
        (-1.42, 1.32, 5.36, 1.00),
        (-2.24, 2.26, -2.52, 1.06),
    ], "phosphate", ch=0.16)
    p.add_swept_chamfer_x([
        (-2.32, 2.38, -2.50, 1.30),
        (-2.32, 2.38, -3.06, 1.30),
    ], "rubber", ch=0.18)
    return p


# =============================================================================
# MAREK R6 (.357 Magnum Revolver — 0.000 barrel seam, deep-fluted cylinder, sculpted grip)
# =============================================================================

def build_r6_frame() -> MeshPart:
    """Iconic revolver frame with continuous solid front bridge (0.000 barrel gap!),
    crane hinge, standing breech, thumb latch, spur hammer, adjustable sights & open trigger guard."""
    p = MeshPart("r6_frame")
    # Solid continuous TOP STRAP bridging front post to rear standing breech
    p.add_beveled_box_z(-1.14, 1.06, -0.96, 1.14, 1.96, 4.98, 0.24, "blued_steel")
    # Sight channel rib recess along top strap
    p.add_box(-0.44, 1.88, -0.62, 0.44, 2.00, 3.82, "cavity")
    # Solid continuous BOTTOM STRAP beneath cylinder window
    p.add_beveled_box_z(-1.14, -2.88, -0.96, 1.14, -2.20, 4.98, 0.22, "blued_steel")
    # *** SOLID FRONT FRAME POST / BARREL BRIDGE (FIXES FLOATING BARREL SEAM!) ***
    # Barrel sits at world z = -0.90 + 0.10 = -0.80. Overlapping post z = -1.04..0.08 locks it flush!
    p.add_beveled_box_z(-1.14, -2.62, -1.04, 1.14, 1.92, 0.08, 0.26, "blued_steel")
    # Circular forcing cone collar sealing barrel root to cylinder window gap
    p.add_oct_cyl_z(0.0, 0.0, -1.16, 0.14, 0.96, 0.98, "blued_steel", segs=16, cap0=True, cap1=True)
    # Crane / yoke hinge knuckle & pivot pin on left bottom corner
    p.add_beveled_box_z(-1.26, -2.64, -0.92, -0.18, -1.42, 0.24, 0.16, "blued_steel")
    p.add_oct_cyl_z(-0.74, -2.02, -1.06, 0.30, 0.24, 0.24, "steel", segs=12, cap0=True, cap1=True)
    # Rear recoil shield / standing breech (wide sculpted silhouette)
    p.add_beveled_box_z(-1.50, -2.78, 3.96, 1.50, 1.62, 5.98, 0.42, "blued_steel")
    p.add_beveled_box_z(-1.18, -2.92, 5.32, 1.18, 1.24, 6.82, 0.32, "blued_steel")
    # Sculpted curved frame heel transition into grip socket [0, -2.7, 6.0]
    p.add_prism_x([
        (4.10, -2.86), (6.52, -2.92), (7.12, -2.05), (6.65, -0.82), (4.10, -0.60)
    ], -1.12, 1.12, "blued_steel")
    # Left-side checkered cylinder release thumb latch
    p.add_beveled_box_z(-1.66, -0.94, 4.30, -1.34, -0.22, 5.58, 0.08, "steel")
    for lz in (4.54, 4.82, 5.10, 5.36):
        p.add_box(-1.68, -0.86, lz, -1.58, -0.30, lz + 0.10, "cavity")
    # Sideplate screws (machined steel)
    for sy, sz in ((-1.85, 4.55), (-0.42, 4.78), (-2.12, 2.25)):
        p.add_box(-1.53, sy - 0.15, sz - 0.15, 1.53, sy + 0.15, sz + 0.15, "steel")
    # Also ensure recessed top strap channel doesn't float; keep it crisp above cylinder
    p.add_box(-0.44, 1.92, -0.62, 0.44, 1.99, 3.82, "cavity")
    # Exposed curved SPUR HAMMER (built from convex segments + checkered thumb spur)
    _add_open_loop_x(p, [
        (5.05, 0.42),
        (5.88, 0.88),
        (6.72, 1.48),
        (7.52, 1.88),
    ], -0.32, 0.32, "steel", half_w=0.26)
    for hz, hy in ((6.82, 1.72), (7.16, 1.90), (7.48, 2.04)):
        p.add_box(-0.34, hy - 0.08, hz - 0.09, 0.34, hy + 0.08, hz + 0.09, "cavity")
    # Adjustable U-notch rear target sight
    _add_notched_rear_sight(p, y_base=1.94, z0=3.92, z1=4.84, outer_hw=0.80, notch_hw=0.26,
                            height=0.38, body_mat="phosphate", dot_mat="steel", dot_inset_y=0.15)
    # TRUE OPEN curved revolver trigger guard (smooth hollow 6-segment loop)
    _add_open_loop_x(p, [
        (0.28, -2.68),
        (0.42, -4.16),
        (1.02, -4.78),
        (3.48, -4.78),
        (4.24, -4.08),
        (4.36, -2.62),
    ], -0.38, 0.38, "blued_steel", half_w=0.20)
    # Curved double-action trigger shoe inside the open trigger guard loop
    _add_open_loop_x(p, [
        (2.42, -2.58),
        (2.26, -3.48),
        (2.58, -4.22),
    ], -0.18, 0.18, "steel", half_w=0.14)
    return p


def build_r6_cylinder() -> MeshPart:
    """Deep-fluted 6-chamber revolver cylinder with front bores & rear brass cartridge rims."""
    import math
    p = MeshPart("r6_cylinder")
    # Inner solid fluted core
    p.add_oct_cyl_z(0.0, 0.0, -0.02, 3.84, 1.24, 1.24, "blued_steel", segs=18, cap0=True, cap1=True)
    # Rear & front full-diameter rims framing the flutes
    p.add_oct_cyl_z(0.0, 0.0, 3.30, 3.84, 1.56, 1.56, "blued_steel", segs=18, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, 0.0, -0.02, 0.56, 1.54, 1.54, "blued_steel", segs=18, cap0=True, cap1=True)
    # 6 sculpted thick outer ribs between chambers creating REAL deep flutes
    for i in range(6):
        ang = math.radians(i * 60.0)
        rx, ry = math.cos(ang) * 1.18, math.sin(ang) * 1.18
        p.add_oct_cyl_z(rx, ry, 0.42, 3.42, 0.38, 0.38, "blued_steel", segs=10, cap0=True, cap1=True)
    # Center stainless cylinder axis pin protruding front & back
    p.add_oct_cyl_z(0.0, 0.0, -0.20, 3.96, 0.24, 0.24, "steel", segs=12, cap0=True, cap1=True)
    # 6 chambers: dark front bores + rear brass .357 cartridge rims + silver primers
    for i in range(6):
        ang = math.radians(i * 60.0 + 30.0)
        cx, cy = math.cos(ang) * 0.88, math.sin(ang) * 0.88
        p.add_oct_cyl_z(cx, cy, -0.06, 0.04, 0.34, 0.34, "cavity", segs=12, cap0=True, cap1=False)
        p.add_oct_cyl_z(cx, cy, 3.82, 3.89, 0.38, 0.38, "brass", segs=12, cap0=False, cap1=True)
        p.add_oct_cyl_z(cx, cy, 3.88, 3.91, 0.14, 0.14, "steel", segs=8, cap0=False, cap1=True)
    return p


def build_r6_cylinder_heavy() -> MeshPart:
    """Heavy unfluted target cylinder with chamfered nose & 6 brass cartridge rims."""
    import math
    p = MeshPart("r6_cylinder_heavy")
    p.add_oct_cyl_z(0.0, 0.0, -0.02, 3.84, 1.56, 1.56, "blued_steel", segs=18, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, 0.0, -0.20, 3.96, 0.24, 0.24, "steel", segs=8, cap0=True, cap1=True)
    for i in range(6):
        ang = math.radians(i * 60.0 + 30.0)
        cx, cy = math.cos(ang) * 0.88, math.sin(ang) * 0.88
        p.add_oct_cyl_z(cx, cy, -0.06, 0.04, 0.34, 0.34, "cavity", segs=8, cap0=True, cap1=False)
        p.add_oct_cyl_z(cx, cy, 3.82, 3.89, 0.38, 0.38, "brass", segs=8, cap0=False, cap1=True)
        p.add_oct_cyl_z(cx, cy, 3.88, 3.91, 0.14, 0.14, "steel", segs=6, cap0=False, cap1=True)
    return p


def _build_r6_barrel_common(name: str, muzzle_z: float, vented: bool = True) -> MeshPart:
    """Shared detailed revolver barrel: flush frame overlap, full underlug, ejector rod,
    crowned recessed bore, ventilated top rib & crisp proportional front ramp sight."""
    p = MeshPart(name)
    # Main 16-sided barrel tube extending slightly back (+0.18) to seat FLUSH inside frame post
    p.add_oct_cyl_z(0.0, 0.0, muzzle_z, 0.18, 0.80, 0.84, "blued_steel", segs=16, cap0=True, cap1=True, lens_cap0="cavity")
    # Machined steel recessed muzzle crown ring
    p.add_oct_cyl_z(0.0, 0.0, muzzle_z - 0.03, muzzle_z + 0.22, 0.82, 0.82, "steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, muzzle_z - 0.04, muzzle_z + 0.06, 0.44, 0.44, "cavity", segs=12, cap0=True, cap1=False)
    # Sculpted full underlug shroud beneath barrel
    p.add_beveled_box_z(-0.56, -1.68, muzzle_z + 0.14, 0.56, -0.36, 0.18, 0.16, "blued_steel")
    # Exposed steel ejector rod + knurled tip peeking from front of underlug
    rod_z0 = min(muzzle_z + 0.45, -1.6)
    p.add_oct_cyl_z(0.0, -1.16, rod_z0, 0.16, 0.20, 0.20, "steel", segs=12, cap0=True, cap1=True)
    # Top sight rib (ventilated with real open pillars on medium/long)
    rib_top = 1.24 if vented else 1.06
    p.add_beveled_box_z(-0.36, rib_top - 0.28, muzzle_z + 0.10, 0.36, rib_top, 0.18, 0.08, "blued_steel")
    if vented:
        length = abs(muzzle_z)
        n_vents = 2 if length < 8.0 else 4
        step = (length - 1.2) / n_vents
        for i in range(n_vents + 1):
            pz = -0.35 - i * step
            p.add_box(-0.30, 0.62, pz - 0.28, 0.30, rib_top - 0.22, pz + 0.28, "blued_steel")
    else:
        p.add_box(-0.32, 0.60, muzzle_z + 0.18, 0.32, rib_top - 0.22, 0.16, "blued_steel")
    # Properly proportioned LOW crisp front ramp sight with small amber fiber-optic dot!
    _add_front_blade_sight(p, y_base=rib_top - 0.02, z0=muzzle_z + 0.18, z1=muzzle_z + 1.18,
                           hw=0.16, height=0.38, body_mat="phosphate", dot_mat="amber")
    return p


def build_r6_barrel_short() -> MeshPart:
    return _build_r6_barrel_common("r6_barrel_short", -4.29, vented=False)


def build_r6_barrel_medium() -> MeshPart:
    return _build_r6_barrel_common("r6_barrel_medium", -6.83, vented=True)


def build_r6_barrel_long() -> MeshPart:
    return _build_r6_barrel_common("r6_barrel_long", -10.22, vented=True)


def _build_r6_grip_common(name: str, mat: str) -> MeshPart:
    """True contoured rounded-backstrap revolver grip with flared butt, gentle S-curve
    palm swell, sculpted finger grooves, recessed brass oval medallions & screw heads."""
    p = MeshPart(name)
    # Dramatic sculpted S-curve with flared heel butt & rounded ergonomic backstrap
    p.add_swept_chamfer_x([
        (-1.22, 1.48, 0.78, 0.94),   # slim frame-heel neck
        (-1.02, 1.82, -0.18, 1.06),  # upper shoulder
        (-0.86, 2.24, -1.25, 1.24),  # generous mid palm swell
        (-0.74, 2.66, -2.35, 1.34),  # widest ergonomic swell
        (-0.52, 2.98, -3.55, 1.28),  # gentle waist pinch
        (-0.22, 3.24, -4.68, 1.22),  # sweeping lower curve
        (0.18, 3.68, -5.68, 1.28),   # flared revolver butt approach
        (0.58, 3.96, -6.24, 1.32),   # flared butt heel
    ], mat, ch=0.40)
    # Rounded palm-swell cheek contours (left & right)
    for side in (-1.0, 1.0):
        x0, x1 = min(side * 1.16, side * 1.36), max(side * 1.16, side * 1.36)
        p.add_prism_x([
            (-0.45, -1.10), (1.95, -1.10), (2.72, -4.85), (0.35, -4.85),
        ], x0, x1, mat)
    # 3 sculpted front finger-groove humps following the frontstrap curve
    for gy, gz in ((-1.32, -0.86), (-2.58, -0.68), (-3.82, -0.44)):
        p.add_beveled_box_z(-0.72, gy - 0.30, gz - 0.16, 0.72, gy + 0.30, gz + 0.24, 0.20, mat)
    # Contoured blued-steel rounded backstrap spine hugging the rear curve
    _add_open_loop_x(p, [
        (1.42, 0.74),
        (2.12, -1.18),
        (2.74, -2.85),
        (3.26, -4.68),
        (3.92, -6.16),
    ], -0.42, 0.42, "blued_steel", half_w=0.14)
    # Beveled flared butt cap
    p.add_beveled_box_z(-1.24, -6.34, 0.54, 1.24, -6.08, 3.98, 0.24, "blued_steel")
    # Recessed brass oval medallions (dark ring border + brass oval) & crisp slotted grip screws
    for side in (-1.0, 1.0):
        rx0, rx1 = min(side * 1.20, side * 1.37), max(side * 1.20, side * 1.37)
        p.add_beveled_box_z(rx0, -1.96, 0.36, rx1, -1.16, 1.16, 0.18, "cavity")
        mx0, mx1 = min(side * 1.24, side * 1.40), max(side * 1.24, side * 1.40)
        p.add_beveled_box_z(mx0, -1.86, 0.46, mx1, -1.26, 1.06, 0.15, "brass")
        sx0, sx1 = min(side * 1.22, side * 1.39), max(side * 1.22, side * 1.39)
        p.add_box(sx0, -4.18, 1.08, sx1, -3.72, 1.54, "steel")
        p.add_box(sx0, -3.99, 1.14, sx1, -3.91, 1.48, "cavity")
    return p


def build_r6_grip_wood() -> MeshPart:
    return _build_r6_grip_common("r6_grip_wood", "wood")


def build_r6_grip_rubber() -> MeshPart:
    return _build_r6_grip_common("r6_grip_rubber", "rubber")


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
    {"id": "m9c",   "brand": "MAREK",   "name": "M9C",    "caliber": "9\u00d719mm",    "build": "m9c",   "budget_tris": 2200},
    {"id": "lm92",  "brand": "LONGMEN", "name": "LM-92",  "caliber": "5.8\u00d721mm",  "build": "lm92",  "budget_tris": 2200},
    {"id": "m45",   "brand": "MAREK",   "name": "M45",    "caliber": ".45 ACP",        "build": "m45",   "budget_tris": 2200},
    {"id": "r6",    "brand": "MAREK",   "name": "R6",     "caliber": ".357 Magnum",    "build": "r6",    "budget_tris": 2600},
]
