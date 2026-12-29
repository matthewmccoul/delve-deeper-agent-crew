# T004 review pictures (task T004-sw-pictures; author: development-software-engineer).
# Takes one picture for each item of brief item 1 (a) to (f), from the floor1_map_squares.json floor:
#   (a) the floor and its checker: from above (ceiling pieces hidden for that one picture only) and at eye height +110;
#   (b) the placed sites (npc_site, puzzle_clue, puzzle_controls) and, in play, the start platform and stepping stones;
#   (c) a wall (mess_hall south wall) and the wall above the e03 door (its lintel);
#   (d) a torch close up and from across the room;
#   (e) a ceiling from below (eye +110, looking up);
#   (f) the plain (e03), locked (e08), stuck (e13) and secret (e09) doors closed; the plain e03 door half open and open (play).
# WALLS: the wall height in this test setting is one-eighth of the reference. Every picture is judged with walls at full
# height (tops +410, ceiling on top, eye +110 inside the room). Walls seen from above are a test setting only.
# The script changes no game value, material, light, collision or mesh. It sets map_file on the level's floor actor (or on a
# floor actor it spawns), builds it, and does not save the level. Ceiling pieces are hidden for one picture and restored.
# ORDER: every edit-world actor the pictures need (doors, lintel, torch light) is looked up BEFORE play starts. Play
# (editor_request_begin_play / end_play) runs last, because the edit-world lookups returned nothing while the editor was in
# play mode (run 3). The wrapper's hold closes the editor (unreal_hold.py); this script does not quit the editor.
# Pictures go to Saved\Screenshots\T004\pictures\ under the project (the wrapper passes no folder to the script). The run
# folder copy is made after the run.
# Writes review_pictures_result.txt next to this script after every picture. Last line: DONE: <n> failure(s).
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "review_pictures_result.txt")
MAP = "floor1_map_squares.json"
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 110.0          # eye height (CD-16; the test value, not changed)
SETTLE_FRAMES = 3      # frames before each request
STABLE_FRAMES = 2      # frames the file size must hold
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
PLAY_READY_TIMEOUT_S = 15.0
PLAY_SETTLE_S = 2.0
PLAY_SETTLE_S_PIC = 1.0   # real seconds the play camera is held still before a play picture is requested
PLAY_AFTER_SHOT_S = 1.0   # real seconds held after a play picture is written, before the camera moves on
PLAY_END_TIMEOUT_S = 8.0
GATE_TIMEOUT_S = 4.0
DOOR_STANDOFF = 250.0  # picture camera this far from the door, on the viewer's side (SIMULATED placement)
DOOR_TRAVEL = 200.0    # full slide, from the door's Z (door_mech_test.py)
ABOVE_CAM = (1200.0, 2800.0, 5800.0)  # floor from above; SIMULATED framing of the ~2400 x 5600 floor
TORCH_GUESS = (683.33, 1281.0, 228.0)  # mess_hall south wall torch light: wall at y 1250 + 31 inward, z 228 (ddfloor_torches.cpp)
PNG_SIG = b"\x89PNG\r\n\x1a\n"
DOOR_IDS = ("e03", "e08", "e09", "e13")
# The room a picture of each door is taken from (grid node (x,y) -> world (800x, 800y); SIMULATED from the map).
DOOR_VIEWER = {
    "e03": (800.0, 1600.0),   # mess_hall (1,2); e03 joins entry_hall
    "e08": (800.0, 3200.0),   # smelter_hall (1,4); locked door to storeroom
    "e09": (800.0, 3200.0),   # smelter_hall (1,4); secret door to new_room
    "e13": (2400.0, 4000.0),  # toll_hall (3,5); stuck door from hidden_cache
}

lines = []
rows = []
fails = 0
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False}
ONCE = set()


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDPICS] " + str(msg))


def once(key, msg):
    if key not in ONCE:
        ONCE.add(key)
        log(msg)


def check(name, ok, detail=""):
    global fails
    if not ok:
        fails += 1
    log(("PASS " if ok else "FAIL ") + name + (("  | " + str(detail)) if detail != "" else ""))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines + ["", "PICTURES"] + rows) + "\n")
    except Exception as ex:
        unreal.log("[DDPICS] could not write %s: %s" % (OUT, ex))


def class_name(a):
    try:
        return str(a.get_class().get_name())
    except Exception:
        return ""


def tag_list(a):
    out = []
    try:
        for t in a.tags:
            out.append(str(t))
    except Exception:
        pass
    return out


def tag_value(a, prefix):
    for t in tag_list(a):
        if t.startswith(prefix):
            return t[len(prefix):]
    return None


def dd_type(a):
    return tag_value(a, "DDType:")


def dd_id(a):
    return tag_value(a, "DDId:")


def level_actors():
    try:
        return list(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())
    except Exception as ex:
        once("lvl", "INFO EditorActorSubsystem.get_all_level_actors failed (%s); using EditorLevelLibrary" % ex)
        return list(unreal.EditorLevelLibrary.get_all_level_actors())


def find_type(kind):
    return [a for a in level_actors() if dd_type(a) == kind]


def door_by_id(actors, door_id):
    for a in actors:
        if dd_type(a) == "door" and dd_id(a) == door_id:
            return a
    return None


def nearest(actors, p):
    best = None
    for a in actors:
        q = a.get_actor_location()
        d = math.sqrt((q.x - p[0]) ** 2 + (q.y - p[1]) ** 2 + (q.z - p[2]) ** 2)
        if best is None or d < best[0]:
            best = (d, a)
    return best


def aim(src, tgt):
    dx = tgt[0] - src[0]
    dy = tgt[1] - src[1]
    dz = tgt[2] - src[2]
    return math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))


def rot(pitch, yaw):
    r = unreal.Rotator()
    r.pitch = pitch
    r.yaw = yaw
    r.roll = 0.0
    return r


def camera_edit(loc, pitch, yaw):
    v = unreal.Vector(loc[0], loc[1], loc[2])
    try:
        ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        ues.set_level_viewport_camera_info(v, rot(pitch, yaw))
        return "UnrealEditorSubsystem.set_level_viewport_camera_info"
    except Exception as ex:
        once("cam", "INFO UnrealEditorSubsystem camera not used (%s); trying EditorLevelLibrary" % ex)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(v, rot(pitch, yaw))
    return "EditorLevelLibrary.set_level_viewport_camera_info"


def in_play():
    try:
        return bool(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
    except Exception:
        return None


def play_world():
    # Returns (label, world) for the play (PIE) world, only while the editor is in play. Run 4 showed the play world's
    # get_name() is 'DemoLevel' (its package is UEDPIE_0_DemoLevel), so the test is the editor's play state, not the name.
    if in_play() is False:
        return None, None
    for label, getter in (
        ("UnrealEditorSubsystem.get_game_world",
         lambda: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()),
        ("EditorLevelLibrary.get_game_world", lambda: unreal.EditorLevelLibrary.get_game_world()),
    ):
        try:
            w = getter()
        except Exception as ex:
            once("pw" + label, "INFO %s not used (%s)" % (label, ex))
            continue
        if w is None:
            once("pwnone" + label, "INFO %s returned None" % label)
            continue
        path = ""
        try:
            path = str(w.get_path_name())
        except Exception:
            pass
        once("pwpath" + label, "INFO %s returned world path '%s' (in play: %s)" % (label, path, in_play()))
        return label, w
    return None, None


def controller_pawn(pc):
    # PlayerController has no get_pawn() in this Python binding (run 5 diagnosis); read the pawn property instead.
    # Returns None when there is no pawn or the property cannot be read.
    for n in ("pawn", "Pawn"):
        try:
            return pc.get_editor_property(n)
        except Exception:
            pass
    return None


def play_pawn(world):
    # The play pawn: the player controller's pawn if there is one, else the DDDemoCharacter in the play world.
    pc = None
    try:
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
    except Exception as ex:
        once("pcx", "INFO get_player_controller failed (%s)" % ex)
    if pc is not None:
        pawn = controller_pawn(pc)
        if pawn is not None:
            return pc, pawn
    actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
    for a in actors:
        if "DDDemoCharacter" in class_name(a):
            return pc, a
    return pc, None


def play_state():
    # One line of what the play world holds, logged once a second while the pawn is awaited (run 5 diagnosis).
    parts = []
    try:
        parts.append("in_play=%s" % in_play())
        label, world = play_world()
        parts.append("world=%s" % ("none" if world is None else str(world.get_path_name())))
        if world is not None:
            pc = unreal.GameplayStatics.get_player_controller(world, 0)
            parts.append("pc=%s" % ("none" if pc is None else (class_name(pc) or "?")))
            if pc is not None:
                parts.append("pc.pawn=%s" % (class_name(controller_pawn(pc)) or "none"))
            actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
            parts.append("actors=%d" % len(actors))
            parts.append("DDDemoCharacter=%d" % sum(1 for a in actors if "DDDemoCharacter" in class_name(a)))
    except Exception:
        parts.append("state raised: %s" % traceback.format_exc().strip().splitlines()[-1])
    return ", ".join(parts)


def play_controller():
    label, world = play_world()
    if world is None:
        return None, None, None
    pc, pawn = play_pawn(world)
    return world, pc, pawn


def play_diag():
    # Written only when the play pawn is missing: what the play world holds, for the next run's diagnosis.
    label, world = play_world()
    if world is None:
        log("DIAG play world not found (%s)" % label)
        return
    try:
        actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
        names = sorted(set(class_name(a) for a in actors))
        dd = [n for n in names if "DD" in n or "Pawn" in n or "Character" in n or "Controller" in n or "PlayerStart" in n]
        log("DIAG play world %s: %d actors; class names with DD/Pawn/Character/Controller/PlayerStart: %s"
            % (label, len(actors), dd))
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
        log("DIAG player controller 0: %s" % ("none" if pc is None else class_name(pc)))
    except Exception:
        log("DIAG raised: " + traceback.format_exc().strip().splitlines()[-1])


def play_at_check(cam):
    # True when the play pawn is where the camera was requested: within 5 units horizontally, and within 15 vertically
    # (the character capsule settles about 10 units below the requested eye height).
    _, _, pawn = play_controller()
    if pawn is None:
        return False, "no pawn in the play world"
    p = pawn.get_actor_location()
    dxy = math.sqrt((p.x - cam[0]) ** 2 + (p.y - cam[1]) ** 2)
    dz = abs(p.z - cam[2])
    return (dxy <= 5.0 and dz <= 15.0), "pawn (%.1f, %.1f, %.1f) vs camera (%.1f, %.1f, %.1f), horizontal %.1f, vertical %.1f" % (
        p.x, p.y, p.z, cam[0], cam[1], cam[2], dxy, dz)


def camera_play(loc, pitch, yaw):
    world, pc, pawn = play_controller()
    if pawn is None:
        raise RuntimeError("no pawn in the play world")
    v = unreal.Vector(loc[0], loc[1], loc[2])
    try:
        pawn.set_actor_location(v, False, False)
    except TypeError:
        pawn.set_actor_location(v)
    if pc is not None:
        pc.set_control_rotation(rot(pitch, yaw))
    p = pawn.get_actor_location()
    return "pawn set to (%.1f, %.1f, %.1f), readback (%.1f, %.1f, %.1f), control pitch %.1f yaw %.1f" % (
        loc[0], loc[1], loc[2], p.x, p.y, p.z, pitch, yaw)


def door_view(door, door_id):
    d = door.get_actor_location()
    vx, vy = DOOR_VIEWER[door_id]
    dx = vx - d.x
    dy = vy - d.y
    if abs(dx) >= abs(dy):
        cam = (d.x + math.copysign(DOOR_STANDOFF, dx), d.y, EYE_Z)
    else:
        cam = (d.x, d.y + math.copysign(DOOR_STANDOFF, dy), EYE_Z)
    return cam, (d.x, d.y, d.z)


def read_prop(actor, names):
    for n in names:
        try:
            return actor.get_editor_property(n)
        except Exception:
            pass
    return None


def door_progress(door, z0):
    p = read_prop(door, ["progress", "Progress"])
    if p is not None:
        return float(p), "Progress property"
    return (door.get_actor_location().z - z0) / DOOR_TRAVEL, "slide height"


def record(name, path, size, result, note):
    check("PICTURE %s (%s)" % (name, result), result == "PASS", "%s | bytes=%s | %s" % (path, size, note))
    rows.append("%s | %s | bytes=%s | %s | %s" % (result, name, size, path, note))
    write_files()


def picture(name, cam, pitch, yaw, note, play=False, pre=None, gate=None, settle=SETTLE_FRAMES):
    path = os.path.join(state["dir"], name)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        log("INFO could not remove the old %s (%s)" % (name, ex))
    try:
        back = camera_play(cam, pitch, yaw) if play else camera_edit(cam, pitch, yaw)
    except Exception:
        record(name, path, 0, "FAIL", "camera: " + traceback.format_exc().strip().splitlines()[-1])
        return
    log("INFO %s: %s; %s" % (name, back, note))
    if pre is not None:
        try:
            log("INFO %s: %s" % (name, pre()))
        except Exception:
            record(name, path, 0, "FAIL", "pre-step: " + traceback.format_exc().strip().splitlines()[-1])
            return
    for _ in range(settle):
        yield
    if play and gate is None:
        # Real-time settle: the play camera must be still for a moment before the frame is requested.
        yield from wait_s(PLAY_SETTLE_S_PIC)
    if gate is not None:
        t0 = time.time()
        while True:
            ok, text = gate()
            if ok:
                break
            if time.time() - t0 > GATE_TIMEOUT_S:
                record(name, path, 0, "FAIL", "gate not reached in %.0f s: %s" % (GATE_TIMEOUT_S, text))
                return
            yield
        log("INFO %s gate passed at request: %s" % (name, text))
    if play:
        okp, textp = play_at_check(cam)
        log("INFO %s at request: %s" % (name, textp))
        if not okp:
            record(name, path, 0, "FAIL", "camera not in place at request: " + textp)
            return
    try:
        unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    except Exception:
        record(name, path, 0, "FAIL", "request raised: " + traceback.format_exc().strip().splitlines()[-1])
        return
    t0 = time.time()
    last = -1
    stable = 0
    while True:
        yield
        if os.path.isfile(path):
            size = os.path.getsize(path)
            stable = stable + 1 if (size > 0 and size == last) else 0
            last = size
            if size > 0 and stable >= STABLE_FRAMES:
                with open(path, "rb") as f:
                    sig = f.read(8)
                if sig == PNG_SIG:
                    record(name, path, size, "PASS", note)
                else:
                    record(name, path, size, "FAIL", "not a PNG (first bytes %r)" % sig)
                if play:
                    # Keep the play camera still until the frame is fully written, so the next move cannot race it.
                    yield from wait_s(PLAY_AFTER_SHOT_S)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            record(name, path, max(last, 0), "FAIL", "not on disk after %.0f s (last size %s)" % (FILE_TIMEOUT_S, last))
            return


def wait_s(seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield


def ensure_floor():
    floors = [a for a in level_actors() if "DDFloorMapActor" in class_name(a)]
    if floors:
        floor = floors[0]
        log("INFO using the DDFloorMapActor already in the level (%d found)" % len(floors))
    else:
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        floor = sub.spawn_actor_from_class(unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
        log("INFO no DDFloorMapActor in the level; spawned one at the origin")
    floor.set_editor_property("map_file", MAP)
    floor.build_floor()
    log("INFO floor built from %s; attached pieces %d" % (MAP, len(floor.get_attached_actors())))
    try:
        r = unreal.DDMapLibrary.validate_floor(MAP)
        log("INFO validate_floor(%s) problems=%s" % (MAP, list(r) if r is not None else "returned false"))
    except Exception as ex:
        log("INFO validate_floor not run (%s)" % ex)
    return floor


def set_ceilings_hidden(flag, ceilings):
    for a in ceilings:
        a.set_is_temporarily_hidden_in_editor(flag)
    return len(ceilings)


def lookup_edit_actors():
    # Every edit-world actor the pictures need, found once before play. Returns a dict; missing items are None.
    actors = level_actors()
    out = {"doors": {}, "lintel": None, "torch": None, "torch_n": 0, "ceilings": []}
    for door_id in DOOR_IDS:
        out["doors"][door_id] = door_by_id(actors, door_id)
        log("INFO door %s in the edit world: %s" % (door_id, "found" if out["doors"][door_id] is not None else "NOT FOUND"))
    d03 = out["doors"]["e03"]
    if d03 is not None:
        dl = d03.get_actor_location()
        lint = [a for a in actors if tag_value(a, "DDWallPart:") == "lintel"
                and math.hypot(a.get_actor_location().x - dl.x, a.get_actor_location().y - dl.y) < 250.0]
        if lint:
            out["lintel"] = lint[0]
            lt = lint[0].get_actor_location()
            log("INFO lintel near e03: %s at (%.1f, %.1f, %.1f)" % (lint[0].get_name(), lt.x, lt.y, lt.z))
    lights = [a for a in actors if "PointLight" in class_name(a)
              and 1250.0 <= a.get_actor_location().y <= 1300.0
              and 150.0 <= a.get_actor_location().z <= 300.0
              and 450.0 <= a.get_actor_location().x <= 1150.0]
    out["torch_n"] = len(lights)
    best = nearest(lights, TORCH_GUESS) if lights else None
    if best is not None:
        out["torch"] = best[1]
        tl = best[1].get_actor_location()
        log("INFO torch: PointLight %s at (%.1f, %.1f, %.1f), %.1f from the guess (%d candidate light(s))"
            % (best[1].get_name(), tl.x, tl.y, tl.z, best[0], len(lights)))
    else:
        log("INFO no torch point light on the mess_hall south wall (PointLight at y 1250-1300, z 150-300)")
    out["ceilings"] = [a for a in actors if dd_type(a) == "ceiling"]
    log("INFO ceiling pieces found: %d" % len(out["ceilings"]))
    return out


def play_phase(doors_e03_z0_hint):
    # Last step of the run. The editor is put in play, the start pawn is found, the play pictures are taken, and the
    # editor is returned to edit mode before the run ends.
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    log("INFO play requested (editor_request_begin_play)")
    t0 = time.time()
    pawn = None
    ticks = 0
    next_log = 0.0
    while time.time() - t0 < PLAY_READY_TIMEOUT_S:
        yield
        ticks += 1
        try:
            _, _, pawn = play_controller()
        except Exception:
            pawn = None
            once("pwait_exc", "INFO play wait raised: %s" % traceback.format_exc().strip().replace("\n", " | "))
        if pawn is not None:
            log("INFO play pawn found after %d ticks (%.1f s): %s" % (ticks, time.time() - t0, class_name(pawn)))
            break
        if time.time() >= next_log:
            next_log = time.time() + 1.0
            log("INFO play wait tick %d (%.1f s): %s" % (ticks, time.time() - t0, play_state()))
    if pawn is None:
        play_diag()
        record("start_platform_and_stones_from_start.png", "", 0, "FAIL",
               "no pawn in the play world after %.0f s; play pictures NOT RUN (diagnostics in the log)" % PLAY_READY_TIMEOUT_S)
        end_play()
        yield from wait_edit()
        return
    yield from wait_s(PLAY_SETTLE_S)
    _, _, pawn = play_controller()
    s = pawn.get_actor_location()
    log("INFO play start: pawn at (%.1f, %.1f, %.1f)" % (s.x, s.y, s.z))
    yield from picture("start_platform_and_stones_from_start.png", (s.x, s.y, s.z), -20.0, 90.0,
                       "start platform and stepping stones (play; director BeginPlay), looking +Y from the start",
                       play=True)
    yield from picture("start_platform_and_stones_overview.png", (s.x, s.y - 400.0, s.z), -25.0, 90.0,
                       "start platform and stepping stones (play), from 400 back, looking +Y", play=True)

    world, _, _ = play_controller()
    actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
    d03 = door_by_id(actors, "e03")
    if d03 is None:
        record("door_plain_e03_half_open.png", "", 0, "FAIL", "no DDType:door DDId:e03 in the play world")
        record("door_plain_e03_open.png", "", 0, "FAIL", "no DDType:door DDId:e03 in the play world")
        end_play()
        yield from wait_edit()
        return
    z0 = d03.get_actor_location().z
    cam, aim_pt = door_view(d03, "e03")
    # Aim at the door's mid-height (the panel runs Z 0 to 200), not its base: aiming at the base
    # pushed the top of the open panel out of frame (run 8 showed only the planked surface).
    pitch, yaw = aim(cam, (aim_pt[0], aim_pt[1], aim_pt[2] + 100.0))

    def toggle():
        r = d03.toggle_door()
        check("play ToggleDoor e03 returned True", r is True, "returned %s" % r)
        return "ToggleDoor returned %s" % r

    def mid_gate():
        p, src = door_progress(d03, z0)
        return (0.3 <= p <= 0.7), "progress %.3f (%s), window 0.3 to 0.7" % (p, src)

    def open_gate():
        p, src = door_progress(d03, z0)
        return (p >= 0.98), "progress %.3f (%s), expect 1.0 when open" % (p, src)

    yield from picture("door_plain_e03_half_open.png", cam, pitch, yaw,
                       "plain door e03 half open (play, mid-slide, Progress 0.3 to 0.7)", play=True,
                       pre=toggle, gate=mid_gate, settle=0)
    yield from picture("door_plain_e03_open.png", cam, pitch, yaw,
                       "plain door e03 open (play, Progress 1.0)", play=True, gate=open_gate)
    end_play()
    yield from wait_edit()


def end_play():
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        log("INFO play ended (editor_request_end_play)")
    except Exception as ex:
        log("INFO end play failed: %s" % ex)


def wait_edit():
    # Waits until the editor reports edit mode again (or the timeout), so the run ends in edit mode.
    t0 = time.time()
    while time.time() - t0 < PLAY_END_TIMEOUT_S:
        yield
        p = in_play()
        if p is False:
            break
        if p is None and time.time() - t0 > 3.0:
            break
    log("INFO back in edit mode: in_play=%s after %.1f s" % (in_play(), time.time() - t0))


def run():
    yield from wait_s(START_DELAY_S)
    ensure_floor()
    # All edit-world lookups happen here, before play.
    E = lookup_edit_actors()
    doors = E["doors"]

    # (a) from above; ceilings hidden for this picture only
    hidden = False
    try:
        n = set_ceilings_hidden(True, E["ceilings"])
        hidden = True
        log("INFO ceiling pieces hidden for the floor-from-above picture only: %d" % n)
    except Exception as ex:
        record("floor_from_above_ceilings_hidden.png", "", 0, "FAIL",
               "could not hide ceilings (%s); picture NOT RUN" % ex)
    if hidden:
        yield from picture("floor_from_above_ceilings_hidden.png", ABOVE_CAM, -90.0, 0.0,
                           "floor and checker from above, ceilings hidden for this picture only (SIMULATED framing)")
    try:
        log("INFO ceiling pieces restored: %d" % set_ceilings_hidden(False, E["ceilings"]))
    except Exception as ex:
        check("ceiling restore", False, str(ex))

    # (a) eye height
    yield from picture("floor_checker_eye_110.png", (800.0, 1600.0, EYE_Z), -30.0, 0.0,
                       "floor and checker at eye height +110, mess_hall, looking down")

    # (b) sites
    site_shots = [
        ("puzzle_clue", (-250.0, 0.0), "site_puzzle_clue.png", "puzzle_clue site (foreman_office)"),
        ("puzzle_controls", (-250.0, 0.0), "site_puzzle_controls.png", "puzzle_controls site (smelter_hall)"),
        ("npc_site", (250.0, 0.0), "npc_site_sewer_grate_room_floor.png",
         "npc_site place sewer_grate: the map gives it only its floor slab (no grate marker exists; see ISSUES)"),
    ]
    for kind, off, name, note in site_shots:
        sites = find_type(kind)
        if not sites:
            record(name, "", 0, "FAIL", "no DDType:%s piece in the level" % kind)
            continue
        loc = sites[0].get_actor_location()
        log("INFO %s: %d piece(s); first at (%.1f, %.1f, %.1f)" % (kind, len(sites), loc.x, loc.y, loc.z))
        cam = (loc.x + off[0], loc.y + off[1], EYE_Z)
        p, y = aim(cam, (loc.x, loc.y, loc.z))
        yield from picture(name, cam, p, y, note + " at eye height +110, aimed at the site")

    # (c) walls: the wall above e03 (lintel) and the mess_hall south wall
    d03e = doors["e03"]
    if d03e is None:
        record("wall_lintel_above_e03_door.png", "", 0, "FAIL", "no DDType:door DDId:e03 in the level")
    elif E["lintel"] is None:
        record("wall_lintel_above_e03_door.png", "", 0, "FAIL", "no DDWallPart:lintel piece near e03")
    else:
        lt = E["lintel"].get_actor_location()
        cam, _ = door_view(d03e, "e03")
        p, y = aim(cam, (lt.x, lt.y, lt.z))
        yield from picture("wall_lintel_above_e03_door.png", cam, p, y,
                           "wall above the e03 door (lintel), eye height +110 (walls judged at full height)")
    p, y = aim((800.0, 1600.0, EYE_Z), (800.0, 1250.0, 200.0))
    yield from picture("wall_mess_room_south.png", (800.0, 1600.0, EYE_Z), p, y,
                       "mess_hall south wall, eye height +110, aimed at the wall centre height (walls judged at full height)")

    # (d) torch: torches carry no tags (ddfloor_torches.cpp); the torch's point light was found by class and place, before play.
    tch = E["torch"]
    if tch is None:
        record("torch_close.png", "", 0, "FAIL", "no torch point light on the mess_hall south wall (PointLight at y 1250-1300, z 150-300)")
        record("torch_across_room.png", "", 0, "FAIL", "no torch point light on the mess_hall south wall")
    else:
        tl = tch.get_actor_location()
        cam = (tl.x, tl.y + 280.0, EYE_Z)
        p, y = aim(cam, (tl.x, tl.y, tl.z))
        yield from picture("torch_close.png", cam, p, y,
                           "torch close up (wall torch on the mess_hall south wall), eye height +110, aimed at the torch light")
        cam = (1100.0, 1900.0, EYE_Z)
        p, y = aim(cam, (tl.x, tl.y, tl.z))
        yield from picture("torch_across_room.png", cam, p, y,
                           "torch on the mess_hall south wall from across the room (far corner), eye height +110")

    # (e) ceilings from below (ceilings visible again)
    yield from picture("ceiling_below_mess_hall.png", (800.0, 1600.0, EYE_Z), 55.0, 90.0,
                       "mess_hall ceiling from below, eye height +110, pitch +55 (ceiling at +410)")
    yield from picture("ceiling_below_entry_hall.png", (1600.0, 1200.0, EYE_Z), 55.0, 0.0,
                       "entry_hall ceiling from below, eye height +110, pitch +55")

    # (f) doors closed (edit view)
    for door_id, kind, name in [("e03", "plain", "door_plain_e03_closed.png"),
                                ("e08", "locked", "door_locked_e08_closed.png"),
                                ("e13", "stuck", "door_stuck_e13_closed.png"),
                                ("e09", "secret", "door_secret_e09_closed.png")]:
        d = doors[door_id]
        if d is None:
            record(name, "", 0, "FAIL", "no DDType:door DDId:%s in the level" % door_id)
            continue
        log("INFO door %s: DDDoor tag %s" % (door_id, tag_value(d, "DDDoor:")))
        cam, aim_pt = door_view(d, door_id)
        p, y = aim(cam, aim_pt)
        yield from picture(name, cam, p, y, "%s door %s closed (edit view, eye height +110)" % (kind, door_id))

    # (f, play) last: the editor goes into play and back; no edit-world actor is used after this point.
    yield from play_phase(None)

    log("DONE: %d failure(s)" % fails)
    write_files()


def finish():
    if state["done"]:
        return
    state["done"] = True
    try:
        if state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
    except Exception as ex:
        log("INFO could not unregister the capture callback: %s" % ex)
    if not any("DONE:" in str(x) for x in lines):
        log("DONE: %d failure(s) (ended early)" % fails)
    write_files()


def tick(delta_seconds):
    # A camera or play call can pump Slate ticks synchronously; a re-entered tick must not resume the generator.
    if state["done"] or state.get("busy"):
        return
    state["busy"] = True
    try:
        next(state["gen"])
    except StopIteration:
        finish()
    except Exception:
        check("PICTURES run raised", False, traceback.format_exc().strip().splitlines()[-1])
        log(traceback.format_exc())
        finish()
    finally:
        state["busy"] = False


def abs_shot_dir():
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception as ex:
        log("INFO convert_relative_path_to_full not used (%s)" % ex)
    return os.path.normpath(os.path.join(base, SHOT_SUB))


state["t0"] = time.time()
try:
    state["dir"] = abs_shot_dir()
    os.makedirs(state["dir"], exist_ok=True)
    log("INFO picture folder (absolute): " + state["dir"])
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    log("INFO picture run registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    check("PICTURES setup raised", False, traceback.format_exc().strip().splitlines()[-1])
    write_files()
