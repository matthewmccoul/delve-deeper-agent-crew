"""t008_back_after_death_test.py: T008 job sw-back-after-death-2 (Back on creation after a death).

Presses the menu's own buttons where the test can (dd.click, by the words on the button; no button ids),
and judges the PAGE that is open, not only the store's dead flag:

  1. Warrior Brann goes down and a monster kills him. The death page must be open.
  2. Click "Switch", then "New character" (it is in the Switch list). The creation page must open.
     Click the real "Back" button. The death page must open again, with the menu open and the hero still dead.
  3. Click "Switch", then "New character" again. Type the name, click Neutral, Warrior and plus eight times.
     dd.form logs the form and the Begin words. Click the real "Begin". The menu must close,
     and the new hero must be alive and in town.
  4. The new hero goes down and a monster kills him again. The death page must open again.

Pictures are taken with dd.shot (the window, menus included), not HighResShot.
Every creation picture is a UI picture; judge it by looking at it.

Limits: Escape is not pressed here, because it ends the whole editor play session. The bright
screen is only a camera-roll proxy; a brightness reading is NOT RUN. Pictures are judged later.

Run from the crew folder:
    orchestration/unreal_test.sh t008_back_after_death_test.py
Rows go to Saved/Screenshots/T008/t008_back_after_death_test_results.txt.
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
NEW_NAME = "Maren"       # the hero made from the death page after Back


def menu():
    """The DDMenu object (as the t007 and t008 tests reach it)."""
    return next(x for x in unreal.ObjectIterator(unreal.DDMenu) if not x.get_name().startswith("Default__"))


def page_now():
    """(is_open, page name) of the menu; (None, reason) if it cannot be read."""
    try:
        mu = menu()
        return bool(mu.is_open()), str(mu.current_page())
    except Exception as e:  # noqa: BLE001
        return None, "menu? (%s)" % e


def heal():
    """Setup before a step: heal the store's current hero to full."""
    if m._hero_now() is None:
        return None
    m.call(m.store(), "heal_character", m.HERO["id"], 99)
    return True


def adopt_active_hero(label):
    """After Begin: point the test at the store's active character (the new hero), so heal, the HP reads,
    the kill and the checks use Maren and not the dead Brann. GetActiveCharacterId is the store's own function."""
    s = m.store()
    new_id = m.ret(m.call(s, "get_active_character_id"))
    new_id = str(new_id) if new_id else ""
    old_id = m.HERO["id"]
    if not new_id:
        m.say("%s: active hero id" % label, "FAIL", "GetActiveCharacterId returned nothing; HERO still %s" % old_id)
        return False
    m.HERO["id"] = new_id
    m.HERO["name"] = NEW_NAME
    m.say("%s: active hero id" % label, "PASS" if new_id != old_id else "FAIL",
          "active=%s (previous test hero %s)" % (new_id, old_id))
    return new_id != old_id


def hero_dead_flag():
    """The store's dead flag for the hero; None if the property name cannot be read."""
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


def check_new_hero(label):
    """After Begin: the hero is alive and in town. The camera roll is a proxy, not a brightness reading."""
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
        m.say("%s: camera roll (proxy)" % label, "NOT RUN", "camera rotation could not be read")
    else:
        m.say("%s: camera roll (proxy)" % label, "PASS" if abs(roll) < ROLL_OK else "FAIL",
              "roll=%.2f pitch=%.2f; not a brightness reading" % (roll, pitch))
    m.say("%s: brightness" % label, "NOT RUN", "no brightness reading in this test; judge the picture later")
    # dd.shot takes the name only up to a space, so the label must have none (run 2 wrote new.png)
    yield from m.shot_ui("%s_town" % label.replace(" ", "_"))


def main_steps():
    # 1. Die in the mine. The death page must open.
    yield from m.start_hero("warrior", "Brann")
    yield from m.read_hero()
    heal()
    ok_down = yield from m.go_down()
    yield 2.0
    if not ok_down:
        m.say("first descent", "FAIL", "go_down returned False; no death was made")
        return
    first_dead = yield from kill_hero("first death")
    if not first_dead:
        return
    yield DEATH_PAGE_WAIT
    is_open, page = page_now()
    yield from m.shot_ui("first_death_page")
    m.say("first death: death page open", "PASS" if (is_open and page == "death") else "FAIL",
          "is_open=%s page=%s dead_flag=%s" % (is_open, page, hero_dead_flag()))

    # 2. Switch opens the list; New character is in that list (DDMenuShop.cpp 805 and 845).
    #    Then the real Back button on the creation page must return to the death page.
    m.click("Switch")
    yield 1.0
    m.click("New character")
    yield 1.5
    is_open, page = page_now()
    yield from m.shot_ui("creation_from_death")
    created = is_open and page == "creation"
    m.say("death: New character opens creation", "PASS" if created else "FAIL",
          "is_open=%s page=%s" % (is_open, page))

    if created:
        m.click("Back")
        yield 1.5
        is_open, page = page_now()
        yield from m.shot_ui("after_back_death_page")
        m.say("creation Back: returns to the death page", "PASS" if (is_open and page == "death") else "FAIL",
              "is_open=%s page=%s" % (is_open, page))
        m.say("creation Back: the dead hero is still dead", "PASS" if hero_dead_flag() is True else "FAIL",
              "dead_flag=%s" % hero_dead_flag())
    else:
        m.say("creation Back: returns to the death page", "NOT RUN", "creation page never opened; Back not pressed")
        m.say("creation Back: the dead hero is still dead", "NOT RUN", "creation page never opened; Back not pressed")

    # 3. Switch, then New character again (Back rebuilds the death page with the list closed);
    #    make a warrior, check the form, and begin. The menu must close.
    m.click("Switch")
    yield 1.0
    m.click("New character")
    yield 1.5
    m.cmd("dd.type %s" % NEW_NAME)
    yield 0.5
    m.click("Neutral")
    yield 0.5
    m.click("Warrior")
    yield 0.5
    for _ in range(8):
        m.click("+")
        yield 0.3
    yield 0.5
    m.cmd("dd.form")
    yield 0.5
    yield from m.shot_ui("creation_filled")
    m.click("Begin")
    yield 2.0
    is_open, page = page_now()
    m.say("new hero: Begin closes the menu", "PASS" if is_open is False else "FAIL",
          "is_open=%s page=%s" % (is_open, page))
    adopt_active_hero("new hero")
    yield from check_new_hero("new hero")

    # 4. The new hero goes down and dies again. The death page must open again.
    heal()
    ok_down = yield from m.go_down()
    yield 2.0
    if not ok_down:
        m.say("second descent", "FAIL", "go_down returned False; no second death was made")
        return
    second_dead = yield from kill_hero("second death")
    if not second_dead:
        return
    yield DEATH_PAGE_WAIT
    is_open, page = page_now()
    yield from m.shot_ui("second_death_page")
    m.say("second death: death page opens again", "PASS" if (is_open and page == "death") else "FAIL",
          "is_open=%s page=%s dead_flag=%s" % (is_open, page, hero_dead_flag()))


m.run(main_steps, limit=1800.0, level="/Game/Maps/TownLevel",
      results="t008_back_after_death_test_results.txt")
