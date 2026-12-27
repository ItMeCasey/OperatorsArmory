"""Dry-only weapon & magazine sound generator recipes for Operator's Armory.

Workflow:
  1. Place fresh, completely dry (zero reverb / echo / room tail) mono base WAVs in:
       sound-review/dry_bases/caliber_<cal>.wav
       sound-review/dry_bases/suppressed_<cal>.wav   (optional; auto-derived if missing)
       sound-review/dry_bases/mag_out_<material>.wav
       sound-review/dry_bases/mag_in_<material>.wav
       sound-review/dry_bases/rack_<gun>.wav         (optional subtle mechanical overlay)
  2. Run:
       python scripts/guns/sound_recipes.py
     Generates dry, normalized (-1 dBFS) mono 44.1 kHz OGG Vorbis files + round-robin
     variants (<name>.ogg, <name>_2.ogg, <name>_3.ogg) into sound-review/generated/
     for auditioning in sound-review/.
"""
from __future__ import annotations

import argparse
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DEFAULT_BASE_DIR = ROOT / "sound-review" / "dry_bases"
DEFAULT_OUT_DIR = ROOT / "sound-review" / "generated"

SAMPLE_RATE = 44100


@dataclass(frozen=True)
class CaliberSpec:
    id: str
    max_duration: float  # hard dry cut (seconds)
    fade_out: float      # clean tail fade (seconds)
    supp_lowpass: int    # baffle filter cutoff when deriving suppressed_<cal>
    supp_rate: float     # pitch/speed factor for derived suppressed_<cal>
    supp_duration: float


# 13 calibers matching data/oa/round/*.json
CALIBERS: dict[str, CaliberSpec] = {
    "9x19":       CaliberSpec("9x19",       0.18, 0.04, 2100, 1.06, 0.14),
    "45":         CaliberSpec("45",         0.22, 0.05, 1750, 0.96, 0.17),
    "4_6x30":     CaliberSpec("4_6x30",     0.16, 0.035, 2500, 1.12, 0.13),
    "5_8x21":     CaliberSpec("5_8x21",     0.17, 0.035, 2350, 1.08, 0.13),
    "9x39":       CaliberSpec("9x39",       0.22, 0.05, 1450, 0.94, 0.16),
    "357_magnum": CaliberSpec("357_magnum", 0.26, 0.06, 1850, 0.98, 0.18),
    "5_56x45":    CaliberSpec("5_56x45",    0.22, 0.05, 2000, 1.03, 0.16),
    "5_8x42":     CaliberSpec("5_8x42",     0.23, 0.05, 1900, 1.00, 0.16),
    "7_62x39":    CaliberSpec("7_62x39",    0.26, 0.06, 1650, 0.95, 0.18),
    "7_62x51":    CaliberSpec("7_62x51",    0.30, 0.07, 1500, 0.92, 0.20),
    "338":        CaliberSpec("338",        0.34, 0.08, 1400, 0.89, 0.22),
    "12_7x99":    CaliberSpec("12_7x99",    0.40, 0.09, 1150, 0.84, 0.26),
    "12_gauge":   CaliberSpec("12_gauge",   0.28, 0.07, 1300, 0.90, 0.22),
}


@dataclass(frozen=True)
class GunRecipe:
    caliber: str
    rate: float          # pitch/speed shift (barrel length & receiver mass)
    low_gain_db: float   # 90 Hz body shelf/bell
    mid_freq: int        # receiver character freq (Hz)
    mid_gain_db: float   # bark / snap character (dB)
    duration: float      # dry trim (seconds)
    rack_db: float = -15.0  # optional dry mechanical overlay level


# All 24 weapon platforms
GUN_RECIPES: dict[str, GunRecipe] = {
    # 5.56x45
    "iw4":   GunRecipe("5_56x45", 1.02, -0.5, 1900,  1.5, 0.21, -15.0),
    "dh2":   GunRecipe("5_56x45", 0.99,  0.5, 1650,  1.0, 0.22, -15.0),
    "iw60":  GunRecipe("5_56x45", 0.94,  2.5, 1350,  2.0, 0.24, -12.5),
    # 5.8x42
    "lm95":  GunRecipe("5_8x42",  1.03,  0.0, 1800,  1.5, 0.22, -15.0),
    "lm9":   GunRecipe("5_8x42",  0.98,  1.0, 1550,  1.0, 0.23, -14.5),
    # 7.62x39
    "zk47":  GunRecipe("7_62x39", 0.98,  1.5, 1200,  2.8, 0.25, -13.0),
    # 7.62x51
    "iw10":  GunRecipe("7_62x51", 1.01,  0.5, 1750,  1.5, 0.28, -14.5),
    "dh7":   GunRecipe("7_62x51", 0.99,  1.0, 1500,  1.8, 0.29, -14.0),
    "iw7":   GunRecipe("7_62x51", 1.03, -0.5, 2000,  2.0, 0.27, -14.5),
    "ap30":  GunRecipe("7_62x51", 0.95,  2.0, 1400,  1.0, 0.32, -16.0),
    "mg51":  GunRecipe("7_62x51", 0.92,  3.5, 1150,  2.5, 0.31, -12.0),
    # .338
    "sr338": GunRecipe("338",     0.96,  2.5, 1600,  1.5, 0.35, -16.0),
    # 12.7x99
    "ap50":  GunRecipe("12_7x99", 0.95,  3.5, 1300,  2.0, 0.42, -15.0),
    "hmg12": GunRecipe("12_7x99", 0.90,  4.5, 1050,  2.5, 0.40, -11.5),
    # 9x19
    "m9c":   GunRecipe("9x19",    1.05, -1.0, 2100,  1.5, 0.17, -15.5),
    "m9k":   GunRecipe("9x19",    0.99,  0.8, 1700,  1.8, 0.19, -14.0),
    "k9":    GunRecipe("9x19",    1.02,  0.0, 1950,  2.0, 0.18, -14.0),
    # .45
    "m45":   GunRecipe("45",      0.97,  2.0, 1350,  1.5, 0.22, -14.5),
    # 4.6x30
    "k46":   GunRecipe("4_6x30",  1.06, -1.0, 2600,  2.0, 0.16, -15.0),
    # 5.8x21
    "lm92":  GunRecipe("5_8x21",  1.04, -0.5, 2400,  1.5, 0.16, -15.5),
    # 9x39 (integrally suppressed feel / heavy subsonic)
    "vs9":   GunRecipe("9x39",    0.96,  2.0, 1100, -1.0, 0.20, -13.0),
    # .357 Magnum
    "r6":    GunRecipe("357_magnum", 1.00, 1.5, 1600, 2.2, 0.26, -16.0),
    # 12 gauge
    "g12":   GunRecipe("12_gauge", 1.00, 2.0, 1250,  1.5, 0.27, -14.0),
    "sg8":   GunRecipe("12_gauge", 0.94, 3.0, 1100,  2.2, 0.29, -12.5),
}

# 6 magazine material categories
MAGAZINE_MATERIALS = ("metal", "polymer", "bakelite", "wood", "drum", "box")

# Round-robin micro-variations so repeated fire/reloads never sound identical
VARIANTS = (
    ("",   1.000,  0.0),
    ("_2", 1.018,  0.8),
    ("_3", 0.983, -0.8),
)


def ffmpeg(*args: str) -> str:
    return subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", *args],
        check=True,
        capture_output=True,
        text=True,
    ).stderr


def peak_db(path: Path) -> float:
    out = ffmpeg("-i", str(path), "-ac", "1", "-af", "volumedetect", "-f", "null", "-")
    m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", out)
    return float(m.group(1)) if m else 0.0


def render_dry_variant(src: Path, dst: Path, filt: str, tmp: Path) -> None:
    ffmpeg("-y", "-i", str(src), "-ac", "1", "-ar", str(SAMPLE_RATE), "-af", filt, str(tmp))
    norm = -1.0 - peak_db(tmp)
    ffmpeg("-y", "-i", str(tmp), "-af", f"volume={norm:.2f}dB", "-c:a", "libvorbis", "-q:a", "5", str(dst))
    tmp.unlink(missing_ok=True)


def build_gun_shot(base: Path, rack: Path | None, out_dir: Path, gun: str, recipe: GunRecipe) -> None:
    cal = CALIBERS[recipe.caliber]
    fade_start = max(0.02, recipe.duration - cal.fade_out)
    for suffix, v_rate, v_db in VARIANTS:
        rate = recipe.rate * v_rate
        dst = out_dir / f"shot_{gun}{suffix}.ogg"
        tmp = out_dir / f".tmp_shot_{gun}{suffix}.wav"
        chain = (
            f"asetrate={int(SAMPLE_RATE * rate)},aresample={SAMPLE_RATE},"
            f"equalizer=f=90:width_type=o:w=1.2:g={recipe.low_gain_db:.1f},"
            f"equalizer=f={recipe.mid_freq}:width_type=o:w=1.5:g={recipe.mid_gain_db + v_db:.1f},"
            f"atrim=end={recipe.duration:.3f},"
            f"afade=t=out:st={fade_start:.3f}:d={cal.fade_out:.3f}"
        )
        if rack and rack.is_file():
            ffmpeg(
                "-y", "-i", str(base), "-i", str(rack),
                "-filter_complex",
                f"[0:a]aformat=channel_layouts=mono:sample_rates={SAMPLE_RATE},{chain}[blast];"
                f"[1:a]aformat=channel_layouts=mono:sample_rates={SAMPLE_RATE},atrim=end=0.14,volume={recipe.rack_db:.1f}dB,adelay=18|18[mech];"
                f"[blast][mech]amix=inputs=2:duration=first:normalize=0[out]",
                "-map", "[out]", str(tmp),
            )
            norm = -1.0 - peak_db(tmp)
            ffmpeg("-y", "-i", str(tmp), "-af", f"volume={norm:.2f}dB", "-c:a", "libvorbis", "-q:a", "5", str(dst))
            tmp.unlink(missing_ok=True)
        else:
            render_dry_variant(base, dst, chain, tmp)


def build_suppressed(src: Path, out_dir: Path, cal: CaliberSpec, derived: bool) -> None:
    fade_out = min(0.05, cal.supp_duration * 0.3)
    fade_start = max(0.02, cal.supp_duration - fade_out)
    for suffix, v_rate, _ in VARIANTS:
        dst = out_dir / f"suppressed_{cal.id}{suffix}.ogg"
        tmp = out_dir / f".tmp_supp_{cal.id}{suffix}.wav"
        rate = (cal.supp_rate if derived else 1.0) * v_rate
        lp = f"lowpass=f={cal.supp_lowpass},highpass=f=110," if derived else "highpass=f=80,"
        chain = (
            f"asetrate={int(SAMPLE_RATE * rate)},aresample={SAMPLE_RATE},"
            f"{lp}acompressor=threshold=-14dB:ratio=4:attack=2:release=45,"
            f"atrim=end={cal.supp_duration:.3f},"
            f"afade=t=out:st={fade_start:.3f}:d={fade_out:.3f}"
        )
        render_dry_variant(src, dst, chain, tmp)


def build_mag(src: Path, out_dir: Path, name: str) -> None:
    for suffix, v_rate, _ in VARIANTS:
        dst = out_dir / f"{name}{suffix}.ogg"
        tmp = out_dir / f".tmp_{name}{suffix}.wav"
        chain = (
            f"asetrate={int(SAMPLE_RATE * v_rate)},aresample={SAMPLE_RATE},"
            f"silenceremove=start_periods=1:start_threshold=-42dB,"
            f"areverse,silenceremove=start_periods=1:start_threshold=-55dB,areverse"
        )
        render_dry_variant(src, dst, chain, tmp)


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate dry weapon & magazine sounds from dry base WAVs.")
    ap.add_argument("--bases", type=Path, default=DEFAULT_BASE_DIR)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR)
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    missing: list[str] = []
    built = 0

    for gun, recipe in GUN_RECIPES.items():
        base = args.bases / f"caliber_{recipe.caliber}.wav"
        if not base.is_file():
            missing.append(base.name)
            continue
        rack = args.bases / f"rack_{gun}.wav"
        build_gun_shot(base, rack if rack.is_file() else None, args.out, gun, recipe)
        built += 1

    for cal_id, cal in CALIBERS.items():
        supp = args.bases / f"suppressed_{cal_id}.wav"
        base = args.bases / f"caliber_{cal_id}.wav"
        if supp.is_file():
            build_suppressed(supp, args.out, cal, derived=False)
            built += 1
        elif base.is_file():
            build_suppressed(base, args.out, cal, derived=True)
            built += 1
        else:
            missing.append(f"suppressed_{cal_id}.wav (or caliber_{cal_id}.wav)")

    for mat in MAGAZINE_MATERIALS:
        for direction in ("out", "in"):
            src = args.bases / f"mag_{direction}_{mat}.wav"
            if src.is_file():
                build_mag(src, args.out, f"mag_{direction}_{mat}")
                built += 1
            else:
                missing.append(src.name)

    print(f"Generated {built} sound families into {args.out}")
    if missing:
        unique_missing = sorted(set(missing))
        print(f"Missing {len(unique_missing)} dry base file(s) in {args.bases}:")
        for m in unique_missing:
            print(f"  - {m}")


if __name__ == "__main__":
    main()
