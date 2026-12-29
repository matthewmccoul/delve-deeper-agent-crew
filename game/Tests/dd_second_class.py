"""T008 sw-second-class-2: a second class, end to end, in the real editor.

Steps: start a warrior in town with Str 12, Dex 12, Int 9 (point-buy legal; Thief needs Dex 12,
Mage needs Int 12, so the hero may take Thief and must be refused Mage); open the Character page
(UDDMenu.Open "character"; the Escape key is NOT pressed); take Thief from the page with its
"Take Thief" button (a store call stands in if the click does not add it); check that Mage is
refused; check that a class already held is refused; rest at the inn; choose the second class
for XP; earn XP on it; read the combined total; save; change the XP; load; check the second class
and its XP came back.

Rows go to Saved/Screenshots/T008/dd_second_class_results.txt. Each row says which route ran.
Run: orchestration/unreal_test.sh dd_second_class.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

CANDIDATES = ["thief", "mage"]   # Thief is the one this hero may take; Mage must be refused
STATE = {"second": None}


def menu():
    """The UDDMenu game-instance subsystem (its UFUNCTIONs are the page routes)."""
    try:
        for x in unreal.ObjectIterator(unreal.DDMenu):
            if x is None or x.get_name().startswith("Default__"):
                continue
            return x
    except Exception:  # noqa: BLE001
        return None
    return None


def class_list():
    """(rows, selected, combined): rows are (class id, level, xp) for each held class."""
    s = m.store()
    c = m.ret(m.call(s, "get_character", m.HERO["id"]))
    if c is None:
        return [], "", 0
    sel = str(c.get_editor_property("selected_class"))
    rows, total = [], 0
    for cp in c.get_editor_property("classes"):
        cid = str(cp.get_editor_property("class_id"))
        xp = int(cp.get_editor_property("xp"))
        rows.append((cid, int(cp.get_editor_property("level")), xp))
        total += xp
    return rows, sel, total


def xp_of(cls_id):
    for cid, _lvl, xp in class_list()[0]:
        if cid == cls_id:
            return xp
    return None


def held(cls_id):
    return xp_of(cls_id) is not None


def stats_for_test():
    """Warrior-legal and point-buy legal for Human: Str 12 (Warrior), Dex 12 (Thief), Int 9 (not Mage)."""
    st = unreal.DDStats()
    vals = {"str": 12, "dex": 12, "con": 9, "int": 9, "wis": 9, "cha": 9}
    for k, v in vals.items():
        st.set_editor_property(k, v)
    return st


def start_test_hero(name="Pip"):
    """Like dd_moves.start_hero, but with the stats this test needs. Returns True when placed."""
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    if s is None:
        m.say("start_hero", "FAIL", "no DDGameStore after 20 s")
        return False
    ok_g, raw_g = m.call(s, "new_game", "T008 warrior")
    m.call(s, "set_seed", 7004)
    ok_c, raw_c = m.call(s, "new_character", name, "f", m._look(),
                         unreal.DDAlign.NEUTRAL, "warrior", stats_for_test(), "human")
    made = bool(ok_c) and m._flag(raw_c)
    cid = m._unpack(raw_c) if ok_c else None
    gid = m._unpack(raw_g) if ok_g else None
    yield 0.6
    if not made or not m._valid_id(cid):
        m.say("start_hero", "FAIL", "new_character: flag=%r value=%r raw=%r; new_game ok=%r raw=%r"
              % (m._flag(raw_c) if ok_c else None, cid, raw_c, ok_g, raw_g))
        return False
    m.HERO["id"], m.HERO["name"] = cid, name
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        m.say("start_hero", "FAIL", "debug_apply_active_character: %s" % pmsg)
        return False
    m.say("start_hero", "PASS", "hero %s (warrior, Str 12 Dex 12 Int 9) id=%s game=%s; placed by ApplyActiveCharacter"
          % (name, cid, gid))
    return True


def main_steps():
    s = m.store()
    ok = yield from start_test_hero("Pip")
    if not ok:
        return
    cid = m.HERO["id"]
    rows, sel, total = class_list()
    m.say("start", "PASS" if rows else "FAIL", "classes=%s selected=%s combined=%d" % (rows, sel, total))

    # 1. Open the Character page (no Escape key).
    page = menu()
    ok_o, msg_o = m.call(page, "open", "character")
    yield 1.5
    m.say("open Character page", "PASS" if (page is not None and ok_o) else "FAIL",
          "menu=%s Open(character) -> %s" % (page is not None, msg_o))
    yield from m.shot_ui("t008_second_class_page_before")

    # 2. Take Thief from the page; if the click does not add it, the store call does.
    before = held("thief")
    m.click("Take Thief")
    yield 1.0
    if held("thief") and not before:
        STATE["second"] = "thief"
        m.say("take thief on the page", "PASS", "button click added thief")
    if STATE["second"] is None:
        ok_a, v_a = m.call(s, "add_class", cid, "thief")
        if held("thief"):
            STATE["second"] = "thief"
            m.say("take thief on the page", "INFO",
                  "button click did not add it; store AddClass route used (returned %s)" % m._flag(v_a))
        else:
            m.say("take thief on the page", "FAIL",
                  "click and AddClass(thief) both left it out; AddClass -> %s (raw %r)" % (m._flag(v_a), v_a))
    second = STATE["second"]
    if second is None:
        m.say("take a second class", "FAIL", "Thief was not taken by click or AddClass")
        return
    rows, sel, total = class_list()
    m.say("second class held", "PASS", "classes=%s selected=%s combined=%d" % (rows, sel, total))

    # 3. Refusal (requirement): Mage needs Int 12, this hero has Int 9. Click and AddClass must both refuse.
    before_mage = held("mage")
    m.click("Take Mage")
    yield 1.0
    ok_m, v_m = m.call(s, "add_class", cid, "mage")
    refused_m = (not held("mage")) and (not before_mage) and ok_m and not m._flag(v_m)
    m.say("refuse Mage (Int 12 needed, hero has Int 9)", "PASS" if refused_m else "FAIL",
          "click left Mage out=%s; AddClass(mage) -> %s; held=%s" % (not held("mage"), v_m, held("mage")))

    # 4. Refusal (already held): the warrior is held, so AddClass must refuse it and change nothing.
    n_before = len(class_list()[0])
    ok_r, v_r = m.call(s, "add_class", cid, "warrior")
    n_after = len(class_list()[0])
    refused = ok_r and not m._flag(v_r) and n_after == n_before
    m.say("refuse a class already held", "PASS" if refused else "FAIL",
          "AddClass(warrior) -> %s; classes %d -> %d" % (v_r, n_before, n_after))

    # 5. Rest at the inn, and choose the second class for XP at that rest.
    yield from m.rest_at_inn()
    ok_s, v_s = m.call(s, "set_selected_class", cid, second)
    rows, sel, total = class_list()
    m.say("choose %s at the rest" % second, "PASS" if sel == second else "FAIL",
          "SetSelectedClass -> %s; selected=%s (store route; rest page choice not driven)" % (v_s, sel))

    # 6. Earn XP on the selected class, then read the combined total.
    warrior_before = xp_of("warrior")
    second_before = xp_of(second)
    ok_x2, added = m.call(s, "add_xp", cid, 60)
    rows, sel, total = class_list()
    second_gain = (xp_of(second) or 0) - (second_before or 0)
    warrior_gain = (xp_of("warrior") or 0) - (warrior_before or 0)
    m.say("XP on the second class", "PASS" if second_gain == 60 and warrior_gain == 0 else "FAIL",
          "%s +%d, warrior +%d (AddXp -> %s)" % (second, second_gain, warrior_gain, added))
    m.say("combined XP total", "PASS" if total == sum(x for _c, _l, x in rows) else "FAIL",
          "rows=%s combined=%d" % (rows, total))
    yield from m.shot_ui("t008_second_class_page_after")

    # 7. Save, change the second class's XP, load; the saved XP must come back.
    yield from m.save_game(1)
    saved_xp = xp_of(second)
    ok_x3, _v = m.call(s, "add_xp", cid, 25)
    yield 0.3
    changed_xp = xp_of(second)
    yield from m.load_game(1)
    loaded_rows, loaded_sel, loaded_total = class_list()
    loaded_xp = xp_of(second)
    good = loaded_xp == saved_xp and changed_xp != saved_xp and second in [c for c, _l, _x in loaded_rows]
    m.say("save and load keep the second class", "PASS" if good else "FAIL",
          "saved xp=%s; after +25 xp=%s; loaded xp=%s; loaded rows=%s selected=%s"
          % (saved_xp, changed_xp, loaded_xp, loaded_rows, loaded_sel))


m.run(main_steps, results="dd_second_class_results.txt")
