"""t008_sw_talk_in_test.py: one short run of the ordinary-creature talk path (T008, sw-talk-in-2).

Starts a thief in town, walks down to the dungeon, lists the talkers there, then walks up to
an ordinary monster (not a bandit, not an NPC) whose talk box is showing at hostile, steps the
subject to "Give a gift" and presses E. Checks the score and the DDEVENT talk log line.
Sloppy by design: one pass, no retries of the press.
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


def main_steps():
    yield from m.start_hero("thief", "Pip")
    yield from m.go_down()
    yield 1.5
    s = m.store()
    cid = m.HERO["id"]

    rows = []
    for t in m.find_all("DDTalker"):
        gid = str(m.ret(m.call(t, "get_npc_id")) or "")
        _, prompt = m.call(t, "get_prompt_text")
        stage = m.ret(m.call(s, "talk_stage", cid, gid))
        rows.append("%s stage=%s prompt=%r" % (gid, stage, str(prompt)[:50]))
    m.say("talk_list", "PASS" if rows else "FAIL", "; ".join(rows) or "no DDTalker in the dungeon")
    yield 0.5

    # Walk up to each ordinary monster in turn until one shows a talk box.
    target = None
    gid = ""
    for t in m.find_all("DDTalker"):
        cand = str(m.ret(m.call(t, "get_npc_id")) or "")
        if not _is_monster_talker(cand):
            continue
        m.stand_at(t, 150.0)
        yield 0.4
        ok_p, prompt = m.call(t, "get_prompt_text")
        if ok_p and str(prompt).strip():
            target = t
            gid = cand
            break
    if target is None:
        m.say("talk_box", "FAIL", "no ordinary monster shows a talk box at hostile (each is hunting, dead or absent)")
        return
    m.say("talk_box", "PASS", "monster %s shows its talk box at hostile: %r" % (gid, str(prompt)[:60]))

    # Step the subject until the prompt names "Give a gift" (the only subject open at hostile).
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
    ok = bool(events)
    m.say("talk_press_e", "PASS" if ok else "FAIL",
          "group %s score %s->%s events=%s" % (gid, before, after, events[-2:]))
    yield from m.take_picture("t008_sw_talk_in")


m.run(main_steps, results="t008_sw_talk_in_results.txt")
