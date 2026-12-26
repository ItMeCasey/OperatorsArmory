"""Reframe all 70 ammo box (box_*) GUI icons across all 6 loose_{px}.png sprite sheets
and export 70 standalone 128x128 transparent RGBA copies into gear_obj_icon/.

Does NOT convert ammo boxes to .obj. Only fixes framing so every box fits cleanly
within <=104x104 at 128px (>=12px safe margin on all 4 sides, 100% perimeter alpha=0,
scaled proportionally on 32/48/64/80/96 sheets).
"""
from __future__ import annotations

import json
import pathlib
import numpy as np
from PIL import Image

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
ITEMS_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/items"
MODELS_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/icon"
TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/icon"
STANDALONE_ICON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gear_obj_icon"


def reframe_tile(tile_rgba: np.ndarray, px: int, max_target: int) -> np.ndarray:
    """Crop to non-transparent bbox and resample centered inside max_target x max_target on px x px."""
    a = tile_rgba[:, :, 3]
    ys, xs = np.where(a > 0)
    if len(xs) == 0:
        return np.zeros((px, px, 4), dtype=np.uint8)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    crop = Image.fromarray(tile_rgba[y0:y1, x0:x1], mode="RGBA")
    bw, bh = crop.size
    scale = max_target / max(bw, bh)
    dw = max(1, min(max_target, int(round(bw * scale))))
    dh = max(1, min(max_target, int(round(bh * scale))))
    resized = crop.resize((dw, dh), Image.LANCZOS)
    canvas = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    dx = (px - dw) // 2
    dy = (px - dh) // 2
    canvas.paste(resized, (dx, dy), resized)
    return np.array(canvas)


def main() -> None:
    boxes = sorted(ITEMS_DIR.glob("box_*.json"))
    assert len(boxes) == 70, f"Expected 70 box_*.json, found {len(boxes)}"
    STANDALONE_ICON_DIR.mkdir(parents=True, exist_ok=True)

    for px in (32, 48, 64, 80, 96, 128):
        # Target <= 100px on 128px (>=14px safe margin, well inside <=104px spec)
        max_target = int(px * 100 // 128)
        m = json.loads((MODELS_DIR / f"loose_{px}.json").read_text(encoding="utf-8"))
        sheet_path = TEX_DIR / f"loose_{px}.png"
        sheet = Image.open(sheet_path).convert("RGBA")
        sw, sh = sheet.size
        arr = np.array(sheet)

        ok = 0
        bad = 0
        for bp in boxes:
            d = json.loads(bp.read_text(encoding="utf-8"))
            alone = d["model"]["cases"][0]["model"]["alone"]
            entry = [c for c in alone if c["px"] == px][0]
            idx = entry["sprites"]["oa:" + bp.stem][0]
            uv = m["elements"][idx]["faces"]["south"]["uv"]
            x0, y0, x1, y1 = [round(v * sw / 16.0) for v in uv]
            assert (x1 - x0) == px and (y1 - y0) == px, f"{bp.stem} px={px}: tile {x1-x0}x{y1-y0}"

            new_tile = reframe_tile(arr[y0:y1, x0:x1], px, max_target)
            arr[y0:y1, x0:x1] = new_tile

            # Audit
            a = new_tile[:, :, 3]
            perim = max(int(a[0, :].max()), int(a[-1, :].max()), int(a[:, 0].max()), int(a[:, -1].max()))
            ys, xs = np.where(a > 0)
            bw = int(xs.max() - xs.min() + 1)
            bh = int(ys.max() - ys.min() + 1)
            if perim == 0 and bw <= int(px * 104 // 128) and bh <= int(px * 104 // 128):
                ok += 1
            else:
                bad += 1
                print(f"   [WARN] {bp.stem} px={px}: perim={perim} bbox={bw}x{bh}")

            if px == 128:
                Image.fromarray(new_tile, mode="RGBA").save(STANDALONE_ICON_DIR / f"{bp.stem}.png")

        Image.fromarray(arr, mode="RGBA").save(sheet_path)
        print(f"loose_{px:3d}.png: {ok}/70 OK, {bad} warnings (target max {max_target}px)")


if __name__ == "__main__":
    main()
