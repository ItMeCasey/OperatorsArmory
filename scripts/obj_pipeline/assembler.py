"""Reusable socket-walking assembler & JSON data reader for OperatorsArmory."""
from __future__ import annotations

import json
import pathlib
import math

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA_PART_DIR = REPO_ROOT / "common/src/main/resources/data/oa/gun_part"
GUN_BUILDS_PATH = REPO_ROOT / "common/src/main/resources/data/oa/gun_builds.json"
ITEMS_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/items"
MC_PART_JSON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/part"

FACE_ROLL = {
    "up": 0.0,
    "left": 90.0,
    "down": 180.0,
    "right": 270.0,
}

_PART_CACHE: dict[str, dict] = {}
_SEAM_CACHE: dict[str, list[float]] | None = None
_BUILDS_CACHE: dict | None = None


def load_part_data(part_id: str) -> dict:
    clean = part_id.replace("oa:", "")
    if clean not in _PART_CACHE:
        p = DATA_PART_DIR / f"{clean}.json"
        _PART_CACHE[clean] = json.loads(p.read_text(encoding="utf-8"))
    return _PART_CACHE[clean]


def load_all_seams() -> dict[str, list[float]]:
    global _SEAM_CACHE
    if _SEAM_CACHE is not None:
        return _SEAM_CACHE
    seams: dict[str, list[float]] = {}
    for item_file in ITEMS_DIR.glob("*.json"):
        try:
            d = json.loads(item_file.read_text(encoding="utf-8"))
            parts = d.get("model", {}).get("parts", {})
            for k, v in parts.items():
                clean = k.replace("oa:", "")
                if clean not in seams and "seam" in v:
                    seams[clean] = v["seam"]
        except Exception:
            pass
    _SEAM_CACHE = seams
    return seams


def load_seam(part_id: str) -> list[float]:
    clean = part_id.replace("oa:", "")
    seams = load_all_seams()
    if clean in seams:
        return seams[clean]
    # fallback: check item JSON directly
    p = ITEMS_DIR / f"{clean}.json"
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8"))
        parts = d.get("model", {}).get("parts", {})
        if f"oa:{clean}" in parts and "seam" in parts[f"oa:{clean}"]:
            return parts[f"oa:{clean}"]["seam"]
    return [8.0, 8.0, 8.0]


def load_display(part_id: str) -> dict | None:
    clean = part_id.replace("oa:", "")
    p = MC_PART_JSON_DIR / f"{clean}.json"
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8"))
        return d.get("display")
    return None


def blocky_tris_for(part_id: str) -> int:
    clean = part_id.replace("oa:", "")
    p = DATA_PART_DIR / f"{clean}.json"
    if p.exists():
        return len(load_part_data(clean).get("solid", [])) * 12
    return 0


def solid_bounds(part_id: str) -> tuple[float, float, float, float, float, float]:
    """Return (x0, y0, z0, x1, y1, z1) union bounding box of a part's solid boxes."""
    boxes = load_part_data(part_id).get("solid", [])
    if not boxes:
        return (-1.0, -1.0, -1.0, 1.0, 1.0, 1.0)
    x0 = min(min(b[0], b[3]) for b in boxes)
    y0 = min(min(b[1], b[4]) for b in boxes)
    z0 = min(min(b[2], b[5]) for b in boxes)
    x1 = max(max(b[0], b[3]) for b in boxes)
    y1 = max(max(b[1], b[4]) for b in boxes)
    z1 = max(max(b[2], b[5]) for b in boxes)
    return (x0, y0, z0, x1, y1, z1)


def load_builds() -> dict:
    global _BUILDS_CACHE
    if _BUILDS_CACHE is None:
        _BUILDS_CACHE = json.loads(GUN_BUILDS_PATH.read_text(encoding="utf-8"))["builds"]
    return _BUILDS_CACHE


def _rot_z(pt: tuple[float, float, float], deg: float) -> tuple[float, float, float]:
    if abs(deg) < 1e-6:
        return pt
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (pt[0] * c - pt[1] * s, pt[0] * s + pt[1] * c, pt[2])


def resolve_build_layout(build_id: str) -> list[tuple[str, str, tuple[float, float, float], float]]:
    """Walk gun_builds.json recursively to produce [(obj_name, part_id, (ox,oy,oz), roll_deg)]."""
    builds = load_builds()
    if build_id not in builds:
        raise KeyError(f"Unknown build '{build_id}'")
    out: list[tuple[str, str, tuple[float, float, float], float]] = []
    seen_names: dict[str, int] = {}

    def unique_name(base: str) -> str:
        n = seen_names.get(base, 0)
        seen_names[base] = n + 1
        return base if n == 0 else f"{base}_{n}"

    def walk(node: dict, ox: float, oy: float, oz: float, roll: float) -> None:
        part_id = node["part"].replace("oa:", "")
        out.append((unique_name(part_id), part_id, (ox, oy, oz), roll))
        pdata = load_part_data(part_id)
        sockets = pdata.get("sockets", {})
        rails = pdata.get("rails", {})
        for slot_key, child in node.get("parts", {}).items():
            if "@" in slot_key:
                rail_name, idx_str = slot_key.split("@", 1)
                idx = int(idx_str)
                rdef = rails.get(rail_name)
                if not rdef:
                    continue
                at = rdef["at"]
                pitch = rdef.get("pitch", 1.1)
                local = (at[0], at[1], at[2] + idx * pitch)
                child_pid = child["part"].replace("oa:", "")
                # Downward-authored parts (bipod, grips, pistol/weapon lights) sit at local y < 0;
                # only upward-authored rail mounts & PEQ lasers rotate by rail face.
                if child_pid in ("bipod", "foregrip", "angled_grip", "stubby_grip", "hand_stop",
                                 "weapon_light", "weapon_light_ir", "pistol_light", "pistol_combo") or child_pid.startswith("pistol_laser"):
                    child_roll = 0.0
                else:
                    child_roll = roll + FACE_ROLL.get(rdef.get("faces", "up"), 0.0)
            else:
                sdef = sockets.get(slot_key)
                if not sdef:
                    continue
                at = sdef["at"]
                local = (at[0], at[1], at[2])
                child_roll = roll + float(sdef.get("roll", 0.0))
            rx, ry, rz = _rot_z(local, roll)
            walk(child, ox + rx, oy + ry, oz + rz, child_roll)

    walk(builds[build_id], 0.0, 0.0, 0.0, 0.0)
    return out
