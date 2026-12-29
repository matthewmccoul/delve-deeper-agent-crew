"""t008_sw_errands3_test.py: T008 piece sw-errands-3 (the bring errand, the rare reward, the withdrawal).

A warrior is started in town. The script drives the Mysterious Figure's errand rules straight on the
store (the errand functions are UFUNCTIONs as of sw-errands-3). Checks:
  - a slay errand is offered and accepted on a later day, and a report with no kill is refused;
  - the slay is finished (a SHORTCUT: no monster is killed in this test; ErrandFinish stands in for the kill);
  - the bring errand asks for wpn_knife (round 0); a same-day offer is refused;
  - an EQUIPPED knife only is NOT taken: status 2, report refused, the knife stays on the hero;
  - a SPARE knife in the bag IS taken: status 1, report done, one copy leaves the bag, the equipped one stays;
  - the reward roll: with the chance pinned at 0.0 nothing is given; pinned at 1.0 (a forced low roll,
    the roll always lands below the chance) a rare item goes into the bag. The true 10% roll is NOT forced;
  - withdrawal: an accepted errand left for ten days is dropped once (errand:dropped deed, phase 0),
    the withdraw notice shows once.

Rows: Saved/Screenshots/T008/t008_sw_errands3_test_results.txt
Run from the crew folder: orchestration/unreal_test.sh t008_sw_errands3_test.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

RARE_ITEMS = ("arm_mail", "hlm_dwarf", "shd_dwarf")


def _char():
    return m.ret(m.call(m.store(), "get_character", m.HERO["id"]))


def _pack_count(item):
    c = _char()
    total = 0
    if c is None:
        return None
    for st in c.get_editor_property("pack"):
        if str(st.get_editor_property("id")) == item:
            total += int(st.get_editor_property("count"))
    return total


def _rare_pack_count():
    return sum(_pack_count(x) or 0 for x in RARE_ITEMS)


def _weapon_id():
    c = _char()
    if c is None:
        return None
    eq = c.get_editor_property("equipment")
    return str(eq.get_editor_property("weapon").get_editor_property("id"))


def _deed(name):
    c = _char()
    if c is None:
        return None
    n = 0
    for d in c.get_editor_property("deeds"):
        if str(d.get_editor_property("id")) == name:
            n += int(d.get_editor_property("count"))
    return n


def _report(s, hid):
    """ErrandReport has an out FName: returns (reported flag, item or None). None flag on a failed call."""
    ok, v = m.call(s, "ErrandReport", hid)
    if not ok:
        return None, str(v)
    if isinstance(v, (tuple, list)):
        flag = None
        item = None
        for x in v:
            if isinstance(x, bool):
                flag = x
            else:
                item = str(x)
        return bool(flag), item
    return bool(v), None


def _finish(s, hid):
    """ErrandFinish has an out FName: returns the rare item given, or None."""
    ok, v = m.call(s, "ErrandFinish", hid)
    if not ok:
        return "call failed: %s" % v
    r = m._unpack(v)
    return None if r is None else str(r)


def _say_ok(row, cond, text):
    m.say(row, "PASS" if cond else "FAIL", text)


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    yield 1.0

    s = m.store()
    hid = m.HERO["id"]
    if s is None or hid is None:
        m.say("errand3_setup", "FAIL", "no store or no hero after start_hero")
        return

    # Known rare chance for the whole test: 0.0 (no reward) unless a step says otherwise.
    try:
        s.set_editor_property("errand_rare_chance", 0.0)
    except Exception as e:  # noqa: BLE001
        m.say("errand3_setup", "FAIL", "could not set errand_rare_chance: %s" % e)
        return

    # Day 1: the ore lift is noted, the day advances, a slay errand is offered and accepted.
    m.call(s, "ErrandNoteOreLift", hid)
    m.call(s, "AdvanceDay", 1, "t008 errands 3 day 1")
    yield 1.0
    may = m.ret(m.call(s, "ErrandMayOffer", hid)) is True
    _say_ok("errand3_offer_next_day", may, "ErrandMayOffer on the next day: %s" % may)
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    _say_ok("errand3_accept_slay", phase == 2, "phase after accept %s (wanted 2)" % phase)

    # A slay report with no kill is refused.
    flag, _ = _report(s, hid)
    _say_ok("errand3_slay_no_kill_refused", flag is False, "slay report with no kill: reported=%s" % flag)

    # SHORTCUT: no monster is killed here. ErrandFinish stands in for the slay kill.
    _finish(s, hid)
    yield 0.5
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    bring = str(m.ret(m.call(s, "ErrandBringItem", hid)))
    _say_ok("errand3_slay_finished_turn_to_bring", phase == 0 and bring == "wpn_knife",
            "phase %s (wanted 0), bring item %s (wanted wpn_knife); slay was a shortcut, no kill simulated"
            % (phase, bring))

    # Same day: a new offer is refused (a bring after a same-day finish waits for the next day).
    may_same = m.ret(m.call(s, "ErrandMayOffer", hid)) is True
    _say_ok("errand3_same_day_no_offer", not may_same, "ErrandMayOffer the same day: %s (wanted False)" % may_same)

    # Day 2: the bring errand is offered and accepted.
    m.call(s, "AdvanceDay", 1, "t008 errands 3 day 2")
    yield 1.0
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    _say_ok("errand3_accept_bring", phase == 2, "bring accepted: phase %s (wanted 2)" % phase)

    # Equipped-only: strip spare knives, make sure the knife is worn, then try the hand-in.
    for _ in range(20):
        if (_pack_count("wpn_knife") or 0) <= 0:
            break
        m.call(s, "RemoveItem", hid, "wpn_knife", 1)
    m.call(s, "AddItem", hid, "wpn_knife", 1)
    idx = m.pack_index_of("wpn_knife")
    if idx is not None:
        m.call(s, "EquipItem", hid, idx)
    yield 0.6
    worn = _weapon_id() == "wpn_knife"
    spares = _pack_count("wpn_knife") or 0
    _say_ok("errand3_equipped_setup", worn and spares == 0,
            "knife worn: %s; spare knives in bag: %s (wanted worn and 0)" % (worn, spares))
    status = m.ret(m.call(s, "ErrandBringStatus", hid))
    _say_ok("errand3_equipped_status", status == 2, "bring status with worn knife only: %s (wanted 2)" % status)
    flag, _ = _report(s, hid)
    still_worn = _weapon_id() == "wpn_knife"
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    _say_ok("errand3_equipped_not_taken",
            flag is False and still_worn and phase == 2 and (_pack_count("wpn_knife") or 0) == 0,
            "report=%s; weapon still knife=%s; phase %s (wanted 2); bag knives %s (wanted 0)"
            % (flag, still_worn, phase, _pack_count("wpn_knife")))

    # Spare knife in the bag: taken, errand done.
    m.call(s, "AddItem", hid, "wpn_knife", 1)
    yield 0.4
    status = m.ret(m.call(s, "ErrandBringStatus", hid))
    _say_ok("errand3_spare_status", status == 1, "bring status with a spare in the bag: %s (wanted 1)" % status)
    before = _pack_count("wpn_knife") or 0
    flag, item = _report(s, hid)
    yield 0.4
    after = _pack_count("wpn_knife") or 0
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    _say_ok("errand3_spare_taken_and_done",
            flag is True and after == before - 1 and still_worn and _weapon_id() == "wpn_knife" and phase == 0,
            "reported=%s; bag knives %d -> %d (wanted one less); weapon knife=%s; phase %s (wanted 0)"
            % (flag, before, after, _weapon_id() == "wpn_knife", phase))
    _say_ok("errand3_reward_none_at_zero", item in (None, "None"),
            "rare chance 0.0: reward item %s (wanted none)" % item)

    # Forced roll: chance pinned at 1.0, so the roll always lands below it and a rare item must come.
    m.call(s, "AdvanceDay", 1, "t008 errands 3 day 3")
    yield 1.0
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)
    s.set_editor_property("errand_rare_chance", 1.0)
    rare_before = _rare_pack_count()
    got = _finish(s, hid)
    yield 0.4
    rare_after = _rare_pack_count()
    s.set_editor_property("errand_rare_chance", 0.0)
    _say_ok("errand3_forced_roll_gives_rare",
            got in RARE_ITEMS and rare_after == rare_before + 1,
            "forced roll (chance 1.0, a shortcut finish): item %s; rare items in bag %d -> %d"
            % (got, rare_before, rare_after))

    # Withdrawal: an accepted errand left ten days is dropped once, with the deed and one notice.
    m.call(s, "AdvanceDay", 1, "t008 errands 3 day 4")
    yield 1.0
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)
    dropped_before = _deed("errand:dropped") or 0
    m.call(s, "AdvanceDay", 10, "t008 errands 3 ten days")
    yield 1.5
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    dropped_after = _deed("errand:dropped") or 0
    _say_ok("errand3_withdrawn_after_ten_days",
            phase == 0 and dropped_after == dropped_before + 1,
            "phase %s (wanted 0); errand:dropped %d -> %d (wanted +1)" % (phase, dropped_before, dropped_after))
    notice1 = m.ret(m.call(s, "ErrandTakeWithdrawNotice", hid)) is True
    notice2 = m.ret(m.call(s, "ErrandTakeWithdrawNotice", hid)) is True
    _say_ok("errand3_withdraw_notice_once", notice1 and not notice2,
            "withdraw notice first take %s (wanted True), second take %s (wanted False)" % (notice1, notice2))


m.run(main_steps, results="t008_sw_errands3_test_results.txt")
