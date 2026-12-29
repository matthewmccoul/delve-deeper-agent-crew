import os; os.environ["DD_HOLD_SECONDS"] = "420"
# T007 hands, part 2 (brief T007-sw-hands-2). Runs in the real editor window: DemoLevel (Chamber 4,0, a room with
# lit wall torches), then TownLevel. Helpers copied from Tests/t007_mend1_test.py. Pictures: "shot showui", copied to
# Saved/Screenshots/T007/hands_<name>.png. Result: Tests/t007_hands_result.txt. Python cannot see the hands; the
# pictures are the check. Each picture is taken at the start of its showui call, so its timing is approximate.
import os, shutil, time, traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_hands_result.txt")
PNG_SIG = b"\x89PNG\r\n\x1a\n"
GUARD_S, SEED = 420.0, 7201
VIEW_SPOT = unreal.Vector(3273.0, -73.0, 140.0)  # Chamber 4,0 (same spot as Tests/t007_hands_b_test.py)
HEROES = []  # the active hero, healed before each picture (a monster in Chamber 4,0 struck the hero in round 2)
RIGHT = [("fist", None), ("knife", "wpn_knife"), ("hatchet", "wpn_hatchet"), ("sword", "wpn_sword"),
         ("staff", "wpn_staff"), ("torch", ("torch_dark", "torch"))]
SHIELDS = ["shd_plank", "shd_round", "shd_dwarf"]
lines = []
state = {"gen": None, "wait": 0.0, "busy": False, "done": False, "t0": 0.0, "fin": 0.0, "handle": None}


def say(msg):
    lines.append(str(msg))
    unreal.log("[T007HANDS2] " + str(msg))
    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def first(r):
    return r[0] if isinstance(r, tuple) and r else r


def call(fn, *args):
    try:
        return True, fn(*args)
    except Exception as exc:
        return False, "%s: %s" % (type(exc).__name__, (str(exc) or "").splitlines()[:1])


def fld(o, *names):
    for n in names:
        try:
            return o.get_editor_property(n)
        except Exception:
            pass
    return None


def world():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception:
        return None


def store():
    if world() is None:
        return None
    return next((x for x in unreal.ObjectIterator(unreal.DDGameStore) if not x.get_name().startswith("Default__")), None)


def pawn_pc():
    w = world()
    if w is None:
        return None, None
    return unreal.GameplayStatics.get_player_pawn(w, 0), unreal.GameplayStatics.get_player_controller(w, 0)


def run_console(cmd):
    unreal.log("[T007HANDS2] console: " + cmd)
    unreal.SystemLibrary.execute_console_command(world(), cmd)


def ch(s, cid):
    return next((c for c in s.get_characters() if str(fld(c, "Id", "id")) == cid), None)


def pack_index(s, cid, item_id):
    for i, it in enumerate(fld(ch(s, cid), "Pack", "pack") or []):
        if str(fld(it, "Id", "id")) == item_id:
            return i
    return -1


def worn(s, cid, slot):
    try:
        st = fld(fld(ch(s, cid), "Equipment", "equipment"), slot.capitalize(), slot)
        return str(fld(st, "Id", "id"))
    except Exception:
        return "?"


def look(body, face, hair, tone=0):
    a = unreal.DDAppearance()
    a.body, a.face, a.hair, a.clothes = body, face, hair, "clothes_1"
    a.skin_tone, a.hair_colour, a.cloth_colour = tone, 0, 0
    return a


def stats_for(cls):  # 14 in the class's own stat, 9 in the others
    st = unreal.DDStats()
    main = {"mage": "int", "warrior": "str"}[cls]
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        st.set_editor_property(k, 14 if k == main else 9)
    return st


def make(s, name, gender, body, face, hair, cls, tone=0):
    ok, r = call(s.new_character, name, gender, look(body, face, hair, tone), unreal.DDAlign.NEUTRAL, cls, stats_for(cls))
    cid = str(s.get_active_character_id())  # NewCharacter makes the new one active
    say("MAKE %s | %s, %s, skin tone %d | new_character %s | id %s" % (name, cls, body, tone, "ok" if ok else r, cid))
    return cid


def equip(s, cid, item_id):
    """Add the item to the pack and equip it. item_id may be a tuple of ids to try in turn."""
    ids = item_id if isinstance(item_id, tuple) else (item_id,)
    for iid in ids:
        call(s.add_item, cid, iid, 1)
        idx = pack_index(s, cid, iid)
        if idx < 0:
            say("EQUIP %s | not in the pack after add_item" % iid)
            continue
        ok, r = call(s.equip_item, cid, idx)
        slot = "shield" if iid.startswith("shd_") else "weapon"
        now = worn(s, cid, slot)
        say("EQUIP %s | ret %s | %s slot now %s" % (iid, first(r) if ok else r, slot, now))
        if now == iid:
            return True
    return False


def unequip_weapon(s, cid):
    """UnequipItem(CharacterId, EDDSlot Slot): the slot is the EDDSlot enum, so try the names it may have."""
    enum = getattr(unreal, "DDSlot", None)
    if enum is None:
        return say("UNEQUIP weapon | no unreal.DDSlot enum; weapon slot stays %s" % worn(s, cid, "weapon"))
    for name in ("WEAPON", "Weapon", "MainHand", "MAIN_HAND", "Main_hand"):
        val = getattr(enum, name, None)
        if val is None:
            continue
        ok, r = call(s.unequip_item, cid, val)
        now = worn(s, cid, "weapon")
        say("UNEQUIP weapon via DDSlot.%s | ret %s; weapon slot now %s" % (name, first(r) if ok else r, now))
        if ok and now in ("", "None", "?"):
            return
    say("UNEQUIP weapon | no DDSlot name worked; weapon slot stays %s" % worn(s, cid, "weapon"))


def saved_dir():
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception:
        pass
    return os.path.normpath(base)


def newest_pngs(t):
    out = []
    for root, _, files in os.walk(saved_dir()):
        if os.path.basename(root) == "T007":
            continue
        for f in files:
            p = os.path.join(root, f)
            if f.lower().endswith(".png") and os.path.getmtime(p) >= t - 0.5:
                out.append(p)
    return sorted(out, key=os.path.getmtime, reverse=True)


def showui(name):
    """'shot showui' now; copy the new PNG to Saved/Screenshots/T007/hands_<name>.png."""
    t_before = time.time()
    s_now = store()
    for hero in HEROES:
        if s_now is not None and hero:
            okh, rh = call(s_now.heal_character, hero, 100)
            say("HEAL %s before %s | ret %s" % (hero, name, rh if okh else rh))
    run_console("shot showui")
    yield 1.0
    found, last_size, same, t0 = None, -1, 0, time.time()
    while time.time() - t0 < 6.0:
        cands = newest_pngs(t_before)
        if cands:
            size = os.path.getsize(cands[0])
            same = same + 1 if size > 0 and size == last_size else 0
            last_size = size
            if same >= 2:
                found = cands[0]
                break
        yield 0.3
    if not found:
        return say("PICTURE %s MISSING | shot showui wrote no PNG outside T007" % name)
    d = os.path.join(saved_dir(), "Screenshots", "T007")
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, "hands_%s.png" % name)
    try:
        shutil.copy2(found, dst)
    except Exception as exc:
        return say("PICTURE %s NOT COPIED | %s | left at %s" % (name, type(exc).__name__, found))
    ok = open(dst, "rb").read(8) == PNG_SIG
    say("PICTURE %s %s | %s (from %s) on %s" % (name, "saved" if ok else "BAD PNG", dst, found,
                                              world().get_name() if world() else "no world"))


def wait_store(seconds):
    for _ in range(int(seconds / 0.2)):
        s = store()
        if s is not None:
            return s
        yield 0.2
    return None


def run():
    s = yield from wait_store(15.0)
    if s is None:
        return say("NOT RUN - store | no DDGameStore in the play world")
    ok, r = call(s.new_game, "T007 hands part 2")
    gid = str(first(r)) if ok else ""
    say("NEW GAME | ret %s | game id %s" % ("ok" if ok else r, gid or "none"))
    s.set_seed(SEED)
    arm = make(s, "Arm", "m", "body_m", "face_1", "hair_1", "warrior")
    okd, rd = call(s.move_character, arm, unreal.DDPlace.DUNGEON, "", unreal.Vector(0.0, 0.0, 0.0), 0.0)
    say("MOVE Arm to DUNGEON | ret %s" % (first(rd) if okd else rd))
    HEROES[:] = [arm]
    yield 1.0
    pawn = None
    for _ in range(60):
        pawn = pawn_pc()[0]
        if pawn is not None:
            break
        yield 0.2
    if pawn is None:
        return say("NOT RUN - pawn | no player pawn in the play world")
    pawn.set_actor_location(VIEW_SPOT, False, False)
    pawn_pc()[1].set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    say("SETUP Arm (warrior, body_m) at Chamber 4,0; weapon %s, shield %s" % (worn(s, arm, "weapon"), worn(s, arm, "shield")))
    yield 0.8

    # Stage 1: the right hand in turn, on one hero.
    staff_failed = False
    for label, item in RIGHT:
        if item is None:
            unequip_weapon(s, arm)
        elif not equip(s, arm, item):
            say("HAND %s | the item did not reach the weapon slot; no picture of this hand for this hero" % label)
            staff_failed = staff_failed or label == "staff"
            if label == "staff":
                continue  # a picture now would show the sword still in hand: skip it, Wren shows the staff
        yield 0.6
        yield from showui(label)

    # Stage 2: the sword with each shield.
    equip(s, arm, "wpn_sword")
    for sh in SHIELDS:
        equip(s, arm, sh)
        yield 0.6
        yield from showui("sword_%s" % sh)

    # Stage 3: the sword with the plank shield, in action.
    equip(s, arm, "shd_plank")
    yield 0.5
    run_console("dd.key LeftMouseButton 0.1")  # the blow: sword swing 1.0 s x BlowFraction 0.5, about 0.5 s after the key
    yield 0.5
    yield from showui("sword_blow")
    yield 1.0
    t_block = time.time()
    run_console("dd.key RightMouseButton 4.0")  # Block held 4 s; the picture is taken 0.8 s in
    yield 0.8
    yield from showui("sword_block")
    while time.time() - t_block < 4.5:
        yield 0.2
    run_console("dd.key One 0.1")  # the first hotbar key: a Cast; picture at 0.4 s
    yield 0.4
    yield from showui("sword_cast")
    yield 1.0
    run_console("dd.key W 2.0")  # walking
    yield 0.8
    yield from showui("sword_walk")
    yield 1.5

    # Stage 4: a Mage with a staff, if the warrior could not hold one.
    if staff_failed:
        wren = make(s, "Wren", "f", "body_f", "face_2", "hair_2", "mage")
        equip(s, wren, "wpn_staff")
        okw, rw = call(s.move_character, wren, unreal.DDPlace.DUNGEON, "", unreal.Vector(0.0, 0.0, 0.0), 0.0)
        say("MOVE Wren to DUNGEON | ret %s" % (first(rw) if okw else rw))
        HEROES[:] = [wren]
        yield 1.0
        p_w = pawn_pc()[0]
        if p_w is not None:
            p_w.set_actor_location(VIEW_SPOT, False, False)
        yield 0.8
        yield from showui("staff_mage_wren")

    # Stage 5: Brin, body_f, dark skin tone (index 3), the knife.
    brin = make(s, "Brin", "f", "body_f", "face_2", "hair_2", "warrior", tone=3)
    equip(s, brin, "wpn_knife")
    okb, rb = call(s.move_character, brin, unreal.DDPlace.DUNGEON, "", unreal.Vector(0.0, 0.0, 0.0), 0.0)
    say("MOVE Brin to DUNGEON | ret %s" % (first(rb) if okb else rb))
    HEROES[:] = [brin]
    yield 1.0
    p_b = pawn_pc()[0]
    if p_b is not None:
        p_b.set_actor_location(VIEW_SPOT, False, False)
    yield 0.8
    yield from showui("brin_knife_dark_skin")

    # Stage 6: the town square with the sword. A new warrior holds it, then the game goes to town and back.
    arm2 = make(s, "Arm2", "m", "body_m", "face_1", "hair_1", "warrior")
    equip(s, arm2, "wpn_sword")
    equip(s, arm2, "shd_plank")
    okm, rm = call(s.move_character, arm2, unreal.DDPlace.TOWN, "", unreal.Vector(0.0, 0.0, 0.0), 0.0)
    say("MOVE Arm2 to TOWN | ret %s" % (first(rm) if okm else rm))
    oka, ra = call(s.autosave_now)
    say("SAVE | AutosaveNow ret %s" % (first(ra) if oka else ra))
    yield 1.0
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.editor_request_end_play()
    yield 2.0
    les.load_level("/Game/Maps/TownLevel")
    yield 1.5
    les.editor_request_begin_play()
    s = yield from wait_store(20.0)
    if s is None:
        return say("TOWN | no DDGameStore after begin play on TownLevel")
    okl, rl = call(s.load_game, gid) if gid else (False, "no game id")
    say("LOAD | load_game ret %s on TownLevel" % (first(rl) if okl else rl))
    yield 1.5
    yield from showui("town_sword")
    say("T007 HANDS PART 2 END | pictures written; the look is judged in work/T007/tests/hands.md")


def finish():
    if state["done"]:
        return
    state["done"], state["fin"] = True, time.time()
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()


def tick(dt):
    if state["done"]:
        if time.time() - state["fin"] > 3.0 and state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
            state["handle"] = None
        return
    if state["gen"] is None or state["busy"]:
        return  # a picture pumps the Slate tick again: skip while busy
    if time.time() - state["t0"] > GUARD_S:
        say("NOT RUN - wall-clock guard %.0f s reached; the rest did not run" % GUARD_S)
        return finish()
    state["busy"] = True
    try:
        state["wait"] -= float(dt)
        if state["wait"] <= 0:
            state["wait"] = float(next(state["gen"]) or 0.0)
    except StopIteration:
        finish()
    except Exception:
        say("EXCEPTION\n" + traceback.format_exc())
        finish()
    finally:
        state["busy"] = False


def main():
    if os.path.exists(RESULT):
        os.remove(RESULT)
    state["t0"] = time.time()
    say("T007 hands part 2 start (right hands, sword with shields, blow, block, cast, walk, Brin, town)")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level("/Game/Maps/DemoLevel")
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
