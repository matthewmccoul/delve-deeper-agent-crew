# T004 part C: floor doors (ADDFloorDoor) in play, read back at game-time checkpoints.
# Every wait is counted in game seconds: the Slate post-tick callback adds its DeltaSeconds to a game clock and
# each step runs when its wait has passed (no wall-clock sleeps). Checkpoints: 0.35 s and 1.2 s after each toggle
# (DOOR_SLIDE_SECONDS is 0.7). Reads the door's real state: slide height (blocker Z - root Z - 100), collision,
# and the UPROPERTY Progress and bTargetOpen through get_editor_property. Also calls ToggleDoor on one plain, one
# locked and one stuck door. Writes Tests/door_mech_result.txt. Runs in the visible editor only (unreal_test.sh).
import os
import time
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "door_mech_result.txt")
PITCH = 800.0
EXPECT_DOORS = 16
START_S = 1.0          # game seconds after play starts before setup
MID_S = 0.35           # game seconds after a toggle: first checkpoint
END_S = 0.85           # added to MID_S: 1.2 game seconds after a toggle (the second checkpoint)
GUARD_WALL_S = 90.0    # wall-clock guard only: stops the test if game time never advances

state = {"handle": None, "t0_wall": 0.0, "game_t": 0.0, "wait": 0.0, "lines": [], "queue": [],
         "done": False, "doors": [], "floor": None, "toggle_t": 0.0, "fails": 0,
         "prop_used": {}}


def say(msg):
    state["lines"].append(msg)
    unreal.log("[DDMECH] " + msg)


def check(name, ok, detail):
    if not ok:
        state["fails"] += 1
    say("CHECK %s: %s (%s)" % (name, "PASS" if ok else "DIFFER", detail))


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


def tag_value(actor, prefix):
    for t in tag_list(actor):
        if t.startswith(prefix):
            return t.split(":", 1)[1]
    return "?"


def blocker_of(actor):
    boxes = actor.get_components_by_class(unreal.BoxComponent)
    return boxes[0] if boxes else None


def slide_z(actor):
    # Blocker sits 100 above the slide, and the slide sits on the door root: slide height = blocker Z - root Z - 100.
    box = blocker_of(actor)
    return box.get_world_location().z - actor.get_actor_location().z - 100.0


def collision_name(box):
    try:
        return str(box.get_collision_enabled()).split(".")[-1]
    except Exception as e:
        return "unknown (" + str(e) + ")"


def is_blocking(box):
    return "NOCOLLISION" not in collision_name(box).upper().replace("_", "")


def extent_text(box):
    try:
        e = box.get_unscaled_box_extent()
    except Exception:
        e = box.get_editor_property("box_extent")
    return "(%.2f, %.2f, %.2f)" % (e.x, e.y, e.z)


def read_prop(actor, names, key):
    for n in names:
        try:
            value = actor.get_editor_property(n)
            state["prop_used"][key] = n
            return value
        except Exception:
            pass
    return None


def near_mod(value, target):
    m = value % PITCH
    d = abs(m - target)
    return min(d, PITCH - d) < 1.0


def hall_check(actor):
    # Walk along X (yaw 0): hall centre is 400 off a room centre in X, on a room row in Y. Walk along Y (yaw 90): the reverse.
    local = actor.get_actor_location() - state["floor"].get_actor_location()
    yaw = actor.get_actor_rotation().yaw % 180.0
    if abs(yaw) < 1.0 or abs(yaw - 180.0) < 1.0:
        ok = near_mod(local.x, 400.0) and near_mod(local.y, 0.0)
        axis = "X"
    else:
        ok = near_mod(local.x, 0.0) and near_mod(local.y, 400.0)
        axis = "Y"
    return ok, axis, local


def describe(actor, label):
    box = blocker_of(actor)
    ok, axis, local = hall_check(actor)
    say("%s: id=%s kind=%s local=(%.1f, %.1f, %.1f) yaw=%.1f walk=%s hallOK=%s slideZ=%.2f collision=%s extent=%s" % (
        label, tag_value(actor, "DDId:"), tag_value(actor, "DDDoor:"), local.x, local.y, local.z,
        actor.get_actor_rotation().yaw, axis, ok, slide_z(actor), collision_name(box), extent_text(box)))


def state_line(actor, label, since_toggle=True):
    box = blocker_of(actor)
    progress = read_prop(actor, ["progress", "Progress"], "progress")
    target = read_prop(actor, ["b_target_open", "bTargetOpen"], "bTargetOpen")
    if target is None:
        try:
            target = actor.is_open_target()
        except Exception as e:
            target = "unknown (" + str(e) + ")"
    elapsed = state["game_t"] - state["toggle_t"] if since_toggle else 0.0
    say("%s: t+%.3f game s id=%s slideZ=%.2f progress=%s openTarget=%s collision=%s blocking=%s" % (
        label, elapsed, tag_value(actor, "DDId:"), slide_z(actor),
        ("%.3f" % progress) if progress is not None else "unreadable", target,
        collision_name(box), is_blocking(box)))
    return slide_z(actor), progress, target, is_blocking(box)


def check_closed(actor, name):
    z, prog, target, blocking = state_line(actor, name + " read", since_toggle=False)
    check(name + " closed", abs(z) < 0.5 and blocking and target is False,
          "Z %.2f expect 0, blocking %s expect True, openTarget %s expect False" % (z, blocking, target))


def check_mid(actor, name, expect_open):
    z, prog, target, blocking = state_line(actor, name)
    frac = z / 200.0
    check(name + " mid-slide", 0.3 <= frac <= 0.7 and blocking,
          "Z %.2f = %.2f of full travel, expect 0.3 to 0.7 (eased 0.5 gives Z 100); blocking %s" % (z, frac, blocking))


def check_end(actor, name, expect_open):
    z, prog, target, blocking = state_line(actor, name)
    if expect_open:
        ok = abs(z - 200.0) < 1.0 and not blocking and target is True
        expect = "Z 200 expect, not blocking, openTarget True"
    else:
        ok = abs(z) < 0.5 and blocking and target is False
        expect = "Z 0 expect, blocking, openTarget False"
    check(name, ok, "Z %.2f, blocking %s, openTarget %s; %s" % (z, blocking, target, expect))


def pick(kind):
    for d in state["doors"]:
        if tag_value(d, "DDDoor:") == kind:
            return d
    return None


def do_toggle(actor, label, expect):
    state["toggle_t"] = state["game_t"]
    result = actor.toggle_door()
    say("%s: ToggleDoor returned %s (expect %s)" % (label, result, expect))
    check(label.split(" (")[0], result is expect, "returned %s expect %s" % (result, expect))


def arm():
    state["wait"] = state["queue"][0][0] if state["queue"] else 0.0


def setup():
    world = unreal.EditorLevelLibrary.get_game_world()
    actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
    floors = [a for a in actors if "DDFloorMapActor" in class_name(a)]
    doors = [a for a in actors if class_name(a).endswith("DDFloorDoor") and "DDType:door" in tag_list(a)]
    if not floors:
        raise RuntimeError("no DDFloorMapActor in the play world")
    state["floor"] = floors[0]
    state["doors"] = doors
    say("DOOR COUNT: %d (expect %d)" % (len(doors), EXPECT_DOORS))
    kinds = {}
    for d in doors:
        k = tag_value(d, "DDDoor:")
        kinds[k] = kinds.get(k, 0) + 1
    say("KINDS: " + ", ".join("%s=%d" % (k, kinds[k]) for k in sorted(kinds)))
    for d in sorted(doors, key=lambda a: tag_value(a, "DDId:")):
        describe(d, "DOOR")
    plain = pick("plain")
    locked = pick("locked")
    stuck = pick("stuck")
    if plain is None or locked is None or stuck is None:
        raise RuntimeError("missing a plain, locked or stuck door")
    say("PICKED: plain=%s locked=%s stuck=%s" % (tag_value(plain, "DDId:"), tag_value(locked, "DDId:"),
                                                 tag_value(stuck, "DDId:")))
    state["queue"] = [
        (0.5, lambda: check_closed(plain, "plain before")),
        (0.5, lambda: do_toggle(plain, "plain toggle 1 (expect open)", True)),
        (MID_S, lambda: check_mid(plain, "plain at 0.35 s after toggle 1", True)),
        (END_S, lambda: check_end(plain, "plain at 1.2 s after toggle 1 (open)", True)),
        (0.5, lambda: do_toggle(plain, "plain toggle 2 (expect closed)", True)),
        (MID_S, lambda: check_mid(plain, "plain at 0.35 s after toggle 2", False)),
        (END_S, lambda: check_end(plain, "plain at 1.2 s after toggle 2 (closed)", False)),
        (0.5, lambda: do_toggle(locked, "locked toggle (expect false, stays closed)", False)),
        (0.6, lambda: check_end(locked, "locked after toggle (closed)", False)),
        (0.5, lambda: do_toggle(stuck, "stuck toggle (expect false, stays closed)", False)),
        (0.6, lambda: check_end(stuck, "stuck after toggle (closed)", False)),
        (0.2, lambda: say("C4 HandleInteract on a plain door marker: NOT RUN - HandleInteract and Interact are not "
                          "UFUNCTIONs (DDDemoDirector.h line 37, DDDemoInteractable.h line 43); no Python-reachable "
                          "path without a new test hook.")),
        (0.1, lambda: None),
    ]
    arm()


def finish():
    state["done"] = True
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    except Exception as e:
        say("END PLAY ERROR " + str(e))
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    say("PROPERTY NAMES USED: %s" % state["prop_used"])
    say("GAME CLOCK at end: %.3f game s; FAILED CHECKS: %d" % (state["game_t"], state["fails"]))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(state["lines"]) + "\n")
    unreal.log("[DDMECH] DONE, wrote " + OUT)


def tick(delta_seconds):
    if state["done"]:
        return
    try:
        if time.monotonic() - state["t0_wall"] > GUARD_WALL_S:
            say("GUARD: wall-clock limit reached before the script finished (game clock %.3f s)" % state["game_t"])
            finish()
            return
        state["game_t"] += float(delta_seconds)
        if state["wait"] > 0.0:
            state["wait"] -= float(delta_seconds)
            if state["wait"] > 0.0:
                return
        if not state["queue"]:
            finish()
            return
        _, fn = state["queue"].pop(0)
        fn()
        arm()
    except Exception as e:
        say("ERROR " + str(e))
        finish()


state["queue"] = [(START_S, setup)]
state["wait"] = START_S  # the first step waits START_S game seconds (arm() sets the later waits)
state["t0_wall"] = time.monotonic()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
state["handle"] = unreal.register_slate_post_tick_callback(tick)
say("door_mech_test: play requested; waits counted in game seconds")
