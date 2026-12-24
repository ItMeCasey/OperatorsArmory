"""The server self test with ModJS installed and a script that uses everything the OperatorsArmory global has. The result is in the exit code."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "neoforge-26.3"
JAR = max((ROOT.parent / "ModJS/neoforge-26.3/build/libs").glob("modjs-*.jar"), key=lambda p: p.stat().st_mtime)
SCRIPT = FOLDER / "run/modjs/server_scripts/oa_test.js"
SCRIPT.parent.mkdir(parents=True, exist_ok=True)
SCRIPT.write_text("""// written by scripts/script_test.py
const OA = OperatorsArmory
OA.changeRound('oa:round_9_jhp', { damage: 21 })
OA.changePart('oa:foregrip', { stats: { weight: 3.5 } })
OA.on('reload', event => OA.changeRound('oa:round_9_jhp', { damage: 21 + event.value() }))
OA.on('kill', event => console.info('kill ' + event.target()))
if (OA.guns().size() < 3 || OA.statsFor('iw4').get('weight') <= 0 || OA.round('oa:round_556_ap').get('caliber') != '5.56x45') throw new Error('reads are wrong')
OA.changeRound('oa:round_9_fmj', { drag: 0.5 })
OA.resetRound('oa:round_9_fmj')
ServerEvents.recipes(event => {
    event.custom({ type: 'oa:gunsmithing', ingredients: [{ item: 'minecraft:stick', count: 2 }], result: { id: 'minecraft:arrow', count: 3 } }).id('mypack:arrows')
})
""", encoding="utf-8")
try:
    env = os.environ | {"MOD_SELFTEST": "1", "OA_SCRIPTS": "1"}
    run = subprocess.run([r"C:\Program Files\Git\usr\bin\bash.exe", (Path.home() / ".claude/tools/gradle-slot.sh").as_posix(), "./gradlew", "runServer", "-PdevTools",
                          f"-PdevJars={JAR}", "--no-daemon"], cwd=FOLDER, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
finally:
    SCRIPT.unlink()
log = run.stdout + run.stderr
(FOLDER / "run/script_test.log").write_text(log, encoding="utf-8")
for line in log.splitlines():
    if "SELFTEST FAIL" in line or "SELFTEST DONE" in line or "script" in line.lower() and ("SELFTEST" in line or "oa_test" in line):
        print(line[:220])
sys.exit(0 if "SELFTEST DONE failures=0" in log else 1)
