"""Opens a shooting range to play in, with BEI and Show Me What This Is. The world is built the first time and kept after that.

Delete neoforge-26.3/run/play/saves to start over. With the word hidden it runs on the isolated desktop, takes three pictures and quits.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "neoforge-26.3"
TOOLS = Path.home() / ".claude" / "tools"
BASH = r"C:\Program Files\Git\usr\bin\bash.exe"


def built(folder):
    # beside the repository itself, also when this runs from a worktree of it
    common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    jars = [p for p in (Path(common).parent.parent / folder / "build/libs").glob("*.jar") if not any(w in p.name for w in ("sources", "api", "dev"))]
    return str(max(jars, key=lambda p: p.stat().st_mtime))


os.environ["IMC_LOCAL_CLIENT"] = "1"  # played on this PC, so the world stays here
# from PowerShell, Git's own tools (mkdir, sleep) are not on PATH, and the Gradle wrapper needs them
os.environ["PATH"] = str(Path(BASH).parent) + os.pathsep + os.environ["PATH"]
jars = ";".join(built(folder) for folder in ("BEI/versions/mc26.3/neoforge", "SMWTI/versions/mc26.3/neoforge"))
subprocess.run([sys.executable, str(TOOLS / "showcase-options.py"), str(FOLDER / "run/play")], check=True)
gradle = [(TOOLS / "gradle-slot.sh").as_posix(), "./gradlew", "runClient", "-PdevTools", f"-PdevJars={jars}", "--no-daemon"]
if "hidden" not in sys.argv:
    game = subprocess.Popen([BASH, *gradle], cwd=FOLDER, env=os.environ | {"OA_PLAY": "1"})
    subprocess.run(["powershell", "-NoProfile", "-File", str(TOOLS / "place-window.ps1"), "-Session", "Operators Armory", "-Wait", "300"], check=False)
    sys.exit(game.wait())
DESKTOP = "OperatorsArmoryTest"
launcher = ["powershell", "-NoProfile", "-File", str(TOOLS / "launch-isolated.ps1"), "-Desktop", DESKTOP, "-WorkDir", str(ROOT)]
log = Path(os.environ["LOCALAPPDATA"]) / "launch-isolated" / f"{DESKTOP}.log"
log.unlink(missing_ok=True)
line = " ".join(f'"{part}"' for part in [BASH, *gradle])
subprocess.run([*launcher, "-Run", "-RunDir", str(FOLDER / "run/play"), "-Command", f'cd /d "{FOLDER}" && set "OA_PLAY=shot"&& {line}'], stdout=subprocess.DEVNULL, check=False)
text = ""
try:
    end = time.time() + 400
    while time.time() < end and "BUILD SUCCESSFUL" not in text and "BUILD FAILED" not in text:
        time.sleep(3)
        text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
finally:
    subprocess.run([*launcher, "-Kill"], stdout=subprocess.DEVNULL, check=False)
done = "OA-PLAY ready" in text and "BUILD SUCCESSFUL" in text
print("ready" if done else "NOT READY: " + str(log))
sys.exit(not done)
