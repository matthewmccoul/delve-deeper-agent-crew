# T006 fin door shots (T006 brief item 4): in the mine (DemoLevel), eye 170 cm above floor top (eye height 160 cm).
# From the entrance room centre (town_entrance, 5600, 0) it takes one picture toward each door that opens off that room
# (e01 to sewer_grate, e02 to entry_hall, from floor1_map.json): fin_entry_doors_1.png and fin_entry_doors_2.png. It also
# takes fin_entry_doors_3.png toward the open doorway to town (5600, -350; no door actor). Then it stands within focus
# reach of the locked door e08, checks that the player's focus is e08's marker, reads its prompt text and takes
# fin_door_actions.png. Writes Tests/t006_door_shots_fin_result.txt and PNGs to Saved/Screenshots/T006/.
# Not checked here: whether a door hovers or stands wrong (the pictures are for that), and any E or R key press.
# Full-height walls are the rule for every judgement of these pictures; the short test walls are a test setting only.
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_door_shots_fin_result.txt")
DUNGEON = "DemoLevel"
DUNGEON_ASSET = "/Game/Maps/DemoLevel"
GUARD_WALL_S = 36.0                          # stop and write the result before the wrapper's 45 s hold closes the editor
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 170.0                                # floor top 10 + 160 cm eye height
PAWN_Z = 98.0                                # capsule half-height 88 on floor top 10
DOOR_MID_Z = 105.0                           # a door is about 210 cm tall; aim at its middle
ENTRANCE_XY = (5600.0, 0.0)                  # town_entrance cell (2, 0), the arrival spot
DOORWAY_TOWN = (5600.0, -350.0)              # the open doorway to town (dungeon_layout doorway_town)
ENTRANCE_DOOR_IDS = ["e01", "e02"]           # the two doors whose "from" is town_entrance in floor1_map.json
LOCKED_ID = "e08"                            # a locked door (door_locked) for the prompt picture
FOCUS_STAND_CM = (150.0, 80.0)               # inside the 280 cm focus reach (PROPOSAL); 80 cm is the fallback

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "handle": None, "done": False, "t0_wall": 0.0,
         "game_t": 0.0, "busy": False}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T006F] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006F] " + str(msg))
    write_result()


def check(label, ok, detail=""):
    checks.append((label, bool(ok)))
    say("CHECK %s: %s %s" % (label, "PASS" if ok else "FAIL", detail))


def get_world():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception:
        return unreal.EditorLevelLibrary.get_game_world()


def map_name(world):
    try:
        return str(world.get_name()) if world else ""
    except Exception:
        return ""


def get_pawn(world):
    if world is None:
        return None
    try:
        return unreal.GameplayStatics.get_player_pawn(world, 0)
    except Exception:
        return None


def class_name(actor):
    try:
        return actor.get_class().get_name()
    except Exception:
        return ""


def actors_exact(world, name):
    out = []
    if world is None:
        return out
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if class_name(a) == name:
            out.append(a)
    return out


def actors_named(world, suffix):
    out = []
    if world is None:
        return out
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if class_name(a).endswith(suffix):
            out.append(a)
    return out


def xyz(a):
    loc = a.get_actor_location()
    return (loc.x, loc.y, loc.z)


def dist2d(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def marker_for(door, markers):
    # The marker that carries the door's id (door_e08 -> marker e08); the nearest marker within 300 cm otherwise.
    did = str(door.get_door_id())
    for m in markers:
        if str(m.get_demo_id()) == did:
            return m, "by id"
    best, best_d = None, 1e12
    for m in markers:
        d = dist2d(xyz(m), xyz(door))
        if d < best_d:
            best, best_d = m, d
    if best is not None and best_d < 300.0:
        return best, "by place %.0f cm" % best_d
    return None, ""


def aim(src, tgt):
    # Unreal rotator: yaw turns about Z; a positive pitch points the nose down.
    dx = tgt[0] - src[0]
    dy = tgt[1] - src[1]
    dz = tgt[2] - src[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = -math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return yaw, pitch


def place(x, y, yaw, pitch):
    # Pawn on the floor at (x, y), looking along yaw and pitch, eye at EYE_Z.
    world = get_world()
    pawn = get_pawn(world)
    if pawn is None:
        return False
    pawn.set_actor_location(unreal.Vector(x, y, PAWN_Z), False, True)
    pawn.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), True)
    pc = unreal.GameplayStatics.get_player_controller(world, 0)
    if pc is not None:
        pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    cam = pawn.get_component_by_class(unreal.CameraComponent)
    if cam is not None:
        cam.set_relative_location(unreal.Vector(0.0, 0.0, EYE_Z - PAWN_Z), False, True)
    return True


def pawn_focus():
    pawn = get_pawn(get_world())
    if pawn is None:
        return None
    try:
        return pawn.get_focus()
    except Exception:
        say("get_focus is not reachable from Python:\n" + traceback.format_exc())
        return None


def shot_dir():
    try:
        saved = str(unreal.Paths.project_saved_dir())
    except Exception:
        saved = os.path.join(os.path.dirname(HERE), "Saved") + os.sep
    return os.path.join(saved, "Screenshots", "T006")


def shot_path(name):
    d = shot_dir()
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, name)


def file_ready(path):
    def fn():
        try:
            return os.path.isfile(path) and os.path.getsize(path) > 0
        except Exception:
            return False
    return fn


def shot_and_wait(name):
    path = shot_path(name)
    unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    say("SHOT %s requested -> %s" % (name, path))
    yield ("until", file_ready(path), 6.0)
    yield ("wait", 0.5)
    check("picture %s written" % name, file_ready(path)(), path)


def stand_for_focus(marker, label):
    # Try a spot in front of the marker, then behind it, at each focus distance, until the player's focus is that marker.
    fwd = marker.get_actor_forward_vector()
    p = xyz(marker)
    fo = None
    for dist in FOCUS_STAND_CM:
        for sign in (1.0, -1.0):
            sx = p[0] + sign * dist * fwd.x
            sy = p[1] + sign * dist * fwd.y
            yaw, pitch = aim((sx, sy, EYE_Z), (p[0], p[1], DOOR_MID_Z))
            place(sx, sy, yaw, pitch)
            say("%s: stood at (%.0f, %.0f), %.0f cm from the marker, yaw %.1f pitch %.1f"
                % (label, sx, sy, dist, yaw, pitch))
            yield ("wait", 0.6)
            fo = pawn_focus()
            if fo is not None and fo.get_name() == marker.get_name():
                return True
    check("%s: focus is its marker" % label, False,
          "focus %s" % (fo.get_name() if fo is not None else "none"))
    return False


def script():
    yield ("wait", 2.0)
    world = get_world()
    name = map_name(world)
    say("START map %s" % name)
    check("starts in DemoLevel", DUNGEON in name, "map %s" % name)

    doors = {}
    for d in actors_named(world, "DDFloorDoor"):
        doors[str(d.get_door_id())] = d
    say("floor doors found: %d" % len(doors))

    # 1. Entrance room: a picture from its centre toward each door that opens off it.
    yield ("wait", 1.0)
    for idx, did in enumerate(ENTRANCE_DOOR_IDS, start=1):
        d = doors.get(did)
        if d is None:
            check("entrance door %s is found" % did, False)
            continue
        dl = d.get_actor_location()
        say("entrance door %s live at (%.0f, %.0f, %.0f), %.0f cm from the room centre"
            % (did, dl.x, dl.y, dl.z, dist2d((dl.x, dl.y), ENTRANCE_XY)))
        check("entrance door %s is found" % did, True)
        yaw, pitch = aim((ENTRANCE_XY[0], ENTRANCE_XY[1], EYE_Z), (dl.x, dl.y, DOOR_MID_Z))
        place(ENTRANCE_XY[0], ENTRANCE_XY[1], yaw, pitch)
        say("entrance room view toward %s: yaw %.1f pitch %.1f" % (did, yaw, pitch))
        yield ("wait", 1.2)
        yield from shot_and_wait("fin_entry_doors_%d.png" % idx)

    yaw, pitch = aim((ENTRANCE_XY[0], ENTRANCE_XY[1], EYE_Z), (DOORWAY_TOWN[0], DOORWAY_TOWN[1], DOOR_MID_Z))
    place(ENTRANCE_XY[0], ENTRANCE_XY[1], yaw, pitch)
    say("entrance room view toward the doorway to town: yaw %.1f pitch %.1f" % (yaw, pitch))
    yield ("wait", 1.2)
    yield from shot_and_wait("fin_entry_doors_%d.png" % (len(ENTRANCE_DOOR_IDS) + 1))

    # 2. Locked door prompt: stand within focus reach of its marker, read the prompt, take the picture.
    locked = doors.get(LOCKED_ID)
    check("locked door %s is found" % LOCKED_ID, locked is not None)
    if locked is not None:
        markers = actors_exact(world, "DDDemoInteractable")
        m, how = marker_for(locked, markers)
        check("locked door %s has its marker" % LOCKED_ID, m is not None, how)
        if m is not None:
            label = "prompt at locked door %s" % LOCKED_ID
            ok = yield from stand_for_focus(m, label)
            prompt = str(m.get_prompt_text())
            say("PROMPT at %s: '%s'" % (LOCKED_ID, prompt))
            check("%s: focus is its marker and a prompt is set" % label, ok and bool(prompt),
                  "prompt '%s'" % prompt)
            yield ("wait", 1.5)
            yield from shot_and_wait("fin_door_actions.png")

    say("END map %s" % map_name(get_world()))


def run_ready(cur):
    if cur is None:
        return True
    if cur[0] == "wait":
        return state["elapsed"] >= cur[1]
    if cur[0] == "until":
        try:
            ok = bool(cur[1]())
        except Exception:
            ok = False
        return ok or state["elapsed"] >= cur[2]
    return True


def finish():
    if state["done"]:
        return
    state["done"] = True
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    except Exception as e:
        say("could not end play: %s" % e)
    if state["handle"] is not None:
        try:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        except Exception as e:
            say("could not unregister the tick: %s" % e)
        state["handle"] = None
    passed = len(checks) > 0 and all(ok for _, ok in checks)
    say("CHECKS: %d of %d passed" % (len([c for c in checks if c[1]]), len(checks)))
    say("T006 DOOR SHOTS FIN: %s" % ("PASS" if passed else "FAIL"))
    write_result()


def tick(delta_seconds):
    # Screenshots pump the Slate tick again; a re-entrant call is skipped.
    if state["done"] or state["busy"]:
        return
    state["busy"] = True
    try:
        tick_inner(delta_seconds)
    finally:
        state["busy"] = False


def tick_inner(delta_seconds):
    if state["done"]:
        return
    try:
        if time.monotonic() - state["t0_wall"] > GUARD_WALL_S:
            say("GUARD: wall-clock limit reached (game clock %.2f s)" % state["game_t"])
            check("finished within the wall-clock guard", False)
            finish()
            return
        dt = float(delta_seconds)
        state["game_t"] += dt
        if state["cur"] is not None:
            state["elapsed"] += dt
            if not run_ready(state["cur"]):
                return
            state["cur"] = None
        cur = next(state["gen"])
        state["cur"] = cur
        state["elapsed"] = 0.0
    except StopIteration:
        finish()
    except Exception:
        say("ERROR (game clock %.2f s):\n%s" % (state["game_t"], traceback.format_exc()))
        check("no script error", False)
        finish()


def main():
    try:
        if os.path.isfile(OUT):
            os.remove(OUT)
    except Exception as ex:
        unreal.log("[T006F] could not remove the old result: %s" % ex)
    state["gen"] = script()
    state["t0_wall"] = time.monotonic()
    try:
        les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        loaded = les.load_level(DUNGEON_ASSET)
        say("load DemoLevel for play: %s" % ("ok" if loaded else "returned False"))
    except Exception:
        say("could not load DemoLevel:\n" + traceback.format_exc())
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the door shots script runs")


main()
