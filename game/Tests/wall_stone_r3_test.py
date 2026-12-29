# T004 wall stone, round 3 QA script (task T004-sw-wall-r3; author: development-software-engineer).
# This script READS values and writes them to wall_stone_r3_result.txt. It gives NO verdict: the QA Tester runs it and judges.
#
# It:
#   1. runs the Curator's import_wall_material.py (through runpy, so it finds the textures folder beside it), which
#      creates /Game/T004/Wall/ with the four textures and M_WallStone;
#   2. reads M_WallStone's TextureCoordinate tiling (the Curator's TILING proposal) and whether the stone assets exist;
#   3. builds the floor from floor1_map_squares.json (or spawns a DDFloorMapActor), as the floor tests do, so the walls
#      are registered with their default stone;
#   4. in the edit world, reads every wall-related mesh component (owners: DDType:wall pieces and the DDFloorMapActor),
#      grouped by owner, component class, visibility and material;
#   5. in play, reads the same, flips the existing toggle (DDFloorMapActor.ToggleSurfaceTheme) and reads again, flips it
#      back and reads again;
#   6. takes ONE picture in play from eye height +110 in the mess_hall room (800, 1600), pitch -30, yaw 0, with the
#      default look restored; saved to Saved\Screenshots\T004\pictures\wall_stone_play_r3.png;
#   7. ends play and writes wall_stone_r3_result.txt next to this script.
#
# WALLS: every reading and the picture are for the reference wall height (tops +410, ceiling on top, eye +110 inside the
# room); this test does not compensate for the test setting's wall height.
# "ERROR" lines mean an operation failed (for example, a read raised); they are not verdicts.
import contextlib
import io
import math
import os
import runpy
import time
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "wall_stone_r3_result.txt")
IMPORT_SCRIPT = os.path.join(HERE, "import_wall_material.py")
WALL_MAT = "/Game/T004/Wall/M_WallStone"
FLOOR_MAT = "/Game/T004/Floor/M_FloorStone"
MAP = "floor1_map_squares.json"
SHOT_SUB = os.path.join("Screenshots", "T004", "pictures")
NAME = "wall_stone_play_r3.png"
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
PLAY_STEP_S = 1.0
PLAY_END_TIMEOUT_S = 8.0
PNG_SIG = b"\x89PNG\r\n\x1a\n"
WALL_TAG = "DDType:wall"
LINTEL_TAG = "DDWallPart:lintel"

lines = []
state = {"done": False, "dir": "", "gen": None, "handle": None, "t0": 0.0, "busy": False}
errors = [0]
ONCE = set()


def log(msg):
    lines.append("[%6.1f s] %s" % (time.time() - state["t0"], str(msg)))
    unreal.log("[DDWALLR3] " + str(msg))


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
        unreal.log("[DDWALLR3] could not write %s: %s" % (OUT, ex))


def last_line(text):
    text = str(text).strip()
    return text.splitlines()[-1] if text else ""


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


def tags_of(a):
    try:
        return [str(t) for t in a.get_editor_property("tags")]
    except Exception:
        try:
            return [str(t) for t in a.tags]
        except Exception:
            return []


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


def group_key(path):
    # Groups material paths into the names this test reports. Checker surfaces use per-surface dynamic instances.
    if "M_WallStone" in path:
        return "M_WallStone"
    if "M_FloorStone" in path:
        return "M_FloorStone"
    if "MaterialInstanceDynamic" in path or "Transient" in path:
        return "dynamic instance (checker)"
    return path


def import_wall():
    # Runs the Curator's script as the editor's Python. Its own print lines are copied into this log.
    if not os.path.isfile(IMPORT_SCRIPT):
        error("import script not found: " + IMPORT_SCRIPT)
        return
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path(IMPORT_SCRIPT, run_name="import_wall_material")
        log("INFO import_wall_material.py ran to the end")
    except Exception:
        error("import_wall_material raised: " + last_line(traceback.format_exc()))
    for ln in buf.getvalue().splitlines():
        log("INFO import output: " + ln)


def read_tiling(material):
    try:
        exprs = list(material.get_editor_property("expressions"))
    except Exception as ex:
        return "ERR expressions not readable (%s)" % ex
    found = []
    for e in exprs:
        if class_name(e) == "MaterialExpressionTextureCoordinate":
            try:
                found.append("u_tiling=%.3f v_tiling=%.3f" % (
                    e.get_editor_property("u_tiling"), e.get_editor_property("v_tiling")))
            except Exception as ex:
                found.append("ERR %s" % ex)
    return "; ".join(found) if found else "no TextureCoordinate expression found"


def read_stone_assets():
    for path in (WALL_MAT, FLOOR_MAT):
        try:
            exists = unreal.EditorAssetLibrary.does_asset_exist(path)
        except Exception as ex:
            log("ERROR asset check %s: %s" % (path, ex))
            continue
        log("INFO asset %s exists=%s" % (path, exists))
    try:
        mat = unreal.EditorAssetLibrary.load_asset(WALL_MAT)
    except Exception as ex:
        error("load M_WallStone raised: %s" % ex)
        return None
    if mat is None:
        error("M_WallStone did not load")
        return None
    log("INFO M_WallStone loaded: %s | %s" % (mat.get_path_name(), read_tiling(mat)))
    return mat


def read_walls(actors, label):
    # Counts mesh components of wall pieces (DDType:wall) and of the DDFloorMapActor, grouped by owner, class, visibility
    # and material. Values only.
    groups = {}
    wall_pieces = 0
    lintels = 0
    for a in actors:
        try:
            tags = tags_of(a)
            is_wall = WALL_TAG in tags
            is_floor = "DDFloorMapActor" in class_name(a)
            if not (is_wall or is_floor):
                continue
            if is_wall:
                wall_pieces += 1
                if LINTEL_TAG in tags:
                    lintels += 1
            owner = "wall piece" if is_wall else "floor actor"
            for comp in a.get_components_by_class(unreal.MeshComponent):
                key = (owner, class_name(comp), vis_of(comp), group_key(mat_path(comp)))
                groups[key] = groups.get(key, 0) + 1
        except Exception:
            error("%s actor read: %s" % (label, last_line(traceback.format_exc())))
    log("INFO %s: wall pieces (DDType:wall) %d, of which lintels %d" % (label, wall_pieces, lintels))
    for key in sorted(groups):
        log("INFO %s: owner %s | component %s | visible=%s | material %s -> %d" % (
            label, key[0], key[1], key[2], key[3], groups[key]))
    return summarise(groups, wall_pieces, label)


def summarise(groups, wall_pieces, label):
    def total(owner, material, visible="True"):
        return sum(n for (o, _c, v, m), n in groups.items() if (owner is None or o == owner) and m == material and v == visible)

    summary = {
        "wall_pieces": wall_pieces,
        "wall_visible_M_WallStone": total("wall piece", "M_WallStone") + total("floor actor", "M_WallStone"),
        "all_visible_M_WallStone": total(None, "M_WallStone"),
        "all_visible_M_FloorStone": total(None, "M_FloorStone"),
        "all_visible_dynamic_checker": total(None, "dynamic instance (checker)"),
        "wall_piece_visible_cube": sum(n for (o, c, v, m), n in groups.items()
                                       if o == "wall piece" and c == "StaticMeshComponent" and v == "True"),
    }
    log("INFO %s SUMMARY %s" % (label, ", ".join("%s=%s" % (k, v) for k, v in summary.items())))
    return summary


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
        error("picture camera: " + last_line(traceback.format_exc()))
        return
    log("INFO %s: %s; mess_hall room, eye height +110, pitch -30, yaw 0, default look restored" % (NAME, back))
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
        error("picture request raised: " + last_line(traceback.format_exc()))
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
    import_wall()
    read_stone_assets()
    yield from wait_s(PLAY_STEP_S)
    ensure_floor()
    yield from wait_s(PLAY_STEP_S)
    edit_before = read_walls(level_actors(), "edit-world")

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

    floors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.DDFloorMapActor))
    log("INFO DDFloorMapActor instances in the play world: %d" % len(floors))
    if not floors:
        error("no DDFloorMapActor in the play world; toggle and wall reads NOT RUN")
    else:
        floor = floors[0]
        play_actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
        before = read_walls(play_actors, "play default")
        yield from wait_s(PLAY_STEP_S)
        try:
            r1 = floor.toggle_surface_theme()
            log("INFO toggle_surface_theme() #1 returned %s" % r1)
        except Exception:
            error("toggle #1 raised: " + last_line(traceback.format_exc()))
        yield from wait_s(PLAY_STEP_S)
        toggled = read_walls(list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)), "play toggled")
        try:
            r2 = floor.toggle_surface_theme()
            log("INFO toggle_surface_theme() #2 returned %s" % r2)
        except Exception:
            error("toggle #2 raised: " + last_line(traceback.format_exc()))
        yield from wait_s(PLAY_STEP_S)
        restored = read_walls(list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)), "play restored")
        log("INFO wall-stone visible components: default %s, toggled %s, restored %s" % (
            before.get("all_visible_M_WallStone"), toggled.get("all_visible_M_WallStone"),
            restored.get("all_visible_M_WallStone")))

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
        error("run raised: " + last_line(traceback.format_exc()))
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
    log("INFO wall stone round 3 run registered; the wrapper's hold closes the editor after 45 s")
except Exception:
    error("setup raised: " + last_line(traceback.format_exc()))
    write_files()
