"""t008_qa_menu_3_test.py: QA brief T008-qa-menu-3 (piece: rest). The long way round after a death, by the menus' buttons.

(S) Start-up: what the game shows on a fresh start with saves on disk (store state, page), then how the player reaches
    a save from there: Back on the creation page, Esc (stand-in open_pause), Save & Load, Load autosave, Yes.
(N) Backup; the hero dies; death page: Switch, New character, make a hero, Begin; that hero is active and the menu is
    closed; Esc (stand-in open_pause); Save & Load, Restore backup, Yes (and Yes); the dead hero is alive with the
    backup's day and gold. The autosave files are read about 45 s after the death (analyst's ask).
(W) The same with Switch to a living hero in place of New character.
open_pause() stands in for Escape (Escape ends the editor play session). Every button is pressed with dd.click
"<label>"; each click's log line goes into the rows. SETUP steps (store calls) are labelled SETUP.
Rows: Saved/Screenshots/T008/t008_qa_menu_3_results.txt. Author: development-qa-tester (test script only).
"""
import json
import os
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m

NAME_A = "Qadead"
NAME_B = "Qaliving"
NAME_N = "Qanewhero"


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


def cur_page():
    mn = menu()
    return str(m.ret(m.call(mn, "current_page"))) if mn is not None else ""


def is_open():
    mn = menu()
    return bool(m.ret(m.call(mn, "is_open"))) if mn is not None else False


def press(label, row, wait=0.8):
    off = m._log_offset()
    m.click(label)
    yield wait
    lines = m._log_since(off, "dd.click")
    clicked = any("clicked" in ln for ln in lines)
    m.say(row, "PASS" if clicked else "FAIL",
          "dd.click \"%s\": %s | %s" % (label, " || ".join(lines) or "no dd.click line", page()))
    return clicked


def texts(row):
    off = m._log_offset()
    m.click("zzqqnomatch")
    yield 0.6
    lines = [ln for ln in m._log_since(off, "dd.click") if "diag" in ln]
    t = " || ".join(lines) or "no diag line"
    m.say(row, "INFO", "text read: %s" % t)
    return t


def form(row):
    off = m._log_offset()
    m.cmd("dd.form")
    yield 0.5
    lines = m._log_since(off, "DD form")
    m.say(row, "INFO", " | ".join(lines) or "no DD form line")
    return lines


def char(cid):
    s = m.store()
    c = m.ret(m.call(s, "get_character", cid))
    g = m.ret(m.call(s, "get_current_game"))
    if c is None:
        return {}
    try:
        dead = c.get_editor_property("b_dead")
    except Exception:  # noqa: BLE001
        dead = c.get_editor_property("dead")
    return {"id": str(c.get_editor_property("id")), "name": str(c.get_editor_property("name")),
            "gold": c.get_editor_property("gold"), "hp": c.get_editor_property("hit_points"), "dead": dead,
            "day": g.get_editor_property("day") if g is not None else None,
            "game": str(g.get_editor_property("id")) if g is not None else None}


def active():
    return str(m.ret(m.call(m.store(), "get_active_character_id")) or "")


def wait_night(off, limit=60.0):
    waited = 0.0
    while waited < limit:
        yield 1.0
        waited += 1.0
        if m._log_since(off, "night closed"):
            return True
    return False


def close_if_open(row):
    if is_open():
        before = page()
        clicked = yield from press("Continue", row + " Continue")
        if not clicked and is_open():
            m.call(menu(), "close")
            yield 0.5
            m.say(row + " close", "INFO", "stand-in menu.close() (no Continue button); was %s" % before)


def make_by_buttons(name, row, shot):
    s = m.store()
    off = m._log_offset()
    m.cmd("dd.type " + name)
    yield 0.6
    nl = m._log_since(off, "name box")
    m.say(row + " name typed", "PASS" if any(name in ln for ln in nl) else "FAIL", " | ".join(nl) or "no name box line")
    yield from press("Human", row + " Human")
    yield from press("Male", row + " Male")
    yield from press("Neutral", row + " Neutral")
    yield from press("Warrior", row + " Warrior")
    lines = yield from form(row + " form before points")
    for i in range(10):
        if any("STR line value 12" in ln or "STR line value 13" in ln or "STR line value 14" in ln for ln in lines):
            break
        yield from press("+", row + " STR + %d" % (i + 1), wait=0.4)
        lines = yield from form(row + " form after + %d" % (i + 1))
    ready = any("Begin button reads 'Begin'" in ln for ln in lines)
    m.say(row + " form ready", "PASS" if ready else "FAIL", " | ".join(lines))
    yield from m.shot_ui(shot)
    before = active()
    off = m._log_offset()
    yield from press("Begin", row + " Begin", wait=1.5)
    refused = m._log_since(off, "Begin:")
    cid = active()
    h = char(cid)
    m.say(row + " Begin log", "INFO", " | ".join(refused) or "no 'Begin:' error line")
    ok_active = cid != before and name in h.get("name", "")
    m.say(row + " new hero is the active one", "PASS" if ok_active else "FAIL", "active %s -> %s: %s" % (before, cid, h))
    m.say(row + " menu closed", "PASS" if not is_open() else "FAIL", page())
    return cid


def read_autosaves(gid, hid, row):
    folder = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "SaveGames", "DD", gid)
    try:
        names = sorted(os.listdir(folder))
    except Exception as e:  # noqa: BLE001
        m.say(row, "INFO", "cannot list %s: %s" % (folder, e))
        return
    m.say(row + " files", "INFO", "%s: %s" % (folder, names))
    for n in names:
        if not n.startswith("autosave"):
            continue
        path = os.path.join(folder, n)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:  # noqa: BLE001
            m.say(row + " " + n, "INFO", "unreadable: %s" % e)
            continue
        found = []

        def walk(o):
            if isinstance(o, dict):
                if str(o.get("id", o.get("Id", ""))) == hid:
                    found.append({k: v for k, v in o.items() if "dead" in k.lower() or k.lower() in ("hit_points", "hitpoints", "hp", "name")})
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
        walk(data)
        m.say(row + " " + n, "INFO", "mtime %s hero %s: %s" % (int(os.path.getmtime(path)), hid, found or "hero entry not found"))


def restore_by_buttons(row, hb, hid):
    s = m.store()
    mn = menu()
    m.call(mn, "open_pause")
    yield 0.8
    m.say(row + " stand-in open_pause() for Esc", "PASS" if is_open() else "FAIL", page())
    yield from m.shot_ui(row.split()[0].lower() + "_pause_menu")
    yield from press("Save & Load", row + " Save & Load")
    yield from m.shot_ui(row.split()[0].lower() + "_save_page")
    off = m._log_offset()
    yield from press("Restore backup", row + " Restore backup")
    yield from m.shot_ui(row.split()[0].lower() + "_restore_question_1")
    yield from press("Yes", row + " Yes 1")
    yield from m.shot_ui(row.split()[0].lower() + "_restore_question_2")
    yield from press("Yes", row + " Yes 2", wait=2.5)
    rl = m._log_since(off, "restore backup")
    m.say(row + " restore log", "PASS" if rl else "FAIL", " | ".join(rl) or "no restore backup line")
    ha = char(hid)
    m.say(row + " dead hero alive", "PASS" if (ha and not ha["dead"] and ha["hp"] > 0) else "FAIL", "%s" % ha)
    m.say(row + " backup's day", "PASS" if ha.get("day") == hb["day"] else "FAIL", "day %s (backup %s)" % (ha.get("day"), hb["day"]))
    m.say(row + " backup's gold", "PASS" if ha.get("gold") == hb["gold"] else "FAIL", "gold %s (backup %s)" % (ha.get("gold"), hb["gold"]))
    m.say(row + " who is active, menu", "INFO", "active %s (restored hero %s) | %s" % (active(), hid, page()))
    yield from m.shot_ui(row.split()[0].lower() + "_after_restore")
    if is_open():
        yield from press("Resume", row + " Resume")
        if is_open():
            m.call(mn, "close")
            yield 0.5
    yield from m.take_picture(row.split()[0].lower() + "_world_after_restore")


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
    mn = menu()
    games = m.ret(m.call(s, "list_games")) or []
    m.say("S0 fresh start", "INFO", "has_game=%s games on disk=%d | %s" % (m.ret(m.call(s, "has_game")), len(games), page()))
    yield from m.shot_ui("s0_start")
    # ---------------- (S) from the start page to a save
    if is_open() and cur_page() == "creation":
        yield from press("Back", "S1 Back on the creation page")
        m.say("S1 after Back", "INFO", "has_game=%s | %s" % (m.ret(m.call(s, "has_game")), page()))
        yield from m.shot_ui("s1_after_back")
    m.call(mn, "open_pause")
    yield 0.8
    m.say("S2 stand-in open_pause() for Esc", "PASS" if is_open() else "FAIL", page())
    yield from m.shot_ui("s2_pause")
    clicked = yield from press("Save & Load", "S3 Save & Load")
    if clicked:
        yield from texts("S3 Save & Load texts")
        yield from m.shot_ui("s3_save_page")
        if (yield from press("Load autosave", "S4 Load autosave (first listed game)")):
            yield from m.shot_ui("s4_load_question")
            yield from press("Yes", "S4 Yes", wait=2.5)
            g = m.ret(m.call(s, "get_current_game"))
            m.say("S5 a saved game is loaded", "PASS" if m.ret(m.call(s, "has_game")) else "FAIL",
                  "has_game=%s game=%s active=%s | %s" % (m.ret(m.call(s, "has_game")),
                                                         g.get_editor_property("id") if g is not None else None, active(), page()))
            yield from m.shot_ui("s5_after_load")
    if is_open():
        m.call(mn, "close")
        yield 0.5

    # ---------------- SETUP: hero A and a living hero B, then a backup by the buttons
    yield from m.start_hero("warrior", NAME_A)
    hid = str(m.HERO["id"])
    if is_open():
        m.call(mn, "close")
        yield 0.5
    st = unreal.DDStats()
    for k, v in (("str", 12), ("dex", 9), ("con", 10), ("int", 9), ("wis", 9), ("cha", 9)):
        st.set_editor_property(k, v)
    ok_b, raw_b = m.call(s, "new_character", NAME_B, "f", m._look(), unreal.DDAlign.NEUTRAL, "warrior", st, "human")
    bid = str(m._unpack(raw_b)) if ok_b else ""
    if active() != hid:
        m.call(s, "switch_character", hid)
        m.apply_active()
    yield 1.0
    m.say("0 SETUP heroes", "PASS" if (char(hid) and char(bid)) else "FAIL", "A %s | B %s raw=%r | active %s" % (char(hid), char(bid), raw_b, active()))
    m.call(mn, "open_pause")
    yield 0.8
    yield from press("Save & Load", "1 Save & Load")
    off = m._log_offset()
    yield from press("Backup (glitches only)", "1 Backup")
    yield from press("Yes", "1 Yes")
    g = m.ret(m.call(s, "get_current_game"))
    gid = str(g.get_editor_property("id")) if g is not None else ""
    has = m.ret(m.call(s, "has_backup", gid))
    m.say("1 backup made", "PASS" if has else "FAIL", "has_backup=%s | %s" % (has, " | ".join(m._log_since(off, "backup:")) or "no backup: line"))
    hb = char(hid)
    m.say("1 noted at backup", "INFO", "%s" % hb)
    yield from press("Resume", "1 Resume")
    if is_open():
        m.call(mn, "close")
        yield 0.5
    # SETUP: change day and gold.
    off = m._log_offset()
    m.call(s, "inn_rest", hid)
    yield 1.5
    night = yield from wait_night(off)
    yield from close_if_open("2")
    m.call(s, "add_gold", hid, 50)
    yield 1.0
    hc = char(hid)
    m.say("2 SETUP day and gold changed", "PASS" if (hc["day"] != hb["day"] and hc["gold"] != hb["gold"]) else "FAIL",
          "night=%s %s -> %s" % (night, hb, hc))

    # ---------------- (N) death, New character
    m.call(s, "damage_character", hid, 9999)
    yield 3.0
    hd = char(hid)
    m.say("N1 SETUP hero dies; death page", "PASS" if (hd["dead"] and cur_page() == "death") else "FAIL", "%s | %s" % (hd, page()))
    yield from texts("N1 death page texts")
    yield from m.shot_ui("n1_death_page")
    yield 42.0
    read_autosaves(gid, hid, "N1 autosave ~45 s after death")
    m.say("N1 still on the death page after 45 s", "PASS" if cur_page() == "death" else "FAIL", page())
    yield from press("Switch", "N2 Switch")
    yield from texts("N2 Switch list texts")
    yield from m.shot_ui("n2_switch_list")
    yield from press("New character", "N3 New character")
    m.say("N3 creation page", "PASS" if (is_open() and cur_page() == "creation") else "FAIL", page())
    yield from m.shot_ui("n3_creation_from_death")
    nid = yield from make_by_buttons(NAME_N, "N4", "n4_creation_filled")
    yield from m.take_picture("n4_new_hero_world")
    yield from restore_by_buttons("N5", hb, hid)
    m.say("N6 the hero made after the backup", "INFO", "after restore: %s (a restore brings back the whole world)" % (char(nid) or "not in the game"))

    # ---------------- (W) death, Switch to a living hero
    if active() != hid:
        m.call(s, "switch_character", hid)
        m.apply_active()
        yield 1.0
        m.say("W0 SETUP active set back to A", "INFO", "active %s" % active())
    m.call(s, "damage_character", hid, 9999)
    yield 3.0
    m.say("W1 SETUP hero dies; death page", "PASS" if (char(hid).get("dead") and cur_page() == "death") else "FAIL", "%s | %s" % (char(hid), page()))
    yield from m.shot_ui("w1_death_page")
    yield from press("Switch", "W2 Switch")
    yield from m.shot_ui("w2_switch_list")
    yield from press(NAME_B, "W3 living hero's button", wait=1.5)
    m.say("W3 living hero is the active one", "PASS" if (bid and active() == bid) else "FAIL", "active %s (B %s)" % (active(), bid))
    m.say("W3 menu closed", "PASS" if not is_open() else "FAIL", page())
    yield from m.take_picture("w3_switched_world")
    yield from restore_by_buttons("W4", hb, hid)


m.run(main_steps, limit=420.0, level="/Game/Maps/TownLevel", results="t008_qa_menu_3_results.txt")
