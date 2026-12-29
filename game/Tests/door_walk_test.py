# T004 door part B1 floor-by-walking test, extended in part C3 with door blocking checks.
# Walk: for each of the 16 halls of floor1_map_squares.json the pawn is teleported 120 units above a point on the
# hall's travel axis, and its Z is read after the drop settles. A standing pawn reads about 100. PASS only if every
# point stays above Z 50. Points (travel axis t, from the hall centre; the strips end at t = +-50):
#   t = -50 and +50  : the room-slab / strip meeting points
#   t = -45 and +45  : 5 inside each strip end
# The hall centre (t = 0) is where the door sits, so it is not walked. A point that reads above standing height is
# re-dropped once and read again, with the movement state logged (e08 Z 120 investigation).
# Blocking (C3): on the first plain door's hall, the pawn is teleported to t = -150 (inside the near room) and driven
# toward the closed door for 2 game s with add_movement_input (one input per tick). It must move at least 10 units
# (positive control: it was really driven) and must stop short of the door (t < -20). The door is then toggled open;
# 1.2 game s later the pawn is driven again for 2 game s and must get past t = +20.
# All waits are game seconds (the Slate post-tick DeltaSeconds accumulated). Writes Tests/door_walk_result.txt.
import json
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "door_walk_result.txt")
MAP_PATH = os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data", "floor1_map_squares.json")
PITCH = 800.0
DROP_Z = 120.0
SETTLE_S = 0.6         # game s after a drop before Z is read
START_WAIT_S = 1.0     # game s after play starts
RECHECK_WAIT_S = 1.5   # game s, for a point that reads above standing height
PASS_Z = 50.0
STANDING_Z = 100.0
NEAR_T = -150.0        # block test start, travel distance from the hall centre (inside the near room)
DRIVE_S = 2.0          # game s of driving per leg
OPEN_WAIT_S = 1.2      # game s after the toggle: door fully open (DOOR_SLIDE_SECONDS 0.7)
BLOCK_MIN_MOVE = 10.0  # closed leg: the pawn must move at least this far toward the door (positive control)
STOP_T = -20.0         # closed leg: the pawn must stay below this (short of the door)
PASS_T = 20.0          # open leg: the pawn must get past this
GUARD_WALL_S = 150.0   # wall-clock guard only

lines = []
state = {"game_t": 0.0, "wait": 0.0, "queue": [], "handle": None, "points": [], "results": [], "done": False,
         "drive_dir": None, "t0_wall": 0.0, "block": {}, "plain": None}


def say(msg):
    lines.append(str(msg))
    unreal.log("[DDWALK] " + str(msg))


def class_name(actor):
    try:
        return actor.get_class().get_name()
    except Exception:
        return ""


def tag_list(actor):
    try:
        return [str(t) for t in actor.tags]
    except Exception:
        return []


def span(n):
    return int(n.get("span_x", 1)), int(n.get("span_y", 1))


def host_of(nodes, n):
    if n.get("inside_room"):
        return nodes.get(n["inside_room"], n)
    return n


def find_hall_cells(a, b):
    asx, asy = span(a)
    bsx, bsy = span(b)
    for ya in range(a["y"], a["y"] + asy):
        for xa in range(a["x"], a["x"] + asx):
            for yb in range(b["y"], b["y"] + bsy):
                for xb in range(b["x"], b["x"] + bsx):
                    if abs(xa - xb) + abs(ya - yb) == 1:
                        return (xa, ya), (xb, yb)
    return None


def hall_rect(ca, cb):
    # ddsquare_layout.h: HallLen 100 along the joining axis, HallWid 200 across it.
    cx = (ca[0] + cb[0]) * 0.5 * PITCH
    cy = (ca[1] + cb[1]) * 0.5 * PITCH
    if ca[1] == cb[1]:
        ext_x, ext_y = 100.0, 200.0
    else:
        ext_x, ext_y = 200.0, 100.0
    return {"x0": cx - ext_x / 2, "x1": cx + ext_x / 2, "y0": cy - ext_y / 2, "y1": cy + ext_y / 2}


def halls_from_map():
    with open(MAP_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    nodes = {n["id"]: n for n in data.get("nodes", [])}
    halls = []
    for e in data.get("edges", []):
        a = host_of(nodes, nodes[e["from"]])
        b = host_of(nodes, nodes[e["to"]])
        cells = find_hall_cells(a, b)
        if cells is None:
            say("NO HALL CELLS for edge %s" % e["id"])
            continue
        halls.append((e["id"], e.get("door", "plain"), hall_rect(*cells)))
    return halls


def hall_axis_x(h):
    return (h["x1"] - h["x0"]) < (h["y1"] - h["y0"])  # travel axis is the short side


def hall_centre(h):
    return (h["x0"] + h["x1"]) * 0.5, (h["y0"] + h["y1"]) * 0.5


def local_t(loc, h):
    xm, ym = hall_centre(h)
    return (loc.x - xm) if hall_axis_x(h) else (loc.y - ym)


def walk_points(halls):
    pts = []
    for hid, door, h in halls:
        xm, ym = hall_centre(h)
        along_x = hall_axis_x(h)
        for t, label in ((-50, "meeting low"), (-45, "strip end low"), (45, "strip end high"), (50, "meeting high")):
            if along_x:
                x, y = xm + t, ym
            else:
                x, y = xm, ym + t
            pts.append((hid, door, label, x, y))
    return pts


def pawn_and_world():
    world = unreal.EditorLevelLibrary.get_game_world()
    pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
    return world, pawn


def blocker_of(actor):
    boxes = actor.get_components_by_class(unreal.BoxComponent)
    return boxes[0] if boxes else None


def collision_name(box):
    try:
        return str(box.get_collision_enabled()).split(".")[-1]
    except Exception as e:
        return "unknown (" + str(e) + ")"


def door_state(door):
    # Slide height from the blocker (blocker Z - root Z - 100), and whether the blocker collides.
    box = blocker_of(door)
    z = box.get_world_location().z - door.get_actor_location().z - 100.0
    blocking = "NOCOLLISION" not in collision_name(box).upper().replace("_", "")
    return z, blocking


def door_line(door, label):
    z, blocking = door_state(door)
    say("%s: slideZ %.2f blocking %s" % (label, z, blocking))
    return z, blocking


def movement_note(pawn):
    try:
        mv = pawn.get_component_by_class(unreal.CharacterMovementComponent)
        say("  movement: falling %s, mode %s" % (mv.is_falling(), mv.get_editor_property("movement_mode")))
    except Exception as e:
        say("  movement: not readable (%s)" % e)


def find_door(h, kind):
    world = unreal.EditorLevelLibrary.get_game_world()
    actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
    xm, ym = hall_centre(h)
    best, best_d = None, 1e9
    for a in actors:
        if not class_name(a).endswith("DDFloorDoor"):
            continue
        tags = tag_list(a)
        if "DDType:door" not in tags or ("DDDoor:" + kind) not in tags:
            continue
        loc = a.get_actor_location()
        d = ((loc.x - xm) ** 2 + (loc.y - ym) ** 2) ** 0.5
        if d < best_d:
            best, best_d = a, d
    return best, best_d


def make_drop(i):
    def fn():
        hid, door, label, x, y = state["points"][i]
        world, pawn = pawn_and_world()
        pawn.set_actor_location(unreal.Vector(x, y, DROP_Z), False, True)
    return fn


def make_read(i, recheck=False):
    def fn():
        hid, door, label, x, y = state["points"][i]
        world, pawn = pawn_and_world()
        z = round(pawn.get_actor_location().z, 2)
        state["results"].append({"hall": hid, "door": door, "label": label, "x": x, "y": y, "z": z,
                                 "recheck": recheck})
        status = "OK" if z > PASS_Z else "FELL"
        say("%s%s hall %s (%s) %s: X %.1f Y %.1f -> pawn Z %.2f" % ("RECHECK " if recheck else "", status,
                                                                    hid, door, label, x, y, z))
        if recheck:
            movement_note(pawn)
        elif z > STANDING_Z + 5.0:
            say("  above standing height at hall %s %s: re-dropping once to test" % (hid, label))
            state["queue"][0:0] = [(0.0, make_drop(i)), (RECHECK_WAIT_S, make_read(i, True))]
    return fn


def block_prep():
    hid, rect = state["plain"]
    door, dist = find_door(rect, "plain")
    if door is None:
        raise RuntimeError("no plain door found for hall %s" % hid)
    xm, ym = hall_centre(rect)
    if hall_axis_x(rect):
        x, y, d = xm + NEAR_T, ym, unreal.Vector(1.0, 0.0, 0.0)
    else:
        x, y, d = xm, ym + NEAR_T, unreal.Vector(0.0, 1.0, 0.0)
    world, pawn = pawn_and_world()
    pawn.set_actor_location(unreal.Vector(x, y, DROP_Z), False, True)
    state["block"]["door"] = door
    state["block"]["dir"] = d
    state["block"]["hall"] = hid
    say("BLOCK TEST: hall %s, plain door %s at XY distance %.1f from the hall centre; pawn set at t %.0f"
        % (hid, door.get_name(), dist, NEAR_T))
    door_line(door, "BLOCK door before drive (expect closed: slideZ 0, blocking True)")


def drive_start():
    state["drive_dir"] = state["block"]["dir"]


def drive_stop(label):
    state["drive_dir"] = None
    world, pawn = pawn_and_world()
    t = local_t(pawn.get_actor_location(), state["plain"][1])
    state["block"][label + "_t"] = t
    say("BLOCK %s leg: pawn local t %.2f (started at %.0f; door centre at 0; door face about -7.5)"
        % (label, t, NEAR_T))
    door_line(state["block"]["door"], "BLOCK door during %s leg" % label)
    if label == "closed":
        z, blocking = door_state(state["block"]["door"])
        state["block"]["closed_slide"] = z
        state["block"]["closed_blocking"] = blocking
    else:
        z, blocking = door_state(state["block"]["door"])
        state["block"]["open_slide"] = z
        state["block"]["open_blocking"] = blocking


def toggle_open():
    result = state["block"]["door"].toggle_door()
    state["block"]["toggle_result"] = result
    say("BLOCK toggle (expect open, returned True): returned %s" % result)


def arm():
    state["wait"] = state["queue"][0][0] if state["queue"] else 0.0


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
    walk = [r for r in state["results"] if not r["recheck"]]
    rechecks = [r for r in state["results"] if r["recheck"]]
    fells = [r for r in walk if r["z"] is None or r["z"] <= PASS_Z]
    zs = [r["z"] for r in walk if r["z"] is not None]
    walk_ok = len(walk) == len(state["points"]) and not fells
    say("WALK POINTS: %d of %d; lowest Z %s; points at or below Z %.0f: %d"
        % (len(walk), len(state["points"]), ("%.2f" % min(zs)) if zs else "none", PASS_Z, len(fells)))
    for r in fells:
        say("FELL hall %s (%s) %s at X %.1f Y %.1f: Z %s" % (r["hall"], r["door"], r["label"], r["x"], r["y"], r["z"]))
    say("RECHECKS: %d; still at or below standing height after re-drop: %d"
        % (len(rechecks), len([r for r in rechecks if r["z"] <= STANDING_Z + 5.0 and r["z"] > PASS_Z])))
    b = state["block"]
    closed_t = b.get("closed_t")
    open_t = b.get("open_t")
    moved = closed_t is not None and closed_t > NEAR_T + BLOCK_MIN_MOVE
    closed_ok = (moved and closed_t < STOP_T and abs(b.get("closed_slide", 999.0)) < 0.5
                 and b.get("closed_blocking") is True)
    open_ok = (open_t is not None and open_t > PASS_T and abs(b.get("open_slide", 0.0) - 200.0) < 1.0
               and b.get("open_blocking") is False)
    block_ok = closed_ok and open_ok
    say("BLOCK RESULT: closed leg t %s (driven: %s, stops short: %s, closed slide %s blocking %s); open leg t %s "
        "(passes: %s, open slide %s blocking %s)"
        % (("%.2f" % closed_t) if closed_t is not None else "none", moved,
           (closed_t is not None and closed_t < STOP_T), b.get("closed_slide"), b.get("closed_blocking"),
           ("%.2f" % open_t) if open_t is not None else "none", (open_t is not None and open_t > PASS_T),
           b.get("open_slide"), b.get("open_blocking")))
    say("DOOR WALK TEST: %s" % ("PASS" if walk_ok else "DIFFERS"))
    say("DOOR BLOCK TEST: %s" % ("PASS" if block_ok else "DIFFERS"))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def tick(delta_seconds):
    if state["done"]:
        return
    try:
        if time.monotonic() - state["t0_wall"] > GUARD_WALL_S:
            say("GUARD: wall-clock limit reached before the script finished (game clock %.3f s)" % state["game_t"])
            finish()
            return
        dt = float(delta_seconds)
        state["game_t"] += dt
        if state["drive_dir"] is not None:
            world, pawn = pawn_and_world()
            pawn.add_movement_input(state["drive_dir"], 1.0, False)
        if state["wait"] > 0.0:
            state["wait"] -= dt
            if state["wait"] > 0.0:
                return
        if not state["queue"]:
            finish()
            return
        _, fn = state["queue"].pop(0)
        fn()
        arm()
    except Exception:
        say("ERROR (game clock %.3f s):\n%s" % (state["game_t"], traceback.format_exc()))
        finish()


def main():
    halls = halls_from_map()
    state["points"] = walk_points(halls)
    plain = [h for h in halls if h[1] == "plain"]
    state["plain"] = (plain[0][0], plain[0][2]) if plain else None
    say("MAP floor1_map_squares.json: halls %d; walk points %d (4 per hall: t = -50, -45, +45, +50); "
        "plain hall for the block test: %s" % (len(halls), len(state["points"]),
                                                state["plain"][0] if state["plain"] else "none"))
    queue = [(START_WAIT_S, lambda: say("play started; walk begins (waits are game seconds)"))]
    for i in range(len(state["points"])):
        queue.append((0.0, make_drop(i)))
        queue.append((SETTLE_S, make_read(i)))
    queue += [
        (0.0, block_prep),
        (SETTLE_S, drive_start),
        (DRIVE_S, lambda: drive_stop("closed")),
        (0.0, toggle_open),
        (OPEN_WAIT_S, drive_start),
        (DRIVE_S, lambda: drive_stop("open")),
        (0.0, finish),
    ]
    state["queue"] = queue
    arm()
    state["t0_wall"] = time.monotonic()
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; walking %d points, then the block test" % len(state["points"]))


main()
