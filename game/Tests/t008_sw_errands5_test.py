"""t008_sw_errands5_test.py: T008 piece sw-errands-5 (errand progress, withdrawal, and the per-hero ore lift).

No walking. A warrior (hero A, the world's first hero) is started in town. The script drives the errand functions on
the store and kills real monsters through ResolveMonsterKill (the same call the fight makes).
Checks (brief test list):
  1. a slay with a counted kill is still there after ten days (phase 2, kind 0, no errand:dropped);
  2. a bring with nothing in the bag is withdrawn after ten days (errand:dropped +1, the turn moves to the ore lift);
     the withdrawn ore lift waits a later day (not offered the same day, offered the next day);
  3. a bring is reported (a spare is in the bag): the ore lift is NOT offered the same day, and is offered the next day;
  4. hero A finishes the ore lift: kind 0, the slay is next;
  5. hero B is created: its ore lift key is not "hero", and its first ore lift is offered at once;
  6. hero A is still on the slay after hero B is created.
Words, names and the town figure's walk-up are not checked here (no UFUNCTION returns them; no walking).
Evidence: NOT RUN until the Software Engineer runs it with orchestration/unreal_test.sh.

Rows: Saved/Screenshots/T008/t008_sw_errands5_test_results.txt
Run from the crew folder: orchestration/unreal_test.sh t008_sw_errands5_test.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

# Spots from dungeon_layout.json: mon_1 in the mess hall, mon_3 on the ore lift. Neither starts with "placed_".
SPOT_MON_1 = "fig_enc_mess_1_1"
SPOT_MON_3 = "fig_enc_lift_1_1"


def _char(hid):
    return m.ret(m.call(m.store(), "get_character", hid))


def _pack_count(hid, item):
    c = _char(hid)
    if c is None:
        return None
    total = 0
    for st in c.get_editor_property("pack"):
        if str(st.get_editor_property("id")) == item:
            total += int(st.get_editor_property("count"))
    return total


def _clear_bag(hid, item):
    for _ in range(20):
        if (_pack_count(hid, item) or 0) <= 0:
            break
        m.call(m.store(), "RemoveItem", hid, item, 1)


def _deed(hid, name):
    c = _char(hid)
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
        return m.unreal.Vector(0.0, 0.0, 0.0)


def _report(s, hid):
    """ErrandReport returns (reported flag, rare item or None). A failed call gives (None, reason)."""
    ok, v = m.call(s, "ErrandReport", hid)
    if not ok:
        return None, str(v)
    if isinstance(v, (tuple, list)):
        flag = None
        for x in v:
            if isinstance(x, bool):
                flag = x
        return bool(flag), None
    return bool(v), None


def _kill(s, hid, spot, mon):
    return m.call(s, "ResolveMonsterKill", hid, spot, mon, _where())


def _say_ok(row, cond, text):
    m.say(row, "PASS" if cond else "FAIL", text)


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    yield 1.0

    s = m.store()
    hid = m.HERO["id"]
    if s is None or hid is None:
        m.say("errand5_setup", "FAIL", "no store or no hero after start_hero")
        return

    try:
        s.set_editor_property("errand_rare_chance", 0.0)
    except Exception as e:  # noqa: BLE001
        m.say("errand5_setup", "FAIL", "could not set errand_rare_chance: %s" % e)
        return

    # ---- hero A: the ore lift is done (the world's first hero keeps the plain key "hero") -----------
    key_a0 = str(m.ret(m.call(s, "ErrandOreLiftKey", hid)))
    _say_ok("0_first_hero_keeps_plain_key", key_a0 == "hero", "hero A ore lift key %s (wanted hero)" % key_a0)
    m.call(s, "ErrandNoteOreLift", hid)
    m.call(s, "AdvanceDay", 1, "t008 errands 5 day 1")
    yield 1.0
    may = m.ret(m.call(s, "ErrandMayOffer", hid)) is True
    target = str(m.ret(m.call(s, "ErrandTarget", hid)))
    _say_ok("0b_slay_offered_next_day", may and target == "mon_1",
            "ErrandMayOffer %s (wanted True); ErrandTarget %s (wanted mon_1)" % (may, target))
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)

    # ---- 1. a counted kill keeps the slay through ten days ------------------------------------------
    ok, v = _kill(s, hid, SPOT_MON_1, "mon_1")
    if not ok:
        _say_ok("1_kill_call", False, "ResolveMonsterKill failed: %s" % v)
    yield 0.3
    kills = m.ret(m.call(s, "ErrandKills", hid))
    dropped_before = _deed(hid, "errand:dropped") or 0
    m.call(s, "AdvanceDay", 10, "t008 errands 5 ten days with a kill")
    yield 1.5
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    kind = m.ret(m.call(s, "ErrandKind", hid))
    dropped_after = _deed(hid, "errand:dropped") or 0
    _say_ok("1_kill_keeps_slay_after_ten_days",
            phase == 2 and kind == 0 and (kills or 0) >= 1 and dropped_after == dropped_before,
            "kills %s (wanted >=1); phase %s (wanted 2); kind %s (wanted 0); errand:dropped %d -> %d (wanted no change)"
            % (kills, phase, kind, dropped_before, dropped_after))

    # The slay is reported; the turn moves to the bring.
    flag, _ = _report(s, hid)
    yield 0.4
    kind = m.ret(m.call(s, "ErrandKind", hid))
    _say_ok("1b_slay_reported_turn_to_bring", flag is True and kind == 1,
            "slay reported=%s (wanted True); kind %s (wanted 1 = bring)" % (flag, kind))

    # ---- 2. a bring with nothing in the bag is withdrawn after ten days -----------------------------
    m.call(s, "AdvanceDay", 1, "t008 errands 5 day 2")
    yield 1.0
    _clear_bag(hid, "wpn_knife")
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)
    status = m.ret(m.call(s, "ErrandBringStatus", hid))
    _say_ok("2_bring_has_no_progress", status == 0, "bring status %s (wanted 0: nothing in the bag)" % status)
    dropped_before = _deed(hid, "errand:dropped") or 0
    m.call(s, "AdvanceDay", 10, "t008 errands 5 ten days, no bring")
    yield 1.5
    phase = m.ret(m.call(s, "ErrandPhase", hid))
    kind = m.ret(m.call(s, "ErrandKind", hid))
    dropped_after = _deed(hid, "errand:dropped") or 0
    _say_ok("2_bring_with_nothing_withdrawn",
            phase == 0 and kind == 2 and dropped_after == dropped_before + 1,
            "phase %s (wanted 0); kind %s (wanted 2 = ore lift); errand:dropped %d -> %d (wanted +1)"
            % (phase, kind, dropped_before, dropped_after))
    may_today = m.ret(m.call(s, "ErrandMayOfferOreLift", hid)) is True
    _say_ok("2b_withdrawn_ore_lift_not_same_day", not may_today,
            "ErrandMayOfferOreLift the same day %s (wanted False)" % may_today)
    m.call(s, "AdvanceDay", 1, "t008 errands 5 day after withdrawal")
    yield 1.0
    may_next = m.ret(m.call(s, "ErrandMayOfferOreLift", hid)) is True
    _say_ok("2c_withdrawn_ore_lift_offered_next_day", may_next,
            "ErrandMayOfferOreLift the next day %s (wanted True)" % may_next)

    # ---- 3. hero A finishes the round-1 ore lift; slay; bring is reported; ore lift next day ----------
    key_a1 = str(m.ret(m.call(s, "ErrandOreLiftKey", hid)))
    _say_ok("3_round_one_key", key_a1 == "hero#r1", "ore lift key %s (wanted hero#r1)" % key_a1)
    m.call(s, "ErrandNoteOreLift", hid)
    m.call(s, "AdvanceDay", 1, "t008 errands 5 day round 1")
    yield 1.0
    may = m.ret(m.call(s, "ErrandMayOffer", hid)) is True
    target = str(m.ret(m.call(s, "ErrandTarget", hid)))
    _say_ok("3b_round_one_slay_offered", may and target == "mon_3",
            "ErrandMayOffer %s (wanted True); round-1 target %s (wanted mon_3)" % (may, target))
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)
    ok, v = _kill(s, hid, SPOT_MON_3, "mon_3")
    if not ok:
        _say_ok("3c_kill_call", False, "ResolveMonsterKill mon_3 failed: %s" % v)
    yield 0.3
    flag, _ = _report(s, hid)
    yield 0.4
    kind = m.ret(m.call(s, "ErrandKind", hid))
    _say_ok("3c_round_one_slay_reported", flag is True and kind == 1,
            "slay reported=%s (wanted True); kind %s (wanted 1)" % (flag, kind))
    m.call(s, "AdvanceDay", 1, "t008 errands 5 day bring")
    yield 1.0
    m.call(s, "ErrandOffered", hid)
    m.call(s, "ErrandAccept", hid)
    bring = str(m.ret(m.call(s, "ErrandBringItem", hid)))
    m.call(s, "AddItem", hid, bring, 1)
    yield 0.4
    status = m.ret(m.call(s, "ErrandBringStatus", hid))
    round_before = m.ret(m.call(s, "ErrandRound", hid))
    _say_ok("3d_bring_spare_in_bag", status == 1,
            "bring %s: status %s with a spare in the bag (wanted 1)" % (bring, status))
    flag, _ = _report(s, hid)
    yield 0.4
    kind = m.ret(m.call(s, "ErrandKind", hid))
    round_after = m.ret(m.call(s, "ErrandRound", hid))
    may_today = m.ret(m.call(s, "ErrandMayOfferOreLift", hid)) is True
    _say_ok("3e_bring_reported_ore_lift_not_same_day",
            flag is True and kind == 2 and round_after == (round_before or 0) + 1 and not may_today,
            "bring reported=%s (wanted True); kind %s (wanted 2); round %s -> %s (wanted +1); "
            "ore lift offered the same day %s (wanted False)"
            % (flag, kind, round_before, round_after, may_today))
    m.call(s, "AdvanceDay", 1, "t008 errands 5 day ore lift")
    yield 1.0
    may_next = m.ret(m.call(s, "ErrandMayOfferOreLift", hid)) is True
    _say_ok("3f_ore_lift_offered_next_day", may_next,
            "ErrandMayOfferOreLift the next day %s (wanted True)" % may_next)

    # ---- 4. hero A finishes the ore lift: the slay is next --------------------------------------------
    m.call(s, "ErrandNoteOreLift", hid)
    kind_a = m.ret(m.call(s, "ErrandKind", hid))
    key_a2 = str(m.ret(m.call(s, "ErrandOreLiftKey", hid)))
    _say_ok("4_hero_a_finished_ore_lift", kind_a == 0 and key_a2 == "hero#r2",
            "hero A kind %s (wanted 0 = slay); ore lift key %s (wanted hero#r2)" % (kind_a, key_a2))

    # ---- 5. hero B is created and offered the ore lift at once (first ore lift) -----------------------
    ok_c, raw_c = m.call(s, "new_character", "Second", "f", m._look(),
                         m.unreal.DDAlign.NEUTRAL, "warrior", m._stats("warrior"), "human")
    made = bool(ok_c) and m._flag(raw_c)
    bid = m._unpack(raw_c) if ok_c else None
    yield 0.6
    if not made or not m._valid_id(bid):
        _say_ok("5_hero_b_created", False, "new_character: flag=%r value=%r raw=%r" % (made, bid, raw_c))
    else:
        key_b = str(m.ret(m.call(s, "ErrandOreLiftKey", bid)))
        kind_b = m.ret(m.call(s, "ErrandKind", bid))
        may_b = m.ret(m.call(s, "ErrandMayOfferOreLift", bid)) is True
        _say_ok("5_hero_b_offered_ore_lift_at_once",
                key_b != "hero" and kind_b == 2 and may_b,
                "hero B id %s; ore lift key %s (wanted not hero); kind %s (wanted 2); offered %s (wanted True)"
                % (bid, key_b, kind_b, may_b))

    # ---- 6. hero A is still on the slay -----------------------------------------------------------------
    kind_a = m.ret(m.call(s, "ErrandKind", hid))
    phase_a = m.ret(m.call(s, "ErrandPhase", hid))
    _say_ok("6_hero_a_still_on_slay", kind_a == 0 and phase_a == 0,
            "hero A kind %s (wanted 0 = slay); phase %s (wanted 0 = none accepted)" % (kind_a, phase_a))

    s.set_editor_property("errand_rare_chance", 0.0)


m.run(main_steps, results="t008_sw_errands5_test_results.txt")
