"""t008_sw_first_start_2_reload_test.py: SW brief T008-sw-first-start, run 2 of 2 (piece: first start).

Starts with the save that run 1 made (no set-aside here). Then:
(0) the game is not in memory at start, and run 1's game is on disk;
(1) the game opens on the Save & Load page (New Game and Load are there);
(2) Load for run 1's game brings the same hero back (id, name) and the hero is in town;
(3) at the end every saved game that run 1 moved aside is put back into DD (dd_t008_saves.restore), checked by name.

The Load press calls the Load autosave button's own function by game id, because the list holds many identical
"Load autosave" labels and dd.click cannot pick one. The confirming "Yes" is pressed with dd.click.
The restore runs on every path, so the saved games go back even when a row fails. Nothing is deleted.
Rows: Saved/Screenshots/T008/t008_sw_first_start_reload_results.txt. Test script only; no game code.
"""
import json
import os
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m
import dd_t008_saves as saves

NAME = "Swfirst"
PROJECT = unreal.Paths.project_dir()
SAVES = os.path.join(PROJECT, "Saved", "SaveGames")
DD = os.path.join(SAVES, "DD")
ROWS_DIR = os.path.join(PROJECT, "Saved", "Screenshots", "T008")
RUN1 = os.path.join(ROWS_DIR, "t008_sw_first_start_run1.json")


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
    """Game folders in DD that hold an autosave file."""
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


def _full_since(off, needle):
    """Editor-log lines after byte offset off that contain needle, whole (dd_moves._log_since cuts lines to 160 characters,
    which lost the button names from the diag line in run 2, attempt 1)."""
    try:
        with open(m._editor_log_path(), "rb") as f:
            f.seek(off)
            data = f.read().decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return []
    return [ln.strip() for ln in data.splitlines() if needle in ln]


def texts(row):
    """Text read, no press: a needle that matches nothing logs the visible button texts (diag line)."""
    off = m._log_offset()
    m.click("zzqqnomatch")
    yield 0.6
    lines = [ln for ln in _full_since(off, "dd.click") if "diag" in ln]
    t = " || ".join(lines) or "no diag line"
    m.say(row, "INFO", "text read: %s" % t[:600])
    return t


def char(cid):
    """Same shape as run 1's helper: classes is a list of class_id strings."""
    s = m.store()
    try:
        c = m.ret(m.call(s, "get_character", cid))
        g = m.ret(m.call(s, "get_current_game"))
        if c is None:
            return {}
        classes = [str(p.get_editor_property("class_id")) for p in c.get_editor_property("classes")]
        return {"id": str(c.get_editor_property("id")), "name": str(c.get_editor_property("name")),
                "race": str(c.get_editor_property("race")), "gold": c.get_editor_property("gold"),
                "classes": classes, "day": g.get_editor_property("day") if g is not None else None,
                "game": str(g.get_editor_property("id")) if g is not None else None}
    except Exception as e:
        return {"error": str(e)}


def body():
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.5
        waited += 0.5
    yield 4.0
    if s is None:
        m.say("0 stop", "FAIL", "no store")
        return
    if not os.path.isfile(RUN1):
        m.say("0 run 1 record", "FAIL", "no %s; run 1 did not finish" % RUN1)
        return
    with open(RUN1) as f:
        run1 = json.load(f)
    cid, gid = run1["cid"], run1["game"]

    # ---------------- (0) start: no game in memory; run 1's game is on disk
    has = m.ret(m.call(s, "has_game"))
    on_disk = gid in game_folders()
    m.say("0 no game in memory, run 1 game on disk", "PASS" if (not has and on_disk) else "FAIL",
          "has_game=%s run1 game %s on disk=%s, disk games with autosave=%d" % (has, gid, on_disk, len(game_folders())))
    yield from m.shot_ui("0_start_with_save")

    # ---------------- (1) the game opens on the Save & Load page
    on_save = cur_page() == "save" and is_open()
    m.say("1 opens on Save & Load page", "PASS" if on_save else "FAIL", page())
    if not on_save:
        return
    t = yield from texts("1 page buttons")
    has_new = "New Game" in t
    has_load = "Load autosave" in t
    m.say("1 New Game and Load are there", "PASS" if (has_new and has_load) else "FAIL",
          "New Game in buttons=%s, Load autosave in buttons=%s" % (has_new, has_load))
    yield from m.shot_ui("1_save_page")

    # ---------------- (2) Load brings the same hero back
    mn = menu()
    ok_call, val = m.call(mn, "press_load_autosave", gid)
    m.say("2 Load autosave pressed for run 1's game", "PASS" if ok_call else "FAIL",
          "press_load_autosave(%s) -> ok=%s value=%s (button's own function; see ISSUES)" % (gid, ok_call, val))
    yield 1.0
    yield from m.shot_ui("2_load_question")
    yield from press("Yes", "2 Yes on the load question", wait=2.5)

    active = str(m.ret(m.call(s, "get_active_character_id")) or "")
    h = char(cid)
    has = bool(m.ret(m.call(s, "has_game")))
    same = bool(active) and active == cid and h.get("name") == NAME and has and not is_open()
    m.say("2 Load brings the hero back", "PASS" if same else "FAIL",
          "active %s (expected %s): %s | has_game=%s | %s" % (active, cid, h, has, page()))
    m.HERO["id"], m.HERO["name"] = cid, NAME
    yield 1.0
    pawn = m.pawn()
    loc = pawn.get_actor_location() if pawn is not None else None
    world = m.world()
    mapname = str(world.get_path_name()) if world is not None else ""
    m.say("2 hero is in town", "PASS" if (loc is not None and "town" in mapname.lower()) else "FAIL",
          "map=%s pawn=%s" % (mapname, loc))
    yield from m.shot_ui("2_hero_back_in_town")
    yield from m.take_picture("2_hero_back_in_town_world")


def main_steps():
    try:
        yield from body()
    except Exception as e:
        m.say("ERROR", "FAIL", "unexpected error: %s" % e)
    # The saved games go back whatever happened above (moves only; nothing deleted).
    try:
        ok_r, note = saves.restore()
    except Exception as e:
        ok_r, note = False, "restore raised: %s" % e
    m.say("3 put every saved game back", "PASS" if ok_r else "FAIL", note)
    m.say("END run 2", "INFO", "disk games with autosave now: %d" % len(game_folders()))


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel", results="t008_sw_first_start_reload_results.txt")
