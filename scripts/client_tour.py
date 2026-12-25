"""Runs the dev screenshot tour on a real client, hidden and muted, and leaves the frames in <module>/run/screenshots.

The client runs through the studio's isolated launcher (its own hidden Windows desktop) and quits by itself when the tour ends.
With the word bench, fire, laser, newguns, placed, rounds, grenades, melee, armor, clothes, carry, theme, handling or book it shows only the workbench, the guns in use, their lasers, the guns with other actions, things set down, the rounds, the grenades, the melee weapons, armor, clothing, rigs and bags, the screens in the Departures theme, movement with targets and saved builds, or the guide book.
With packs it joins the server that scripts/pack_test.py starts.
With viewers and a list such as bei,smwti it starts those mods too and shows what they say about this one.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "neoforge-26.3"
TOOLS = Path.home() / ".claude" / "tools"
ISOLATED = str(TOOLS / "launch-isolated.ps1")
DESKTOP = "OperatorsArmoryTest"
OPTIONS = FOLDER / "run" / "options.txt"
OPTIONS.parent.mkdir(parents=True, exist_ok=True)
wanted = {"guiScale": "2", "tutorialStep": "none", "onboardAccessibility": "false", "skipMultiplayerWarning": "true", "joinedFirstServer": "true"}
lines = OPTIONS.read_text().splitlines() if OPTIONS.exists() else []
lines = [l for l in lines if l.split(":")[0] not in wanted] + [f"{k}:{v}" for k, v in wanted.items()]
OPTIONS.write_text("\n".join(lines) + "\n")
LOG = Path(os.environ["LOCALAPPDATA"]) / "launch-isolated" / f"{DESKTOP}.log"
GRADLE = f'"C:\\Program Files\\Git\\usr\\bin\\bash.exe" "{(TOOLS / "gradle-slot.sh").as_posix()}" ./gradlew'


def launcher(*args):
    subprocess.run(["powershell", "-NoProfile", "-File", ISOLATED, "-Desktop", DESKTOP, "-WorkDir", str(ROOT), *args],
                   stdout=subprocess.DEVNULL, check=False)


MODE = next((word for word in ("bench", "fire", "laser", "cases", "newguns", "asian", "final", "retake", "placed", "rounds", "grenades", "melee", "armor", "clothes", "carry", "gear", "theme", "handling", "book", "packs", "viewers") if word in sys.argv), "1")


def built(folder):
    """The newest jar of one of our other mods, built next to this one: only their APIs are on our Maven."""
    jars = [p for p in (ROOT.parent / folder / "build/libs").glob("*.jar") if not any(w in p.name for w in ("sources", "api", "dev"))]
    return str(max(jars, key=lambda p: p.stat().st_mtime))


OURS = {"bei": "BEI/versions/mc26.3/neoforge", "smwti": "SMWTI/versions/mc26.3/neoforge", "modjs": "ModJS/neoforge-26.3"}
extra = sys.argv[2].split(",") if MODE == "viewers" else []
jars = ";".join(built(OURS[mod]) for mod in extra if mod in OURS)
MODS = " ".join([f"-PdevMods={','.join(mod for mod in extra if mod not in OURS)}"] + ([f'"-PdevJars={jars}"'] if jars else [])) if extra else ""
command = f'cd /d "{FOLDER}" && set "OA_TOUR={MODE}"&& {GRADLE} runClient -PdevTools {MODS} --no-daemon'
if LOG.exists():
    LOG.unlink()
launcher("-Run", "-RunDir", str(FOLDER / "run"), "-Command", command)
result = 1
try:
    deadline = time.time() + 1500
    while time.time() < deadline:
        time.sleep(3)
        text = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
        if "OA-TOUR done" in text:
            result = 0
            time.sleep(10)
            break
        if any(end in text for end in ("BUILD FAILED", "BUILD SUCCESSFUL", "Loading errors encountered", "Mod loading has failed", "Preparing crash report", "---- Minecraft Crash Report")):
            break
finally:
    launcher("-Kill")
text = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
for line in text.splitlines():
    if any(key in line for key in ("OA-TOUR", "Unable to load", "Unable to bake", "Missing model", "Missing block model", "FAILED", "error:")) or "oa:" in line and "WARN" in line:
        print(line[:220])
print("frames:", len(list((FOLDER / "run" / "screenshots").glob("oa_*.png"))), "exit", result)
sys.exit(result)
