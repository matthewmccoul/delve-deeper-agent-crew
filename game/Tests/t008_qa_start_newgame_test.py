"""T008 load-place, step 4 (QA, sw-load-place): start page, no running game, NEW GAME.

Flow, as a player does it: the editor opens TownLevel with no game running; press "New Game"
then "Yes"; make a character (Human, Good, four STR points, Warrior, name Ash) and press Begin.
Then read the newest save that is not a fixture and the live hero.
Expected: the new game begins in the town square (place 0, spot town_square), not in the dungeon.
"""
import os
import sys

import unreal

try:
    import dd_moves as m
    import t008_qa_start_fixtures as fx
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m
    import t008_qa_start_fixtures as fx


def live():
    w = m.world()
    p = m.pawn()
    loc = p.get_actor_location() if p else None
    return (w.get_name() if w else None, (loc.x, loc.y, loc.z) if loc else None)


def main_steps():
    yield 8.0
    off = m._log_offset()
    m.click("New Game")
    yield 1.5
    m.click("Yes")
    yield 2.5
    m.say("N1", "PASS" if fx.click_took(off) else "FAIL",
          "pressed New Game and Yes from the start page")

    m.click("Human")
    m.click("Good")
    for _ in range(4):
        m.cmd("dd.click + beside:STR")
        yield 0.5
    m.click("Warrior")
    m.cmd("dd.type Ash")
    m.click("Begin")
    yield 3.0
    m.key("Escape", 0.3)
    yield 6.0

    new_id = fx.newest_user_save(fx.FIXTURE_IDS)
    save = fx.read_save(new_id) if new_id else {}
    h = fx.hero_from_save(save, "Ash") or {}
    got_place = int(h.get("place", -1))
    got_spot = str(h.get("spot", ""))
    m.say("N2", "PASS" if new_id and got_place == 0 and got_spot == "town_square" else "FAIL",
          "newest non-fixture save %s: hero Ash place %s (want 0), spot %s (want town_square), position %s"
          % (new_id, got_place, got_spot, h.get("position")))

    lvl, loc = live()
    m.say("N3", "PASS" if lvl and "Town" in str(lvl) else "FAIL",
          "live: level %s, pawn %s" % (lvl, loc))


m.run(main_steps, limit=420.0, level="/Game/Maps/TownLevel",
      results="t008_qa_start_newgame_results.txt")
