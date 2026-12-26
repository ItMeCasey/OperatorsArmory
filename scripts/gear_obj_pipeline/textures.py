"""Shared 256x256 tactical diffuse textures for OperatorsArmory rigid gear .obj models.

Generates tileable Cordura nylon weaves, MOLLE webbing, Velcro loops, anodized
dark/gunmetal hardware, matte rubber, ballistic steel/ceramic/poly plates,
NVG tinted lenses (cyan & green-phosphor), ballistic visor glass, and accents.
Because Minecraft ignores .mtl Ks/Ns specular, subtle tonal cues are baked into
the diffuse maps directly.
"""
from __future__ import annotations

import math
import pathlib
import numpy as np
from PIL import Image

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT_OUT = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gear_obj"
SIZE = 256

# (material_name, filename, Kd_rgb, Ks_rgb, Ns)
MATERIAL_DEFS = [
    ("cordura_coyote",      "tex_cordura_coyote.png",      (0.56, 0.48, 0.34), (0.04, 0.04, 0.04), 8.0),
    ("cordura_coyote_dark", "tex_cordura_coyote_dark.png", (0.43, 0.36, 0.25), (0.03, 0.03, 0.03), 8.0),
    ("cordura_khaki",       "tex_cordura_khaki.png",       (0.60, 0.54, 0.39), (0.04, 0.04, 0.04), 8.0),
    ("cordura_olive",       "tex_cordura_olive.png",       (0.32, 0.38, 0.24), (0.04, 0.04, 0.04), 8.0),
    ("cordura_olive_dark",  "tex_cordura_olive_dark.png",  (0.22, 0.27, 0.17), (0.03, 0.03, 0.03), 8.0),
    ("cordura_olive_molle", "tex_cordura_olive_molle.png", (0.31, 0.37, 0.23), (0.04, 0.04, 0.04), 8.0),
    ("cordura_ranger",      "tex_cordura_ranger.png",      (0.28, 0.31, 0.25), (0.04, 0.04, 0.04), 8.0),
    ("cordura_ranger_dark", "tex_cordura_ranger_dark.png", (0.19, 0.22, 0.17), (0.03, 0.03, 0.03), 8.0),
    ("cordura_navy",        "tex_cordura_navy.png",        (0.18, 0.22, 0.30), (0.04, 0.04, 0.04), 8.0),
    ("cordura_charcoal",    "tex_cordura_charcoal.png",    (0.18, 0.19, 0.20), (0.06, 0.06, 0.06), 12.0),
    ("cordura_slate",       "tex_cordura_slate.png",       (0.32, 0.34, 0.36), (0.05, 0.05, 0.05), 10.0),
    ("admin_pocket_coyote", "tex_admin_pocket_coyote.png", (0.56, 0.48, 0.34), (0.03, 0.03, 0.03), 8.0),
    ("webbing_coyote",      "tex_webbing_coyote.png",      (0.42, 0.35, 0.24), (0.03, 0.03, 0.03), 6.0),
    ("webbing_olive",       "tex_webbing_olive.png",       (0.24, 0.29, 0.18), (0.03, 0.03, 0.03), 6.0),
    ("webbing_ranger",      "tex_webbing_ranger.png",      (0.20, 0.23, 0.18), (0.03, 0.03, 0.03), 6.0),
    ("webbing_navy",        "tex_webbing_navy.png",        (0.14, 0.17, 0.24), (0.03, 0.03, 0.03), 6.0),
    ("velcro_coyote",       "tex_velcro_coyote.png",       (0.46, 0.39, 0.27), (0.01, 0.01, 0.01), 3.0),
    ("velcro_olive",        "tex_velcro_olive.png",        (0.25, 0.30, 0.19), (0.01, 0.01, 0.01), 3.0),
    ("anodized_dark",       "tex_anodized_dark.png",       (0.17, 0.18, 0.20), (0.28, 0.30, 0.32), 48.0),
    ("anodized_gunmetal",   "tex_anodized_gunmetal.png",   (0.29, 0.31, 0.34), (0.35, 0.36, 0.38), 52.0),
    ("rubber_matte",        "tex_rubber_matte.png",        (0.12, 0.12, 0.13), (0.06, 0.06, 0.06), 12.0),
    ("steel_plate",         "tex_steel_plate.png",         (0.36, 0.39, 0.43), (0.45, 0.48, 0.52), 56.0),
    ("ceramic_plate",       "tex_ceramic_plate.png",       (0.76, 0.75, 0.71), (0.14, 0.14, 0.14), 18.0),
    ("poly_plate",          "tex_poly_plate.png",          (0.68, 0.65, 0.56), (0.10, 0.10, 0.10), 14.0),
    ("helmet_steel",        "tex_helmet_steel.png",        (0.26, 0.31, 0.25), (0.28, 0.30, 0.28), 32.0),
    ("nvg_lens_cyan",       "tex_nvg_lens_cyan.png",       (0.18, 0.58, 0.68), (0.45, 0.55, 0.60), 90.0),
    ("nvg_lens_green",      "tex_nvg_lens_green.png",      (0.24, 0.74, 0.34), (0.45, 0.60, 0.45), 90.0),
    ("thermal_lens",        "tex_thermal_lens.png",        (0.22, 0.20, 0.28), (0.55, 0.50, 0.65), 88.0),
    ("visor_glass",         "tex_visor_glass.png",         (0.32, 0.42, 0.48), (0.65, 0.75, 0.80), 92.0),
    ("zip_metal",           "tex_zip_metal.png",           (0.50, 0.52, 0.56), (0.55, 0.55, 0.58), 64.0),
    ("brass_shell",         "tex_brass_shell.png",         (0.72, 0.57, 0.26), (0.75, 0.65, 0.36), 72.0),
    ("shell_red",           "tex_shell_red.png",           (0.62, 0.15, 0.14), (0.22, 0.10, 0.10), 24.0),
    ("shell_blue",          "tex_shell_blue.png",          (0.17, 0.31, 0.58), (0.20, 0.25, 0.35), 24.0),
    ("amber_tag",           "tex_amber_tag.png",           (0.86, 0.58, 0.14), (0.35, 0.28, 0.12), 28.0),
    # Melee, grenades, flares & smoke bands
    ("blade_steel",         "tex_blade_steel.png",         (0.72, 0.75, 0.79), (0.68, 0.70, 0.74), 82.0),
    ("blade_dark",          "tex_blade_dark.png",          (0.24, 0.26, 0.29), (0.40, 0.42, 0.46), 54.0),
    ("wood_walnut",         "tex_wood_walnut.png",         (0.42, 0.27, 0.16), (0.08, 0.06, 0.05), 14.0),
    ("handle_red",          "tex_handle_red.png",          (0.68, 0.16, 0.14), (0.24, 0.12, 0.12), 28.0),
    ("olive_drab",          "tex_olive_drab.png",          (0.34, 0.39, 0.25), (0.14, 0.15, 0.12), 22.0),
    ("olive_drab_dark",     "tex_olive_drab_dark.png",     (0.23, 0.27, 0.17), (0.12, 0.13, 0.10), 20.0),
    ("spoon_steel",         "tex_spoon_steel.png",         (0.38, 0.41, 0.36), (0.35, 0.37, 0.34), 40.0),
    ("mark_yellow",         "tex_mark_yellow.png",         (0.88, 0.70, 0.16), (0.22, 0.20, 0.10), 26.0),
    ("mark_red",            "tex_mark_red.png",            (0.78, 0.19, 0.15), (0.22, 0.10, 0.10), 26.0),
    ("flare_white",         "tex_flare_white.png",         (0.82, 0.80, 0.74), (0.10, 0.10, 0.10), 14.0),
    ("smoke_blue",          "tex_smoke_blue.png",          (0.20, 0.42, 0.78), (0.18, 0.22, 0.28), 24.0),
    ("smoke_green",         "tex_smoke_green.png",         (0.22, 0.62, 0.30), (0.18, 0.24, 0.18), 24.0),
    ("smoke_orange",        "tex_smoke_orange.png",        (0.88, 0.44, 0.14), (0.22, 0.16, 0.10), 24.0),
    ("smoke_purple",        "tex_smoke_purple.png",        (0.48, 0.24, 0.68), (0.20, 0.16, 0.24), 24.0),
    ("smoke_red",           "tex_smoke_red.png",           (0.78, 0.18, 0.18), (0.22, 0.12, 0.12), 24.0),
    ("smoke_white",         "tex_smoke_white.png",         (0.86, 0.86, 0.84), (0.14, 0.14, 0.14), 20.0),
    ("smoke_yellow",        "tex_smoke_yellow.png",        (0.88, 0.76, 0.18), (0.22, 0.20, 0.10), 24.0),
]


def _clamp_u8(arr: np.ndarray) -> np.ndarray:
    return np.clip(arr, 0, 255).astype(np.uint8)


def _save_rgb(out_dir: pathlib.Path, name: str, arr: np.ndarray) -> None:
    Image.fromarray(_clamp_u8(arr), mode="RGB").save(out_dir / name)


def generate_textures(out_dir: pathlib.Path = DEFAULT_OUT, seed: int = 42) -> list[pathlib.Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    ux = x / SIZE * 2.0 * math.pi
    uy = y / SIZE * 2.0 * math.pi

    def make_cordura(name: str, rgb: tuple[int, int, int], weave_amp: float = 7.0, molle: bool = False) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = rgb
        # Ripstop cross-weave baked into diffuse
        wx = np.sin(x * math.pi * 0.5)
        wy = np.sin(y * math.pi * 0.5)
        weave = (wx * wy) * weave_amp
        grid_x = ((x % 32) == 0).astype(np.float32) * (-6.5)
        grid_y = ((y % 32) == 0).astype(np.float32) * (-6.5)
        cloud = np.sin(ux * 2.0) * np.cos(uy * 2.0) * 4.5
        noise = rng.normal(0, 2.6, (SIZE, SIZE))
        img += (weave + grid_x + grid_y + cloud + noise)[:, :, None]
        if molle:
            # Horizontal PALS/MOLLE webbing bands + vertical bartack stitches
            for row_y in range(20, SIZE, 64):
                band = (y >= row_y) & (y < row_y + 22)
                img[band] *= 0.80
                hi = (y == row_y) | (y == row_y + 21)
                img[hi] += 10.0
                for sx in range(16, SIZE, 48):
                    stitch = band & (x >= sx) & (x < sx + 4)
                    img[stitch] *= 0.72
        _save_rgb(out_dir, name, img)

    def make_webbing(name: str, rgb: tuple[int, int, int]) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = rgb
        ribs = np.sin(y * math.pi * 0.75) * 9.0
        border = ((x < 10) | (x > SIZE - 11)).astype(np.float32) * (-12.0)
        noise = rng.normal(0, 2.0, (SIZE, SIZE))
        img += (ribs + border + noise)[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_velcro(name: str, rgb: tuple[int, int, int]) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = rgb
        fuzz = rng.normal(0, 8.5, (SIZE, SIZE))
        edge = ((x < 6) | (x > SIZE - 7) | (y < 6) | (y > SIZE - 7)).astype(np.float32) * (-14.0)
        img += (fuzz + edge)[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_admin_pocket(name: str, rgb: tuple[int, int, int]) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = rgb
        weave = (np.sin(x * math.pi * 0.5) * np.sin(y * math.pi * 0.5)) * 6.0
        img += (weave + rng.normal(0, 2.2, (SIZE, SIZE)))[:, :, None]
        # Stitched perimeter
        dash = ((x // 8 + y // 8) % 2 == 0)
        border = ((x == 10) | (x == SIZE - 11) | (y == 10) | (y == SIZE - 11)) & dash
        img[border] *= 0.62
        # Horizontal zipper track near top
        zy = 62
        img[(y >= zy - 8) & (y <= zy + 8)] = (26, 26, 28)
        teeth = (y >= zy - 2) & (y <= zy + 2) & ((x % 6) < 3)
        img[teeth] = (145, 148, 154)
        # Slider + pull tab
        img[(y >= zy - 12) & (y <= zy + 12) & (x >= 114) & (x <= 138)] = (66, 70, 76)
        img[(y >= zy + 10) & (y <= zy + 28) & (x >= 122) & (x <= 130)] = (40, 38, 34)
        # Lower MOLLE rows
        for row_y in (170, 212):
            band = (y >= row_y) & (y < row_y + 18) & (x >= 20) & (x < SIZE - 20)
            img[band] *= 0.76
            for sx in range(44, SIZE - 32, 42):
                img[band & (x >= sx) & (x < sx + 4)] *= 0.72
        _save_rgb(out_dir, name, img)

    def make_metal(name: str, rgb: tuple[int, int, int], brush: float = 7.0) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = rgb
        streak = (np.sin(uy * 2.0) * 0.6 + np.cos(ux) * 0.4) * brush
        noise = rng.normal(0, 2.5, (SIZE, SIZE))
        img += (streak + noise)[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_rubber(name: str, rgb: tuple[int, int, int]) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = rgb
        stipple = np.sin(x * 0.9) * np.cos(y * 0.9) * 3.0
        img += (stipple + rng.normal(0, 2.2, (SIZE, SIZE)))[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_lens(name: str, center_rgb: tuple[int, int, int], rim_rgb: tuple[int, int, int]) -> None:
        nx = (x - SIZE * 0.5) / (SIZE * 0.5)
        ny = (y - SIZE * 0.5) / (SIZE * 0.5)
        r = np.clip(np.sqrt(nx * nx + ny * ny), 0.0, 1.0)
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        for c in range(3):
            img[:, :, c] = center_rgb[c] * (1.0 - r ** 1.3) + rim_rgb[c] * (r ** 1.3)
        # Specular crescent highlight baked into diffuse
        hx = nx + 0.28
        hy = ny + 0.28
        glint = np.exp(-(hx * hx + hy * hy) * 14.0) * 95.0
        img += glint[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_solid_grain(name: str, rgb: tuple[int, int, int], amp: float = 4.0) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = rgb
        img += (np.sin(ux * 2.0) * amp * 0.4 + rng.normal(0, amp, (SIZE, SIZE)))[:, :, None]
        _save_rgb(out_dir, name, img)

    make_cordura("tex_cordura_coyote.png", (143, 122, 87))
    make_cordura("tex_cordura_coyote_dark.png", (110, 92, 64))
    make_cordura("tex_cordura_khaki.png", (153, 138, 100))
    make_cordura("tex_cordura_olive.png", (82, 97, 61))
    make_cordura("tex_cordura_olive_dark.png", (56, 69, 43))
    make_cordura("tex_cordura_olive_molle.png", (80, 94, 59), molle=True)
    make_cordura("tex_cordura_ranger.png", (71, 79, 64))
    make_cordura("tex_cordura_ranger_dark.png", (49, 56, 44))
    make_cordura("tex_cordura_navy.png", (46, 56, 77))
    make_cordura("tex_cordura_charcoal.png", (46, 48, 52), weave_amp=4.5)
    make_cordura("tex_cordura_slate.png", (82, 87, 92), weave_amp=5.0)
    make_admin_pocket("tex_admin_pocket_coyote.png", (143, 122, 87))
    make_webbing("tex_webbing_coyote.png", (107, 89, 61))
    make_webbing("tex_webbing_olive.png", (61, 74, 46))
    make_webbing("tex_webbing_ranger.png", (51, 59, 46))
    make_webbing("tex_webbing_navy.png", (36, 43, 61))
    make_velcro("tex_velcro_coyote.png", (117, 99, 69))
    make_velcro("tex_velcro_olive.png", (64, 77, 48))
    make_metal("tex_anodized_dark.png", (43, 46, 51), brush=5.5)
    make_metal("tex_anodized_gunmetal.png", (74, 79, 87), brush=7.5)
    make_rubber("tex_rubber_matte.png", (30, 31, 33))
    make_metal("tex_steel_plate.png", (92, 99, 110), brush=9.0)
    make_solid_grain("tex_ceramic_plate.png", (194, 191, 181), amp=4.5)
    make_solid_grain("tex_poly_plate.png", (173, 166, 143), amp=3.5)
    make_metal("tex_helmet_steel.png", (66, 79, 64), brush=6.0)
    make_lens("tex_nvg_lens_cyan.png", (68, 210, 232), (10, 38, 52))
    make_lens("tex_nvg_lens_green.png", (86, 224, 112), (12, 46, 22))
    make_lens("tex_thermal_lens.png", (112, 92, 138), (22, 18, 30))
    make_lens("tex_visor_glass.png", (118, 152, 174), (42, 62, 74))
    make_metal("tex_zip_metal.png", (128, 133, 143), brush=10.0)
    make_metal("tex_brass_shell.png", (184, 146, 66), brush=8.0)
    make_solid_grain("tex_shell_red.png", (158, 38, 36), amp=3.5)
    make_solid_grain("tex_shell_blue.png", (43, 79, 148), amp=3.5)
    make_solid_grain("tex_amber_tag.png", (219, 148, 36), amp=3.0)
    # Melee, grenades, flares & smoke bands
    make_metal("tex_blade_steel.png", (184, 191, 201), brush=12.0)
    make_metal("tex_blade_dark.png", (61, 66, 74), brush=8.0)
    wood = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    wood[:, :] = (107, 69, 41)
    grain = np.sin(x * 0.22 + np.sin(y * 0.04) * 3.0) * 10.0 + np.sin(x * 0.65) * 4.0
    wood += (grain + rng.normal(0, 2.8, (SIZE, SIZE)))[:, :, None]
    _save_rgb(out_dir, "tex_wood_walnut.png", wood)
    make_metal("tex_handle_red.png", (173, 41, 36), brush=4.5)
    make_metal("tex_olive_drab.png", (87, 99, 64), brush=4.0)
    make_metal("tex_olive_drab_dark.png", (59, 69, 43), brush=4.0)
    make_metal("tex_spoon_steel.png", (97, 105, 92), brush=7.0)
    make_solid_grain("tex_mark_yellow.png", (224, 179, 41), amp=3.0)
    make_solid_grain("tex_mark_red.png", (199, 48, 38), amp=3.0)
    make_solid_grain("tex_flare_white.png", (209, 204, 189), amp=3.5)
    make_solid_grain("tex_smoke_blue.png", (51, 107, 199), amp=3.0)
    make_solid_grain("tex_smoke_green.png", (56, 158, 77), amp=3.0)
    make_solid_grain("tex_smoke_orange.png", (224, 112, 36), amp=3.0)
    make_solid_grain("tex_smoke_purple.png", (122, 61, 173), amp=3.0)
    make_solid_grain("tex_smoke_red.png", (199, 46, 46), amp=3.0)
    make_solid_grain("tex_smoke_white.png", (219, 219, 214), amp=2.5)
    make_solid_grain("tex_smoke_yellow.png", (224, 194, 46), amp=3.0)

    return sorted(out_dir.glob("*.png"))


def write_mc_mtl(out_path: pathlib.Path, tex_prefix: str = "oa:item/gear_obj") -> None:
    """Write NeoForge 26.3 compatible .mtl referencing mod-namespaced atlas sprites."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# OperatorsArmory shared rigid gear materials (NeoForge 26.3)", ""]
    for name, fname, kd, ks, ns in MATERIAL_DEFS:
        sprite = f"{tex_prefix}/{pathlib.Path(fname).stem}"
        lines += [
            f"newmtl {name}",
            "Ka 1.0 1.0 1.0",
            f"Kd {kd[0]:.3f} {kd[1]:.3f} {kd[2]:.3f}",
            f"Ks {ks[0]:.3f} {ks[1]:.3f} {ks[2]:.3f}",
            f"Ns {ns:.1f}",
            "d 1.0",
            "illum 2",
            f"map_Kd {sprite}",
            "",
        ]
    out_path.write_text("\n".join(lines), encoding="utf-8")


def write_viewer_mtl(out_path: pathlib.Path, textures_rel: str = "textures") -> None:
    """Write relative-path .mtl for Three.js showcase card & icon rendering."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# OperatorsArmory rigid gear viewer materials", ""]
    for name, fname, kd, ks, ns in MATERIAL_DEFS:
        lines += [
            f"newmtl {name}",
            "Ka 1.0 1.0 1.0",
            f"Kd {kd[0]:.3f} {kd[1]:.3f} {kd[2]:.3f}",
            f"Ks {ks[0]:.3f} {ks[1]:.3f} {ks[2]:.3f}",
            f"Ns {ns:.1f}",
            "d 1.0",
            "illum 2",
            f"map_Kd {textures_rel}/{fname}",
            "",
        ]
    out_path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    written = generate_textures()
    print(f"Generated {len(written)} crisp {SIZE}x{SIZE} gear textures in {DEFAULT_OUT}")
