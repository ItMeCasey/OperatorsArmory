"""Checks the setting that blocks players' own resource packs, with a real client on a real dedicated server.

The client turns on a pink pack and joins while the server blocks it, the setting is then switched off and on again on the running server, and the client leaves.
The pack has to be out, in, out, and in again after leaving. Both games run on this PC and share <module>/run.
"""
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "neoforge-26.3" / "run"
PORT = "8795"
WORLD = "oa_packs_world"
LOG = RUN / "pack_test_server.log"
CLIENT = Path(os.environ["LOCALAPPDATA"]) / "launch-isolated" / "OperatorsArmoryTest.log"
CONFIG = RUN / WORLD / "syncedconfig" / "oa-common.toml"


def block(on):
    text = CONFIG.read_text(encoding="utf-8") if CONFIG.exists() else "blockPlayerResourcePacks = false\n"
    CONFIG.write_text(re.sub(r"blockPlayerResourcePacks = \w+", f"blockPlayerResourcePacks = {str(on).lower()}", text), encoding="utf-8")


def wait(log, text, seconds, *procs):
    end = time.time() + seconds
    while time.time() < end:
        if log.exists() and text in log.read_text(encoding="utf-8", errors="replace"):
            return True
        if any(p.poll() is not None for p in procs):
            return False
        time.sleep(1)
    return False


shutil.rmtree(RUN / WORLD, ignore_errors=True)
CONFIG.parent.mkdir(parents=True)
block(True)
properties = RUN / "server.properties"
before = properties.read_text(encoding="utf-8")
wanted = {"server-port": PORT, "server-ip": "127.0.0.1", "online-mode": "false", "level-name": WORLD, "level-type": "minecraft\\:flat"}
properties.write_text("\n".join([l for l in before.splitlines() if l.split("=")[0] not in wanted] + [f"{k}={v}" for k, v in wanted.items()]) + "\n", encoding="utf-8")
CLIENT.unlink(missing_ok=True)
server = client = None
GRADLE = [r"C:\Program Files\Git\usr\bin\bash.exe", (Path.home() / ".claude/tools/gradle-slot.sh").as_posix(), "./gradlew"]
try:
    # built once first, so that the two games can start side by side
    if subprocess.run([*GRADLE, "classes", "-PdevTools", "--no-daemon", "-q"], cwd=ROOT / "neoforge-26.3", stdin=subprocess.DEVNULL).returncode:
        sys.exit("it does not compile")
    with open(LOG, "w", encoding="utf-8") as out:
        server = subprocess.Popen([*GRADLE, "runServer", "-PdevTools", "--no-daemon", "--console=plain"],
                                  cwd=ROOT / "neoforge-26.3", stdin=subprocess.PIPE, stdout=out, stderr=subprocess.STDOUT)
    client = subprocess.Popen([sys.executable, str(ROOT / "scripts/client_tour.py"), "packs"], env=os.environ | {"OA_TOUR_PORT": PORT, "IMC_LOCAL_CLIENT": "1"})
    if wait(CLIENT, "OA-TOUR joined", 1800, client, server):
        time.sleep(12)
        block(False)
        time.sleep(12)
        block(True)
    code = client.wait()
finally:
    if server and server.poll() is None:
        for line in subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout.splitlines():
            if f"127.0.0.1:{PORT} " in line and "LISTENING" in line:  # the server itself; Gradle ends with it
                subprocess.run(["taskkill", "/PID", line.split()[-1], "/T", "/F"], stdout=subprocess.DEVNULL, check=False)
        try:
            server.wait(60)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/PID", str(server.pid), "/T", "/F"], stdout=subprocess.DEVNULL, check=False)
    properties.write_text(before, encoding="utf-8")
    # other tours use the same run folder and must not get the pink pack
    options = RUN / "options.txt"
    options.write_text(re.sub(r',?"file/oa_pink"', "", options.read_text(encoding="utf-8")), encoding="utf-8")
    shutil.rmtree(RUN / "resourcepacks" / "oa_pink", ignore_errors=True)
seen = re.findall(r"OA-TOUR stage (\d) pink (LOADED|not loaded)", CLIENT.read_text(encoding="utf-8", errors="replace"))
print(seen)
states = [state for stage, state in seen]
order = [s for i, s in enumerate(states) if i == 0 or s != states[i - 1]]
passed = order == ["not loaded", "LOADED", "not loaded", "LOADED", "not loaded", "LOADED"]
print("PASS" if passed else f"FAIL {order}")
sys.exit(0 if passed and code == 0 else 1)
