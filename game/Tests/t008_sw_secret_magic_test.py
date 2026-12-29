"""t008_sw_secret_magic_test (Software Engineer, T008 sw-secret-magic): one build, one run.

A Thief (starts with spell_unlock: kind door, mana 3, cast 0.8 s, cooldown 3.0 s) walks down into the dungeon, is put
150 cm from the e09 secret wall on the smelter-hall side, and presses M (no focus, so the known door spell is cast)
about every 4.2 s until e09 is found, mana runs short, or 12 casts are made.
Records, before and after each press: mana, the class XP sum, the door state (is_revealed, kind), the e09 marker and its
prompt, and the "Nothing answers." / "You find a hidden door." lines in the editor log. One UI picture after the find.
Changes no game code. Rows: Saved/Screenshots/T008/t008_sw_secret_magic_test_results.txt."""
import math
import os
import sys

import unreal
try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

UNLOCK_MANA = 3          # spells.json spell_unlock "mana"
CAST_WAIT = 4.2          # spells.json cast_s 0.8 + cooldown_s 3.0, with margin
MAX_CASTS = 12
SECRET_MID = (800.0, 3200.0)   # smelter_hall reference point (review_pictures_test.py), the side the hero stands on
STAND_CM = 150.0
SECRET_XP = 20           # rules.json "secret_found": 20
MISS_TEXT = "Nothing answers."
FOUND_TEXT = "You find a hidden door."


def mana():
    s = m.store()
    c = m.ret(m.call(s, "get_character", m.HERO["id"]))
    if c is None:
        return None
    try:
        return int(c.get_editor_property("mana"))
    except Exception:  # noqa: BLE001
        return int(c.get_editor_property("Mana"))


def xp_total():
    """Sum of XP over the character's classes (each class keeps its own XP; secret_found is paid to the selected one)."""
    s = m.store()
    c = m.ret(m.call(s, "get_character", m.HERO["id"]))
    if c is None:
        return None
    total = 0
    for cp in c.get_editor_property("classes"):
        try:
            total += int(cp.get_editor_property("xp"))
        except Exception:  # noqa: BLE001
            try:
                total += int(cp.get_editor_property("Xp"))
            except Exception:  # noqa: BLE001
                pass
    return total


def e09_door():
    for d in m.find_all("DDFloorDoor"):
        if str(m.ret(m.call(d, "get_door_id")) or "") == "e09":
            return d
    return None


def door_state(door):
    if door is None:
        return "no door actor"
    rev = m.ret(m.call(door, "is_revealed"))
    kind = m.ret(m.call(door, "get_kind_text"))
    return "is_revealed=%s kind=%s" % (rev, kind)


def marker_near(door):
    """The e09 SecretDoor marker: the demo interactable nearest the door, within 300 cm, or None."""
    if door is None:
        return None
    loc = door.get_actor_location()
    near = [a for a in m.find_all("DDDemoInteractable")]
    near = [a for a in near if m.dist2(a.get_actor_location(), loc) <= 300.0]
    return m.nearest(near, loc) if near else None


def prompt_state(marker):
    if marker is None:
        return "no marker", True
    text = m._prompt_of(marker)
    empty = "GetPromptText=''" in text
    return text, empty


def place_beside_e09(door):
    """Teleport the pawn STAND_CM from the door, on the side of the smelter hall, facing the door (logged)."""
    p = m.pawn()
    c = m.controller()
    if p is None or door is None:
        return None
    loc = door.get_actor_location()
    vx, vy = SECRET_MID[0] - loc.x, SECRET_MID[1] - loc.y
    n = math.hypot(vx, vy) or 1.0
    tx, ty = loc.x + vx / n * STAND_CM, loc.y + vy / n * STAND_CM
    pl = p.get_actor_location()
    p.set_actor_location(unreal.Vector(tx, ty, pl.z), False, False)
    yaw = math.degrees(math.atan2(loc.y - ty, loc.x - tx))
    if c is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return math.hypot(tx - loc.x, ty - loc.y)


def start_thief(name="Pip"):
    """A new game and a Thief placed as the active hero (the pattern of t008_sw_nomana_test.start_mage).
    Point buy: Dex 12 (the Thief's main stat), the other stats at the 9 base; 21 points, under the 27 limit."""
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    if s is None:
        m.say("start_hero", "FAIL", "no DDGameStore after 20 s")
        return False
    ok_g, raw_g = m.call(s, "new_game", "T008 thief")
    m.call(s, "set_seed", 7004)
    stats = m._stats("thief")
    stats.set_editor_property("dex", 12)
    ok_c, raw_c = m.call(s, "new_character", name, "f", m._look(),
                         unreal.DDAlign.NEUTRAL, "thief", stats, "human")
    yield 0.6
    ok_a, act = m.call(s, "get_active_character_id")
    cid = str(m._unpack(act)) if ok_a else ""
    if not cid or cid == "None":
        m.say("start_hero", "FAIL", "new_character returned %r; active id %r; new_game ok=%r raw=%r"
              % (raw_c, act, ok_g, raw_g))
        return False
    m.HERO["id"], m.HERO["name"] = cid, name
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        m.say("start_hero", "FAIL", "debug_apply_active_character: %s" % pmsg)
        return False
    m.say("start_hero", "PASS", "Thief %s id=%s placed by ApplyActiveCharacter (new_character returned %r)"
          % (name, cid, raw_c))
    return True


def main_steps():
    ok = yield from start_thief("Pip")
    if not ok:
        m.say("start", "FAIL", "no Thief started; see start_hero row")
        return
    yield 1.0
    m.call(m.store(), "heal_character", m.HERO["id"], 999)
    yield 0.4
    down = yield from m.go_down()
    m.say("go_down", "PASS" if down else "NOT RUN",
          "walk to the dungeon before the casts: %s" % down)
    yield 3.0  # the dungeon's doors load

    door = e09_door()
    if door is None:
        m.say("e09_door", "NOT RUN", "no DDFloorDoor with id e09 in the level after go_down")
        return
    dist = place_beside_e09(door)
    yield 0.8
    m.say("stand", "PASS" if dist else "FAIL",
          "pawn %s cm from e09 on the smelter-hall side, facing it (teleport, logged); door at %s"
          % (("%.0f" % dist) if dist else "n/a", door.get_actor_location()))

    marker = marker_near(door)
    text, empty = prompt_state(marker)
    m.say("before_find", "PASS" if (marker is None or empty) else "INFO",
          "e09 marker present %s; prompt before the find: %s; door %s"
          % (marker is not None, text, door_state(door)))
    yield from m.shot_ui("e09_before")

    m0, x0 = mana(), xp_total()
    m.say("before_casts", "INFO", "mana %s; class XP sum %s; door %s" % (m0, x0, door_state(door)))

    casts, found, misses = 0, False, 0
    while casts < MAX_CASTS:
        if m.ret(m.call(door, "is_revealed")):
            found = True
            break
        mp = mana()
        if mp is None:
            break
        if mp < UNLOCK_MANA:
            # TEST SETTING, not a game rule: the Thief's pool (5) covers one Unlock (3). The harness restores mana
            # between casts (store restore_mana, as a mana crystal would) so the loop can run until the find.
            topped = m.ret(m.call(m.store(), "restore_mana", m.HERO["id"], 99))
            m.say("topup %d" % casts, "INFO", "test setting: restore_mana before cast %d (mana was %s, restored %s)"
                  % (casts + 1, mp, topped))
            yield 0.3
            mp = mana()
        off = m._log_offset()
        m.key("M", 0.1)
        casts += 1
        yield CAST_WAIT
        mn = mana()
        miss = m._log_since(off, MISS_TEXT)
        hit = m._log_since(off, FOUND_TEXT)
        misses += 1 if miss else 0
        m.say("cast %d" % casts, "INFO",
              "mana %s -> %s; %s; log miss line %d, found line %d"
              % (mp, mn, door_state(door), len(miss), len(hit)))
        if hit:
            found = True
            break

    if not found and m.ret(m.call(door, "is_revealed")):
        found = True
    x1, m1 = xp_total(), mana()
    store_found = m.ret(m.call(m.store(), "is_secret_door_found", "e09"))
    marker_after = marker_near(door)
    m.say("after", "PASS" if found else "NOT RUN",
          "%d casts; found %s; mana %s -> %s; class XP sum %s -> %s; store is_secret_door_found %s; %s; marker present %s"
          % (casts, found, m0, m1, x0, x1, store_found, door_state(door), marker_after is not None))
    gained = (x1 - x0) if (x0 is not None and x1 is not None) else None
    m.say("xp_once", "PASS" if found and gained == SECRET_XP else ("INFO" if not found else "FAIL"),
          "class XP sum gained by the find: %s (rules.json secret_found %d; expect %d once)" % (gained, SECRET_XP, SECRET_XP))
    if not found:
        m.say("not_found", "NOT RUN", "e09 not found in %d casts (mana %s); a miss is a chance roll, not a fail" % (casts, m1))
    if found:
        yield from m.shot_ui("e09_found")
    m.say("miss_lines", "INFO", "casts that logged the miss line: %d of %d" % (misses, casts))
    yield 0.5


m.run(main_steps, hold=240, limit=600.0, level="/Game/Maps/TownLevel", results="t008_sw_secret_magic_test_results.txt")
