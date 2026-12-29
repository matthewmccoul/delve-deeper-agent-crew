# T006 final torch pictures (T006 brief, point 5; author: development-software-engineer).
# Takes the four torch pictures in the RUNNING game, from the player's eye height 160 cm (the pawn origin sits 20 cm under it).
#   fin_torch_barrel.png   the barrel of unlit torches and the shopkeeper, from beside them (no torch lit yet)
#   fin_torch_hand.png     a lit torch in the hand, in town, from beside the barrel (taken after T lights the torch)
#   fin_torch_hand_dungeon.png  a lit torch in the hand, in a mine hall with no wall torch in view
#   fin_holder_empty.png   a wall holder, empty, from the stand spot
#   fin_holder_lit.png     the same holder and spot with one torch placed and lit
# One play session: town (barrel) -> walk into the mine -> hall -> holder. The torch bag lives only in one play session,
# so the walk is made on foot as in t006_torch_trip_test.py.
# Not a real key press: the test calls the functions the keys call (press_e, toggle_hand).
# WALLS: the wall height in this test setting is one-eighth of the reference. Every picture is judged with walls at full
# height (tops +410, ceiling on top, eye +110 inside the room). Walls seen from above are a test setting only.
# PROPOSAL-free: no rule is checked here; the pictures are for the look of the torch (upright, held at the right, flame on top).
# Pictures go to Saved/Screenshots/T006/ under the project. Result: t006_fin_torch_shots_result.txt next to this script.
# Ends the play session itself. Last line: T006 FIN TORCH SHOTS: DONE: <n> failure(s).
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_fin_torch_shots_result.txt")
TOWN = "TownLevel"
TOWN_ASSET = "/Game/Maps/TownLevel"
DUNGEON = "DemoLevel"
GUARD_WALL_S = 40.0                          # stop and write the result before the wrapper's hold closes the editor
EYE_Z = 160.0
EYE_OFFSET = 20.0                            # the walking pawn origin sits this far under the eye
SHOT_W = 1920
SHOT_H = 1080
SHOT_SUB = os.path.join("Screenshots", "T006")
FILE_TIMEOUT_S = 12.0
STABLE_FRAMES = 2
PNG_SIG = b"\x89PNG\r\n\x1a\n"
SHOPKEEPER = (-1750.0, 1250.0)               # the shopkeeper's place (his face is at 150 cm; t006_fin_shots.py)
SHOP_SIDE_CM = 230.0                         # camera distance to the side of the barrel-and-shopkeeper midpoint
FROM_DUNGEON_SPAWN = (0.0, 10300.0, 100.0)   # walk-in start in town, just short of the mine doorway
FROM_TOWN_ARRIVAL = (5600.0, 0.0, 0.0)       # the from_town spawn the mine should place us on
ARRIVE_NEAR_CM = 300.0
HALL_RING_CM = 300.0                         # wall holders within 3 x this distance count when choosing the hall look direction
DOOR_CLEAR_CM = 250.0                        # the holder for the holder pictures must be this far from any door actor
STAND_OFFSETS = (150.0, 110.0, 90.0)         # cm in front of the holder (along its forward vector, out into the room), tried in turn

lines = []
rows = []
checks = []
state = {"gen": None, "cur": None, "handle": None, "done": False, "t0": 0.0, "drive": None, "dir": ""}


def write_result():
    try:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines + ["", "PICTURES"] + rows) + "\n")
    except Exception as ex:
        unreal.log("[T006FT] could not write %s: %s" % (OUT, ex))


def say(msg):
    lines.append(str(msg))
    unreal.log("[T006FT] " + str(msg))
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


def look_at(p):
    loc = pawn_xyz()
    if loc is None:
        return
    yaw = math.degrees(math.atan2(p[1] - loc[1], p[0] - loc[0]))
    face(-8.0, yaw)


def pawn_focus():
    pawn = get_pawn(get_world())
    if pawn is None:
        return None
    try:
        return pawn.get_focus()
    except Exception:
        say("get_focus is not reachable from Python:\n" + traceback.format_exc())
        return None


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


def picture(name, cam_xy, target, note):
    # Puts the pawn so the camera sits at eye height over cam_xy, aims it at target, takes the picture, waits for the PNG.
    pitch, yaw = aim((cam_xy[0], cam_xy[1], EYE_Z), target)
    path = os.path.join(state["dir"], name)
    try:
        if os.path.isfile(path):
            os.remove(path)
    except Exception as ex:
        say("INFO could not remove the old %s (%s)" % (name, ex))
    moved = place_pawn(cam_xy[0], cam_xy[1], EYE_Z - EYE_OFFSET)
    face(pitch, yaw)
    yield ("wait", 0.6)
    pl = pawn_xyz()
    if pl is None or dist2d(pl, (cam_xy[0], cam_xy[1], 0.0)) > 60.0:
        say("INFO %s: pawn at %s, not at the spot (%.0f, %.0f); set_actor_location returned %s; placing again"
            % (name, pl, cam_xy[0], cam_xy[1], moved))
        moved = place_pawn(cam_xy[0], cam_xy[1], EYE_Z - EYE_OFFSET)
        face(pitch, yaw)
        yield ("wait", 0.6)
    cam = camera_location()
    if cam is not None and abs(cam[2] - EYE_Z) > 25.0:
        # The eye sits a fixed height above the pawn origin (measured about 64 cm); move the origin once by the measured gap.
        pl = pawn_xyz() or (cam_xy[0], cam_xy[1], EYE_Z - EYE_OFFSET)
        corrected = pl[2] - (cam[2] - EYE_Z)
        say("INFO %s: camera z %.1f, eye should be %.0f; moving pawn origin %.1f -> %.1f" % (name, cam[2], EYE_Z, pl[2], corrected))
        place_pawn(cam_xy[0], cam_xy[1], corrected)
        face(pitch, yaw)
        yield ("wait", 0.6)
        cam = camera_location()
    cam_ok = cam is not None and dist2d(cam, (cam_xy[0], cam_xy[1], cam[2])) <= 60.0 and abs(cam[2] - EYE_Z) <= 25.0
    say("INFO %s: pawn %s; camera %s (expected eye %.0f over (%.0f, %.0f)); aimed pitch %.1f yaw %.1f; %s"
        % (name, pawn_xyz(), cam, EYE_Z, cam_xy[0], cam_xy[1], pitch, yaw, note))
    tail = note if cam_ok else note + "; CAMERA NOT AT EYE POSITION: %s" % (cam,)
    try:
        unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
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
                yield ("wait", 0.4)
                return
        if time.monotonic() - t0 > FILE_TIMEOUT_S:
            record(name, path, max(last, 0), "FAIL", "not on disk after %.0f s (last size %s)" % (FILE_TIMEOUT_S, last))
            return


def pick_hall(here, holders):
    # The hall spot is where the pawn already stands after the walk (a spot the game has just accepted, so no guessed teleport).
    # The look direction is the one whose angle is furthest from every wall holder within HALL_RING_CM * 3 (score in degrees).
    best = None
    for k in range(24):
        yaw = k * 15.0
        worst = 180.0
        for h in holders:
            hp = xyz(h)
            if dist2d(here, hp) > HALL_RING_CM * 3.0:
                continue
            to_h = math.degrees(math.atan2(hp[1] - here[1], hp[0] - here[0]))
            diff = abs((yaw - to_h + 180.0) % 360.0 - 180.0)
            worst = min(worst, diff)
        if best is None or worst > best[1] + 1e-6:
            best = (yaw, worst)
    yaw, worst = best
    near_h = min(holders, key=lambda h: dist2d(here, xyz(h))) if holders else None
    return yaw, worst, near_h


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
    barrel = barrels[0]
    if int(b.carried()) < 1:
        barrel.press_e(False)                       # take one torch for the pictures
        yield ("wait", 0.3)
    check("one torch is carried for the pictures", int(b.carried()) >= 1, "carried %d" % int(b.carried()))
    if int(b.carried()) < 1:
        return

    # 1. The barrel and the shopkeeper, from beside them, before any torch is lit.
    bp = xyz(barrel)
    mx = (bp[0] + SHOPKEEPER[0]) / 2.0
    my = (bp[1] + SHOPKEEPER[1]) / 2.0
    dx = SHOPKEEPER[0] - bp[0]
    dy = SHOPKEEPER[1] - bp[1]
    d = math.hypot(dx, dy) or 1.0
    cam = (mx - dy / d * SHOP_SIDE_CM, my + dx / d * SHOP_SIDE_CM)
    say("INFO barrel at (%.0f, %.0f); shopkeeper at (%.0f, %.0f)" % (bp[0], bp[1], SHOPKEEPER[0], SHOPKEEPER[1]))
    yield from picture("fin_torch_barrel.png", cam, (mx, my, 100.0),
                       "barrel and shopkeeper from beside them; no torch lit")

    # 2. Light it with T and walk into the mine on foot (the same play session keeps the bag).
    b.toggle_hand()
    yield ("wait", 0.3)
    check("T lights the carried torch", bool(b.has_lit_hand()), "lit %s" % bool(b.has_lit_hand()))
    yield from picture("fin_torch_hand.png", cam, (mx, my, 100.0),
                       "lit torch in the hand in town, from beside the barrel and the shopkeeper; daylight")
    b = bag() or b
    if not b.has_lit_hand():
        b.toggle_hand()
        yield ("wait", 0.3)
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
    arrived = near(FROM_TOWN_ARRIVAL)()
    check("the pawn arrives in the mine near the town-side arrival", arrived,
          "pawn %s, arrival %s" % (pawn_xyz(), FROM_TOWN_ARRIVAL))
    for k in range(6):                                   # diagnostics: does the mine move or reset the pawn after arrival?
        yield ("wait", 1.0)
        w = get_world()
        say("DIAG +%ds map %s pawn %s holders %d doors %d focus %s"
            % (k + 1, map_name(w), pawn_xyz(), len(actors_named(w, "DDTorchHolder")),
               len(actors_named(w, "DDFloorDoor")), (pawn_focus().get_name() if pawn_focus() else None)))
    b = bag() or b
    if not b.has_lit_hand():
        b.toggle_hand()
        yield ("wait", 0.3)
    check("the torch is lit in the hand in the mine", bool(b.has_lit_hand()), "lit %s" % bool(b.has_lit_hand()))
    if not b.has_lit_hand():
        return

    # 3. The lit torch in the hand, in a mine hall with no wall torch in view.
    holders = actors_named(get_world(), "DDTorchHolder")
    here = pawn_xyz()
    if here is None or DUNGEON not in map_name(get_world()):
        say("INFO before the hall picture: map %s pawn %s" % (map_name(get_world()), here))
        return
    yaw, away, near_h = pick_hall(here, holders)
    c = (here[0], here[1])
    say("INFO hall spot is the pawn's own walked spot (%.0f, %.0f); look yaw %.0f; nearest wall holder %s, furthest look away %.0f deg"
        % (c[0], c[1], yaw, near_h.get_demo_id() if near_h is not None else "none", away))
    tgt = (c[0] + 300.0 * math.cos(math.radians(yaw)), c[1] + 300.0 * math.sin(math.radians(yaw)), 130.0)
    yield from picture("fin_torch_hand_dungeon.png", c, tgt,
                       "lit torch in the hand, mine hall at the walked spot, looking %.0f deg away from every wall holder" % away)
    if DUNGEON not in map_name(get_world()):
        say("INFO the map changed during the hall picture: %s" % map_name(get_world()))
        check("still in the mine after the hall picture", False, "map %s" % map_name(get_world()))
        return

    # 4. The holder, empty and then lit, from the same stand spot.
    b = bag() or b
    if b.has_lit_hand():
        b.toggle_hand()                             # put the torch away for the holder pictures
        yield ("wait", 0.3)
    check("the torch is put away for the holder pictures", not bool(b.has_lit_hand()) and int(b.carried()) >= 1,
          "carried %d" % int(b.carried()))
    holders = actors_named(get_world(), "DDTorchHolder")     # fetched again: the list from before the pictures can go stale
    doors = actors_named(get_world(), "DDFloorDoor")
    hsel = None
    for h in holders:
        hp = xyz(h)
        dd = min([dist2d(hp, xyz(dr)) for dr in doors] or [1e9])
        if dd >= DOOR_CLEAR_CM:
            hsel = h
            break
    if hsel is None and holders:
        hsel = holders[0]
    check("a wall holder is found for the holder pictures", hsel is not None, "%d holders" % len(holders))
    if hsel is None:
        return
    hp = xyz(hsel)
    fwd = hsel.get_actor_forward_vector()
    stand = None
    for off in STAND_OFFSETS:
        sx = hp[0] + off * fwd.x
        sy = hp[1] + off * fwd.y
        teleport((sx, sy, 100.0))
        look_at(hp)
        yield ("wait", 0.5)
        if DUNGEON not in map_name(get_world()):
            say("INFO the map changed while standing for the holder: %s" % map_name(get_world()))
            break
        pl = pawn_xyz()
        if pl is None or dist2d(pl, (sx, sy, 0.0)) > 60.0:
            say("INFO stand %.0f cm: pawn at %s, not at (%.0f, %.0f); trying the next" % (off, pl, sx, sy))
            continue
        fo = pawn_focus()
        if fo is not None and fo.get_name() == hsel.get_name():
            stand = (sx, sy)
            break
        say("INFO stand %.0f cm: holder %s not in focus (focus %s)" % (off, hsel.get_demo_id(), fo.get_name() if fo else None))
    check("the holder is in focus from the stand", stand is not None, "holder %s" % hsel.get_demo_id())
    if stand is None:
        return
    # The empty holder is dark unless a light is near: light the carried torch for its picture only.
    if not b.has_lit_hand():
        b.toggle_hand()
        yield ("wait", 0.3)
    check("the carried torch is lit for the empty-holder picture", bool(b.has_lit_hand()), "lit %s" % bool(b.has_lit_hand()))
    yield from picture("fin_holder_empty.png", stand, hp,
                       "wall holder %s, empty, from the stand spot, lit by the carried torch" % hsel.get_demo_id())
    if b.has_lit_hand():
        b.toggle_hand()                             # put it away again before placing
        yield ("wait", 0.3)
    check("the torch is put away before placing", not bool(b.has_lit_hand()), "lit %s" % bool(b.has_lit_hand()))

    hsel.press_e(False)                             # place one from the pack
    yield ("wait", 0.5)
    check("E places one torch in the holder", int(b.placed_count()) >= 1, "placed %d" % int(b.placed_count()))
    # IsLit() is not exposed to Python; the bag's placed timer runs only while a torch is burning in that holder.
    try:
        secs = float(b.placed_seconds(hsel.get_demo_id()))
    except Exception:
        secs = 0.0
        say("INFO placed_seconds not reachable from Python:\n" + traceback.format_exc())
    lit = secs > 0.0
    check("the placed torch is burning (bag timer running)", lit, "placed seconds %.1f" % secs)
    yield from picture("fin_holder_lit.png", stand, hp,
                       "wall holder %s with one torch placed and lit, same spot" % hsel.get_demo_id())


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
    say("T006 FIN TORCH SHOTS: DONE: %d failure(s)" % nfail)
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
        unreal.log("[T006FT] could not remove the old result: %s" % ex)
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
    say("play requested; the torch pictures run")


main()
