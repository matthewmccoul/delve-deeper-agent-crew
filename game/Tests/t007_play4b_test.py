# T007 play 4b (QA tester, task T007-qa-play-4c).
# Mend 2 (2026-12-24, the one mend the 4c brief allows; runs 1 and 2 used the script before this mend):
#   - Door getters: get_door_id, get_kind_text, is_target_open (UFUNCTIONs in DDFloorDoor.h). Python can call only
#     UFUNCTION-marked members in snake_case; the CamelCase names failed on every door.
#   - Plates, creatures and search stones have no UFUNCTION getters (DDTraps.h, DDSceneCreature.h, DDSearch.h).
#     They are named by actor name and location; their state reads are written NOT RUN with the reason.
#   - The IsDead filter on creatures is removed (it removed every creature).
#   - No search stone exists before a find (stones spawn on a find), so the search spot is the hidden.json
#     position of an unfound place (hid_01), a data position, not an actor.
#   - traps.json holds one trap (trap_02): the second plate step is NOT RUN with that reason.
#   - If the play world has no active character, the store gets a game and a character (as t007_play4_test.py).
#   - tick() has the busy re-entrancy guard (the picture call re-entered the tick); shot() waits for the file.
# Steps (brief T007-qa-play-4b): 1 locked door (E, R, pick, break); 2 hidden find (F x10 at 4 m from the search
#   spot and from the secret door); 3 trap plate (walk onto it; second plate with E if there is one); 4 monster
#   (position, 8 s, position). Results: Tests/t007_play4b_result.txt (also in the editor log as [play4b] lines).
# Pictures: Saved/Screenshots/T007/play4b_*.png. Key and click results: dd.key / dd.click lines in the editor log.
import os
import math
import time
import traceback

import unreal

os.environ["DD_HOLD_SECONDS"] = "240"

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_play4b_result.txt")
SHOTS = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "Screenshots", "T007")
TORCH = "torch_dark"
SEED = 7004
PNG_SIG = b"\x89PNG\r\n\x1a\n"
CHOICES_HOLD = 25.0
SEARCH_SPOT_NAME = "hid_01"
SEARCH_SPOT = unreal.Vector(4575.0, 175.0, 120.0)   # hidden.json, unfound place, data position
rows = []
state = {"gen": None, "wait": 0.0, "age": 0.0, "busy": False, "handle": None, "finished": False}


def say(row, status, text):
    rows.append("%s | %s | %s" % (row, status, text))
    unreal.log("[play4b] %s %s %s" % (row, status, text))
    with open(RESULT, "w") as f:
        f.write("\n".join(rows) + "\n")


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def ready():
    try:
        return world() is not None and unreal.GameplayStatics.get_player_pawn(world(), 0) is not None
    except Exception:
        return False


def cmd(text):
    unreal.SystemLibrary.execute_console_command(world(), text)
    unreal.log("[play4b] cmd " + text)


def key(k, secs=0.1):
    cmd("dd.key %s %s" % (k, secs))


def click(text):
    cmd("dd.click " + text)


def pawn():
    return unreal.GameplayStatics.get_player_pawn(world(), 0)


def store():
    if world() is None:
        return None
    return next((x for x in unreal.ObjectIterator(unreal.DDGameStore)
                 if not x.get_name().startswith("Default__")), None)


def find(suffix):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if suffix in a.get_class().get_name():
            out.append(a)
    return out


def call(obj, fn, *args):
    # (True, value) or (False, error text). The error text is never read as a value.
    try:
        return True, getattr(obj, fn)(*args)
    except Exception as e:
        return False, "call %s failed: %s" % (fn, str(e)[:120])


def ret(r):
    if isinstance(r, tuple):
        return r[0] if r else None
    return r


def dist2(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def nearest(objs, p):
    return min(objs, key=lambda a: dist2(a.get_actor_location(), p)) if objs else None


def stand_at(obj, d):
    # Stands d cm from the object, on whichever side is nearer to the pawn, facing the object.
    p = pawn()
    here = p.get_actor_location()
    loc = obj.get_actor_location()
    fwd = obj.get_actor_forward_vector()
    c1 = unreal.Vector(loc.x - fwd.x * d, loc.y - fwd.y * d, here.z)
    c2 = unreal.Vector(loc.x + fwd.x * d, loc.y + fwd.y * d, here.z)
    c = c1 if dist2(c1, here) <= dist2(c2, here) else c2
    p.set_actor_location(c, False, True)
    yaw = math.degrees(math.atan2(loc.y - c.y, loc.x - c.x))
    unreal.GameplayStatics.get_player_controller(world(), 0).set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return c


def stand_at_point(loc, d):
    # Same as stand_at, for a plain position (a hidden.json data position has no actor).
    p = pawn()
    here = p.get_actor_location()
    vx, vy = here.x - loc.x, here.y - loc.y
    n = math.hypot(vx, vy) or 1.0
    c = unreal.Vector(loc.x + vx / n * d, loc.y + vy / n * d, here.z)
    p.set_actor_location(c, False, True)
    yaw = math.degrees(math.atan2(loc.y - c.y, loc.x - c.x))
    unreal.GameplayStatics.get_player_controller(world(), 0).set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return c


def shot(label):
    # Takes the picture, then waits (yielding) until the file is written and stops growing.
    os.makedirs(SHOTS, exist_ok=True)
    path = os.path.join(SHOTS, "play4b_%s.png" % label)
    if os.path.exists(path):
        os.remove(path)
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, path)
    t0 = time.time()
    last, stable = -1, 0
    while time.time() - t0 < 20.0:
        yield 0.5
        size = os.path.getsize(path) if os.path.exists(path) else -1
        stable = stable + 1 if (size > 0 and size == last) else 0
        last = size
        if stable >= 2:
            break
    ok = os.path.exists(path) and os.path.getsize(path) > 0
    if ok:
        with open(path, "rb") as f:
            ok = f.read(8) == PNG_SIG
    say("PIC-" + label, "PASS" if ok else "FAIL", "picture %s (%s)" % (path, "PNG" if ok else "not written"))


def close_pages(why):
    key("Escape", 0.1)
    say("PAGES", "INFO", "Escape pressed to close any open page before %s" % why)


def door_info(d):
    _, did = call(d, "get_door_id")
    _, kind = call(d, "get_kind_text")
    return str(did), str(kind)


def setup_character():
    # The play world may have no game or character. If it has none, make one as t007_play4_test.py does.
    s = None
    t0 = time.time()
    while s is None and time.time() - t0 < 20.0:
        yield 0.2
        s = store()
    if s is None:
        say("SETUP", "FAIL", "no DDGameStore in the play world within 20 s")
        return None, ""
    cid = str(s.get_active_character_id())
    if cid:
        say("SETUP", "INFO", "active character %s already in the play world; no game made" % cid)
        return s, cid
    okn, rn = call(s, "new_game", "Play4b Test")
    s.set_seed(SEED)
    cok, rc = call(s, "new_character", "Pip", "f", look("body_f", "face_2", "hair_2"),
                   unreal.DDAlign.NEUTRAL, "thief", stats_for("thief"))
    cid = str(s.get_active_character_id())
    say("SETUP", "INFO" if cid else "FAIL",
        "play world had no active character: new_game ok=%s ret=%s; new_character ok=%s ret=%s; active id now '%s'"
        % (okn, ret(rn), cok, ret(rc), cid))
    yield 0.3
    return s, cid


def look(body, face, hair):
    a = unreal.DDAppearance()
    a.body, a.face, a.hair, a.clothes = body, face, hair, "clothes_1"
    a.skin_tone, a.hair_colour, a.cloth_colour = 0, 0, 0
    return a


def stats_for(cls):
    st = unreal.DDStats()
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        st.set_editor_property(k, 14 if (cls == "thief" and k == "dex") or (cls != "thief" and k == "str") else 9)
    return st


def light_torch(s, cid):
    # The hero needs a lit torch for any dungeon picture: one torch from the store into the pack, then T lights it.
    if not s or not cid:
        say("TORCH", "NOT RUN", "no store or active character after setup; no torch given; dungeon pictures may be dark")
        return
    okc, rc = call(s, "add_item", cid, TORCH, 1)
    say("TORCH-give", "INFO", "store add_item %s x1 for active character %s: ok=%s ret=%s" % (TORCH, cid, okc, ret(rc)))
    key("T", 0.1)
    say("TORCH-light", "INFO", "pressed T to light the torch; lit state is judged from the dungeon pictures only")


def walk_onto(plate, tid):
    # Stands 3 m in front of the plate, facing it, and holds W until the pawn is within 1.2 m of it.
    stand_at(plate, 300.0)
    yield 0.5
    reached = False
    for i in range(4):
        key("W", 0.6)
        yield 0.8
        d = dist2(pawn().get_actor_location(), plate.get_actor_location())
        say("TRAP-01-walk-%d" % (i + 1), "INFO", "held W 0.6 s; %.0f cm from %s" % (d, tid))
        if d < 120.0:
            reached = True
            break
    if not reached:
        p = pawn()
        pl = plate.get_actor_location()
        p.set_actor_location(unreal.Vector(pl.x, pl.y, p.get_actor_location().z), False, True)
        say("TRAP-01-walk", "INFO", "walk did not reach %s; pawn placed on it (teleport, logged as such)" % tid)
    else:
        say("TRAP-01-walk", "INFO", "walked onto %s" % tid)
    yield 0.3


def steps():
    s, cid = yield from setup_character()
    doors = find("DDFloorDoor")
    stones = find("DDSearchStone")
    plates = find("DDTrapPlate")
    crs = find("DDSceneCreature")
    say("INV", "INFO", "doors=%d search_stones=%d trap_plates=%d creatures=%d (creatures not filtered by alive: IsDead has no UFUNCTION)"
        % (len(doors), len(stones), len(plates), len(crs)))
    for d in doors:
        did, kind = door_info(d)
        loc = d.get_actor_location()
        say("INV-door", "INFO", "%s kind=%s at (%.0f, %.0f, %.0f)" % (did, kind, loc.x, loc.y, loc.z))
    for st in stones:
        loc = st.get_actor_location()
        say("INV-stone", "INFO", "%s at (%.0f, %.0f, %.0f)" % (st.get_name(), loc.x, loc.y, loc.z))
    for pl in plates:
        loc = pl.get_actor_location()
        say("INV-plate", "INFO", "%s at (%.0f, %.0f, %.0f)" % (pl.get_name(), loc.x, loc.y, loc.z))
    light_torch(s, cid)
    yield 1.0
    P = pawn().get_actor_location()

    # ---- Step 1: locked door
    locked = [d for d in doors if door_info(d)[1] == "locked"]
    door = nearest(locked, P)
    if door is None:
        say("DOOR", "NOT RUN", "no locked door found by class")
    else:
        did = door_info(door)[0]
        stand_at(door, 150.0)
        yield 0.5
        key("E")
        yield 1.5
        say("DOOR-E", "INFO", "pressed E at %s (1.5 m, facing it)" % did)
        yield from shot("locked_choices")
        say("DOOR-HOLD", "INFO", "choices page held open %.0f s for the editor-window picture" % CHOICES_HOLD)
        yield CHOICES_HOLD
        key("R")
        yield 1.0
        say("DOOR-R", "INFO", "pressed R (other ways)")
        click("pick")
        yield 4.0
        ok, op = call(door, "is_target_open")
        opened = ok and bool(op)
        say("DOOR-PICK", "INFO", "clicked 'pick'; is_target_open=%s (call ok=%s)" % (op, ok))
        if not opened:
            click("break")
            yield 6.0
            ok, op = call(door, "is_target_open")
            opened = ok and bool(op)
            say("DOOR-BREAK", "INFO", "clicked 'break'; is_target_open=%s (call ok=%s)" % (op, ok))
        say("DOOR", "INFO", "%s open after pick/break attempts: %s" % (did, opened))
        close_pages("the next picture")
        yield 1.0

    # ---- Step 2: hidden find (F x10 at 4 m)
    stand_at_point(SEARCH_SPOT, 400.0)
    yield 0.5
    for i in range(10):
        key("F")
        yield 1.2
    say("SEARCH-spot", "INFO", "pressed F x10 at 4 m from %s, a hidden.json data position (4575, 175, 120); no search stone "
        "exists before a find, so this is a key-press test at a data position; read dd.key lines and the picture" % SEARCH_SPOT_NAME)
    close_pages("the found-thing picture")
    yield 1.0
    yield from shot("found_hidden")
    yield 1.5
    sec = nearest([d for d in doors if door_info(d)[1] == "secret"], pawn().get_actor_location())
    if sec is None:
        say("SEARCH-secret", "NOT RUN", "no secret door found by class")
    else:
        sid = door_info(sec)[0]
        stand_at(sec, 400.0)
        yield 0.5
        for i in range(10):
            key("F")
            yield 1.2
        say("SEARCH-secret", "INFO", "pressed F x10 at 4 m from secret door %s" % sid)
        close_pages("the next step")
        yield 1.0

    # ---- Step 3: trap plates
    P = pawn().get_actor_location()
    plate1 = nearest(plates, P)
    if plate1 is None:
        say("TRAP", "NOT RUN", "no trap plate found by class")
    else:
        tid = plate1.get_name()
        loc = plate1.get_actor_location()
        say("TRAP-01-before", "INFO", "plate %s at (%.0f, %.0f, %.0f)" % (tid, loc.x, loc.y, loc.z))
        say("TRAP-01-state", "NOT RUN", "armed and noticed are not readable from Python (IsArmed, IsNoticed have no UFUNCTION); read the log and picture")
        yield from walk_onto(plate1, tid)
        yield from shot("trap_going_off")
        yield 1.5
        say("TRAP-01-after", "INFO", "walked onto %s; read dd.key and hit lines in the log" % tid)
        close_pages("the second plate")
        yield 1.0
        if len(plates) < 2:
            say("TRAP-02", "NOT RUN", "only one trap plate exists in this build (traps.json holds one trap, trap_02); "
                "the second plate with E cannot be tested")
        else:
            rest = [pl2 for pl2 in plates if pl2 != plate1]
            plate2 = nearest(rest, pawn().get_actor_location())
            tid2 = plate2.get_name()
            stand_at(plate2, 150.0)
            yield 0.5
            say("TRAP-02-before", "INFO", "%s; standing 1.5 m in front; noticed not readable from Python" % tid2)
            key("E")
            yield 1.5
            say("TRAP-02-E", "INFO", "pressed E (disarm key per help page, to be confirmed); armed not readable from Python")

    # ---- Step 4: monster that has not seen the player
    P = pawn().get_actor_location()
    mon = nearest(crs, P)
    if mon is None:
        say("MON", "NOT RUN", "no creature found by class")
    else:
        mid = mon.get_name()
        a = mon.get_actor_location()
        say("MON-t0", "INFO", "%s at (%.0f, %.0f, %.0f), %.0f cm from the pawn; dead or hostile not readable from Python"
            % (mid, a.x, a.y, a.z, dist2(a, P)))
        yield 8.0
        b = mon.get_actor_location()
        moved = math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2)
        say("MON-t8", "INFO", "%s at (%.0f, %.0f, %.0f); moved %.1f cm in 8 s" % (mid, b.x, b.y, b.z, moved))
        say("MON-unseen", "NOT RUN", "has-not-seen-the-player is not readable from Python (IsHostile has no UFUNCTION); judge from the log and pictures only")
    yield 0.5
    say("END", "INFO", "steps finished")


def tick(dt):
    if state["busy"]:
        return
    state["age"] += dt
    if state["age"] > 230.0:
        say("GUARD", "FAIL", "run passed 230 s; stopped")
        finish()
        return
    if state["wait"] > 0.0:
        state["wait"] -= dt
        return
    if state["gen"] is None:
        return
    state["busy"] = True
    try:
        state["wait"] = float(next(state["gen"]) or 0.0)
    except StopIteration:
        state["gen"] = None
        finish()
    except Exception:
        say("ERROR", "FAIL", traceback.format_exc().strip().splitlines()[-1][:300])
        finish()
    finally:
        state["busy"] = False


def finish():
    if state["finished"]:
        return
    state["finished"] = True
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    except Exception as e:
        unreal.log("[play4b] end play: " + str(e))


def wait_ready():
    for _ in range(200):
        if ready():
            return True
        yield 0.2
    return False


def main_steps():
    ok = yield from wait_ready()
    if not ok:
        say("START", "FAIL", "play world or pawn not ready in 40 s")
        return
    yield from steps()


def begin():
    sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    sub.load_level("/Game/Maps/DemoLevel")
    sub.editor_request_begin_play()
    state["gen"] = main_steps()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


begin()
