"""T008 sw-xp-button-2 (piece: classes): the leveling test for two classes, in the real editor.

A warrior starts (Str 12, Dex 12, Int 9, Con 9, Wis 9, Cha 9). The Thief is taken on the Character
page (a click, with a store AddClass as the fallback). Mage is refused (Int 12 needed); a held class
is refused. Then four rounds, turn about: W1 warrior, T1 thief, W2 warrior, W3 warrior.

Each round: choose the class that earns (store SetSelectedClass), press the DEV button "max XP to
earning class" once (a store AddXp(id, 100000) if the click does not add the XP), press it again
before the rest (it must grant nothing), rest at the inn, then check that only the chosen class
moved a level, only after the rest, and that each new level gave one skill point.

Expected end state: warrior level 4 with 1999 XP; thief level 2 with 499 XP; combined 2498.

Every step prints one row: each class's XP and level, combined XP, selected class, HP and mana (game
values), the highest value any held class gives and what each class alone gives, melee and spell
bonus, what may be worn and cast, and skill points.

HP, mana, melee bonus, spell bonus, proficiency and known spells are COMPUTED from rules.json and
spells.json: no UFUNCTION exposes them. HP and mana are also read from the game and checked after
each rest. Watcher stat bonuses (StatModOf adds them) are not read by this test.

Rows go to Saved/Screenshots/T008/dd_leveling_two_class_results.txt.
Run: orchestration/unreal_test.sh dd_leveling_two_class.py
"""

import json
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

BUTTON = "DEV: max XP to earning class"
DATA = os.path.join("Plugins", "DelveDeeperContent", "Content", "Data")
STATE = {"rules": None, "spells": None, "button": None}


# ---------------------------------------------------------------- data from the game's files

def load_data(name):
    with open(os.path.join(unreal.Paths.project_dir(), DATA, name), encoding="utf-8") as f:
        return json.load(f)


def rules():
    if STATE["rules"] is None:
        STATE["rules"] = load_data("rules.json")
    return STATE["rules"]


def spell_defs():
    """spell id -> definition (spells.json keeps one list of spells)."""
    if STATE["spells"] is None:
        found = {}
        for v in load_data("spells.json").values():
            if isinstance(v, list):
                for x in v:
                    if isinstance(x, dict) and "id" in x:
                        found[x["id"]] = x
        STATE["spells"] = found
    return STATE["spells"]


def level_for_xp(xp):
    """rules.json xp_need[i] is the total XP for level i + 1."""
    lv = 1
    for i, need in enumerate(rules()["levels"]["xp_need"]):
        if xp >= need:
            lv = i + 1
    return min(lv, rules()["levels"]["max"])


def xp_cap(level):
    """XP stops one point below the threshold of the second level above the current level (GDD)."""
    if level >= rules()["levels"]["max"]:
        return -1
    return rules()["levels"]["xp_need"][level + 1] - 1


def tab(cd, key, level):
    t = cd.get(key) or []
    if not t:
        return 0
    return t[min(max(level - 1, 0), len(t) - 1)]


def stat_mod(v):
    return (v - 10) // 2   # FDDRules::Mod: floor((stat - 10) / 2)


def alone(cid, level, stats):
    """What this class alone gives at this level (same formulas as DDRules and DDGameStore_Play)."""
    cd = rules()["classes"][cid]
    return {
        "hp": max(1, tab(cd, "hp", level) + stat_mod(stats[cd["hp_stat"]])),
        "mana": max(0, tab(cd, "mp", level) + stat_mod(stats[cd["mp_stat"]])),
        "melee": tab(cd, "melee_bonus", level),
        "spell": tab(cd, "spell_bonus", level),
    }


def expected_spells(s):
    out = set()
    for cid, lv, _x in s["classes"]:
        for sid, sp in spell_defs().items():
            if cid in sp.get("start", []):
                out.add(sid)
            if cid in sp.get("learn", {}) and sp["learn"][cid] <= lv:
                out.add(sid)
    return sorted(out)


def wear(s):
    out = {k: set() for k in ("weapon", "shield", "helmet", "armor")}
    for cid, _lv, _x in s["classes"]:
        prof = rules()["classes"][cid].get("proficient", {})
        for k in out:
            out[k].update(prof.get(k, []))
    return "; ".join("%s: %s" % (k, ",".join(sorted(out[k])) or "none") for k in out)


# ---------------------------------------------------------------- reading the game

def snap():
    """The hero as the game holds it now, or None."""
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return None
    classes = [(str(cp.get_editor_property("class_id")), int(cp.get_editor_property("level")),
                int(cp.get_editor_property("xp"))) for cp in c.get_editor_property("classes")]
    st = c.get_editor_property("stats")
    return {
        "classes": classes,
        "sel": str(c.get_editor_property("selected_class")),
        "hp": int(c.get_editor_property("hit_points")),
        "mana": int(c.get_editor_property("mana")),
        "sp": int(c.get_editor_property("skill_points")),
        "spells": sorted(str(x) for x in c.get_editor_property("spells")),
        "stats": {k: int(st.get_editor_property(k)) for k in ("str", "dex", "con", "int", "wis", "cha")},
    }


def xp_of(s, cid):
    for c, _l, x in (s or {}).get("classes", []):
        if c == cid:
            return x
    return None


def level_of(s, cid):
    for c, lv, _x in (s or {}).get("classes", []):
        if c == cid:
            return lv
    return None


def combined(s):
    return sum(x for _c, _l, x in s["classes"])


def gained_levels(s):
    return sum(lv - 1 for _c, lv, _x in s["classes"])


def per_class(s):
    return {cid: alone(cid, lv, s["stats"]) for cid, lv, _x in s["classes"]}


def highest(per, key):
    return max([v[key] for v in per.values()] + [0])


def fmt(per, key):
    return " / ".join("%s %d" % (c, per[c][key]) for c in per)


def others_same(a, b, cls):
    return all(xp_of(a, c) == xp_of(b, c) and level_of(a, c) == level_of(b, c)
               for c, _l, _x in a["classes"] if c != cls)


def row(step, s, extra=""):
    """One row per step (COMPUTED values are labelled as computed)."""
    if s is None:
        return m.say(step, "FAIL", "no character")
    per = per_class(s)
    classes = " / ".join("%s L%d xp%d" % (c, lv, x) for c, lv, x in s["classes"])
    spells_ok = s["spells"] == expected_spells(s)
    sp_ok = s["sp"] == gained_levels(s)
    text = ("%s | combined XP %d | selected %s | HP now %d, highest max HP %d (computed; alone %s) | "
            "mana now %d, highest max mana %d (computed; alone %s) | melee highest %d (computed; alone %s) | "
            "spell bonus highest %d (computed; alone %s) | skill points %d, levels gained %d | "
            "may wear (computed) %s | spells %s, expected %s %s"
            % (classes, combined(s), s["sel"], s["hp"], highest(per, "hp"), fmt(per, "hp"),
               s["mana"], highest(per, "mana"), fmt(per, "mana"),
               highest(per, "melee"), fmt(per, "melee"), highest(per, "spell"), fmt(per, "spell"),
               s["sp"], gained_levels(s), wear(s), s["spells"], expected_spells(s), extra))
    return m.say(step, "PASS" if (sp_ok and spells_ok) else "FAIL", text)


# ---------------------------------------------------------------- the hero and the menu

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


def stats_for_test():
    """Warrior-legal (Str 12), Thief-legal (Dex 12), not Mage (Int 9 < 12)."""
    st = unreal.DDStats()
    for k, v in {"str": 12, "dex": 12, "con": 9, "int": 9, "wis": 9, "cha": 9}.items():
        st.set_editor_property(k, v)
    return st


def start_test_hero(name="Pip"):
    """Like dd_moves.start_hero, with the stats above. Returns True when placed."""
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
    ok_g, raw_g = m.call(s, "new_game", "T008 leveling")
    m.call(s, "set_seed", 7004)
    ok_c, raw_c = m.call(s, "new_character", name, "f", m._look(),
                         unreal.DDAlign.NEUTRAL, "warrior", stats_for_test(), "human")
    cid = m._unpack(raw_c) if ok_c else None
    gid = m._unpack(raw_g) if ok_g else None
    yield 0.6
    if not (ok_c and m._valid_id(cid)):
        m.say("start_hero", "FAIL", "new_character: value=%r raw=%r; new_game ok=%r" % (cid, raw_c, ok_g))
        return False
    m.HERO["id"], m.HERO["name"] = cid, name
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        m.say("start_hero", "FAIL", "debug_apply_active_character: %s" % pmsg)
        return False
    m.say("start_hero", "PASS", "hero %s (warrior; Str 12 Dex 12 Int 9) id=%s game=%s" % (name, cid, gid))
    return True


def holds(cid):
    return xp_of(snap(), cid) is not None


# ---------------------------------------------------------------- the button and the rounds

def press_button():
    """One press of the DEV button. The first press decides the route: the click, or else the store's AddXp."""
    cid = m.HERO["id"]
    if STATE["button"] is None:
        before = snap()
        m.click(BUTTON)
        yield 1.0
        after = snap()
        moved = before is not None and after is not None and combined(after) != combined(before)
        STATE["button"] = "click" if moved else "store"
        if moved:
            return "click"
        m.say("DEV button", "INFO", "the click did not change XP; AddXp(%s, 100000) in the store is used" % cid)
    if STATE["button"] == "click":
        m.click(BUTTON)
        yield 1.0
        return "click"
    ok, v = m.call(m.store(), "add_xp", cid, 100000)
    yield 0.3
    return "store AddXp -> %s" % (v,)


def xp_round(name, cls):
    """Choose the class, press the button, press again, rest at the inn, check each step."""
    cid = m.HERO["id"]
    ok_s, v_s = m.call(m.store(), "set_selected_class", cid, cls)
    yield 0.5
    a = snap()
    if a is None:
        m.say(name, "FAIL", "no character")
        return
    m.say(name + " choose", "PASS" if a["sel"] == cls else "FAIL",
          "SetSelectedClass(%s) -> %s; selected=%s" % (cls, v_s, a["sel"]))
    row(name + " before XP", a)
    others = [c for c, _l, _x in a["classes"] if c != cls]
    lv = level_of(a, cls)
    cap = xp_cap(lv)

    route = yield from press_button()
    b = snap()
    ok1 = b is not None and xp_of(b, cls) == cap and level_of(b, cls) == lv and others_same(a, b, cls)
    m.say(name + " XP press 1 (%s)" % route, "PASS" if ok1 else "FAIL",
          "%s xp %s -> %s (cap %d); level %s -> %s (unchanged before rest); others unchanged=%s"
          % (cls, xp_of(a, cls), xp_of(b, cls), cap, lv, level_of(b, cls), others_same(a, b, cls)))
    row(name + " after XP, before rest", b)

    yield from press_button()
    c = snap()
    ok2 = c is not None and xp_of(c, cls) == xp_of(b, cls) and combined(c) == combined(b)
    m.say(name + " XP press 2 before rest", "PASS" if ok2 else "FAIL",
          "%s xp %s -> %s (must stay at the cap)" % (cls, xp_of(b, cls), xp_of(c, cls)))

    yield from m.rest_at_inn()
    d = snap()
    if d is None:
        m.say(name + " after rest", "FAIL", "no character after rest")
        return
    new_lv = level_of(d, cls)
    want = level_for_xp(xp_of(d, cls))
    ok3 = new_lv == want and new_lv >= lv and others_same(c, d, cls) and all(
        level_of(d, o) == level_of(a, o) for o in others)
    m.say(name + " level after rest", "PASS" if ok3 else "FAIL",
          "%s level %s -> %s (XP %s needs level %d); other classes unchanged=%s; only chosen class moved=%s"
          % (cls, lv, new_lv, xp_of(d, cls), want, all(level_of(d, o) == level_of(a, o) for o in others),
             others_same(c, d, cls)))
    ok4 = d["sp"] - c["sp"] == new_lv - lv and d["sp"] == gained_levels(d)
    m.say(name + " skill points", "PASS" if ok4 else "FAIL",
          "skill points %s -> %s; levels gained this rest %d; total levels gained %d"
          % (c["sp"], d["sp"], new_lv - lv, gained_levels(d)))
    per = per_class(d)
    ok5 = d["hp"] == highest(per, "hp") and d["mana"] == highest(per, "mana")
    m.say(name + " HP and mana are the highest, not the sum", "PASS" if ok5 else "FAIL",
          "game HP %d vs highest %d (sum of alone %d); game mana %d vs highest %d (sum of alone %d)"
          % (d["hp"], highest(per, "hp"), sum(v["hp"] for v in per.values()),
             d["mana"], highest(per, "mana"), sum(v["mana"] for v in per.values())))
    row(name + " after rest", d)


# ---------------------------------------------------------------- main

def main_steps():
    s = m.store()
    ok = yield from start_test_hero("Pip")
    if not ok:
        return
    cid = m.HERO["id"]
    row("start (warrior only)", snap())

    page = menu()
    ok_o, msg_o = m.call(page, "open", "character")
    yield 1.5
    m.say("open Character page", "PASS" if (page is not None and ok_o) else "FAIL",
          "menu=%s Open(character) -> %s" % (page is not None, msg_o))
    yield from m.shot_ui("t008_leveling_page_open")

    m.click("Take Thief")
    yield 1.0
    route = "click"
    if not holds("thief"):
        ok_a, v_a = m.call(s, "add_class", cid, "thief")
        yield 0.5
        route = "store AddClass -> %s" % (m._flag(v_a),)
    got = holds("thief")
    m.say("take Thief", "PASS" if got else "FAIL", "route=%s; held=%s" % (route, got))
    if not got:
        return
    row("after taking Thief", snap())

    # Refusals: Mage needs Int 12 (hero Int 9); a class already held must not be taken twice.
    before_mage = holds("mage")
    m.click("Take Mage")
    yield 1.0
    ok_m, v_m = m.call(s, "add_class", cid, "mage")
    refused_m = (not holds("mage")) and (not before_mage) and ok_m and not m._flag(v_m)
    m.say("refuse Mage (Int 12 needed)", "PASS" if refused_m else "FAIL",
          "held=%s; AddClass(mage) -> %s" % (holds("mage"), v_m))
    n_before = len((snap() or {}).get("classes", []))
    ok_w, v_w = m.call(s, "add_class", cid, "warrior")
    n_after = len((snap() or {}).get("classes", []))
    m.say("refuse a class already held", "PASS" if (ok_w and not m._flag(v_w) and n_after == n_before) else "FAIL",
          "AddClass(warrior) -> %s; classes %d -> %d" % (v_w, n_before, n_after))

    # Four rounds, turn about: warrior to level 4, thief to level 2.
    yield from xp_round("W1", "warrior")
    yield from xp_round("T1", "thief")
    yield from xp_round("W2", "warrior")
    yield from xp_round("W3", "warrior")

    f = snap()
    if f is None:
        m.say("end state", "FAIL", "no character")
        return
    ok_end = (level_of(f, "warrior") == 4 and xp_of(f, "warrior") == 1999
              and level_of(f, "thief") == 2 and xp_of(f, "thief") == 499 and combined(f) == 2498)
    m.say("end state: warrior L4 1999 XP, thief L2 499 XP, combined 2498", "PASS" if ok_end else "FAIL",
          "warrior L%s %s XP; thief L%s %s XP; combined %d"
          % (level_of(f, "warrior"), xp_of(f, "warrior"), level_of(f, "thief"), xp_of(f, "thief"), combined(f)))
    row("end", f)
    yield from m.shot_ui("t008_leveling_two_class_final")


m.run(main_steps, results="dd_leveling_two_class_results.txt")
