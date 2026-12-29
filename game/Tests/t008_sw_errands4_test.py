"""t008_sw_errands4_test.py: T008 piece sw-errands-4 (the Mysterious Figure's errand rules, real kills, no walking).

A warrior is started in town. No walking: the script drives the errand functions (UFUNCTIONs) on the store, and
kills real monsters through ResolveMonsterKill (the same call the fight makes), so the kill deeds are real.
Checks (brief item 6):
  (a) the ore lift is done, the next day a Cave crawler (mon_1) is offered;
  (b) a kill BEFORE accepting does not count; a kill AFTER accepting does (ErrandKills 0, then 1);
  (c) the bring takes a knife from the bag, never an equipped one (equipped only: status 2, refused, knife stays
      on the hero; then a spare in the bag: status 1, taken, the worn one stays);
  (d) round again to the ore lift: kind 2, round 1, key "hero#r1"; the next day the slay is a Mine wraith (mon_3);
  (e) a forced roll (chance pinned at 1.0 for one report, then back to 0.0) gives a rare item on a real slay report;
      the normal 10% roll is NOT checked here;
  (f) ten idle days withdraw an accepted bring at the daily update (no talk): errand:dropped +1, phase 0, the turn
      moves to the ore lift, the withdraw notice shows once.
Also reported: the errand:done deed (+1 per finished errand) and the migration call (ErrandMigrateOreLift): the slay
it leaves is not offered the same day, only the next day.

Words (creature and item names from data) are NOT checked here: the names are read in the town figure's code, and
no UFUNCTION returns them. NOT RUN in this script.

Rows: Saved/Screenshots/T008/t008_sw_errands4_test_results.txt
Run from the crew folder: orchestration/unreal_test.sh t008_sw_errands4_test.py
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
# Spots from dungeon_layout.json: mon_1 in the mess hall, mon_3 on the ore lift. Neither starts with "placed_".
SPOT_MON_1 = "fig_enc_mess_1_1"
SPOT_MON_3 = "fig_enc_lift_1_1"


def _char():
    return m.ret(m.call(m.store(), "get_character", m.HERO["id"]))


def _pack_count(item):
    c = _char()
    if c is None:
        return None
    total = 0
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


def _where():
    p = m.pawn()
    try:
        return p.get_actor_location()
    except Exception:  # noqa: BLE001
        return unreal.Vector(0.0, 0.0, 0.0)


def _report(s, hid):
    """ErrandReport returns (reported flag, rare item or None). A failed call gives (None, reason)."""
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


def _kill(s, hid, spot, mon):
    ok, v = m.call(s, "ResolveMonsterKill", hid, spot, mon, _where())
    return ok, v


def _say_ok(row, cond, text):
    m.say(row, "PASS" if cond else "FAIL", text)


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    yield 1.0

    s = m.store()
    hid = m.HERO["id"]
    if s is None or hid is None:
        m.say("errand4_setup", "FAIL", "no store or no hero after start_hero")
        return

    # Rare chance 0.0 unless a step pins it. Reset at the end too.
    try:
        s.set_editor_property("errand_rare_chance", 0.0)
    except Exception as e:  # noqa: BLE001
        m.say("errand4_setup", "FAIL", "could not set errand_rare_chance: %s" % e)
        return

    # ---- (a) ore lift done, next day a crawler --------------------------------------------------
    m.call(s, "ErrandNoteOreLift", hid)
    m.call(s, "AdvanceDay", 1, "t008 errands 4 day 1")
    yield 1.0
    may = m.ret(m.call(s, "ErrandMayOffer", hid)) is True
    target = str(m.ret(m.call(s, "ErrandTarget", hid)))
    _say_ok("a_ore_lift_then_next_day_crawler",
            may and target == "mon_1",
            "ErrandMayOffer %s (wanted True); ErrandTarget %s (wanted mon_1, Cave crawler)" % (may, target))
    m.call(s, "ErrandOffered", hid)

    # ---- (b) a kill before accepting does not count; one after does -----------------------------
    ok, v = _kill(s, hid, SPOT_MON_1, "mon_1")
    if not ok:
        _say_ok("b_kill_call", False, "ResolveMonsterKill before accept failed: %s" % v)
    yield 0.3
    m.call(s, "ErrandAccept", hid)
    kills0 = m.ret(m.call(s, "ErrandKills", hid))
    _say_ok("b_kill_before_accept_not_counted", kills0 == 0,
            "ErrandKills right after accept: %s (wanted 0)" % kills0)
    flag, _ = _report(s, hid)
    _say_ok("b_report_with_no_counted_kill_refused", flag is False,
            "slay report before any counted kill: reported=%s (wanted False)" % flag)
    ok, v = _kill(s, hid, SPOT_MON_1, "mon_1")
    if not ok:
        _say_ok("b_kill_call", False, "ResolveMonsterKill after accept failed: %s" % v)
    yield 0.3
    kills1 = m.ret(m.call(s, "ErrandKills", hid))
    _say_ok("b_kill_after_accept_counts", kills1 == 1,
            "ErrandKills after one kill following accept: %s (wanted 1)" % kills1)

    done_before = _deed("errand:done") or 0
    flag, _ = _report(s, hid)
    yield 0.4
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    kind = m.ret(m.call(s, "ErrandKind", hid))
    done_after = _deed("errand:done") or 0
    _say_ok("b_slay_reported_turn_to_bring",
            flag is True and phase == 0 and kind == 1 and done_after == done_before + 1,
            "reported=%s; phase %s (wanted 0); kind %s (wanted 1 = bring); errand:done %d -> %d (wanted +1)"
            % (flag, phase, kind, done_before, done_after))

    # ---- (c) the bring: a knife from the bag, never an equipped one ------------------------------
    m.call(s, "AdvanceDay", 1, "t008 errands 4 day 2")
    yield 1.0
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)
    bring = str(m.ret(m.call(s, "ErrandBringItem", hid)))
    _say_ok("c_bring_is_knife", bring == "wpn_knife", "bring item %s (wanted wpn_knife)" % bring)

    for _ in range(20):
        if (_pack_count("wpn_knife") or 0) <= 0:
            break
        m.call(s, "RemoveItem", hid, "wpn_knife", 1)
    m.call(s, "AddItem", hid, "wpn_knife", 1)
    idx = m.pack_index_of("wpn_knife")
    if idx is not None:
        m.call(s, "EquipItem", hid, idx)
    yield 0.6
    # Equipping swaps the knife already worn back into the bag; take every spare out again.
    for _ in range(20):
        if (_pack_count("wpn_knife") or 0) <= 0:
            break
        m.call(s, "RemoveItem", hid, "wpn_knife", 1)
    yield 0.3
    worn = _weapon_id() == "wpn_knife"
    spares = _pack_count("wpn_knife") or 0
    _say_ok("c_equipped_setup", worn and spares == 0,
            "knife worn: %s; spare knives in bag: %s (wanted worn and 0)" % (worn, spares))
    status = m.ret(m.call(s, "ErrandBringStatus", hid))
    _say_ok("c_equipped_only_status_2", status == 2,
            "bring status with the worn knife only: %s (wanted 2)" % status)
    flag, _ = _report(s, hid)
    still_worn = _weapon_id() == "wpn_knife"
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    _say_ok("c_equipped_only_refused",
            flag is False and still_worn and phase == 2 and (_pack_count("wpn_knife") or 0) == 0,
            "report=%s (wanted False); knife still worn=%s; phase %s (wanted 2); bag knives %s (wanted 0)"
            % (flag, still_worn, phase, _pack_count("wpn_knife")))

    m.call(s, "AddItem", hid, "wpn_knife", 1)
    yield 0.4
    status = m.ret(m.call(s, "ErrandBringStatus", hid))
    _say_ok("c_spare_status_1", status == 1, "bring status with a spare in the bag: %s (wanted 1)" % status)
    before = _pack_count("wpn_knife") or 0
    done_before = _deed("errand:done") or 0
    flag, _ = _report(s, hid)
    yield 0.4
    after = _pack_count("wpn_knife") or 0
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    done_after = _deed("errand:done") or 0
    _say_ok("c_spare_taken_worn_stays",
            flag is True and after == before - 1 and _weapon_id() == "wpn_knife" and phase == 0
            and done_after == done_before + 1,
            "reported=%s; bag knives %d -> %d (wanted one less); worn knife=%s; phase %s (wanted 0); "
            "errand:done %d -> %d (wanted +1)"
            % (flag, before, after, _weapon_id() == "wpn_knife", phase, done_before, done_after))

    # ---- (d) round again to the ore lift ---------------------------------------------------------
    kind = m.ret(m.call(s, "ErrandKind", hid))
    rnd = m.ret(m.call(s, "ErrandRound", hid))
    okey = str(m.ret(m.call(s, "ErrandOreLiftKey", hid)))
    _say_ok("d_round_again_at_ore_lift",
            kind == 2 and rnd == 1 and okey == "hero#r1",
            "kind %s (wanted 2); round %s (wanted 1); ore lift key %s (wanted hero#r1)" % (kind, rnd, okey))
    m.call(s, "ErrandNoteOreLift", hid)
    m.call(s, "AdvanceDay", 1, "t008 errands 4 day 3")
    yield 1.0
    may = m.ret(m.call(s, "ErrandMayOffer", hid)) is True
    target = str(m.ret(m.call(s, "ErrandTarget", hid)))
    _say_ok("d_round_one_slay_is_mine_wraith",
            may and target == "mon_3",
            "ErrandMayOffer %s (wanted True); round-1 target %s (wanted mon_3, Mine wraith)" % (may, target))

    # ---- (e) forced low roll gives a rare item on a real slay report ----------------------------
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)
    ok, v = _kill(s, hid, SPOT_MON_3, "mon_3")
    if not ok:
        _say_ok("e_kill_call", False, "ResolveMonsterKill mon_3 failed: %s" % v)
    yield 0.3
    s.set_editor_property("errand_rare_chance", 1.0)
    rare_before = {x: (_pack_count(x) or 0) for x in RARE_ITEMS}
    flag, _ = _report(s, hid)  # the out-parameter does not come back through Python; read the bag instead
    yield 0.4
    rare_after = {x: (_pack_count(x) or 0) for x in RARE_ITEMS}
    s.set_editor_property("errand_rare_chance", 0.0)
    gained = [x for x in RARE_ITEMS if rare_after[x] == rare_before[x] + 1]
    item = gained[0] if len(gained) == 1 else None
    _say_ok("e_forced_roll_gives_rare",
            flag is True and item is not None and sum(rare_after.values()) == sum(rare_before.values()) + 1,
            "reported=%s; bag gained %s (wanted exactly one rare item); rare items %d -> %d (wanted +1)"
            % (flag, item, sum(rare_before.values()), sum(rare_after.values())))

    # ---- (f) ten idle days withdraw at the daily update -------------------------------------------
    m.call(s, "AdvanceDay", 1, "t008 errands 4 day 4")
    yield 1.0
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)
    dropped_before = _deed("errand:dropped") or 0
    m.call(s, "AdvanceDay", 10, "t008 errands 4 ten idle days")
    yield 1.5
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    kind = m.ret(m.call(s, "ErrandKind", hid))
    dropped_after = _deed("errand:dropped") or 0
    _say_ok("f_withdrawn_at_daily_update",
            phase == 0 and dropped_after == dropped_before + 1 and kind == 2,
            "phase %s (wanted 0); errand:dropped %d -> %d (wanted +1); kind %s (wanted 2 = ore lift)"
            % (phase, dropped_before, dropped_after, kind))
    notice1 = m.ret(m.call(s, "ErrandTakeWithdrawNotice", hid)) is True
    notice2 = m.ret(m.call(s, "ErrandTakeWithdrawNotice", hid)) is True
    _say_ok("f_withdraw_notice_once", notice1 and not notice2,
            "withdraw notice first take %s (wanted True), second take %s (wanted False)" % (notice1, notice2))

    # ---- migration (store side): an ore lift already done moves the turn to the slay, which waits a later day ----
    m.call(s, "ErrandMigrateOreLift", hid)
    kind = m.ret(m.call(s, "ErrandKind", hid))
    may_today = m.ret(m.call(s, "ErrandMayOffer", hid)) is True
    _say_ok("migration_ore_lift_to_slay_waits_today", kind == 0 and not may_today,
            "after migrate: kind %s (wanted 0); ErrandMayOffer today %s (wanted False)" % (kind, may_today))
    m.call(s, "AdvanceDay", 1, "t008 errands 4 migration next day")
    yield 1.0
    may_next = m.ret(m.call(s, "ErrandMayOffer", hid)) is True
    _say_ok("migration_slay_offered_next_day", may_next,
            "ErrandMayOffer the next day %s (wanted True)" % may_next)

    s.set_editor_property("errand_rare_chance", 0.0)


m.run(main_steps, results="t008_sw_errands4_test_results.txt")
