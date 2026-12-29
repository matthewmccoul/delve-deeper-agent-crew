# T006 town QA (brief work/T006/briefs/T006-qa-town.md), by walking as a player does.
# One script, two editor runs. PART 1 (t006_town_qa_test.py): fps on the town square; walk west out of the square;
# walk east from the mine road (0, 9000) up the slope. PART 2 (t006_town_qa2_test.py): from the start, the shop door
# (walk in, walk out); the torch barrel (take; light only if a call exists); walk to the mine with it; walk in; the
# first holder (place, take back); walk back out; one small house (in, out).
# Movement: add_movement_input each tick toward a point (walk) or along a direction (drive). Teleport only begins a
# check at its place. Writes each line when found; deletes its old result first; stops itself before the 45 s hold.
import math
import os
import time
import traceback

import unreal

PART = 2
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_town_qa_result.txt" if PART == 1 else "t006_town_qa2_result.txt")
TOWN = "TownLevel"
DUNGEON = "DemoLevel"
GUARD_WALL_S = 38.0                           # stop and write before the wrapper's 45 s hold closes the editor
SQUARE = (0.0, 0.0, 100.0)                    # ASSUMED centre of the town square (the brief does not give it)
OUTWARD_TARGET = (-9000.0, 0.0)               # west, past the fence (scan: fence at x -6350)
ROAD_START = (0.0, 9000.0, 100.0)             # the mine road, as the brief gives it
ROAD_TARGET = (9000.0, 9000.0)                # east to the side, past the fence (scan: x 6350)
MINE_DOOR_SPOT = (0.0, 10300.0, 100.0)        # walk-in start for the mine doorway, facing +Y (quest test)
DUNGEON_TOWN_DOOR = (5600.0, -100.0)          # short of the dungeon's town doorway (about (5600, -350))
FENCE_NEAR = 6000.0
FENCE_FAR = 6500.0
FENCE_LIMIT = 6600.0
APPROACH_CM = 110.0
INSIDE_CM = 350.0
ARRIVE_CM = 50.0
STUCK_S = 1.5
STUCK_CM = 10.0
STEP_NAMES = {
    1: ["square fps", "edge west", "edge east up the slope"],
    2: ["shop in and out", "barrel take", "torch light", "walk to mine", "mine in", "holder place and take back",
        "mine back out", "house in and out"],
}
DOOR_WORDS = ["interact", "open", "use", "press", "lock", "state"]
E_NAMES = ["press_interact", "interact", "on_interact", "press_use", "use"]
READ_NAMES = ["prompt_text", "state_text", "quest_state_text", "door_state_text", "save_state_text", "is_open",
              "is_locked", "last_message_text"]
LIGHT_NAMES = ["light_torch", "toggle_light", "ignite", "light", "equip_torch", "toggle_torch"]

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "drive": None, "drive_map": "", "walk": None,
         "walk_result": None, "handle": None, "done": False, "t0_wall": 0.0, "game_t": 0.0,
         "fps": [], "steps": set()}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T006T] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006T] " + str(msg))
    write_result()


def check(label, ok, detail=""):
    checks.append((label, bool(ok)))
    say("CHECK %s: %s %s" % (label, "PASS" if ok else "FAIL", detail))


def step(name):
    state["steps"].add(name)
    say("STEP %s: pawn %s" % (name, fmt(pawn_xyz())))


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


def actors_of(world):
    if world is None:
        return []
    try:
        return list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor))
    except Exception:
        return []


def label_of(a):
    parts = [class_name(a)]
    try:
        parts.append(str(a.get_name()))
    except Exception:
        pass
    try:
        parts += [str(t) for t in a.tags]
    except Exception:
        pass
    return " ".join(parts).lower()


def tags_of(a):
    try:
        return [str(t) for t in a.tags]
    except Exception:
        return []


def find(words):
    out = []
    for a in actors_of(get_world()):
        s = label_of(a)
        if any(w in s for w in words):
            out.append(a)
    return out


def loc2(a):
    loc = a.get_actor_location()
    return (loc.x, loc.y, loc.z)


def fmt(p):
    if p is None:
        return "none"
    if len(p) == 2:
        return "(%.0f, %.0f)" % (p[0], p[1])
    return "(%.0f, %.0f, %.0f)" % (p[0], p[1], p[2])


def pawn_xyz():
    pawn = get_pawn(get_world())
    if pawn is None:
        return None
    loc = pawn.get_actor_location()
    return (loc.x, loc.y, loc.z)


def dist2d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def teleport(p):
    pawn = get_pawn(get_world())
    if pawn is not None:
        pawn.set_actor_location(unreal.Vector(p[0], p[1], p[2]), False, True)


def front_point(loc, toward, dist_cm):
    # A point dist_cm from loc along the line toward 'toward' (negative dist_cm: the far side).
    vx = toward[0] - loc[0]
    vy = toward[1] - loc[1]
    n = math.hypot(vx, vy) or 1.0
    return (loc[0] + vx / n * dist_cm, loc[1] + vy / n * dist_cm, loc[2])


def nearest_to(actors, p):
    best, best_d = None, 1e12
    for a in actors:
        d = dist2d(loc2(a), p)
        if d < best_d:
            best, best_d = a, d
    return best, best_d


def in_map(name):
    return lambda: (name in map_name(get_world()))


def api_of(a, words):
    try:
        names = [n for n in dir(a) if not n.startswith("_") and any(w in n.lower() for w in words)]
    except Exception:
        names = []
    say("API %s %s: %s" % (class_name(a), a.get_name(), ", ".join(names[:30]) or "none match %s" % (words,)))


def read_of(a):
    out = []
    for n in READ_NAMES:
        try:
            v = getattr(a, n, None)
        except Exception:
            v = None
        if v is None:
            continue
        try:
            r = v() if callable(v) else v
        except Exception:
            continue
        out.append("%s=%r" % (n, r))
    return "; ".join(out) or "no readable text"


def press_e(a):
    # The same call the E key makes on an interactable: the first name that exists, called with False.
    for n in E_NAMES:
        f = getattr(a, n, None)
        if f is None or not callable(f):
            continue
        try:
            f(False)
        except TypeError:
            try:
                f()
            except Exception as ex:
                say("E call %s failed: %s" % (n, ex))
                return ""
        except Exception as ex:
            say("E call %s failed: %s" % (n, ex))
            return ""
        return n
    return ""


def walk_begin(target, timeout, label, radius):
    xyz = pawn_xyz() or (0.0, 0.0, 0.0)
    state["walk"] = {"target": target, "timeout": timeout, "label": label, "radius": radius, "t": 0.0,
                     "mark": xyz, "mark_t": 0.0, "path": 0.0, "last": xyz, "start": xyz,
                     "zmin": xyz[2], "zmax": xyz[2], "reason": "", "end": xyz}
    state["walk_result"] = None


def walk_tick(dt, world):
    w = state["walk"]
    pawn = get_pawn(world)
    xyz = pawn_xyz()
    if pawn is None or xyz is None:
        return
    w["t"] += dt
    w["path"] += dist2d(xyz, w["last"])
    w["last"] = xyz
    w["zmin"] = min(w["zmin"], xyz[2])
    w["zmax"] = max(w["zmax"], xyz[2])
    reason = None
    if dist2d(xyz, w["target"]) < w["radius"]:
        reason = "arrived"
    elif dist2d(xyz, w["mark"]) >= STUCK_CM:
        w["mark"] = xyz
        w["mark_t"] = w["t"]
    elif w["t"] - w["mark_t"] >= STUCK_S:
        reason = "stuck"
    elif w["t"] >= w["timeout"]:
        reason = "timeout"
    if reason is None:
        vx = w["target"][0] - xyz[0]
        vy = w["target"][1] - xyz[1]
        n = math.hypot(vx, vy)
        if n > 0.0:
            pawn.add_movement_input(unreal.Vector(vx / n, vy / n, 0.0), 1.0, False)
        return
    w["reason"] = reason
    w["end"] = xyz
    state["walk_result"] = w
    state["walk"] = None


def walk(target, timeout, label, radius=ARRIVE_CM):
    # Walk by movement input toward target. Stops on arrival, on a stall (stuck, no 10 cm in 1.5 s) or on timeout.
    walk_begin(target, timeout, label, radius)
    say("WALK %s: from %s toward %s, timeout %.0f s" % (label, fmt(state["walk"]["start"]), fmt(target), timeout))
    yield ("until", lambda: state["walk"] is None, timeout + 2.0)
    if state["walk"] is not None:
        w = state["walk"]
        w["reason"] = "no finish"
        w["end"] = pawn_xyz() or w["end"]
        state["walk"] = None
        state["walk_result"] = w
    w = state["walk_result"]
    say("WALK %s: %s at %s; walked %.0f cm in %.1f s (%.0f cm/s); z %.0f to %.0f"
        % (label, w["reason"], fmt(w["end"]), w["path"], w["t"], w["path"] / max(w["t"], 0.001),
           w["zmin"], w["zmax"]))
    return w


def drive(vec, expect_map, timeout, label):
    # Constant movement input in a world direction until the map becomes expect_map (or timeout).
    state["drive"] = vec
    state["drive_map"] = map_name(get_world())
    say("DRIVE %s: heading (%.0f, %.0f) from map %s, timeout %.0f s"
        % (label, vec.x, vec.y, state["drive_map"], timeout))
    yield ("until", in_map(expect_map), timeout)
    state["drive"] = None
    ok = expect_map in map_name(get_world())
    say("DRIVE %s: %s; map %s; pawn %s" % (label, "map changed" if ok else "map did not change",
                                           map_name(get_world()), fmt(pawn_xyz())))
    return ok


def edge_check(w, side):
    end = w["end"]
    sx, sy = end[0], end[1]
    if side == "west":
        at_fence = w["reason"] == "stuck" and -FENCE_FAR <= sx <= -FENCE_NEAR
    else:
        at_fence = w["reason"] == "stuck" and FENCE_NEAR <= sx <= FENCE_FAR
    fell = w["zmin"] < w["start"][2] - 150.0
    on_map = abs(sx) <= FENCE_LIMIT and -FENCE_LIMIT <= sy <= 12200.0
    still_town = TOWN in map_name(get_world())
    check("%s: the walk is stopped at the fence (reason stuck, |x| between %.0f and %.0f)"
          % (side, FENCE_NEAR, FENCE_FAR), at_fence,
          "reason %s at %s; a timeout means the walk was not long enough, not a fence result"
          % (w["reason"], fmt(end)))
    check("%s: no fall" % side, not fell, "z %.0f to %.0f from start %.0f" % (w["zmin"], w["zmax"], w["start"][2]))
    check("%s: stays on the map" % side, on_map, "end %s" % fmt(end))
    check("%s: still in TownLevel" % side, still_town, "map %s" % map_name(get_world()))


def door_visit(door, label, start):
    # Walk to the front of a door, press E (the call the key makes), walk in, walk out.
    loc = loc2(door)
    front = front_point(loc, start, APPROACH_CM)
    inside = front_point(loc, start, -INSIDE_CM)
    say("%s: found at %s; front %s; inside %s; names %s" % (label, fmt(loc), fmt(front), fmt(inside),
                                                            ",".join(tags_of(door)) or "no tags"))
    api_of(door, DOOR_WORDS)
    w1 = yield from walk(front, 12.0, label + ": to its front", ARRIVE_CM)
    check(label + ": reached its front", w1["reason"] == "arrived", "reason %s" % w1["reason"])
    if w1["reason"] != "arrived":
        return False
    before = read_of(door)
    fn = press_e(door)
    yield ("wait", 0.4)
    after = read_of(door)
    say("E on %s: called %s; before %s; after %s" % (label, fn or "NO E function", before, after))
    check(label + ": E calls a function", fn != "", "called %s" % (fn or "none"))
    w2 = yield from walk(inside, 8.0, label + ": walk in", ARRIVE_CM)
    check(label + ": walked in past the door", w2["reason"] == "arrived", "reason %s at %s"
          % (w2["reason"], fmt(w2["end"])))
    w3 = yield from walk(front, 8.0, label + ": walk out", ARRIVE_CM)
    check(label + ": walked back out", w3["reason"] == "arrived", "reason %s at %s"
          % (w3["reason"], fmt(w3["end"])))
    return w2["reason"] == "arrived" and w3["reason"] == "arrived"


def script_part1():
    yield ("wait", 1.0)
    name = map_name(get_world())
    step("square fps")
    check("starts in TownLevel", TOWN in name, "map %s, pawn %s" % (name, fmt(pawn_xyz())))
    teleport(SQUARE)                                  # begins the check at the square
    yield ("wait", 0.5)
    state["fps"] = []
    yield ("wait", 2.0)
    dts = [d for d in state["fps"] if d > 0.0]
    if dts:
        say("FPS town square, standing at %s: %d frames in %.1f s; average %.1f fps; lowest %.1f fps"
            % (fmt(SQUARE), len(dts), sum(dts), len(dts) / sum(dts), 1.0 / max(dts)))
    else:
        say("FPS town square: no frames counted")

    step("edge west")
    yield ("wait", 0.3)
    w = yield from walk(OUTWARD_TARGET, 12.0, "west out of the square", 40.0)
    edge_check(w, "west")

    step("edge east up the slope")
    teleport(ROAD_START)                              # begins the check at the mine road (0, 9000)
    yield ("wait", 0.4)
    w = yield from walk(ROAD_TARGET, 12.0, "east from the mine road (0, 9000), up the slope", 40.0)
    edge_check(w, "east")
    say("END PART 1: map %s, pawn %s" % (map_name(get_world()), fmt(pawn_xyz())))


def script_part2():
    yield ("wait", 1.0)
    name = map_name(get_world())
    check("starts in TownLevel", TOWN in name, "map %s, pawn %s" % (name, fmt(pawn_xyz())))
    doors = find(["door"])
    say("DOORS in %s: %d found" % (name, len(doors)))
    for a in doors[:30]:
        say("  door %s | %s | %s | tags %s" % (class_name(a), a.get_name(), fmt(loc2(a)),
                                              ",".join(tags_of(a)) or "none"))
    start = pawn_xyz() or SQUARE
    shops = [a for a in doors if "shop" in label_of(a)]

    step("shop in and out")
    shop = None
    if shops:
        shop, _ = nearest_to(shops, start)
        yield from door_visit(shop, "shop door", start)
    else:
        say("NOT RUN - shop door: no door actor with 'shop' in its name or tags in TownLevel")

    step("barrel take")
    barrels = find(["barrel"])
    if not barrels:
        say("NOT RUN - torch barrel: no barrel actor in TownLevel (the torch system is not in this build)")
    else:
        barrel, bd = nearest_to(barrels, pawn_xyz() or start)
        api_of(barrel, ["interact", "take", "press", "torch"])
        front = front_point(loc2(barrel), pawn_xyz() or start, APPROACH_CM)
        wb = yield from walk(front, 12.0, "barrel: to its front", ARRIVE_CM)
        check("barrel: reached its front", wb["reason"] == "arrived", "reason %s" % wb["reason"])
        if wb["reason"] == "arrived":
            before = read_of(barrel)
            fn = press_e(barrel)
            yield ("wait", 0.5)
            after = read_of(barrel)
            say("E on barrel: called %s; before %s; after %s" % (fn or "NO E function", before, after))
            check("E at the barrel takes a torch (text changed)", fn != "" and before != after,
                  "called %s" % (fn or "none"))

    step("torch light")
    pawn = get_pawn(get_world())
    torch_like = find(["torch"])
    for obj in ([pawn] if pawn is not None else []) + barrels[:1] + torch_like[:3]:
        api_of(obj, ["torch", "light", "lit", "equip", "ignite"])
    lit = False
    for obj in ([pawn] if pawn is not None else []) + torch_like[:3]:
        for n in LIGHT_NAMES:
            f = getattr(obj, n, None)
            if f is None or not callable(f):
                continue
            try:
                f()
            except Exception as ex:
                say("light call %s failed: %s" % (n, ex))
                break
            lit = True
            say("LIGHT called %s on %s" % (n, class_name(obj)))
            yield ("wait", 0.5)
            break
        if lit:
            break
    if not lit:
        say("NOT RUN - light it: no light or equip call found on the pawn or a torch (names above)")

    step("walk to mine")
    wm = yield from walk(MINE_DOOR_SPOT, 14.0, "town to the mine doorway with the torch", 80.0)
    check("reached the mine doorway", wm["reason"] == "arrived", "reason %s at %s"
          % (wm["reason"], fmt(wm["end"])))

    step("mine in")
    ok = yield from drive(unreal.Vector(0.0, 1.0, 0.0), DUNGEON, 6.0, "into the mine")
    check("walking into the mine loads DemoLevel", ok, "map %s" % map_name(get_world()))
    yield ("wait", 0.5)

    step("holder place and take back")
    holders = find(["holder", "sconce"])
    say("HOLDERS in %s: %d found" % (map_name(get_world()), len(holders)))
    if not holders:
        say("NOT RUN - torch holder: no holder actor in DemoLevel (the wall holders are not in this build)")
    else:
        pos = pawn_xyz() or start
        holder, hd = nearest_to(holders, pos)
        api_of(holder, ["interact", "place", "take", "torch", "holder", "empty"])
        front = front_point(loc2(holder), pos, APPROACH_CM)
        wh = yield from walk(front, 12.0, "holder: to its front", ARRIVE_CM)
        check("holder: reached its front", wh["reason"] == "arrived", "reason %s" % wh["reason"])
        if wh["reason"] == "arrived":
            before = read_of(holder)
            fn = press_e(holder)
            yield ("wait", 0.5)
            mid = read_of(holder)
            say("E on holder (place): called %s; before %s; after %s" % (fn or "NO E function", before, mid))
            check("E at the holder places the torch (text changed)", fn != "" and before != mid,
                  "called %s" % (fn or "none"))
            fn2 = press_e(holder)
            yield ("wait", 0.5)
            after = read_of(holder)
            say("E on holder (take back): called %s; after %s" % (fn2 or "NO E function", after))
            check("E again takes the torch back (text changed)", fn2 != "" and after != mid,
                  "called %s" % (fn2 or "none"))

    step("mine back out")
    wbk = yield from walk(DUNGEON_TOWN_DOOR, 14.0, "through the mine toward the town doorway", 60.0)
    check("walked back toward the town doorway", wbk["reason"] == "arrived", "reason %s at %s"
          % (wbk["reason"], fmt(wbk["end"])))
    ok = yield from drive(unreal.Vector(0.0, -1.0, 0.0), TOWN, 6.0, "out of the mine to town")
    check("walking back out loads TownLevel", ok, "map %s" % map_name(get_world()))
    yield ("wait", 0.5)

    step("house in and out")
    if TOWN not in map_name(get_world()):
        say("NOT RUN - house: not in TownLevel")
    else:
        doors = find(["door"])
        houses = [a for a in doors if "house" in label_of(a) or "cottage" in label_of(a)]
        house = None
        if houses:
            house, _ = nearest_to(houses, pawn_xyz() or start)
            say("HOUSE chosen by name")
        elif shop is not None:
            near = [a for a in doors if a.get_name() != shop.get_name() and dist2d(loc2(a), loc2(shop)) < 2500.0]
            if near:
                house, hd = nearest_to(near, loc2(shop))
                say("HOUSE chosen as the nearest non-shop door within 2500 cm of the shop (no name match), %.0f cm"
                    % hd)
        if house is None:
            say("NOT RUN - house: no house door found in TownLevel")
        else:
            yield from door_visit(house, "house door", pawn_xyz() or start)
    say("END PART 2: map %s, pawn %s" % (map_name(get_world()), fmt(pawn_xyz())))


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
    for name in STEP_NAMES[PART]:
        if name not in state["steps"]:
            say("NOT RUN - %s: not reached in this run (stopped earlier or by the wall-clock guard)" % name)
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
    say("CHECKS: %d of %d passed" % (len([c for c in checks if c[1]]), len(checks)))
    say("T006 TOWN QA PART %d: END (game clock %.1f s)" % (PART, state["game_t"]))
    write_result()


def tick(delta_seconds):
    if state["done"]:
        return
    try:
        if time.monotonic() - state["t0_wall"] > GUARD_WALL_S:
            say("GUARD: wall-clock limit reached at game clock %.1f s" % state["game_t"])
            finish()
            return
        dt = float(delta_seconds)
        state["game_t"] += dt
        if dt > 0.0:
            state["fps"].append(dt)
        world = get_world()
        name = map_name(world)
        if state["drive"] is not None and name and name != state["drive_map"]:
            say("level changed to %s; the drive stops" % name)
            state["drive"] = None
        if state["drive"] is not None:
            pawn = get_pawn(world)
            if pawn is not None:
                pawn.add_movement_input(state["drive"], 1.0, False)
        if state["walk"] is not None:
            walk_tick(dt, world)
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
        say("ERROR (game clock %.1f s):\n%s" % (state["game_t"], traceback.format_exc()))
        check("no script error", False)
        finish()


def main():
    try:
        if os.path.isfile(OUT):
            os.remove(OUT)
    except Exception as ex:
        unreal.log("[T006T] could not remove the old result: %s" % ex)
    state["gen"] = script_part1() if PART == 1 else script_part2()
    state["t0_wall"] = time.monotonic()
    try:
        les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        loaded = les.load_level("/Game/Maps/TownLevel")
        say("load TownLevel for play: %s" % ("ok" if loaded else "returned False"))
    except Exception:
        say("could not load TownLevel:\n" + traceback.format_exc())
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("PART %d requested; the script runs" % PART)


main()
