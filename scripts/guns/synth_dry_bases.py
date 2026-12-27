"""Synthesize completely DRY (zero reverb, zero echo, zero room tail) base WAVs
for Operator's Armory weapon calibers, suppressors, and magazine materials.

Writes mono 44.1 kHz 16-bit PCM WAVs into sound-review/dry_bases/:
  - caliber_<cal>.wav     (13)
  - suppressed_<cal>.wav  (13)
  - mag_out_<mat>.wav     (6: metal, polymer, bakelite, wood, drum, box)
  - mag_in_<mat>.wav      (6: metal, polymer, bakelite, wood, drum, box)

These are intentionally close-mic'd and dry so spatial acoustics/occlusion are
handled cleanly at runtime by Minecraft and Barely Heard.
"""
from __future__ import annotations

import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent.parent / "sound-review" / "dry_bases"


def rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def bp(x: np.ndarray, low: float, high: float, order: int = 3) -> np.random.ndarray:
    nyq = SR * 0.5
    sos = butter(order, [max(20.0, low) / nyq, min(nyq - 50.0, high) / nyq], btype="bandpass", output="sos")
    return sosfilt(sos, x)


def lp(x: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    sos = butter(order, min(nyq - 50.0, cutoff) / nyq, btype="lowpass", output="sos")
    return sosfilt(sos, x)


def hp(x: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    sos = butter(order, max(20.0, cutoff) / nyq, btype="highpass", output="sos")
    return sosfilt(sos, x)


def exp_env(n: int, attack_s: float, decay_s: float) -> np.ndarray:
    t = np.arange(n, dtype=np.float64) / SR
    att = np.clip(t / max(attack_s, 1e-5), 0.0, 1.0)
    dec = np.exp(-t / max(decay_s, 1e-4))
    return att * dec


def pitch_sweep(n: int, f_start: float, f_end: float, decay_s: float) -> np.ndarray:
    t = np.arange(n, dtype=np.float64) / SR
    freqs = f_end + (f_start - f_end) * np.exp(-t / max(decay_s, 1e-4))
    phase = 2.0 * np.pi * np.cumsum(freqs) / SR
    return np.sin(phase)


def normalize_and_save(path: Path, x: np.ndarray, drive: float = 1.6, fade_out_s: float = 0.025) -> None:
    x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
    x = np.tanh(x * drive)
    fade_n = min(len(x), int(fade_out_s * SR))
    if fade_n > 1:
        x[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    peak = np.max(np.abs(x))
    if peak > 1e-6:
        x = x * (0.891 / peak)  # -1 dBFS
    pcm = np.clip(x * 32767.0, -32768.0, 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


@dataclass(frozen=True)
class ShotParams:
    seed: int
    dur: float
    f_start: float
    f_end: float
    body_decay: float
    crack_bp: tuple[float, float]
    crack_decay: float
    gas_lp: float
    gas_decay: float
    body_gain: float
    crack_gain: float
    gas_gain: float
    drive: float


CALIBERS: dict[str, ShotParams] = {
    "9x19":       ShotParams(101, 0.17, 260,  58, 0.028, (1800, 9000), 0.012, 3400, 0.036, 0.85, 0.95, 0.65, 1.9),
    "45":         ShotParams(102, 0.21, 210,  46, 0.038, (1400, 7200), 0.014, 2600, 0.048, 1.05, 0.80, 0.72, 2.0),
    "4_6x30":     ShotParams(103, 0.15, 320,  72, 0.022, (2400, 12000),0.010, 4400, 0.028, 0.70, 1.10, 0.55, 1.8),
    "5_8x21":     ShotParams(104, 0.16, 290,  66, 0.024, (2200, 11000),0.011, 4000, 0.030, 0.75, 1.05, 0.58, 1.85),
    "9x39":       ShotParams(105, 0.21, 185,  42, 0.042, (900,  4200), 0.016, 1900, 0.052, 1.10, 0.55, 0.75, 1.75),
    "357_magnum": ShotParams(106, 0.25, 240,  48, 0.044, (1600, 8800), 0.018, 3000, 0.060, 1.05, 1.05, 0.85, 2.2),
    "5_56x45":    ShotParams(107, 0.21, 275,  55, 0.032, (2100, 10800),0.014, 3800, 0.044, 0.88, 1.15, 0.78, 2.1),
    "5_8x42":     ShotParams(108, 0.22, 255,  52, 0.035, (1900, 9800), 0.015, 3400, 0.047, 0.94, 1.10, 0.80, 2.1),
    "7_62x39":    ShotParams(109, 0.25, 225,  44, 0.042, (1500, 8200), 0.017, 2900, 0.058, 1.10, 1.00, 0.88, 2.25),
    "7_62x51":    ShotParams(110, 0.29, 200,  38, 0.052, (1400, 8600), 0.020, 2700, 0.072, 1.25, 1.08, 0.95, 2.35),
    "338":        ShotParams(111, 0.33, 180,  34, 0.062, (1300, 8200), 0.022, 2400, 0.085, 1.35, 1.12, 1.02, 2.45),
    "12_7x99":    ShotParams(112, 0.39, 145,  28, 0.082, (1000, 6800), 0.028, 1850, 0.112, 1.55, 1.05, 1.15, 2.6),
    "12_gauge":   ShotParams(113, 0.27, 170,  32, 0.058, (800,  5800), 0.026, 2200, 0.082, 1.38, 0.90, 1.12, 2.4),
}


def synth_shot(p: ShotParams) -> np.ndarray:
    g = rng(p.seed)
    n = int(p.dur * SR)
    body = pitch_sweep(n, p.f_start, p.f_end, p.body_decay * 0.55) * exp_env(n, 0.0004, p.body_decay)
    crack = bp(g.standard_normal(n), *p.crack_bp) * exp_env(n, 0.0002, p.crack_decay)
    gas = lp(g.standard_normal(n), p.gas_lp) * exp_env(n, 0.0012, p.gas_decay)
    # tiny sharp primer transient (< 2ms) for crispness with zero tail
    snap = hp(g.standard_normal(n), 3200) * exp_env(n, 0.0001, 0.0022) * 0.55
    return p.body_gain * body + p.crack_gain * crack + p.gas_gain * gas + snap


def synth_suppressed(p: ShotParams) -> np.ndarray:
    g = rng(p.seed + 500)
    dur = max(0.11, p.dur * 0.62)
    n = int(dur * SR)
    # muffled chamber thump
    body = pitch_sweep(n, p.f_start * 0.85, p.f_end * 0.95, p.body_decay * 0.45) * exp_env(n, 0.0008, p.body_decay * 0.65)
    # short baffled air puff
    puff = bp(g.standard_normal(n), 350, min(2200, p.gas_lp * 0.72)) * exp_env(n, 0.0015, p.gas_decay * 0.52)
    # subtle dry bolt/baffle tick
    tick = bp(g.standard_normal(n), 1800, 5200) * exp_env(n, 0.0002, 0.0045) * 0.32
    return 0.75 * body + 0.95 * puff + tick


def modal_ring(n: int, modes: list[tuple[float, float, float]]) -> np.ndarray:
    """Sum of exponentially decaying sinusoids: (freq_hz, decay_s, amp)."""
    t = np.arange(n, dtype=np.float64) / SR
    out = np.zeros(n, dtype=np.float64)
    for freq, decay, amp in modes:
        out += amp * np.sin(2.0 * np.pi * freq * t) * np.exp(-t / decay)
    return out


def add_event(buf: np.ndarray, offset_s: float, sig: np.ndarray, gain: float = 1.0) -> None:
    i = int(offset_s * SR)
    if i >= len(buf):
        return
    m = min(len(sig), len(buf) - i)
    buf[i:i + m] += sig[:m] * gain


def click(g: np.random.Generator, dur_s: float, low: float, high: float, decay_s: float) -> np.ndarray:
    n = int(dur_s * SR)
    return bp(g.standard_normal(n), low, high) * exp_env(n, 0.0003, decay_s)


def scrape(g: np.random.Generator, dur_s: float, low: float, high: float) -> np.ndarray:
    n = int(dur_s * SR)
    t = np.linspace(0.0, 1.0, n)
    env = np.sin(np.pi * t) ** 0.75
    return bp(g.standard_normal(n), low, high) * env


def synth_mag(material: str, direction: str) -> np.ndarray:
    seed_map = {"metal": 1, "polymer": 2, "bakelite": 3, "wood": 4, "drum": 5, "box": 6}
    g = rng(900 + seed_map[material] * 20 + (0 if direction == "out" else 1))
    dur = {"metal": 0.24, "polymer": 0.22, "bakelite": 0.23, "wood": 0.25, "drum": 0.34, "box": 0.38}[material]
    n = int(dur * SR)
    buf = np.zeros(n, dtype=np.float64)

    if material == "metal":
        # stamped steel slide + metallic ping + crisp steel catch
        if direction == "out":
            add_event(buf, 0.000, click(g, 0.04, 1600, 6500, 0.007), 0.9)
            add_event(buf, 0.000, modal_ring(int(0.08 * SR), [(2100, 0.014, 0.45), (3850, 0.009, 0.3)]), 0.8)
            add_event(buf, 0.030, scrape(g, 0.13, 1400, 5600), 0.45)
            add_event(buf, 0.155, click(g, 0.05, 1900, 7200, 0.008), 0.55)
        else:
            add_event(buf, 0.000, scrape(g, 0.11, 1300, 5200), 0.42)
            add_event(buf, 0.105, click(g, 0.06, 1200, 7000, 0.009), 1.05)
            add_event(buf, 0.105, modal_ring(int(0.11 * SR), [(1850, 0.022, 0.55), (3420, 0.014, 0.38), (5180, 0.008, 0.22)]), 0.9)
            add_event(buf, 0.145, click(g, 0.03, 2400, 8200, 0.004), 0.5)

    elif material == "polymer":
        # damped composite thock + soft dry slide + crisp spring snap
        if direction == "out":
            add_event(buf, 0.000, click(g, 0.04, 700, 2800, 0.008), 0.75)
            add_event(buf, 0.000, modal_ring(int(0.05 * SR), [(420, 0.009, 0.5), (920, 0.006, 0.25)]), 0.8)
            add_event(buf, 0.028, scrape(g, 0.12, 650, 2600), 0.42)
        else:
            add_event(buf, 0.000, scrape(g, 0.10, 600, 2500), 0.40)
            add_event(buf, 0.095, modal_ring(int(0.07 * SR), [(340, 0.012, 0.75), (860, 0.007, 0.35)]), 0.95)
            add_event(buf, 0.098, click(g, 0.04, 1100, 4200, 0.0055), 0.90)
            add_event(buf, 0.130, click(g, 0.03, 1800, 5000, 0.004), 0.42)

    elif material == "bakelite":
        # rigid phenolic composite: hollow mid snap, drier than steel, crisper than polymer
        if direction == "out":
            add_event(buf, 0.000, click(g, 0.045, 950, 4100, 0.007), 0.85)
            add_event(buf, 0.000, modal_ring(int(0.07 * SR), [(980, 0.013, 0.55), (2250, 0.008, 0.35)]), 0.85)
            add_event(buf, 0.032, scrape(g, 0.12, 950, 3800), 0.42)
        else:
            add_event(buf, 0.000, scrape(g, 0.10, 900, 3600), 0.40)
            add_event(buf, 0.098, modal_ring(int(0.085 * SR), [(880, 0.016, 0.70), (2120, 0.010, 0.42), (3300, 0.006, 0.18)]), 0.95)
            add_event(buf, 0.100, click(g, 0.045, 1300, 5200, 0.006), 0.92)

    elif material == "wood":
        # warm dry woody body/well knock + small steel latch click
        if direction == "out":
            add_event(buf, 0.000, modal_ring(int(0.09 * SR), [(260, 0.018, 0.75), (590, 0.011, 0.45), (1080, 0.006, 0.22)]), 0.9)
            add_event(buf, 0.004, click(g, 0.035, 1200, 4200, 0.005), 0.48)
            add_event(buf, 0.038, scrape(g, 0.12, 420, 1800), 0.38)
        else:
            add_event(buf, 0.000, scrape(g, 0.10, 400, 1750), 0.38)
            add_event(buf, 0.098, modal_ring(int(0.11 * SR), [(235, 0.024, 0.95), (540, 0.014, 0.50), (980, 0.007, 0.22)]), 1.05)
            add_event(buf, 0.102, click(g, 0.04, 1500, 4800, 0.005), 0.55)

    elif material == "drum":
        # heavy drum clunk + subtle spring/follower rattle + positive lock
        if direction == "out":
            add_event(buf, 0.000, modal_ring(int(0.12 * SR), [(165, 0.028, 0.90), (420, 0.016, 0.45), (1450, 0.010, 0.28)]), 0.9)
            add_event(buf, 0.055, scrape(g, 0.15, 500, 2600), 0.52)
            add_event(buf, 0.190, click(g, 0.04, 1400, 5200, 0.006), 0.45)
            add_event(buf, 0.225, click(g, 0.03, 1700, 6200, 0.004), 0.32)
        else:
            add_event(buf, 0.000, scrape(g, 0.14, 480, 2400), 0.48)
            add_event(buf, 0.135, modal_ring(int(0.14 * SR), [(140, 0.035, 1.15), (360, 0.019, 0.55), (1680, 0.013, 0.32)]), 1.05)
            add_event(buf, 0.138, click(g, 0.05, 1100, 5600, 0.008), 0.95)
            add_event(buf, 0.195, click(g, 0.03, 1900, 6400, 0.005), 0.38)

    elif material == "box":
        # LMG/HMG belt box: latch release / heavy thud / feed-tray cover slam
        if direction == "out":
            add_event(buf, 0.000, click(g, 0.05, 1200, 5200, 0.009), 0.88)
            add_event(buf, 0.012, modal_ring(int(0.12 * SR), [(190, 0.025, 0.75), (890, 0.014, 0.38), (2250, 0.010, 0.25)]), 0.85)
            add_event(buf, 0.095, scrape(g, 0.16, 420, 2200), 0.55)
            add_event(buf, 0.260, modal_ring(int(0.10 * SR), [(125, 0.028, 0.85), (310, 0.015, 0.40)]), 0.75)
        else:
            add_event(buf, 0.000, scrape(g, 0.12, 420, 2100), 0.46)
            add_event(buf, 0.115, modal_ring(int(0.12 * SR), [(135, 0.032, 1.05), (340, 0.018, 0.48)]), 0.95)
            # heavy feed cover slam
            add_event(buf, 0.235, click(g, 0.06, 900, 6200, 0.010), 1.10)
            add_event(buf, 0.235, modal_ring(int(0.13 * SR), [(155, 0.030, 1.05), (1620, 0.016, 0.42), (3150, 0.009, 0.24)]), 1.05)

    return buf


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for cal_id, params in CALIBERS.items():
        normalize_and_save(OUT_DIR / f"caliber_{cal_id}.wav", synth_shot(params), drive=params.drive, fade_out_s=0.025)
        normalize_and_save(OUT_DIR / f"suppressed_{cal_id}.wav", synth_suppressed(params), drive=1.45, fade_out_s=0.020)
        count += 2
    for mat in ("metal", "polymer", "bakelite", "wood", "drum", "box"):
        for direction in ("out", "in"):
            normalize_and_save(OUT_DIR / f"mag_{direction}_{mat}.wav", synth_mag(mat, direction), drive=1.35, fade_out_s=0.015)
            count += 1
    print(f"Synthesized {count} dry base WAV files in {OUT_DIR}")


if __name__ == "__main__":
    main()
