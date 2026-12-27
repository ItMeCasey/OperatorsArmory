"""Generate specific, close-mic, DRY (zero reverb/echo) weapon & magazine base takes
via ElevenLabs Sound Effects API (eleven_text_to_sound_v2).

Reads ELEVENLABS_API_KEY from environment (never printed).
Saves raw MP3s to sound-review/eleven/ and stages normalized mono 44.1 kHz OGGs
in sound-review/ready/<ready_id>__201.ogg, __202.ogg, ... for auditioning & slicing.

Usage:
  python scripts/guns/gen_elevenlabs_dry.py --ids mag_out_metal mag_in_metal caliber_5_56x45
  python scripts/guns/gen_elevenlabs_dry.py --list
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ELEVEN_DIR = ROOT / "sound-review" / "eleven"
READY_DIR = ROOT / "sound-review" / "ready"

ENDPOINT = "https://api.elevenlabs.io/v1/sound-generation"

# (id, ready_id, seconds, prompt_influence, prompt)
CUES = [
    (
        "mag_out_metal", "mag_out_metal", 1.8, 0.75,
        "Close-mic dry studio foley of a stamped steel magazine sliding smoothly out of an M4A1 aluminum magwell. "
        "Hear the clear metallic sliding friction as the magazine glides downward and exits. "
        "Single pull out, completely dry with zero reverb, zero echo, quiet room.",
    ),
    (
        "mag_in_metal", "mag_in_metal", 1.8, 0.75,
        "Close-mic dry studio foley of a stamped steel magazine sliding smoothly upward into an M4A1 aluminum magwell. "
        "Hear the clear metallic sliding friction as the magazine glides into place. "
        "Single insertion, completely dry with zero reverb, zero echo, quiet room.",
    ),
    (
        "mag_out_polymer", "mag_out_polymer", 1.8, 0.75,
        "Close-mic dry studio foley of a matte polymer PMAG rifle magazine sliding smoothly out of an M4A1 receiver. "
        "Soft hollow plastic friction glide downward and exit. "
        "Single pull out, completely dry with zero reverb, zero echo, quiet room.",
    ),
    (
        "mag_in_polymer", "mag_in_polymer", 1.8, 0.75,
        "Close-mic dry studio foley of a matte polymer PMAG rifle magazine sliding smoothly upward into an M4A1 receiver. "
        "Soft hollow plastic friction glide upward into place. "
        "Single insertion, completely dry with zero reverb, zero echo, quiet room.",
    ),
    (
        "mag_out_bakelite", "mag_out_bakelite", 1.8, 0.75,
        "Close-mic dry studio foley of a rigid bakelite AK-74 magazine rocking and sliding out of a stamped steel AK receiver. "
        "Hollow hard resin friction scrape exiting the magwell. "
        "Single removal, completely dry with zero reverb, zero echo, quiet room.",
    ),
    (
        "mag_in_bakelite", "mag_in_bakelite", 1.8, 0.75,
        "Close-mic dry studio foley of a rigid bakelite AK-74 magazine rocking and sliding into a stamped steel AK receiver. "
        "Hollow hard resin friction scrape seating into the magwell. "
        "Single insertion, completely dry with zero reverb, zero echo, quiet room.",
    ),
    (
        "mag_out_wood", "mag_out_wood", 1.8, 0.75,
        "Close-mic dry studio foley of a magazine sliding smoothly out of a solid walnut wood rifle stock magwell. "
        "Warm dry wood rubbing friction and exit. "
        "Single removal, completely dry with zero reverb, zero echo, quiet room.",
    ),
    (
        "mag_in_wood", "mag_in_wood", 1.8, 0.75,
        "Close-mic dry studio foley of a magazine sliding smoothly into a solid walnut wood rifle stock magwell. "
        "Warm dry wood rubbing friction sliding home. "
        "Single insertion, completely dry with zero reverb, zero echo, quiet room.",
    ),
    (
        "mag_out_drum", "mag_out_drum", 2.2, 0.75,
        "Close-mic dry studio foley of a heavy metal 75-round drum magazine sliding out of a rifle receiver. "
        "Dense heavy metallic slide with a subtle weight shift. "
        "Single removal, completely dry with zero reverb, zero echo, quiet room.",
    ),
    (
        "mag_in_drum", "mag_in_drum", 2.2, 0.75,
        "Close-mic dry studio foley of a heavy metal 75-round drum magazine sliding firmly up into a rifle receiver. "
        "Dense heavy metallic slide and solid seat. "
        "Single insertion, completely dry with zero reverb, zero echo, quiet room.",
    ),
    (
        "mag_out_box", "mag_out_box", 2.4, 0.75,
        "Close-mic dry studio foley of an M249 SAW plastic and metal ammo box unlatching and sliding off the bottom of a machine gun. "
        "Heavy dry mechanical slide off. Single removal, zero reverb, zero echo.",
    ),
    (
        "mag_in_box", "mag_in_box", 2.4, 0.75,
        "Close-mic dry studio foley of an M249 SAW ammo box sliding up and locking underneath a machine gun receiver. "
        "Heavy dry mechanical slide on. Single insertion, zero reverb, zero echo.",
    ),
    (
        "caliber_5_56x45", "shot_iw4", 1.0, 0.80,
        "Single dry 5.56x45 M4A1 rifle gunshot recorded close-mic in an anechoic studio booth. "
        "Crisp supersonic crack and tight punchy body, completely dry with zero reverb, zero echo, zero outdoor tail.",
    ),
    (
        "caliber_7_62x39", "shot_zk47", 1.0, 0.80,
        "Single dry 7.62x39 AKM rifle gunshot recorded close-mic in an anechoic studio booth. "
        "Punchy barking mid-low blast, completely dry with zero reverb, zero echo, zero outdoor tail.",
    ),
    (
        "caliber_7_62x51", "shot_ap30", 1.2, 0.80,
        "Single dry 7.62x51 battle rifle gunshot recorded close-mic in an anechoic studio booth. "
        "Heavy chesty thump and sharp crack, completely dry with zero reverb, zero echo, zero outdoor tail.",
    ),
    (
        "caliber_9x19", "shot_m9c", 1.0, 0.80,
        "Single dry 9x19 pistol gunshot recorded close-mic in an anechoic studio booth. "
        "Tight crisp snap, completely dry with zero reverb, zero echo, zero outdoor tail.",
    ),
    (
        "caliber_12_gauge", "shot_g12", 1.2, 0.80,
        "Single dry 12 gauge pump shotgun blast recorded close-mic in an anechoic studio booth. "
        "Wide punchy boom, completely dry with zero reverb, zero echo, zero outdoor tail.",
    ),
]


def api_key() -> str:
    k = os.environ.get("ELEVENLABS_API_KEY")
    if k:
        return k
    sys.exit("ELEVENLABS_API_KEY is not set")


def call_eleven(key: str, seconds: float, influence: float, prompt: str, out_mp3: Path) -> None:
    payload = json.dumps({
        "text": prompt,
        "duration_seconds": max(0.5, min(30.0, float(seconds))),
        "prompt_influence": influence,
        "model_id": "eleven_text_to_sound_v2",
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
    if res.returncode != 0 or code != "200":
        msg = out_mp3.read_text(encoding="utf-8", errors="ignore")[:300] if out_mp3.exists() else ""
        out_mp3.unlink(missing_ok=True)
        raise RuntimeError(f"ElevenLabs HTTP {code}: {msg}")


def peak_db(path: Path) -> float:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(path), "-ac", "1", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", r.stderr)
    return float(m.group(1)) if m else 0.0


def stage_ogg(src_mp3: Path, dst_ogg: Path) -> float:
    tmp = src_mp3.with_suffix(".tmp.wav")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(src_mp3), "-ac", "1", "-ar", "44100", str(tmp)], check=True, capture_output=True)
    norm = -1.0 - peak_db(tmp)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostdin", "-i", str(tmp), "-af", f"volume={norm:.2f}dB", "-c:a", "libvorbis", "-q:a", "5", str(dst_ogg)], check=True, capture_output=True)
    tmp.unlink(missing_ok=True)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(dst_ogg)], capture_output=True, text=True).stdout.strip()
    return float(dur) if dur else 0.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="*", help="Only generate these cue IDs")
    ap.add_argument("--takes", type=int, default=2, help="Number of takes per cue")
    ap.add_argument("--take-base", type=int, default=201, help="First take number in sound-review/ready/")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if args.list:
        for cid, rid, sec, inf, _ in CUES:
            print(f"  {cid:20s} -> {rid:18s} ({sec}s, inf={inf})")
        return

    key = api_key()
    ELEVEN_DIR.mkdir(parents=True, exist_ok=True)
    READY_DIR.mkdir(parents=True, exist_ok=True)

    wanted = set(args.ids) if args.ids else None
    for cid, rid, sec, inf, prompt in CUES:
        if wanted and cid not in wanted:
            continue
        for i in range(args.takes):
            take_num = args.take_base + i
            mp3 = ELEVEN_DIR / f"{cid}__{take_num}.mp3"
            ogg = READY_DIR / f"{rid}__{take_num}.ogg"
            print(f"Generating {cid} take {take_num} ({sec}s)...", flush=True)
            call_eleven(key, sec, inf, prompt, mp3)
            dur = stage_ogg(mp3, ogg)
            print(f"  -> staged {ogg.name} ({dur:.2f}s)", flush=True)


if __name__ == "__main__":
    main()
