# T006 torch wall test (T006 brief, wall-holder test): in the mine (DemoLevel), about 30 s of play.
# Count the wall holders (DDTorchHolder). None may be within 60 cm of a door's opening edge or inside a door's swing.
# PROPOSAL geometry (2D, cm): the opening is the segment from the door's origin (its hinge) to origin + 110 x the door's
# forward vector; a holder must be at least 60 from that segment and at least 170 from the hinge.
# Not checked here: furniture, and open doorways that have no door actor (reported as NOT CHECKED in the result).
# Then, on the first holder that passes: place one torch (the pack is one fewer); take it back; place again, set it to
# 2 s left, wait, and the holder is empty afterward.
# Waits are game seconds (Slate post-tick DeltaSeconds). The bag is reached with unreal.DDTorchBag.get_bag(world).
# Not tested here: a real E key press (the test calls the holder's press-E path, PressE). The bag is filled directly
# (take_one, test setup only) because the barrel is in town.
# Deletes its old result file first. Writes Tests/t006_torch_wall_result.txt after every check.
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_torch_wall_result.txt")
DUNGEON = "DemoLevel"
DUNGEON_ASSET = "/Game/Maps/DemoLevel"
GUARD_WALL_S = 38.0                          # stop and write the result before the wrapper's 45 s hold closes the editor
FULL_SECONDS = 3600.0
OPEN_CM = 110.0                              # PROPOSAL: doorway length from the hinge
EDGE_CM = 60.0                               # PROPOSAL: holder clearance from an opening's edge
SWING_CM = 170.0                             # PROPOSAL: holder clearance from the hinge (swing plus margin)
STAND_OFFSETS = (90.0, 150.0, -90.0)

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "handle": None,
         "done": False, "t0_wall": 0.0, "game_t": 0.0}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as ex:
        unreal.log("[T006W] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006W] " + str(msg))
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
        ds = seg_dist2d(hp, o, end)
        dh = dist2d(hp, o)
        if ds < EDGE_CM:
            return "%.0f cm from door %s opening" % (ds, d.get_door_id())
        if dh < SWING_CM:
            return "%.0f cm from door %s hinge (swing)" % (dh, d.get_door_id())
    return ""


def actor_by_id(actors, hid):
    for a in actors:
        if str(a.get_demo_id()) == hid:
            return a
    return None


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


def script():
    yield ("wait", 1.0)
    world = get_world()
    name = map_name(world)
    say("START map %s" % name)
    check("starts in DemoLevel", DUNGEON in name, "map %s" % name)

    holders = actors_named(world, "DDTorchHolder")
    doors = actors_named(world, "DDFloorDoor")
    check("the wall holders are found", len(holders) >= 1, "%d holders, %d doors" % (len(holders), len(doors)))
    if not holders:
        return
    say("INFO holders counted: %d" % len(holders))

    passing = []
    faults = []
    for h in holders:
        why = holder_fault(h, doors)
        if why:
            faults.append("%s (%s)" % (h.get_demo_id(), why))
        else:
            passing.append(h)
    check("no holder is within 60 cm of an opening's edge or in a door's swing", not faults,
          "faults: %s" % ("; ".join(faults) if faults else "none"))
    say("NOT CHECKED: furniture, and open doorways with no door actor (no geometry in this test)")
    if not passing:
        check("at least one holder passes the geometry to test placing", False)
        return
    h = passing[0]
    hid = str(h.get_demo_id())
    say("INFO holder used: %s" % hid)

    b = bag()
    if b is None:
        check("the torch bag is reachable from Python", False)
        return
    if b.has_lit_hand():
        b.toggle_hand()
    tries = 0
    while b.carried() < 2 and tries < 3:
        b.take_one()                                  # test setup: the barrel is in town
        tries += 1
    carried0 = int(b.carried())
    placed0 = int(b.placed_count())
    check("setup: at least two torches carried", carried0 >= 2, "carried %d" % carried0)
    if carried0 < 1:
        return

    ok = yield from stand_for(h, "holder %s" % hid)
    if not ok:
        return

    # Place one: the pack is one fewer.
    h.press_e(False)
    yield ("wait", 0.3)
    check("placing one: the pack is one fewer", int(b.carried()) == carried0 - 1,
          "carried %d -> %d" % (carried0, int(b.carried())))
    check("placing one: the holder holds it, one more placed", int(b.placed_count()) == placed0 + 1,
          "placed %d -> %d" % (placed0, int(b.placed_count())))
    check("the placed torch has its hour", float(b.placed_seconds(hid)) > FULL_SECONDS - 10.0,
          "placed %.1f s" % float(b.placed_seconds(hid)))

    # Take it back.
    h.press_e(False)
    yield ("wait", 0.3)
    check("taking it back: the pack has it again", int(b.carried()) == carried0, "carried %d" % int(b.carried()))
    check("taking it back: the holder is empty", float(b.placed_seconds(hid)) == 0.0,
          "placed %.1f s" % float(b.placed_seconds(hid)))

    # Place again, leave it with 2 s, and the holder is empty afterward.
    h.press_e(False)
    yield ("wait", 0.3)
    b.set_placed_seconds(hid, 2.0)
    yield ("wait", 3.0)
    check("with 2 s left the placed torch goes out", float(b.placed_seconds(hid)) == 0.0,
          "placed %.1f s" % float(b.placed_seconds(hid)))
    check("the holder is empty afterward", int(b.placed_count()) == placed0, "placed %d" % int(b.placed_count()))
    check("the burnt torch is not returned (one fewer carried)", int(b.carried()) == carried0 - 1,
          "carried %d" % int(b.carried()))
    say("END map %s" % map_name(get_world()))


def run_ready(cur):
    if cur is None:
        return True
    if cur[0] == "wait":
        return state["elapsed"] >= cur[1]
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
    say("T006 TORCH WALL TEST: %s" % ("PASS" if passed else "FAIL"))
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
        unreal.log("[T006W] could not remove the old result: %s" % ex)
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
    say("play requested; the wall torch script runs")


main()
