# T007 play 4d, WANDER script (QA tester, task T007-qa-play-4d). Written by development-qa-tester; one script of four.
#   Loads DemoLevel and begins play. No input and no teleport: the player stays where arrival puts them.
#   Picks three living monster creatures (model name "mon...", not dead) that are the farthest from the player among
#   those inside the 40 m tick range (creatures beyond 4000 cm do not tick, DDSceneCreature.h TickRangeCm).
#   Records each one's position, distance to the player, current clip and hostile flag at 0, 8 and 16 seconds, then
#   takes a picture. Judged as INFO: the GDD has no wander rule. Any motion criterion is a PROPOSAL, not used here.
#   Waits are game seconds (Slate post-tick DeltaSeconds). Results: Tests/t007_play4d_wander_result.txt.
#   Pictures: Saved/Screenshots/T007/play4d_wander_*.png. No Escape, no dd.click, no key presses at all.
import math
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_play4d_wander_result.txt")
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
SHOTS = os.path.join(SAVED, "Screenshots", "T007")
PNG_SIG = b"\x89PNG\r\n\x1a\n"
TICK_RANGE_CM = 4000.0
SAMPLES_S = (0.0, 8.0, 16.0)
PICK_COUNT = 3
GUARD_S = 200.0

rows = []
state = {"gen": None, "wait": 0.0, "age": 0.0, "busy": False, "handle": None, "finished": False}


def say(row, status, text):
    rows.append("%s | %s | %s" % (row, status, text))
    unreal.log("[play4d-wander] %s %s %s" % (row, status, text))
    with open(RESULT, "w") as f:
        f.write("\n".join(rows) + "\n")


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def ready():
    try:
        return world() is not None and unreal.GameplayStatics.get_player_pawn(world(), 0) is not None
    except Exception:
        return False


def pawn():
    return unreal.GameplayStatics.get_player_pawn(world(), 0)


def find_all(name_part):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if name_part in a.get_name() or name_part in a.get_class().get_name():
            out.append(a)
    return out


def call(obj, fn, *args):
    # (True, value) or (False, error text). The error text is never read as a value.
    try:
        return True, getattr(obj, fn)(*args)
    except Exception as e:
        return False, "call %s failed: %s" % (fn, str(e)[:120])


def xyz(a):
    v = a.get_actor_location()
    return (v.x, v.y, v.z)


def dist3(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5


def model_name(a):
    try:
        mesh = a.get_component_by_class(unreal.SkeletalMeshComponent)
        sk = mesh.get_editor_property("skeletal_mesh_asset") if mesh is not None else None
        return str(sk.get_name()) if sk is not None else ""
    except Exception:
        return ""


def shot(label):
    os.makedirs(SHOTS, exist_ok=True)
    path = os.path.join(SHOTS, "play4d_wander_%s.png" % label)
    if os.path.exists(path):
        os.remove(path)
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, path)
    t0 = time.time()
    last, stable = -1, 0
    while time.time() - t0 < 20.0:
        yield 0.5
        size = os.path.getsize(path) if os.path.exists(path) else -1
        stable = stable + 1 if (size > 0 and size == last) else 0
        last = size
        if stable >= 2:
            break
    ok = os.path.exists(path) and os.path.getsize(path) > 0
    if ok:
        with open(path, "rb") as f:
            ok = f.read(8) == PNG_SIG
    say("PIC-" + label, "PASS" if ok else "FAIL", "picture %s (%s)" % (path, "PNG" if ok else "not written"))


def candidates(p):
    # Living creatures, each with its model name, id, spot, distance from the player and start position.
    out = []
    for a in find_all("SceneCreature"):
        okid, mid = call(a, "get_monster_id")
        if not okid:
            continue
        okd, dead = call(a, "is_dead")
        if okd and dead is True:
            continue
        loc = xyz(a)
        okh, hostile = call(a, "is_hostile")
        oks, spot = call(a, "get_spot_id")
        out.append({"actor": a, "model": model_name(a), "id": str(mid), "spot": str(spot) if oks else "?",
                    "hostile": hostile if okh else "?", "start": loc, "d0": dist3(loc, p)})
    return out


def sample(picks, p, label):
    for i, c in enumerate(picks):
        a = c["actor"]
        loc = xyz(a)
        okc, clip = call(a, "current_clip_name")
        okd, dead = call(a, "is_dead")
        say("WANDER-%s-c%d" % (label, i + 1), "INFO",
            "%s (id %s, spot %s): at x=%.0f y=%.0f z=%.0f; moved %.1f cm from start; distance to player %.0f cm; "
            "clip '%s'; dead=%s; hostile=%s" % (
                c["model"], c["id"], c["spot"], loc[0], loc[1], loc[2], dist3(loc, c["start"]),
                dist3(loc, xyz(p)), clip if okc else "unreadable", dead if okd else "unreadable", c["hostile"]))


def steps():
    yield 1.0
    p = pawn()
    if p is None:
        say("START", "FAIL", "no player pawn in the play world")
        return
    pl = xyz(p)
    say("START", "INFO", "player pawn at x=%.0f y=%.0f z=%.0f (no input, no teleport)" % pl)
    living = candidates(pl)
    monsters = [c for c in living if c["model"].startswith("mon")]
    in_tick = [c for c in monsters if c["d0"] < TICK_RANGE_CM]
    say("CANDIDATES", "INFO", "living creatures %d; living monsters (mon*) %d; living monsters within %.0f cm "
        "(ticking) %d" % (len(living), len(monsters), TICK_RANGE_CM, len(in_tick)))
    if len(in_tick) < PICK_COUNT:
        say("WANDER-01", "NOT RUN", "fewer than %d living monsters within %.0f cm of the player, so they do not tick "
            "(DDSceneCreature TickRangeCm); distances: %s" % (
                PICK_COUNT, TICK_RANGE_CM, ", ".join("%s %.0f cm" % (c["model"], c["d0"]) for c in monsters) or "none"))
        yield from shot("start_no_pick")
        say("END", "INFO", "steps finished (not run)")
        return
    picks = sorted(in_tick, key=lambda c: c["d0"], reverse=True)[:PICK_COUNT]
    for i, c in enumerate(picks):
        say("WANDER-pick-c%d" % (i + 1), "INFO", "%s (id %s, spot %s) at %.0f cm from the player; hostile=%s" % (
            c["model"], c["id"], c["spot"], c["d0"], c["hostile"]))

    # Samples at 0, 8 and 16 game seconds.
    sample(picks, p, "t0")
    yield SAMPLES_S[1] - SAMPLES_S[0]
    sample(picks, p, "t8")
    yield SAMPLES_S[2] - SAMPLES_S[1]
    sample(picks, p, "t16")
    moved = [dist3(xyz(c["actor"]), c["start"]) for c in picks]
    say("WANDER-01", "INFO", "displacement after 16 s: %s (cm); moved 40 cm or more: %d of %d. The GDD states no "
        "wander rule; the number is recorded, not judged." % (
            ", ".join("%.1f" % m for m in moved), sum(1 for m in moved if m >= 40.0), len(moved)))
    yield from shot("t16")
    say("END", "INFO", "steps finished")


def tick(dt):
    if state["busy"]:
        return
    state["age"] += dt
    if state["age"] > GUARD_S:
        say("GUARD", "FAIL", "run passed %.0f s; stopped" % GUARD_S)
        finish()
        return
    if state["wait"] > 0.0:
        state["wait"] -= dt
        return
    if state["gen"] is None:
        return
    state["busy"] = True
    try:
        state["wait"] = float(next(state["gen"]) or 0.0)
    except StopIteration:
        state["gen"] = None
        finish()
    except Exception:
        say("ERROR", "FAIL", traceback.format_exc().strip().splitlines()[-1][:300])
        finish()
    finally:
        state["busy"] = False


def finish():
    if state["finished"]:
        return
    state["finished"] = True
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    except Exception as e:
        unreal.log("[play4d-wander] end play: " + str(e))


def main_steps():
    t0 = time.time()
    while not ready():
        if time.time() - t0 > 40.0:
            say("START", "FAIL", "play world or pawn not ready in 40 s")
            return
        yield 0.2
    yield from steps()


def begin():
    sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    sub.load_level("/Game/Maps/DemoLevel")
    sub.editor_request_begin_play()
    state["gen"] = main_steps()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


begin()
