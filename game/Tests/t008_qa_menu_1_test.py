"""t008_qa_menu_1_test.py: QA brief T008-qa-menu-1 (done-list items 8 and 10, through the menus).

(a) Healing: hurt the hero, give gold, ask the healer, pay; HP full, gold down, day unchanged. Then once short of gold.
    The brief asks for "the healer's page ... its button". The healer has no menu page; the first step tries to press
    "Ask for healing" with dd.click and records what happens, then uses the player's own route (E at the healer).
(b) Backups: make a backup from the Save & Load page with its buttons, note day, gold and Hobb's score, change all
    three, restore from the page, read them again. Then the hero dies, the backup is restored, the hero is alive.
Menus are opened with open_pause() (stands in for Escape, which would end the editor play session).
Every button is pressed with dd.click "<label>"; each click's log line goes into the rows.
Rows: Saved/Screenshots/T008/t008_qa_menu_1_results.txt. Author: development-qa-tester (test script only).
"""
import os
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m

PRICE_LEVEL1 = 8
HURT = 3
WATCHER = "hobb"
REL_BEFORE = 33
REL_AFTER = 77


def menu():
    for x in unreal.ObjectIterator(unreal.DDMenu):
        if x is not None and not x.get_name().startswith("Default__"):
            return x
    return None


def page():
    mn = menu()
    if mn is None:
        return "no menu"
    ok_o, o = m.call(mn, "is_open")
    ok_p, p = m.call(mn, "current_page")
    return "open=%s page=%s" % (o, p)


def press(label, row, wait=0.8):
    """Press a menu button by its words; one row with the dd.click log line. Returns True if clicked."""
    off = m._log_offset()
    m.click(label)
    yield wait
    lines = m._log_since(off, "dd.click")
    clicked = any("clicked" in ln for ln in lines)
    m.say(row, "PASS" if clicked else "FAIL",
          "dd.click \"%s\": %s | %s" % (label, " || ".join(lines) or "no dd.click line", page()))
    return clicked


def hero():
    s = m.store()
    c = m.ret(m.call(s, "get_character", m.HERO["id"]))
    g = m.ret(m.call(s, "get_current_game"))
    if c is None:
        return {}
    rel = None
    for w in c.get_editor_property("watchers"):
        if str(w.get_editor_property("watcher_id")) == WATCHER:
            rel = w.get_editor_property("score")
    try:
        dead = c.get_editor_property("b_dead")
    except Exception:  # noqa: BLE001
        dead = c.get_editor_property("dead")
    return {"gold": c.get_editor_property("gold"), "hp": c.get_editor_property("hit_points"),
            "day": g.get_editor_property("day") if g is not None else None,
            "rel": rel, "dead": dead}


def wait_night(off, limit=60.0):
    waited = 0.0
    while waited < limit:
        yield 1.0
        waited += 1.0
        if m._log_since(off, "night closed"):
            return True
    return False


def close_if_open(row):
    mn = menu()
    if mn is not None and m.ret(m.call(mn, "is_open")):
        before = page()
        clicked = yield from press("Continue", row + " Continue")
        if not clicked and m.ret(m.call(mn, "is_open")):
            m.call(mn, "close")
            yield 0.5
            m.say(row + " close", "PASS", "stand-in menu.close() (no Continue button); was %s" % before)


def main_steps():
    yield from m.start_hero("warrior", "Tamsin")
    hid = str(m.HERO["id"])
    s = m.store()
    yield 1.0
    h0 = hero()
    m.say("0 start", "PASS" if h0.get("hp") else "FAIL", "start %s" % h0)

    # ---------------- (a) healing
    full = h0["hp"]
    m.call(s, "damage_character", hid, HURT)
    m.call(s, "add_gold", hid, 30)
    yield 1.0
    h1 = hero()
    m.say("A1 hurt and given gold", "PASS" if (h1["hp"] == full - HURT and h1["gold"] == h0["gold"] + 30) else "FAIL",
          "%s -> %s" % (h0, h1))
    # The brief's "healer's page": try the button by its words first.
    yield from press("Ask for healing", "A2 healer button by dd.click (no talk yet)")
    # Stand at the healer (teleport, no walking), so the prompt is on screen, then try dd.click again.
    tk = None
    for t in m.find_all("DDTalker") + m.find_all("DDTownFigure"):
        nid = str(m.ret(m.call(t, "get_npc_id")) or "")
        if "healer" in nid.lower() or "healer" in t.get_name().lower():
            tk = t
    if tk is not None:
        m.stand_at(tk, 200.0)
        yield 0.8
    yield from m.shot_ui("a_healer_prompt")
    yield from press("Ask for healing", "A3 healer button by dd.click (standing at the healer)")
    h2 = hero()
    if h2["hp"] == full:
        m.say("A3 note", "PASS", "dd.click healed: %s" % h2)
    # The player's own route: E at the healer on "Ask for healing".
    off = m._log_offset()
    yield from m.talk("healer", "Ask for healing")
    yield 2.0
    h3 = hero()
    paid = h1["gold"] - h3["gold"]
    m.say("A4 HP full", "PASS" if h3["hp"] == full else "FAIL", "hp %s -> %s (full %s)" % (h1["hp"], h3["hp"], full))
    m.say("A4 gold paid", "PASS" if paid == PRICE_LEVEL1 else "FAIL",
          "gold %s -> %s paid %s (wanted %d)" % (h1["gold"], h3["gold"], paid, PRICE_LEVEL1))
    m.say("A4 day unchanged", "PASS" if h3["day"] == h1["day"] else "FAIL", "day %s -> %s" % (h1["day"], h3["day"]))
    m.say("A4 healer log", "PASS" if any("result=healed" in ln for ln in m._log_since(off, "DDEVENT healer")) else "FAIL",
          " | ".join(m._log_since(off, "DDEVENT healer")) or "no line")
    yield from m.shot_ui("a_healed")
    # Short of gold: 3 gold left.
    m.call(s, "damage_character", hid, HURT)
    m.call(s, "add_gold", hid, 3 - h3["gold"])
    yield 1.0
    h4 = hero()
    off = m._log_offset()
    yield from m.talk("healer", "Ask for healing")
    yield 2.0
    h5 = hero()
    lines = m._log_since(off, "DDEVENT healer")
    m.say("A5 short of gold: nothing done", "PASS" if (h5["hp"] == h4["hp"] < full and h5["gold"] == h4["gold"] == 3) else "FAIL",
          "%s -> %s" % (h4, h5))
    m.say("A5 refusal", "PASS" if any("result=short" in ln for ln in lines) else "FAIL", " | ".join(lines) or "no line")
    yield from m.shot_ui("a_short_of_gold")
    m.call(s, "heal_character", hid, 999)
    yield 0.5

    # ---------------- (b) backups
    m.call(s, "debug_set_watcher_score", hid, WATCHER, REL_BEFORE)
    yield 0.5
    mn = menu()
    m.call(mn, "open_pause")
    yield 0.8
    yield from press("Save & Load", "B1 Save & Load tab")
    yield from m.shot_ui("b_save_page")
    off = m._log_offset()
    yield from press("Backup (glitches only)", "B2 Backup button")
    yield from m.shot_ui("b_backup_question")
    yield from press("Yes", "B2 Yes")
    blines = m._log_since(off, "backup:")
    g = m.ret(m.call(s, "get_current_game"))
    gid = g.get_editor_property("id") if g is not None else ""
    has = m.ret(m.call(s, "has_backup", gid))
    m.say("B2 backup made", "PASS" if has else "FAIL", "has_backup=%s | %s" % (has, " | ".join(blines) or "no backup: line"))
    yield from m.shot_ui("b_after_backup")
    hb = hero()
    m.say("B3 noted", "PASS" if hb.get("rel") == REL_BEFORE else "FAIL", "at backup: %s" % hb)
    yield from press("Resume", "B3 Resume")

    # Change all three.
    off = m._log_offset()
    m.call(s, "inn_rest", hid)
    yield 1.5
    night = yield from wait_night(off)
    m.say("B4 night closed", "PASS" if night else "FAIL", "night closed line seen=%s" % night)
    yield from close_if_open("B4")
    m.call(s, "add_gold", hid, 50)
    m.call(s, "debug_set_watcher_score", hid, WATCHER, REL_AFTER)
    yield 1.0
    hc = hero()
    changed = hc["day"] != hb["day"] and hc["gold"] != hb["gold"] and hc["rel"] != hb["rel"]
    m.say("B4 all three changed", "PASS" if changed else "FAIL", "%s -> %s" % (hb, hc))

    # Restore from the page.
    m.call(mn, "open_pause")
    yield 0.8
    yield from press("Save & Load", "B5 Save & Load tab")
    yield from m.shot_ui("b_save_page_with_restore")
    off = m._log_offset()
    yield from press("Restore backup", "B5 Restore button")
    yield from m.shot_ui("b_restore_question_1")
    yield from press("Yes", "B5 Yes 1")
    yield from m.shot_ui("b_restore_question_2")
    yield from press("Yes", "B5 Yes 2", wait=2.0)
    rlines = m._log_since(off, "restore backup")
    hr = hero()
    m.say("B6 restore log", "PASS" if rlines else "FAIL", " | ".join(rlines) or "no restore backup line")
    m.say("B6 day back", "PASS" if hr["day"] == hb["day"] else "FAIL", "day %s (backup %s, changed %s)" % (hr["day"], hb["day"], hc["day"]))
    m.say("B6 gold back", "PASS" if hr["gold"] == hb["gold"] else "FAIL", "gold %s (backup %s, changed %s)" % (hr["gold"], hb["gold"], hc["gold"]))
    m.say("B6 relationship back", "PASS" if hr["rel"] == hb["rel"] else "FAIL",
          "%s %s (backup %s, changed %s)" % (WATCHER, hr["rel"], hb["rel"], hc["rel"]))
    m.say("B6 menu after restore", "PASS", page())
    yield from m.shot_ui("b_after_restore")

    # ---------------- death, then restore
    m.call(s, "damage_character", hid, 9999)
    yield 3.0
    hd = hero()
    m.say("B7 hero dead", "PASS" if (hd["dead"] or hd["hp"] <= 0) else "FAIL", "%s | %s" % (hd, page()))
    yield from m.shot_ui("b_death_page")
    yield from press("Save & Load", "B8 Save & Load from the death page")
    yield from press("Restore backup", "B8 Restore backup from the death page")
    m.call(mn, "open_pause")
    yield 0.8
    m.say("B8 open_pause on the death page", "PASS", "after open_pause: %s" % page())
    # Stand-in (function, not a button): reach the Save & Load page, then press its buttons.
    m.call(mn, "close")
    yield 0.5
    m.call(mn, "open", "save")
    yield 0.8
    m.say("B9 stand-in open('save')", "PASS", page())
    yield from m.shot_ui("b_save_page_while_dead")
    off = m._log_offset()
    yield from press("Restore backup", "B9 Restore button (dead hero)")
    yield from press("Yes", "B9 Yes 1")
    yield from press("Yes", "B9 Yes 2", wait=2.5)
    rlines = m._log_since(off, "restore backup")
    ha = hero()
    m.say("B10 restore log", "PASS" if rlines else "FAIL", " | ".join(rlines) or "no restore backup line")
    m.say("B10 hero alive", "PASS" if (not ha["dead"] and ha["hp"] > 0) else "FAIL", "%s | %s" % (ha, page()))
    yield from m.shot_ui("b_alive_after_restore")
    yield from m.take_picture("b_alive_world")


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel", results="t008_qa_menu_1_results.txt")
