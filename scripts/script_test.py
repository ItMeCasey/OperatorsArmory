"""The server self test with ModJS installed and a script that uses everything the OperatorsArmory global has. The result is in the exit code."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "neoforge-26.3"
JAR = max((Path(os.environ.get("MODJS", ROOT.parent / "ModJS")) / "neoforge-26.3/build/libs").glob("modjs-*.jar"), key=lambda p: p.stat().st_mtime)
SCRIPT = FOLDER / "run/modjs/server_scripts/oa_test.js"
SCRIPT.parent.mkdir(parents=True, exist_ok=True)
SCRIPT.write_text("""// written by scripts/script_test.py: uses every call and every event
const OA = OperatorsArmory
function must(what, ok) { if (!ok) throw new Error('OA-SCRIPT wrong: ' + what) }

// reads
must('events', OA.events().size() == 11)
must('names', OA.parts().size() > 100 && OA.rounds().size() > 20 && OA.grenades().contains('oa:grenade_frag') && OA.melee().contains('oa:baton') && OA.guns().contains('iw4') && OA.armor().contains('plate_carrier') && OA.patterns().contains('woodland'))
must('unknown names', OA.part('oa:none') == null && OA.round('oa:none') == null && OA.grenade('oa:none') == null && OA.melee('oa:none') == null)
must('files', OA.part('oa:suppressor') != null && OA.round('oa:round_556_ap').get('caliber') == '5.56x45' && OA.grenade('oa:grenade_frag').get('kind') == 'frag' && OA.melee('oa:baton').get('heavy').get('blow') == 'overhead')
must('statsFor a name', OA.statsFor('iw4').get('weight') > 0)
must('statsFor a map', OA.statsFor({ part: 'oa:zk47_receiver', parts: { barrel: 'oa:zk47_barrel' } }).get('weight') < OA.statsFor('zk47').get('weight'))
must('a player who is not there', OA.heldGun('Nobody') == null && OA.wornArmor('Nobody') == null && OA.wornClothing('Nobody') == null && OA.carried('Nobody') == null && OA.stance('Nobody') == null)

must('affect a player who is not there', OA.affect('Nobody', 'mypack:pen', { legs: 0.5, sway: 0.4 }, 200) == false && OA.endEffect('Nobody', 'mypack:pen') == false)
let wrongEffect = false
try { OA.affect('Nobody', 'mypack:pen', { leg: 0.5 }, 200) } catch (e) { wrongEffect = true }
must('an effect that does not exist', wrongEffect)

// changes, and back
OA.changeWeight('minecraft:anvil', 40)
must('changeWeight', OA.weight('minecraft:anvil') == 40)
OA.resetWeight('minecraft:anvil')
must('resetWeight', OA.weight('minecraft:anvil') == 0)
OA.changeRound('oa:round_9_fmj', { drag: 0.5 })
must('changeRound', OA.round('oa:round_9_fmj').get('drag') == 0.5)
OA.resetRound('oa:round_9_fmj')
must('resetRound', OA.round('oa:round_9_fmj').get('drag') != 0.5)
const quiet = OA.part('oa:suppressor').get('stats').get('noise')
OA.changePart('oa:suppressor', { stats: { noise: -7 } })
must('changePart', OA.part('oa:suppressor').get('stats').get('noise') == -7)
OA.resetPart('oa:suppressor')
must('resetPart', OA.part('oa:suppressor').get('stats').get('noise') == quiet)
OA.changeGrenade('oa:grenade_frag', { radius: 5 })
must('changeGrenade', OA.grenade('oa:grenade_frag').get('radius') == 5 && OA.grenade('oa:grenade_frag').get('damage') == 32)
OA.resetGrenade('oa:grenade_frag')
must('resetGrenade', OA.grenade('oa:grenade_frag').get('radius') == 8)
OA.changeMelee('oa:baton', { heavy: { damage: 9 } })
must('changeMelee', OA.melee('oa:baton').get('heavy').get('damage') == 9 && OA.melee('oa:baton').get('heavy').get('windup') == 7)
OA.resetMelee('oa:baton')
must('resetMelee', OA.melee('oa:baton').get('heavy').get('damage') == 6)

// items of the game made into the mod's things, and back
OA.addPart('minecraft:bone', OA.part('oa:foregrip'))
OA.addRound('minecraft:flint', OA.round('oa:round_9_fmj'))
OA.addGrenade('minecraft:clay_ball', OA.grenade('oa:grenade_frag'))
OA.addMelee('minecraft:blaze_rod', OA.melee('oa:baton'))
must('add', OA.parts().contains('minecraft:bone') && OA.rounds().contains('minecraft:flint') && OA.grenades().contains('minecraft:clay_ball') && OA.melee().contains('minecraft:blaze_rod'))
OA.resetPart('minecraft:bone')
OA.resetRound('minecraft:flint')
OA.resetGrenade('minecraft:clay_ball')
OA.resetMelee('minecraft:blaze_rod')
must('reset of what was added', !OA.parts().contains('minecraft:bone') && !OA.rounds().contains('minecraft:flint') && !OA.grenades().contains('minecraft:clay_ball') && !OA.melee().contains('minecraft:blaze_rod'))

// events
OA.on('shot', event => console.info('OA-SCRIPT this listener was cleared'))
OA.clearListeners()
const heard = {}
const names = ['shot', 'hit', 'kill', 'reload', 'jam', 'throw', 'explode', 'strike', 'armor_hit', 'plate_broken', 'target_hit']
names.forEach(name => {
    OA.on(name, event => {
        must('the name of ' + name, event.name() == name && event.dimension() == 'minecraft:overworld' && event.y() > 0)
        if (name == 'armor_hit' || name == 'plate_broken') must(name, event.armor() != '' && event.zone() != '' && event.level() >= 0 && typeof event.stopped() == 'boolean')
        if (name == 'hit') must('hit ' + event.target() + ' [' + event.zone() + '] [' + event.victim() + ']', (event.gun() == '' || event.zone() != '') && typeof event.stopped() == 'boolean' && event.victim() == '')
        if (name == 'target_hit') must(name, String(event.target()).endsWith('_target') && event.distance() > 0 && event.gun() != '' && event.round() != '')
        if (name == 'jam') must(name, event.target() != '')
        if (name == 'throw' || name == 'explode') must(name, event.gun() == '' && event.round() != '')
        if (!heard[name]) console.info('OA-SCRIPT heard ' + name)
        heard[name] = true
    })
})
OA.changeRound('oa:round_9_jhp', { damage: 21 })
OA.changePart('oa:foregrip', { stats: { weight: 3.5 } })
OA.on('reload', event => OA.changeRound('oa:round_9_jhp', { damage: 21 + event.value() }))
ServerEvents.recipes(event => {
    event.custom({ type: 'oa:gunsmithing', ingredients: [{ item: 'minecraft:stick', count: 2 }], result: { id: 'minecraft:arrow', count: 3 } }).id('mypack:arrows')
})
console.info('OA-SCRIPT loaded')
""", encoding="utf-8")
try:
    env = os.environ | {"MOD_SELFTEST": "1", "OA_SCRIPTS": "1"}
    run = subprocess.run([r"C:\Program Files\Git\usr\bin\bash.exe", (Path.home() / ".claude/tools/gradle-slot.sh").as_posix(), "./gradlew", "runServer", "-PdevTools",
                          f"-PdevJars={JAR}", "--no-daemon"], cwd=FOLDER, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
finally:
    SCRIPT.unlink()
log = run.stdout + run.stderr
(FOLDER / "run/script_test.log").write_text(log, encoding="utf-8")
EVENTS = ("shot", "hit", "kill", "reload", "jam", "throw", "explode", "strike", "armor_hit", "plate_broken", "target_hit")
missing = [what for what in ("loaded", *(f"heard {e}" for e in EVENTS)) if not any(line.rstrip().endswith("OA-SCRIPT " + what) for line in log.splitlines())]
bad = [line for line in log.splitlines() if any(sign in line for sign in ("SELFTEST FAIL", "OA-SCRIPT wrong", "OA-SCRIPT this listener", "a script listener for"))]
for line in bad:
    print(line[:300])
print("the script did not get to:", missing or "nothing, it used everything")
print(next((line for line in log.splitlines() if "SELFTEST DONE" in line), "the self test did not end"))
sys.exit(0 if "SELFTEST DONE failures=0" in log and not missing and not bad else 1)
