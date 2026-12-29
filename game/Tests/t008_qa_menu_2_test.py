"""t008_qa_menu_2_test.py: QA brief T008-qa-menu-2 (piece: rest). Start menu and rest page, through their buttons.

(a) New Game (Save & Load page) -> creation page; a hero made there (name typed, race, class, points, Begin) stands in town.
(b) Load brings back a saved game: same hero, day and gold (debugSAVE, change day and gold, Load debug save).
(c) Rest page: a hero with two classes picks the class that earns XP; the next XP goes to that class.
(d) Close the Character page and open it again after a level: the numbers are right.
There is no title screen: the pause menu's Save & Load tab is used as the start menu. open_pause() stands in for
Escape (Escape ends the editor play session); mn.open("rest"/"inn") stands in for walking to a bed (no walking).
Every button is pressed with dd.click "<label>"; each click's log line goes into the rows. A needle that matches
nothing ("zzqqnomatch") is used only to read the visible texts from dd.click's diag line (a text read, no press).
Rows: Saved/Screenshots/T008/t008_qa_menu_2_results.txt. Author: development-qa-tester (test script only).
"""
import os
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m

NAME_A = "Qamen"
NAME_C = "Qatwo"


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
    """Press a menu button by its words; one row with the dd.click log line. Returns True if clicked."""
    off = m._log_offset()
    m.click(label)
    yield wait
    lines = m._log_since(off, "dd.click")
    clicked = any("clicked" in ln for ln in lines)
    m.say(row, "PASS" if clicked else "FAIL",
          "dd.click \"%s\": %s | %s" % (label, " || ".join(lines) or "no dd.click line", page()))
    return clicked


def texts(row):
    """Text read (no press): dd.click with a needle that matches nothing logs the first 40 visible texts."""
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
            "str": st.get_editor_property("str"), "dex": st.get_editor_property("dex")}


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
            m.say(row + " close", "PASS", "stand-in menu.close() (no Continue button); was %s" % before)


def make_by_buttons(name, row):
    """On the open creation page: type the name, press race, gender, alignment, class, STR + to 12, Begin."""
    s = m.store()
    off = m._log_offset()
    m.cmd("dd.type " + name)
    yield 0.6
    m.say(row + " name typed", "PASS" if any(name in ln for ln in m._log_since(off, "name box")) else "FAIL",
          " | ".join(m._log_since(off, "name box")) or "no name box line")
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
    yield from m.shot_ui("a_creation_filled")
    before = str(m.ret(m.call(s, "get_active_character_id")) or "")
    yield from press("Begin", row + " Begin", wait=1.5)
    cid = str(m.ret(m.call(s, "get_active_character_id")) or "")
    h = char(cid)
    ok = (cid != before and h.get("name") == name and h.get("race", "").lower() == "human"
          and "warrior" in h.get("classes", {}) and not is_open())
    m.say(row + " hero made", "PASS" if ok else "FAIL", "active %s -> %s: %s | %s" % (before, cid, h, page()))
    return cid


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
    m.say("0 start", "PASS" if s is not None else "FAIL", "store=%s has_game=%s | %s"
          % (s is not None, m.ret(m.call(s, "has_game")), page()))
    yield from m.shot_ui("0_start")
    mn = menu()
    if cur_page() == "creation" and is_open():
        cid0 = yield from make_by_buttons("Qafirst", "0 auto-creation")
        m.HERO["id"], m.HERO["name"] = cid0, "Qafirst"

    # ---------------- (a) New Game -> creation -> hero in town
    m.call(mn, "open_pause")
    yield 0.8
    m.say("A1 stand-in open_pause()", "PASS", page())
    yield from m.shot_ui("a_pause_character")
    yield from press("Save & Load", "A1 Save & Load tab")
    yield from m.shot_ui("a_save_load_page")
    g_before = m.ret(m.call(s, "get_current_game"))
    gid_before = str(g_before.get_editor_property("id")) if g_before is not None else ""
    yield from press("New Game", "A2 New Game")
    yield from m.shot_ui("a_new_game_question")
    yield from press("Yes", "A2 Yes", wait=1.5)
    g_after = m.ret(m.call(s, "get_current_game"))
    gid_after = str(g_after.get_editor_property("id")) if g_after is not None else ""
    m.say("A2 creation page open", "PASS" if (cur_page() == "creation" and is_open()) else "FAIL",
          "%s | game %s -> %s" % (page(), gid_before, gid_after))
    yield from m.shot_ui("a_creation_page")
    cid = yield from make_by_buttons(NAME_A, "A3")
    m.HERO["id"], m.HERO["name"] = cid, NAME_A
    yield 1.0
    h = char(cid)
    pawn = m.pawn()
    loc = pawn.get_actor_location() if pawn is not None else None
    m.say("A4 hero in town", "PASS" if (h.get("gold") == 20 and loc is not None) else "FAIL",
          "level=%s pawn at %s gold %s day %s game %s" % (m.world().get_map_name() if m.world() else None, loc,
                                                          h.get("gold"), h.get("day"), h.get("game")))
    yield from m.shot_ui("a_hero_in_town")
    yield from m.take_picture("a_hero_in_town_world")

    # ---------------- (b) Load
    m.call(s, "heal_character", cid, 999)
    m.call(mn, "open_pause")
    yield 0.8
    yield from press("Save & Load", "B1 Save & Load tab")
    off = m._log_offset()
    yield from press("debugSAVE", "B1 debugSAVE", wait=1.0)
    if not m._log_since(off, "written"):
        yield from press("Yes", "B1 Yes (replace question)", wait=1.0)
    wl = m._log_since(off, "debugSAVE of game")
    m.say("B1 debug save written", "PASS" if any("written" in ln for ln in wl) else "FAIL", " | ".join(wl) or "no debugSAVE line")
    hb = char(cid)
    m.say("B1 noted", "PASS", "at save: %s" % hb)
    yield from m.shot_ui("b_after_debugsave")
    yield from press("Resume", "B1 Resume")
    # SETUP: change day and gold.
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
    m.call(mn, "open_pause")
    yield 0.8
    yield from press("Save & Load", "B3 Save & Load tab")
    yield from m.shot_ui("b_save_page_before_load")
    off = m._log_offset()
    yield from press("Load debug save", "B3 Load debug save")
    yield from m.shot_ui("b_load_question")
    yield from press("Yes", "B3 Yes", wait=2.5)
    ll = m._log_since(off, "debug save") + m._log_since(off, "load")
    active = str(m.ret(m.call(s, "get_active_character_id")) or "")
    hl = char(active)
    m.say("B4 load log", "INFO", " | ".join(ll[:6]) or "no load line")
    m.say("B4 same hero", "PASS" if (active == hb["id"] and hl.get("name") == hb["name"]) else "FAIL",
          "active %s name %s (saved %s %s)" % (active, hl.get("name"), hb["id"], hb["name"]))
    m.say("B4 same day", "PASS" if hl.get("day") == hb["day"] else "FAIL", "day %s (saved %s, changed %s)" % (hl.get("day"), hb["day"], hc["day"]))
    m.say("B4 same gold", "PASS" if hl.get("gold") == hb["gold"] else "FAIL", "gold %s (saved %s, changed %s)" % (hl.get("gold"), hb["gold"], hc["gold"]))
    m.say("B4 menu after load", "PASS", page())
    yield from m.shot_ui("b_after_load")
    if is_open():
        yield from press("Resume", "B4 Resume")
        if is_open():
            m.call(mn, "close")
            yield 0.5

    # ---------------- (c) rest page, two classes
    st = unreal.DDStats()
    for k, v in (("str", 12), ("dex", 12), ("con", 9), ("int", 9), ("wis", 9), ("cha", 9)):
        st.set_editor_property(k, v)
    ok_c, raw_c = m.call(s, "new_character", NAME_C, "f", m._look(), unreal.DDAlign.NEUTRAL, "warrior", st, "human")
    c2 = str(m._unpack(raw_c)) if ok_c else ""
    m.call(s, "switch_character", c2)
    m.apply_active()
    m.HERO["id"], m.HERO["name"] = c2, NAME_C
    yield 1.0
    h0 = char(c2)
    m.say("C0 SETUP hero STR12 DEX12 made by the store", "PASS" if h0.get("name") == NAME_C else "FAIL", "%s raw=%r" % (h0, raw_c))
    m.call(mn, "open_pause")
    yield 0.8
    yield from press("Take Thief", "C1 Take Thief (Character page)")
    h1 = char(c2)
    m.say("C1 two classes", "PASS" if len(h1.get("classes", {})) == 2 else "FAIL", "%s" % h1)
    yield from m.shot_ui("c_character_two_classes")
    yield from press("Resume", "C1 Resume")
    m.call(s, "heal_character", c2, 999)
    m.call(mn, "open", "rest")
    yield 0.8
    m.say("C2 stand-in open('rest')", "PASS" if cur_page() == "rest" else "FAIL", page())
    yield from texts("C2 rest page texts")
    yield from m.shot_ui("c_rest_page")
    yield from press("XP to Thief", "C3 XP to Thief")
    h2 = char(c2)
    m.say("C3 selected class is thief", "PASS" if h2.get("sel") == "thief" else "FAIL", "selected %s (was %s)" % (h2.get("sel"), h1.get("sel")))
    yield from press("[now] XP", "C3 which label carries [now] (re-press, harmless)")
    yield from m.shot_ui("c_rest_page_after_pick")
    yield from press("No", "C3 No")
    m.say("C3 menu closed by No", "PASS" if not is_open() else "FAIL", page())
    # Next XP: the Character page's DEV button gives XP to the class now earning.
    m.call(mn, "open_pause")
    yield 0.8
    pre = char(c2)
    yield from press("DEV: max XP to earning class", "C4 DEV XP button")
    yield 0.5
    post = char(c2)
    th0 = pre["classes"].get("thief", (0, 0))[1]
    th1 = post["classes"].get("thief", (0, 0))[1]
    wa0 = pre["classes"].get("warrior", (0, 0))[1]
    wa1 = post["classes"].get("warrior", (0, 0))[1]
    m.say("C4 XP went to thief, warrior unchanged", "PASS" if (th1 > th0 and wa1 == wa0) else "FAIL",
          "thief %s -> %s, warrior %s -> %s" % (th0, th1, wa0, wa1))

    # ---------------- (d) Character page before and after a level
    m.call(s, "heal_character", c2, 999)
    yield 0.3
    m.call(mn, "close")
    yield 0.3
    m.call(mn, "open_pause")
    yield 0.8
    d0 = yield from texts("D1 Character page texts before the level")
    yield from m.shot_ui("d_character_before_level")
    yield from press("Resume", "D1 Resume (Character page closed)")
    m.say("D1 closed", "PASS" if not is_open() else "FAIL", page())
    m.call(mn, "open", "inn")
    yield 0.8
    m.say("D2 stand-in open('inn')", "PASS" if cur_page() == "inn" else "FAIL", page())
    yield from m.shot_ui("d_inn_page")
    yield from press("[now] XP", "D2 inn page: which label carries [now]")
    off = m._log_offset()
    yield from press("Yes", "D2 Yes", wait=1.5)
    night = yield from wait_night(off)
    m.say("D2 night closed", "PASS" if night else "FAIL", "night closed seen=%s | %s" % (night, page()))
    yield from m.shot_ui("d_inn_morning")
    yield from close_if_open("D2")
    m.call(s, "heal_character", c2, 999)
    yield 0.5
    hd = char(c2)
    tl = hd["classes"].get("thief", (0, 0))
    wl2 = hd["classes"].get("warrior", (0, 0))
    m.say("D3 thief levelled", "PASS" if tl[0] >= 2 and wl2[0] == 1 else "FAIL", "%s" % hd)
    m.call(mn, "open_pause")
    yield 0.8
    d1 = yield from texts("D4 Character page texts after the level")
    yield from m.shot_ui("d_character_after_level")
    need = m.ret(m.call(s, "xp_for_next_level", c2))
    sel = hd["sel"]
    lv, xp = hd["classes"].get(sel, (0, 0))
    allxp = sum(v[1] for v in hd["classes"].values())
    want = {"level": "Level %d" % lv,
            "xp line": ("XP %d / %d for next level this class" % (xp, need)) if (need is not None and need >= 0) else ("XP %d, top level this class" % xp),
            "xp all": "XP all classes %d" % allxp,
            "skill points": "Skill points: %d" % hd["sp"],
            "thief line": "Thief, level %d, %d XP" % tl,
            "warrior line": "Warrior, level %d, %d XP" % wl2,
            "hp": "HP %d / %d" % (hd["hp"], hd["hp"])}
    for k in sorted(want):
        m.say("D5 %s" % k, "PASS" if want[k] in d1 else "FAIL", "want '%s' on the page (store %s)" % (want[k], hd))
    m.say("D5 page changed after the level", "PASS" if d1 != d0 else "FAIL", "texts differ=%s" % (d1 != d0))
    yield from press("Resume", "D6 Resume")


m.run(main_steps, limit=360.0, level="/Game/Maps/TownLevel", results="t008_qa_menu_2_results.txt")
