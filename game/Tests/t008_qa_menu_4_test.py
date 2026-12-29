"""t008_qa_menu_4_test.py: QA brief T008-qa-menu-4 (piece: rest). One launch, by the menus' own buttons.

(e) Save & Load at the very start, no game loaded: Backup, debugSAVE, debugLOAD, New Character pressed once each.
(T) A Dwarf Neutral Thief made through the creation page: before DEX 12 the class is refused and the page says why;
    after DEX 12 Begin makes the hero (Begin with no game makes the game first, sw-first-start).
(M) An Elf Neutral Mage made the same way (INT 12), from Save & Load > New Character.
(b) debugSAVE, change the day and gold, Load debug save: hero, day and gold come back.
(c) The inn page (town) and the rest page (dungeon): pick the class that earns XP; "[now]" moves to it.
(d) The Character page after a level: level, HP and the skill point.
(G) A gift of gold that counts: the crawlers' real stage (no DebugSetTalkScore), its bar, gold given through the
    talk menu's pick list, the score goes up.
Every "+" on the creation page has the same label, so dd.click "+" always hits STR's. DEX's and INT's "+" are
pressed at screen coordinates: STR "+"'s centre (from dd.click's rect line) shifted down by the distance between the
STR and DEX/INT headings; the OS cursor is put there (SetCursorPos) and dd.key LeftMouseButton clicks through Slate.
Stand-ins: open_pause() for Escape, mn.open("inn"/"rest") for walking to a bed.
Rows: Saved/Screenshots/T008/t008_qa_menu_4_results.txt. Author: development-qa-tester (test script only).
"""
import os
import re
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m

NAME_T = "Qathief"
NAME_M = "Qamage"
CRAWLER = "mon_1"
BARS = {"hostile": 5, "threatening": 15, "neutral": 30, "friendly": 45, "allied": 60}   # talk_rules.json line 69
STAGES = ["hostile", "threatening", "neutral", "friendly", "allied"]
ST = {"thief": None, "mage": None}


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
    keep = [ln for ln in lines if "clicked" in ln or "no button" in ln]
    m.say(row, "PASS" if clicked else "FAIL",
          "dd.click \"%s\": %s | %s" % (label, " || ".join(keep) or "no dd.click line", page()))
    return clicked


def centre_of(label):
    """dd.click a label and return the centre (x, y) from its rect line, or None."""
    off = m._log_offset()
    m.click(label)
    yield 0.5
    for ln in m._log_since(off, "dd.click"):
        r = re.search(r"centre (-?\d+),(-?\d+)", ln)
        if r:
            return (int(r.group(1)), int(r.group(2)))
    return None


def texts(row):
    off = m._log_offset()
    m.click("zzqqnomatch")
    yield 0.6
    # Full lines (m._log_since cuts each line at 160 characters; run 1 failed rows on that cut).
    lines = []
    try:
        with open(m._editor_log_path(), "rb") as f:
            f.seek(off)
            raw = f.read().decode("utf-8", "replace")
        lines = [ln.strip() for ln in raw.splitlines() if "dd.click" in ln and ("diag" in ln or "texts" in ln)]
    except Exception as e:
        lines = ["log read error %r" % (e,)]
    t = " || ".join(lines) or "no diag line"
    m.say(row, "INFO", "text read: %s" % t[:1500])
    return t


def clear_question(row):
    """A question box left open blocks every later press (run 1). AnswerQuestion(false) closes it and does
    nothing when no question is open (stand-in, said in the report). Run 2: a click on "No" with no question
    open matched the editor's own "Diagnostics" button (substring), whose popup ate the next presses."""
    m.call(menu(), "answer_question", False)
    yield 0.4
    m.say(row + " clear question", "INFO", "answer_question(False) stand-in | %s" % page())


def form(row):
    off = m._log_offset()
    m.cmd("dd.form")
    yield 0.5
    lines = m._log_since(off, "DD form")
    m.say(row, "INFO", " | ".join(lines) or "no DD form line")
    return lines


def stat_of(lines, short):
    for ln in lines:
        r = re.search(r"%s line value (\d+)" % short, ln)
        if r:
            return int(r.group(1))
    return None


def char(cid):
    s = m.store()
    c = m.ret(m.call(s, "get_character", cid))
    g = m.ret(m.call(s, "get_current_game"))
    if c is None:
        return {}
    cls = {}
    for p in c.get_editor_property("classes"):
        cls[str(p.get_editor_property("class_id"))] = (p.get_editor_property("level"), p.get_editor_property("xp"))
    st = c.get_editor_property("stats")
    return {"id": str(c.get_editor_property("id")), "name": str(c.get_editor_property("name")),
            "race": str(c.get_editor_property("race")), "gold": c.get_editor_property("gold"),
            "hp": c.get_editor_property("hit_points"), "mana": c.get_editor_property("mana"),
            "sp": c.get_editor_property("skill_points"), "sel": str(c.get_editor_property("selected_class")),
            "classes": cls, "day": g.get_editor_property("day") if g is not None else None,
            "game": str(g.get_editor_property("id")) if g is not None else None,
            "gname": str(g.get_editor_property("name")) if g is not None else None,
            "str": st.get_editor_property("str"), "dex": st.get_editor_property("dex"),
            "int": st.get_editor_property("int")}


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


def coord_click(x, y, row):
    """Put the OS cursor at x,y and click through Slate (dd.key LeftMouseButton). Fallback: OS mouse_event."""
    import ctypes
    u = ctypes.windll.user32
    u.SetCursorPos(int(x), int(y))
    yield 0.4
    off = m._log_offset()
    m.cmd("dd.key LeftMouseButton 0.1")
    yield 0.6
    kl = m._log_since(off, "dd.key")
    m.say(row, "INFO", "cursor set to %d,%d; %s" % (x, y, " | ".join(kl) or "no dd.key line"))


def coord_click_os(x, y, row):
    import ctypes
    u = ctypes.windll.user32
    u.SetCursorPos(int(x), int(y))
    yield 0.3
    u.mouse_event(0x0002, 0, 0, 0, 0)
    yield 0.1
    u.mouse_event(0x0004, 0, 0, 0, 0)
    yield 0.6
    m.say(row, "INFO", "OS mouse_event click at %d,%d" % (x, y))


def raise_by_coord(short, target, row):
    """Raise stat <short> to target with its own "+" button, found by coordinates. Returns the last form lines."""
    plus = yield from centre_of("+")             # this presses STR's "+" once (harmless: points are spent on STR)
    s_c = yield from centre_of("STR")
    t_c = yield from centre_of(short)
    lines = yield from form(row + " form after locating")
    if plus is None or s_c is None or t_c is None:
        m.say(row + " locate", "FAIL", "centres: + %s STR %s %s %s" % (plus, s_c, short, t_c))
        return lines
    x, y = plus[0], plus[1] + (t_c[1] - s_c[1])
    m.say(row + " locate", "INFO", "STR + centre %s; STR heading %s; %s heading %s; %s + at %d,%d" % (plus, s_c, short, t_c, short, x, y))
    use_os = False
    for i in range(10):
        v = stat_of(lines, short)
        if v is not None and v >= target:
            break
        if use_os:
            yield from coord_click_os(x, y, row + " %s + %d (OS click)" % (short, i + 1))
        else:
            yield from coord_click(x, y, row + " %s + %d" % (short, i + 1))
        new = yield from form(row + " form after %s + %d" % (short, i + 1))
        nv = stat_of(new, short)
        if nv is not None and v is not None and nv == v and not use_os:
            use_os = True
            m.say(row + " fallback", "INFO", "Slate click did not raise %s (%s); trying OS mouse_event" % (short, v))
        lines = new
    v = stat_of(lines, short)
    m.say(row + " %s raised to %d by its own +" % (short, target), "PASS" if (v is not None and v >= target) else "FAIL",
          "%s now %s" % (short, v))
    return lines


def make_hero(name, race, cls, short, row, also_str=0):
    """On the open creation page: name, race, Male, Neutral, class; read the refusal; raise the stat; Begin."""
    s = m.store()
    off = m._log_offset()
    m.cmd("dd.type " + name)
    yield 0.6
    m.say(row + " name typed", "PASS" if any(name in ln for ln in m._log_since(off, "name box")) else "FAIL",
          " | ".join(m._log_since(off, "name box")) or "no name box line")
    yield from press(race, row + " " + race)
    yield from press("Male", row + " Male")
    yield from press("Neutral", row + " Neutral")
    yield from press(cls, row + " " + cls)
    lines = yield from form(row + " form before the stat")
    t = yield from texts(row + " page texts before the stat")
    begin_no = any("Begin button reads 'You cannot begin yet" in ln for ln in lines)
    why = ("Needs: %s 12" % short) in t and "Not open to this character yet" in t
    m.say(row + " class refused before %s 12" % short, "PASS" if begin_no else "FAIL", " | ".join(lines))
    m.say(row + " page says why", "PASS" if why else "FAIL",
          "want 'Needs: %s 12  Not open to this character yet.' on the page; found=%s" % (short, why))
    yield from m.shot_ui("%s_creation_refused" % row.lower().replace(" ", "_"))
    for i in range(also_str):
        yield from press("+", row + " STR + %d" % (i + 1), wait=0.4)
    lines = yield from raise_by_coord(short, 12, row)
    lines = yield from form(row + " form after the stat")
    ready = any("Begin button reads 'Begin'" in ln for ln in lines)
    m.say(row + " Begin reads Begin", "PASS" if ready else "FAIL", " | ".join(lines))
    t2 = yield from texts(row + " page texts after the stat")
    m.say(row + " refusal words gone", "PASS" if "Not open to this character yet" not in t2 else "INFO",
          "class line no longer says 'Not open' for any shown class: %s" % ("Not open to this character yet" not in t2))
    yield from m.shot_ui("%s_creation_ready" % row.lower().replace(" ", "_"))
    before = str(m.ret(m.call(s, "get_active_character_id")) or "")
    gb = m.ret(m.call(s, "has_game"))
    yield from press("Begin", row + " Begin", wait=2.0)
    cid = str(m.ret(m.call(s, "get_active_character_id")) or "")
    h = char(cid)
    ok = (cid != before and h.get("name") == name and h.get("race", "").lower() == race.lower()
          and cls.lower() in h.get("classes", {}) and not is_open())
    m.say(row + " Begin made the hero", "PASS" if ok else "FAIL",
          "had game %s; active %s -> %s: %s | %s" % (gb, before, cid, h, page()))
    yield 1.0
    yield from m.shot_ui("%s_hero_in_town" % row.lower().replace(" ", "_"))
    return cid


def safe(fn, label):
    try:
        yield from fn()
    except Exception as e:
        m.say(label + " SCRIPT ERROR", "FAIL", "%r" % (e,))
        if is_open():
            m.call(menu(), "close")
        yield 0.5


def open_save_load(row):
    mn = menu()
    if is_open():
        m.call(mn, "close")
        yield 0.4
    m.call(mn, "open_pause")
    yield 0.8
    yield from press("Save & Load", row + " Save & Load tab")


# ------------------------------------------------------------------ sections

def sec_e():
    s = m.store()
    m.say("E0 start", "INFO", "has_game=%s active='%s' | %s" % (m.ret(m.call(s, "has_game")),
          m.ret(m.call(s, "get_active_character_id")), page()))
    if cur_page() != "save":
        yield from open_save_load("E0 (not on save page at start)")
    t = yield from texts("E0 Save & Load texts, no game")
    for w in ("Backup", "debugSAVE", "debugLOAD", "New Character"):
        m.say("E0 shown: %s" % w, "PASS" if w in t else "FAIL", "on the page=%s" % (w in t))
    m.say("E0 restore shown", "INFO", "Restore backup shown=%s; 'No backup yet.' shown=%s" % ("Restore backup" in t, "No backup yet" in t))
    yield from m.shot_ui("e0_save_load_no_game")
    # Backup
    off = m._log_offset()
    yield from press("Backup glitches", "E1 Backup (glitches only)")
    tq = yield from texts("E1 after Backup")
    yield from m.shot_ui("e1_backup_question")
    m.say("E1 question text in diag", "INFO", "'Make a backup' in texts=%s; 'Yes' in texts=%s" % ("Make a backup" in tq, "Yes" in tq))
    yield from press("Yes", "E1 Yes (the question's own button)", wait=1.0)
    bl = m._log_since(off, "backup")
    ta = yield from texts("E1 page after the answer")
    yield from m.shot_ui("e1_backup_after")
    yield from clear_question("E1")
    # T008 mend 2: the exact sentence must be on the page after Yes and must not have been on it before the press.
    said = m.new_on_page("No Game is loaded; nothing to back up.", tq, ta)
    m.say("E1 Backup with no game shows its exact sentence, new since the press", "PASS" if said else "FAIL",
          "log: %s | exact new sentence on the page=%s" % (" || ".join(bl[-3:]) or "no backup line", said))
    # debugSAVE
    off = m._log_offset()
    tb = yield from texts("E2 before debugSAVE")
    yield from press("debugSAVE", "E2 debugSAVE", wait=1.0)
    t2 = yield from texts("E2 after debugSAVE")
    yield from m.shot_ui("e2_debugsave_no_game")
    yield from clear_question("E2")
    dl = m._log_since(off, "debugSAVE")
    # T008 mend 2: the sentence is a test target, not game text. The game's debugSAVE writes a log line and shows
    # nothing on screen, so this row is expected to FAIL truthfully until the game shows such a sentence.
    said = m.new_on_page("debugSAVE failed: no game is loaded.", tb, t2)
    m.say("E2 debugSAVE with no game shows an exact new sentence on screen (test target; game shows none)", "PASS" if said else "FAIL",
          "log: %s | exact new sentence on the page=%s" % (" || ".join(dl[-3:]) or "no debugSAVE line", said))
    # debugLOAD
    off = m._log_offset()
    p0 = page()
    yield from press("debugLOAD", "E3 debugLOAD", wait=1.0)
    t3 = yield from texts("E3 after debugLOAD")
    yield from m.shot_ui("e3_debugload_no_game")
    ll = m._log_since(off, "debug")
    changed = (t3 != t)
    m.say("E3 debugLOAD with no game", "INFO", "page %s -> %s; texts changed=%s; log: %s" % (p0, page(), changed, " || ".join(ll[-3:])))
    yield from clear_question("E3")
    if not is_open() or cur_page() != "save":
        yield from open_save_load("E3 back")
    # New Character
    yield from press("New Character", "E4 New Character", wait=1.0)
    if cur_page() != "creation":
        yield from clear_question("E4")
        yield from press("New Character", "E4 New Character (again)", wait=1.0)
    m.say("E4 creation page opens", "PASS" if (cur_page() == "creation" and is_open()) else "FAIL", page())
    yield from m.shot_ui("e4_creation_page")


def sec_thief():
    if cur_page() != "creation":
        m.say("T0 creation page", "FAIL", "not on the creation page: %s" % page())
        return
    cid = yield from make_hero(NAME_T, "Dwarf", "Thief", "DEX", "T", also_str=5)
    ST["thief"] = cid
    m.HERO["id"], m.HERO["name"] = cid, NAME_T


def sec_mage():
    yield from open_save_load("M0")
    yield from press("New Character", "M0 New Character", wait=1.0)
    m.say("M0 creation page opens", "PASS" if cur_page() == "creation" else "FAIL", page())
    if cur_page() != "creation":
        return
    cid = yield from make_hero(NAME_M, "Elf", "Mage", "INT", "M")
    ST["mage"] = cid
    m.HERO["id"], m.HERO["name"] = cid, NAME_M


def sec_b():
    s = m.store()
    mn = menu()
    cid = str(m.ret(m.call(s, "get_active_character_id")) or "")
    m.HERO["id"] = cid
    yield from open_save_load("B1")
    off = m._log_offset()
    yield from press("debugSAVE", "B1 debugSAVE", wait=1.0)
    if not m._log_since(off, "written"):
        yield from press("Yes", "B1 Yes (replace question)", wait=1.0)
    wl = m._log_since(off, "debugSAVE of game")
    m.say("B1 debug save written", "PASS" if any("written" in ln for ln in wl) else "FAIL", " | ".join(wl) or "no debugSAVE line")
    hb = char(cid)
    m.say("B1 noted", "INFO", "at save: %s" % hb)
    yield from m.shot_ui("b1_after_debugsave")
    yield from press("Resume", "B1 Resume")
    if is_open():
        m.call(mn, "close")
        yield 0.4
    off = m._log_offset()
    m.call(s, "inn_rest", cid)
    yield 1.5
    night = yield from wait_night(off)
    yield from close_if_open("B2")
    m.call(s, "add_gold", cid, 50)
    yield 1.0
    hc = char(cid)
    m.say("B2 SETUP day and gold changed", "PASS" if (hc["day"] != hb["day"] and hc["gold"] != hb["gold"]) else "FAIL",
          "night=%s %s -> %s" % (night, hb, hc))
    yield from open_save_load("B3")
    t = yield from texts("B3 Save & Load texts before load")
    yield from m.shot_ui("b3_save_page_before_load")
    first = re.search(r"([^|']+?), day \d+", t)
    m.say("B3 first game panel is this game", "PASS" if (first and hb.get("gname") and hb["gname"] in first.group(0)) else "INFO",
          "first panel '%s'; this game '%s'" % (first.group(0) if first else None, hb.get("gname")))
    off = m._log_offset()
    yield from press("Load debug save", "B3 Load debug save")
    yield from m.shot_ui("b3_load_question")
    yield from press("Yes", "B3 Yes", wait=2.5)
    active = str(m.ret(m.call(s, "get_active_character_id")) or "")
    hl = char(active)
    m.say("B4 same hero", "PASS" if (active == hb["id"] and hl.get("name") == hb["name"]) else "FAIL",
          "active %s name %s (saved %s %s)" % (active, hl.get("name"), hb["id"], hb["name"]))
    m.say("B4 same day", "PASS" if hl.get("day") == hb["day"] else "FAIL", "day %s (saved %s, changed %s)" % (hl.get("day"), hb["day"], hc["day"]))
    m.say("B4 same gold", "PASS" if hl.get("gold") == hb["gold"] else "FAIL", "gold %s (saved %s, changed %s)" % (hl.get("gold"), hb["gold"], hc["gold"]))
    m.say("B4 menu after load", "INFO", page())
    yield from m.shot_ui("b4_after_load")
    if is_open():
        yield from press("Resume", "B4 Resume")
        if is_open():
            m.call(mn, "close")
            yield 0.5


def now_mark(t):
    r = re.search(r"\[now\] XP to (\w+)", t)
    return r.group(1) if r else None


def sec_c_town():
    s = m.store()
    mn = menu()
    yield from open_save_load("C0")
    yield from m.shot_ui("c0_save_load_switch_list")
    yield from press(NAME_T + " level", "C0 switch to %s" % NAME_T, wait=1.5)
    active = str(m.ret(m.call(s, "get_active_character_id")) or "")
    m.say("C0 Thief active", "PASS" if active == ST["thief"] else "FAIL", "active %s (thief %s) | %s" % (active, ST["thief"], page()))
    m.HERO["id"], m.HERO["name"] = active, NAME_T
    if is_open():
        m.call(mn, "close")
        yield 0.4
    m.call(mn, "open_pause")
    yield 0.8
    yield from press("Take Warrior", "C1 Take Warrior (Character page)")
    h1 = char(active)
    m.say("C1 two classes", "PASS" if len(h1.get("classes", {})) == 2 else "FAIL", "%s" % h1)
    yield from m.shot_ui("c1_character_two_classes")
    m.call(mn, "close")
    yield 0.4
    m.call(s, "heal_character", active, 999)
    m.call(mn, "open", "inn")
    yield 0.8
    m.say("C2 stand-in open('inn')", "PASS" if cur_page() == "inn" else "FAIL", page())
    t0 = yield from texts("C2 inn page texts")
    yield from m.shot_ui("c2_inn_page")
    n0 = now_mark(t0)
    other = "Warrior" if n0 != "Warrior" else "Thief"
    yield from press("XP to %s" % other, "C3 inn: XP to %s" % other)
    t1 = yield from texts("C3 inn page texts after pick")
    n1 = now_mark(t1)
    h2 = char(active)
    m.say("C3 inn: [now] moved", "PASS" if (n1 == other and n0 != n1) else "FAIL", "[now] %s -> %s; store selected %s" % (n0, n1, h2.get("sel")))
    yield from m.shot_ui("c3_inn_after_pick")
    yield from press("XP to Thief", "C3 inn: XP to Thief (back)")
    t2 = yield from texts("C3 inn page texts after pick back")
    m.say("C3 inn: [now] back on Thief", "PASS" if now_mark(t2) == "Thief" else "FAIL",
          "[now] %s; store selected %s" % (now_mark(t2), char(active).get("sel")))
    yield from press("No", "C3 inn No")  # the inn's own "No" is shown; shortest match beats "Diagnostics"
    if is_open():
        m.call(mn, "close")
        yield 0.4


def sec_d():
    s = m.store()
    mn = menu()
    cid = m.HERO["id"]
    m.call(mn, "open_pause")
    yield 0.8
    pre = char(cid)
    d0 = yield from texts("D1 Character page texts before the level")
    yield from m.shot_ui("d1_character_before_level")
    yield from press("DEV: max XP to earning class", "D1 DEV XP button")
    post = char(cid)
    m.say("D1 XP to the earning class", "INFO", "%s -> %s" % (pre.get("classes"), post.get("classes")))
    m.call(mn, "close")
    yield 0.4
    m.call(s, "heal_character", cid, 999)
    m.call(mn, "open", "inn")
    yield 0.8
    off = m._log_offset()
    yield from press("Yes", "D2 inn Yes", wait=1.5)
    night = yield from wait_night(off)
    m.say("D2 night closed", "PASS" if night else "FAIL", "night closed seen=%s | %s" % (night, page()))
    yield from m.shot_ui("d2_inn_morning")
    yield from close_if_open("D2")
    if is_open():
        m.call(mn, "close")
        yield 0.4
    m.call(s, "heal_character", cid, 999)
    yield 0.5
    hd = char(cid)
    sel = hd.get("sel")
    lv, xp = hd["classes"].get(sel, (0, 0))
    m.say("D3 level gained", "PASS" if lv >= 2 and hd.get("sp", 0) >= 1 else "FAIL", "%s (before %s)" % (hd, pre))
    m.call(mn, "open_pause")
    yield 0.8
    d1 = yield from texts("D4 Character page texts after the level")
    yield from m.shot_ui("d4_character_after_level")
    need = m.ret(m.call(s, "xp_for_next_level", cid))
    allxp = sum(v[1] for v in hd["classes"].values())
    want = {"level": "Level %d" % lv,
            "xp line": ("XP %d / %d for next level this class" % (xp, need)) if (need is not None and need >= 0) else ("XP %d, top level this class" % xp),
            "xp all": "XP all classes %d" % allxp,
            "skill points": "Skill points: %d" % hd["sp"],
            "hp": "HP %d / %d" % (hd["hp"], hd["hp"])}
    for c, (cl, cx) in hd["classes"].items():
        want["%s line" % c] = "%s, level %d, %d XP" % (c[:1].upper() + c[1:], cl, cx)
    for k in sorted(want):
        m.say("D5 %s" % k, "PASS" if want[k] in d1 else "FAIL", "want '%s' on the page" % want[k])
    m.say("D5 page changed after the level", "PASS" if d1 != d0 else "FAIL", "texts differ=%s" % (d1 != d0))
    m.call(mn, "close")
    yield 0.4


def sec_c_dungeon():
    s = m.store()
    mn = menu()
    cid = m.HERO["id"]
    ok = yield from m.go_down()
    yield 1.0
    m.say("C5 in the dungeon", "PASS" if ok else "FAIL", "%s" % m._hero_now())
    if not ok:
        return
    m.call(s, "heal_character", cid, 999)
    m.call(mn, "open", "rest")
    yield 0.8
    m.say("C5 stand-in open('rest')", "PASS" if cur_page() == "rest" else "FAIL", page())
    t0 = yield from texts("C5 rest page texts")
    yield from m.shot_ui("c5_rest_page")
    n0 = now_mark(t0)
    other = "Warrior" if n0 != "Warrior" else "Thief"
    yield from press("XP to %s" % other, "C6 rest: XP to %s" % other)
    t1 = yield from texts("C6 rest page texts after pick")
    n1 = now_mark(t1)
    m.say("C6 rest: [now] moved", "PASS" if (n1 == other and n0 != n1) else "FAIL",
          "[now] %s -> %s; store selected %s" % (n0, n1, char(cid).get("sel")))
    yield from m.shot_ui("c6_rest_after_pick")
    yield from press("No", "C6 rest No")
    if is_open():
        m.call(mn, "close")
        yield 0.4


def prompt(tk):
    ok, v = m.call(tk, "get_prompt_text")
    return str(v) if ok and v is not None else ""


def cycle_to(tk, text, tries=12):
    for _ in range(tries):
        if text.lower() in prompt(tk).lower():
            return True
        m.key("R", 0.2)
        yield 0.4
    return text.lower() in prompt(tk).lower()


def sec_gift():
    s = m.store()
    cid = m.HERO["id"]
    if "DUNGEON" not in str((m._hero_now() or {}).get("place")).upper():
        ok = yield from m.go_down()
        yield 1.0
        if not ok:
            m.say("G0 dungeon", "FAIL", "could not go down")
            return
    pick = [t for t in m.find_all("DDTalker") if CRAWLER in str(m.ret(m.call(t, "get_npc_id")) or "").lower()]
    if not pick:
        m.say("G0 crawler talker", "FAIL", "no DDTalker with npc id %s" % CRAWLER)
        return
    tk = m.nearest(pick, m.pawn().get_actor_location())
    h = char(cid)
    if h.get("gold", 0) < 70:
        m.call(s, "add_gold", cid, 70 - h.get("gold", 0))
    m.call(s, "heal_character", cid, 999)
    score0 = m.ret(m.call(s, "talk_score", cid, CRAWLER))
    stage0 = m.ret(m.call(s, "talk_stage", cid, CRAWLER))
    bar = m.ret(m.call(s, "talk_gift_bar", cid, CRAWLER))
    sname = STAGES[int(stage0)] if stage0 is not None and 0 <= int(stage0) <= 4 else str(stage0)
    m.say("G1 stage and bar", "PASS" if bar == BARS.get(sname) else "FAIL",
          "score %s stage %s (%s); game bar %s; talk_rules.json line 69 bar for %s = %s" % (score0, stage0, sname, bar, sname, BARS.get(sname)))
    m.stand_at(tk, 200.0)
    yield 0.5
    g0 = char(cid).get("gold")
    off = m._log_offset()
    ok = yield from cycle_to(tk, "Give a gift")
    m.key("E", 0.2)
    yield 1.0
    gr = yield from cycle_to(tk, "Gold (")
    row = prompt(tk)
    r = re.search(r"Gold \((\d+)\)", row)
    amount = int(r.group(1)) if r else 0
    m.say("G2 pick list gold row", "PASS" if (gr and amount == BARS.get(sname)) else "FAIL",
          "subject found %s; row '%s'; amount %s (bar %s)" % (ok, row, amount, BARS.get(sname)))
    yield from m.shot("g2_gift_pick_gold")
    m.key("E", 0.2)
    yield 1.5
    score1 = m.ret(m.call(s, "talk_score", cid, CRAWLER))
    g1 = char(cid).get("gold")
    ev = m._log_since(off, "DDEVENT talk " + CRAWLER)
    trifle = any("trifle" in ln for ln in ev)
    m.say("G3 gold gift counts: score up", "PASS" if (score1 is not None and score0 is not None and score1 > score0 and not trifle) else "FAIL",
          "score %s -> %s; gold %s -> %s; event: %s" % (score0, score1, g0, g1, " || ".join(ev[-2:]) or "none"))
    yield from m.shot("g3_after_gold_gift")
    yield from m.shot_ui("g3_after_gold_gift_ui")
    m.say("G4 hero", "INFO", "%s" % m._hero_now())


def _fld(obj, *names):
    """A struct field by any of its spellings (bDead / b_dead, hit_points); None if none reads."""
    for n in names:
        try:
            return obj.get_editor_property(n)
        except Exception:  # noqa: BLE001 - try the next spelling
            pass
    return None


def sec_dead():
    """X (T008 mend 4): a dead hero is not healed; revival (bring home, then revive) brings HP and life back."""
    s = m.store()
    cid = m.HERO["id"]
    if s is None or not cid:
        m.say("X0 dead hero", "BLOCKED", "no hero to test")
        return
    c0 = m.ret(m.call(s, "get_character", cid))
    if c0 is None or bool(_fld(c0, "bDead", "b_dead")):
        m.say("X0 dead hero", "BLOCKED", "hero not alive at the start: %s" % m._hero_now())
        return
    m.say("X0 start", "INFO", "hp=%s dead=%s gold=%s" % (_fld(c0, "hit_points", "hitPoints"),
          _fld(c0, "bDead", "b_dead"), _fld(c0, "gold")))
    ok_d, raw_d = m.call(s, "apply_death", cid)
    yield 0.6
    c1 = m.ret(m.call(s, "get_character", cid))
    hp1, dead1 = _fld(c1, "hit_points"), bool(_fld(c1, "bDead", "b_dead"))
    died = bool(ok_d) and m._flag(raw_d)
    m.say("X1 hero dies", "PASS" if (died and dead1 and hp1 == 0) else "FAIL",
          "apply_death ok=%s; hp=%s dead=%s" % (ok_d, hp1, dead1))
    ok_h, raw_h = m.call(s, "heal_character", cid, 10)
    yield 0.4
    healed = m.ret((ok_h, raw_h))
    c2 = m.ret(m.call(s, "get_character", cid))
    hp2, dead2 = _fld(c2, "hit_points"), bool(_fld(c2, "bDead", "b_dead"))
    m.say("X2 heal tried on the dead hero (nothing should happen)",
          "PASS" if (bool(ok_h) and healed == 0 and hp2 == 0 and dead2) else "FAIL",
          "heal_character(10) ok=%s returned=%s; hp=%s dead=%s" % (ok_h, healed, hp2, dead2))
    ok_b, raw_b = m.call(s, "bring_body_home", cid)
    yield 0.4
    ok_r, raw_r = m.call(s, "revive_character", cid)
    yield 0.6
    revived = bool(ok_r) and m._flag(raw_r)
    c3 = m.ret(m.call(s, "get_character", cid))
    hp3, dead3 = _fld(c3, "hit_points"), bool(_fld(c3, "bDead", "b_dead"))
    m.say("X3 revived by the game's revival call (HP and life back)",
          "PASS" if (revived and hp3 is not None and hp3 > 0 and not dead3) else "FAIL",
          "bring_body_home ok=%s; revive_character ok=%s result=%s; hp=%s dead=%s"
          % (ok_b, ok_r, str(m.ret((ok_r, raw_r))), hp3, dead3))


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
    m.say("0 start", "PASS" if s is not None else "FAIL", "store=%s has_game=%s level=%s | %s"
          % (s is not None, m.ret(m.call(s, "has_game")), m.world().get_path_name() if m.world() else None, page()))
    yield from safe(sec_e, "E")
    yield from safe(sec_thief, "T")
    yield from safe(sec_mage, "M")
    for fn, tag in ((sec_b, "B"), (sec_c_town, "C town"), (sec_d, "D"), (sec_c_dungeon, "C dungeon"), (sec_gift, "G")):
        if not str(m.ret(m.call(m.store(), "get_active_character_id")) or ""):
            m.say("%s skipped" % tag, "BLOCKED", "no active character (an earlier step failed)")
            continue
        yield from safe(fn, tag)
    yield from safe(sec_dead, "X")
    m.say("END hero list", "INFO", "thief %s mage %s" % (ST["thief"], ST["mage"]))


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_qa_menu_4_results.txt")
