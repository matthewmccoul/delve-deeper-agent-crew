# T006 torch trip test (T006 brief, trip test): starts in the mine (DemoLevel), about 30 s of play.
# Setup (test only, the barrel is in town): fill the pack to three torches. Place one on a wall holder that passes the
# PROPOSAL geometry (2D: at least 60 cm from a door's opening segment, at least 170 cm from its hinge). Then go to town
# and back, through the real doorways (teleport to the doorway, walk in, arrive). All still there: two torches in the
# pack (unchanged burn: pack torches do not burn) and one on the wall holder. The wall torch lost the time of the trip.
# Time check (PROPOSAL tolerance): the wall torch's seconds drop by about the game seconds of the trip (max of 1.5 s
# or 25 %). Load time may or may not count, so the tolerance is loose; the measured numbers are written either way.
# Not tested here: a real E or T key press (the test calls the same functions) and walking inside the mine.
# Deletes its old result file first. Writes Tests/t006_torch_trip_result.txt after every check.
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_torch_trip_result.txt")
TOWN = "TownLevel"
TOWN_ASSET = "/Game/Maps/TownLevel"
DUNGEON = "DemoLevel"
DUNGEON_ASSET = "/Game/Maps/DemoLevel"
GUARD_WALL_S = 38.0                          # stop and write the result before the wrapper's 45 s hold closes the editor
FULL_SECONDS = 3600.0
OPEN_CM = 110.0                              # PROPOSAL: doorway length from the hinge
EDGE_CM = 60.0                               # PROPOSAL: holder clearance from an opening's edge
SWING_CM = 170.0                             # PROPOSAL: holder clearance from the hinge (swing plus margin)
STAND_OFFSETS = (90.0, 150.0, -90.0)

FROM_DUNGEON_SPAWN = (0.0, 10300.0, 100.0)   # walk-in start in town, facing -Y, just short of the mine doorway
FROM_DUNGEON_ARRIVAL = (0.0, 11350.0, 0.0)   # the from_dungeon spawn the town should place us on
FROM_TOWN_ARRIVAL = (5600.0, 0.0, 0.0)       # the from_town spawn the dungeon should place us on
ARRIVE_NEAR_CM = 300.0

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "drive": None, "drive_map": "", "handle": None,
         "done": False, "t0_wall": 0.0, "game_t": 0.0}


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


def seg_dist2d(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    if l2 == 0.0:
        return dist2d(p, a)
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2
    t = max(0.0, min(1.0, t))
    return dist2d(p, (a[0] + t * dx, a[1] + t * dy))


def holder_fault(h, doors):
    # Empty when the holder passes the PROPOSAL geometry against every door; else the reason.
    hp = xyz(h)
    for d in doors:
        o = xyz(d)
        f = d.get_actor_forward_vector()
        end = (o[0] + OPEN_CM * f.x, o[1] + OPEN_CM * f.y)
        if seg_dist2d(hp, o, end) < EDGE_CM:
            return "%.0f cm from door %s opening" % (seg_dist2d(hp, o, end), d.get_door_id())
        if dist2d(hp, o) < SWING_CM:
            return "%.0f cm from door %s hinge (swing)" % (dist2d(hp, o), d.get_door_id())
    return ""


def pawn_xyz():
    pawn = get_pawn(get_world())
    if pawn is None:
        return None
    loc = pawn.get_actor_location()
    return (loc.x, loc.y, loc.z)


def teleport(p):
    pawn = get_pawn(get_world())
    if pawn is not None:
        pawn.set_actor_location(unreal.Vector(p[0], p[1], p[2]), False, True)


def look_at(p):
    world = get_world()
    pawn = get_pawn(world)
    if pawn is None:
        return
    loc = pawn.get_actor_location()
    yaw = math.degrees(math.atan2(p[1] - loc.y, p[0] - loc.x))
    try:
        ctrl = unreal.GameplayStatics.get_player_controller(world, 0)
        ctrl.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-8.0, yaw=yaw))
    except Exception:
        say("look_at: could not set the view: " + traceback.format_exc())


def pawn_focus():
    pawn = get_pawn(get_world())
    if pawn is None:
        return None
    try:
        return pawn.get_focus()
    except Exception:
        say("get_focus is not reachable from Python:\n" + traceback.format_exc())
        return None


def bag():
    try:
        return unreal.DDTorchBag.get_bag(get_world())
    except Exception:
        say("bag not reachable (unreal.DDTorchBag.get_bag):\n" + traceback.format_exc())
        return None


def near_pred(p):
    def fn():
        xyz_now = pawn_xyz()
        return xyz_now is not None and dist2d(xyz_now, p) < ARRIVE_NEAR_CM
    return fn


def in_map(name):
    return lambda: (name in map_name(get_world()))


def stand_for(target, label):
    fwd = target.get_actor_forward_vector()
    p = xyz(target)
    fo = None
    for off in STAND_OFFSETS:
        teleport((p[0] + off * fwd.x, p[1] + off * fwd.y, 100.0))
        look_at(p)
        yield ("wait", 0.5)
        fo = pawn_focus()
        if fo is not None and fo.get_name() == target.get_name():
            break
    ok = fo is not None and fo.get_name() == target.get_name()
    check("%s: focus is its holder" % label, ok, "focus %s" % (fo.get_name() if fo is not None else "none"))
    return ok


def drive(vec, expect_map, timeout, label):
    # Walk in world direction vec until the map becomes expect_map or timeout (game seconds).
    state["drive"] = vec
    state["drive_map"] = map_name(get_world())
    say("DRIVE %s: heading %s from map %s (timeout %.1f s)" % (label, (vec.x, vec.y), state["drive_map"], timeout))
    yield ("until", in_map(expect_map), timeout)
    state["drive"] = None
    say("DRIVE %s ends: map %s, pawn %s" % (label, map_name(get_world()), pawn_xyz()))


def pack_text(b):
    try:
        return [round(float(s), 1) for s in b.pack_seconds()]
    except Exception:
        return []


def script():
    yield ("wait", 1.0)
    world = get_world()
    name = map_name(world)
    say("START map %s" % name)
    check("starts in DemoLevel", DUNGEON in name, "map %s" % name)

    holders = actors_named(world, "DDTorchHolder")
    doors = actors_named(world, "DDFloorDoor")
    passing = [h for h in holders if not holder_fault(h, doors)]
    check("a holder passes the geometry rule for placing", len(passing) >= 1,
          "%d holders, %d pass" % (len(holders), len(passing)))
    if not passing:
        return
    h = passing[0]
    hid = str(h.get_demo_id())
    say("INFO holder used: %s" % hid)
    say("NOT CHECKED: furniture, and open doorways with no door actor (no geometry in this test)")

    b = bag()
    if b is None:
        check("the torch bag is reachable from Python", False)
        return
    if b.has_lit_hand():
        b.toggle_hand()
    tries = 0
    while b.carried() < 3 and tries < 5:
        b.take_one()                                  # test setup: the barrel is in town
        tries += 1
    check("setup: three torches carried", int(b.carried()) == 3, "carried %d" % int(b.carried()))
    if int(b.carried()) < 3:
        return

    ok = yield from stand_for(h, "holder %s" % hid)
    if not ok:
        return
    h.press_e(False)                                  # place one on the wall holder
    yield ("wait", 0.3)
    check("placed one: the pack is two", int(b.carried()) == 2, "carried %d" % int(b.carried()))
    check("placed one: the holder holds it", int(b.placed_count()) == 1, "placed %d" % int(b.placed_count()))

    # Let the wall torch run a little in the mine before the trip, so the drop is measured from a known start.
    yield ("wait", 1.0)
    before_s = float(b.placed_seconds(hid))
    pack_before = pack_text(b)
    g0 = state["game_t"]
    say("BEFORE TRIP: wall torch %.1f s; pack %s; game clock %.2f s" % (before_s, pack_before, g0))
    check("the wall torch is burning before the trip", before_s > 0.0 and before_s < FULL_SECONDS,
          "%.1f s" % before_s)

    # Trip: mine to town.
    teleport((FROM_TOWN_ARRIVAL[0], FROM_TOWN_ARRIVAL[1], 100.0))   # walking height at the town doorway
    yield ("wait", 0.3)
    yield from drive(unreal.Vector(0.0, -1.0, 0.0), TOWN, 10.0, "mine back to town")
    name = map_name(get_world())
    check("walking out of the mine loads TownLevel", TOWN in name, "map %s" % name)
    yield ("until", near_pred(FROM_DUNGEON_ARRIVAL), 8.0)
    xyz_now = pawn_xyz()
    check("town arrival at from_dungeon (0, 11350)",
          xyz_now is not None and dist2d(xyz_now, FROM_DUNGEON_ARRIVAL) < ARRIVE_NEAR_CM, "pawn %s" % (xyz_now,))
    b = bag() or b
    check("in town: two torches in the pack", int(b.carried()) == 2 and len(pack_text(b)) == 2,
          "carried %d, pack %s" % (int(b.carried()), pack_text(b)))
    check("in town: one torch on the wall holder", int(b.placed_count()) == 1, "placed %d" % int(b.placed_count()))
    say("IN TOWN: wall torch %.1f s; pack %s; game clock %.2f s" % (float(b.placed_seconds(hid)), pack_text(b),
                                                                    state["game_t"]))

    # Trip: town to mine.
    teleport(FROM_DUNGEON_SPAWN)
    yield ("wait", 0.5)
    yield from drive(unreal.Vector(0.0, 1.0, 0.0), DUNGEON, 10.0, "town to mine doorway")
    name = map_name(get_world())
    check("walking into the mine doorway loads DemoLevel", DUNGEON in name, "map %s" % name)
    yield ("until", near_pred(FROM_TOWN_ARRIVAL), 8.0)
    xyz_now = pawn_xyz()
    check("dungeon arrival at from_town (5600, 0)",
          xyz_now is not None and dist2d(xyz_now, FROM_TOWN_ARRIVAL) < ARRIVE_NEAR_CM, "pawn %s" % (xyz_now,))

    # All still there, and the wall torch lost the time of the trip.
    b = bag() or b
    g1 = state["game_t"]
    after_s = float(b.placed_seconds(hid))
    pack_after = pack_text(b)
    elapsed = g1 - g0
    drop = before_s - after_s
    say("AFTER TRIP: wall torch %.1f s; pack %s; game clock %.2f s (elapsed %.2f s); drop %.2f s"
        % (after_s, pack_after, g1, elapsed, drop))
    check("back in the mine: two torches in the pack", int(b.carried()) == 2 and len(pack_after) == 2,
          "carried %d, pack %s" % (int(b.carried()), pack_after))
    check("the pack torches did not burn on the trip", pack_after == pack_before,
          "before %s, after %s" % (pack_before, pack_after))
    check("back in the mine: one torch still on the wall holder", int(b.placed_count()) == 1,
          "placed %d" % int(b.placed_count()))
    h2 = None
    for a in actors_named(get_world(), "DDTorchHolder"):
        if str(a.get_demo_id()) == hid:
            h2 = a
            break
    check("the same wall holder is found again", h2 is not None, "id %s" % hid)
    check("the wall torch lost time on the trip", drop > 0.5, "drop %.2f s" % drop)
    tol = max(1.5, 0.25 * elapsed)
    check("the wall torch lost about the trip's game time (PROPOSAL tolerance)", abs(drop - elapsed) <= tol,
          "drop %.2f s, elapsed %.2f s, tolerance %.2f s" % (drop, elapsed, tol))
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
    say("T006 TORCH TRIP TEST: %s" % ("PASS" if passed else "FAIL"))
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
        world = get_world()
        name = map_name(world)
        # An empty name means the world is still loading (get_world() is None); it is not a map change.
        if state["drive"] is not None and name and name != state["drive_map"]:
            say("level changed to %s; the drive stops" % name)
            state["drive"] = None
        if state["drive"] is not None:
            pawn = get_pawn(world)
            if pawn is not None:
                pawn.add_movement_input(state["drive"], 1.0, False)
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
        unreal.log("[T006T] could not remove the old result: %s" % ex)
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
    say("play requested; the torch trip script runs")


main()
