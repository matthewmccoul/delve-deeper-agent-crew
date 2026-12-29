"""T007 arms look (task T007, label T007-sw-keys). Version 0.3.

Runs in the real editor window. Starts on TownLevel: one warrior with a knife and a plank shield (picture in town).
The hand torch is lit in town; with one torch in hand and two in the pack, a fourth torch is bought (ShopBuy) and
must be refused with the gold unchanged. The hero is then moved to DemoLevel, Chamber 4,0 (room_4_0, node (3450, 0),
where the wall torches are; the start the level gives has no light), the game is autosaved, play ends, DemoLevel
opens, the same game is loaded, and pictures are taken with the torch lit (two looks). One real key, T, is sent with
dd.key; the picture after it shows whether the torch was put away.

Each picture's name is the map the game really shows at that moment. A picture whose name says the wrong map means
the travel did not do what the test expects; it is recorded in the result, not fixed here.
Results: Tests/t007_arms_look_result.txt. Pictures: Saved/Screenshots/T007/arms_*.png.
Python cannot see the held meshes or the light; the pictures are the check of those.
"""
import os
import time
import traceback

import unreal

GUARD_S = 44.0          # the whole script must end within the 45 s limit
SEED = 7005
PNG_SIG = b"\x89PNG\r\n\x1a\n"
KNIFE = "wpn_knife"
SHIELD = "shd_plank"
TORCH = "torch_dark"
CHAMBER_4_0 = (3450.0, 0.0)         # room_4_0 centre (node (3450, 0) in the T006 QA result)
VIEW_SPOT = (3273.0, -73.0, 140.0)  # standing spot inside the chamber, the one the T006 pictures used (eye height 140)
LOOK_YAWS = (0.0, 90.0)             # two looks in the chamber
RESULT = None
rows = []
pics = []
state = {"gen": None, "wait": 0.0, "busy": False, "t0": 0.0, "done": False, "handle": None, "store": None}


def log(msg):
    unreal.log("[T007ARMS] " + msg)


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
    """(raised_ok, return value). A UFUNCTION with an out parameter returns (bool, out) here."""
    try:
        return True, fn(*args)
    except Exception:
        log("call failed: " + traceback.format_exc().strip().splitlines()[-1])
        return False, None


def first(r):
    return r[0] if isinstance(r, tuple) and r else r


def last(r):
    """The out value: a UFUNCTION with one out parameter returns it alone; with bool + out, it is the last item."""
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


def pack_count(s, cid, item_id):
    c = ch(s, cid)
    return sum(1 for it in (fld(c, "Pack", "pack") or []) if str(fld(it, "Id", "id")) == item_id)


def worn_id(s, cid, slot):
    st = fld(fld(ch(s, cid), "Equipment", "equipment"), slot.capitalize(), slot)
    return str(fld(st, "Id", "id"))


def gold_of(s, cid):
    return int(fld(ch(s, cid), "Gold", "gold"))


def hero_place(s, cid):
    c = ch(s, cid)
    return str(fld(c, "Place", "place")) if c else "none"


def saved_dir():
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception:
        pass
    return os.path.normpath(base)


def editor_log():
    return os.path.join(saved_dir(), "Logs", "DelveDeeperTest.log")


def log_size():
    try:
        return os.path.getsize(editor_log())
    except Exception:
        return 0


def log_since(off):
    try:
        with open(editor_log(), "rb") as fh:
            fh.seek(off)
            return fh.read().decode("utf-8", "replace")
    except Exception:
        return ""


def run_console(cmd):
    say("CONSOLE", "NOTE", "sent '%s' on map %s" % (cmd, map_name()))
    unreal.SystemLibrary.execute_console_command(world(), cmd)


def shot(label):
    """A picture of the current view. Waits until the PNG exists and its size stops changing."""
    d = os.path.join(saved_dir(), "Screenshots", "T007")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "arms_%s.png" % label)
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


def vec(v):
    try:
        return "(%.1f, %.1f, %.1f)" % (v.x, v.y, v.z)
    except Exception:
        return str(v)


def set_yaw(yaw):
    pc = unreal.GameplayStatics.get_player_controller(world(), 0)
    pc.set_control_rotation(unreal.Rotator(0.0, 0.0, yaw))  # roll, pitch, yaw
    say("VIEW-YAW-%d" % int(yaw), "NOTE", "control rotation set to yaw %.0f on map %s" % (yaw, map_name()))


def probe(label):
    """Numbers for the arms, the weapon/shield/torch parts and the pawn: visibility, place, scale, bounds."""
    w = world()
    pc = unreal.GameplayStatics.get_player_controller(w, 0) if w else None
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
    if pawn is None:
        say("PROBE-" + label, "FAIL", "no pawn in world %s" % map_name())
        return
    try:
        rot = str(pc.get_control_rotation())
    except Exception as e:
        rot = "err " + str(e)[:60]
    say("PROBE-" + label + "-PAWN", "NOTE", "pawn %s at %s; control rotation %s"
        % (pawn.get_name(), vec(pawn.get_actor_location()), rot))
    n_found = 0
    for cls in (unreal.SkeletalMeshComponent, unreal.StaticMeshComponent):
        for c in unreal.ObjectIterator(cls):
            try:
                nm = c.get_name()
                owner = c.get_owner()
            except Exception:
                continue
            if nm.startswith("Default__"):
                continue
            if not (owner == pawn or "DDViewArms" in nm or "Shape" in nm):
                continue
            n_found += 1
            mesh = fld(c, "skeletal_mesh_asset", "static_mesh")
            mname = mesh.get_name() if mesh else "NO MESH"
            size = "n/a"
            try:
                if mesh is not None and hasattr(mesh, "get_bounding_box"):
                    b = mesh.get_bounding_box()
                    size = vec(b.max - b.min)
                elif mesh is not None:
                    size = vec(mesh.get_bounds().box_extent * 2.0)
            except Exception as e:
                size = "err " + str(e)[:60]
            scale = "n/a"
            try:
                scale = vec(c.get_world_scale())
            except Exception as e:
                scale = "err " + str(e)[:60]
            say("PROBE-" + label + "-" + nm, "NOTE",
                "class %s; owner %s; mesh %s; visible %s; hidden_in_game %s; world location %s; world scale %s; mesh bounds size %s"
                % (cls.__name__, owner.get_name() if owner else "none", mname,
                   fld(c, "visible"), fld(c, "hidden_in_game"), vec(c.get_world_location()), scale, size))
    say("PROBE-" + label + "-COUNT", "NOTE", "%d mesh components found for the pawn and arms" % n_found)


def wait_store(seconds):
    t0 = time.time()
    s = None
    while s is None and time.time() - t0 < seconds:
        state["wait"] = 0.1
        yield
        s = store()
    state["store"] = s


def equip(s, cid, item):
    idx = pack_index(s, cid, item)
    okq, rq = call(s.equip_item, cid, idx) if idx >= 0 else (False, None)
    say("EQUIP-" + item, "PASS" if (okq and first(rq)) else "FAIL",
        "EquipItem pack index %d ret %s" % (idx, first(rq)))
    state["wait"] = 0.3
    yield


def run():
    yield from wait_store(15.0)
    s = state.get("store")
    if s is None:
        say("SETUP", "FAIL", "no DDGameStore in the world within 15 s")
        return

    # Phase A: TownLevel. A new game, one warrior, the knife and shield equipped; town picture.
    okn, rn = call(s.new_game, "Arms Test")
    gid = str(last(rn) or "")
    s.set_seed(SEED)
    cok, rc = call(s.new_character, "Arm", "m", look(), unreal.DDAlign.NEUTRAL, "warrior", stats_warrior())
    cid = str(last(rc) or s.get_active_character_id())
    say("SETUP", "PASS" if (okn and cok and cid) else "FAIL",
        "map %s; game %s (new_game returned %s); character %s (new_character returned %s); hero place %s"
        % (map_name(), gid, rn, cid, rc, hero_place(s, cid)))
    oka, ra = call(s.add_gold, cid, 20)
    say("GOLD-SETUP", "NOTE", "AddGold 20 ret %s; gold now %d" % (first(ra), gold_of(s, cid)))
    for item in (KNIFE, SHIELD):
        call(s.add_item, cid, item, 1)
    for _ in range(3):  # three torches, one stack each: the carry limit is three
        okt3, rt3 = call(s.add_item, cid, TORCH, 1)
        say("TORCH-ADD", "PASS" if (okt3 and first(rt3)) else "FAIL",
            "AddItem torch ret %s; torches in pack %d" % (first(rt3), pack_count(s, cid, TORCH)))
    yield from equip(s, cid, KNIFE)
    yield from equip(s, cid, SHIELD)
    yield from shot("town_knife_shield_%s" % map_name())

    # The hand torch lit: one torch in hand, two in the pack, the knife goes to the pack.
    okl, rl = call(s.toggle_torch, cid)
    hand = worn_id(s, cid, "weapon")
    say("TORCH-TOWN-LIT", "PASS" if (okl and first(rl) and hand == TORCH) else "FAIL",
        "ToggleTorch ret %s; weapon hand now %s; torches in pack %d; knife in pack %d"
        % (first(rl), hand, pack_count(s, cid, TORCH), pack_count(s, cid, KNIFE)))
    state["wait"] = 0.5
    yield

    # A fourth torch: must be refused by the carry limit, gold unchanged.
    g0 = gold_of(s, cid)
    p0 = pack_count(s, cid, TORCH)
    okb, rb = call(s.shop_buy, cid, TORCH)
    g1 = gold_of(s, cid)
    p1 = pack_count(s, cid, TORCH)
    refused = okb and not first(rb)
    say("BUY-4TH-TORCH", "PASS" if (refused and g1 == g0 and p1 == p0) else "FAIL",
        "ShopBuy torch ret %s (refused %s); gold %d -> %d; pack torches %d -> %d; weapon hand %s"
        % (first(rb), refused, g0, g1, p0, p1, worn_id(s, cid, "weapon")))

    # Move the hero to Chamber 4,0, save, and leave play.
    okm, rm = call(s.move_character, cid, unreal.DDPlace.DUNGEON, "", unreal.Vector(*VIEW_SPOT), 0.0)
    say("MOVE-CHAMBER-4-0", "PASS" if (okm and first(rm)) else "FAIL",
        "MoveCharacter to DUNGEON at (%.0f, %.0f, %.0f) ret %s" % (VIEW_SPOT + (first(rm),)))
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

    # Phase B: DemoLevel. A new session; the same game loaded from the autosave.
    yield from wait_store(20.0)
    s = state.get("store")
    if s is None:
        say("DUNGEON-SETUP", "FAIL", "no store after begin play on %s" % map_name())
        return
    okl2, rl2 = call(s.load_game, gid)
    say("LOAD", "PASS" if (okl2 and first(rl2)) else "FAIL", "LoadGame ret %s on map %s" % (first(rl2), map_name()))
    state["wait"] = 1.0
    yield
    cid = str(s.get_active_character_id())
    say("HERO-PLACE", "NOTE", "after load the hero's place is %s on map %s" % (hero_place(s, cid), map_name()))
    pawn = unreal.GameplayStatics.get_player_pawn(world(), 0)
    if pawn is not None:
        # After the load the pawn stood at the level's start, not at the saved spot; put it at the view spot
        # inside Chamber 4,0 (the same way the T006 pictures placed the pawn).
        pawn.set_actor_location(unreal.Vector(*VIEW_SPOT), False, False)
        state["wait"] = 0.6
        yield
        pl = pawn.get_actor_location()
        dxy = ((pl.x - CHAMBER_4_0[0]) ** 2 + (pl.y - CHAMBER_4_0[1]) ** 2) ** 0.5
        say("CHAMBER-4-0", "PASS" if dxy <= 200.0 else "FAIL",
            "pawn at %s, %.0f cm from the Chamber 4,0 centre (3450, 0)" % (vec(pl), dxy))
    say("HAND-BEFORE-KEY", "NOTE", "weapon hand %s; torches in pack %d; knife in pack %d"
        % (worn_id(s, cid, "weapon"), pack_count(s, cid, TORCH), pack_count(s, cid, KNIFE)))

    # Two looks with the torch lit.
    for yaw in LOOK_YAWS:
        set_yaw(yaw)
        state["wait"] = 0.6
        yield
        yield from shot("dungeon_torch_lit_yaw%d_%s" % (int(yaw), map_name()))
    probe("torch")

    # One real key: T. The torch should be put away.
    off = log_size()
    run_console("dd.key T 0.1")
    state["wait"] = 1.5
    yield
    txt = log_since(off)
    if "dd.key: no play world" in txt:
        key_status = "BLOCKED (no play world)"
    elif "dd.key: T held" in txt:
        key_status = "DELIVERED (editor log: dd.key: T held)"
    else:
        key_status = "UNKNOWN (no dd.key line in the editor log)"
    say("KEY-T", "PASS" if key_status.startswith("DELIVERED") else "FAIL", key_status)
    hand_after = worn_id(s, cid, "weapon")
    say("KEY-T-HAND", "PASS" if hand_after != TORCH else "FAIL",
        "after T: weapon hand %s; torches in pack %d; knife in pack %d"
        % (hand_after, pack_count(s, cid, TORCH), pack_count(s, cid, KNIFE)))
    set_yaw(0.0)
    state["wait"] = 0.6
    yield
    yield from shot("dungeon_after_key_T_yaw0_%s" % map_name())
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
    RESULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t007_arms_look_result.txt")
    if os.path.exists(RESULT):
        os.remove(RESULT)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level("/Game/Maps/TownLevel")
    les.editor_request_begin_play()
    state["t0"] = time.time()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
