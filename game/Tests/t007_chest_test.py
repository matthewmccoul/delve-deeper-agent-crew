# T007 chest test (task T007-sw-join-a3, development-software-engineer). One run, one look.
# Steps (brief T007-sw-join-a3, item 2):
#   CHEST-01 walk up to a locked chest (stand 1.5 m in front); picture chest_shut.
#   CHEST-02 gold before (store.get_character(...).gold) and the chest's action names before.
#   CHEST-03 give the active hero the magic key (con_key); press R until the action kind is Magic (4), press E
#            ("Use the magic key"); if "Open the chest" is listed, press E again. Picture chest_open.
#   CHEST-04 gold after; action names after. "Take what's left" is taken with one E if listed.
#   CHEST-05 store.debug_save(1) for the current game; end play; begin play again; load_game(game id);
#            judge the same chest: opened and empty = no actions listed. Picture chest_loaded.
#   CHEST-06 pictures: ore golem (mon_2), mine wraith (mon_3) standing, clerk at her desk (model "clerk").
#   CHEST-07 wraith two seconds after its death: NOT RUN (no Python route to kill a monster; TakeBlow is not a
#            UFUNCTION and there is no kill console command).
# Judged by the chest's own action names (GetActions reads the chest state), the gold, the load result and the
# pictures. The chest state itself is not readable from Python (GetChest is C++ only).
# Set-up (game, hero, lit torch) copied from Tests/t007_play4d_door_test.py.
# Results: Tests/t007_chest_result.txt (also in the editor log as [chest-test] lines).
# Pictures: Saved/Screenshots/T007/chest_*.png.
import os
import math
import time
import traceback

import unreal

os.environ["DD_HOLD_SECONDS"] = "240"

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_chest_result.txt")
SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
SHOTS = os.path.join(SAVED, "Screenshots", "T007")
LOG = os.path.join(SAVED, "Logs", "DelveDeeperTest.log")
TORCH = "torch_dark"
KEY = "con_key"
SEED = 7005
PNG_SIG = b"\x89PNG\r\n\x1a\n"
GUARD_SECONDS = 400.0
rows = []
state = {"gen": None, "wait": 0.0, "age": 0.0, "busy": False, "handle": None, "finished": False}


def say(row, status, text):
    rows.append("%s | %s | %s" % (row, status, text))
    unreal.log("[chest-test] %s %s %s" % (row, status, text))
    with open(RESULT, "w") as f:
        f.write("\n".join(rows) + "\n")


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def ready():
    try:
        return world() is not None and unreal.GameplayStatics.get_player_pawn(world(), 0) is not None
    except Exception:
        return False


def cmd(text):
    unreal.SystemLibrary.execute_console_command(world(), text)
    unreal.log("[chest-test] cmd " + text)


def key(k, secs=0.1):
    cmd("dd.key %s %s" % (k, secs))


def pawn():
    return unreal.GameplayStatics.get_player_pawn(world(), 0)


def store():
    if world() is None:
        return None
    return next((x for x in unreal.ObjectIterator(unreal.DDGameStore)
                 if not x.get_name().startswith("Default__")), None)


def find(suffix):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if suffix in a.get_class().get_name():
            out.append(a)
    return out


def call(obj, fn, *args):
    # (True, value) or (False, error text). The error text is never read as a value.
    try:
        return True, getattr(obj, fn)(*args)
    except Exception as e:
        return False, "call %s failed: %s" % (fn, str(e)[:120])


def ret(r):
    if isinstance(r, tuple):
        return r[-1] if r else None
    return r


def dist2(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def nearest(objs, p):
    return min(objs, key=lambda a: dist2(a.get_actor_location(), p)) if objs else None


STAND_Z = 100.15  # the pawn's height above the floor when standing (log: Z=100.15 at the start)


def stand_at(obj, d, front=False, back=False):
    # Stands d cm from the object, facing it. The pawn is moved by teleport (logged).
    # front=True: the object's forward side (the room side of a chest set against a back wall).
    # back=True: the opposite side (used when the front side has no floor).
    # neither: the side nearer the pawn. A chest must use front=True, or the pawn can land behind its wall.
    # Height is the object's floor height plus STAND_Z (not the pawn's old height: the pawn fell through the floor when it used that).
    p = pawn()
    here = p.get_actor_location()
    loc = obj.get_actor_location()
    fwd = obj.get_actor_forward_vector()
    z = loc.z + STAND_Z
    c1 = unreal.Vector(loc.x - fwd.x * d, loc.y - fwd.y * d, z)
    c2 = unreal.Vector(loc.x + fwd.x * d, loc.y + fwd.y * d, z)
    if front:
        c = c2
    elif back:
        c = c1
    else:
        c = c1 if dist2(c1, here) <= dist2(c2, here) else c2
    p.set_actor_location(c, False, True)
    yaw = math.degrees(math.atan2(loc.y - c.y, loc.x - c.x))
    unreal.GameplayStatics.get_player_controller(world(), 0).set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return c


def stand_checked(obj, d):
    # Generator. Teleports to the object's front side, then checks for a fall soon after (0.2 s):
    # the game moved a fallen pawn back to its start point within about half a second, so a later check misses the fall.
    # If the pawn fell (no floor), it tries the back side once.
    stand_at(obj, d, front=True)
    yield 0.2
    cz = obj.get_actor_location().z
    if pawn().get_actor_location().z < cz - 150.0:
        say("CHEST-01-floor", "INFO", "front stand point: pawn fell to Z %.1f (no floor there); trying the back side"
            % pawn().get_actor_location().z)
        stand_at(obj, d, back=True)
        yield 0.2
        if pawn().get_actor_location().z < cz - 150.0:
            say("CHEST-01-floor", "INFO", "back stand point also fell to Z %.1f" % pawn().get_actor_location().z)


def shot(label):
    # Takes the picture, then waits (yielding) until the file is written and stops growing.
    os.makedirs(SHOTS, exist_ok=True)
    path = os.path.join(SHOTS, "chest_%s.png" % label)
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


def names_of(c):
    # The chest's action names (GetActions). None when the call fails.
    okn, v = call(c, "get_action_names")
    if not okn:
        return None
    v = ret(v)
    if v is None or isinstance(v, str):
        return None
    return [str(x) for x in v]


def kind_of(c):
    okk, v = call(c, "get_current_action_kind")
    return ret(v) if okk else None


def demo_id(c):
    okd, v = call(c, "get_demo_id")
    return str(ret(v)) if okd else ""


def log_size():
    return os.path.getsize(LOG) if os.path.exists(LOG) else 0


def log_since(off):
    try:
        with open(LOG, "rb") as f:
            f.seek(off)
            return f.read().decode("utf-8", "replace")
    except Exception as e:
        return "log unreadable: %s" % e


def chest_events(off):
    # DDEVENT chest lines written since the offset.
    return [ln.strip() for ln in log_since(off).splitlines() if "DDEVENT chest" in ln]


def get_char(s, cid):
    okc, r = call(s, "get_character", cid)
    if not okc:
        return None, str(r)
    return ret(r), ""


def field_of(s, cid, names):
    ch, err = get_char(s, cid)
    if ch is None:
        return "NOT RUN (%s)" % err
    for name in names:
        if hasattr(ch, name):
            return str(getattr(ch, name))
    return "NOT RUN (no %s field on the character struct)" % "/".join(names)


def gold_of(s, cid):
    return field_of(s, cid, ("gold", "Gold"))


def look(body, face, hair):
    a = unreal.DDAppearance()
    a.body, a.face, a.hair, a.clothes = body, face, hair, "clothes_1"
    a.skin_tone, a.hair_colour, a.cloth_colour = 0, 0, 0
    return a


def stats_for(cls):
    st = unreal.DDStats()
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        st.set_editor_property(k, 14 if (cls == "thief" and k == "dex") or (cls != "thief" and k == "str") else 9)
    return st


def setup_character():
    # The play world may have no game or character. If it has none, make one as t007_play4d_door_test.py does.
    s = None
    t0 = time.time()
    while s is None and time.time() - t0 < 20.0:
        yield 0.2
        s = store()
    if s is None:
        say("SETUP", "FAIL", "no DDGameStore in the play world within 20 s")
        return None, ""
    cid = str(s.get_active_character_id())
    if cid:
        say("SETUP", "INFO", "active character %s already in the play world; no game made" % cid)
        return s, cid
    okn, rn = call(s, "new_game", "Chest Test")
    s.set_seed(SEED)
    cok, rc = call(s, "new_character", "Pip", "f", look("body_f", "face_2", "hair_2"),
                   unreal.DDAlign.NEUTRAL, "thief", stats_for("thief"))
    cid = str(s.get_active_character_id())
    say("SETUP", "INFO" if cid else "FAIL",
        "play world had no active character: new_game ok=%s ret=%s; new_character ok=%s ret=%s; active id now '%s'"
        % (okn, ret(rn), cok, ret(rc), cid))
    yield 0.3
    return s, cid


def light_torch(s, cid):
    # One torch from the store into the pack, then T lights it. Lit state is judged from the pictures.
    if not s or not cid:
        say("TORCH", "NOT RUN", "no store or active character after setup; no torch given")
        return
    okc, rc = call(s, "add_item", cid, TORCH, 1)
    say("TORCH-give", "INFO", "store add_item %s x1 for %s: ok=%s ret=%s" % (TORCH, cid, okc, ret(rc)))
    key("T", 0.1)
    say("TORCH-light", "INFO", "pressed T to light the torch")


def monster_of(m):
    okm, v = call(m, "get_monster_id")
    return str(ret(v)) if okm else ""


def game_id_of(g):
    if g is None:
        return ""
    for name in ("id", "Id"):
        if hasattr(g, name):
            return str(getattr(g, name))
    return ""


def clerk_actors():
    # The clerk is a talker (DDTalker) whose person id is hall_desk (DDSceneLayout maps model clerk to hall_desk).
    out = []
    for a in find("DDTalker"):
        okn, v = call(a, "get_npc_id")
        if okn and str(ret(v)) == "hall_desk":
            out.append(a)
    return out


def chest_with_id(cid_chest):
    return next((c for c in find("DDChest") if demo_id(c) == cid_chest), None)


def end_and_restart():
    # Ends play, waits for the world to go, begins play again and waits for the pawn. Yields.
    sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    sub.editor_request_end_play()
    t0 = time.time()
    while ready() and time.time() - t0 < 15.0:
        yield 0.3
    sub.editor_request_begin_play()
    ok = yield from wait_ready()
    return ok


def steps():
    s, cid = yield from setup_character()
    chests = find("DDChest")
    locked = [c for c in chests if "Pick the lock" in (names_of(c) or [])]
    say("INV", "INFO", "chests=%d with Pick the lock listed=%d" % (len(chests), len(locked)))
    light_torch(s, cid)
    yield 1.0

    # ---- CHEST-01 walk up to a locked chest, picture shut
    chest = nearest(locked, pawn().get_actor_location())
    if chest is None:
        say("CHEST-01", "NOT RUN", "no locked chest found by class")
        say("END", "INFO", "steps finished early")
        return
    cid_chest = demo_id(chest)
    yield from stand_checked(chest, 150.0)
    say("CHEST-01", "INFO", "chest %s: pawn set 1.5 m from the chest (teleport, logged) at %s; chest at %s"
        % (cid_chest, pawn().get_actor_location(), chest.get_actor_location()))
    yield from shot("shut")

    # ---- CHEST-02 gold and action names before
    gold_before = gold_of(s, cid) if s and cid else "NOT RUN (no store or character)"
    names_before = names_of(chest)
    say("CHEST-02", "INFO", "gold before %s; action names before %s; kind %s"
        % (gold_before, names_before, kind_of(chest)))

    # ---- CHEST-03 magic key: give it, R until Magic is current, E, then E on Open if listed
    if s and cid:
        okg, rg = call(s, "add_item", cid, KEY, 1)
        say("CHEST-03-key", "INFO", "store add_item %s x1 for %s: ok=%s ret=%s" % (KEY, cid, okg, ret(rg)))
    off = log_size()
    for _ in range(6):
        if kind_of(chest) == 4:
            break
        key("R", 0.1)
        yield 0.6
    say("CHEST-03-R", "INFO", "R pressed until Magic is current; kind now %s; names %s"
        % (kind_of(chest), names_of(chest)))
    if kind_of(chest) == 4:
        key("E", 0.1)
        yield 2.0
        say("CHEST-03-E", "INFO", "E on Use the magic key; names now %s; DDEVENT chest: %s"
            % (names_of(chest), " | ".join(chest_events(off)[:4]) or "none"))
    else:
        say("CHEST-03-E", "FAIL", "Use the magic key never became the current action (kind %s)" % kind_of(chest))
    if "Open the chest" in (names_of(chest) or []):
        key("E", 0.1)
        yield 2.0
        say("CHEST-03-open", "INFO", "E on Open the chest; names now %s" % names_of(chest))
    if any(n.startswith("Take") for n in (names_of(chest) or [])):
        key("E", 0.1)
        yield 2.0
        say("CHEST-03-take", "INFO", "E on Take what's left; names now %s" % names_of(chest))
    yield from shot("open")

    # ---- CHEST-04 gold and names after
    gold_after = gold_of(s, cid) if s and cid else "NOT RUN (no store or character)"
    names_after = names_of(chest)
    opened = names_after is not None and not any(
        n == "Open the chest" or "lock" in n.lower() or "Break" in n or "Pick" in n for n in names_after)
    empty = names_after == []
    say("CHEST-04", "PASS" if (opened and empty) else "FAIL",
        "opened=%s empty=%s; gold before %s after %s; names after %s; DDEVENT chest: %s"
        % (opened, empty, gold_before, gold_after, names_after, " | ".join(chest_events(off)[:6]) or "none"))

    # ---- CHEST-05 save, end play, begin play, load, same chest
    gid = ""
    okgg, gg = call(s, "get_current_game") if s else (False, None)
    if okgg:
        gid = game_id_of(ret(gg))
    okd, rd = call(s, "debug_save", 1) if s else (False, "no store")
    say("CHEST-05-save", "INFO" if okd else "FAIL", "debug_save(1) for game '%s': ok=%s ret=%s" % (gid, okd, ret(rd)))
    ok = yield from end_and_restart()
    if not ok:
        say("CHEST-05-restart", "FAIL", "play world or pawn not ready 40 s after the restart")
        return
    s2 = None
    t0 = time.time()
    while s2 is None and time.time() - t0 < 20.0:
        yield 0.2
        s2 = store()
    chest_pre = chest_with_id(cid_chest) if s2 else None
    say("CHEST-05-restart", "INFO" if chest_pre else "FAIL",
        "play begun again; chest %s before the load: names %s"
        % (cid_chest, names_of(chest_pre) if chest_pre else "chest not found"))
    okl, rl = call(s2, "load_game", gid) if s2 else (False, "no store")
    say("CHEST-05-load", "INFO" if okl else "FAIL",
        "load_game('%s'): ok=%s ret=%s" % (gid, okl, rl))
    yield 1.5
    chest2 = chest_with_id(cid_chest)
    names_loaded = names_of(chest2) if chest2 else None
    gold_loaded = gold_of(s2, cid) if s2 and cid else "NOT RUN (no store or character)"
    loaded_ok = names_loaded == [] and gold_loaded == gold_after
    say("CHEST-05", "PASS" if loaded_ok else "FAIL",
        "after load: chest %s names %s (opened and empty = []); gold %s (after open was %s)"
        % (cid_chest, names_loaded, gold_loaded, gold_after))
    if chest2:
        stand_at(chest2, 150.0, front=True)
        yield 0.5
    yield from shot("loaded")

    # ---- CHEST-06 pictures: ore golem, mine wraith standing, clerk at her desk
    mons = find("DDSceneCreature")
    golem = next((m for m in mons if monster_of(m) == "mon_2"), None)
    if golem is None:
        say("CHEST-06-golem", "NOT RUN", "no ore golem (mon_2) in the play world")
    else:
        stand_at(golem, 300.0)
        yield 0.5
        yield from shot("ore_golem")
    wraith = next((m for m in mons if monster_of(m) == "mon_3"), None)
    if wraith is None:
        say("CHEST-06-wraith", "NOT RUN", "no mine wraith (mon_3) in the play world")
    else:
        stand_at(wraith, 300.0)
        yield 0.5
        yield from shot("wraith_standing")
    # ---- CHEST-07 the wraith two seconds after its death: no Python route to kill a monster
    say("CHEST-07", "NOT RUN", "wraith death picture: no Python route to kill a monster (TakeBlow is not a UFUNCTION; "
        "no kill console command); real attack input was not scripted in this run")
    clerks = clerk_actors()
    if not clerks:
        say("CHEST-06-clerk", "NOT RUN", "no talker with person id hall_desk (the clerk) in the play world")
    else:
        desk = clerks[0]
        stand_at(desk, 200.0)
        yield 0.5
        yield from shot("clerk_desk")
    say("END", "INFO", "steps finished")


def tick(dt):
    if state["busy"]:
        return
    state["age"] += dt
    if state["age"] > GUARD_SECONDS:
        say("GUARD", "FAIL", "run passed %d s; stopped" % GUARD_SECONDS)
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
        unreal.log("[chest-test] end play: " + str(e))


def wait_ready():
    for _ in range(200):
        if ready():
            return True
        yield 0.2
    return False


def main_steps():
    ok = yield from wait_ready()
    if not ok:
        say("START", "FAIL", "play world or pawn not ready in 40 s")
        return
    yield from steps()


def begin():
    sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    sub.load_level("/Game/Maps/DemoLevel")
    sub.editor_request_begin_play()
    state["gen"] = main_steps()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


begin()
