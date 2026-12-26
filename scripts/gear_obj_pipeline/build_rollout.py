"""Focused rollout driver for Melee Weapons (9 items) and Grenades & Flares (15 items / 30 models).

Exports:
  - Shared 256x256 tactical textures & gear_obj.mtl
  - Native neoforge:obj models -> models/item/gear_obj/*.obj + models/item/part/*.json
  - Transparent 128x128 GUI icons -> textures/item/gear_obj_icon/*.png (9 melee + 15 held grenades)
  - 1600x900 showcase cards -> gallery/melee/*.png (9) + gallery/grenades/*.png (15)

Prints exact triangle savings table vs original blocky JSON counts.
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

from gear_obj_pipeline.textures import generate_textures, write_mc_mtl, write_viewer_mtl
from gear_obj_pipeline.mesh import write_mc_part_obj, write_viewer_obj, write_neoforge_gear_json
from gear_obj_pipeline.build_gear_batch import load_seam_and_bones, verify_icons
from gear_obj_pipeline import batch4_melee, batch5_grenades

TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gear_obj"
MC_OBJ_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/gear_obj"
MC_PART_JSON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/part"
ICON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gear_obj_icon"
BUILD_DIR = SCRIPT_DIR / "_build_rollout"

# Pre-conversion blocky JSON element triangle counts (recorded before replacing wrappers)
ORIG_TRIS = {
    "baton": 360,
    "crowbar": 204,
    "entrenching_shovel": 324,
    "knife_combat": 264,
    "knife_karambit": 288,
    "knife_push": 204,
    "machete": 252,
    "sledgehammer": 312,
    "tomahawk": 240,
    "grenade_flash": 432, "grenade_flash_live": 372,
    "grenade_frag": 240, "grenade_frag_live": 180,
    "grenade_heavy": 396, "grenade_heavy_live": 336,
    "grenade_impact": 384, "grenade_impact_live": 324,
    "grenade_ir_flare": 324, "grenade_ir_flare_live": 264,
    "grenade_mini": 228, "grenade_mini_live": 168,
    "grenade_parachute_flare": 252, "grenade_parachute_flare_live": 192,
    "grenade_road_flare": 252, "grenade_road_flare_live": 192,
    "grenade_smoke_blue": 336, "grenade_smoke_blue_live": 276,
    "grenade_smoke_green": 336, "grenade_smoke_green_live": 276,
    "grenade_smoke_orange": 336, "grenade_smoke_orange_live": 276,
    "grenade_smoke_purple": 336, "grenade_smoke_purple_live": 276,
    "grenade_smoke_red": 336, "grenade_smoke_red_live": 276,
    "grenade_smoke_white": 336, "grenade_smoke_white_live": 276,
    "grenade_smoke_yellow": 336, "grenade_smoke_yellow_live": 276,
}


def load_display_safe(model_name: str) -> dict | None:
    p = MC_PART_JSON_DIR / f"{model_name}.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8")).get("display")
    return None


def main() -> None:
    # 1. Generate & sync shared 256x256 tactical textures + MTLs
    tex_files = generate_textures(TEX_DIR)
    write_mc_mtl(MC_OBJ_DIR / "gear_obj.mtl", tex_prefix="oa:item/gear_obj")

    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    v_tex = BUILD_DIR / "textures"
    v_parts = BUILD_DIR / "parts"
    v_tex.mkdir(parents=True, exist_ok=True)
    v_parts.mkdir(parents=True, exist_ok=True)
    for f in tex_files:
        shutil.copy2(f, v_tex / f.name)
    write_viewer_mtl(BUILD_DIR / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(v_parts / "viewer.mtl", textures_rel="../textures")
    print(f"[1/4] Synced {len(tex_files)} shared 256x256 gear textures")

    # 2. Export Melee (9) + Grenades (15 held + 15 live = 30)
    rows: list[dict] = []
    icon_ids: list[str] = []

    def export_one(pid: str, mesh, seam, display, viewer_icon: bool) -> int:
        obj_tris = write_mc_part_obj(mesh, seam, MC_OBJ_DIR / f"{pid}.obj", bone=None, mtl_name="gear_obj.mtl")
        write_neoforge_gear_json(pid, MC_PART_JSON_DIR / f"{pid}.json", display=display)
        if viewer_icon:
            write_viewer_obj(mesh, v_parts / f"{pid}.obj", mtl_name="viewer.mtl")
            write_viewer_obj(mesh, BUILD_DIR / f"{pid}.obj", mtl_name="viewer.mtl")
            icon_ids.append(pid)
        return obj_tris

    print("[2/4] Exporting 9 melee + 30 grenade/flare models...")
    for item in batch4_melee.ITEMS:
        pid = item["id"]
        seam, _ = load_seam_and_bones(pid)
        display = load_display_safe(pid)
        obj_tris = export_one(pid, item["builder"](), seam, display, viewer_icon=True)
        bt = ORIG_TRIS[pid]
        red = round((1.0 - obj_tris / bt) * 100.0, 1)
        rows.append({"group": "melee", "id": pid, "brand": item["brand"], "name": item["name"], "slot": item["slot"], "weight": item["weight"], "guard": None, "obj_tris": obj_tris, "blocky_tris": bt, "reduction_pct": red})

    for item in batch5_grenades.ITEMS:
        pid = item["id"]
        seam, _ = load_seam_and_bones(pid)
        display = load_display_safe(pid)
        obj_tris = export_one(pid, item["builder"](), seam, display, viewer_icon=True)
        bt = ORIG_TRIS[pid]
        red = round((1.0 - obj_tris / bt) * 100.0, 1)
        rows.append({"group": "grenades", "id": pid, "brand": item["brand"], "name": item["name"], "slot": item["slot"], "weight": item["weight"], "guard": None, "obj_tris": obj_tris, "blocky_tris": bt, "reduction_pct": red})

        lid = f"{pid}_live"
        l_disp = load_display_safe(lid) or display
        l_tris = export_one(lid, item["builder_live"](), seam, l_disp, viewer_icon=False)
        l_bt = ORIG_TRIS[lid]
        l_red = round((1.0 - l_tris / l_bt) * 100.0, 1)
        rows.append({"group": "grenades_live", "id": lid, "brand": item["brand"], "name": f"{item['name']} (Live)", "slot": item["slot"], "weight": item["weight"], "guard": None, "obj_tris": l_tris, "blocky_tris": l_bt, "reduction_pct": l_red})

    # Print table
    print("\nID                              | OBJ  | JSON | DELTA")
    print("--------------------------------|------|------|--------")
    tot_o = tot_j = 0
    for r in rows:
        tot_o += r["obj_tris"]
        tot_j += r["blocky_tris"]
        print(f"{r['id']:31s} | {r['obj_tris']:4d} | {r['blocky_tris']:4d} | {r['reduction_pct']:+5.1f}%")
    print("--------------------------------|------|------|--------")
    print(f"{'TOTAL (39 models)':31s} | {tot_o:4d} | {tot_j:4d} | {round((1.0 - tot_o / tot_j) * 100.0, 1):+5.1f}%\n")

    # 3. Render 24 transparent 128x128 GUI icons (9 melee + 15 held grenades)
    print(f"[3/4] Rendering {len(icon_ids)} transparent 128x128 GUI icons -> {ICON_DIR}")
    subprocess.run(["node", str(SCRIPT_DIR / "render_gear_icons.mjs"), str(BUILD_DIR), str(ICON_DIR)], check=True)
    ok, bad = verify_icons(ICON_DIR, icon_ids)
    print(f"   Icon verification: {ok} OK, {bad} warnings/errors")
    if bad:
        sys.exit(1)

    # 4. Render 24 showcase cards (9 -> gallery/melee/, 15 -> gallery/grenades/)
    melee_gal = REPO_ROOT / "gallery/melee"
    gren_gal = REPO_ROOT / "gallery/grenades"
    melee_gal.mkdir(parents=True, exist_ok=True)
    gren_gal.mkdir(parents=True, exist_ok=True)
    cards = [r for r in rows if r["group"] in ("melee", "grenades")]
    print(f"[4/4] Rendering {len(cards)} 1600x900 showcase cards...")
    for r in cards:
        out_dir = melee_gal if r["group"] == "melee" else gren_gal
        stats_path = BUILD_DIR / f"{r['id']}_stats.json"
        stats_path.write_text(json.dumps(r, indent=2), encoding="utf-8")
        subprocess.run(
            ["node", str(SCRIPT_DIR / "render_gear_card.mjs"), str(BUILD_DIR / f"{r['id']}.obj"), str(stats_path), str(out_dir / f"{r['id']}.png")],
            check=True,
        )

    # Clean temporary build directory
    shutil.rmtree(BUILD_DIR, ignore_errors=True)
    print("DONE.")


if __name__ == "__main__":
    main()
