"""T008 sw-xp-button-3 (piece: classes): a second hero, a warrior who takes the mage, in the real editor.

Mira starts as a warrior (Str 12, Int 12, Dex 9, Con 9, Wis 9, Cha 9). Int 12 makes the Mage eligible; the Mage is
taken on the Character page (a click, with a store AddClass as the fallback). The Character page is opened at the
start and stays open, so every level change has to show on it (the page refresh fix, T008 sw-xp-button-3).

Rounds, turn about: W1 (warrior level 1 -> 2), then the mage M1..M6 (mage level 1 -> 7). The warrior stays at level 2.
Each round: choose the class that earns (store SetSelectedClass), press the DEV button "max XP to earning class"
(a store AddXp(id, 100000) if the click does not add the XP), press it again before the rest, rest at the inn, then
check the level, the skill point, and that HP and mana are the highest class value after the rest.

Expected, from rules.json (computed here; the game's values are read and checked):
  after W1: warrior L2, HP 19 (warrior 20 + Con -1), mana 5 (6 + Wis -1).
  after M1 (GDD example, Warrior 2/Mage 2): game HP = warrior's 19, game mana = mage's 17 (16 + Int +1).
  after M4 (mage L5): mage HP 21 passes the warrior's 19, so the mage's HP counts from here on.
  end: mage L7, HP 27 (mage tab 28, Con -1), mana 37 (mage tab 36, Int +1); warrior L2 with 499 XP; mage L7
  with 6999 XP; combined 7498.

Every step prints one row. Rows go to Saved/Screenshots/T008/dd_second_hero_two_class_results.txt.
Run: orchestration/unreal_test.sh dd_second_hero_two_class.py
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
STATE = {"rules": None, "button": None}
NAME = "Mira"


# ---------------------------------------------------------------- data from the game's files

def rules():
    if STATE["rules"] is None:
        with open(os.path.join(unreal.Paths.project_dir(), DATA, "rules.json"), encoding="utf-8") as f:
            STATE["rules"] = json.load(f)
    return STATE["rules"]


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
    }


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


def holds(cid):
    return xp_of(snap(), cid) is not None


def combined(s):
    return sum(x for _c, _l, x in s["classes"])


def gained_levels(s):
    return sum(lv - 1 for _c, lv, _x in s["classes"])


def per_class(s):
    return {cid: alone(cid, lv, s["stats"]) for cid, lv, _x in s["classes"]}


def highest(per, key):
    return max([v[key] for v in per.values()] + [0])


def best_owner(per, key):
    """The held class whose own value is the highest (the one that counts)."""
    best = None
    for c in per:
        if best is None or per[c][key] > per[best][key]:
            best = c
    return best or "none"


def fmt(per, key):
    return " / ".join("%s %d" % (c, per[c][key]) for c in per)


def others_same(a, b, cls):
    return all(xp_of(a, c) == xp_of(b, c) and level_of(a, c) == level_of(b, c)
               for c, _l, _x in a["classes"] if c != cls)


def row(step, s):
    """One row per step (HP and mana are COMPUTED from rules.json; the game's values are shown beside them)."""
    if s is None:
        return m.say(step, "FAIL", "no character")
    per = per_class(s)
    classes = " / ".join("%s L%d xp%d" % (c, lv, x) for c, lv, x in s["classes"])
    text = ("%s | combined XP %d | selected %s | HP now %d, highest max HP %d from %s (computed; alone %s) | "
            "mana now %d, highest max mana %d from %s (computed; alone %s) | skill points %d, levels gained %d"
            % (classes, combined(s), s["sel"], s["hp"], highest(per, "hp"), best_owner(per, "hp"),
               fmt(per, "hp"), s["mana"], highest(per, "mana"), best_owner(per, "mana"), fmt(per, "mana"),
               s["sp"], gained_levels(s)))
    return m.say(step, "INFO", text)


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
    """Warrior-legal (Str 12) and Mage-legal (Int 12); the same point-buy cost as the other tests."""
    st = unreal.DDStats()
    for k, v in {"str": 12, "dex": 9, "con": 9, "int": 12, "wis": 9, "cha": 9}.items():
        st.set_editor_property(k, v)
    return st


def start_hero():
    """A new game and the warrior Mira, placed as the active hero. Returns True when placed."""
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
    m.call(s, "new_game", "T008 second hero")
    m.call(s, "set_seed", 7004)
    ok_c, raw_c = m.call(s, "new_character", NAME, "f", m._look(),
                         unreal.DDAlign.NEUTRAL, "warrior", stats_for_test(), "human")
    cid = m._unpack(raw_c) if ok_c else None
    yield 0.6
    if not (ok_c and m._valid_id(cid)):
        m.say("start_hero", "FAIL", "new_character: value=%r raw=%r" % (cid, raw_c))
        return False
    m.HERO["id"], m.HERO["name"] = cid, NAME
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        m.say("start_hero", "FAIL", "debug_apply_active_character: %s" % pmsg)
        return False
    m.say("start_hero", "PASS", "hero %s (warrior; Str 12 Int 12) id=%s" % (NAME, cid))
    return True


# ---------------------------------------------------------------- the button, the class and the rounds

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
    _ok, v = m.call(m.store(), "add_xp", cid, 100000)
    yield 0.3
    return "store AddXp -> %s" % (v,)


def take_mage():
    """The Character page's Take Mage (a click), with a store AddClass as the fallback. Int 12 makes it legal."""
    cid = m.HERO["id"]
    m.click("Take Mage")
    yield 1.0
    route = "click"
    if not holds("mage"):
        _ok, v = m.call(m.store(), "add_class", cid, "mage")
        yield 0.5
        route = "store AddClass -> %s" % (m._flag(v),)
    got = holds("mage")
    m.say("take Mage (Int 12 needed)", "PASS" if got else "FAIL", "route=%s; held=%s" % (route, got))
    return got


def xp_round(name, cls):
    """Choose the class, press the button, press again, rest at the inn, check each step."""
    cid = m.HERO["id"]
    _ok, v_s = m.call(m.store(), "set_selected_class", cid, cls)
    yield 0.5
    a = snap()
    if a is None:
        m.say(name, "FAIL", "no character")
        return
    m.say(name + " choose", "PASS" if a["sel"] == cls else "FAIL",
          "SetSelectedClass(%s) -> %s; selected=%s" % (cls, v_s, a["sel"]))
    lv = level_of(a, cls)
    cap = xp_cap(lv)

    route = yield from press_button()
    b = snap()
    ok1 = b is not None and xp_of(b, cls) == cap and level_of(b, cls) == lv and others_same(a, b, cls)
    m.say(name + " XP press 1 (%s)" % route, "PASS" if ok1 else "FAIL",
          "%s xp %s -> %s (cap %d); level %s -> %s (unchanged before rest)"
          % (cls, xp_of(a, cls), xp_of(b, cls), cap, lv, level_of(b, cls)))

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
    ok3 = new_lv == want and new_lv == lv + 1 and others_same(c, d, cls)
    m.say(name + " level after rest", "PASS" if ok3 else "FAIL",
          "%s level %s -> %s (XP %s needs level %d); other classes unchanged=%s"
          % (cls, lv, new_lv, xp_of(d, cls), want, others_same(c, d, cls)))
    ok4 = d["sp"] - c["sp"] == new_lv - lv and d["sp"] == gained_levels(d)
    m.say(name + " skill points", "PASS" if ok4 else "FAIL",
          "skill points %s -> %s; levels gained this rest %d" % (c["sp"], d["sp"], new_lv - lv))
    per = per_class(d)
    ok5 = d["hp"] == highest(per, "hp") and d["mana"] == highest(per, "mana")
    m.say(name + " HP and mana after the rest are the highest class value (rest order fix)",
          "PASS" if ok5 else "FAIL",
          "game HP %d vs highest %d from %s (sum of alone %d); game mana %d vs highest %d from %s (sum %d)"
          % (d["hp"], highest(per, "hp"), best_owner(per, "hp"), sum(v["hp"] for v in per.values()),
             d["mana"], highest(per, "mana"), best_owner(per, "mana"), sum(v["mana"] for v in per.values())))
    row(name + " after rest", d)
    return d


def gdd_example(g, step):
    """The GDD example, Warrior 2/Mage 2: HP is the warrior's, mana is the mage's."""
    per = per_class(g)
    ok = (g["hp"] == per["warrior"]["hp"] and g["mana"] == per["mage"]["mana"]
          and per["warrior"]["hp"] > per["mage"]["hp"] and per["mage"]["mana"] > per["warrior"]["mana"])
    m.say(step, "PASS" if ok else "FAIL",
          "HP %d = warrior %d (mage %d); mana %d = mage %d (warrior %d)"
          % (g["hp"], per["warrior"]["hp"], per["mage"]["hp"], g["mana"], per["mage"]["mana"],
             per["warrior"]["mana"]))


def whose_hp_switches(g, step):
    """At mage level 5 the mage's HP (21) passes the warrior's (19): the mage's HP must count from there."""
    per = per_class(g)
    ok = (per["mage"]["hp"] > per["warrior"]["hp"] and g["hp"] == per["mage"]["hp"])
    m.say(step, "PASS" if ok else "FAIL",
          "mage L%d HP %d > warrior L%d HP %d; game HP %d = mage's (%s)"
          % (level_of(g, "mage"), per["mage"]["hp"], level_of(g, "warrior"), per["warrior"]["hp"], g["hp"],
             ok))


# ---------------------------------------------------------------- main

def main_steps():
    ok = yield from start_hero()
    if not ok:
        return
    row("start (warrior L1)", snap())

    page = menu()
    ok_o, msg_o = m.call(page, "open", "character")
    yield 1.5
    m.say("open Character page", "PASS" if (page is not None and ok_o) else "FAIL",
          "menu=%s Open(character) -> %s; the page stays open for the whole run" % (page is not None, msg_o))
    yield from m.shot_ui("t008_second_hero_page_open")

    yield from xp_round("W1", "warrior")

    got = yield from take_mage()
    if not got:
        return
    row("after taking Mage", snap())

    for i in range(1, 7):
        d = yield from xp_round("M%d" % i, "mage")
        if d is None:
            m.say("stop", "FAIL", "round M%d did not finish" % i)
            return
        if i == 1:
            gdd_example(d, "GDD example: Warrior 2/Mage 2 (after M1)")
        if i == 4:
            whose_hp_switches(d, "whose HP counts at mage L5 (after M4)")

    f = snap()
    if f is None:
        m.say("end state", "FAIL", "no character")
        return
    per = per_class(f)
    mage_hp = per["mage"]["hp"]
    mage_mana = per["mage"]["mana"]
    ok_end = (level_of(f, "warrior") == 2 and xp_of(f, "warrior") == 499
              and level_of(f, "mage") == 7 and xp_of(f, "mage") == 6999
              and combined(f) == 7498
              and f["hp"] == mage_hp == 27 and f["mana"] == mage_mana == 37)
    m.say("end state: warrior L2 499 XP; mage L7 6999 XP; combined 7498; HP 27 and mana 37 from the mage",
          "PASS" if ok_end else "FAIL",
          "warrior L%s %s XP; mage L%s %s XP; combined %d; game HP %d (mage alone %d, warrior alone %d); "
          "game mana %d (mage alone %d)"
          % (level_of(f, "warrior"), xp_of(f, "warrior"), level_of(f, "mage"), xp_of(f, "mage"), combined(f),
             f["hp"], mage_hp, per["warrior"]["hp"], f["mana"], mage_mana))
    row("end", f)
    yield from m.shot_ui("t008_second_hero_two_class_final")


m.run(main_steps, limit=1200.0, results="dd_second_hero_two_class_results.txt")
