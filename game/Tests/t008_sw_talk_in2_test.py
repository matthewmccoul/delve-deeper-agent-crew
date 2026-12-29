"""t008_sw_talk_in2_test.py: one run of the liked-gift stop (T008, sw-talk-in-3).

Starts a thief in town, walks down to the dungeon, walks up to an ordinary monster whose talk
box shows at hostile, steps the subject to "Give a gift" and presses E. If the DDEVENT talk log
says gift_liked, polls that creature for about 8 seconds (hero stays 150 cm away, in sight):
the creature should report is_talk_stopped and never is_hunting. Then, as a control, walks to a
second ordinary monster that got no gift and polls it for about 10 seconds (observation only:
its sight roll is random). Sloppy by design: one pass, no retries of the press.
"""

import os
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m  # noqa: E402

# Talkers that are not ordinary monsters (bandits and town or dungeon NPCs).
NOT_MONSTER = ("bandit", "bandits", "healer_npc", "seer_npc", "hobb", "shopkeeper",
               "innkeeper", "hall_desk", "beggar", "mysterious_figure")


def _is_monster_talker(gid):
    return bool(gid) and gid not in NOT_MONSTER and not gid.startswith("bandit")


def _creature_for(gid):
    """The DDSceneCreature whose monster id is gid (None if absent)."""
    for c in m.find_all("DDSceneCreature"):
        if str(m.ret(m.call(c, "get_monster_id")) or "") == gid:
            return c
    return None


def _walk_to_talk_box(skip):
    """Walk up to the first ordinary monster (not in skip) that shows a talk box. Returns (talker, gid, prompt)."""
    for t in m.find_all("DDTalker"):
        cand = str(m.ret(m.call(t, "get_npc_id")) or "")
        if not _is_monster_talker(cand) or cand in skip:
            continue
        m.stand_at(t, 150.0)
        yield 0.4
        ok_p, prompt = m.call(t, "get_prompt_text")
        if ok_p and str(prompt).strip():
            return (t, cand, str(prompt))
    return (None, "", "")


def _poll(gid, seconds):
    """Poll the creature once a second: returns a list of (stopped, hunting) tuples."""
    rows = []
    c = _creature_for(gid)
    for _ in range(int(seconds)):
        if c is None:
            rows.append(("no-creature", "no-creature"))
        else:
            stopped = m.ret(m.call(c, "is_talk_stopped"))
            hunting = m.ret(m.call(c, "is_hunting"))
            rows.append((str(stopped), str(hunting)))
    return rows


def main_steps():
    yield from m.start_hero("thief", "Pip")
    yield from m.go_down()
    yield 1.5
    s = m.store()
    cid = m.HERO["id"]

    # --- Part 1: liked gift at hostile, before any blow ---
    target, gid, prompt = yield from _walk_to_talk_box(skip=())
    if target is None:
        m.say("talk_box", "FAIL", "no ordinary monster shows a talk box at hostile")
        return
    m.say("talk_box", "PASS", "monster %s shows its talk box at hostile: %r" % (gid, prompt[:60]))

    for _ in range(5):
        ok_p, prompt = m.call(target, "get_prompt_text")
        if "Give a gift" in str(prompt):
            break
        m.key("R", 0.2)
        yield 0.3
    ok_p, prompt = m.call(target, "get_prompt_text")
    gift_shown = "Give a gift" in str(prompt)
    m.say("gift_subject", "PASS" if gift_shown else "FAIL", "prompt=%r" % str(prompt)[:80])
    yield 0.3

    before = m.ret(m.call(s, "talk_score", cid, gid))
    off = m._log_offset()
    m.key("E", 0.2)
    yield 2.5
    after = m.ret(m.call(s, "talk_score", cid, gid))
    events = m._log_since(off, "DDEVENT talk")
    liked = any("gift_liked" in str(e) for e in events)
    m.say("talk_press_e", "PASS" if events else "FAIL",
          "group %s score %s->%s events=%s" % (gid, before, after, events[-2:]))
    if not liked:
        m.say("liked_gift_stop", "FAIL",
              "gift was not gift_liked (the stop is not tested); events=%s" % (events[-2:],))
    else:
        rows = _poll(gid, 8)
        stopped_any = any(r[0] == "True" for r in rows)
        hunted = any(r[1] == "True" for r in rows)
        ok = stopped_any and not hunted
        m.say("liked_gift_stop", "PASS" if ok else "FAIL",
              "gift_liked at hostile; 8 s polls (stopped, hunting): %s" % (rows,))
    yield from m.take_picture("t008_sw_talk_in2_stop")

    # --- Part 2: control, a second ordinary monster with no gift (observation only) ---
    t2, gid2, prompt2 = yield from _walk_to_talk_box(skip=(gid,))
    if t2 is None:
        m.say("control_unstopped", "NOT RUN", "no second ordinary monster shows a talk box")
    else:
        rows2 = _poll(gid2, 10)
        m.say("control_unstopped", "INFO",
              "no gift to %s; 10 s polls (stopped, hunting): %s" % (gid2, rows2))
    yield from m.take_picture("t008_sw_talk_in2_control")


m.run(main_steps, results="t008_sw_talk_in2_results.txt")
