"""t008_fallen_test.py: T008 piece day (sw-fallen). A fallen hero can do nothing until Wait or Switch.

Warrior Brann goes down into the dungeon. A monster is let kill him (no swing from the hero).
Then: a picture of the death page; E at the nearest chest must do nothing; Wait is clicked; the
hero is checked alive again; he walks on (key W); he goes back down; and, healed first, he opens
chest_03 and a picture is taken of it open, two metres away, looking down at it.

Uses the moves in dd_moves.py (start_hero, read_hero, go_down, take_picture, click, key) and
the store's heal call for the healing before each step. The monster kill is by the monster itself.
Run from the crew folder:
    orchestration/unreal_test.sh t008_fallen_test.py
Rows go to Saved/Screenshots/T008/t008_fallen_test_results.txt.
"""

import math
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

KILL_LIMIT = 60.0      # seconds the monster has to kill the hero
DEATH_PAGE_WAIT = 2.6  # the death page opens at about 2.1 s after death (DDBodies.cpp)
CHEST_NAME = "DDChest3"  # the level's chest labels are DDChest0..DDChest6; this is the brief's chest_03


def heal():
    """Setup: heal the hero to full before a step (the store's heal call, as the other tests do)."""
    h = m._hero_now()
    if h is None:
        return None
    m.call(m.store(), "heal_character", m.HERO["id"], 99)
    return True


def hero_dead_flag():
    """The store's bDead for the hero; None if the property name cannot be read."""
    s = m.store()
    c = m.ret(m.call(s, "get_character", m.HERO["id"]))
    if c is None:
        return None
    for name in ("dead", "b_dead", "is_dead"):
        try:
            return bool(c.get_editor_property(name))
        except Exception:  # noqa: BLE001
            pass
    return None


def chest_opened(chest):
    for name in ("bOpened", "opened", "b_opened"):  # C++ name is bOpened (DDChest.h)
        try:
            return bool(chest.get_editor_property(name))
        except Exception:  # noqa: BLE001
            pass
    return None


def alive_monsters():
    s = m.store()
    out = []
    for c in m.find_all("DDSceneCreature"):
        mid = m._monster_id(c)
        if mid is not None and m.ret(m.call(s, "is_monster_dead", mid)) is True:
            continue
        out.append(c)
    return out


def chests_named(part):
    out = []
    for c in m.find_all("DDChest"):
        try:
            label = c.get_actor_label()
        except Exception:  # noqa: BLE001
            label = c.get_name()
        if part in str(label):
            out.append(c)
    return out


def look_down_at(obj, d, pitch):
    """Stand d cm from obj and look down at it with the given pitch (negative looks down)."""
    m.stand_at(obj, d)
    p = m.pawn()
    c = m.controller()
    ol = obj.get_actor_location()
    pl = p.get_actor_location()
    yaw = math.degrees(math.atan2(ol.y - pl.y, ol.x - pl.x))
    if c is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    return True


def main_steps():
    # ---- 1. the warrior and the dungeon
    yield from m.start_hero("warrior", "Brann")
    yield from m.read_hero()
    heal()
    yield from m.go_down()
    yield 2.0
    heal()

    # ---- 2. a monster kills the hero; the hero does not swing
    mons = alive_monsters()
    if not mons:
        m.say("monster kill", "FAIL", "no living DDSceneCreature in the dungeon")
        return
    mon = m.nearest(mons, m.pawn().get_actor_location())
    m.stand_at(mon, 150.0)
    m.say("monster kill setup", "INFO", "standing 150 cm from %s (%s); no swings" % (
        mon.get_name(), m._monster_id(mon)))
    waited = 0.0
    died = False
    while waited < KILL_LIMIT:
        h = m._hero_now() or {}
        if h.get("hp") is not None and h["hp"] <= 0:
            died = True
            break
        yield 0.25
        waited += 0.25
    h = m._hero_now() or {}
    m.say("monster kills hero", "PASS" if died else "FAIL",
          "hp=%s after %.1f s; dead flag=%s" % (h.get("hp"), waited, hero_dead_flag()))
    if not died:
        return

    # ---- 3. the death page, about 2.6 s after death
    yield DEATH_PAGE_WAIT
    m.say("death flag", "PASS" if hero_dead_flag() is True else "FAIL",
          "bDead=%s hp=%s" % (hero_dead_flag(), (m._hero_now() or {}).get("hp")))
    # The in-game capture does not include Slate widgets (no buttons in it). The page picture with
    # its buttons is an OS-level window shot taken by the run (see the report).
    yield from m.take_picture("death_page_ingame")

    # ---- 4. E at a chest while dead: nothing may happen
    chests = m.find_all("DDChest")
    if not chests:
        m.say("E at chest while dead", "FAIL", "no DDChest in the dungeon")
    else:
        ch = m.nearest(chests, m.pawn().get_actor_location())
        pack0 = (m._hero_now() or {}).get("pack")
        open0 = chest_opened(ch)
        yield from m.stand_in_front(ch, 120.0)
        yield 0.3
        m.key("E", 0.2)
        yield 2.5
        pack1 = (m._hero_now() or {}).get("pack")
        open1 = chest_opened(ch)
        nothing = pack1 == pack0 and open1 == open0
        m.say("E at chest while dead", "PASS" if nothing else "FAIL",
              "%s: pack %s->%s, opened %s->%s" % (ch.get_name(), pack0, pack1, open0, open1))

    # ---- 5. Wait on the death page
    day0 = (m._hero_now() or {}).get("day")
    clicked = m.click("Wait")
    yield 2.0
    day1 = (m._hero_now() or {}).get("day")
    waited_ok = clicked and day1 is not None and day0 is not None and day1 > day0
    m.say("click Wait", "PASS" if waited_ok else "FAIL",
          "clicked=%s day %s->%s" % (clicked, day0, day1))
    if not waited_ok:
        # Fallback for the walk-on steps only: the store's Wait, labelled as not the page.
        m.call(m.store(), "choose_wait", m.HERO["id"])
        yield 2.0
        m.say("FALLBACK store choose_wait", "INFO",
              "page click did not advance the day; store call used so the walk can be checked")
    note = m.ret(m.call(m.store(), "get_last_wait_note"))
    m.say("wait note", "INFO", "text: %s" % note)
    m.click("Continue")
    yield 2.5  # Continue closes the page and the level changes to town

    # ---- 6. the hero is in play again
    h = m._hero_now() or {}
    alive = h.get("hp") is not None and h["hp"] > 0 and hero_dead_flag() in (False, None)
    m.say("hero active after Wait", "PASS" if alive else "FAIL",
          "hp=%s dead flag=%s place=%s day=%s" % (h.get("hp"), hero_dead_flag(), h.get("place"), h.get("day")))
    if not alive:
        return

    # ---- 7. walk on: hold W and see the hero move
    p0 = m.pawn().get_actor_location()
    m.key("W", 2.0)
    yield 2.2
    p1 = m.pawn().get_actor_location()
    moved = m.dist2(p0, p1)
    m.say("walk on", "PASS" if moved > 100.0 else "FAIL", "moved %.0f cm after W held 2 s" % moved)

    # ---- 8. back into the dungeon, healed first
    heal()
    if "dungeon" not in str((m._hero_now() or {}).get("place", "")).lower():
        yield from m.go_down()
        yield 2.0
    heal()
    yield 1.5

    # ---- 9. open chest_03 once more, healed, then picture it open
    found = chests_named(CHEST_NAME)
    if not found:
        labels = [str(c.get_actor_label()) for c in chests] if chests else []
        m.say("find %s" % CHEST_NAME, "FAIL", "no chest with that label; labels: %s" % labels)
        return
    ch3 = found[0]
    heal()
    yield from m.open_chest(ch3)
    yield 2.0
    m.say("%s opened" % CHEST_NAME, "INFO", "opened=%s" % chest_opened(ch3))
    heal()
    look_down_at(ch3, 200.0, -30.0)
    yield 0.8
    yield from m.take_picture("chest_03_open")


m.run(main_steps, limit=1200.0, level="/Game/Maps/TownLevel")
