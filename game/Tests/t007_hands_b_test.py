"""T007 hands, job b (brief T007-sw-hands-b): one hero holding the knife in a lit room, one picture.

Runs in the real editor window. Starts on TownLevel: one warrior, the knife equipped (no shield, no torch, so the
left hand must show nothing). The hero is moved to DemoLevel, Chamber 4,0 (room_4_0, the room with the wall torches),
the game is autosaved, play ends, DemoLevel opens, the same game is loaded, the pawn is placed at the view spot and
ONE picture is taken. The probe lines show which hand parts are on the pawn and whether they are visible.
Results: Tests/t007_hands_b_result.txt. Picture: Saved/Screenshots/T007/hands_b_*.png.
Python cannot see the held meshes; the picture is the check of the orientation.
"""
import os
import time
import traceback

import unreal

GUARD_S = 44.0
SEED = 7011
PNG_SIG = b"\x89PNG\r\n\x1a\n"
KNIFE = "wpn_knife"
VIEW_SPOT = (3273.0, -73.0, 140.0)  # standing spot inside Chamber 4,0 (the spot the T006 pictures used)
RESULT = None
rows = []
pics = []
state = {"gen": None, "wait": 0.0, "busy": False, "t0": 0.0, "done": False, "handle": None}


def log(msg):
    unreal.log("[T007HANDSB] " + msg)


def write_result():
    if RESULT:
        with open(RESULT, "w", encoding="utf-8") as f:
            for r in rows:
                f.write("%s | %s | %s\n" % r)
            for p in pics:
                f.write("PICTURE | %s\n" % p)


def say(row, status, text):
    rows.append((row, status, text))
    log("%s %s %s" % (row, status, text))
    write_result()


def fld(o, *names):
    for n in names:
        try:
            return o.get_editor_property(n)
        except Exception:
            pass
    return None


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def map_name():
    w = world()
    return w.get_name() if w is not None else "none"


def store():
    if world() is None:
        return None
    return next((x for x in unreal.ObjectIterator(unreal.DDGameStore)
                 if not x.get_name().startswith("Default__")), None)


def call(fn, *args):
    try:
        return True, fn(*args)
    except Exception:
        log("call failed: " + traceback.format_exc().strip().splitlines()[-1])
        return False, None


def first(r):
    return r[0] if isinstance(r, tuple) and r else r


def last(r):
    if isinstance(r, tuple):
        return r[-1] if r else None
    return r


def look():
    a = unreal.DDAppearance()
    a.body, a.face, a.hair, a.clothes = "body_m", "face_1", "hair_1", "clothes_1"
    a.skin_tone, a.hair_colour, a.cloth_colour = 0, 0, 0
    return a


def stats_warrior():
    st = unreal.DDStats()
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        st.set_editor_property(k, 14 if k == "str" else 9)
    return st


def ch(s, cid):
    return next((c for c in s.get_characters() if str(fld(c, "Id", "id")) == cid), None)


def pack_index(s, cid, item_id):
    c = ch(s, cid)
    for i, it in enumerate(fld(c, "Pack", "pack") or []):
        if str(fld(it, "Id", "id")) == item_id:
            return i
    return -1


def worn_id(s, cid, slot):
    st = fld(fld(ch(s, cid), "Equipment", "equipment"), slot.capitalize(), slot)
    return str(fld(st, "Id", "id"))


def saved_dir():
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception:
        pass
    return os.path.normpath(base)


def vec(v):
    try:
        return "(%.1f, %.1f, %.1f)" % (v.x, v.y, v.z)
    except Exception:
        return str(v)


def shot(label):
    """One picture of the current view. Waits until the PNG exists and its size stops changing."""
    d = os.path.join(saved_dir(), "Screenshots", "T007")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "hands_b_%s.png" % label)
    if os.path.exists(path):
        os.remove(path)
    state["wait"] = 0.8
    yield
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, path)
    t0 = time.time()
    last_size, stable = -1, 0
    while time.time() - t0 < 6.0:
        state["wait"] = 0.4
        yield
        size = os.path.getsize(path) if os.path.exists(path) else -1
        stable = stable + 1 if (size > 0 and size == last_size) else 0
        last_size = size
        if stable >= 2:
            break
    ok = os.path.exists(path) and os.path.getsize(path) > 0
    if ok:
        with open(path, "rb") as f:
            ok = f.read(8) == PNG_SIG
    if ok:
        pics.append(path)
    say("PIC-" + label, "PASS" if ok else "FAIL",
        "picture %s on map %s (%s)" % (path, map_name(), "PNG" if ok else "not written"))


def probe(label):
    """The arms parts on the pawn: mesh, visibility, world location and scale."""
    w = world()
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
    if pawn is None:
        say("PROBE-" + label, "FAIL", "no pawn in world %s" % map_name())
        return
    say("PROBE-" + label + "-PAWN", "NOTE", "pawn %s at %s" % (pawn.get_name(), vec(pawn.get_actor_location())))
    for c in unreal.ObjectIterator(unreal.StaticMeshComponent):
        try:
            nm = c.get_name()
            owner = c.get_owner()
        except Exception:
            continue
        if nm.startswith("Default__") or "DDViewArms" not in nm and "DDRight" not in nm and "DDLeft" not in nm:
            continue
        mesh = fld(c, "static_mesh")
        say("PROBE-" + label + "-" + nm, "NOTE",
            "owner %s; mesh %s; visible %s; hidden_in_game %s; world location %s; world scale %s"
            % (owner.get_name() if owner else "none", mesh.get_name() if mesh else "NO MESH",
               fld(c, "visible"), fld(c, "hidden_in_game"), vec(c.get_world_location()), vec(c.get_world_scale())))


def wait_store(seconds):
    t0 = time.time()
    s = None
    while s is None and time.time() - t0 < seconds:
        state["wait"] = 0.1
        yield
        s = store()
    state["store"] = s


def run():
    yield from wait_store(15.0)
    s = state.get("store")
    if s is None:
        say("SETUP", "FAIL", "no DDGameStore in the world within 15 s")
        return

    # Phase A: TownLevel. One warrior, the knife equipped.
    okn, rn = call(s.new_game, "Hands B")
    gid = str(last(rn) or "")
    s.set_seed(SEED)
    cok, rc = call(s.new_character, "Hand", "m", look(), unreal.DDAlign.NEUTRAL, "warrior", stats_warrior())
    cid = str(last(rc) or s.get_active_character_id())
    say("SETUP", "PASS" if (okn and cok and cid) else "FAIL",
        "map %s; game %s; character %s" % (map_name(), gid, cid))
    call(s.add_item, cid, KNIFE, 1)
    idx = pack_index(s, cid, KNIFE)
    oke, re_ = call(s.equip_item, cid, idx) if idx >= 0 else (False, None)
    say("EQUIP-" + KNIFE, "PASS" if (oke and first(re_)) else "FAIL",
        "EquipItem pack index %d ret %s; weapon hand now %s" % (idx, first(re_), worn_id(s, cid, "weapon")))
    state["wait"] = 0.3
    yield

    # Move to Chamber 4,0, save, leave play.
    okm, rm = call(s.move_character, cid, unreal.DDPlace.DUNGEON, "", unreal.Vector(*VIEW_SPOT), 0.0)
    say("MOVE-CHAMBER-4-0", "PASS" if (okm and first(rm)) else "FAIL", "MoveCharacter to DUNGEON ret %s" % first(rm))
    oks, rs = call(s.autosave_now)
    say("SAVE", "PASS" if (oks and first(rs)) else "FAIL", "AutosaveNow ret %s" % first(rs))
    state["wait"] = 1.0
    yield
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.editor_request_end_play()
    state["wait"] = 2.0
    yield
    les.load_level("/Game/Maps/DemoLevel")
    state["wait"] = 1.5
    yield
    les.editor_request_begin_play()

    # Phase B: DemoLevel. The same game, loaded from the autosave.
    yield from wait_store(20.0)
    s = state.get("store")
    if s is None:
        say("DUNGEON-SETUP", "FAIL", "no store after begin play on %s" % map_name())
        return
    okl, rl = call(s.load_game, gid)
    say("LOAD", "PASS" if (okl and first(rl)) else "FAIL", "LoadGame ret %s on map %s" % (first(rl), map_name()))
    state["wait"] = 1.0
    yield
    cid = str(s.get_active_character_id())
    pawn = unreal.GameplayStatics.get_player_pawn(world(), 0)
    if pawn is not None:
        pawn.set_actor_location(unreal.Vector(*VIEW_SPOT), False, False)
        state["wait"] = 0.6
        yield
    say("HAND-BEFORE-PICTURE", "NOTE", "weapon hand %s; left hand %s on map %s"
        % (worn_id(s, cid, "weapon"), worn_id(s, cid, "shield"), map_name()))
    probe("knife")
    state["wait"] = 0.6
    yield
    yield from shot("knife_lit_room")
    state["done"] = True


def finish():
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    write_result()


def tick(dt):
    if state["done"]:
        finish()
        return
    if state["busy"]:
        return
    if time.time() - state["t0"] > GUARD_S:
        say("GUARD", "FAIL", "script passed %.0f s and was stopped on map %s" % (GUARD_S, map_name()))
        state["done"] = True
        finish()
        return
    if state["wait"] > 0.0:
        state["wait"] -= dt
        return
    if state["gen"] is None:
        return
    state["busy"] = True
    try:
        next(state["gen"])
    except StopIteration:
        state["gen"] = None
        state["done"] = True
    except Exception:
        say("ERROR", "FAIL", traceback.format_exc().strip().splitlines()[-1])
        state["done"] = True
    finally:
        state["busy"] = False


def main():
    global RESULT
    RESULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t007_hands_b_result.txt")
    if os.path.exists(RESULT):
        os.remove(RESULT)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level("/Game/Maps/TownLevel")
    les.editor_request_begin_play()
    state["t0"] = time.time()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
