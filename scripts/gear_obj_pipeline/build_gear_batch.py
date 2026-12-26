"""Unified batch build driver for OperatorsArmory rigid gear .obj rollout.

Usage:
  python scripts/gear_obj_pipeline/build_gear_batch.py <batch_module> [--no-cards] [--no-icons]

Each batch module exposes:
  ITEMS: list[dict] with keys:
    id, brand, name, slot, guard (optional), weight (optional), builder (callable -> GearMesh)
    bones (optional list of bone names to split into separate <id>_<bone>.obj files)
"""
from __future__ import annotations

import importlib
import json
import pathlib
import shutil
import subprocess
import sys

from PIL import Image
import numpy as np

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from gear_obj_pipeline.textures import generate_textures, write_mc_mtl, write_viewer_mtl
from gear_obj_pipeline.mesh import write_mc_part_obj, write_viewer_obj, write_neoforge_gear_json

TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gear_obj"
MC_OBJ_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/gear_obj"
MC_PART_JSON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/part"
ITEMS_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/items"
DATA_PART_DIR = REPO_ROOT / "common/src/main/resources/data/oa/gun_part"
GALLERY_DIR = REPO_ROOT / "gallery/gear"
ICON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gear_obj_icon"
BUILD_DIR = SCRIPT_DIR / "_build"


def load_seam_and_bones(part_id: str) -> tuple[list[float], dict[str, str]]:
    item_path = ITEMS_DIR / f"{part_id}.json"
    if item_path.exists():
        data = json.loads(item_path.read_text(encoding="utf-8"))
        pinfo = data.get("model", {}).get("parts", {}).get(f"oa:{part_id}")
        if pinfo:
            return pinfo.get("seam", [8.0, 8.0, 8.0]), pinfo.get("bones", {})
    # Search across all item JSONs for attached parts (pouches, plates, NVGs, etc.)
    for f in ITEMS_DIR.glob("*.json"):
        data = json.loads(f.read_text(encoding="utf-8"))
        pinfo = data.get("model", {}).get("parts", {}).get(f"oa:{part_id}")
        if pinfo:
            return pinfo.get("seam", [8.0, 8.0, 8.0]), pinfo.get("bones", {})
    return [8.0, 8.0, 8.0], {}


def load_display(model_name: str) -> dict | None:
    p = MC_PART_JSON_DIR / f"{model_name}.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8")).get("display")
    return None


def blocky_tris_for(part_id: str) -> int:
    gp = DATA_PART_DIR / f"{part_id}.json"
    if gp.exists():
        return len(json.loads(gp.read_text(encoding="utf-8")).get("solid", [])) * 12
    p = MC_PART_JSON_DIR / f"{part_id}.json"
    if p.exists():
        return len(json.loads(p.read_text(encoding="utf-8")).get("elements", [])) * 12
    return 0


def load_stats(part_id: str) -> tuple[float | None, str | None]:
    gp = DATA_PART_DIR / f"{part_id}.json"
    if not gp.exists():
        return None, None
    d = json.loads(gp.read_text(encoding="utf-8"))
    weight = d.get("stats", {}).get("weight")
    guard = d.get("guard")
    g_str = str(guard.get("level")) if isinstance(guard, dict) and guard.get("level") is not None else None
    return weight, g_str


def verify_icons(icon_dir: pathlib.Path, ids: list[str]) -> tuple[int, int]:
    ok = 0
    bad = 0
    for item_id in ids:
        p = icon_dir / f"{item_id}.png"
        if not p.exists():
            print(f"   [ICON MISSING] {p}")
            bad += 1
            continue
        im = Image.open(p).convert("RGBA")
        if im.size != (128, 128):
            print(f"   [ICON SIZE FAIL] {item_id}: {im.size}")
            bad += 1
            continue
        arr = np.array(im)
        alpha = arr[:, :, 3]
        perim = max(int(alpha[0, :].max()), int(alpha[-1, :].max()), int(alpha[:, 0].max()), int(alpha[:, -1].max()))
        ys, xs = np.where(alpha > 0)
        if len(xs) == 0:
            print(f"   [ICON EMPTY] {item_id}")
            bad += 1
            continue
        bw = int(xs.max() - xs.min() + 1)
        bh = int(ys.max() - ys.min() + 1)
        if perim > 0 or bw > 104 or bh > 104:
            print(f"   [ICON MARGIN WARN] {item_id}: perim={perim}, bbox={bw}x{bh}")
            bad += 1
        else:
            ok += 1
    return ok, bad


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python build_gear_batch.py <batch_module> [--no-cards] [--no-icons]")
        sys.exit(1)

    mod_name = sys.argv[1]
    do_cards = "--no-cards" not in sys.argv
    do_icons = "--no-icons" not in sys.argv
    if not mod_name.startswith("gear_obj_pipeline."):
        mod_name = f"gear_obj_pipeline.{mod_name}"
    batch = importlib.import_module(mod_name)

    # 1. Generate & sync shared 256x256 tactical gear textures + MTLs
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

    # 2. Export all items (including bone-split models for rigs/packs/shoulders)
    items = batch.ITEMS
    print(f"[2/4] Exporting {len(items)} rigid gear items from {mod_name}...")
    tot_obj = 0
    tot_json = 0
    summary = []
    for item in items:
        pid = item["id"]
        mesh = item["builder"]()
        seam, bone_map = load_seam_and_bones(pid)
        display = load_display(pid)

        # Full item .obj + neoforge:obj wrapper
        mc_obj = MC_OBJ_DIR / f"{pid}.obj"
        mc_json = MC_PART_JSON_DIR / f"{pid}.json"
        obj_tris = write_mc_part_obj(mesh, seam, mc_obj, bone=None, mtl_name="gear_obj.mtl")
        write_neoforge_gear_json(pid, mc_json, display=display)

        # Bone-split .obj + wrapper JSONs when items/<id>.json declares bones
        bone_info = []
        for bone_name, target_model_id in bone_map.items():
            # e.g. oa:item/part/assault_pack_front -> assault_pack_front
            model_stem = target_model_id.split("/")[-1]
            b_tris = write_mc_part_obj(mesh, seam, MC_OBJ_DIR / f"{model_stem}.obj", bone=bone_name, mtl_name="gear_obj.mtl")
            b_disp = load_display(model_stem) or display
            write_neoforge_gear_json(model_stem, MC_PART_JSON_DIR / f"{model_stem}.json", display=b_disp)
            bone_info.append(f"{bone_name}:{b_tris}")

        # Viewer .obj (full item at origin for icons & showcase card)
        write_viewer_obj(mesh, v_parts / f"{pid}.obj", mtl_name="viewer.mtl")
        write_viewer_obj(mesh, BUILD_DIR / f"{pid}.obj", mtl_name="viewer.mtl")

        bt = blocky_tris_for(pid)
        red_pct = round((1.0 - obj_tris / bt) * 100.0, 1) if bt > 0 else 0.0
        weight, guard = load_stats(pid)
        if item.get("weight") is not None:
            weight = item["weight"]
        if item.get("guard") is not None:
            guard = item["guard"]

        tot_obj += obj_tris
        tot_json += bt
        bstr = f"  bones=[{', '.join(bone_info)}]" if bone_info else ""
        print(f"   {pid:24s} | OBJ {obj_tris:4d} vs JSON {bt:4d} ({red_pct:+5.1f}%) | {item['brand']}{bstr}")
        summary.append({
            "id": pid,
            "brand": item["brand"],
            "name": item["name"],
            "slot": item["slot"],
            "weight": weight,
            "guard": guard,
            "obj_tris": obj_tris,
            "blocky_tris": bt,
            "reduction_pct": red_pct,
        })

    # 3. Render transparent 128x128 GUI icons
    if do_icons:
        print(f"[3/4] Rendering {len(items)} transparent 128x128 GUI icons...")
        subprocess.run(
            ["node", str(SCRIPT_DIR / "render_gear_icons.mjs"), str(BUILD_DIR), str(ICON_DIR)],
            check=True,
        )
        ok, bad = verify_icons(ICON_DIR, [i["id"] for i in items])
        print(f"   Icon verification: {ok} OK, {bad} warnings/errors")

    # 4. Render 1600x900 showcase cards in gallery/gear/
    if do_cards:
        GALLERY_DIR.mkdir(parents=True, exist_ok=True)
        print(f"[4/4] Rendering {len(items)} 1600x900 showcase cards -> {GALLERY_DIR}")
        for s in summary:
            stats_path = BUILD_DIR / f"{s['id']}_stats.json"
            stats_path.write_text(json.dumps(s, indent=2), encoding="utf-8")
            out_png = GALLERY_DIR / f"{s['id']}.png"
            subprocess.run(
                ["node", str(SCRIPT_DIR / "render_gear_card.mjs"), str(BUILD_DIR / f"{s['id']}.obj"), str(stats_path), str(out_png)],
                check=True,
            )

    tot_pct = round((1.0 - tot_obj / tot_json) * 100.0, 1) if tot_json > 0 else 0.0
    print(f"\nBATCH SUMMARY ({mod_name}): {len(items)} items | OBJ {tot_obj:,} vs JSON {tot_json:,} ({tot_pct:+.1f}%)")


if __name__ == "__main__":
    main()
