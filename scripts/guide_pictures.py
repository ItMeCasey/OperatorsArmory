"""Cuts the guide book's pictures out of the frames scripts/client_tour.py leaves in neoforge-26.3/run/screenshots (3840x2160)."""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "guns"))
import guide  # noqa: E402

FRAMES = ROOT / "neoforge-26.3/run/screenshots"
OUT = ROOT / "version-26.3/src/main/resources/assets/oa/textures/gui/guide"
# picture: frame, left, top, size of the square
CUTS = {
    "bench": ("bench_north", 1560, 560, 1300), "craft": ("craft_tab", 1860, 715, 740),
    "iw4": ("close_iw4", 880, 160, 1740), "zk47": ("close_zk47", 900, 160, 1700), "m9c": ("close_m9c", 1340, 470, 1100),
    "socket": ("gunsmith_8", 780, 330, 1000), "rails": ("rails_everywhere", 760, 330, 1000), "strip": ("field_strip", 380, 330, 1000),
    "magazine": ("fire_tooltip_0", 1640, 760, 640), "aim": ("fire_iw4_aim", 1470, 630, 900), "scope": ("fire_scope", 920, 80, 2000),
    "laser": ("fire_laser", 1700, 560, 1500)}

assert set(CUTS) == set(guide.pictures()), set(CUTS) ^ set(guide.pictures())
OUT.mkdir(parents=True, exist_ok=True)
for name, (frame, x, y, size) in CUTS.items():
    Image.open(FRAMES / f"oa_{frame}.png").convert("RGB").crop((x, y, x + size, y + size)).resize((256, 256), Image.LANCZOS).save(OUT / f"{name}.png", optimize=True)
print(len(CUTS), "pictures")
