"""T008 sw-float-1 (Software Engineer, brief T008-sw-float-1). Test-only pictures and checks for the float work.

What it does, each run:
  1. A new warrior (standard buy, knife worn), through doors e02 and e03 to the mess-hall crawler fig_enc_mess_1_1.
  2. Fight 1 only: the crawler at fight distance, the view level (pitch 0) and a picture; then the view tilted down
     to the crawler and a second picture (the camera is NOT changed; only the test's view is tilted).
  3. Fight 1 only: talk to the crawler once; a picture of the dialogue box; the log lines are read back.
  4. Fights: swing; watch each new float text. The first "hit N" and the first "miss" on the crawler's side each
     get one picture: slomo 0.1 as the blow lands, the picture, then slomo 1. Up to three fresh fights.

Rows: Saved/Screenshots/T008/t008_sw_float_results.txt. Pictures: Saved/Screenshots/T008/sw_*.png.
Not a balance test. The float duration (1.2 s, PROPOSAL) is NOT changed here.
"""
import os
import sys

import unreal

try:
    import dd_moves as m
    import t008_sw_float_steps as s
except ImportError:  # the editor's Python may not have Tests/ on its path
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m
    import t008_sw_float_steps as s

RESULTS = "t008_sw_float_results.txt"
FIGHTS = 3


def _safe(fn, label):
    """Run a step (plain function or generator); a Python exception is one FAIL row, not a stopped run."""
    try:
        r = fn()
        if hasattr(r, "send"):
            r = yield from r
        return r
    except Exception as e:  # noqa: BLE001 - report the step and keep going
        m.say(label, "FAIL", "exception: %s" % e)
        return None


def _level_and_tilt(crawler):
    """Fight distance, then the view level (pitch 0) and a picture; then the view tilted down to the crawler
    (the game's own aim, as stand_at sets it) and a second picture. Test-only; the camera code is not changed."""
    m.stand_at(crawler, 120.0)
    yield 0.6
    yaw = m.controller().get_control_rotation().yaw
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    yield 0.6
    lvl = yield from m.shot("sw_crawler_level")
    m.stand_at(crawler, 120.0)
    yield 0.6
    pitch = m.controller().get_control_rotation().pitch
    tilt = yield from m.shot("sw_crawler_tilt")
    m.say("crawler close view", "PASS" if (lvl and tilt) else "FAIL",
          "crawler at 120 cm; level view pitch 0 then tilted to the crawler pitch %.1f; pictures: level %s, tilt %s. "
          "Whether the crawler shows is read from the pictures (see the report)" % (pitch, lvl, tilt))
    yield 0.3


def _talk_once(crawler):
    """Talk to the crawler once: E on its talker. A picture of the box; the log lines are read back."""
    cpos = crawler.get_actor_location()
    tk = m.nearest(m.find_all("DDTalker"), cpos)
    if tk is None or m.dist2(tk.get_actor_location(), cpos) > 400.0:
        m.say("talk crawler", "FAIL", "no talker on the mess crawler (nearest DDTalker too far or none)")
        return False
    before = m.ret(m.call(tk, "get_said_count")) or 0
    m.stand_at(tk, 200.0)
    yield 0.4
    shown = None
    for _ in range(6):
        ok_p, shown = m.call(tk, "get_prompt_text")
        if ok_p and str(shown).strip():
            break
        m.key("R", 0.2)
        yield 0.4
    off = m._log_offset()
    m.key("E", 0.2)
    yield 1.8
    after = m.ret(m.call(tk, "get_said_count")) or 0
    box = yield from m.shot_ui("sw_talk_crawler")
    lines = m._log_since(off, "talk")
    has_name = any("Cave crawler" in ln for ln in lines)
    has_id = any("mon_" in ln for ln in lines)
    m.say("talk crawler", "PASS" if (after > before and box) else "FAIL",
          "prompt '%s'; said %s->%s; picture of the box %s; log 'Cave crawler' in talk lines: %s; "
          "'mon_' id in talk lines: %s; talk lines: %s"
          % (shown, before, after, box, has_name, has_id, lines[-3:]))
    yield 0.6
    return after > before


def _fight(crawler, st):
    """Swing until the crawler falls or the hero does; the float watch runs with each swing."""
    sv = m.store()
    spot = m.ret(m.call(crawler, "get_spot_id"))
    m.stand_at(crawler, 120.0)
    yield 0.4
    for _ in range(40):
        dead = m.ret(m.call(crawler, "is_dead")) is True
        if spot is not None and m.ret(m.call(sv, "is_monster_dead", spot)) is True:
            dead = True
        if dead:
            return "crawler fell"
        h = m._hero_now() or {}
        if h.get("hp") is not None and h["hp"] <= 0:
            return "hero fell"
        if m.pawn() is not None and m.dist2(crawler.get_actor_location(), m.pawn().get_actor_location()) > 300.0:
            m.stand_at(crawler, 120.0)
        yield from s.swing_and_watch(crawler, st)
    return "time ran out"


def _main():
    st = {"seen": set(), "hit": None, "miss": None, "texts": []}
    for n in range(1, FIGHTS + 1):
        if n > 1:
            if st["hit"] and st["miss"]:
                break
            back = yield from _safe(m.go_up, "go_up before float run %d" % n)
            if not back:
                try:  # the hero may have died; reload the town level by script (a test move, not a game check)
                    unreal.GameplayStatics.open_level(m.world(), "/Game/Maps/TownLevel")
                    m.say("reload town run %d" % n, "NOT RUN", "walk back failed; reloaded TownLevel by script")
                except Exception as e:  # noqa: BLE001
                    m.say("reload town run %d" % n, "FAIL", "could not reload TownLevel: %s" % e)
                    return
                yield 6.0
        started = yield from s.start(n)
        if not started:
            return
        worn = yield from s.knife()
        if not worn:
            m.say("run %d" % n, "FAIL", "could not wear a knife; stopped")
            return
        m.call(m.store(), "set_seed", 7200 + n)
        ok = yield from _safe(m.go_down, "go_down run %d" % n)
        if not ok:
            m.say("run %d" % n, "FAIL", "could not walk into the dungeon; stopped")
            return
        for eid in ("e02", "e03"):
            opened = yield from s.open_door(eid)
            if not opened:
                m.say("run %d" % n, "FAIL", "door %s did not open; stopped" % eid)
                return
        crawler = s.mess_crawler()
        if crawler is None:
            m.say("run %d" % n, "FAIL", "no creature with spot %s" % s.MESS_CRAWLER)
            return
        yield from s.go_to(crawler, 300.0, "mess crawler run %d" % n)
        if n == 1:
            yield from _safe(lambda: _level_and_tilt(crawler), "crawler close view")
            yield from _safe(lambda: _talk_once(crawler), "talk crawler")
        outcome = yield from _safe(lambda: _fight(crawler, st), "fight run %d" % n)
        m.say("run %d" % n, "PASS" if outcome == "crawler fell" else "FAIL",
              "%s; hit picture %s, miss picture %s so far; float texts seen: %s"
              % (outcome, st["hit"], st["miss"], st["texts"][-12:]))
    m.say("float summary", "PASS" if (st["hit"] and st["miss"]) else "FAIL",
          "hit float text %s; miss float text %s; all float texts seen: %s"
          % (st["hit"], st["miss"], st["texts"]))


STATE = m.run(_main, limit=1500.0, results=RESULTS)
