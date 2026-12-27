"""Phase B — Register 14 new calibers from scripts/guns/templates/.

Excludes autocannon and grenade launcher.
Generates data/oa/round/*.json, updates data/oa/rounds.json, creates reframed
128x128 round & ammo box icons (<=100x100 bbox, 0 clipped), flat models, items,
and lang keys.
"""
from __future__ import annotations

import pathlib
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from obj_pipeline.expansion.engine import register_new_calibers


def _usual_pierce(dmg: float, pen: float) -> int:
    return max(1, int(round(0.4 + 3.6 * pen + 0.11 * min(dmg, 13.0))))


def _rifle_kinds(dmg: float, speed: float, pen: float, pierce: int, drag: float, tracer_hex: str = "#FF7A30") -> dict:
    ap_d = round(dmg * 0.88, 1)
    ap_p = min(0.98, round(pen + 0.35, 2))
    jhp_d = round(dmg * 1.35, 1)
    jhp_p = max(0.05, round(pen * 0.25, 2))
    sub_d = round(dmg * 1.12, 1)
    sub_p = round(pen * 0.65, 2)
    return {
        "fmj": ("FMJ", dict(damage=dmg, speed=speed, penetration=pen, pierce=_usual_pierce(dmg, pen), drag=drag)),
        "ap": ("AP", dict(damage=ap_d, speed=speed, penetration=ap_p, pierce=_usual_pierce(ap_d, ap_p), drag=drag, velocity=1.04, recoil=1.08, heat=1.35, wear=1.35)),
        "jhp": ("JHP", dict(damage=jhp_d, speed=speed, penetration=jhp_p, pierce=_usual_pierce(jhp_d, jhp_p), drag=round(drag * 1.2, 4))),
        "subsonic": ("Subsonic", dict(damage=sub_d, speed=speed, penetration=sub_p, pierce=_usual_pierce(sub_d, sub_p), drag=round(drag * 0.8, 4), velocity=0.72, recoil=0.78, noise=0.40)),
        "tracer": ("Tracer", dict(damage=dmg, speed=speed, penetration=pen, pierce=_usual_pierce(dmg, pen), drag=drag, heat=1.1, tracer=tracer_hex)),
    }


def _pistol_kinds(dmg: float, speed: float, pen: float, pierce: int, drag: float) -> dict:
    jhp_d = round(dmg * 1.38, 1)
    jhp_p = max(0.04, round(pen * 0.3, 2))
    ap_d = round(dmg * 0.86, 1)
    ap_p = min(0.9, round(pen + 0.4, 2))
    sub_d = round(dmg * 1.15, 1)
    sub_p = round(pen * 0.72, 2)
    return {
        "fmj": ("FMJ", dict(damage=dmg, speed=speed, penetration=pen, pierce=_usual_pierce(dmg, pen), drag=drag)),
        "jhp": ("JHP", dict(damage=jhp_d, speed=speed, penetration=jhp_p, pierce=_usual_pierce(jhp_d, jhp_p), drag=round(drag * 1.15, 4))),
        "ap": ("AP", dict(damage=ap_d, speed=speed, penetration=ap_p, pierce=_usual_pierce(ap_d, ap_p), drag=drag, velocity=1.08, recoil=1.1, heat=1.3, wear=1.3)),
        "subsonic": ("Subsonic", dict(damage=sub_d, speed=speed, penetration=sub_p, pierce=_usual_pierce(sub_d, sub_p), drag=round(drag * 0.85, 4), velocity=0.78, recoil=0.82, noise=0.48)),
        "tracer": ("Tracer", dict(damage=dmg, speed=speed, penetration=pen, pierce=_usual_pierce(dmg, pen), drag=drag, heat=1.1, tracer="#FF7A30")),
    }


def _shotgun_kinds(buck_dmg: float, buck_pellets: int, slug_dmg: float, speed: float) -> dict:
    b4_d = round(buck_dmg * 0.52, 1)
    ap_d = round(slug_dmg * 0.78, 1)
    return {
        "buck": ("Buckshot", dict(damage=buck_dmg, speed=speed, penetration=0.16, pierce=_usual_pierce(buck_dmg, 0.16), drag=0.006, pellets=buck_pellets, spread=135)),
        "buck4": ("No. 4 Buck", dict(damage=b4_d, speed=speed, penetration=0.08, pierce=_usual_pierce(b4_d, 0.08), drag=0.009, pellets=max(6, buck_pellets * 2), spread=195)),
        "bird": ("Birdshot", dict(damage=0.7, speed=speed, penetration=0.0, pierce=_usual_pierce(0.7, 0.0), drag=0.016, recoil=0.72, noise=0.9, heat=0.8, pellets=min(40, buck_pellets * 3), spread=310)),
        "slug": ("Slug", dict(damage=slug_dmg, speed=speed, penetration=0.42, pierce=_usual_pierce(slug_dmg, 0.42), drag=0.0028, recoil=1.08, accuracy=0.85)),
        "apslug": ("AP Slug", dict(damage=ap_d, speed=speed, penetration=0.84, pierce=_usual_pierce(ap_d, 0.84), drag=0.0018, velocity=1.18, recoil=1.15, accuracy=0.65, heat=1.3, wear=1.3)),
    }


CALIBERS = [
    # Rifle / Precision (5)
    {"caliber": "5.45x39", "short": "545", "title": "5.45x39mm", "round_template": "545", "box_template": "box_slender.png", "box_tint": (146, 134, 98),
     "kinds": _rifle_kinds(7.8, 890, 0.38, 3, 0.0011, "#6CFF4A")},
    {"caliber": "7.62x54R", "short": "762x54", "title": "7.62x54mmR", "round_template": "762x54", "box_template": "box_big.png", "box_tint": (108, 122, 92),
     "kinds": _rifle_kinds(16.0, 830, 0.58, 4, 0.0009, "#6CFF4A")},
    {"caliber": ".300 BLK", "short": "300", "title": ".300 Blackout", "round_template": "300", "box_template": "box_short.png", "box_tint": (88, 96, 108),
     "kinds": _rifle_kinds(11.0, 320, 0.44, 3, 0.0011, "#FF7A30")},
    {"caliber": "6.5 CM", "short": "65", "title": "6.5 Creedmoor", "round_template": "65", "box_template": "box_big.png", "box_tint": (112, 118, 132),
     "kinds": _rifle_kinds(16.5, 825, 0.60, 4, 0.0006, "#FF7A30")},
    {"caliber": ".30-06", "short": "3006", "title": ".30-06", "round_template": "3006", "box_template": "box_big.png", "box_tint": (148, 124, 90),
     "kinds": _rifle_kinds(17.5, 850, 0.62, 5, 0.0008, "#FF7A30")},
    # PDW / Pistol / Revolver (6)
    {"caliber": "5.7x28", "short": "57", "title": "5.7x28mm", "round_template": "57", "box_template": "box_pistol.png", "box_tint": (82, 94, 118),
     "kinds": _pistol_kinds(5.8, 715, 0.68, 4, 0.0015)},
    {"caliber": "10mm", "short": "10mm", "title": "10mm Auto", "round_template": "10mm", "box_template": "box_pistol.png", "box_tint": (128, 116, 98),
     "kinds": _pistol_kinds(8.8, 390, 0.34, 2, 0.0016)},
    {"caliber": ".50 AE", "short": "50ae", "title": ".50 AE", "round_template": "50ae", "box_template": "box_revolver.png", "box_tint": (132, 96, 86),
     "kinds": _pistol_kinds(15.5, 470, 0.44, 3, 0.0015)},
    {"caliber": ".44 Magnum", "short": "44", "title": ".44 Magnum", "round_template": "44", "box_template": "box_revolver.png", "box_tint": (108, 116, 122),
     "kinds": _pistol_kinds(14.5, 430, 0.42, 3, 0.0015)},
    {"caliber": ".38 Special", "short": "38", "title": ".38 Special", "round_template": "38", "box_template": "box_revolver.png", "box_tint": (146, 140, 126),
     "kinds": _pistol_kinds(6.8, 290, 0.20, 1, 0.0017)},
    {"caliber": ".22 LR", "short": "22", "title": ".22 LR", "round_template": "22", "box_template": "box_narrow.png", "box_tint": (176, 148, 86),
     "kinds": _pistol_kinds(3.6, 330, 0.12, 1, 0.0019)},
    # Shotgun (3)
    {"caliber": "10 gauge", "short": "10", "title": "10 Gauge", "round_template": "shell_crimp_10", "box_template": "box_shell.png", "box_tint": (138, 108, 82),
     "kinds": _shotgun_kinds(4.2, 12, 28.0, 390)},
    {"caliber": "20 gauge", "short": "20", "title": "20 Gauge", "round_template": "shell_crimp_20", "box_template": "box_shell.png", "box_tint": (182, 152, 74),
     "kinds": _shotgun_kinds(2.8, 8, 18.0, 395)},
    {"caliber": ".410 bore", "short": "410", "title": ".410 Bore", "round_template": "shell_crimp_410", "box_template": "box_shell.png", "box_tint": (158, 86, 86),
     "kinds": _shotgun_kinds(2.2, 5, 11.5, 385)},
]


if __name__ == "__main__":
    print(f"=== Registering {len(CALIBERS)} new Phase B calibers ===")
    register_new_calibers(CALIBERS)
    print("=== Phase B calibers DONE ===")
