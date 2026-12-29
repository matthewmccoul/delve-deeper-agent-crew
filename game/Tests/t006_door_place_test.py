# T006 door placement test (T006-sw-stray-doors, brief step 2): in play in DemoLevel, every door in the dungeon.
# 1. Lists every actor component whose mesh name starts with door_ and whose owner is not a door actor (a stray door model).
# 2. For each floor door (ADDFloorDoor) and for the town doorway (ADDSceneDoorway at 5600, -350), checks, with traces:
#    the floor is there in front of and behind the opening; a wall stands on both sides of the opening; the opening is
#    clear; the centre sits at floor height (z 10); and no more than one leaf (door actor or door_ model) lies within
#    150 cm. Walls are read at full reference height (+410); the eye height used is 150.
# Traces only, no pictures. Deletes its old result first. Writes Tests/t006_door_place_result.txt after every line.
# Not tested here: the door swing, a player's use of a door, and the entrance-room pictures.
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_door_place_result.txt")
DUNGEON = "DemoLevel"
GUARD_WALL_S = 38.0                          # stop and write the result before the wrapper's 45 s hold closes the editor
FLOOR_TOP_Z = 10.0                           # DOOR_FLOOR_TOP_Z (ddfloor_doors.h)
FLOOR_TOL = 15.0
WALL_EYE_Z = 150.0                           # wall read at eye height, below the lintel (210) and under the reference top (410)
FACE_OFFSET = 20.0                           # walk-axis offset where the wall is read: beyond the leaf (7.5), inside the wall
FLOOR_OFFSET = 47.5                          # HalfThick + 40: in front of and behind the opening
JAMB_MIN = 40.0                              # a wall beside a 110 cm opening starts at lateral 55
JAMB_MAX = 110.0
LEAF_NEAR_CM = 150.0
TOWN_DOORWAY = (5600.0, -350.0)
DOORWAY_NEAR_CM = 60.0

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "handle": None, "done": False, "t0_wall": 0.0, "game_t": 0.0}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T006D] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006D] " + str(msg))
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


def class_name(obj):
    try:
        return obj.get_class().get_name()
    except Exception:
        return ""


def is_floor_door(a):
    return class_name(a).endswith("FloorDoor")


def is_scene_door(a):
    return class_name(a).endswith("SceneDoor")


def is_doorway(a):
    return class_name(a).endswith("Doorway")


def is_door_class(a):
    return is_floor_door(a) or is_scene_door(a)


def tag_text(a, prefix):
    try:
        for t in a.tags:
            s = str(t)
            if s.startswith(prefix):
                return s[len(prefix):]
    except Exception:
        pass
    return ""


def loc(a):
    p = a.get_actor_location()
    return (p.x, p.y, p.z)


def dist3(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def yaw_of(a):
    try:
        return float(a.get_actor_rotation().yaw)
    except Exception:
        return 0.0


def axes(yaw, thin_is_walk):
    # Floor door: yaw 0 walks along X (DDSpawnFloorDoor). Doorway trigger: its thin (Y) axis at yaw 0 is the passage.
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)
    if thin_is_walk:
        return (-s, c), (c, s)
    return (c, s), (-s, c)


def trace(world, ignore, a, b):
    # Blocking hit point of a line trace on the Pawn profile (the same profile the door tests use), or None.
    # Same reading as Tests/door_floor_test.py: a tuple is (blocking flag, HitResult); the hit is the last item.
    res = unreal.SystemLibrary.line_trace_single_by_profile(
        world, unreal.Vector(a[0], a[1], a[2]), unreal.Vector(b[0], b[1], b[2]),
        "Pawn", False, ignore, unreal.DrawDebugTrace.NONE, True)
    if res is None:
        return None
    if isinstance(res, tuple):
        flag = bool(res[0])
        hit = res[-1]
    else:
        hit = res
        try:
            flag = bool(hit.get_editor_property("blocking_hit"))
        except Exception:
            flag = bool(getattr(hit, "blocking_hit", False))
    if not flag or hit is None:
        return None
    ip = None
    for prop in ("impact_point", "location", "ImpactPoint", "Location"):
        try:
            ip = hit.get_editor_property(prop)
        except Exception:
            ip = getattr(hit, prop, None)
        if ip is not None:
            break
    if ip is None:
        return None
    return (ip.x, ip.y, ip.z)


def read_door(world, ignore, c, W, L):
    # Readings for one opening centred at c, walking along W, with the wall running along L.
    def at(w, l, z):
        return (c[0] + W[0] * w + L[0] * l, c[1] + W[1] * w + L[1] * l, z)

    r = {}
    for name, s in (("front", FLOOR_OFFSET), ("behind", -FLOOR_OFFSET)):
        hz = trace(world, ignore, at(s, 0.0, 250.0), at(s, 0.0, -100.0))
        r["floor_" + name] = None if hz is None else hz[2]
    for side, sg in (("left", -1.0), ("right", 1.0)):
        a = at(FACE_OFFSET, 0.0, WALL_EYE_Z)
        b = at(FACE_OFFSET, sg * 90.0, WALL_EYE_Z)
        hit = trace(world, ignore, a, b)
        r["wall_" + side] = None if hit is None else math.hypot(hit[0] - a[0], hit[1] - a[1])
    for name, w in (("front", FACE_OFFSET), ("behind", -FACE_OFFSET)):
        a = at(w, -50.0, WALL_EYE_Z)
        b = at(w, 50.0, WALL_EYE_Z)
        hit = trace(world, ignore, a, b)
        r["gap_" + name] = None if hit is None else math.hypot(hit[0] - a[0], hit[1] - a[1])
    return r


def fmt(v):
    if v is None:
        return "none"
    return "%.1f" % v


def door_model_components(all_actors):
    # Every static mesh component whose mesh name starts with door_, with its owner.
    out = []
    for a in all_actors:
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:
            continue
        for c in comps:
            try:
                mesh = c.static_mesh
            except Exception:
                mesh = None
            if mesh is None:
                continue
            mname = str(mesh.get_name())
            if not mname.startswith("door_"):
                continue
            try:
                p = c.get_world_location()
                wl = (p.x, p.y, p.z)
            except Exception:
                wl = (0.0, 0.0, 0.0)
            try:
                owner = c.get_owner()
            except Exception:
                owner = None
            tags = []
            try:
                tags = [str(t) for t in c.component_tags]
            except Exception:
                pass
            out.append({"comp": c, "mesh": mname, "owner": owner, "owner_cls": class_name(owner) if owner else "",
                        "name": str(c.get_name()), "tags": tags, "loc": wl})
    return out


def run_checks():
    world = get_world()
    name = map_name(world)
    say("MAP %s" % name)
    check("loaded DemoLevel", DUNGEON in name, "map %s" % name)
    pawn = get_pawn(world)
    ignore = [pawn] if pawn is not None else []

    all_actors = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
    floors = [a for a in all_actors if is_floor_door(a)]
    scene_doors = [a for a in all_actors if is_scene_door(a)]
    doorways = [a for a in all_actors if is_doorway(a)]
    models = door_model_components(all_actors)
    # A stray is a door_ mesh whose owner is not a door actor (for example the layout actor itself).
    stray = [m for m in models if m["owner"] is None or not is_door_class(m["owner"])]
    say("COUNT floor doors %d, scene doors %d, doorways %d, door_ models %d (stray %d)"
        % (len(floors), len(scene_doors), len(doorways), len(models), len(stray)))
    check("found floor doors (ADDFloorDoor)", len(floors) > 0, "count %d" % len(floors))

    fails_total = 0

    # 1. Stray door models: a door_ mesh on an actor that is not a door.
    for m in stray:
        ok = False
        check("stray door model %s (%s, owner %s) at (%.0f, %.0f, %.0f)" % (
            m["mesh"], m["name"], m["owner_cls"], m["loc"][0], m["loc"][1], m["loc"][2]), ok,
            "tags %s" % (m["tags"],))
        fails_total += 1
    if not stray:
        check("no stray door_ models outside the door actors", True, "")

    # 2. Floor doors.
    for a in floors:
        p = loc(a)
        did = tag_text(a, "DDId:") or "(no id)"
        kind = tag_text(a, "DDDoor:") or "(no kind)"
        yaw = yaw_of(a)
        W, L = axes(yaw, False)
        r = read_door(world, ignore, p, W, L)
        fails = []
        for side in ("front", "behind"):
            hz = r["floor_" + side]
            if hz is None or abs(hz - FLOOR_TOP_Z) > FLOOR_TOL:
                fails.append("no floor %s (%s)" % (side, fmt(hz)))
        for side in ("left", "right"):
            d = r["wall_" + side]
            if d is None or not (JAMB_MIN <= d <= JAMB_MAX):
                fails.append("no wall %s (%s)" % (side, fmt(d)))
        for side in ("front", "behind"):
            if r["gap_" + side] is not None:
                fails.append("opening blocked %s" % side)
        if abs(p[2] - FLOOR_TOP_Z) > FLOOR_TOL:
            fails.append("centre z %.1f not at floor" % p[2])
        others = []
        for o in floors:
            if o != a and dist3(p, loc(o)) < LEAF_NEAR_CM:
                others.append("floor door %s" % (tag_text(o, "DDId:") or "?"))
        for o in scene_doors:
            if dist3(p, loc(o)) < LEAF_NEAR_CM:
                others.append("scene door %s" % class_name(o))
        for m in stray:
            if dist3(p, m["loc"]) < LEAF_NEAR_CM:
                others.append("door model %s" % m["mesh"])
        if others:
            fails.append("%d other leaf(s) within 150 cm: %s" % (len(others), ", ".join(others)))
        ok = not fails
        say("DOOR %s [%s] at (%.0f, %.0f, %.0f) yaw %.0f: front floor %s, behind floor %s, wall left %s, wall right %s, "
            "gap front %s, gap behind %s, other leaves %d"
            % (did, kind, p[0], p[1], p[2], yaw, fmt(r["floor_front"]), fmt(r["floor_behind"]),
               fmt(r["wall_left"]), fmt(r["wall_right"]), fmt(r["gap_front"]), fmt(r["gap_behind"]), len(others)))
        check("floor door %s at (%.0f, %.0f, %.0f)" % (did, p[0], p[1], p[2]), ok,
              "" if ok else "FAILS: " + "; ".join(fails))
        if not ok:
            fails_total += 1

    # 3. The town doorway (dungeon entrance room): must stand in the wall, with floor and wall on both sides.
    nearest, nd = None, 1e12
    for a in doorways:
        p = loc(a)
        d = math.hypot(p[0] - TOWN_DOORWAY[0], p[1] - TOWN_DOORWAY[1])
        if d < nd:
            nearest, nd = a, d
    if nearest is None or nd > DOORWAY_NEAR_CM:
        check("town doorway found at (5600, -350)", False, "nearest %.1f cm" % nd if nearest is not None else "none")
        fails_total += 1
    else:
        p = loc(nearest)
        yaw = yaw_of(nearest)
        W, L = axes(yaw, True)
        r = read_door(world, ignore, p, W, L)
        fails = []
        for side in ("front", "behind"):
            hz = r["floor_" + side]
            if hz is None or abs(hz - FLOOR_TOP_Z) > FLOOR_TOL:
                fails.append("no floor %s (%s)" % (side, fmt(hz)))
        for side in ("left", "right"):
            d = r["wall_" + side]
            if d is None or not (JAMB_MIN <= d <= JAMB_MAX):
                fails.append("no wall %s (%s)" % (side, fmt(d)))
        for side in ("front", "behind"):
            if r["gap_" + side] is not None:
                fails.append("opening blocked %s" % side)
        near_models = [m for m in models if dist3(p, m["loc"]) < LEAF_NEAR_CM]
        if near_models:
            fails.append("door models within 150 cm: %s" % ", ".join(m["mesh"] for m in near_models))
        say("DOORWAY at (%.1f, %.1f, %.1f) yaw %.0f: front floor %s, behind floor %s, wall left %s, wall right %s, "
            "gap front %s, gap behind %s, door models within 150 cm %d"
            % (p[0], p[1], p[2], yaw, fmt(r["floor_front"]), fmt(r["floor_behind"]), fmt(r["wall_left"]),
               fmt(r["wall_right"]), fmt(r["gap_front"]), fmt(r["gap_behind"]), len(near_models)))
        ok = not fails
        check("town doorway at (%.0f, %.0f) stands in the wall" % (p[0], p[1]), ok,
              "" if ok else "FAILS: " + "; ".join(fails))
        if not ok:
            fails_total += 1
        say("NOTE town doorway door models: %d (the doorway kind makes a trigger; a door_plain model is placed only if one is listed)"
            % len(near_models))

    say("SUMMARY floor doors %d, doorways %d, stray door models %d, failures %d"
        % (len(floors), len(doorways), len(stray), fails_total))


def script():
    yield ("wait", 2.0)                      # let the dungeon's BeginPlay build its doors
    run_checks()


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
    say("T006 DOOR PLACE TEST: %s" % ("PASS" if passed else "FAIL"))
    write_result()


def tick(delta_seconds):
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
            if state["elapsed"] < state["cur"][1]:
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
    # Delete the old result before anything else, so a run that stops early cannot leave a stale PASS.
    try:
        if os.path.isfile(OUT):
            os.remove(OUT)
    except Exception as ex:
        unreal.log("[T006D] could not remove the old result: %s" % ex)
    state["gen"] = script()
    state["t0_wall"] = time.monotonic()
    try:
        les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        loaded = les.load_level("/Game/Maps/DemoLevel")
        say("load DemoLevel for play: %s" % ("ok" if loaded else "returned False"))
    except Exception:
        say("could not load DemoLevel:\n" + traceback.format_exc())
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the door checks run after 2 s")


main()
