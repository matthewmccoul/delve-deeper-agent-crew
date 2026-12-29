"""T008 sound run: one short play-through that should make sounds.

Town -> dungeon -> fight one creature -> open one chest -> open one door.
The hero is healed before each step, so that a monster does not end the run.
After the run, the editor logs are searched for this run's marker line (printed at the start),
and every DDSOUND line (and any missing_sound warning) after it is written into this script's rows file.
Death is checked by the creature's spot id, which is what the store's is_monster_dead takes.
Nobody in the crew can hear: a person must listen to the result.
Run with: orchestration/unreal_test.sh t008_sound_run_test.py
"""
import glob
import os
import sys
import time

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import dd_moves as m  # noqa: E402

SAVED_LOGS = os.path.join(unreal.Paths.project_saved_dir(), "Logs")
MARK = "T008SND-MARK-%d" % int(time.time())
EXPECTED = ["snd_hit", "snd_miss", "snd_hurt", "snd_monster_growl", "snd_creature_death",
            "snd_chest_open", "snd_door_open", "snd_lock_click", "snd_coin",
            "snd_dungeon_loop", "snd_town_loop", "snd_torch_crackle_loop", "snd_rest",
            "snd_level_up", "snd_trap", "snd_spell_cast", "snd_door_stuck"]


def heal():
    """Heal the hero to full before a step (Producer note, 2026-12-25)."""
    cid = m.HERO["id"]
    if cid is not None:
        m.call(m.store(), "heal_character", cid, 500)


def near_first(objs):
    p = m.pawn().get_actor_location() if m.pawn() is not None else unreal.Vector(0, 0, 0)
    return sorted(objs, key=lambda o: m.dist2(o.get_actor_location(), p))


def action_text(obj):
    return str(m.ret(m.call(obj, "get_action_names")))


def spot_of(obj):
    return m.ret(m.call(obj, "get_spot_id"))


def is_dead(spot):
    """True when the store says this spot's monster is dead (spot id, not monster id)."""
    if spot is None:
        return False
    return m.ret(m.call(m.store(), "is_monster_dead", spot)) is True


def wait_for(suffix, secs=20.0):
    waited = 0.0
    while waited < secs:
        found = m.find_all(suffix)
        if found:
            return found
        yield 0.5
        waited += 0.5
    return []


def read_run_lines():
    """Return (path, lines from the marker on) for the editor log that holds this run's marker."""
    for path in sorted(glob.glob(os.path.join(SAVED_LOGS, "DelveDeeperTest*.log"))):
        try:
            with open(path, "rb") as f:
                text = f.read().decode("utf-8", errors="replace")
        except OSError:
            continue
        i = text.find(MARK)
        if i >= 0:
            return path, text[i:].splitlines()
    return None, []


def main_steps():
    print(MARK)
    ok = yield from m.start_hero("warrior", "Ash")
    if not ok:
        return
    heal()
    yield 0.5

    # --- town to dungeon (town loop, then dungeon loop)
    heal()
    ok = yield from m.go_down()
    if not ok:
        m.say("SCRIPT", "FAIL", "could not reach the dungeon; stopping")
        return
    creatures = yield from wait_for("DDSceneCreature")
    m.say("dungeon objects", "PASS" if creatures else "FAIL",
          "creatures found: %d" % len(creatures))
    if not creatures:
        return
    yield from m.take_picture("sound_dungeon")

    # --- fight the nearest creature, healed before each chunk; death is checked by spot id
    mon = near_first(creatures)[0]
    spot = spot_of(mon)
    mid = m._monster_id(mon)
    fought = is_dead(spot)
    for _chunk in range(6):
        if fought:
            break
        heal()
        yield from m.fight_until_done(mon, limit=8.0)
        fought = is_dead(spot)
    m.say("fight summary", "PASS" if fought else "FAIL",
          "monster %s spot %s dead=%s (checked by spot id)" % (mid, spot, fought))
    heal()
    yield 1.0

    # --- one unlocked chest
    chests = [c for c in near_first(m.find_all("DDChest"))
              if "Open the chest" in action_text(c)]
    if chests:
        heal()
        yield from m.open_chest(chests[0])
    else:
        m.say("chest", "FAIL", "no chest with 'Open the chest' found")
    heal()
    yield 1.0

    # --- one plain door. The level's doors are DDFloorDoor actors (dd_moves.find_door uses this class);
    # DDSceneDoor is not in this level. Plain doors only: their kind text says "plain".
    doors = yield from wait_for("DDFloorDoor", 10.0)
    plain = [d for d in doors if "plain" in str(m._door_kind(d) or "").lower()]
    if not plain:
        kinds = sorted(set(str(m._door_kind(d)) for d in doors))[:8]
        m.say("door", "FAIL", "no plain DDFloorDoor found; %d doors, kinds seen: %s" % (len(doors), kinds))
    else:
        m.say("door", "INFO", "%d DDFloorDoor, %d plain; trying nearest plain doors" % (len(doors), len(plain)))
        for d in near_first(plain)[:3]:
            heal()
            opened = yield from m.open_door(d)
            if opened:
                break
    yield 1.0
    heal()
    yield from m.take_picture("sound_after_door")

    # --- read this run's lines from the editor log
    yield 2.0
    path, lines = read_run_lines()
    if path is None:
        m.say("log", "FAIL", "no DelveDeeperTest*.log holds marker %s" % MARK)
    else:
        m.say("log file", "PASS", path)
    played = [ln.strip() for ln in lines if "DDSOUND" in ln or "missing_sound" in ln]
    for ln in played:
        m.say("LOG", "FAIL" if "missing_sound" in ln else "PASS", ln[-160:])
    for name in EXPECTED:
        hit = any(name in ln for ln in played)
        m.say("sound seen %s" % name, "PASS" if hit else "INFO",
              "named in the log" if hit else "not played in this run")
    m.say("log lines", "PASS" if played else "FAIL",
          "%d DDSOUND/missing_sound lines after the marker in %s" % (len(played), path))


m.run(main_steps, results="t008_sound_run_results.txt")
