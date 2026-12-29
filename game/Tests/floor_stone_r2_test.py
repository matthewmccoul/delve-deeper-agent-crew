# T004 floor stone, round 2 QA script (task T004-sw-floor-r2; author: development-software-engineer).
# This script READS values and writes them to a result file. It gives NO verdict: the QA Tester runs it and judges.
#
# In play (PIE) it:
#   1. builds the floor from floor1_map_squares.json (or spawns a DDFloorMapActor), as the earlier floor tests do;
#   2. reads the SkyLight and DirectionalLight values in the edit world and in the play world (light tune check);
#   3. enumerates the floor pieces (actors tagged DDSurface:floor: room slabs and hall strips) in the play world and
#      reads, for each one, its tags, location, scale (in units), computed top height, and every mesh component with its
#      visibility and material path;
#   4. flips the existing toggle (DDFloorMapActor.ToggleSurfaceTheme, now a BlueprintCallable UFUNCTION) and reads the
#      pieces again; flips it back and reads again;
#   5. takes ONE picture in play from eye height +110 in the mess_hall room (800, 1600), pitch -30, yaw 0, with the
#      default look restored (floor stone); saved to Saved\Screenshots\T004\pictures\floor_stone_play_r2.png;
#   6. ends play and writes floor_stone_r2_result.txt next to this script.
#
# WALLS: the wall height in this test setting is one-eighth of the reference. Every reading and the picture are for the
# reference wall height (tops +410, ceiling on top, eye +110 inside the room); this test does not compensate for it.
# "ERROR" lines mean an operation failed (for example, a read raised); they are not verdicts.
import math
import os
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "floor_stone_r2_result.txt")
MAP = "floor1_map_squares.json"
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
NAME = "floor_stone_play_r2.png"
SHOT_W = 1920
SHOT_H = 1080
EYE_Z = 110.0
CAM = (800.0, 1600.0, EYE_Z)
PITCH = -30.0
YAW = 0.0
SETTLE_FRAMES = 3
STABLE_FRAMES = 2
FILE_TIMEOUT_S = 12.0
START_DELAY_S = 1.0
PLAY_READY_TIMEOUT_S = 15.0
PLAY_SETTLE_S = 2.0
PLAY_SETTLE_S_PIC = 1.0
PLAY_AFTER_SHOT_S = 1.0
PLAY_STEP_S = 1.0         # real seconds held after each toggle before the next read
PLAY_END_TIMEOUT_S = 8.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"
FLOOR_TAG = "DDSurface:floor"

lines = []
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False}
errors = [0]
ONCE = set()


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDFLOORR2] " + str(msg))


def error(msg):
    errors[0] += 1
    log("ERROR " + str(msg))


def once(key, msg):
    if key not in ONCE:
        ONCE.add(key)
        log(msg)


def write_files():
    try:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[DDFLOORR2] could not write %s: %s" % (OUT, ex))


def class_name(a):
    try:
        return str(a.get_class().get_name())
    except Exception:
        return ""


def level_actors():
    try:
        return list(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())
    except Exception as ex:
        once("lvl", "INFO EditorActorSubsystem.get_all_level_actors failed (%s); using EditorLevelLibrary" % ex)
        return list(unreal.EditorLevelLibrary.get_all_level_actors())


def rot(pitch, yaw):
    r = unreal.Rotator()
    r.pitch = pitch
    r.yaw = yaw
    r.roll = 0.0
    return r


def in_play():
    try:
        return bool(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
    except Exception:
        return None


def play_world():
    if in_play() is False:
        return None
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
        once("pcx", "INFO get_player_controller failed (%s)" % ex)
    if pc is not None:
        pawn = controller_pawn(pc)
        if pawn is not None:
            return pc, pawn
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)):
        if "DDDemoCharacter" in class_name(a):
            return pc, a
    return pc, None


def play_controller():
    world = play_world()
    if world is None:
        return None, None, None
    pc, pawn = play_pawn(world)
    return world, pc, pawn


def play_at_check(cam):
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


def end_play():
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        log("INFO play ended (editor_request_end_play)")
    except Exception as ex:
        error("end play failed: %s" % ex)


def wait_s(seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        yield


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
    log("INFO floor built from %s; attached actors %d" % (MAP, len(floor.get_attached_actors())))
    return floor


def tags_of(a):
    try:
        return [str(t) for t in a.get_editor_property("tags")]
    except Exception:
        try:
            return [str(t) for t in a.tags]
        except Exception:
            return []


def vec(v):
    try:
        return "(%.2f, %.2f, %.2f)" % (v.x, v.y, v.z)
    except Exception:
        return "ERR"


def mat_path(comp):
    try:
        m = comp.get_material(0)
        return m.get_path_name() if m is not None else "none"
    except Exception as ex:
        return "ERR %s" % ex


def vis_of(comp):
    try:
        return str(bool(comp.get_editor_property("visible")))
    except Exception:
        try:
            return str(bool(comp.is_visible()))
        except Exception:
            return "ERR"


def light_lines(actors, label):
    # Reads every SkyLight and DirectionalLight in the given actor list. Values only.
    for a in actors:
        cn = class_name(a)
        try:
            if cn == "SkyLight":
                c = a.get_component_by_class(unreal.SkyLightComponent)
                col = c.get_editor_property("light_color")
                log("INFO LIGHT %s SkyLight %s intensity=%.3f colour=(%.3f, %.3f, %.3f)" % (
                    label, a.get_name(), c.get_editor_property("intensity"), col.r, col.g, col.b))
            elif cn == "DirectionalLight":
                c = a.get_component_by_class(unreal.DirectionalLightComponent)
                col = c.get_editor_property("light_color")
                log("INFO LIGHT %s DirectionalLight %s intensity=%.3f colour=(%.3f, %.3f, %.3f)" % (
                    label, a.get_name(), c.get_editor_property("intensity"), col.r, col.g, col.b))
        except Exception as ex:
            error("light read %s %s: %s" % (label, a.get_name(), ex))


def read_floor_pieces(world, label):
    # Reads every floor piece (DDSurface:floor) in the given world. Values only, no verdict.
    # Returns {piece id: [(component class, visible, material path), ...]} for comparing states.
    result = {}
    try:
        actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor))
    except Exception as ex:
        error("%s: could not list StaticMeshActors: %s" % (label, ex))
        return result
    pieces = [a for a in actors if FLOOR_TAG in tags_of(a)]
    slabs = 0
    strips = 0
    for a in pieces:
        try:
            tags = tags_of(a)
            pid = [t for t in tags if t.startswith("DDId:")]
            pid = pid[0][len("DDId:"):] if pid else a.get_name()
            is_strip = any(t.startswith("DDDoor:") for t in tags)
            kind = "hall strip" if is_strip else "room slab"
            if is_strip:
                strips += 1
            else:
                slabs += 1
            loc = a.get_actor_location()
            sc = a.get_actor_scale3d()
            size = "(%.1f, %.1f, %.1f)" % (sc.x * 100.0, sc.y * 100.0, sc.z * 100.0)
            top = loc.z + sc.z * 50.0
            log("INFO %s PIECE %s | kind=%s | location %s | size_units %s | top_z %.2f | tags %s" % (
                label, pid, kind, vec(loc), size, top, ",".join(tags)))
            comps = []
            for comp in a.get_components_by_class(unreal.MeshComponent):
                cls = class_name(comp)
                vis = vis_of(comp)
                mp = mat_path(comp)
                comps.append((cls, vis, mp))
                log("INFO %s   component %s | visible=%s | material0 %s" % (label, cls, vis, mp))
            result[pid] = comps
        except Exception:
            error("%s piece %s: %s" % (label, a.get_name(), traceback.format_exc().strip().splitlines()[-1]))
    log("INFO %s floor pieces read: %d (room slabs %d, hall strips %d)" % (label, len(pieces), slabs, strips))
    return result


def compare_states(a, b, label):
    # Counts the pieces whose visible mesh components changed material or visibility between two readings. A count only.
    changed = 0
    for pid in sorted(set(a.keys()) | set(b.keys())):
        if a.get(pid) != b.get(pid):
            changed += 1
    log("INFO %s: pieces whose component readings differ from the default reading: %d" % (label, changed))


def picture_play():
    path = os.path.join(state["dir"], NAME)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        log("INFO could not remove the old %s (%s)" % (NAME, ex))
    try:
        back = camera_play(CAM, PITCH, YAW)
    except Exception:
        error("picture camera: " + traceback.format_exc().strip().splitlines()[-1])
        return
    log("INFO %s: %s; mess_hall room, eye height +110, looking down the floor, default look restored" % (NAME, back))
    for _ in range(SETTLE_FRAMES):
        yield
    yield from wait_s(PLAY_SETTLE_S_PIC)
    okp, textp = play_at_check(CAM)
    log("INFO %s at request: %s" % (NAME, textp))
    if not okp:
        error("camera not in place at request; picture not taken: " + textp)
        return
    try:
        unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    except Exception:
        error("picture request raised: " + traceback.format_exc().strip().splitlines()[-1])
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
                    log("WRITTEN %s | bytes=%s | %s | play, mess_hall room, eye height +110, pitch -30, yaw 0" % (
                        path, size, NAME))
                else:
                    error("picture is not a PNG (first bytes %r): %s" % (sig, path))
                yield from wait_s(PLAY_AFTER_SHOT_S)
                return
        if time.time() - t0 > FILE_TIMEOUT_S:
            error("picture not on disk after %.0f s (last size %s): %s" % (FILE_TIMEOUT_S, last, path))
            return


def run():
    yield from wait_s(START_DELAY_S)
    ensure_floor()
    light_lines([a for a in level_actors() if class_name(a) in ("SkyLight", "DirectionalLight")], "edit-world")
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    log("INFO play requested (editor_request_begin_play)")
    t0 = time.time()
    pawn = None
    while time.time() - t0 < PLAY_READY_TIMEOUT_S:
        yield
        try:
            _, _, pawn = play_controller()
        except Exception:
            pawn = None
        if pawn is not None:
            log("INFO play pawn found after %.1f s: %s" % (time.time() - t0, class_name(pawn)))
            break
    if pawn is None:
        error("no pawn in the play world after %.0f s; the play reads and the picture are NOT RUN" % PLAY_READY_TIMEOUT_S)
        end_play()
        yield from wait_edit()
        return
    yield from wait_s(PLAY_SETTLE_S)
    world = play_world()
    if world is None:
        error("play world not available; play reads NOT RUN")
        end_play()
        yield from wait_edit()
        return

    light_lines(list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.SkyLight)), "play-world")
    light_lines(list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.DirectionalLight)), "play-world")

    floors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.DDFloorMapActor))
    log("INFO DDFloorMapActor instances in the play world: %d" % len(floors))
    if not floors:
        error("no DDFloorMapActor in the play world; toggle and piece reads NOT RUN")
    else:
        floor = floors[0]
        before = read_floor_pieces(world, "default")
        yield from wait_s(PLAY_STEP_S)
        try:
            r1 = floor.toggle_surface_theme()
            log("INFO toggle_surface_theme() #1 returned %s" % r1)
        except Exception:
            error("toggle #1 raised: " + traceback.format_exc().strip().splitlines()[-1])
            r1 = None
        yield from wait_s(PLAY_STEP_S)
        toggled = read_floor_pieces(world, "toggled")
        compare_states(before, toggled, "toggled")
        try:
            r2 = floor.toggle_surface_theme()
            log("INFO toggle_surface_theme() #2 returned %s" % r2)
        except Exception:
            error("toggle #2 raised: " + traceback.format_exc().strip().splitlines()[-1])
        yield from wait_s(PLAY_STEP_S)
        restored = read_floor_pieces(world, "restored")
        compare_states(before, restored, "restored")

    yield from picture_play()
    end_play()
    yield from wait_edit()
    log("DONE: run finished; script errors %d (operational only; no verdict in this file)" % errors[0])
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
        log("DONE: run ended early; script errors %d" % errors[0])
    write_files()


def tick(delta_seconds):
    if state["done"] or state.get("busy"):
        return
    state["busy"] = True
    try:
        next(state["gen"])
    except StopIteration:
        finish()
    except Exception:
        error("run raised: " + traceback.format_exc().strip().splitlines()[-1])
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
    log("INFO floor stone round 2 run registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    error("setup raised: " + traceback.format_exc().strip().splitlines()[-1])
    write_files()
