"""Draws the Departures theme for Barely Core's screens: python scripts/departures_theme.py

The mod brings the theme along, so a server that blocks the players' own resource packs keeps it. The drawing tools are Barely Core's,
scripts/make_themes.py in the BarelyCore folder beside this one, or in the folder that BARELYCORE names.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "version-26.3/src/main/resources/assets"
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(os.environ.get("BARELYCORE", ROOT.parent / "BarelyCore")) / "scripts"))
from make_themes import Pic, Theme, mix  # noqa: E402


def departures():
    """A station's flap board, standing still."""
    t = Theme("departures", "Departures", "dark",
              "#17171A #4A4A52 #2B2B31 #212126 #3C3C44 #F0E6C4 #A89F86 #28FFFFFF #F0A020 #3A3A42")
    p = Pic(80, 80, t.c["panel"]); p.noise(t.r, 2)
    p.edge("#0B0B0D"), p.bevel("#6A6A74", "#34343A", 1), p.edge("#26262B", 2), p.edge("#0E0E10", 3)
    for x in (4, 74):
        for y in (4, 74): p.fill(x, y, 2, 2, "#5C5C66"), p.px(x + 1, y + 1, "#0B0B0D")
    t.part("panel", p, 8)

    def flap(p, light, dark, inset):
        """Two halves with the gap between them, and the pins the flaps turn on."""
        w, h = p.w - 2 * inset, p.h // 2 - inset
        p.fill(inset, inset, w, h, light), p.fill(inset, p.h // 2, w, h, dark)
        p.fill(inset, p.h // 2 - 1, w, 1, mix(dark, "#000000", .4))
        for x in (inset, p.w - 1 - inset): p.fill(x, p.h // 2 - 2, 1, 3, "#5C5C66")

    def button(w, h, state):
        up = .12 if state == "hovered" else 0
        p = Pic(w, h); flap(p, mix("#34343B", t.solid("text"), up), mix("#29292E", t.solid("text"), up), 1)
        p.edge(t.solid("accent" if state == "selected" else "border"))
        return p

    def slot():
        p = Pic(18, 18, t.c["slot"]); p.bevel("#0B0B0D", "#45454D"); return p
    t.controls(slot, button)
    for name in ("button", "button_hovered", "button_selected"): t.parts[name]["fill"] = "stretch"  # the gap stays in the middle
    fill = Pic(8, 8, t.c["accent"])
    for x in (3, 7): fill.fill(x, 0, 1, 8, "#A86C10")
    t.bars(fill=fill)
    return t


def main():
    t = departures()
    pictures = ASSETS / "departures/textures/gui"
    pictures.mkdir(parents=True, exist_ok=True)
    for name, pic in t.pics.items():
        pic.im.save(pictures / f"{name}.png", optimize=True)
        t.parts[name]["texture"] = f"departures:textures/gui/{name}.png"
    data = {"id": t.id, "name": t.name, "base": t.base, "colors": t.c, "sprites": t.parts}
    file = ASSETS / "barelycore/themes/departures.json"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(len(t.pics), "textures")


if __name__ == "__main__":
    main()
