"""Gallery pictures of guns and gear, drawn by the mod's own renderer (Diorama cannot draw assembled guns).

  python branding/source/make_gallery.py
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "guns"))
import armor  # noqa: E402,F401  (registers its parts)
import draw  # noqa: E402
import grenades  # noqa: E402,F401
import melee  # noqa: E402,F401
import parts  # noqa: E402

OUT = ROOT / "gallery"
W, H = 1920, 1080


def font(size):
    return ImageFont.truetype("bahnschrift.ttf", size)


def render(items, view):
    """The items drawn large enough to fill a 1200 pixel square, cut to what is there."""
    import numpy as np
    points = np.concatenate([draw.corners_at(name, roll) + np.array(at) for name, at, roll in items])
    lo, hi = (points @ view.T).min(0), (points @ view.T).max(0)
    middle = view.T @ ((lo + hi) / 2)
    scale = 1100 / max((hi - lo)[:2].max(), 1)
    image = Image.fromarray(draw.render(items, view, scale, (1200, 1200), tuple(middle)), "RGBA")
    return image.crop(image.getbbox())


def gun(sample):
    return render([(r[0], r[2], r[5]) for r in parts.assemble(parts.SAMPLES[sample])], draw.view(0, 0))


def single(name):
    return render([(name, (0, 0, 0), 0)], draw.view(-45, 30))


def card(file, title, text, pictures, columns):
    img = Image.new("RGB", (W, H), (9, 22, 28))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line((0, y, W, y), fill=(int(18 - 10 * y / H), int(48 - 28 * y / H), int(58 - 34 * y / H)))
    d.text((70, 44), "OPERATOR'S ARMORY", font=font(40), fill=(255, 154, 60))
    d.text((68, 92), title, font=font(76), fill=(244, 234, 215))
    d.text((72, 190), text, font=font(34), fill=(178, 206, 201))
    rows = (len(pictures) + columns - 1) // columns
    cw, ch = (W - 120) // columns, (H - 330) // rows
    for i, (label, art) in enumerate(pictures):
        x, y = 60 + i % columns * cw, 262 + i // columns * ch
        d.rounded_rectangle((x + 10, y + 10, x + cw - 10, y + ch - 10), 14, fill=(20, 42, 50), outline=(52, 90, 96), width=3)
        k = min((cw - 70) / art.width, (ch - 110) / art.height)
        small = art.resize((max(1, int(art.width * k)), max(1, int(art.height * k))), Image.Resampling.LANCZOS)
        img.paste(small, (x + (cw - small.width) // 2, y + 24 + (ch - 100 - small.height) // 2), small)
        d.text((x + cw // 2, y + ch - 48), label, font=font(30), fill=(244, 234, 215), anchor="mm")
    d.text((W - 60, H - 30), "\u00a9 2026 ItMeCasey Studios", font=font(22), fill=(120, 150, 148), anchor="rm")
    img.save(OUT / file, optimize=True)
    return {"file": file, "title": title, "description": text, "uploaded": None}


def title(name):
    return parts.PARTS[name].get("title", name.replace("_", " ").title())


def row(names):
    return [(title(n), single(n)) for n in names]


OUT.mkdir(exist_ok=True)
images = [
    card("rifles.png", "Rifles", "Every gun is built from parts, and every part shows.",
         [("IW-4", gun("iw4_rails")), ("ZK-47", gun("zk47")), ("IW-10", gun("iw10")), ("AP-30", gun("ap30")), ("LM-95", gun("lm95")), ("DH-2", gun("dh2"))], 2),
    card("other_guns.png", "Pistols, shotguns and more", "Pistols, a revolver, shotguns, submachine guns and machine guns.",
         [("M9C", gun("m9c_full")), ("R6", gun("r6")), ("G-12", gun("g12")), ("M9K", gun("m9k")), ("IW-60", gun("iw60")), ("MG-51", gun("mg51"))], 3),
    card("builds.png", "One rifle, many builds", "Barrels, handguards, stocks, optics and attachments change how a gun looks and shoots.",
         [("Standard", gun("iw4")), ("Long barrel and scope", gun("iw4_long")), ("Irons", gun("iw4_irons")), ("Rails full", gun("iw4_rails"))], 2),
    card("armor.png", "Armor and helmets", "Each piece protects only what it covers.",
         row(["ballistic_helmet", "heavy_helmet", "bastion_helmet", "plate_carrier", "assault_vest", "juggernaut_vest"]), 3),
    card("melee.png", "Melee weapons", "A quick hit and a heavy hit; some open doors.",
         row(["knife_combat", "knife_karambit", "tomahawk", "crowbar", "sledgehammer", "entrenching_shovel"]), 3),
    card("grenades.png", "Grenades", "Frags, a flashbang and colored smoke.",
         row(["grenade_frag", "grenade_mini", "grenade_heavy", "grenade_impact", "grenade_flash", "grenade_smoke_red"]), 3),
]
(OUT / "gallery.json").write_text(json.dumps({"curseforgeProject": None, "mediaPage": None, "images": images}, indent=2) + "\n", encoding="utf-8", newline="\n")
print(len(images), "pictures")
