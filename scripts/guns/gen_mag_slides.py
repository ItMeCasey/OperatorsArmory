"""Generate all 6 magazine material slide inserts using Casey's proven ElevenLabs prompt,
automatically strip any trailing click/spike, and reverse the clean slide to create mag_out_*.

Stages into sound-review/ready/:
  - mag_in_<mat>__300.ogg   (raw uncut ElevenLabs insert)
  - mag_in_<mat>__301.ogg   (click-trimmed slide insert)
  - mag_out_<mat>__301.ogg  (reversed click-trimmed slide = removal)
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT_RAW = ROOT / "sound-review" / "eleven_mags"
READY = ROOT / "sound-review" / "ready"
ENDPOINT = "https://api.elevenlabs.io/v1/sound-generation"

SR = 44100

PROMPTS = {
    "metal":    "I need a clear effect of a metal magazine being put into an automatic rifle. just the slide.",
    "polymer":  "I need a clear effect of a polymer plastic magazine being put into an automatic rifle. just the slide.",
    "bakelite": "I need a clear effect of a bakelite magazine being put into an AK automatic rifle. just the slide.",
    "wood":     "I need a clear effect of a wooden magazine being put into a rifle with a wood stock. just the slide.",
    "drum":     "I need a clear effect of a heavy drum magazine being put into an automatic rifle. just the slide.",
    "box":      "I need a clear effect of an LMG ammo box magazine being put into a light machine gun. just the slide.",
}


def api_key() -> str:
    k = os.environ.get("ELEVENLABS_API_KEY")
    if k:
        return k
    sys.exit("ELEVENLABS_API_KEY is not set")


def call_eleven(key: str, prompt: str, out_mp3: Path, model_id: str) -> str:
    payload = json.dumps({
        "text": prompt,
        "duration_seconds": 1.8,
        "prompt_influence": 0.70,
        "model_id": model_id,
    })
    res = subprocess.run(
        [
            "curl.exe", "-sS", "-w", "%{http_code}", "-X", "POST", ENDPOINT,
            "-H", f"xi-api-key: {key}",
            "-H", "Content-Type: application/json",
            "-H", "Accept: audio/mpeg",
            "--data-binary", payload,
            "-o", str(out_mp3),
        ],
        capture_output=True, text=True,
    )
    code = res.stdout.strip()
    if res.returncode == 0 and code == "200":
        return model_id
    msg = out_mp3.read_text(encoding="utf-8", errors="ignore")[:250] if out_mp3.exists() else ""
    out_mp3.unlink(missing_ok=True)
    raise RuntimeError(f"HTTP {code} ({model_id}): {msg}")


def read_wav_mono(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        frames = wf.readframes(wf.getnframes())
        data = np.frombuffer(frames, dtype=np.int16).astype(np.float64) / 32768.0
    return data


def write_wav_mono(path: Path, x: np.ndarray) -> None:
    peak = np.max(np.abs(x))
    if peak > 1e-6:
        x = x * (0.891 / peak)  # -1 dBFS
    pcm = np.clip(x * 32767.0, -32768.0, 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def trim_slide_no_click(x: np.ndarray) -> tuple[np.ndarray, float, float]:
    """Find the active region and cut right before any sharp trailing click spike."""
    hop = int(0.010 * SR)  # 10 ms frames
    n_frames = len(x) // hop
    if n_frames < 8:
        return x, 0.0, len(x) / SR

    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n_frames)])
    peak_abs = np.array([np.max(np.abs(x[i * hop:(i + 1) * hop])) for i in range(n_frames)])
    max_rms = float(np.max(rms)) if np.max(rms) > 0 else 1.0

    # Active start: first frame above -34 dB of max RMS
    thresh = max_rms * 0.02
    active = np.where(rms > thresh)[0]
    if len(active) == 0:
        return x, 0.0, len(x) / SR
    start_f = max(0, int(active[0]) - 1)
    end_f = min(n_frames, int(active[-1]) + 2)

    # Detect sharp trailing click in the last 45% of the active region:
    # a click has a very high crest factor / sudden jump over the surrounding slide RMS.
    span = end_f - start_f
    search_from = start_f + max(4, int(span * 0.55))
    if search_from < end_f - 1:
        median_rms = float(np.median(rms[start_f:search_from])) + 1e-6
        for f in range(search_from, end_f):
            # Sudden spike > 3.2x the slide median AND crest jump
            if rms[f] > median_rms * 3.2 and peak_abs[f] > np.median(peak_abs[start_f:search_from]) * 3.0:
                end_f = max(start_f + 4, f - 1)
                break

    s = start_f * hop
    e = min(len(x), end_f * hop)
    seg = x[s:e].copy()

    # Smooth fades at both ends so neither direction clicks
    fade_in = min(len(seg) // 4, int(0.012 * SR))
    fade_out = min(len(seg) // 3, int(0.025 * SR))
    if fade_in > 1:
        seg[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    if fade_out > 1:
        seg[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)

    return seg, s / SR, e / SR


def to_ogg(wav_path: Path, ogg_path: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(wav_path), "-ac", "1", "-ar", str(SR), "-c:a", "libvorbis", "-q:a", "5", str(ogg_path)],
        check=True, capture_output=True,
    )


def main() -> None:
    key = api_key()
    OUT_RAW.mkdir(parents=True, exist_ok=True)
    READY.mkdir(parents=True, exist_ok=True)

    chosen_model = "eleven_text_to_sound_v3"
    for mat, prompt in PROMPTS.items():
        mp3 = OUT_RAW / f"mag_in_{mat}__300.mp3"
        try:
            chosen_model = call_eleven(key, prompt, mp3, chosen_model)
        except RuntimeError as err:
            if "v3" in chosen_model:
                print(f"Note: {err}\nFalling back to eleven_text_to_sound_v2...", flush=True)
                chosen_model = "eleven_text_to_sound_v2"
                call_eleven(key, prompt, mp3, chosen_model)
            else:
                raise

        wav_raw = OUT_RAW / f"mag_in_{mat}__300.wav"
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(mp3), "-ac", "1", "-ar", str(SR), str(wav_raw)], check=True, capture_output=True)

        # Save raw uncut as take 300
        to_ogg(wav_raw, READY / f"mag_in_{mat}__300.ogg")

        # Trim off trailing click and save clean insert as take 301
        data = read_wav_mono(wav_raw)
        clean, t0, t1 = trim_slide_no_click(data)
        wav_in = OUT_RAW / f"mag_in_{mat}__301.wav"
        wav_out = OUT_RAW / f"mag_out_{mat}__301.wav"
        write_wav_mono(wav_in, clean)
        write_wav_mono(wav_out, clean[::-1].copy())  # reversed clean slide = mag out!

        to_ogg(wav_in, READY / f"mag_in_{mat}__301.ogg")
        to_ogg(wav_out, READY / f"mag_out_{mat}__301.ogg")

        print(f"OK {mat:8s} [{chosen_model}] -> raw 1.80s, trimmed [{t0:.2f}s..{t1:.2f}s] ({len(clean)/SR:.2f}s) -> staged in __300/__301 & out __301", flush=True)


if __name__ == "__main__":
    main()
