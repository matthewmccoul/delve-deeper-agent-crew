# T006 dungeon pictures (task T006-sw-halls; author: development-software-engineer).
# Takes the six dungeon pictures of the halls brief, in the RUNNING game (play) in /Game/Maps/DemoLevel:
#   dun_entry.png     the entry hall (the entry_hall room centre, where from_town spawns), eye +110, looking at its corridor
#   dun_hall.png      a narrow hall: midway along a corridor-to-corridor join, looking along it
#   dun_corner.png    a hall corner: a corridor node with two perpendicular neighbours
#   dun_crossing.png  a crossing: a corridor node with three or more neighbours
#   dun_room.png      a real room (the largest visible room other than the entry hall), from its centre
#   dun_above.png     the floor from above, ceiling pieces hidden (pawn flying for this picture only)
# Positions come from floor1_map_16.json: node world position = floor actor origin + 800 * (x, y); a room is at the
# centre of its span. Eye height: the pawn origin sits 20 cm under the eye (+110), as in t006_shots_test.py.
# WALLS: the wall height in this test setting is one-eighth of the reference. Every picture is judged with walls at full
# height (tops +410, ceiling on top, eye +110 inside the room). Walls seen from above are a test setting only.
# Also measures a frame-rate sample at the start of play (slate ticks, not a GPU frame counter; approximate).
# Pictures go to Saved/Screenshots/T006/ under the project. Result file: t006_dungeon_shots_result.txt next to this script.
# Ends in edit mode. Writes the result after every picture. Last line: DONE: <n> failure(s).
import json
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "t006_dungeon_shots_result.txt")
MAP_JSON = os.path.join(PROJECT, "Plugins", "DelveDeeperContent", "Content", "Data", "floor1_map_16.json")
LEVEL = "/Game/Maps/DemoLevel"
SHOT_SUB = os.path.join("Screenshots", "T006")
SHOT_W = 1920
SHOT_H = 1080
PITCH = 800.0
EYE_Z = 110.0
EYE_OFFSET_WALK = 20.0
PITCH_EYE = -4.0
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 15.0
START_DELAY_S = 1.0
LOAD_SETTLE_S = 3.0
PLAY_READY_TIMEOUT_S = 20.0
PLAY_SETTLE_S = 1.0
PLAY_SETTLE_S_PIC = 1.0
PLAY_AFTER_SHOT_S = 0.5
PLAY_END_TIMEOUT_S = 8.0
FPS_WINDOW_S = 3.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"
CEIL_TAG = "DDType:ceiling"
FLOOR_ACTOR = "DDFloorMapActor"

lines = []
rows = []
fails = 0
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False,
         "measure": False, "deltas": [], "fps": ""}
ONCE = set()


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[T006DUN] " + str(msg))


def check(name, ok, detail=""):
    global fails
    if not ok:
        fails += 1
    log(("PASS " if ok else "FAIL ") + name + (("  | " + str(detail)) if detail != "" else ""))


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines + ["", "PICTURES"] + rows + ["", "FRAME RATE", state["fps"]]) + "\n")
    except Exception as ex:
        unreal.log("[T006DUN] could not write %s: %s" % (OUT, ex))


def class_name(a):
    try:
        return str(a.get_class().get_name())
    except Exception:
        return ""


def actor_tags(a):
    try:
        return [str(t) for t in a.get_editor_property("tags")]
    except Exception:
        try:
            return [str(t) for t in a.tags]
        except Exception:
            return []


def rot(pitch, yaw):
    r = unreal.Rotator()
    r.pitch = pitch
    r.yaw = yaw
    r.roll = 0.0
    return r


def yaw_to(src, tgt):
    # UE yaw convention used by t006_shots_test.py: yaw 90 looks along +Y.
    return math.degrees(math.atan2(tgt[1] - src[1], tgt[0] - src[0]))


def in_play():
    try:
        return bool(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
    except Exception:
        return None


def play_world():
    if in_play() is False:
        return None
    for getter in (
        lambda: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(),
        lambda: unreal.EditorLevelLibrary.get_game_world(),
    ):
        try:
            w = getter()
        except Exception:
            continue
        if w is not None:
            return w
    return None


def controller_pawn(pc):
    for n in ("pawn", "Pawn"):
        try:
            return pc.get_editor_property(n)
        except Exception:
            pass
    return None


def play_pawn(world):
    pc = None
    try:
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
    except Exception as ex:
        log("INFO get_player_controller failed (%s)" % ex)
    if pc is not None:
        pawn = controller_pawn(pc)
        if pawn is not None:
            return pc, pawn
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if "DDDemoCharacter" in class_name(a):
            return pc, a
    return pc, None


def play_controller():
    world = play_world()
    if world is None:
        return None, None, None
    pc, pawn = play_pawn(world)
    return world, pc, pawn


def play_at_check(cam, origin_below_eye=0.0):
    _, _, pawn = play_controller()
    if pawn is None:
        return False, "no pawn in the play world"
    p = pawn.get_actor_location()
    want_z = cam[2] - origin_below_eye
    dxy = math.sqrt((p.x - cam[0]) ** 2 + (p.y - cam[1]) ** 2)
    dz = abs(p.z - want_z)
    return (dxy <= 5.0 and dz <= 15.0), "pawn (%.1f, %.1f, %.1f) vs expected origin (%.1f, %.1f, %.1f) for eye %.1f, horizontal %.1f, vertical %.1f" % (
        p.x, p.y, p.z, cam[0], cam[1], want_z, cam[2], dxy, dz)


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


def fly_pawn():
    _, _, pawn = play_controller()
    if pawn is None:
        return "no pawn to fly"
    try:
        cm = pawn.get_editor_property("character_movement")
        cm.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
        return "movement mode set to Flying"
    except Exception as ex:
        return "could not set Flying (%s); the picture may show the pawn after a fall" % ex


def hide_ceilings():
    world, _, _ = play_controller()
    if world is None:
        return -1
    n = 0
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if CEIL_TAG in actor_tags(a):
            a.set_actor_hidden_in_game(True)
            n += 1
    return n


def top_pre():
    fly = fly_pawn()
    n = hide_ceilings()
    return "%s; ceiling pieces hidden: %s (tag %s)" % (fly, n, CEIL_TAG)


def floor_origin(world):
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if FLOOR_ACTOR in class_name(a):
            p = a.get_actor_location()
            return (p.x, p.y, p.z), class_name(a)
    return None, ""


def record(name, path, size, result, note):
    check("PICTURE %s (%s)" % (name, result), result == "PASS", "%s | bytes=%s | %s" % (path, size, note))
    rows.append("%s | %s | bytes=%s | %s | %s" % (result, name, size, path, note))
    write_files()


def wait_s(seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield


def picture(name, cam, pitch, yaw, note, pre=None, origin_below_eye=0.0):
    path = os.path.join(state["dir"], name)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        log("INFO could not remove the old %s (%s)" % (name, ex))
    try:
        back = camera_play(cam, pitch, yaw)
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
    for _ in range(SETTLE_FRAMES):
        yield
    yield from wait_s(PLAY_SETTLE_S_PIC)
    okp, textp = play_at_check(cam, origin_below_eye)
    log("INFO %s at request: %s" % (name, textp))
    if not okp:
        record(name, path, 0, "FAIL", "camera not in place at request: " + textp)
        yield from wait_s(PLAY_AFTER_SHOT_S)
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
                yield from wait_s(PLAY_AFTER_SHOT_S)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            record(name, path, max(last, 0), "FAIL", "not on disk after %.0f s (last size %s)" % (FILE_TIMEOUT_S, last))
            return


def end_play():
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        log("INFO play ended (editor_request_end_play)")
    except Exception as ex:
        log("INFO end play failed: %s" % ex)


def wait_edit():
    t0 = time.time()
    while time.time() - t0 < PLAY_END_TIMEOUT_S:
        yield
        p = in_play()
        if p is False:
            break
        if p is None and time.time() - t0 > 3.0:
            break
    log("INFO back in edit mode: in_play=%s after %.1f s" % (in_play(), time.time() - t0))


def frame_rate_report():
    d = [x for x in state["deltas"] if x > 0.0]
    if not d:
        state["fps"] = "NOT MEASURED (no slate ticks recorded)"
        return
    mean = sum(d) / len(d)
    worst = max(d)
    state["fps"] = ("slate-tick mean %.1f fps (%.1f ms per tick), worst tick %.1f ms, over %d ticks in %.1f s; "
                    "approximate: slate ticks in the editor, not a GPU frame counter"
                    % (1.0 / mean, mean * 1000.0, worst * 1000.0, len(d), sum(d)))
    log("INFO frame rate: " + state["fps"])


def grid_centre(n):
    # Grid units (one unit = PITCH). A room is centred on its span: x + (span_x - 1) / 2, as RoomRect does.
    sx = int(n.get("span_x", 1) or 1)
    sy = int(n.get("span_y", 1) or 1)
    return (float(n["x"]) + (sx - 1) / 2.0, float(n["y"]) + (sy - 1) / 2.0)


def load_map():
    with open(MAP_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    nodes = {}
    for n in data.get("nodes", []):
        nodes[str(n.get("id"))] = n
    nbrs = {k: [] for k in nodes}
    for e in data.get("edges", []):
        a = str(e.get("from"))
        b = str(e.get("to"))
        if a in nodes and b in nodes and a != b:
            if b not in nbrs[a]:
                nbrs[a].append(b)
            if a not in nbrs[b]:
                nbrs[b].append(a)
    for k in nbrs:
        nbrs[k].sort()
    return nodes, nbrs


def choose_spots(nodes, nbrs):
    # Returns a list of dicts: name, at (grid), toward (grid or None), note. Chosen from the map, in sorted id order.
    def g(i):
        return grid_centre(nodes[i])

    def side(a, b):
        ga, gb = g(a), g(b)
        return (round(gb[0] - ga[0]), round(gb[1] - ga[1]))

    spots = []
    if "entry_hall" in nodes:
        tgt = next((b for b in nbrs["entry_hall"] if nodes[b].get("type") == "corridor"), None)
        spots.append(dict(name="dun_entry.png", at=g("entry_hall"), toward=(g(tgt) if tgt else None),
                          note="entry hall centre (where from_town spawns), eye +110, looking toward corridor %s" % tgt))
    else:
        spots.append(None)

    hall = None
    for a in sorted(nodes):
        if nodes[a].get("type") != "corridor":
            continue
        for b in nbrs[a]:
            if nodes[b].get("type") == "corridor" and a < b:
                hall = (a, b)
                break
        if hall:
            break
    if hall:
        a, b = hall
        mid = ((g(a)[0] + g(b)[0]) / 2.0, (g(a)[1] + g(b)[1]) / 2.0)
        spots.append(dict(name="dun_hall.png", at=mid, toward=g(b),
                          note="narrow hall midway along corridor join %s-%s, eye +110, looking along it" % (a, b)))
    else:
        spots.append(None)

    corner = None
    for a in sorted(nodes):
        if nodes[a].get("type") != "corridor" or len(nbrs[a]) != 2:
            continue
        ds = [(b, side(a, b)) for b in nbrs[a]]
        horiz = [b for b, d in ds if d[1] == 0]
        vert = [b for b, d in ds if d[0] == 0]
        if horiz and vert:
            corner = (a, horiz[0])
            break
    if corner:
        a, b = corner
        spots.append(dict(name="dun_corner.png", at=g(a), toward=g(b),
                          note="hall corner at corridor %s (two perpendicular neighbours), eye +110, looking along %s" % (a, b)))
    else:
        spots.append(None)

    cross = None
    for a in sorted(nodes):
        if nodes[a].get("type") == "corridor" and len(nbrs[a]) >= 3:
            cross = (a, nbrs[a][0])
            break
    if cross:
        a, b = cross
        spots.append(dict(name="dun_crossing.png", at=g(a), toward=g(b),
                          note="crossing at corridor %s (%d neighbours), eye +110, looking toward %s" % (a, len(nbrs[a]), b)))
    else:
        spots.append(None)

    rooms = []
    for k, n in nodes.items():
        if n.get("type") != "room" or n.get("hidden") or k == "entry_hall":
            continue
        rooms.append((-(int(n.get("span_x", 1) or 1) * int(n.get("span_y", 1) or 1)), k))
    rooms.sort()
    if rooms:
        k = rooms[0][1]
        tgt = nbrs[k][0] if nbrs[k] else None
        spots.append(dict(name="dun_room.png", at=g(k), toward=(g(tgt) if tgt else None),
                          note="room %s centre, eye +110, looking toward %s" % (k, tgt)))
    else:
        spots.append(None)
    return spots


def extent_of_visible(nodes):
    pts = [grid_centre(n) for n in nodes.values() if not n.get("hidden")]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), max(xs), min(ys), max(ys))


def run():
    yield from wait_s(START_DELAY_S)
    try:
        ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
        log("INFO load_level(%s) returned %s" % (LEVEL, ok))
    except Exception:
        check("load DemoLevel", False, traceback.format_exc().strip().splitlines()[-1])
    yield from wait_s(LOAD_SETTLE_S)

    try:
        nodes, nbrs = load_map()
        spots = choose_spots(nodes, nbrs)
        log("INFO map: %d nodes, %d edges read from %s" % (len(nodes), sum(len(v) for v in nbrs.values()) // 2, MAP_JSON))
    except Exception:
        check("read floor1_map_16.json", False, traceback.format_exc().strip().splitlines()[-1])
        end_play()
        yield from wait_edit()
        return

    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    log("INFO play requested (editor_request_begin_play)")
    t0 = time.time()
    pawn = None
    while time.time() - t0 < PLAY_READY_TIMEOUT_S:
        yield
        _, _, pawn = play_controller()
        if pawn is not None:
            log("INFO play pawn found after %.1f s: %s" % (time.time() - t0, class_name(pawn)))
            break
    if pawn is None:
        record("dun_entry.png", "", 0, "FAIL", "no pawn in the play world after %.0f s; pictures NOT RUN" % PLAY_READY_TIMEOUT_S)
        end_play()
        yield from wait_edit()
        return
    yield from wait_s(PLAY_SETTLE_S)

    world, _, _ = play_controller()
    origin, cls = floor_origin(world)
    if origin is None:
        check("floor actor (%s) in the play world" % FLOOR_ACTOR, False, "using origin (0,0,0), the Director's spawn point")
        origin = (0.0, 0.0, 0.0)
    else:
        log("INFO floor actor %s at (%.1f, %.1f, %.1f)" % (cls, origin[0], origin[1], origin[2]))

    state["measure"] = True
    yield from wait_s(FPS_WINDOW_S)
    state["measure"] = False
    frame_rate_report()

    def world_of(gp):
        return (origin[0] + PITCH * gp[0], origin[1] + PITCH * gp[1])

    for s in spots:
        if s is None:
            record("dun_?.png", "", 0, "FAIL", "no suitable spot found in the map for one picture; NOT RUN")
            continue
        at = world_of(s["at"])
        yaw = yaw_to(at, world_of(s["toward"])) if s["toward"] is not None else 0.0
        log("INFO %s: world (%.1f, %.1f) yaw %.1f from grid %s" % (s["name"], at[0], at[1], yaw, s["at"]))
        yield from picture(s["name"], (at[0], at[1], EYE_Z), PITCH_EYE, yaw, s["note"],
                           origin_below_eye=EYE_OFFSET_WALK)

    x0, x1, y0, y1 = extent_of_visible(nodes)
    cx = origin[0] + PITCH * (x0 + x1) / 2.0
    cy = origin[1] + PITCH * (y0 + y1) / 2.0
    half_x = PITCH * (x1 - x0) / 2.0 + 400.0
    half_y = PITCH * (y1 - y0) / 2.0 + 400.0
    # A 90 degree horizontal field of view sees half-width = height; the vertical half-field is about 0.5 of that at 16:9.
    height = max(half_x / 0.9, half_y / 0.5) + 300.0
    log("INFO above: centre (%.1f, %.1f), height %.1f" % (cx, cy, height))
    yield from picture("dun_above.png", (cx, cy, height), -90.0, 0.0,
                       "floor from above, about %.0f cm up, ceiling pieces hidden (test setting; walls are full height in the rules)" % height,
                       pre=top_pre, origin_below_eye=0.0)

    end_play()
    yield from wait_edit()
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
    if state["measure"] and len(state["deltas"]) < 5000:
        state["deltas"].append(float(delta_seconds))
    if state["done"] or state.get("busy"):
        return
    state["busy"] = True
    try:
        next(state["gen"])
    except StopIteration:
        finish()
    except Exception:
        check("T006 DUNGEON SHOTS run raised", False, traceback.format_exc().strip().splitlines()[-1])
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
    log("INFO dungeon shots registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    check("T006 DUNGEON SHOTS setup raised", False, traceback.format_exc().strip().splitlines()[-1])
    write_files()
