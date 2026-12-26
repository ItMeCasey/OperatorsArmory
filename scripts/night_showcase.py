"""Opens the night range: midnight, a dark room, every night item on a labeled stand and in your inventory, and a few harmless figures, with Operator's Armory alone.

The world is made again every time. With the word hidden it runs on the isolated desktop, takes pictures of each view and quits.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "neoforge-26.3"
TOOLS = Path.home() / ".claude" / "tools"
BASH = r"C:\Program Files\Git\usr\bin\bash.exe"


os.environ["IMC_LOCAL_CLIENT"] = "1"  # played on this PC, so the world stays here
# from PowerShell, Git's own tools (mkdir, sleep) are not on PATH, and the Gradle wrapper needs them
os.environ["PATH"] = str(Path(BASH).parent) + os.pathsep + os.environ["PATH"]
shutil.rmtree(FOLDER / "run/play/saves/Night Range", ignore_errors=True)
subprocess.run([sys.executable, str(TOOLS / "showcase-options.py"), str(FOLDER / "run/play")], check=True)
gradle = [(TOOLS / "gradle-slot.sh").as_posix(), "./gradlew", "runClient", "-PdevTools", "--no-daemon"]
if "hidden" not in sys.argv:
    game = subprocess.Popen([BASH, *gradle], cwd=FOLDER, env=os.environ | {"OA_PLAY": "night"})
    # the window is moved only once the world is open: moving it while it is still being made crashed the game
    latest, started = FOLDER / "run/play/logs/latest.log", time.time()
    while game.poll() is None:
        time.sleep(3)
        if latest.exists() and latest.stat().st_mtime > started and "joined the game" in latest.read_text(encoding="utf-8", errors="replace"):
            time.sleep(3)
            subprocess.run(["powershell", "-NoProfile", "-File", str(TOOLS / "place-window.ps1"), "-Session", "Operators Armory", "-Wait", "60"], check=False)
            break
    sys.exit(game.wait())
DESKTOP = "OperatorsArmoryTest"
launcher = ["powershell", "-NoProfile", "-File", str(TOOLS / "launch-isolated.ps1"), "-Desktop", DESKTOP, "-WorkDir", str(ROOT)]
log = Path(os.environ["LOCALAPPDATA"]) / "launch-isolated" / f"{DESKTOP}.log"
log.unlink(missing_ok=True)
line = " ".join(f'"{part}"' for part in [BASH, *gradle])
subprocess.run([*launcher, "-Run", "-RunDir", str(FOLDER / "run/play"), "-Command", f'cd /d "{FOLDER}" && set "OA_PLAY=nightshot"&& {line}'], stdout=subprocess.DEVNULL, check=False)
text = ""
try:
    end = time.time() + 900
    while time.time() < end and "BUILD SUCCESSFUL" not in text and "BUILD FAILED" not in text and "Crash Report" not in text:
        time.sleep(3)
        text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
finally:
    subprocess.run([*launcher, "-Kill"], stdout=subprocess.DEVNULL, check=False)
done = "OA-PLAY ready" in text and "BUILD SUCCESSFUL" in text
print("ready" if done else "NOT READY: " + str(log))
sys.exit(not done)
