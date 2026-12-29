"""T008 load-place, step 1 (QA, sw-load-place): start page, no running game, load a DUNGEON save.

Flow, as a player does it: the editor opens TownLevel with no game running; the start page
lists the saves; press "Load autosave" on the swfixdungeon row (Ada's save, place 1), then "Yes".
Then read the autosave file (twice, 6 s and 12 s later) and the live hero, and take one picture.
Expected: the hero stands in the dungeon at the saved place and yaw; the autosave keeps place 1.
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

ROW_LOAD = "Load autosave beside:%s" % fx.DUNGEON_NAME
SAVED = fx.hero_from_save(fx.DUNGEON_JSON, "Ada") or {}
WANT_POS = SAVED.get("position", [0, 0, 0])
WANT_YAW = float(SAVED.get("yaw", 0.0))
WANT_PLACE = int(SAVED.get("place", -1))


def live():
    """Level name, pawn location and yaw in the running game (None where absent)."""
    w = m.world()
    p = m.pawn()
    loc = p.get_actor_location() if p else None
    yaw = p.get_actor_rotation().yaw if p else None
    return (w.get_name() if w else None,
            (loc.x, loc.y, loc.z) if loc else None,
            yaw)


def near(a, b, tol_xy=150.0):
    return abs(a[0] - b[0]) <= tol_xy and abs(a[1] - b[1]) <= tol_xy


def main_steps():
    # The title menu is built before the clicks.
    yield 8.0
    off = m._log_offset()
    m.click(ROW_LOAD)
    yield 1.5
    lines = fx.click_took(off)
    m.say("L1", "PASS" if lines else "FAIL",
          "pressed Load autosave on the swfixdungeon row: %s" % (lines[0] if lines else "no 'took the button' line"))

    off = m._log_offset()
    m.click("Yes")
    yield 1.5
    lines = fx.click_took(off)
    m.say("L2", "PASS" if lines else "FAIL",
          "pressed Yes on the load question: %s" % (lines[0] if lines else "no 'took the button' line"))

    yield 6.0
    save = fx.read_save(fx.DUNGEON_ID)
    h = fx.hero_from_save(save, "Ada") or {}
    got_place = int(h.get("place", -1))
    got_pos = h.get("position", [0, 0, 0])
    got_yaw = float(h.get("yaw", 0.0))
    m.say("L3", "PASS" if got_place == 1 and near(got_pos, WANT_POS) and abs(got_yaw - WANT_YAW) <= 1.0 else "FAIL",
          "autosave at 6 s: place %s (want 1), position %s (want %s), yaw %.2f (want %.2f)"
          % (got_place, got_pos, WANT_POS, got_yaw, WANT_YAW))

    lvl, loc, yaw = live()
    ok_live = loc is not None and near(loc, WANT_POS) and "Demo" in str(lvl)
    m.say("L4", "PASS" if ok_live else "FAIL",
          "live hero: level %s, pawn %s, yaw %s (saved place %s, %s)" % (lvl, loc, yaw, WANT_POS, WANT_YAW))

    yield from m.take_picture("dungeon_after_load")

    yield 6.0
    save = fx.read_save(fx.DUNGEON_ID)
    h = fx.hero_from_save(save, "Ada") or {}
    got_place = int(h.get("place", -1))
    got_pos = h.get("position", [0, 0, 0])
    m.say("L5", "PASS" if got_place == 1 and near(got_pos, WANT_POS) else "FAIL",
          "autosave at 12 s: place %s (want 1), position %s (want %s)" % (got_place, got_pos, WANT_POS))
    m.say("L6", "INFO", "fixture copies: %s" % " | ".join(fx.EDIT_LOG))


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel",
      results="t008_qa_start_load_dungeon_results.txt")
