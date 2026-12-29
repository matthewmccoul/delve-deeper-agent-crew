# T006 pictures of the moving monsters and the lit torch in the dungeon (T006 brief, pictures of points 1-4; author: development-software-engineer).
# Copied in its method from t006_fin_torch_shots.py (take_high_res_screenshot at 1920 x 1080). One play session per run.
# Run 1 (full): five pictures taken; golem and camp-bandit pictures missed (no creature within 150 cm; they had wandered).
# Run 2 (RETAKE_ONLY = True) took only fin_golem_pound.png and fin_torch_hand_dungeon.png again.
# Run 3 (T006 hand-light, RETAKE_ONLY = False): all seven pictures in one play session.
#   fin_wander_1.png          two creatures in the mess hall, from a fixed camera
#   fin_crawler_rub.png       the crawler (mon_1), about 3 m, its Flavor at 1.2 s (taken in the 8 s gap)
#   fin_wander_2.png          the same camera, 8 s after fin_wander_1.png
#   fin_golem_pound.png       the ore golem (mon_2), about 4 m, its Flavor at 1.0 s (fists up)
#   fin_wraith_rise.png       the wraith (mon_3), about 3 m, its Flavor at 1.5 s
#   fin_bandit_stretch.png    a bandit on patrol, about 3 m, its Flavor at 1.5 s
#   fin_torch_hand_dungeon.png  the lit torch in the hand, a bandit at the camp about 4 m away
# The torch is taken from the barrel in town, lit with T, and carried into the mine in the same play session.
# WALLS: the wall height in this test setting is one-eighth of the reference. Every picture is judged with walls at full
# height (tops +410, ceiling on top, eye +110 inside the room). Walls seen from above are a test setting only.
# The room bounds are not readable from Python: "the player stands inside a room" is STATIC/SIMULATED from the layout only.
# Result: t006_fin_move_dungeon_result.txt next to this script. Ends the play session itself.
# Last line: T006 FIN MOVE DUNGEON SHOTS: DONE: <n> failure(s).
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_fin_move_dungeon_result.txt")
TOWN = "TownLevel"
TOWN_ASSET = "/Game/Maps/TownLevel"
DUNGEON = "DemoLevel"
GUARD_WALL_S = 40.0                          # the wrapper's hold closes the editor 45 s after the test command
EYE_Z = 160.0
EYE_OFFSET = 20.0                            # the walking pawn origin sits this far under the eye
SHOT_W = 1920
SHOT_H = 1080
SHOT_SUB = os.path.join("Screenshots", "T006")
FILE_TIMEOUT_S = 12.0
STABLE_FRAMES = 2
PNG_SIG = b"\x89PNG\r\n\x1a\n"
FROM_DUNGEON_SPAWN = (0.0, 10300.0, 100.0)   # walk-in start in town, just short of the mine doorway
FROM_TOWN_ARRIVAL = (5600.0, 0.0, 0.0)       # the from_town spawn the mine places us on
ARRIVE_NEAR_CM = 300.0
CREATURE_FIND_CM = 150.0                     # the nearest creature to a layout spot must be this close to count as that creature
CREATURE_WANDER_FIND_CM = 400.0              # creatures wander: the nearest one of the right model within this distance is used
WANDER_GAP_S = 8.0                           # fin_wander_2 is taken this long after fin_wander_1
# RETAKE_ONLY = True skips the five pictures of the first run and takes only the golem and camp-bandit pictures again.
# RETAKE_ONLY = False takes all seven in one session (the hand-light run used False).
RETAKE_ONLY = False
# Fixed camera and aim for the two wander pictures (mess hall; the two mon_1 pieces at (4950,1750) and (5000,1600)).
WANDER_CAM = (4600.0, 1500.0)
WANDER_AIM = (4975.0, 1675.0, 100.0)
MESS_SPOTS = ((4950.0, 1750.0), (5000.0, 1600.0))
CRAWLER_SPOT = (5000.0, 1600.0)              # mon_1, mess hall, yaw 90
GOLEM_SPOT = (6200.0, 1600.0)                # mon_2, gallery, yaw 270
WRAITH_SPOT = (6650.0, 2150.0)               # mon_3, ore lift, yaw 45
BANDIT_SPOT = (6250.0, 3050.0)               # bandit, patrol, yaw 315
CAMP_BANDIT_SPOT = (4956.0, 3910.0)          # bandit, camp, yaw 60 (lit-torch picture)

lines = []
rows = []
checks = []
state = {"gen": None, "cur": None, "handle": None, "done": False, "t0": 0.0, "drive": None, "dir": "", "shot_t": None}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines + ["", "PICTURES"] + rows) + "\n")
    except Exception as ex:
        unreal.log("[T006FM] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006FM] " + str(msg))
    write_result()


def check(label, ok, detail=""):
    checks.append((label, bool(ok)))
    say("CHECK %s: %s %s" % (label, "PASS" if ok else "FAIL", detail))


def record(name, path, size, result, note):
    check("PICTURE %s (%s)" % (name, result), result == "PASS", "%s | bytes=%s | %s" % (path, size, note))
    rows.append("%s | %s | bytes=%s | %s | %s" % (result, name, size, path, note))
    write_result()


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


def get_pc(world):
    try:
        return unreal.GameplayStatics.get_player_controller(world, 0)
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
    return math.hypot(a[0] - b[0], a[1] - b[1])


def pawn_xyz():
    pawn = get_pawn(get_world())
    if pawn is None:
        return None
    loc = pawn.get_actor_location()
    return (loc.x, loc.y, loc.z)


def place_pawn(x, y, z):
    # Returns what set_actor_location said (True means it moved); logs a refusal so a bad spot shows in the result.
    pawn = get_pawn(get_world())
    if pawn is None:
        say("INFO place_pawn: no pawn to move to (%.0f, %.0f, %.0f)" % (x, y, z))
        return False
    ok = None
    try:
        ok = pawn.set_actor_location(unreal.Vector(x, y, z), False, True)
    except Exception:
        say("INFO set_actor_location raised:\n" + traceback.format_exc())
    return ok


def rot(pitch, yaw):
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


def face(pitch, yaw):
    pc = get_pc(get_world())
    if pc is not None:
        pc.set_control_rotation(rot(pitch, yaw))


def aim(src, tgt):
    # Pitch and yaw (Unreal convention: yaw 0 looks along +X, 90 along +Y) from the camera to a target.
    dx = tgt[0] - src[0]
    dy = tgt[1] - src[1]
    dz = tgt[2] - src[2]
    return math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))


def camera_location():
    try:
        c = unreal.GameplayStatics.get_player_camera_manager(get_world(), 0).get_camera_location()
        return (c.x, c.y, c.z)
    except Exception:
        return None


def bag():
    try:
        return unreal.DDTorchBag.get_bag(get_world())
    except Exception:
        say("bag not reachable (unreal.DDTorchBag.get_bag):\n" + traceback.format_exc())
        return None


def in_map(name):
    return lambda: (name in map_name(get_world()))


def near(p):
    def fn():
        loc = pawn_xyz()
        return loc is not None and dist2d(loc, p) < ARRIVE_NEAR_CM
    return fn


def teleport(p):
    place_pawn(p[0], p[1], p[2])


def shot_dir():
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception as ex:
        say("INFO convert_relative_path_to_full not used (%s)" % ex)
    return os.path.normpath(os.path.join(base, SHOT_SUB))


def model_of(actor):
    # The creature's skeletal mesh asset name (the model name, e.g. "mon_1"); "" when it cannot be read.
    try:
        mesh = actor.get_component_by_class(unreal.SkeletalMeshComponent)
        if mesh is None:
            return ""
        sk = mesh.get_editor_property("skeletal_mesh_asset")
        return str(sk.get_name()) if sk is not None else ""
    except Exception:
        return ""


def playing_clip(actor):
    # The clip the creature last asked its mesh to play (ADDSceneCreature.CurrentClipName()); "" when it cannot be read.
    try:
        return str(actor.current_clip_name())
    except Exception:
        return ""


def nearest_creature(p):
    best = None
    bd = 1e12
    for c in actors_named(get_world(), "SceneCreature"):
        d = dist2d(xyz(c), p)
        if d < bd:
            best, bd = c, d
    return best, bd


def nearest_creature_of(p, model):
    # The nearest creature of one model to p (creatures wander, so the layout spot is only a start).
    best = None
    bd = 1e12
    for c in actors_named(get_world(), "SceneCreature"):
        if model_of(c) != model:
            continue
        d = dist2d(xyz(c), p)
        if d < bd:
            best, bd = c, d
    return best, bd


def creature_positions(spots):
    out = []
    for s in spots:
        c, d = nearest_creature(s)
        out.append((model_of(c) if c is not None else "none", xyz(c) if c is not None else None))
    return out


def call_flavor(creature):
    # test_play_flavor() plays the creature's Flavor clip on its own for its window (ADDSceneCreature).
    try:
        creature.test_play_flavor()
        return True
    except Exception:
        say("INFO test_play_flavor raised:\n" + traceback.format_exc())
        return False


def picture(name, cam_xy, target, note, creature=None, flavor_s=None):
    # Puts the pawn so the camera sits at eye height over cam_xy, aims it at target. If a creature and a flavor time are
    # given, its Flavor starts after the camera has settled, and the picture is taken flavor_s seconds later.
    pitch, yaw = aim((cam_xy[0], cam_xy[1], EYE_Z), target)
    path = os.path.join(state["dir"], name)
    state["shot_t"] = None
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        say("INFO could not remove the old %s (%s)" % (name, ex))
    moved = place_pawn(cam_xy[0], cam_xy[1], EYE_Z - EYE_OFFSET)
    face(pitch, yaw)
    yield ("wait", 0.5)
    pl = pawn_xyz()
    if pl is None or dist2d(pl, (cam_xy[0], cam_xy[1], 0.0)) > 60.0:
        say("INFO %s: pawn at %s, not at the spot (%.0f, %.0f); set_actor_location returned %s; placing again"
            % (name, pl, cam_xy[0], cam_xy[1], moved))
        moved = place_pawn(cam_xy[0], cam_xy[1], EYE_Z - EYE_OFFSET)
        face(pitch, yaw)
        yield ("wait", 0.5)
    cam = camera_location()
    if cam is not None and abs(cam[2] - EYE_Z) > 25.0:
        # The eye sits a fixed height above the pawn origin (measured about 64 cm); move the origin once by the measured gap.
        pl = pawn_xyz() or (cam_xy[0], cam_xy[1], EYE_Z - EYE_OFFSET)
        corrected = pl[2] - (cam[2] - EYE_Z)
        say("INFO %s: camera z %.1f, eye should be %.0f; moving pawn origin %.1f -> %.1f" % (name, cam[2], EYE_Z, pl[2], corrected))
        place_pawn(cam_xy[0], cam_xy[1], corrected)
        face(pitch, yaw)
        yield ("wait", 0.5)
        cam = camera_location()
    cam_ok = cam is not None and dist2d(cam, (cam_xy[0], cam_xy[1], cam[2])) <= 60.0 and abs(cam[2] - EYE_Z) <= 25.0
    flavor_note = ""
    if creature is not None and flavor_s is not None:
        started = call_flavor(creature)
        flavor_note = "; Flavor requested %s, picture at %.1f s" % (started, flavor_s)
        yield ("wait", flavor_s)
    clip = playing_clip(creature) if creature is not None else ""
    if creature is not None:
        flavor_note += "; clip at the picture %r" % clip
    say("INFO %s: pawn %s; camera %s (expected eye %.0f over (%.0f, %.0f)); aimed pitch %.1f yaw %.1f; %s%s"
        % (name, pawn_xyz(), cam, EYE_Z, cam_xy[0], cam_xy[1], pitch, yaw, note, flavor_note))
    tail = note + flavor_note if cam_ok else note + flavor_note + "; CAMERA NOT AT EYE POSITION: %s" % (cam,)
    try:
        unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
        state["shot_t"] = time.monotonic()
    except Exception:
        record(name, path, 0, "FAIL", "request raised: " + traceback.format_exc().strip().splitlines()[-1])
        return
    t0 = time.monotonic()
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
                    record(name, path, size, "PASS" if cam_ok else "FAIL", tail)
                else:
                    record(name, path, size, "FAIL", "not a PNG (first bytes %r)" % sig)
                yield ("wait", 0.1)
                return
        if time.monotonic() - t0 > FILE_TIMEOUT_S:
            record(name, path, max(last, 0), "FAIL", "not on disk after %.0f s (last size %s)" % (FILE_TIMEOUT_S, last))
            return


def creature_shot(name, spot, model, dist_cm, flavor_s, note):
    # The creature nearest the layout spot, from dist_cm in front of it (its own facing, so it looks at the camera).
    best, bd = nearest_creature_of(spot, model)
    if best is None or bd > CREATURE_WANDER_FIND_CM:
        record(name, "", 0, "FAIL", "no %s within %.0f cm of (%.0f, %.0f) (nearest %s at %.0f cm)"
               % (model, CREATURE_WANDER_FIND_CM, spot[0], spot[1], model, bd))
        return
    mdl = model
    say("INFO %s: %s found %.0f cm from its layout spot (%.0f, %.0f)" % (name, model, bd, spot[0], spot[1]))
    cpos = xyz(best)
    a = math.radians(best.get_actor_rotation().yaw)
    fx, fy = -math.sin(a), math.cos(a)           # front of a creature at actor yaw A is (-sin A, cos A); 0 = +Y
    cam = (cpos[0] + dist_cm * fx, cpos[1] + dist_cm * fy)
    yield from picture(name, cam, (cpos[0], cpos[1], 100.0),
                       note + "; creature %s at (%.0f, %.0f), %.0f cm away" % (mdl, cpos[0], cpos[1], dist_cm),
                       creature=best, flavor_s=flavor_s)


def script():
    yield ("until", lambda: get_pawn(get_world()) is not None, 10.0)
    world = get_world()
    name = map_name(world)
    say("START map %s" % name)
    check("the play pawn is found in TownLevel", get_pawn(world) is not None and TOWN in name, "map %s" % name)
    if TOWN not in name:
        return

    b = bag()
    if b is None:
        check("the torch bag is reachable from Python", False)
        return
    barrels = actors_named(world, "DDTorchBarrel")
    check("the barrel of torches is found in town", len(barrels) >= 1, "%d found" % len(barrels))
    if not barrels:
        return
    if int(b.carried()) < 1:
        barrels[0].press_e(False)                  # take one torch from the barrel
        yield ("wait", 0.3)
    check("one torch is carried", int(b.carried()) >= 1, "carried %d" % int(b.carried()))
    if not b.has_lit_hand():
        b.toggle_hand()                            # T lights it
        yield ("wait", 0.3)
    check("the torch is lit in the hand before the walk", bool(b.has_lit_hand()), "lit %s" % bool(b.has_lit_hand()))
    if int(b.carried()) < 1 or not b.has_lit_hand():
        return

    # Walk into the mine on foot (the same play session keeps the bag).
    teleport(FROM_DUNGEON_SPAWN)
    yield ("wait", 0.5)
    state["drive"] = unreal.Vector(0.0, 1.0, 0.0)
    yield ("until", in_map(DUNGEON), 12.0)
    state["drive"] = None
    name = map_name(get_world())
    check("walking into the mine doorway loads DemoLevel", DUNGEON in name, "map %s" % name)
    if DUNGEON not in name:
        return
    yield ("until", near(FROM_TOWN_ARRIVAL), 8.0)
    check("the pawn arrives in the mine near the town-side arrival", near(FROM_TOWN_ARRIVAL)(),
          "pawn %s, arrival %s" % (pawn_xyz(), FROM_TOWN_ARRIVAL))
    b = bag() or b
    check("the torch is still lit in the mine", bool(b.has_lit_hand()), "lit %s" % bool(b.has_lit_hand()))

    if not RETAKE_ONLY:
        # 1. Two creatures in the mess hall, same camera, 8 s apart. The crawler picture is taken in the gap.
        before = creature_positions(MESS_SPOTS)
        say("INFO mess hall creatures before fin_wander_1: %s" % (before,))
        yield from picture("fin_wander_1.png", WANDER_CAM, WANDER_AIM,
                           "two crawlers in the mess hall, from a fixed camera (both in view)")
        t_w1 = state["shot_t"]
        yield from creature_shot("fin_crawler_rub.png", CRAWLER_SPOT, "mon_1", 300.0, 1.2,
                                 "crawler, about 3 m, its Flavor (rubs its front legs), lit torch in hand")
        if t_w1 is not None:
            remaining = t_w1 + WANDER_GAP_S - time.monotonic()
            if remaining > 0.0:
                yield ("wait", remaining)
        yield from picture("fin_wander_2.png", WANDER_CAM, WANDER_AIM,
                           "two crawlers in the mess hall, same camera, 8 s after fin_wander_1")
        t_w2 = state["shot_t"]
        gap = (t_w2 - t_w1) if (t_w1 is not None and t_w2 is not None) else -1.0
        check("the two wander pictures are about 8 s apart", 7.0 <= gap <= 9.0, "gap %.2f s" % gap)
        after = creature_positions(MESS_SPOTS)
        say("INFO mess hall creatures after fin_wander_2: %s" % (after,))
        moved = [dist2d(b0[1], a0[1]) for b0, a0 in zip(before, after) if b0[1] is not None and a0[1] is not None]
        check("the mess hall creatures moved between the two wander pictures", bool(moved) and max(moved) >= 5.0,
              "moves (cm) %s" % ["%.0f" % m for m in moved])

        # 3. Wraith and bandit, about 3 m.
        yield from creature_shot("fin_wraith_rise.png", WRAITH_SPOT, "mon_3", 300.0, 1.5,
                                 "wraith about 3 m, its Flavor (draws up tall, arms raised), lit torch in hand, ore lift")
        yield from creature_shot("fin_bandit_stretch.png", BANDIT_SPOT, "bandit", 300.0, 1.5,
                                 "bandit about 3 m, its Flavor (stretches, arms overhead), lit torch in hand, patrol")

    # 2. Ore golem, fists up at 1.0 s of its Flavor, about 4 m.
    yield from creature_shot("fin_golem_pound.png", GOLEM_SPOT, "mon_2", 400.0, 1.0,
                             "ore golem about 4 m, fists up in its Flavor, lit torch in hand, gallery")
    # 4. The lit torch in the hand, a bandit at the camp about 4 m away, no Flavor asked for.
    yield from creature_shot("fin_torch_hand_dungeon.png", CAMP_BANDIT_SPOT, "bandit", 400.0, None,
                             "lit torch in the hand in a dark mine room, a bandit about 4 m away")
    b = bag() or b
    check("the torch is still lit for the last picture", bool(b.has_lit_hand()), "lit %s" % bool(b.has_lit_hand()))


def finish():
    if state["done"]:
        return
    state["done"] = True
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        say("INFO play ended (editor_request_end_play)")
    except Exception as ex:
        say("INFO end play failed: %s" % ex)
    if state["handle"] is not None:
        try:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        except Exception as ex:
            say("INFO could not unregister the tick: %s" % ex)
        state["handle"] = None
    nfail = len([c for c in checks if not c[1]])
    say("CHECKS: %d of %d passed" % (len(checks) - nfail, len(checks)))
    say("T006 FIN MOVE DUNGEON SHOTS: DONE: %d failure(s)" % nfail)
    write_result()


def tick(delta_seconds):
    # take_high_res_screenshot can pump the frame and call this tick again while the script is inside it: skip those calls.
    if state["done"] or state.get("busy"):
        return
    state["busy"] = True
    try:
        _tick()
    finally:
        state["busy"] = False


def _tick():
    try:
        if time.monotonic() - state["t0"] > GUARD_WALL_S:
            say("GUARD: wall-clock limit reached")
            check("finished within the wall-clock guard", False)
            finish()
            return
        if state["drive"] is not None:
            pawn = get_pawn(get_world())
            if pawn is not None:
                pawn.add_movement_input(state["drive"], 1.0, False)
        cur = state["cur"]
        if cur is not None:
            if cur[0] == "wait" and time.monotonic() < cur[1]:
                return
            if cur[0] == "until" and time.monotonic() < cur[2] and not cur[1]():
                return
            state["cur"] = None
        y = next(state["gen"])
        if y is None:
            return
        if y[0] == "wait":
            state["cur"] = ("wait", time.monotonic() + float(y[1]))
        elif y[0] == "until":
            state["cur"] = ("until", y[1], time.monotonic() + float(y[2]))
    except StopIteration:
        finish()
    except Exception:
        say("ERROR:\n%s" % traceback.format_exc())
        check("no script error", False)
        finish()


def main():
    try:
        if os.path.isfile(OUT):
            os.remove(OUT)
    except Exception as ex:
        unreal.log("[T006FM] could not remove the old result: %s" % ex)
    state["t0"] = time.monotonic()
    try:
        state["dir"] = shot_dir()
        os.makedirs(state["dir"], exist_ok=True)
        say("INFO picture folder (absolute): " + state["dir"])
    except Exception:
        say("could not make the picture folder:\n" + traceback.format_exc())
        return
    state["gen"] = script()
    try:
        loaded = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(TOWN_ASSET)
        say("load TownLevel for play: %s" % ("ok" if loaded else "returned False"))
    except Exception:
        say("could not load TownLevel:\n" + traceback.format_exc())
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        say("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        return
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    say("play requested; the dungeon pictures run")


main()
