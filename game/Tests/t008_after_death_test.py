"""t008_after_death_test.py: T008 piece whole-game, job sw-after-death.

After a death, a new game and a load of a save made before the death must each give a living
hero who stands in town with a bright screen, can talk to Hobb Teague, goes down, opens a door
and hurts a creature. The same checks run twice:

  1. Warrior Brann goes down and a monster kills him (no swing from the hero). A picture of the
     death page is taken and the store's dead flag is read.
  2. New game (start_hero: new_game, set_seed, new_character, then ApplyActiveCharacter, the one
     placement path). Checks: hero in town, hp above 0, dead flag False, camera roll about 0
     (the bright-screen proxy), and a picture. Then talk to Hobb, save slot 1 in town, go down,
     open a plain door, and fight a creature until it falls (the hero is healed before each step).
  3. A monster kills the new hero again.
  4. Load slot 1 (load_game: debug_load, then ApplyActiveCharacter). The same checks as in 2.

Limits: the menu's own New Game and Load buttons are not pressed here, because the pause menu
opens on Escape and tests do not press Escape. The test calls the same placement path those
buttons reach. Whether the death page closes is judged from the pictures, not measured here.
The bright screen is a camera roll measurement plus a picture to be judged later.

Run from the crew folder:
    orchestration/unreal_test.sh t008_after_death_test.py
Rows go to Saved/Screenshots/T008/t008_after_death_test_results.txt.
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

KILL_LIMIT = 60.0        # seconds a monster has to kill the hero
DEATH_PAGE_WAIT = 2.6    # the death page opens about 2.1 s after death (DDBodies.cpp)
ROLL_OK = 1.0            # degrees: a fallen view is rolled; a bright, level view is about 0
NEW_NAME = "Maren"       # the new hero's name in the new game

RESULTS = {"checks": 0}


def heal():
    """Setup before a step: heal the store's current hero to full."""
    if m._hero_now() is None:
        return None
    m.call(m.store(), "heal_character", m.HERO["id"], 99)
    return True


def hero_dead_flag():
    """The store's bDead for the hero; None if the property name cannot be read."""
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return None
    for name in ("dead", "b_dead", "is_dead"):
        try:
            return bool(c.get_editor_property(name))
        except Exception:  # noqa: BLE001
            pass
    return None


def creature_fallen(c):
    """True if the creature is down. IsMonsterDead takes the SPOT id (get_spot_id), not the model id."""
    if m.ret(m.call(c, "is_dead")) is True:
        return True
    spot = m.ret(m.call(c, "get_spot_id"))
    return spot is not None and m.ret(m.call(m.store(), "is_monster_dead", spot)) is True


def alive_monsters():
    return [c for c in m.find_all("DDSceneCreature") if not creature_fallen(c)]


def camera_roll():
    """Roll and pitch of the player's view; (None, None) if it cannot be read."""
    try:
        rot = m.controller().get_control_rotation()
        return float(rot.roll), float(rot.pitch)
    except Exception:  # noqa: BLE001
        return None, None


def kill_hero(label):
    """Let the nearest living monster kill the active hero. The hero does not swing."""
    mons = alive_monsters()
    if not mons:
        m.say("%s: monster kills hero" % label, "FAIL", "no living creature to kill the hero")
        return False
    mon = m.nearest(mons, m.pawn().get_actor_location())
    m.stand_at(mon, 150.0)
    waited = 0.0
    hp = None
    while waited < KILL_LIMIT:
        hp = (m._hero_now() or {}).get("hp")
        if hp is not None and hp <= 0:
            break
        yield 0.25
        waited += 0.25
    dead = hp is not None and hp <= 0
    m.say("%s: monster kills hero" % label, "PASS" if dead else "FAIL",
          "hp=%s after %.1f s, monster %s" % (hp, waited, m._monster_id(mon)))
    return dead


def check_hero_stands(label):
    """The checks made after a new game and after a load: town, alive, bright, picture."""
    h = m._hero_now() or {}
    place = str(h.get("place") or "")
    hp = h.get("hp")
    dead = hero_dead_flag()
    roll, pitch = camera_roll()
    m.say("%s: in town" % label, "PASS" if "town" in place.lower() else "FAIL",
          "place=%s level=%s" % (place, m.world().get_name()))
    m.say("%s: alive" % label, "PASS" if (hp is not None and hp > 0 and dead is False) else "FAIL",
          "hp=%s dead_flag=%s" % (hp, dead))
    if roll is None:
        m.say("%s: bright screen" % label, "NOT RUN", "camera rotation could not be read")
    else:
        m.say("%s: bright screen" % label, "PASS" if abs(roll) < ROLL_OK else "FAIL",
              "camera roll=%.2f pitch=%.2f (proxy; the picture is judged later)" % (roll, pitch))
    yield from m.take_picture("%s_town" % label)


def check_talk_hobb(label):
    """E on Hobb does his first action, 'Talk to Hobb' (npc_dialogue.json hobb_greet)."""
    heal()
    ok = yield from m.talk("Hobb", "Talk to Hobb")
    m.say("%s: talks to Hobb Teague" % label, "PASS" if ok else "FAIL", "talk Hobb (Talk to Hobb)")


def go_down_and_open_door(label):
    heal()
    ok_down = yield from m.go_down()
    yield 2.0
    m.say("%s: goes down" % label, "PASS" if ok_down else "FAIL", "go_down returned %s" % ok_down)
    door = m.find_door("plain")
    if door is None:
        m.say("%s: opens a door" % label, "FAIL", "no plain door found on this level")
        return
    heal()
    ok_door = yield from m.open_door(door, tries=3)
    m.say("%s: opens a door" % label, "PASS" if ok_door else "FAIL",
          "open_door returned %s" % ok_door)


def hurt_a_creature(label):
    mons = alive_monsters()
    if not mons:
        m.say("%s: hurts a creature" % label, "FAIL", "no living creature on this level")
        return
    heal()
    creature = m.nearest(mons, m.pawn().get_actor_location())
    yield from m.fight_until_done(creature, limit=60.0)
    # The fight move writes its own row. This is the independent check: did the creature fall?
    mid = m._monster_id(creature)
    fell = creature_fallen(creature)
    m.say("%s: hurts a creature" % label, "PASS" if fell else "FAIL",
          "creature %s spot %s dead=%s (the fight row has the hp trail)"
          % (mid, m.ret(m.call(creature, "get_spot_id")), fell))


def main_steps():
    # 1. Die in the mine.
    yield from m.start_hero("warrior", "Brann")
    yield from m.read_hero()
    heal()
    yield from m.go_down()
    yield 2.0
    first_dead = yield from kill_hero("first death")
    if not first_dead:
        return
    yield DEATH_PAGE_WAIT
    yield from m.take_picture("first_death_page")
    m.say("first death: death page", "PASS" if hero_dead_flag() is True else "FAIL",
          "store dead flag after the death = %s" % hero_dead_flag())

    # 2. New game, the new hero's checks.
    yield from m.start_hero("warrior", NEW_NAME)
    yield 2.5
    yield from check_hero_stands("new game")
    yield from check_talk_hobb("new game")
    save_ok = yield from m.save_game(1)
    m.say("new game: save before the second death", "PASS" if save_ok else "FAIL",
          "debug_save slot 1 made in town, before going down")
    yield from go_down_and_open_door("new game")
    yield from hurt_a_creature("new game")

    # 3. The new hero dies again.
    second_dead = yield from kill_hero("second death")
    if not second_dead:
        return
    yield DEATH_PAGE_WAIT
    yield from m.take_picture("second_death_page")
    m.say("second death: death page", "PASS" if hero_dead_flag() is True else "FAIL",
          "store dead flag after the second death = %s" % hero_dead_flag())

    # 4. Load the save made before the second death; the same checks.
    yield from m.load_game(1)
    yield 2.0
    yield from check_hero_stands("load")
    yield from check_talk_hobb("load")
    yield from go_down_and_open_door("load")
    yield from hurt_a_creature("load")


m.run(main_steps, limit=1800.0, level="/Game/Maps/TownLevel",
      results="t008_after_death_test_results.txt")
