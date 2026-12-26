"""Rebuild ONLY k9 and k46 (5 parts, 2 cards, 7 icons).

Preserves all explicit neoforge:obj texture slots + particle, validates UV bounds
[0.004, 0.996], signed volume, and normal winding on every exported OBJ.
"""
from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from obj_pipeline.textures import MATERIAL_DEFS, write_viewer_mtl
from obj_pipeline.mesh import write_part_obj, write_viewer_part_obj, write_assembled_obj
from obj_pipeline.assembler import load_seam, blocky_tris_for, resolve_build_layout
from obj_pipeline.families import batch2b
from obj_pipeline.build_batch3 import update_neoforge_part_json, audit_obj, load_viewer_obj_as_part

TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj"
MC_OBJ_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/gun_obj"
MC_PART_JSON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/part"
GALLERY_DIR = REPO_ROOT / "gallery/weapons"
ICON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj_icon"
BUILD_DIR = SCRIPT_DIR / "_build"

WEAPON_IDS = ("k9", "k46")
TARGET_PARTS = (
    "k9_receiver",
    "k9_barrel_short",
    "k9_barrel_long",
    "k46_receiver",
    "k46_magazine",
)


def main() -> None:
    viewer_tex_dir = BUILD_DIR / "textures"
    viewer_parts_dir = BUILD_DIR / "parts"
    icons_dir = BUILD_DIR / "_k9_k46_icons"
    if icons_dir.exists():
        shutil.rmtree(icons_dir)
    (icons_dir / "parts").mkdir(parents=True, exist_ok=True)
    (icons_dir / "textures").mkdir(parents=True, exist_ok=True)
    viewer_tex_dir.mkdir(parents=True, exist_ok=True)
    viewer_parts_dir.mkdir(parents=True, exist_ok=True)

    for f in sorted(TEX_DIR.glob("*.png")):
        shutil.copy2(f, viewer_tex_dir / f.name)
        shutil.copy2(f, icons_dir / "textures" / f.name)
    write_viewer_mtl(BUILD_DIR / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(viewer_parts_dir / "viewer.mtl", textures_rel="../textures")
    write_viewer_mtl(icons_dir / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(icons_dir / "parts" / "viewer.mtl", textures_rel="../textures")

    mesh_cache = {}
    any_err = False
    print(f"[1/3] Exporting & auditing {len(TARGET_PARTS)} parts (k9 & k46)...")
    for pid in TARGET_PARTS:
        part = batch2b.PARTS[pid]()
        mesh_cache[pid] = part
        seam = load_seam(pid)
        mc_obj = MC_OBJ_DIR / f"{pid}.obj"
        mc_json = MC_PART_JSON_DIR / f"{pid}.json"
        write_part_obj(part, seam, mc_obj, mtl_name="gun_obj.mtl")
        used_mats = list(dict.fromkeys(t[7] for t in part.tris))
        update_neoforge_part_json(pid, used_mats, mc_json)
        write_viewer_part_obj(part, viewer_parts_dir / f"{pid}.obj", mtl_name="viewer.mtl")
        write_viewer_part_obj(part, icons_dir / "parts" / f"{pid}.obj", mtl_name="viewer.mtl")
        atris, vol, bad_w, bad_uv = audit_obj(mc_obj)
        status = "OK" if (vol > 0 and bad_w == 0 and bad_uv == 0) else "FAIL"
        if status != "OK":
            any_err = True
        print(f"   {pid:24s} {atris:4d} tris  vol={vol:+.5f}  bad_wind={bad_w}  bad_uv={bad_uv}  [{status}]")

    if any_err:
        print("ERROR: Audit failed on one or more parts!", file=sys.stderr)
        sys.exit(1)

    print("[2/3] Assembling & rendering 2 showcase cards (k9, k46)...")
    weapons = [w for w in batch2b.WEAPONS if w["id"] in WEAPON_IDS]
    for w in weapons:
        wid = w["id"]
        build_id = w.get("build", wid)
        layout = resolve_build_layout(build_id)
        for _, pid, _, _ in layout:
            if pid not in mesh_cache:
                vobj = viewer_parts_dir / f"{pid}.obj"
                if vobj.exists():
                    mesh_cache[pid] = load_viewer_obj_as_part(vobj, pid)
                else:
                    raise FileNotFoundError(f"Missing viewer part OBJ for reused part: {vobj}")
        placed = [(obj_name, mesh_cache[pid], off, roll) for obj_name, pid, off, roll in layout]
        obj_out = BUILD_DIR / f"{wid}.obj"
        total_obj_tris, counts = write_assembled_obj(placed, obj_out, mtl_name="viewer.mtl")
        stats_parts = []
        total_blocky = 0
        for obj_name, part, off, _ in placed:
            pid = next(p[1] for p in layout if p[0] == obj_name)
            bt = blocky_tris_for(pid)
            total_blocky += bt
            stats_parts.append({
                "name": obj_name,
                "part_id": pid,
                "obj_tris": counts[obj_name],
                "blocky_tris": bt,
                "offset": list(off),
            })
        red_pct = round((1.0 - total_obj_tris / max(total_blocky, 1)) * 100.0, 1)
        stats = {
            "id": wid,
            "brand": w["brand"],
            "name": w["name"],
            "caliber": w["caliber"],
            "build": build_id,
            "budget_tris": w.get("budget_tris", 2000),
            "total_obj_tris": total_obj_tris,
            "total_blocky_tris": total_blocky,
            "reduction_pct": red_pct,
            "parts": stats_parts,
            "notes": [
                "\u2022 Distinct sculpted silhouettes (MP9 vs MP7).",
                "\u2022 16-sided recessed barrel shrouds & tri-lug tips.",
                "\u2022 UVs normalized [0.004, 0.996], positive winding.",
                "\u2022 Explicit neoforge:obj texture + particle slots.",
            ],
        }
        stats_path = BUILD_DIR / f"{wid}_stats.json"
        stats_path.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
        card_out = GALLERY_DIR / f"{wid}.png"
        print(f"   {wid:8s}  {total_obj_tris:4d} tris (prev JSON: {total_blocky:4d}) -> {card_out.name}")
        subprocess.run(
            ["node", str(SCRIPT_DIR / "render_cards.mjs"), str(obj_out), str(stats_path), str(card_out)],
            check=True,
        )
        shutil.copy2(obj_out, icons_dir / f"{wid}.obj")

    print(f"[3/3] Rendering {len(TARGET_PARTS) + len(WEAPON_IDS)} transparent 128x128 GUI icons...")
    subprocess.run(
        ["node", str(SCRIPT_DIR / "render_icons.mjs"), str(icons_dir), str(ICON_DIR)],
        check=True,
    )
    print("k9 & k46 redesign completed cleanly!")


if __name__ == "__main__":
    main()
