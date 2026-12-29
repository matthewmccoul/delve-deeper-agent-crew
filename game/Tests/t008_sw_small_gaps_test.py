"""t008_sw_small_gaps_test.py: T008 job sw-small-gaps (piece: whole-game).

One run that covers the six small GDD gaps, with the test setting from the brief. Full-height walls are the
rule; nothing here checks wall height.
  1. Secret door: XP before and after the door is found (rules.json secret_found = 20). A second find, and a
     roll on a door already found, pay nothing.
  2. Chest roll: one chest at high favour (god_good +10) and one at neutral (0). The DDEVENT chest_roll line of
     each opening is shown (bias, mult, draws). Loot is still drawn once.
  3. Trap kill XP: NOT RUN here (not in the brief's test list).
  4. Help page, Keys tab: one picture (the Z and X lines).
  5. Key line at the top of the town screen: one picture (F, M, Z, X named).
  6. Creation page: one picture of the picked class button (Warrior).

Creation test setting (brief): name "Pip" (dd.type), alignment Neutral, STR raised to 12 (six presses of the
plus beside STR), class Warrior, then Begin. If a hero already exists, Begin is not pressed (no second hero is
made); the picked-button picture is still taken and the page is closed.
Only buttons are pressed (dd.click, by the words on the button) and text is typed with dd.type.
Escape is not pressed (it ends the play session); open_pause() and close() stand in for it.

Pictures: dd.shot via shot_ui (the whole window). Judge them by looking at them.
Rows go to Saved/Screenshots/T008/t008_sw_small_gaps_test_results.txt.

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw_small_gaps_test.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m


SECRET_DOOR = "door_e09"     # the floor's secret door (dungeon_layout.json, model door_secret)
SECRET_XP = 20               # rules.json events: secret_found = 20
GOOD_GOD = "god_good"
OTHER_GODS = ["god_neutral", "god_evil"]
HIGH_BIAS = 10
NEUTRAL_BIAS = 0


# ---------------------------------------------------------------- menu helpers (as the menu test)


def menu():
    for x in unreal.ObjectIterator(unreal.DDMenu):
        if x is not None and not x.get_name().startswith("Default__"):
            return x
    return None


def is_open():
    mn = menu()
    return bool(m.ret(m.call(mn, "is_open"))) if mn is not None else False


def cur_page():
    mn = menu()
    return str(m.ret(m.call(mn, "current_page"))) if mn is not None else ""


def page():
    return "open=%s page=%s" % (is_open(), cur_page())


def press(label, row, wait=0.8):
    """Click a button by its words; the dd.click log line is shown as evidence."""
    off = m._log_offset()
    before = page()
    m.click(label)
    yield wait
    lines = m._log_since(off, "dd.click")
    after = page()
    m.say(row, "PASS" if after != before else "INFO",
          "click \"%s\": before %s | after %s | log %s" % (label, before, after, " || ".join(lines)[:300] or "none"))


# ---------------------------------------------------------------- item 6: creation page


def creation_steps(begin):
    """Name, alignment Neutral, STR to 12, Warrior (picture of the picked button), then Begin if asked.
    Returns True when a game with a hero is running after the steps."""
    mn = menu()
    if not (is_open() and cur_page() == "creation"):
        m.call(mn, "open", "creation")
        yield 1.2
    ok = is_open() and cur_page() == "creation"
    m.say("K0 creation page", "PASS" if ok else "FAIL", page())
    if not ok:
        return False

    m.cmd("dd.type Pip")
    yield 0.6
    m.click("Neutral")
    yield 0.8
    for _ in range(6):  # STR from 6 (human start minimum) to 12 (Warrior requirement)
        m.click("+ beside:str")
        yield 0.4
    m.cmd("dd.form")
    yield 0.6
    yield from m.shot_ui("k5_str_12")

    m.click("Warrior")
    yield 0.8
    yield from m.shot_ui("k6_warrior_picked")

    if not begin:
        m.call(mn, "close")
        yield 0.8
        m.say("K7 Begin", "NOT RUN", "a hero already exists; Begin is not pressed. The picked-button picture is taken.")
        return False

    m.click("Begin")
    yield 4.0
    s = m.store()
    has = bool(m.ret(m.call(s, "has_game")))
    m.say("K7 Begin", "PASS" if has else "FAIL", "has_game=%s | %s" % (has, page()))
    return has


# ---------------------------------------------------------------- item 4: Help keys; item 5: key line


def help_steps():
    mn = menu()
    if not is_open():
        m.call(mn, "open_pause")
        yield 0.8
    yield from press("Help", "H1 Help tab")
    yield from press("Keys", "H2 Help Keys tab")
    yield 0.6
    yield from m.shot_ui("h3_help_keys")
    if is_open():
        m.call(mn, "close")
        yield 0.6
    m.say("H4 menu closed", "INFO", page())


def key_line_steps():
    yield 0.8
    yield from m.shot_ui("k_key_line_town")


# ---------------------------------------------------------------- store reads


def flag(s, fn, *args):
    """A bool UFUNCTION: (value, raw text). None if the call itself failed."""
    ok, raw = m.call(s, fn, *args)
    if not ok:
        return None, "call failed: %s" % (raw,)
    return m._flag(raw), "raw=%r" % (raw,)


def xp_of(s, cid):
    """(XP of the selected class, combined XP over all classes); (None, None) if it cannot be read."""
    try:
        c = m.ret(m.call(s, "get_character", cid))
        sel = str(c.get_editor_property("selected_class"))
        sel_xp, total = None, 0
        for cp in c.get_editor_property("classes"):
            xp = int(cp.get_editor_property("xp"))
            total += xp
            if str(cp.get_editor_property("class_id")) == sel:
                sel_xp = xp
        return sel_xp, total
    except Exception:  # noqa: BLE001
        return None, None


def hero_id(s):
    cid = m.HERO["id"]
    if not m._valid_id(cid):
        cid = m.ret(m.call(s, "get_active_character_id"))
    if m._valid_id(cid):
        m.HERO["id"] = cid
        return cid
    return None


# ---------------------------------------------------------------- item 1: secret door XP


def secret_door_steps(s, cid):
    found0, raw0 = flag(s, "is_secret_door_found", SECRET_DOOR)
    sel0, tot0 = xp_of(s, cid)
    m.say("D0 secret door before", "INFO", "%s found=%s (%s) | XP selected=%s total=%s"
          % (SECRET_DOOR, found0, raw0, sel0, tot0))
    yield 0.2
    if found0 is not False:
        m.say("D1 first find", "NOT RUN", "%s is already found in this save (or unreadable); the first-find award "
              "is not in this run" % SECRET_DOOR)
    else:
        mark, rawm = flag(s, "mark_secret_door_found", cid, SECRET_DOOR)
        sel1, tot1 = xp_of(s, cid)
        gain = None if sel1 is None or sel0 is None else sel1 - sel0
        m.say("D1 first find", "PASS" if (mark is True and gain == SECRET_XP) else "FAIL",
              "mark=%s (%s) | XP selected %s->%s gain=%s (expected %d) total %s->%s"
              % (mark, rawm, sel0, sel1, gain, SECRET_XP, tot0, tot1))
        yield 0.2
        sel2, tot2 = xp_of(s, cid)
        again, rawa = flag(s, "mark_secret_door_found", cid, SECRET_DOOR)
        m.say("D2 second find", "PASS" if (again is False and sel2 == sel1) else "FAIL",
              "mark again=%s (%s) | XP selected %s->%s (expected no change)" % (again, rawa, sel1, sel2))
        yield 0.2

    sel3, tot3 = xp_of(s, cid)
    rolled, rawr = flag(s, "roll_secret_door", cid, SECRET_DOOR)
    sel4, tot4 = xp_of(s, cid)
    m.say("D3 roll on a found door", "PASS" if (rolled is False and sel4 == sel3) else "FAIL",
          "roll=%s (%s) | XP selected %s->%s (expected no change)" % (rolled, rawr, sel3, sel4))
    yield 0.2
    found1, _ = flag(s, "is_secret_door_found", SECRET_DOOR)
    m.say("D4 secret door after", "INFO", "%s found=%s | XP selected=%s total=%s"
          % (SECRET_DOOR, found1, sel4, tot4))


# ---------------------------------------------------------------- item 2: chest rolls


def prompt_text(obj):
    ok, v = m.call(obj, "GetPromptText")
    return str(v) if ok and v is not None else ""


def set_bias(s, cid, bias):
    """Set the test bias: god_good = bias, the other gods 0. Returns the hero's loot_bias line for the report."""
    ok, raw = m.call(s, "debug_set_loot_bias", cid, GOOD_GOD, bias)
    for g in OTHER_GODS:
        m.call(s, "debug_set_loot_bias", cid, g, 0)
    ok2, nums = m.call(s, "debug_hero_numbers", cid)
    lines = [ln.strip() for ln in str(nums).splitlines() if "loot_bias" in ln] if ok2 else []
    return ok and ok2, " | ".join(lines) or "no loot_bias line"


def chest_steps(s, cid):
    p = m.pawn()
    if p is None:
        m.say("C0 chests", "NOT RUN", "no pawn in the dungeon; no chest is opened")
        return
    chests = sorted(m.find_all("DDChest"), key=lambda c: m.dist2(c.get_actor_location(), p.get_actor_location()))
    cands = [c for c in chests if "lock" not in prompt_text(c).lower()]
    m.say("C0 chests", "INFO", "%d chests in this level, %d not locked" % (len(chests), len(cands)))
    if not cands:
        m.say("C1 chest rolls", "NOT RUN", "no unlocked chest in the dungeon; no chest roll is taken")
        return

    plan = [("high favour", HIGH_BIAS, cands[0])]
    if len(cands) > 1:
        plan.append(("neutral", NEUTRAL_BIAS, cands[1]))
    else:
        m.say("C2 neutral roll", "NOT RUN", "only one unlocked chest; the neutral roll is not taken")

    for label, bias, chest in plan:
        ok_set, numbers = set_bias(s, cid, bias)
        yield 0.3
        m.say("C%s set %s" % (label.split()[0], label), "PASS" if ok_set else "FAIL",
              "debug_set_loot_bias god_good=%d | %s" % (bias, numbers))
        off = m._log_offset()
        yield from m.open_chest(chest)
        lines = m._log_since(off, "chest_roll")
        m.say("C%s roll %s" % (label.split()[0], label), "PASS" if lines else "FAIL",
              "bias %d | %s" % (bias, " || ".join(lines)[:400] or "no chest_roll line"))
        yield 0.5


# ---------------------------------------------------------------- the run


def town_to_dungeon():
    yield 1.0
    ok_down = yield from m.go_down()
    if not ok_down:
        yield 3.0
        m.say("G0 go_down retry", "INFO", "first walk did not read Dungeon; waiting 3 s, then one more walk")
        ok_down = yield from m.go_down()
    if not ok_down:
        listing = m._doorway_list()
        if "to=town" in listing and "to=dungeon" not in listing:
            m.say("G1 in dungeon", "PASS", "inferred from the level's doorways (place read empty): %s" % listing)
            return True
        m.say("G1 in dungeon", "FAIL", "go_down result False; doorways: %s" % listing)
        return False
    m.say("G1 in dungeon", "PASS", "place read Dungeon")
    return True


def main_steps():
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.5
        waited += 0.5
    yield 4.0
    had_game = bool(m.ret(m.call(s, "has_game")))
    m.say("S0 start state", "INFO", "has_game=%s | %s" % (had_game, page()))

    # item 6 (creation picture); the Begin step only when no hero exists yet
    hero_ok = yield from creation_steps(begin=not had_game)
    s = m.store()
    if not (hero_ok or had_game):
        m.say("S1 hero", "NOT RUN", "no hero after creation; the XP, chest and key line steps are not run")
        return
    yield 1.5
    cid = hero_id(s)
    if cid is None:
        m.say("S1 hero", "FAIL", "no active character id; XP and chest steps are not run")
        return
    m.say("S1 hero", "PASS", "hero id=%s" % cid)

    # item 4 (Help keys picture), item 5 (key line picture); the menu is closed for the key line
    yield from help_steps()
    if is_open():
        m.call(menu(), "close")
        yield 0.6
    yield from key_line_steps()

    # item 1 (secret door XP), in town: the store holds it for the whole game
    yield from secret_door_steps(s, cid)

    # item 3 is not in this script's test list
    m.say("T3 trap kill XP", "NOT RUN", "not in this run's test list (brief test requirement); static edit and build only")

    # item 2 (chest rolls), in the dungeon
    ok_down = yield from town_to_dungeon()
    if not ok_down:
        m.say("C0 chests", "NOT RUN", "the hero did not reach the dungeon; no chest is opened")
        return
    yield 3.0  # after a doorway, wait for the new level's things to appear (temp note t008-test-scripts)
    yield from chest_steps(s, cid)


m.run(main_steps, limit=600.0, level="/Game/Maps/TownLevel", results="t008_sw_small_gaps_test_results.txt")
