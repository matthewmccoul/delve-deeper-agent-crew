# T006 wander test (T006 brief step 2): the dungeon's creatures wander and play their Flavor, over a 30 s game-clock window.
# Loads DemoLevel and begins play. The player stands where the dungeon's arrival puts them (no input, no teleport).
# For 30 s it records each creature's position and which animation is playing. Then, for any model that did not play
# Flavor on its own in that window (creatures beyond 4000 cm do not tick), it makes one test call to that model's
# Flavor clip (ADDSceneCreature.TestPlayFlavor, allowed by the brief) and reads the clip name back. Then it moves the
# player to the bandit camp and samples the frame rate for 3 s there.
# Checks: (1) most creatures within 4000 cm of the player move at least 40 cm; (2) the bandit_boss stays put (it has no
# walking); (3) each of the five models plays its Flavor clip, on its own or by the test call, recorded separately;
# (4) no creature ends more than 262 cm from its home (its walk targets are 100-250 cm from home).
# NOT RUN here: the walls, the room bounds and the openings. The creature code checks those with wall sweeps and door
# distances; this test does not read the room geometry, so it cannot prove a creature never stands in a wall or opening.
# Deletes its old result file first. Writes Tests/t006_wander_result.txt after every check.
# Waits are game seconds (Slate post-tick DeltaSeconds). Stops itself before the wrapper's 45 s hold ends.
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_wander_result.txt")
DUNGEON = "DemoLevel"
MODELS = ["mon_1", "mon_2", "mon_3", "bandit", "bandit_boss"]
WINDOW_S = 30.0                  # the wander window (game seconds)
CAMP_FPS_S = 3.0                 # frame-rate sample at the bandit camp (game seconds)
GUARD_WALL_S = 42.0              # stop and write the result before the wrapper's 45 s hold ends
TICK_RANGE_CM = 4000.0           # creatures tick only within this distance of the player
MOVED_CM = 40.0                  # a creature that ends this far from its start has moved
HOME_LIMIT_CM = 262.0            # walk targets are 100-250 cm from home; 12 cm tolerance
BOSS_STILL_CM = 5.0              # the boss must not move more than this
CAMP_STAND = (4956.0, 3610.0, 100.0)   # 300 cm south of fig_camp_bandit_1 (dungeon_layout.json); the room is not read here

lines = []
checks = []
state = {"gen": None, "cur": None, "elapsed": 0.0, "handle": None, "done": False, "t0_wall": 0.0,
         "game_t": 0.0, "creatures": [], "start": {}, "maxhome": {}, "flavor_seen": {}, "range_ids": set(),
         "fps_frames": 0, "fps_time": 0.0, "phase": "", "no_anim_readback": False, "called": {}}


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


def xyz_of(actor):
    loc = actor.get_actor_location()
    return (loc.x, loc.y, loc.z)


def dist3(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5


def dist2d(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def model_of(actor):
    # The creature's skeletal mesh asset name (the model name, e.g. "mon_1").
    try:
        mesh = actor.get_component_by_class(unreal.SkeletalMeshComponent)
        if mesh is None:
            return ""
        sk = mesh.get_editor_property("skeletal_mesh_asset")
        return str(sk.get_name()) if sk is not None else ""
    except Exception:
        return ""


def mesh_of(actor):
    try:
        return actor.get_component_by_class(unreal.SkeletalMeshComponent)
    except Exception:
        return None


def playing_clip(actor):
    # The name of the clip the creature last asked its mesh to play, from ADDSceneCreature.CurrentClipName()
    # (the creature's own record). "" when it cannot be read; the test then reports that, it does not guess.
    try:
        return str(actor.current_clip_name())
    except Exception:
        state["no_anim_readback"] = True
        return ""


def pawn_xyz():
    pawn = get_pawn(get_world())
    return xyz_of(pawn) if pawn is not None else None


def teleport(p):
    pawn = get_pawn(get_world())
    if pawn is not None:
        pawn.set_actor_location(unreal.Vector(p[0], p[1], p[2]), False, True)


def script():
    # Phase 0: the dungeon is loaded and the player is in it.
    yield ("wait", 1.0)
    name = map_name(get_world())
    say("START map %s" % name)
    check("starts in DemoLevel", DUNGEON in name, "map %s" % name)
    creatures = actors_named(get_world(), "SceneCreature")
    state["creatures"] = creatures
    say("creatures found: %d" % len(creatures))
    check("creature actors exist in the dungeon", len(creatures) > 0, "count %d" % len(creatures))
    pawn = pawn_xyz()
    start = {}
    for c in creatures:
        start[id(c)] = xyz_of(c)
    state["start"] = start
    state["pawn_start"] = pawn
    for c in creatures:
        d = dist3(xyz_of(c), pawn) if pawn is not None else 1e12
        if d < TICK_RANGE_CM:
            state["range_ids"].add(id(c))
    say("player at %s; %d creatures within %d cm" % (pawn, len(state["range_ids"]), TICK_RANGE_CM))

    # Phase 1: the 30 s wander window; sampling happens in tick().
    state["phase"] = "wander"
    yield ("wait", WINDOW_S)
    state["phase"] = "done_wander"

    # Score the window: one line per creature, then the checks.
    for c in state["creatures"]:
        cid = id(c)
        if cid not in state["start"]:
            continue
        disp = dist3(xyz_of(c), state["start"][cid])
        say("  %s moved %.1f cm (in range %s)" % (model_of(c), disp, cid in state["range_ids"]))

    in_range = [c for c in state["creatures"] if id(c) in state["range_ids"] and model_of(c) != "bandit_boss"]
    moved_n = sum(1 for c in in_range if dist3(xyz_of(c), state["start"][id(c)]) >= MOVED_CM)
    frac = (moved_n / float(len(in_range))) if in_range else 0.0
    check("most creatures in range move in 30 s", in_range and frac >= 2.0 / 3.0,
          "%d of %d moved >= %d cm" % (moved_n, len(in_range), MOVED_CM))

    bosses = [c for c in state["creatures"] if model_of(c) == "bandit_boss"]
    for b in bosses:
        disp = dist3(xyz_of(b), state["start"][id(b)])
        check("bandit_boss stays in place", disp <= BOSS_STILL_CM, "moved %.1f cm" % disp)
    if not bosses:
        check("bandit_boss found", False, "no bandit_boss creature")

    # Flavor: a model that did not play Flavor on its own in the window gets one test call to its Flavor clip.
    # The call and the clip name read back are kept apart from the natural plays.
    state["phase"] = "flavor_call"
    for m in MODELS:
        if state["flavor_seen"].get(m, 0) > 0:
            continue
        cands = [c for c in state["creatures"] if model_of(c) == m]
        if not cands:
            continue
        c = cands[0]
        try:
            c.test_play_flavor()
        except Exception:
            say("could not call test_play_flavor on %s:\n%s" % (m, traceback.format_exc()))
            state["called"][m] = ""
            continue
        state["called"][m] = playing_clip(c)
    yield ("wait", 0.5)
    state["phase"] = "done_flavor"
    for m in MODELS:
        seen = state["flavor_seen"].get(m, 0)
        if seen > 0:
            check("%s plays Flavor" % m, True, "on its own in the window, Flavor samples %d" % seen)
        else:
            clip = state["called"].get(m, "")
            ok = "flavor" in clip.lower()
            check("%s plays Flavor" % m, ok,
                  "NOT on its own in the window (out of tick range or not chosen); test call played '%s'" % clip)
    if state["no_anim_readback"]:
        say("NOTE: the clip name could not be read from the creature (CurrentClipName); the Flavor checks above are not reliable")

    far = list(state["maxhome"].values())
    worst = max(far) if far else 0.0
    check("no creature strays past 262 cm from home", worst <= HOME_LIMIT_CM, "largest distance from home %.1f cm" % worst)

    # Phase 2: the bandit camp, frame rate.
    state["phase"] = "camp"
    teleport(CAMP_STAND)
    yield ("wait", 0.5)
    state["fps_frames"] = 0
    state["fps_time"] = 0.0
    state["phase"] = "camp_fps"
    yield ("wait", CAMP_FPS_S)
    state["phase"] = "done_camp"
    if state["fps_time"] > 0.0:
        fps = state["fps_frames"] / state["fps_time"]
        say("camp frame rate: %.1f fps over %.1f s (editor, play in editor; not a packaged build)" % (fps, state["fps_time"]))
        state["camp_fps"] = fps
    else:
        say("camp frame rate: NOT MEASURED")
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
    say("T006 WANDER TEST: %s" % ("PASS" if passed else "FAIL"))
    write_result()


def sample_creatures(world):
    # Called every tick during the wander window: note which Flavor clips play and how far each creature is from home.
    for c in state["creatures"]:
        cid = id(c)
        if cid not in state["start"]:
            continue
        m = model_of(c)
        clip = playing_clip(c)
        if clip and "flavor" in clip.lower():
            state["flavor_seen"][m] = state["flavor_seen"].get(m, 0) + 1
        d = dist2d(xyz_of(c), state["start"][cid])
        if d > state["maxhome"].get(cid, 0.0):
            state["maxhome"][cid] = d


def tick(delta_seconds):
    if state["done"]:
        return
    try:
        if time.monotonic() - state["t0_wall"] > GUARD_WALL_S:
            say("GUARD: wall-clock limit reached (game clock %.2f s, phase %s)" % (state["game_t"], state["phase"]))
            check("finished within the wall-clock guard", False)
            finish()
            return
        dt = float(delta_seconds)
        state["game_t"] += dt
        if state["phase"] == "wander":
            sample_creatures(get_world())
        if state["phase"] == "camp_fps":
            state["fps_frames"] += 1
            state["fps_time"] += dt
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
    say("play requested; the wander script runs")


main()
