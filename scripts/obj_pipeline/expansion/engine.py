"""Batch builder & data registrar for OperatorsArmory Full Arsenal Expansion.

Handles:
- Exporting bespoke MeshParts to NeoForge 26.3 OBJ + viewer OBJ
- Auditing EVERY exported OBJ (vol > 0, bad_wind == 0, bad_uv == 0)
- Writing neoforge:obj part JSON wrappers with explicit textures + particle
- Registering parts, builds, rail_positions, items, and lang keys
- Assembling showcase OBJs, rendering 1600x900 gallery cards & 128x128 GUI icons
- Generating new calibers, rounds, and reframed 128x128 ammo box icons
"""
from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys
from typing import Callable

from PIL import Image

SCRIPT_DIR = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from obj_pipeline.textures import MATERIAL_DEFS, write_mc_mtl, write_viewer_mtl
from obj_pipeline.mesh import MeshPart, write_part_obj, write_viewer_part_obj, write_assembled_obj
from obj_pipeline.build_batch3 import audit_obj, update_neoforge_part_json

TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj"
MC_OBJ_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/gun_obj"
MC_PART_JSON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/part"
MC_ITEMS_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/items"
MC_FLAT_TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/flat"
MC_FLAT_MODEL_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/flat"
MC_LANG_PATH = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/lang/en_us.json"
ICON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj_icon"
GALLERY_DIR = REPO_ROOT / "gallery/weapons"

DATA_OA_DIR = REPO_ROOT / "common/src/main/resources/data/oa"
GUN_PARTS_INDEX = DATA_OA_DIR / "gun_parts.json"
GUN_PART_DIR = DATA_OA_DIR / "gun_part"
GUN_BUILDS_PATH = DATA_OA_DIR / "gun_builds.json"
ROUNDS_INDEX = DATA_OA_DIR / "rounds.json"
ROUND_DIR = DATA_OA_DIR / "round"
RAIL_POSITIONS_PATH = REPO_ROOT / "common/src/test/resources/rail_positions.json"
BUILD_DIR = SCRIPT_DIR / "_build"

DEFAULT_SEAM = (8.0, 8.0, 8.0)


def _compute_solid_boxes(part: MeshPart) -> list[list[float]]:
    if not part.tris:
        return [[-1.0, -1.0, -1.0, 1.0, 1.0, 1.0]]
    xs, ys, zs = [], [], []
    for a, b, c, *_ in part.tris:
        for v in (a, b, c):
            xs.append(v[0])
            ys.append(v[1])
            zs.append(v[2])
    return [[
        round(min(xs), 3), round(min(ys), 3), round(min(zs), 3),
        round(max(xs), 3), round(max(ys), 3), round(max(zs), 3),
    ]]


def _default_item_json(pid: str) -> dict:
    return {
        "model": {
            "type": "minecraft:select",
            "property": "minecraft:display_context",
            "cases": [
                {
                    "when": "gui",
                    "model": {
                        "type": "minecraft:model",
                        "model": f"oa:item/part/{pid}",
                    },
                }
            ],
            "fallback": {
                "type": "minecraft:model",
                "model": f"oa:item/part/{pid}",
            },
        }
    }


def _reframe_128_icon(img: Image.Image, max_dim: int = 100) -> Image.Image:
    """Scale and center an RGBA image into a 128x128 canvas with safe margin (<=100x100 bbox)."""
    rgba = img.convert("RGBA")
    bbox = rgba.getbbox()
    if bbox is None:
        return Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    crop = rgba.crop(bbox)
    w, h = crop.size
    scale = min(max_dim / max(w, 1), max_dim / max(h, 1))
    nw = max(1, int(round(w * scale)))
    nh = max(1, int(round(h * scale)))
    resized = crop.resize((nw, nh), Image.Resampling.NEAREST if max(w, h) <= 48 else Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    canvas.paste(resized, ((128 - nw) // 2, (128 - nh) // 2), resized)
    return canvas


def register_gun_batch(
    batch_name: str,
    guns: list[dict],
) -> None:
    """Build, audit, register, render showcase cards & icons for a batch of expansion guns.

    Each entry in `guns` is a dict:
      id: str (e.g. "br55")
      brand: str (e.g. "BRAMWELL ARMS")
      name: str (e.g. "BR-55")
      caliber: str (e.g. "5.56x45" — exact key matching Round.caliber())
      caliber_label: str (e.g. "5.56×45mm" — pretty label for showcase card)
      modes: list[str] (e.g. ["auto", "semi"])
      reload: int
      durability: int
      reliability: float
      cycle: int (optional, required iff "pump" or "bolt" in modes)
      stats: dict (ergonomics, vertical_recoil, horizontal_recoil, rpm, noise, weight, accuracy, velocity)
      mag_capacity: int
      mag_weight: float
      sight: tuple[float, float, float] (x, y, z eye point in local coords for Panel 04)
      sight_zoom: float (optional, default 1.0)
      hold: tuple[float, float, float] (optional view translation)
      scale: float (optional view scale)
      parts: dict[str, dict] where each part has:
          builder: Callable[[], MeshPart]
          role: "root" | "mag" | "barrel" | "stock" | "muzzle" | "other"
          offset: (x, y, z) relative to root (default (0,0,0))
          slot: str (optional override)
          title: str (optional override)
          tags: list[str] (optional, e.g. ["suppressor"], ["loose", "cylinder"])
          stats: dict (optional override)
          field_strip: bool (optional)
      notes: list[str] (optional card notes)
    """
    viewer_tex_dir = BUILD_DIR / "textures"
    viewer_parts_dir = BUILD_DIR / "parts"
    batch_icons_dir = BUILD_DIR / f"_exp_{batch_name}_icons"
    if batch_icons_dir.exists():
        shutil.rmtree(batch_icons_dir)
    (batch_icons_dir / "parts").mkdir(parents=True, exist_ok=True)
    (batch_icons_dir / "textures").mkdir(parents=True, exist_ok=True)
    viewer_tex_dir.mkdir(parents=True, exist_ok=True)
    viewer_parts_dir.mkdir(parents=True, exist_ok=True)

    for f in sorted(TEX_DIR.glob("*.png")):
        shutil.copy2(f, viewer_tex_dir / f.name)
        shutil.copy2(f, batch_icons_dir / "textures" / f.name)
    write_mc_mtl(MC_OBJ_DIR / "gun_obj.mtl", tex_prefix="oa:item/gun_obj")
    write_viewer_mtl(BUILD_DIR / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(viewer_parts_dir / "viewer.mtl", textures_rel="../textures")
    write_viewer_mtl(batch_icons_dir / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(batch_icons_dir / "parts" / "viewer.mtl", textures_rel="../textures")

    gun_parts_json = json.loads(GUN_PARTS_INDEX.read_text(encoding="utf-8"))
    parts_set = set(gun_parts_json["parts"])
    gun_builds_json = json.loads(GUN_BUILDS_PATH.read_text(encoding="utf-8"))
    rail_pos_json = json.loads(RAIL_POSITIONS_PATH.read_text(encoding="utf-8"))
    lang_json = json.loads(MC_LANG_PATH.read_text(encoding="utf-8"))

    any_err = False
    exported_parts = 0
    print(f"=== Expansion Batch: {batch_name} ({len(guns)} guns) ===")

    for g in guns:
        gid = g["id"]
        parts_cfg = g["parts"]
        root_pid = next(pid for pid, cfg in parts_cfg.items() if cfg["role"] == "root")
        root_cfg = parts_cfg[root_pid]

        mesh_cache: dict[str, MeshPart] = {}
        sockets_for_root: dict[str, dict] = {}
        tree_children: dict[str, dict] = {}

        # Build & audit every part first
        for pid, pcfg in parts_cfg.items():
            part = pcfg["builder"]()
            part.name = pid
            mesh_cache[pid] = part

            mc_obj = MC_OBJ_DIR / f"{pid}.obj"
            mc_json = MC_PART_JSON_DIR / f"{pid}.json"
            write_part_obj(part, DEFAULT_SEAM, mc_obj, mtl_name="gun_obj.mtl")
            used_mats = list(dict.fromkeys(t[7] for t in part.tris))
            update_neoforge_part_json(pid, used_mats, mc_json)
            write_viewer_part_obj(part, viewer_parts_dir / f"{pid}.obj", mtl_name="viewer.mtl")
            write_viewer_part_obj(part, batch_icons_dir / "parts" / f"{pid}.obj", mtl_name="viewer.mtl")

            atris, vol, bad_w, bad_uv = audit_obj(mc_obj)
            ok = (vol > 0 and bad_w == 0 and bad_uv == 0)
            if not ok:
                any_err = True
                print(f"  [FAIL] {pid:26s} {atris:4d} tris vol={vol:+.5f} bad_w={bad_w} bad_uv={bad_uv}")
            exported_parts += 1

            # Register part data JSON
            role = pcfg["role"]
            slot_name = pcfg.get("slot", f"{gid}_{role}")
            sboxes = _compute_solid_boxes(part)
            pdata: dict = {
                "slots": [slot_name],
                "sockets": {},
                "solid": sboxes,
                "stats": dict(pcfg.get("stats", {})),
            }
            if role == "barrel":
                # Required by GunStats.muzzle(gun) for ballistic origin
                min_z = sboxes[0][2]
                max_z = sboxes[0][5]
                pdata["length"] = round(max(1.0, max_z - min_z), 3)
            if pcfg.get("tags"):
                pdata["tags"] = list(pcfg["tags"])

            if role == "root":
                pdata["slots"] = [slot_name]
                pdata["gun"] = gid
                pdata["caliber"] = g["caliber"]
                pdata["modes"] = list(g["modes"])
                rstats = dict(g["stats"])
                rstats["reload"] = g["reload"]
                rstats["durability"] = g["durability"]
                rstats["reliability"] = g["reliability"]
                if "cycle" in g:
                    rstats["cycle"] = g["cycle"]
                pdata["stats"] = rstats
                hx, hy, hz = g.get("hold", (0.0, -4.2, 4.8))
                sc = g.get("scale", 0.50)
                pdata["view"] = {
                    "at": [round(hx, 3), round(hy, 3), round(hz, 3)],
                    "scale": round(sc, 3),
                    "third": {"at": [round(hx, 3), round(hy, 3), round(hz, 3)], "scale": round(sc * 0.86, 3)},
                }
                if "sight" in g:
                    sx, sy, sz = g["sight"]
                    sdict: dict = {"at": [round(sx, 3), round(sy, 3), round(sz, 3)]}
                    if g.get("sight_zoom", 1.0) > 1.0:
                        sdict["zoom"] = g["sight_zoom"]
                    pdata["sight"] = sdict
            elif role == "mag":
                pdata["caliber"] = g["caliber"]
                pdata["capacity"] = g["mag_capacity"]
                if "weight" not in pdata["stats"]:
                    pdata["stats"]["weight"] = g.get("mag_weight", 0.28)
            else:
                if "weight" not in pdata["stats"]:
                    pdata["stats"]["weight"] = pcfg.get("weight", 0.35)

            if role != "root":
                ox, oy, oz = pcfg.get("offset", (0.0, 0.0, 0.0))
                sock_key = pcfg.get("socket_name", role)
                required = role in ("mag", "barrel")
                fstrip = pcfg.get("field_strip", role == "mag")
                sockets_for_root[sock_key] = {
                    "at": [round(ox, 3), round(oy, 3), round(oz, 3)],
                    "accepts": slot_name,
                    "required": required,
                    **({"field_strip": True} if fstrip else {}),
                }
                tree_children[sock_key] = {"part": f"oa:{pid}"}

            (GUN_PART_DIR / f"{pid}.json").write_text(json.dumps(pdata, indent=2) + "\n", encoding="utf-8")
            (MC_ITEMS_DIR / f"{pid}.json").write_text(json.dumps(_default_item_json(pid), separators=(",", ":")) + "\n", encoding="utf-8")
            oa_pid = f"oa:{pid}"
            if oa_pid not in parts_set:
                gun_parts_json["parts"].append(oa_pid)
                parts_set.add(oa_pid)
            title = pcfg.get("title", f"{g['name']} {role.replace('_', ' ').title()}")
            lang_json[f"item.oa.{pid}"] = title

        # Finalize root part JSON with sockets & encloses (allows nested barrels/mags/cylinders)
        root_json_path = GUN_PART_DIR / f"{root_pid}.json"
        root_data = json.loads(root_json_path.read_text(encoding="utf-8"))
        root_data["sockets"] = sockets_for_root
        child_slots = [pcfg.get("slot", f"{gid}_{pcfg['role']}") for pcfg in parts_cfg.values() if pcfg["role"] != "root"]
        if child_slots:
            root_data["encloses"] = child_slots
        root_json_path.write_text(json.dumps(root_data, indent=2) + "\n", encoding="utf-8")
        # Also allow barrel & mag to sit flush inside each other (double-barrel chambers, tube mags)
        barrel_pids = [pid for pid, pcfg in parts_cfg.items() if pcfg["role"] == "barrel"]
        mag_pids = [pid for pid, pcfg in parts_cfg.items() if pcfg["role"] == "mag"]
        if barrel_pids and mag_pids:
            bp = GUN_PART_DIR / f"{barrel_pids[0]}.json"
            bd = json.loads(bp.read_text(encoding="utf-8"))
            bd["encloses"] = [f"{gid}_mag"]
            bp.write_text(json.dumps(bd, indent=2) + "\n", encoding="utf-8")

        # Register build & rail_positions
        gun_builds_json["builds"][gid] = {
            "part": f"oa:{root_pid}",
            **({"parts": tree_children} if tree_children else {}),
        }
        rail_pos_json[gid] = []
        lang_json[f"gun.oa.{gid}"] = f"{g['brand'].title()} {g['name']}"

        # Assemble OBJ + stats + render 1600x900 card
        placed = [
            (pid, mesh_cache[pid], parts_cfg[pid].get("offset", (0.0, 0.0, 0.0)), 0.0)
            for pid in parts_cfg
        ]
        obj_out = BUILD_DIR / f"{gid}.obj"
        total_tris, counts = write_assembled_obj(placed, obj_out, mtl_name="viewer.mtl")
        stats_parts = [
            {
                "name": pid,
                "part_id": pid,
                "obj_tris": counts[pid],
                "blocky_tris": 0,
                "offset": list(parts_cfg[pid].get("offset", (0.0, 0.0, 0.0))),
            }
            for pid in parts_cfg
        ]
        stats = {
            "id": gid,
            "brand": g["brand"].upper(),
            "name": g["name"],
            "caliber": g["caliber_label"],
            "build": gid,
            "budget_tris": max(2400, total_tris),
            "total_obj_tris": total_tris,
            "total_blocky_tris": 0,
            "reduction_pct": 0.0,
            "parts": stats_parts,
            "notes": g.get("notes", [
                f"• {g['brand'].title()} {g['name']} ({g['caliber_label']})",
                "• 12-16-sided smooth barrels, open trigger guard,",
                "  contoured ergonomic grip, centered Panel 04 sights.",
                "• UVs [0.004, 0.996], positive winding.",
            ]),
        }
        stats_path = BUILD_DIR / f"{gid}_stats.json"
        stats_path.write_text(json.dumps(stats, indent=2), encoding="utf-8")
        card_out = GALLERY_DIR / f"{gid}.png"
        print(f"  [{gid:6s}] {total_tris:4d} tris ({len(parts_cfg)} parts) -> {card_out.name}")
        subprocess.run(
            ["node", str(SCRIPT_DIR / "render_cards.mjs"), str(obj_out), str(stats_path), str(card_out)],
            check=True,
        )
        shutil.copy2(obj_out, batch_icons_dir / f"{gid}.obj")

    if any_err:
        print("ERROR: OBJ audit failed on one or more parts!", file=sys.stderr)
        sys.exit(1)

    # Save updated indices
    GUN_PARTS_INDEX.write_text(json.dumps(gun_parts_json, indent=2) + "\n", encoding="utf-8")
    GUN_BUILDS_PATH.write_text(json.dumps(gun_builds_json, indent=2) + "\n", encoding="utf-8")
    RAIL_POSITIONS_PATH.write_text(json.dumps(rail_pos_json, indent=2) + "\n", encoding="utf-8")
    MC_LANG_PATH.write_text(json.dumps(lang_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Render 128x128 transparent GUI icons for all new parts + weapons
    print(f"  Rendering 128x128 icons for {exported_parts + len(guns)} assets...")
    subprocess.run(
        ["node", str(SCRIPT_DIR / "render_icons.mjs"), str(batch_icons_dir), str(ICON_DIR)],
        check=True,
    )
    print(f"=== Batch {batch_name} DONE ({exported_parts} parts, {len(guns)} guns) ===")


def register_new_calibers(calibers: list[dict]) -> None:
    """Generate rounds, boxes, reframed 128x128 ammo box icons & data JSONs for new calibers.

    Each entry in `calibers`:
      caliber: str (exact key, e.g. "5.45x39")
      short: str (file id slug, e.g. "545")
      title: str (display title, e.g. "5.45x39mm")
      round_template: str (template name prefix in scripts/guns/templates/, e.g. "545")
      box_template: str (e.g. "box_slender.png", "box_pistol.png", "box_shell.png")
      box_tint: tuple[int, int, int] (RGB tint accent for the box card)
      kinds: dict[str, tuple[str, dict]]  (same schema as scripts/guns/rounds.py)
    """
    tpl_dir = REPO_ROOT / "scripts/guns/templates"
    rounds_json = json.loads(ROUNDS_INDEX.read_text(encoding="utf-8"))
    rounds_set = set(rounds_json["rounds"])
    lang_json = json.loads(MC_LANG_PATH.read_text(encoding="utf-8"))

    MC_FLAT_TEX_DIR.mkdir(parents=True, exist_ok=True)
    MC_FLAT_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    ROUND_DIR.mkdir(parents=True, exist_ok=True)

    stripe_colors = {
        "fmj": (212, 174, 68),
        "ap": (44, 48, 54),
        "jhp": (62, 152, 82),
        "subsonic": (64, 118, 192),
        "tracer": (214, 72, 48),
        "match": (228, 232, 238),
        "buck": (184, 46, 46),
        "buck4": (54, 148, 72),
        "bird": (58, 112, 196),
        "slug": (224, 224, 224),
    }

    for cal in calibers:
        cname = cal["caliber"]
        short = cal["short"]
        ctitle = cal["title"]
        rtpl = cal["round_template"]
        btpl_name = cal["box_template"]
        btint = cal.get("box_tint", (120, 128, 112))

        box_src = Image.open(tpl_dir / btpl_name).convert("RGBA")

        for kind, (ktitle, nums) in cal["kinds"].items():
            rid = f"round_{short}_{kind}"
            bid = f"box_{short}_{kind}"
            oa_rid = f"oa:{rid}"

            # 1. Data JSON
            rdata = {"caliber": cname, **nums}
            (ROUND_DIR / f"{rid}.json").write_text(json.dumps(rdata, indent=2) + "\n", encoding="utf-8")
            if oa_rid not in rounds_set:
                rounds_json["rounds"].append(oa_rid)
                rounds_set.add(oa_rid)

            # 2. Round icon from template
            if cname in ("10 gauge", "20 gauge", ".410 bore"):
                cand = tpl_dir / f"shell_crimp_{short}.png"
                rsrc = Image.open(cand if cand.exists() else tpl_dir / "shell_crimp.png").convert("RGBA")
            else:
                suffix = "hollow" if kind == "jhp" else ("blunt" if kind == "subsonic" else "pointed")
                cand = tpl_dir / f"{rtpl}_{suffix}.png"
                if not cand.exists():
                    cand = tpl_dir / f"{rtpl}_pointed.png"
                rsrc = Image.open(cand).convert("RGBA")

            r_icon = _reframe_128_icon(rsrc, max_dim=96)
            r_icon.save(MC_FLAT_TEX_DIR / f"{rid}.png")

            # 3. Box icon tinted cleanly with stripe band & reframed <=100x100
            b_img = box_src.copy()
            px = b_img.load()
            bw, bh = b_img.size
            scol = stripe_colors.get(kind, (212, 174, 68))
            for y in range(bh):
                for x in range(bw):
                    r, g, b, a = px[x, y]
                    if a == 0:
                        continue
                    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                    # Add crisp colored band across lower third
                    if int(bh * 0.62) <= y <= int(bh * 0.78):
                        nr = int(min(255, scol[0] * (0.45 + 0.75 * lum)))
                        ng = int(min(255, scol[1] * (0.45 + 0.75 * lum)))
                        nb = int(min(255, scol[2] * (0.45 + 0.75 * lum)))
                    else:
                        nr = int(min(255, btint[0] * (0.42 + 0.85 * lum)))
                        ng = int(min(255, btint[1] * (0.42 + 0.85 * lum)))
                        nb = int(min(255, btint[2] * (0.42 + 0.85 * lum)))
                    px[x, y] = (nr, ng, nb, a)

            b_icon = _reframe_128_icon(b_img, max_dim=98)
            b_icon.save(MC_FLAT_TEX_DIR / f"{bid}.png")

            # 4. Flat models & item definitions
            for iid in (rid, bid):
                mjson = {
                    "parent": "minecraft:item/generated",
                    "textures": {"layer0": f"oa:item/flat/{iid}"},
                }
                (MC_FLAT_MODEL_DIR / f"{iid}.json").write_text(json.dumps(mjson, separators=(",", ":")) + "\n", encoding="utf-8")
                ijson = {"model": {"type": "minecraft:model", "model": f"oa:item/flat/{iid}"}}
                (MC_ITEMS_DIR / f"{iid}.json").write_text(json.dumps(ijson, separators=(",", ":")) + "\n", encoding="utf-8")

            # 5. Lang keys
            lang_json[f"item.oa.{rid}"] = f"{ctitle} {ktitle}"
            lang_json[f"item.oa.{bid}"] = f"{ctitle} {ktitle} Box"

        print(f"  [CAL] {ctitle:16s} ({len(cal['kinds'])} rounds + boxes + 128x128 icons)")

    ROUNDS_INDEX.write_text(json.dumps(rounds_json, indent=2) + "\n", encoding="utf-8")
    MC_LANG_PATH.write_text(json.dumps(lang_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
