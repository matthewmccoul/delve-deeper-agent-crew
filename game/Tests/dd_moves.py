"""dd_moves.py: one plain function per player move, for playtest scripts (T008).

Every move is a generator. Use it with `yield from`. Each move prints one
PASS or FAIL line through say() and then carries on.

Example (ten lines):
    import dd_moves as m

    def main_steps():
        yield from m.start_hero("thief")
        yield from m.stand_in_front(m.find("DDTalker"))
        yield from m.talk("Hobb", "Any news")
        yield from m.buy_item("torch_dark")
        yield from m.rest_at_inn()
        yield from m.take_picture("after_rest")

    m.run(main_steps)

Moves (all take the same say() output):
    start_hero(cls, name)          new hero of a class, made on the store
    stand_in_front(obj, d)         stand d cm in front of an actor, facing it
    talk(name_part, line)          talk to the nearest talker and pick a line
    open_door(obj)                 stand in front of a door and press E
    open_chest(obj)                stand in front of a chest and press E
    fight_until_done(obj)          swing at a creature until one side falls
    pick_up(obj)                   stand at a loot pile and press E
    buy_item(item_id)              buy one item from the shop
    sell_item(pack_index)          sell one pack slot to the shop
    wear_item(pack_index)          equip one pack slot
    go_down() / go_up()            walk through the doorway to the other level; check the place
    pack_index_of(item_id)         pack slot holding an item id (None if absent)
    rest_at_inn()                  rest in town; checks the day went up
    save_game(n) / load_game(n)    save to slot n and load it back
    read_hero()                    dict: gold, hp, level, day, place
    take_picture(label)            named screenshot; waits until the file exists
    run(main_steps)                drives the generator inside the editor

Helpers (plain functions): world, pawn, controller, store, find, call, cmd,
key, click, say, stand_at, shot.
"""

import math
import os
import sys
import time

import unreal

RESULT_NAME = "dd_moves_results.txt"
ROWS = []          # every say() row, in order
HERO = {"id": None, "name": None}
SHOT_DIR_NAME = "T008"

# ---------------------------------------------------------------- basics


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def pawn():
    w = world()
    return unreal.GameplayStatics.get_player_pawn(w, 0) if w else None


def controller():
    w = world()
    return unreal.GameplayStatics.get_player_controller(w, 0) if w else None


def cmd(text):
    w = world()
    if w is None:
        unreal.log_warning("dd_moves: no world for command " + text)
        return False
    unreal.SystemLibrary.execute_console_command(w, text)
    return True


def key(k, secs=0.1):
    return cmd("dd.key %s %s" % (k, secs))


def click(text):
    return cmd("dd.click " + text)


def store():
    """The DDGameStore instance. Never call has_game() on the class."""
    for s in unreal.ObjectIterator(unreal.DDGameStore):
        if s is None:
            continue
        if s.get_name().startswith("Default__"):
            continue
        return s
    return None


def find(suffix):
    """First actor whose class name contains suffix (e.g. 'DDTalker')."""
    hits = find_all(suffix)
    return hits[0] if hits else None


def find_all(suffix):
    w = world()
    if w is None:
        return []
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        try:
            if suffix in a.get_class().get_name():
                out.append(a)
        except Exception:
            pass
    return out


def class_names():
    """Sorted class names of every actor in this level, with counts (for FAIL rows)."""
    counts = {}
    for a in find_all(""):
        try:
            n = a.get_class().get_name()
        except Exception:  # noqa: BLE001
            continue
        counts[n] = counts.get(n, 0) + 1
    return ", ".join("%s x%d" % (k, counts[k]) for k in sorted(counts)) or "none"


def call(obj, fn, *args):
    """Call a function by name. Returns (True, value) or (False, reason)."""
    if obj is None:
        return False, "no object"
    if not hasattr(obj, fn):
        # Python knows the game's functions as is_trap_sprung, not IsTrapSprung: take either spelling.
        fn = "".join(("_" if c.isupper() and i else "") + c.lower() for i, c in enumerate(fn))
    if fn == "new_character" and len(args) == 6:
        args = args + ("human",)  # T008, 2026-12-25: NewCharacter also wants a race; older tests give six things
    try:
        return True, getattr(obj, fn)(*args)
    except Exception as e:  # noqa: BLE001 - report every failure as text
        return False, "call %s failed: %s" % (fn, e)


def _unpack(v):
    """UFUNCTIONs with an out parameter may return a tuple; take the struct."""
    if isinstance(v, (tuple, list)):
        for x in v:
            if not isinstance(x, bool):
                return x
        return v[-1] if v else None
    return v


def ret(r):
    ok, v = r
    return _unpack(v) if ok else None


def apply_active():
    """After a store call that makes or loads the active hero, make the same placement
    call the menu routes make (ADDDemoGameMode::ApplyActiveCharacter, via the T008 test hook).
    The menu's own route cannot be used here: the pause menu opens on Escape, which the tests do not press.
    Returns (ok, text)."""
    w = world()
    mode = unreal.GameplayStatics.get_game_mode(w) if w is not None else None
    ok, msg = call(mode, "debug_apply_active_character")
    return bool(ok), str(msg)


def dist2(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def nearest(objs, p):
    best, bd = None, None
    for o in objs:
        try:
            d = dist2(o.get_actor_location(), p)
        except Exception:
            continue
        if bd is None or d < bd:
            best, bd = o, d
    return best


def say(row, status, text):
    line = "%s | %s | %s" % (row, status, text)
    ROWS.append(line)
    unreal.log(line)
    _write_rows()
    return status == "PASS"


def on_page(sentence, read):
    """T008: True when the exact sentence is one whole text block in a read of the game page (the texts() dump
    lists each block in [brackets]). A part of the sentence does not count."""
    return ("[%s]" % sentence) in (read or "")


def new_on_page(sentence, before, after):
    """T008: True only when the exact sentence is on the page after a press and was NOT on it before the press.
    Use this for a row that says a press produced a message, so leftover text cannot pass the row."""
    return on_page(sentence, after) and not on_page(sentence, before)


def _write_rows():
    try:
        folder = _shot_folder()
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, RESULT_NAME), "w", encoding="utf-8") as f:
            f.write("\n".join(ROWS) + "\n")
    except Exception as e:  # noqa: BLE001
        unreal.log_warning("dd_moves: could not write results: %s" % e)


def _shot_folder():
    base = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
    return os.path.join(base, "Screenshots", SHOT_DIR_NAME)


# ---------------------------------------------------------------- standing


def stand_at(obj, d=250.0):
    """Put the pawn d cm from obj on the side it is on now, and face obj."""
    p = pawn()
    c = controller()
    if p is None or obj is None:
        return False
    ol = obj.get_actor_location()
    pl = p.get_actor_location()
    vx, vy = pl.x - ol.x, pl.y - ol.y
    n = math.hypot(vx, vy) or 1.0
    tx, ty = ol.x + vx / n * d, ol.y + vy / n * d
    p.set_actor_location(unreal.Vector(tx, ty, pl.z), False, False)
    yaw = math.degrees(math.atan2(ol.y - ty, ol.x - tx))
    # T008 look (QA F1): tilt toward the object's bounds centre, not level, so a thing on a wall or a talker is in the
    # view. The eye is 50 cm above the pawn's centre, as in t008_chest_look.py (EYE_ABOVE_CAPSULE).
    # T008 look (sw-look-3): the pitch goes to the game's own aim point (GetLookAimPoint on the pawn, the same point the
    # focus and the sight test use). The bounds centre is only a fallback when the call is not there.
    pitch = 0.0
    try:
        aim = ret(call(p, "GetLookAimPoint", obj))
        if aim is None or (abs(aim.x) + abs(aim.y) + abs(aim.z)) < 1.0:
            raise ValueError("GetLookAimPoint returned no point")
        da = math.hypot(aim.x - tx, aim.y - ty)
        pitch = math.degrees(math.atan2(aim.z - (pl.z + 50.0), da))
    except Exception:
        try:
            origin, _extent = obj.get_actor_bounds(False)
            pitch = math.degrees(math.atan2(origin.z - (pl.z + 50.0), d))
        except Exception:
            pitch = 0.0
    if c is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    return True


def stand_at_point(loc, d=250.0, yaw_deg=None):
    p = pawn()
    c = controller()
    if p is None:
        return False
    pl = p.get_actor_location()
    vx, vy = pl.x - loc.x, pl.y - loc.y
    n = math.hypot(vx, vy) or 1.0
    tx, ty = loc.x + vx / n * d, loc.y + vy / n * d
    p.set_actor_location(unreal.Vector(tx, ty, pl.z), False, False)
    if c is not None and yaw_deg is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw_deg))
    return True


def stand_in_front(obj, d=250.0):
    """Stand d cm in front of obj, on solid floor, facing it."""
    ok = stand_at(obj, d)
    yield 0.4
    say("stand_in_front", "PASS" if ok else "FAIL",
        "%s at %s cm" % (obj.get_name() if obj else "none", d))
    return ok


def wait_secs(sec):
    yield sec


PIC_STATE = {"n": 0, "stem": "dd_moves"}  # T008: unique picture names within one run; run() resets them


def _picture_name(label):
    """T008: the test's name, a counter and the label, e.g. t008_qa_menu_4_test_007_creation_page.
    No two pictures in one run get the same name, so a later picture cannot overwrite an earlier one."""
    PIC_STATE["n"] += 1
    return "%s_%03d_%s" % (PIC_STATE["stem"], PIC_STATE["n"], str(label).strip().replace(" ", "_"))


def shot(label):
    """Generator: take a named screenshot and wait until the PNG exists."""
    folder = _shot_folder()
    os.makedirs(folder, exist_ok=True)
    name = _picture_name(label)
    path = os.path.join(folder, "%s.png" % name)
    try:
        unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, path)
    except Exception as e:  # noqa: BLE001
        say("PIC-" + label, "FAIL", "screenshot call failed: %s" % e)
        return False
    last, same, waited = -1, 0, 0.0
    while waited < 20.0:
        yield 0.5
        waited += 0.5
        if os.path.exists(path):
            size = os.path.getsize(path)
            same = same + 1 if size == last and size > 0 else 0
            last = size
            if same >= 2:
                break
    ok = False
    if os.path.exists(path):
        with open(path, "rb") as f:
            ok = f.read(8) == b"\x89PNG\r\n\x1a\n"
    say("PIC-" + label, "PASS" if ok else "FAIL", path)
    return ok


def _picture_path_for_ui(label):
    """T008: the unique name, its PNG path, for dd.shot (the C++ side writes Saved/Screenshots/T008/<name>.png)."""
    name = _picture_name(label)
    return name, os.path.join(_shot_folder(), "%s.png" % name)


def shot_ui(label):
    """Generator (T008): a picture of the whole window with the menus in it, through the test-only
    dd.shot command (FScreenshotRequest with the UI). HighResShot, used by shot(), leaves the menus out.
    Waits until the PNG exists; the PNG is checked by its signature."""
    folder = _shot_folder()
    os.makedirs(folder, exist_ok=True)
    name, path = _picture_path_for_ui(label)
    if os.path.exists(path):
        os.remove(path)
    cmd("dd.shot " + name)
    last, same, waited = -1, 0, 0.0
    while waited < 20.0:
        yield 0.5
        waited += 0.5
        if os.path.exists(path):
            size = os.path.getsize(path)
            same = same + 1 if size == last and size > 0 else 0
            last = size
            if same >= 2:
                break
    ok = False
    if os.path.exists(path):
        with open(path, "rb") as f:
            ok = f.read(8) == b"\x89PNG\r\n\x1a\n"
    say("PIC-UI-" + label, "PASS" if ok else "FAIL", path)
    return ok


def take_picture(label):
    """Move: named picture, waits until the file exists."""
    ok = yield from shot(label)
    return ok


# ---------------------------------------------------------------- driver


def run(main_steps, hold=240, limit=900.0, level="/Game/Maps/TownLevel", results=None):
    """Run main_steps (a function returning a generator) inside the editor.
    level: the map loaded first. TownLevel is the default, because start_hero
    puts the hero in town; the talkers and doorways of a level are its own.
    Use "/Game/Maps/DemoLevel" only for a script that starts in the dungeon.
    results: the file name for this script's rows (under Saved/Screenshots/T008).
    Give each script its own name, so another run cannot overwrite its rows."""
    global RESULT_NAME
    if results:
        RESULT_NAME = results
    else:  # each script gets its own rows file, so runs do not overwrite each other (Producer, 2026-12-25)
        caller = sys._getframe(1).f_code.co_filename
        RESULT_NAME = (os.path.splitext(os.path.basename(caller))[0] if caller.endswith(".py") else "dd_moves") + "_results.txt"
    # T008: a fresh picture count for this run; the stem is the script's name, so picture names are unique per script.
    PIC_STATE["n"] = 0
    PIC_STATE["stem"] = RESULT_NAME[:-len("_results.txt")] if RESULT_NAME.endswith("_results.txt") else os.path.splitext(RESULT_NAME)[0]
    # The editor stays open while the test plays and closes 5 seconds after it ends (orchestration/unreal_hold.py).
    os.environ["DD_HOLD_SECONDS"] = str(int(max(hold, limit + 60)))
    os.environ.pop("DD_TEST_DONE", None)
    state = {"gen": None, "wait": 0.0, "handle": None, "t": 0.0, "done": False}

    def finish():
        if state["done"]:
            return
        state["done"] = True
        # T008: a script that broke off or hit the time limit never reports END as PASS.
        if state.get("broke"):
            say("END", "FAIL", "script broke off before its last step, %d rows; not a PASS" % len(ROWS))
        else:
            say("END", "PASS", "script finished, %d rows" % len(ROWS))
        if state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        os.environ["DD_TEST_DONE"] = "1"

    def tick(dt):
        if state["done"]:
            return
        state["t"] += dt
        if state["t"] > limit:
            state["broke"] = True
            say("SCRIPT", "FAIL", "time limit %s s reached" % limit)
            finish()
            return
        if state["wait"] > 0.0:
            state["wait"] -= dt
            return
        if state.get("busy"):
            return  # a screenshot or console call re-entered the tick; skip it
        state["busy"] = True
        try:
            step = next(state["gen"])
            state["wait"] = float(step or 0.0)
        except StopIteration:
            finish()
        except Exception as e:  # noqa: BLE001
            state["broke"] = True
            say("SCRIPT", "FAIL", "unexpected error: %s" % e)
            finish()
        finally:
            state["busy"] = False

    def begin():
        sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        sub.load_level(level)
        sub.editor_request_begin_play()
        state["gen"] = main_steps()
        state["handle"] = unreal.register_slate_post_tick_callback(tick)

    begin()
    return state


# ---------------------------------------------------------------- hero


def _stats(cls):
    s = unreal.DDStats()
    base = 9
    s.set_editor_property("str", 14 if cls != "thief" else base)
    s.set_editor_property("dex", 14 if cls == "thief" else base)
    s.set_editor_property("con", base)
    s.set_editor_property("int", base)
    s.set_editor_property("wis", base)
    s.set_editor_property("cha", base)
    return s


def _look():
    a = unreal.DDAppearance()
    a.set_editor_property("body", "body_f")
    a.set_editor_property("face", "face_2")
    a.set_editor_property("hair", "hair_2")
    a.set_editor_property("clothes", "clothes_1")
    return a


def _flag(v):
    """The bool in a UFUNCTION result (plain or tuple with an out value); True if none."""
    if isinstance(v, (tuple, list)):
        for x in v:
            if isinstance(x, bool):
                return x
        return True
    if isinstance(v, bool):
        return v
    return True


def _valid_id(v):
    return v is not None and str(v) not in ("", "0", "None", "NAME_None", "-1")


def start_hero(cls="thief", name="Pip"):
    """Move: start a new game with a new hero of the given class, in town."""
    s = None
    waited = 0.0
    while waited < 20.0:
        s = store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    if s is None:
        return say("start_hero", "FAIL", "no DDGameStore after 20 s") and False
    # T008: call() only says the call did not throw. A UFUNCTION's bool result comes back inside the
    # tuple, so the refusal flag is read with _flag, and the raw answers of each step go to the report.
    ok_g, raw_g = call(s, "new_game", "T008 " + cls)
    ok_h, raw_h = call(s, "has_game")
    call(s, "set_seed", 7004)
    ok_c, raw_c = call(s, "new_character", name, "f", _look(),
                       unreal.DDAlign.NEUTRAL, cls, _stats(cls), "human")
    made = bool(ok_c) and _flag(raw_c)
    cid = _unpack(raw_c) if ok_c else None
    gid = _unpack(raw_g) if ok_g else None
    yield 0.6
    if not made or not _valid_id(cid):
        return say("start_hero", "FAIL", "new_character: flag=%r value=%r raw=%r; new_game ok=%r raw=%r; has_game ok=%r raw=%r"
                   % (_flag(raw_c) if ok_c else None, cid, raw_c, ok_g, raw_g, ok_h, raw_h)) and False
    HERO["id"], HERO["name"] = cid, name
    yield 0.4
    placed, pmsg = apply_active()
    yield 0.6
    if not placed:
        return say("start_hero", "FAIL", "debug_apply_active_character: %s" % pmsg) and False
    return say("start_hero", "PASS", "hero %s (%s) id=%s game=%s; placed by ApplyActiveCharacter"
               % (name, cls, cid, gid)) and True


def _hero_now():
    s = store()
    cid = HERO["id"]
    if s is None or cid is None:
        return None
    c = ret(call(s, "get_character", cid))
    g = ret(call(s, "get_current_game"))
    if c is None:
        return None
    sel = str(c.get_editor_property("selected_class"))
    level = 0
    for cp in c.get_editor_property("classes"):
        if str(cp.get_editor_property("class_id")) == sel:
            level = cp.get_editor_property("level")
    day = g.get_editor_property("day") if g is not None else None
    return {
        "gold": c.get_editor_property("gold"),
        "hp": c.get_editor_property("hit_points"),
        "level": level,
        "day": day,
        "place": str(c.get_editor_property("place")),
        "pack": len(c.get_editor_property("pack")),
    }


def read_hero():
    """Move: read gold, hit points, level, day and place; one row."""
    h = _hero_now()
    yield 0.1
    if h is None:
        return say("read_hero", "FAIL", "no hero in the store") and None
    text = "gold=%s hp=%s level=%s day=%s place=%s pack=%s" % (
        h["gold"], h["hp"], h["level"], h["day"], h["place"], h["pack"])
    say("read_hero", "PASS", text)
    return h


# ---------------------------------------------------------------- people, doors, chests


def talk(name_part, line):
    """Move: walk to the talker whose id contains name_part, press E, pick line."""
    cands = find_all("DDTalker") + find_all("DDTownFigure")
    want = name_part.lower()
    pick = []
    for t in cands:
        nid = ret(call(t, "get_npc_id")) or ""
        if want in str(nid).lower() or want in t.get_name().lower():
            pick.append(t)
    tk = nearest(pick, pawn().get_actor_location()) if pick else None
    if tk is None:
        seen = ["%s/%s" % (t.get_name(), ret(call(t, "get_npc_id"))) for t in cands[:8]]
        return say("talk " + name_part, "FAIL",
                   "no talker matches '%s'; found %d: %s" % (name_part, len(cands), seen)) and False
    before = ret(call(tk, "get_said_count")) or 0
    stand_at(tk, 200.0)
    yield 0.4
    # E always does the subject in the prompt; R goes to the next one (Producer, 2026-12-25).
    shown = None
    for _ in range(6):
        ok_p, shown = call(tk, "get_prompt_text")
        if not ok_p or line.lower() in str(shown).lower():
            break
        key("R", 0.2)
        yield 0.4
    if line.lower() not in str(shown).lower():
        return say("talk " + name_part, "FAIL", "prompt never showed '%s' (last: %s)" % (line, shown)) and False
    key("E", 0.2)
    yield 1.6
    clicked = True
    after = ret(call(tk, "get_said_count")) or 0
    ok = clicked and after > before
    return say("talk " + name_part, "PASS" if ok else "FAIL",
               "line '%s' clicked=%s said %s->%s" % (line, clicked, before, after)) and ok


def _prompt_of(obj):
    """What the object offers when focused, for FAIL rows.
    GetPrompt is virtual and not exposed to Python; GetPromptText is (ADDDemoInteractable)."""
    ok, v = call(obj, "GetPromptText")
    if ok:
        return "GetPromptText=%r" % (str(v),)
    return "no prompt text exposed (%s)" % (v,)


def _door_kind(obj):
    return ret(call(obj, "get_kind_text"))


def find_door(kind="plain"):
    """The nearest DDFloorDoor whose kind text contains `kind`, or None."""
    p = pawn()
    if p is None:
        return None
    doors = [d for d in find_all("DDFloorDoor") if kind in str(_door_kind(d) or "").lower()]
    return nearest(doors, p.get_actor_location())


def _editor_log_path():
    base = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
    return os.path.join(base, "Logs", "DelveDeeperTest.log")


def _log_offset():
    try:
        return os.path.getsize(_editor_log_path())
    except Exception:  # noqa: BLE001
        return 0


def _log_since(off, needle):
    """Editor-log lines written after byte offset `off` that contain `needle`."""
    try:
        with open(_editor_log_path(), "rb") as f:
            f.seek(off)
            data = f.read().decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return []
    return [ln.strip()[:160] for ln in data.splitlines() if needle in ln]


def _door_turn(obj):
    """How far any part of the door has turned or slid from the actor: a tuple of rounded numbers. A plain door that
    opens is never written into the store (is_door_open is only for unlocked and broken ones), so look at the door."""
    out = []
    try:
        for c in obj.get_components_by_class(unreal.SceneComponent):
            q, p = c.get_editor_property("relative_rotation"), c.get_editor_property("relative_location")
            out.append((round(q.yaw), round(p.x), round(p.y), round(p.z)))
    except Exception:  # noqa: BLE001
        return None
    return tuple(out)


def open_door(obj, tries=3):
    """Move: stand 200 cm in front of a door (door reach is 280 cm), press E up to
    `tries` times, check that the door opened. Logs the DDEVENT door lines."""
    off = _log_offset()  # T008: first line of the step, so the events are only those of this step
    s = store()
    did = ret(call(obj, "get_door_id"))
    kind = _door_kind(obj)
    before = ret(call(s, "is_door_open", did)) if did is not None else None
    yield from stand_in_front(obj, 200.0)
    yield 0.3
    after, used = before, 0
    turn0 = _door_turn(obj)
    if before is not True:
        for used in range(1, tries + 1):
            key("E", 0.2)
            yield 1.5
            after = ret(call(s, "is_door_open", did)) if did is not None else None
            if after is not True and turn0 is not None and _door_turn(obj) != turn0:
                after = True  # the leaf has moved: the door is open, whatever the store says
            if after is True:
                break
    events = _log_since(off, "DDEVENT door")
    ok = after is True and before is not True
    p = pawn()
    d = round(dist2(obj.get_actor_location(), p.get_actor_location())) if p is not None else "?"
    return say("open_door %s" % did, "PASS" if ok else "FAIL",
               "kind=%s open %s->%s presses=%d %s dist2d=%s events=%s"
               % (kind, before, after, used, _prompt_of(obj), d, events[-3:])) and ok


def open_chest(obj):
    """Move: stand in front of a chest, press E, check that something came out of it. A chest may hold only gold, or a
    potion that joins the ones in the pack, so the pack's rows alone don't tell. The sound of the lid does."""
    off = _log_offset()  # T008: first line of the step
    h0 = _hero_now() or {}
    yield from stand_in_front(obj, 120.0)
    yield 0.3
    key("E", 0.2)
    yield 2.5
    h1 = _hero_now() or {}
    events = _log_since(off, "snd_chest_open")
    ok = (h1.get("pack", 0) > h0.get("pack", 0) or h1.get("gold", 0) > h0.get("gold", 0)
          or bool(events))
    return say("open_chest", "PASS" if ok else "FAIL",
               "pack %s->%s gold %s->%s %s events=%s"
               % (h0.get("pack", 0), h1.get("pack", 0), h0.get("gold", 0), h1.get("gold", 0), _prompt_of(obj),
                  events[-2:])) and ok


def pick_up(obj):
    """Move: stand at a loot pile, press E (a second time if nothing changed),
    check that the pack or the gold grew."""
    off = _log_offset()  # T008: first line of the step
    h0 = _hero_now() or {}
    pack0, gold0 = h0.get("pack", 0), h0.get("gold", 0)
    # PickUpGround refuses a dead character (DDGameStore_World.cpp), so say so plainly.
    if h0.get("hp") is not None and h0.get("hp") <= 0:
        return say("pick_up", "FAIL", "hero is dead (hp %s); PickUpGround refuses dead characters"
                   % h0.get("hp")) and False
    yield from stand_in_front(obj, 120.0)
    yield 0.3
    key("E", 0.2)
    yield 1.5
    h1 = _hero_now() or {}
    if h1.get("pack", 0) <= pack0 and h1.get("gold", 0) <= gold0:
        key("E", 0.2)
        yield 1.5
        h1 = _hero_now() or {}
    pack1, gold1 = h1.get("pack", 0), h1.get("gold", 0)
    ok = pack1 > pack0 or gold1 > gold0
    events = _log_since(off, "DDEVENT")
    return say("pick_up", "PASS" if ok else "FAIL",
               "pack %s->%s gold %s->%s %s events=%s"
               % (pack0, pack1, gold0, gold1, _prompt_of(obj), events[-3:])) and ok


# ---------------------------------------------------------------- fight


def _monster_id(c):
    mid = ret(call(c, "get_monster_id"))
    if mid is None:
        try:
            mid = c.get_editor_property("monster_id")
        except Exception:  # noqa: BLE001
            mid = None
    return mid


def fight_until_done(obj, limit=60.0):
    """Move: swing at a creature until one side falls (monster dead or hero dead)."""
    off = _log_offset()  # T008: first line of the step, before the stand-in
    s = store()
    mid = _monster_id(obj)
    # IsMonsterDead takes the SPOT id (e.g. fig_enc_mess_1_2), not the model id (mon_1).
    spot = ret(call(obj, "get_spot_id"))
    hp0 = (_hero_now() or {}).get("hp")
    if hp0 is not None and hp0 <= 0:
        return say("fight %s" % mid, "FAIL", "hero already at %s hp before the first swing" % hp0) and False
    # Knife reach_cm is 200 (items.json); creature melee reach is 150. Stand at 120
    # so both the hero's swing and the creature reach the other.
    stand_at(obj, 120.0)
    yield 0.4
    waited = 0.0
    swings = 0
    trail = []                      # (seconds, hero hp, distance to creature) every swing
    while waited < limit:
        dead = ret(call(obj, "is_dead")) is True
        if spot is not None and ret(call(s, "is_monster_dead", spot)) is True:
            dead = True
        if dead:
            events = _log_since(off, "DDEVENT")
            return say("fight %s" % mid, "PASS",
                       "creature fell after %.1f s, %d swings; hp %s->%s; trail %s; events=%s"
                       % (waited, swings, hp0, (_hero_now() or {}).get("hp"), trail[-6:],
                          events[-3:])) and True
        h = _hero_now() or {}
        d = dist2(obj.get_actor_location(), pawn().get_actor_location()) if pawn() is not None else None
        trail.append((round(waited), h.get("hp"), round(d) if d is not None else None))
        if h.get("hp") is not None and h.get("hp") <= 0:
            events = _log_since(off, "DDEVENT")
            return say("fight %s" % mid, "FAIL",
                       "hero fell first after %d swings; hp %s->%s; trail %s; events=%s"
                       % (swings, hp0, h.get("hp"), trail[-6:], events[-3:])) and False
        if d is not None and d > 300.0:
            stand_at(obj, 120.0)
        key("LeftMouseButton", 0.3)
        swings += 1
        yield 0.8
        waited += 1.1
    events = _log_since(off, "DDEVENT")
    return say("fight %s" % mid, "FAIL",
               "still standing after %.0f s, %d swings; trail %s; events=%s"
               % (limit, swings, trail[-6:], events[-3:])) and False


# ---------------------------------------------------------------- trade and gear


def _gold_pack(h):
    return (h or {}).get("gold"), (h or {}).get("pack")


def buy_item(item_id):
    """Move: buy one item from the shop (store route; gold must drop, pack must grow)."""
    s = store()
    g0, p0 = _gold_pack(_hero_now())
    ok, msg = call(s, "shop_buy", HERO["id"], item_id)
    yield 0.6
    g1, p1 = _gold_pack(_hero_now())
    ok = bool(ok and _flag(msg) and p1 is not None and p1 > (p0 or 0))
    return say("buy_item %s" % item_id, "PASS" if ok else "FAIL",
               "gold %s->%s pack %s->%s (%s)" % (g0, g1, p0, p1, msg)) and ok


def sell_item(pack_index):
    """Move: sell one pack slot to the shop; gold must rise or pack shrink."""
    s = store()
    g0, p0 = _gold_pack(_hero_now())
    ok, msg = call(s, "shop_sell", HERO["id"], pack_index)
    yield 0.6
    g1, p1 = _gold_pack(_hero_now())
    ok = bool(ok and ((g1 or 0) > (g0 or 0) or (p1 or 0) < (p0 or 0)))
    return say("sell_item %s" % pack_index, "PASS" if ok else "FAIL",
               "gold %s->%s pack %s->%s (%s)" % (g0, g1, p0, p1, msg)) and ok


def _gear_text():
    """Text of the hero's pack and worn slots, for the wear_item row."""
    c = ret(call(store(), "get_character", HERO["id"]))
    if c is None:
        return "no hero"
    pack = ["%s x%s" % (s.get_editor_property("id"), s.get_editor_property("count"))
            for s in c.get_editor_property("pack")]
    eq = c.get_editor_property("equipment")
    worn = {k: str(eq.get_editor_property(k).get_editor_property("id"))
            for k in ("weapon", "shield", "helmet", "armor")}
    return "pack=[%s] worn=%s" % (", ".join(pack), worn)


def pack_index_of(item_id):
    """Pack slot holding item_id, or None. Use this instead of a fixed slot number."""
    c = ret(call(store(), "get_character", HERO["id"]))
    if c is None:
        return None
    for i, st in enumerate(c.get_editor_property("pack")):
        if str(st.get_editor_property("id")) == str(item_id):
            return i
    return None


def wear_item(pack_index):
    """Move: equip one pack slot; the equipment must change."""
    s = store()
    before = _gear_text()
    ok, msg = call(s, "equip_item", HERO["id"], pack_index)
    yield 0.4
    after = _gear_text()
    ok = bool(ok and _flag(msg) and before != after)
    return say("wear_item %s" % pack_index, "PASS" if ok else "FAIL",
               "equip %s | before %s | after %s" % (msg, before, after)) and ok


# ---------------------------------------------------------------- stairs and rest


def _doorways(to_map):
    """Scene doorways in this level whose ToMap is to_map ('town' or 'dungeon')."""
    out = []
    for d in find_all("DDSceneDoorway"):
        v = ret(call(d, "get_editor_property", "ToMap"))
        if v is not None and str(v).lower() == to_map:
            out.append(d)
    return out


def _doorway_list():
    """Every scene doorway in this level with its ToMap and place (for FAIL rows)."""
    rows = []
    for d in find_all("DDSceneDoorway"):
        v = ret(call(d, "get_editor_property", "ToMap"))
        rows.append("%s to=%s at %s" % (d.get_name(), v, d.get_actor_location()))
    return "; ".join(rows) or "none"


def _walk_through(to_map, want_place, name):
    """Walk the pawn into the doorway's trigger box; the level then changes.

    The doorway is a walk-through trigger (not an E prompt), so the pawn is
    placed at the doorway's centre, where the trigger overlaps it.
    PASS only if the hero was NOT already at want_place when the walk began
    and reads want_place once it ends (no false pass from standing still).
    """
    start = str((_hero_now() or {}).get("place", "")).upper()
    was_there = want_place.upper() in start
    hits = _doorways(to_map)
    p = pawn()
    if not hits or p is None:
        return say(name, "FAIL", "no doorway to %s in this level; start place %s; doorways: %s"
                   % (to_map, start, _doorway_list())) and False
    dw = nearest(hits, p.get_actor_location())
    loc = dw.get_actor_location()
    dw_name = dw.get_name()  # read before the level changes: the doorway is destroyed by then (T008 fix)
    p.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z), False, False)
    h = {}
    for _ in range(24):          # up to 12 s for the fade and level change
        yield 0.5
        h = _hero_now() or {}
        if want_place.upper() in str(h.get("place", "")).upper():
            break
    ok = want_place.upper() in str(h.get("place", "")).upper() and not was_there
    return say(name, "PASS" if ok else "FAIL",
               "start place %s; doorway %s at %s; place now %s (wanted %s)%s"
               % (start, dw_name, loc, h.get("place"), want_place,
                  "" if not was_there else "; hero was already there, nothing walked")) and ok


def go_down():
    """Move: walk through the dungeon doorway from town; place must read Dungeon."""
    ok = yield from _walk_through("dungeon", "Dungeon", "go_down")
    return ok


def go_up():
    """Move: walk through the town doorway from the dungeon; place must read Town."""
    ok = yield from _walk_through("town", "Town", "go_up")
    return ok


def rest_at_inn():
    """Move: rest in town; the day must go up by one."""
    s = store()
    d0 = (_hero_now() or {}).get("day")
    ok, msg = call(s, "inn_rest", HERO["id"])
    yield 1.0
    d1 = (_hero_now() or {}).get("day")
    ok = bool(ok and d0 is not None and d1 is not None and d1 == d0 + 1)
    return say("rest_at_inn", "PASS" if ok else "FAIL",
               "day %s->%s (%s)" % (d0, d1, msg)) and ok


# ---------------------------------------------------------------- save and load


def save_game(n=1):
    """Move: save to slot n (debug_save)."""
    s = store()
    ok, msg = call(s, "debug_save", n)
    yield 0.8
    return say("save_game %s" % n, "PASS" if ok else "FAIL", "debug_save: %s" % msg) and ok


def load_game(n=1):
    """Move: load slot n back for the current game; checks the call worked."""
    s = store()
    g = ret(call(s, "get_current_game"))
    gid = g.get_editor_property("id") if g is not None else None
    ok, msg = call(s, "debug_load", gid, n)
    yield 1.5
    ok = bool(ok and _flag(msg))
    if ok:
        # the menu's load route places the active hero (RouteAfterLoad -> ApplyActiveCharacter); so does this
        placed, pmsg = apply_active()
        yield 0.6
        ok = placed
        msg = "%s; %s" % (msg, "placed by ApplyActiveCharacter" if placed else "placement failed: " + pmsg)
    return say("load_game %s" % n, "PASS" if ok else "FAIL", "debug_load: %s" % msg) and ok
