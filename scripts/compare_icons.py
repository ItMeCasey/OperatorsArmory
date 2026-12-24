"""Compares every inventory slot in the tour's pictures with the icon drawn by scripts/guns, pixel by pixel. Run after client_tour.py."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts/guns"))
import icons  # noqa: E402
from parts import PARTS, SAMPLES, tree  # noqa: E402

guns, bad = icons.by_gun(), 0
items = [(k, t) for k, t in SAMPLES.items()] + [(n, tree(n)) for n in PARTS]
for scale in (2, 3, 4, 5, 6, 8):
    px, off = 16 * scale, []
    fits = {g: icons.fit(t, px) for g, t in guns.items()}
    for page in range(0, len(items), 36):
        shot = np.array(Image.open(ROOT / f"neoforge-26.3/run/screenshots/oa_slots_{scale}_{page // 36}.png").convert("RGB")).astype(int)
        h, w = shot.shape[:2]
        if w // scale < 320 or h // scale < 240:
            sys.exit(f"scale {scale}: the window is too small ({w}x{h})")
        left, top = (-(-w // scale) - 176) // 2, (-(-h // scale) - 166) // 2
        for i, (name, t) in enumerate(items[page:page + 36]):
            x, y = (left + 8 + i % 9 * 18) * scale, (top + (84 + i // 9 * 18 if i < 27 else 142)) * scale
            sc, root = fits[PARTS[t[0]]["gun"]] if t[1] else icons.fit([t], px)
            want = icons.icon(t, sc, root, px)[0].astype(int)
            got = shot[y:y + px, x:x + px]
            if got[0, 0, 0] != 139:  # the slot under the mouse: the game lays white at 32/255 over the icon
                got = np.round((got - 32) / (1 - 32 / 255)).astype(int)
            on = want[..., 3] > 0
            ink = np.abs(got - got[0, 0]).max(-1) > 2
            wrong = int((ink & ~on).sum() + (np.abs(got - want[..., :3]).max(-1)[on] > 3).sum())
            if wrong:
                off.append(f"{name}: {wrong} of {int(on.sum())}")
    bad += len(off)
    print(f"scale {scale}: {len(items)} slots at {px} px, {len(off)} differ", *off[:6], sep="\n  ")
sys.exit(bool(bad))
