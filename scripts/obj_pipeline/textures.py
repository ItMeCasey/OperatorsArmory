"""Shared 256x256 PBR-style diffuse texture palette for OperatorsArmory .obj models.

Generates crisp, tileable satin anodized aluminum, flat phosphate steel, coyote FDE
polymer, matte black cavity/rubber, machined steel, brass, sapphire front objective
lens, rear 2 MOA red-dot ocular lens, parabolic light reflector, laser lens, and
amber accent textures directly into assets/oa/textures/item/gun_obj/.
"""
from __future__ import annotations

import math
import pathlib
import numpy as np
from PIL import Image

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT_OUT = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj"
SIZE = 256

# (material_name, filename, Kd_rgb, Ks_rgb, Ns)
MATERIAL_DEFS = [
    ("gunmetal",    "tex_gunmetal.png",     (0.30, 0.33, 0.38), (0.42, 0.46, 0.52), 52.0),
    ("phosphate",   "tex_phosphate.png",    (0.175, 0.19, 0.215), (0.28, 0.30, 0.34), 32.0),
    ("cavity",      "tex_cavity.png",       (0.04, 0.05, 0.06), (0.03, 0.03, 0.04), 8.0),
    ("steel",       "tex_steel_accent.png", (0.50, 0.53, 0.58), (0.72, 0.75, 0.80), 74.0),
    ("polymer_fde", "tex_polymer_fde.png",  (0.37, 0.33, 0.25), (0.12, 0.11, 0.09), 14.0),
    ("polymer_tan", "tex_polymer_tan.png",  (0.32, 0.29, 0.22), (0.12, 0.11, 0.09), 14.0),
    ("rubber",      "tex_rubber.png",       (0.10, 0.11, 0.12), (0.06, 0.06, 0.07), 10.0),
    ("brass",       "tex_brass.png",        (0.71, 0.57, 0.28), (0.82, 0.70, 0.40), 76.0),
    ("optic_front", "tex_optic_front.png",  (0.85, 0.94, 1.00), (0.95, 0.98, 1.00), 96.0),
    ("optic_rear",  "tex_optic_rear.png",   (0.90, 0.94, 1.00), (0.95, 0.98, 1.00), 96.0),
    ("light_lens",  "tex_light_lens.png",   (0.90, 0.92, 0.94), (0.95, 0.96, 0.98), 96.0),
    ("laser_lens",  "tex_laser_lens.png",   (0.95, 0.25, 0.22), (0.85, 0.35, 0.30), 84.0),
    ("amber",       "tex_amber_accent.png", (0.88, 0.60, 0.13), (0.58, 0.44, 0.18), 42.0),
    ("wood",        "tex_wood.png",         (0.45, 0.27, 0.13), (0.20, 0.14, 0.08), 18.0),
    ("bakelite",    "tex_bakelite.png",     (0.42, 0.17, 0.08), (0.30, 0.15, 0.08), 32.0),
    ("od_green",    "tex_od_green.png",     (0.26, 0.30, 0.21), (0.14, 0.15, 0.11), 16.0),
    ("blued_steel", "tex_blued_steel.png",  (0.19, 0.22, 0.28), (0.58, 0.62, 0.72), 72.0),
]


def _clamp_u8(arr: np.ndarray) -> np.ndarray:
    return np.clip(arr, 0, 255).astype(np.uint8)


def _save_rgb(out_dir: pathlib.Path, name: str, arr: np.ndarray) -> None:
    Image.fromarray(_clamp_u8(arr), mode="RGB").save(out_dir / name)


def generate_textures(out_dir: pathlib.Path = DEFAULT_OUT, seed: int = 19) -> list[pathlib.Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    ux = x / SIZE * 2.0 * math.pi
    uy = y / SIZE * 2.0 * math.pi

    def make_anodized_gunmetal(name: str, base_rgb: tuple[int, int, int]) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = base_rgb
        brush = np.sin(uy * 6.0) * 2.4 + np.sin(uy * 18.0) * 1.1
        satin = (np.sin(ux) * 0.45 + np.cos(uy * 2.0) * 0.55 + np.sin(ux + uy) * 0.30) * 5.6
        fine = rng.normal(0, 2.1, (SIZE, SIZE))
        img[:, :, 0] += fine + brush * 0.90 + satin * 0.92
        img[:, :, 1] += fine + brush * 0.98 + satin * 0.98
        img[:, :, 2] += fine + brush * 1.12 + satin * 1.12
        _save_rgb(out_dir, name, img)

    def make_phosphate_steel(name: str, base_rgb: tuple[int, int, int]) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = base_rgb
        broad = np.cos(uy * 1.5) * 3.4 + np.sin(ux * 1.5) * 1.8
        fine = rng.normal(0, 3.2, (SIZE, SIZE))
        img += (fine + broad)[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_matte_cavity(name: str) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = (11, 12, 14)
        img += rng.normal(0, 1.1, (SIZE, SIZE))[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_fde_polymer(name: str, base_rgb: tuple[int, int, int], stipple_amp: float = 3.6) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = base_rgb
        cloud = (np.sin(ux * 2.0 + 0.4) * np.cos(uy * 2.0) * 0.55 + np.sin(ux - uy) * 0.35) * 3.8
        diamond = (np.sin((x + y) * 1.15) * np.sin((x - y) * 1.15)) * (stipple_amp * 0.5)
        fine = rng.normal(0, 2.0, (SIZE, SIZE))
        img += (cloud + diamond + fine)[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_rubber(name: str, base_rgb: tuple[int, int, int]) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = base_rgb
        ribs = np.sin(y / SIZE * math.pi * 24.0) * 4.8
        fine = rng.normal(0, 1.5, (SIZE, SIZE))
        img += (ribs + fine)[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_machined_steel(name: str) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = (128, 136, 148)
        satin = (np.sin(uy * 2.0) * 0.6 + np.cos(ux) * 0.4) * 10.0
        fine = rng.normal(0, 2.0, (SIZE, SIZE))
        img += (satin + fine)[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_brass(name: str) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = (182, 146, 72)
        satin = np.sin(uy * 2.0) * 11.0
        fine = rng.normal(0, 1.8, (SIZE, SIZE))
        img[:, :, 0] += fine + satin * 1.05
        img[:, :, 1] += fine + satin * 0.90
        img[:, :, 2] += fine * 0.6 + satin * 0.45
        _save_rgb(out_dir, name, img)

    def make_optic_front(name: str) -> None:
        nx = (x - SIZE * 0.5) / (SIZE * 0.5)
        ny = (y - SIZE * 0.5) / (SIZE * 0.5)
        r = np.sqrt(nx * nx + ny * ny)
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        falloff = 1.0 - np.clip(r, 0, 1) ** 1.4
        img[:, :, 0] = 6 + falloff * 14
        img[:, :, 1] = 22 + falloff * 48
        img[:, :, 2] = 34 + falloff * 68
        d1 = np.exp(-((nx * 0.85 + ny + 0.28) ** 2) / 0.032) * 58.0
        d2 = np.exp(-((nx * 0.85 + ny - 0.36) ** 2) / 0.018) * 26.0
        em = np.exp(-((r - 0.62) ** 2) / 0.03) * 22.0
        img[:, :, 0] += (d1 + d2) * 0.42
        img[:, :, 1] += (d1 + d2) * 0.92 + em * 0.95
        img[:, :, 2] += (d1 + d2) * 1.15 + em * 0.60
        vignette = np.clip((r - 0.72) / 0.22, 0.0, 1.0)
        img *= (1.0 - vignette[:, :, None] * 0.90)
        _save_rgb(out_dir, name, img)

    def make_optic_rear(name: str) -> None:
        nx = (x - SIZE * 0.5) / (SIZE * 0.5)
        ny = (y - SIZE * 0.5) / (SIZE * 0.5)
        r = np.sqrt(nx * nx + ny * ny)
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        falloff = 1.0 - np.clip(r, 0, 1) ** 1.6
        img[:, :, 0] = 10 + falloff * 14
        img[:, :, 1] = 18 + falloff * 24
        img[:, :, 2] = 24 + falloff * 32
        diag = np.exp(-((nx + ny + 0.44) ** 2) / 0.035) * 20.0
        img[:, :, 0] += diag * 0.55
        img[:, :, 1] += diag * 0.80
        img[:, :, 2] += diag * 1.00
        dot_halo = np.exp(-(r * r) / (2 * 0.055 ** 2))
        dot_core = np.exp(-(r * r) / (2 * 0.022 ** 2))
        img[:, :, 0] += dot_halo * 165 + dot_core * 255
        img[:, :, 1] += dot_halo * 14 + dot_core * 90
        img[:, :, 2] += dot_halo * 8 + dot_core * 42
        vignette = np.clip((r - 0.72) / 0.22, 0.0, 1.0)
        img *= (1.0 - vignette[:, :, None] * 0.90)
        _save_rgb(out_dir, name, img)

    def make_light_lens(name: str) -> None:
        nx = (x - SIZE * 0.5) / (SIZE * 0.5)
        ny = (y - SIZE * 0.5) / (SIZE * 0.5)
        r = np.sqrt(nx * nx + ny * ny)
        angle = np.arctan2(ny, nx)
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        bowl = 26 + np.exp(-((r - 0.54) ** 2) / 0.045) * 62.0 + np.sin(angle * 24.0) * 4.0 * np.clip(r, 0.2, 0.8)
        inner_ring = np.exp(-((r - 0.28) ** 2) / 0.008) * 34.0
        die = np.exp(-(r * r) / (2 * 0.085 ** 2)) * 185.0
        glint = np.exp(-((nx + ny + 0.26) ** 2) / 0.022) * 36.0 * (r < 0.82)
        img[:, :, 0] = bowl * 0.94 + inner_ring + die * 1.00 + glint * 0.90
        img[:, :, 1] = bowl * 0.96 + inner_ring + die * 0.96 + glint * 0.95
        img[:, :, 2] = bowl * 1.02 + inner_ring + die * 0.82 + glint * 1.05
        outer = np.clip((r - 0.72) / 0.20, 0.0, 1.0)
        img *= (1.0 - outer[:, :, None] * 0.88)
        _save_rgb(out_dir, name, img)

    def make_laser_lens(name: str) -> None:
        nx = (x - SIZE * 0.5) / (SIZE * 0.5)
        ny = (y - SIZE * 0.5) / (SIZE * 0.5)
        r = np.sqrt(nx * nx + ny * ny)
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :, 0] = 28 + np.exp(-(r * r) / 0.12) * 195
        img[:, :, 1] = 8 + np.exp(-(r * r) / 0.025) * 48
        img[:, :, 2] = 10 + np.exp(-(r * r) / 0.03) * 32
        vignette = np.clip((r - 0.68) / 0.22, 0.0, 1.0)
        img *= (1.0 - vignette[:, :, None] * 0.88)
        _save_rgb(out_dir, name, img)

    def make_amber_accent(name: str) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = (224, 152, 34)
        img += rng.normal(0, 2.0, (SIZE, SIZE))[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_wood(name: str) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = (114, 68, 34)
        warp = np.sin(ux * 1.5 + np.cos(uy * 2.0) * 0.6) * 0.9
        grain = np.sin(uy * 7.0 + warp * 2.4) * 14.0 + np.sin(uy * 19.0 + warp) * 5.0
        fine = rng.normal(0, 2.2, (SIZE, SIZE))
        img[:, :, 0] += grain * 1.05 + fine
        img[:, :, 1] += grain * 0.68 + fine * 0.8
        img[:, :, 2] += grain * 0.36 + fine * 0.6
        _save_rgb(out_dir, name, img)

    def make_bakelite(name: str) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = (108, 44, 21)
        swirl = (np.sin(ux * 2.0 + np.sin(uy * 3.0)) * 0.6 + np.cos(uy * 2.5 - ux) * 0.4) * 14.0
        fine = rng.normal(0, 2.2, (SIZE, SIZE))
        img[:, :, 0] += swirl * 1.12 + fine
        img[:, :, 1] += swirl * 0.48 + fine * 0.7
        img[:, :, 2] += swirl * 0.18 + fine * 0.5
        _save_rgb(out_dir, name, img)

    def make_od_green(name: str) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = (66, 76, 54)
        cloud = (np.sin(ux * 2.0) * np.cos(uy * 2.0) * 0.55 + np.sin(ux + uy) * 0.35) * 4.0
        stipple = (np.sin((x + y) * 1.1) * np.sin((x - y) * 1.1)) * 2.0
        fine = rng.normal(0, 2.1, (SIZE, SIZE))
        img += (cloud + stipple + fine)[:, :, None]
        _save_rgb(out_dir, name, img)

    def make_blued_steel(name: str) -> None:
        img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        img[:, :] = (48, 56, 71)
        brush = np.sin(uy * 8.0) * 2.2
        satin = (np.sin(ux) * 0.4 + np.cos(uy * 2.0) * 0.65) * 6.8
        fine = rng.normal(0, 2.0, (SIZE, SIZE))
        img[:, :, 0] += fine + brush * 0.85 + satin * 0.88
        img[:, :, 1] += fine + brush * 0.96 + satin * 0.98
        img[:, :, 2] += fine + brush * 1.25 + satin * 1.28
        _save_rgb(out_dir, name, img)

    make_anodized_gunmetal("tex_gunmetal.png", (77, 85, 97))
    make_phosphate_steel("tex_phosphate.png", (44, 48, 55))
    make_matte_cavity("tex_cavity.png")
    make_machined_steel("tex_steel_accent.png")
    make_fde_polymer("tex_polymer_fde.png", (95, 84, 64), stipple_amp=3.8)
    make_fde_polymer("tex_polymer_tan.png", (82, 73, 56), stipple_amp=3.0)
    make_rubber("tex_rubber.png", (25, 27, 30))
    make_brass("tex_brass.png")
    make_optic_front("tex_optic_front.png")
    make_optic_rear("tex_optic_rear.png")
    make_light_lens("tex_light_lens.png")
    make_laser_lens("tex_laser_lens.png")
    make_amber_accent("tex_amber_accent.png")
    make_wood("tex_wood.png")
    make_bakelite("tex_bakelite.png")
    make_od_green("tex_od_green.png")
    make_blued_steel("tex_blued_steel.png")

    written = sorted(out_dir.glob("*.png"))
    return written


def write_mc_mtl(out_path: pathlib.Path, tex_prefix: str = "oa:item/gun_obj") -> None:
    """Write a NeoForge 26.3 compatible .mtl referencing Minecraft atlas sprite IDs."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# OperatorsArmory shared low-poly beveled weapon materials (NeoForge 26.3)", ""]
    for name, fname, kd, ks, ns in MATERIAL_DEFS:
        sprite = f"{tex_prefix}/{pathlib.Path(fname).stem}"
        lines += [
            f"newmtl {name}",
            "Ka 0.12 0.12 0.12",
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
    """Write a standard relative-path .mtl for Three.js showcase/icon rendering."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# OperatorsArmory viewer materials", ""]
    for name, fname, kd, ks, ns in MATERIAL_DEFS:
        lines += [
            f"newmtl {name}",
            "Ka 0.12 0.12 0.12",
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
    files = generate_textures()
    print(f"Generated {len(files)} crisp {SIZE}x{SIZE} textures in {DEFAULT_OUT}")
