"""Build 4-layer dry gunshot sets (crack, punch, mech, distant + _2/_3 variants)
for all 13 Operator's Armory calibers using Snake's isolated studio recordings
and the tuned 5.56x45 recipe (de-crackled crack, mid-bass chest kick punch,
24 ms-delayed 1.2 kHz+ mech, 840 ms subtle open-air distant report).

Usage:
  python scripts/guns/build_layered_shots.py
"""
from __future__ import annotations

import re
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
P1 = ROOT / "sound-review" / "snakes" / "pack1" / "Snake's Authentic Gun Sounds"
P2 = ROOT / "sound-review" / "snakes" / "pack2" / "Snake's SECOND Authentic Gun Sounds"
OUT_DIR = ROOT / "version-26.3" / "src" / "main" / "resources" / "assets" / "oa" / "sounds"
SR = 44100


@dataclass(frozen=True)
class CaliberRecipe:
    id: str
    src_shot: Path
    src_mech: Path
    rate: float
    mech_rate: float
    kick_hi: float
    kick_lo: float
    kick_decay: float
    kick_blend: float
    body_lp: int
    body_hp: int
    dist_hp: int
    dist_lp: int
    dist_dur: float


SHOT_556 = P1 / "Isolated/5.56/WAV/556 Single Isolated WAV.wav"
SHOT_762 = P1 / "Isolated/7.62x39/WAV/762x39 Single Isolated WAV.wav"
SHOT_54R = P1 / "Isolated/7.62x54R/WAV/762x54r Single Isolated WAV.wav"
SHOT_308 = P2 / "Isolated/.308 (7.62x51)/WAV/308 Single Isolated.wav"
SHOT_9MM = P2 / "Isolated/9mm/WAV/9mm Single Isolated.wav"
SHOT_20G = P2 / "Isolated/20 Gauge/WAV/20 Gauge Single Isolated.wav"

MECH_AR = P1 / "Reloads, Cycling & More/WAV/AR Bolt Release WAV.wav"
MECH_AK = P1 / "Reloads, Cycling & More/WAV/AK Rack WAV.wav"
MECH_308 = P1 / "Reloads, Cycling & More/WAV/308 Bolt Cycle WAV.wav"
MECH_MOSIN = P1 / "Reloads, Cycling & More/WAV/Mosin Bolt Cycle WAV.wav"
MECH_44 = P2 / "& More/Revolver/44 Magnum/WAV/44 Magnum Cock Hammer.wav"

RECIPES: tuple[CaliberRecipe, ...] = (
    # Intermediate rifles
    CaliberRecipe("5_56x45",    SHOT_556, MECH_AR,    1.00, 1.00, 195,  84, 0.034, 0.46, 260, 65, 340, 3350, 0.84),
    CaliberRecipe("5_8x42",     SHOT_556, MECH_AR,    0.97, 0.96, 188,  80, 0.036, 0.48, 250, 60, 330, 3250, 0.85),
    CaliberRecipe("7_62x39",    SHOT_762, MECH_AK,    1.00, 1.00, 172,  70, 0.040, 0.52, 240, 55, 300, 3050, 0.88),
    CaliberRecipe("9x39",       SHOT_762, MECH_AK,    0.90, 0.94, 150,  62, 0.044, 0.50, 220, 50, 260, 2200, 0.72),
    # Battle / precision rifles
    CaliberRecipe("7_62x51",    SHOT_308, MECH_308,   1.00, 1.00, 155,  60, 0.046, 0.56, 230, 48, 280, 3000, 0.96),
    CaliberRecipe("338",        SHOT_54R, MECH_MOSIN, 0.92, 0.95, 140,  52, 0.052, 0.60, 220, 44, 250, 2850, 1.05),
    # Anti-materiel / HMG
    CaliberRecipe("12_7x99",    SHOT_54R, MECH_308,   0.80, 0.82, 118,  42, 0.064, 0.66, 200, 38, 200, 2400, 1.18),
    # Pistols / PDWs
    CaliberRecipe("9x19",       SHOT_9MM, MECH_AR,    1.00, 1.18, 230, 102, 0.026, 0.38, 290, 75, 420, 3800, 0.64),
    CaliberRecipe("45",         SHOT_9MM, MECH_AR,    0.88, 1.04, 195,  82, 0.034, 0.48, 260, 62, 360, 3200, 0.72),
    CaliberRecipe("4_6x30",     SHOT_9MM, MECH_AR,    1.14, 1.28, 265, 120, 0.022, 0.34, 310, 82, 480, 4200, 0.58),
    CaliberRecipe("5_8x21",     SHOT_9MM, MECH_AR,    1.08, 1.22, 248, 112, 0.024, 0.36, 300, 78, 450, 4000, 0.60),
    CaliberRecipe("357_magnum", SHOT_9MM, MECH_44,    0.84, 1.00, 180,  74, 0.038, 0.54, 250, 58, 340, 3400, 0.84),
    # Shotgun
    CaliberRecipe("12_gauge",   SHOT_20G, MECH_308,   0.88, 0.90, 135,  52, 0.056, 0.62, 215, 42, 220, 2600, 0.98),
)

VARIANTS = (("", 1.00), ("_2", 1.022), ("_3", 0.978))


def stats(path: Path) -> tuple[float, float]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(path), "-ac", "1", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    mean = float(re.search(r"mean_volume:\s*([-\d.]+)\s*dB", r.stderr).group(1))
    peak = float(re.search(r"max_volume:\s*([-\d.]+)\s*dB", r.stderr).group(1))
    return mean, peak


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0


def write_wav(path: Path, x: np.ndarray) -> None:
    pcm = np.clip(x * 32767.0, -32768.0, 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def render_caliber(c: CaliberRecipe) -> None:
    for sfx, v_rate in VARIANTS:
        rate = c.rate * v_rate

        # 1. CRACK (de-crackled high-passed snap, peak -2.5 dBFS)
        dst_c = OUT_DIR / f"shot_{c.id}_crack{sfx}.ogg"
        tmp_c = dst_c.with_suffix(".tmp.wav")
        af_c = (
            f"asetrate={int(SR * rate)},aresample={SR},"
            "highpass=f=210:poles=2,"
            "equalizer=f=5200:width_type=o:w=1.3:g=-2.5,"
            "lowpass=f=8500:poles=1,"
            "areverse,silenceremove=start_periods=1:start_threshold=-55dB,areverse"
        )
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(c.src_shot), "-ac", "1", "-ar", str(SR), "-af", af_c, str(tmp_c)], check=True, capture_output=True)
        _, pk = stats(tmp_c)
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(tmp_c), "-af", f"volume={(-2.5 - pk):.2f}dB", "-c:a", "libvorbis", "-q:a", "7", str(dst_c)], check=True, capture_output=True)
        tmp_c.unlink(missing_ok=True)

        # 2. PUNCH (real low-passed body + tuned mid-bass chest kick, peak -1.5 dBFS)
        dst_p = OUT_DIR / f"shot_{c.id}_punch{sfx}.ogg"
        tmp_p = dst_p.with_suffix(".body.wav")
        body_end = min(0.26, max(0.14, 0.165 / c.rate))
        fade_st = max(0.05, body_end - 0.075)
        af_p = (
            f"asetrate={int(SR * rate)},aresample={SR},"
            f"highpass=f={c.body_hp}:poles=2,lowpass=f={c.body_lp}:poles=2,"
            f"equalizer=f={int((c.body_hp + c.body_lp) * 0.42)}:width_type=o:w=1.2:g=3.0,"
            f"atrim=end={body_end:.3f},afade=t=out:st={fade_st:.3f}:d=0.075"
        )
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(c.src_shot), "-ac", "1", "-ar", str(SR), "-af", af_p, str(tmp_p)], check=True, capture_output=True)
        body = read_wav(tmp_p)
        tmp_p.unlink(missing_ok=True)

        n = len(body)
        t = np.arange(n, dtype=np.float64) / SR
        freqs = c.kick_lo + (c.kick_hi - c.kick_lo) * v_rate * np.exp(-t / (c.kick_decay * 0.47))
        phase = 2.0 * np.pi * np.cumsum(freqs) / SR
        env = np.clip(t / 0.001, 0.0, 1.0) * np.exp(-t / c.kick_decay)
        kick = np.sin(phase) * env

        b_pk = np.max(np.abs(body)) + 1e-9
        mix = (body / b_pk) * (1.0 - c.kick_blend * 0.35) + kick * c.kick_blend
        mix = np.tanh(mix * 1.14)
        fade = min(n, int(0.045 * SR))
        mix[-fade:] *= np.linspace(1.0, 0.0, fade)
        mix *= 0.841 / (np.max(np.abs(mix)) + 1e-9)

        tmp_m = dst_p.with_suffix(".mix.wav")
        write_wav(tmp_m, mix)
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(tmp_m), "-c:a", "libvorbis", "-q:a", "7", str(dst_p)], check=True, capture_output=True)
        tmp_m.unlink(missing_ok=True)

        # 3. DISTANT (open-air BP, -2 dB @ 2.2 kHz boxy dip, 4 ms onset soften, subtle dry outdoor decay)
        dst_d = OUT_DIR / f"shot_{c.id}_distant{sfx}.ogg"
        tmp_d = dst_d.with_suffix(".tmp.wav")
        d_fade_st = max(0.18, c.dist_dur * 0.48)
        d_fade_len = c.dist_dur - d_fade_st
        af_d = (
            f"asetrate={int(SR * rate * 0.96)},aresample={SR},"
            f"highpass=f={c.dist_hp}:poles=2,lowpass=f={c.dist_lp}:poles=2,"
            f"equalizer=f={int((c.dist_hp + c.dist_lp) * 0.36)}:width_type=o:w=1.5:g=1.5,"
            "equalizer=f=2200:width_type=o:w=1.2:g=-2.0,"
            "aecho=0.86:0.30:44|108|210:0.15|0.09|0.04,"
            f"atrim=end={c.dist_dur:.3f},afade=t=in:d=0.004,afade=t=out:st={d_fade_st:.3f}:d={d_fade_len:.3f}"
        )
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(c.src_shot), "-ac", "1", "-ar", str(SR), "-af", af_d, str(tmp_d)], check=True, capture_output=True)
        _, pk = stats(tmp_d)
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(tmp_d), "-af", f"volume={(-2.0 - pk):.2f}dB", "-c:a", "libvorbis", "-q:a", "7", str(dst_d)], check=True, capture_output=True)
        tmp_d.unlink(missing_ok=True)

    # 4. MECH (+24 ms delay, 1.2 kHz HPF, peak -5.0 dBFS)
    dst_m = OUT_DIR / f"shot_{c.id}_mech.ogg"
    tmp_m = dst_m.with_suffix(".tmp.wav")
    af_m = (
        f"asetrate={int(SR * c.mech_rate)},aresample={SR},"
        "silenceremove=start_periods=1:start_threshold=-42dB,"
        "highpass=f=1200:poles=2,adelay=24|24,"
        "atrim=end=0.240,afade=t=out:st=0.160:d=0.080"
    )
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(c.src_mech), "-ac", "1", "-ar", str(SR), "-af", af_m, str(tmp_m)], check=True, capture_output=True)
    _, pk = stats(tmp_m)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(tmp_m), "-af", f"volume={(-5.0 - pk):.2f}dB", "-c:a", "libvorbis", "-q:a", "7", str(dst_m)], check=True, capture_output=True)
    tmp_m.unlink(missing_ok=True)
    print(f"OK {c.id:12s} -> crack/punch/distant (x3) + mech", flush=True)


def main() -> None:
    for c in RECIPES:
        render_caliber(c)
    print(f"\nBuilt 4-layer sets for all {len(RECIPES)} calibers ({len(RECIPES) * 10} OGG files).")


if __name__ == "__main__":
    main()
