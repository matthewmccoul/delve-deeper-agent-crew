"""t008_sw_night_resume_2.py: a night cut short after three of the seven watcher judgments, saved, loaded and finished;
then a Wait whose night is cut short, saved, loaded and finished, with the hero alive in town (T008, sw-night-resume-2).

Test-only hook: debug_arm_night_cut(3) makes the next night stop after three finished judgments, as if the game closed
(the night stays open). Real play never arms it. Steps, each checked from the store and the log:
  0. Brann (warrior) is in town with 50 gold and full hit points.
  1. Arm the cut at 3. Rest at the inn: the day goes up by one; the night stops after three judgments.
  2. The first three watchers carry the new day; the other four do not. The log says "night cut (test)", not "night closed".
  3. Save (debug_save 1), load (debug_load 1). The three finished judgments are kept as they were (not judged again);
     the other four are judged once; the night closes; the morning lines are readable.
  4. Wait case: Brann is healed, the cut is armed again, Brann dies in the mine and chooses Wait. The body is carried home
     and Brann is still dead; the night stops after three judgments (the Wait is not finished yet).
  5. Save (debug_save 2), load (debug_load 2). The night finishes, the Wait is finished on load, Brann is alive in town,
     the body record is gone, and the wait marker is cleared.
Rows go to Saved/Screenshots/T008/t008_sw_night_resume_2_results.txt.
"""
import os
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m

GOLD = 50          # so the Wait's revival is paid from Brann's own purse
CUT_AFTER = 3      # judgments finished before the cut


def field(obj, name):
    try:
        return obj.get_editor_property(name)
    except Exception as e:  # noqa: BLE001
        return "?%s(%s)" % (name, e)


def game():
    return m.ret(m.call(m.store(), "get_current_game"))


def gflag(g):
    """The night-open flag of the game (the property name is bNightOpen; Python may show it with or without the b_)."""
    if g is None:
        return None
    for name in ("b_night_open", "bNightOpen", "night_open"):
        v = field(g, name)
        if isinstance(v, bool):
            return v
    return None


def wait_marker(g):
    return str(field(g, "wait_character_id")) if g is not None else None


def morning_count(g):
    try:
        return len(g.get_editor_property("morning"))
    except Exception:  # noqa: BLE001
        return None


def watchers_of(cid):
    """[(watcher_id, last_day, score)] for the hero's seven watchers, or None if the store cannot read the hero.
    A field that cannot be read shows as None, so the check FAILs rather than raising."""
    c = m.ret(m.call(m.store(), "get_character", cid))
    if c is None:
        return None
    out = []
    for w in field(c, "watchers") or []:
        ld, sc = field(w, "last_day"), field(w, "score")
        out.append((str(field(w, "watcher_id")),
                    ld if isinstance(ld, int) else None,
                    sc if isinstance(sc, int) else None))
    return out


def die():
    """Down into the mine, and dead: the death page opens about 2.6 s later (the reference test's die)."""
    if "Town" in m.world().get_name():
        yield from m.go_down()
        yield 2.0
    m.call(m.store(), "damage_character", m.HERO["id"], 999)
    yield 5.0
    h = m._hero_now() or {}
    m.say("dead", "PASS" if (h.get("hp") or 0) <= 0 else "FAIL",
          "hero %s hp=%s level=%s" % (m.HERO["id"], h.get("hp"), m.world().get_name()))


def body_of(cid):
    g = game()
    if g is None:
        return "no game"
    for b in g.get_editor_property("bodies"):
        if str(field(b, "character_id")) == str(cid):
            return {"state": str(field(b, "state")), "place": str(field(b, "place"))}
    return None


def hp_of(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    return field(c, "hit_points") if c is not None else None


def place_of(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    return str(field(c, "place")) if c is not None else ""


def day_now():
    return (m._hero_now() or {}).get("day")


def log_has(off, needle):
    return len(m._log_since(off, needle)) > 0


def heal(cid):
    ok, msg = m.call(m.store(), "heal_character", cid, 999)
    return ok


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    brann = str(m.HERO["id"])

    # 0. Brann in town with gold and full hit points.
    ok_g, _ = m.call(m.store(), "add_gold", brann, GOLD)
    yield 0.5
    heal(brann)
    yield 0.5
    w0 = watchers_of(brann)
    # The watcher records are made on the first judgment (lazy), so a new hero has none yet.
    m.say("0 watcher records before any night", "PASS" if w0 == [] else "FAIL", "watchers=%s (lazy: none before a night)" % (w0,))
    m.say("0 Brann ready", "PASS" if ok_g and (hp_of(brann) or 0) > 0 and "TOWN" in place_of(brann).upper() else "FAIL",
          "gold=%s hp=%s place=%s" % (field(m.ret(m.call(m.store(), "get_character", brann)), "gold"), hp_of(brann), place_of(brann)))

    # 1. Cut the night after three judgments, then rest at the inn.
    ok_arm, msg_arm = m.call(m.store(), "debug_arm_night_cut", CUT_AFTER)
    m.say("1 cut armed", "PASS" if ok_arm else "FAIL", "debug_arm_night_cut %d: %s" % (CUT_AFTER, msg_arm))
    d0 = day_now()
    off = m._log_offset()
    yield from m.rest_at_inn()
    yield 1.0
    d1 = day_now()

    # 2. Three judgments done (the first three in order), four not; the log says cut, not closed.
    mid = watchers_of(brann) or []
    flags = [w[1] == d1 for w in mid]
    # Only judged watchers have a record yet: exactly CUT_AFTER records, all on the new day. The other four have none.
    m.say("2 three judged, four not", "PASS" if len(mid) == CUT_AFTER and all(flags) else "FAIL",
          "day %s->%s; records=%d (wanted %d, all on day %s); watchers=%s" % (d0, d1, len(mid), CUT_AFTER, d1, mid))
    cut_logged = log_has(off, "night cut (test)")
    closed_logged = log_has(off, "night closed")
    m.say("2 night cut, not closed", "PASS" if cut_logged and not closed_logged else "FAIL",
          "cut logged=%s; closed logged=%s" % (cut_logged, closed_logged))
    m.say("2 night still open", "PASS" if gflag(game()) is True else "FAIL", "bNightOpen=%s" % gflag(game()))

    # 3. Save at the cut, load, and let the load finish the night.
    snap = watchers_of(brann) or []
    yield from m.save_game(1)
    off2 = m._log_offset()
    yield from m.load_game(1)
    yield 1.5
    after = watchers_of(brann) or []
    kept = after[:CUT_AFTER] == snap[:CUT_AFTER]
    all_done = len(after) == 7 and all(w[1] == d1 for w in after)
    m.say("3 finished judgments kept, not rerun", "PASS" if kept else "FAIL",
          "first three before=%s after=%s" % (snap[:CUT_AFTER], after[:CUT_AFTER]))
    m.say("3 remaining judgments done once", "PASS" if all_done else "FAIL",
          "last_day after load=%s (wanted %s on all seven)" % ([w[1] for w in after], d1))
    judged_lines = [ln for ln in m._log_since(off2, "DDEVENT watcher") if " -> " in ln]
    want_lines = 7 - CUT_AFTER
    m.say("3 judgments run after load = 4", "PASS" if len(judged_lines) == want_lines else "FAIL",
          "%d judgment log lines after load (wanted %d): %s" % (len(judged_lines), want_lines, judged_lines[:4]))
    m.say("3 night resumed and closed", "PASS" if log_has(off2, "night resumed") and log_has(off2, "night closed")
          and gflag(game()) is False else "FAIL",
          "resumed=%s closed=%s bNightOpen=%s" % (log_has(off2, "night resumed"), log_has(off2, "night closed"), gflag(game())))
    m.say("4 morning lines readable", "PASS" if morning_count(game()) is not None else "FAIL",
          "morning lines=%s" % morning_count(game()))

    # 4. Wait case: healed, cut armed again, dies in the mine, chooses Wait.
    heal(brann)
    yield 0.5
    m.call(m.store(), "debug_arm_night_cut", CUT_AFTER)
    yield from die()
    m.click("Wait")
    yield 4.0
    b_mid = body_of(brann)
    dead_mid = (hp_of(brann) or 0) <= 0
    m.say("5 Wait cut: body home, Brann dead, night open", "PASS" if isinstance(b_mid, dict) and "HOME" in b_mid["state"].upper()
          and dead_mid and gflag(game()) is True else "FAIL",
          "body=%s hp=%s bNightOpen=%s wait marker=%s" % (b_mid, hp_of(brann), gflag(game()), wait_marker(game())))
    m.click("Continue")
    yield 2.0

    # 5. Save at the cut, load; the load finishes the night and then the Wait.
    yield from m.save_game(2)
    off3 = m._log_offset()
    yield from m.load_game(2)
    yield 2.5
    hp = hp_of(brann)
    place = place_of(brann)
    m.say("5 Wait finished on load: Brann alive in town", "PASS" if (hp or 0) > 0 and "TOWN" in place.upper() else "FAIL",
          "hp=%s place=%s" % (hp, place))
    m.say("5 body record gone", "PASS" if body_of(brann) is None else "FAIL", "body=%s" % (body_of(brann),))
    m.say("5 night closed and wait marker cleared", "PASS" if gflag(game()) is False and not wait_marker(game()) else "FAIL",
          "bNightOpen=%s wait marker=%s" % (gflag(game()), wait_marker(game())))
    m.say("5 load log", "PASS" if log_has(off3, "wait finished") else "FAIL",
          "'wait finished' logged=%s, 'night resumed' logged=%s" % (log_has(off3, "wait finished"), log_has(off3, "night resumed")))
    yield from m.take_picture("brann_alive_after_load")


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_sw_night_resume_2_results.txt")
