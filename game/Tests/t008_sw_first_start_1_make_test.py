"""t008_sw_first_start_1_make_test.py: SW brief T008-sw-first-start, run 1 of 2 (piece: first start).

Start with NO saved game, through the menus' own buttons (dd.click, dd.type):
(0) the game opens on the creation page (no save on disk);
(1) a Begin refused for a missing alignment shows the words on the page and makes no game (none in memory, none on disk);
(2) the same form, with an alignment and a class the rules accept, Begin makes the game first and then the hero,
    who stands in town;
(3) the autosave is written to disk (waited for; the autosave runs about every 20 s).

Class choice (test setup only, no rule changed): rules.json gives Warrior STR 12, Mage INT 12, Thief DEX 12, and
all three accept Neutral. The stat "+" buttons share one text, so dd.click "+" presses the first "+" on the page;
the script presses "+" six times, reads the DD form stat lines, and picks the class whose stat reached 12.
Run 1 of 2 (run 2 is t008_sw_first_start_2_reload_test.py, which starts again with this save and puts every saved
game back when it ends). Before the level loads, the saved games on disk are moved aside one entry at a time
(manifest written); nothing is deleted.
Rows: Saved/Screenshots/T008/t008_sw_first_start_results.txt. Test script only; no game code.
"""
import json
import os
import re
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m

NAME = "Swfirst"
PROJECT = unreal.Paths.project_dir()
SAVES = os.path.join(PROJECT, "Saved", "SaveGames")
DD = os.path.join(SAVES, "DD")
ASIDE = os.path.join(SAVES, "DD_T008_sw_first_start_aside")
ROWS_DIR = os.path.join(PROJECT, "Saved", "Screenshots", "T008")
MANIFEST = os.path.join(ROWS_DIR, "t008_sw_first_start_manifest.json")
RUN1 = os.path.join(ROWS_DIR, "t008_sw_first_start_run1.json")
ALIGN = "Neutral"


def set_aside():
    """Move every saved-game entry aside, one entry at a time (never a folder rename, never a delete). Returns a note."""
    os.makedirs(ROWS_DIR, exist_ok=True)
    os.makedirs(DD, exist_ok=True)
    os.makedirs(ASIDE, exist_ok=True)
    if sorted(os.listdir(ASIDE)):
        return "ABORT: %s already holds saves; an earlier run did not restore them. Nothing moved." % ASIDE
    names = sorted(os.listdir(DD))
    for n in names:
        os.rename(os.path.join(DD, n), os.path.join(ASIDE, n))
    with open(MANIFEST, "w") as f:
        json.dump({"aside": ASIDE, "names": names}, f, indent=1)
    return "%d saved-game entries moved aside to %s one by one; list in %s" % (len(names), ASIDE, MANIFEST)


SET_NOTE = set_aside()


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


def game_folders():
    """Game folders on disk that hold an autosave file."""
    if not os.path.isdir(DD):
        return []
    return sorted(n for n in os.listdir(DD) if os.path.isfile(os.path.join(DD, n, "autosave")))


def press(label, row, wait=0.8):
    off = m._log_offset()
    m.click(label)
    yield wait
    lines = m._log_since(off, "dd.click")
    clicked = any("clicked" in ln for ln in lines)
    m.say(row, "PASS" if clicked else "FAIL",
          "dd.click \"%s\": %s | %s" % (label, " || ".join(lines) or "no dd.click line", page()))
    return clicked


def form(row):
    off = m._log_offset()
    m.cmd("dd.form")
    yield 0.5
    lines = m._log_since(off, "DD form")
    m.say(row, "INFO", " | ".join(lines) or "no DD form line")
    return lines


def stat_values(lines):
    """Stat values from the 'DD form: <STAT> line value <n>' lines."""
    vals = {}
    for ln in lines:
        mt = re.search(r"(STR|DEX|CON|INT|WIS|CHA) line value (\d+)", ln)
        if mt:
            vals[mt.group(1)] = int(mt.group(2))
    return vals


def route_for(vals):
    """The class whose stat requirement (rules.json) the stats meet, with Neutral. None when no class fits."""
    if vals.get("STR", 0) >= 12:
        return "Warrior"
    if vals.get("INT", 0) >= 12:
        return "Mage"
    if vals.get("DEX", 0) >= 12:
        return "Thief"
    return None


def char(cid):
    s = m.store()
    c = m.ret(m.call(s, "get_character", cid))
    g = m.ret(m.call(s, "get_current_game"))
    if c is None:
        return {}
    try:
        cls = [str(p.get_editor_property("class_id")) for p in c.get_editor_property("classes")]
        day = g.get_editor_property("day") if g is not None else None
        gid = str(g.get_editor_property("id")) if g is not None else None
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)}
    return {"id": str(c.get_editor_property("id")), "name": str(c.get_editor_property("name")),
            "race": str(c.get_editor_property("race")), "gold": c.get_editor_property("gold"),
            "classes": cls, "day": day, "game": gid}


def wait_autosave(limit=45.0):
    waited = 0.0
    while waited < limit:
        if game_folders():
            return True
        yield 1.0
        waited += 1.0
    return bool(game_folders())


def fill(row):
    """On the open creation page: type the name, press Human and Male. No alignment, no class yet."""
    off = m._log_offset()
    m.cmd("dd.type " + NAME)
    yield 0.6
    m.say(row + " name typed", "PASS" if any(NAME in ln for ln in m._log_since(off, "name box")) else "FAIL",
          " | ".join(m._log_since(off, "name box")) or "no name box line")
    yield from press("Human", row + " Human")
    yield from press("Male", row + " Male")


def raise_stats(row, times=6):
    """Press the stat '+' six times (all share one text, so dd.click presses the first one on the page)."""
    off = m._log_offset()
    for _ in range(times):
        m.click("+")
        yield 0.4
    lines = m._log_since(off, "dd.click")
    clicked = sum(1 for ln in lines if "clicked" in ln)
    m.say(row + " plus presses", "INFO", "%d of %d clicked | %s" % (clicked, times, " || ".join(lines[:8])))
    return clicked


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
    m.say("0 saves set aside", "FAIL" if SET_NOTE.startswith("ABORT") else "PASS", SET_NOTE)
    if SET_NOTE.startswith("ABORT") or s is None:
        m.say("0 stop", "FAIL", "no test run: %s, store=%s" % (SET_NOTE, s is not None))
        return

    # ---------------- (0) no save: the game opens on the creation page
    has = m.ret(m.call(s, "has_game"))
    m.say("0 no game in memory, no save on disk", "PASS" if (not has and not game_folders()) else "FAIL",
          "has_game=%s disk games=%s | %s" % (has, game_folders(), page()))
    yield from m.shot_ui("0_start_no_save")
    on_creation = cur_page() == "creation" and is_open()
    m.say("0 opens on creation page", "PASS" if on_creation else "FAIL", page())
    if not on_creation:
        return

    # ---------------- (1) Begin refused for a missing alignment: the words show, no game is made
    yield from fill("1")
    yield from press("Begin", "1 Begin with no alignment", wait=1.0)
    # The script cannot read the page's text (the dd.click diag lists buttons only). The notice is checked by
    # looking at the screenshot 1_refused_begin.png, which is taken below. Labelled as not scripted.
    m.say("1 refusal is shown in words", "INFO",
          "NOT SCRIPTED: read on the screenshot 1_refused_begin.png (expected 'You cannot begin yet: Choose an alignment first.')")
    has = m.ret(m.call(s, "has_game"))
    m.say("1 refused Begin made no game", "PASS" if (not has and not game_folders()) else "FAIL",
          "has_game=%s disk games=%s | %s" % (has, game_folders(), page()))
    yield from m.shot_ui("1_refused_begin")

    # ---------------- (2) stats for an eligible class, alignment, class, Begin: game first, then the hero
    yield from raise_stats("2 stats")
    lines = yield from form("2 stats after six +")
    vals = stat_values(lines)
    route = route_for(vals)
    m.say("2 class route for these stats", "PASS" if route else "FAIL",
          "stats=%s route=%s (rules.json: Warrior STR 12, Mage INT 12, Thief DEX 12; all take Neutral)" % (vals, route))
    if route is None:
        return
    yield from press(route, "2 class " + route)
    yield from press(ALIGN, "2 " + ALIGN)
    lines = yield from form("2 form before Begin")
    m.say("2 form ready", "PASS" if any("Begin button reads 'Begin'" in ln for ln in lines) else "FAIL", " | ".join(lines))
    yield from m.shot_ui("2_creation_filled")
    before = str(m.ret(m.call(s, "get_active_character_id")) or "")
    yield from press("Begin", "2 Begin pressed", wait=1.5)
    cid = str(m.ret(m.call(s, "get_active_character_id")) or "")
    h = char(cid)
    has = m.ret(m.call(s, "has_game"))
    cls_ok = any(route.lower() in k.lower() for k in h.get("classes", {}))
    ok = (bool(cid) and cid != before and h.get("name") == NAME and "human" in h.get("race", "").lower()
          and cls_ok and bool(has) and not is_open())
    m.say("2 Begin accepted: game and hero made", "PASS" if ok else "FAIL",
          "active '%s' -> '%s': %s | has_game=%s | %s" % (before, cid, h, has, page()))
    if not ok:
        return
    m.HERO["id"], m.HERO["name"] = cid, NAME
    yield 1.0
    pawn = m.pawn()
    loc = pawn.get_actor_location() if pawn is not None else None
    world = m.world()
    # The world's path name (e.g. /Game/Maps/...TownLevel), since World has no get_map_name in this editor build.
    mapname = str(world.get_path_name()) if world is not None else ""
    in_town = loc is not None and "town" in mapname.lower() and bool(has) and bool(cid)
    m.say("2 hero stands in town", "PASS" if in_town else "FAIL",
          "map=%s pawn=%s game=%s day=%s gold=%s hero=%s" % (mapname, loc, h.get("game"), h.get("day"), h.get("gold"), cid))
    yield from m.shot_ui("2_hero_in_town")
    yield from m.take_picture("2_hero_in_town_world")
    with open(RUN1, "w") as f:
        json.dump({"cid": cid, "name": NAME, "game": h.get("game"), "class": route}, f, indent=1)

    # ---------------- (3) the autosave reaches the disk (about every 20 s when changed)
    got = yield from wait_autosave(45.0)
    m.say("3 save on disk", "PASS" if (got and len(game_folders()) == 1) else "FAIL",
          "disk games with an autosave: %s (game %s)" % (game_folders(), h.get("game")))
    yield from m.shot_ui("3_after_autosave")
    m.say("END run 1", "INFO", "saves stay aside until run 2 finishes and puts them back (%s)" % ASIDE)


m.run(main_steps, limit=360.0, level="/Game/Maps/TownLevel", results="t008_sw_first_start_results.txt")
