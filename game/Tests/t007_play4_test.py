"""T007 play4 (QA, task T007, label T007-qa-play-4). Version 0.2.

Runs in the real editor window on DemoLevel. Python reaches the store (DDGameStore) and the
world (pawn position, screenshots). What Python cannot reach (walking to a door, pressing F or E,
the menu pages) is written as NOT RUN with the reason, never as a pass.

Version 0.2 (same day, run 3): torch id is torch_dark (items.json); the store's own bool return is
judged, not just "no exception"; SAVE-03 uses DebugLoad of the debug save (1), not LoadGame (autosave).

Results: Tests/t007_play4_result.txt. Pictures: Saved/Screenshots/T007/play4_*.png (copy with bash).
"""
import os
import time
import traceback

import unreal

GUARD_S = 40.0          # the script must end within 45 s
SEED = 7004
PNG_SIG = b"\x89PNG\r\n\x1a\n"
MAIN = {"warrior": "str", "thief": "dex"}
TORCH = "torch_dark"    # items.json id of the torch (the only torch item)
RESULT = None
rows = []               # (row id, PASS|FAIL|NOT RUN, text)
state = {"gen": None, "wait": 0.0, "busy": False, "t0": 0.0, "done": False, "handle": None}
pics = []


def log(msg):
    unreal.log("[T007PLAY4] " + msg)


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


def not_run(row, why):
    say(row, "NOT RUN", why)


def fld(o, *names):
    for n in names:
        try:
            return o.get_editor_property(n)
        except Exception:
            pass
    return None


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def store():
    if world() is None:
        return None
    return next((x for x in unreal.ObjectIterator(unreal.DDGameStore)
                 if not x.get_name().startswith("Default__")), None)


def call(fn, *args):
    """(raised_ok, return_value). raised_ok is only 'no exception'; judge the store by return_value."""
    try:
        r = fn(*args)
        return True, r
    except Exception:
        log("call failed: " + traceback.format_exc().strip().splitlines()[-1])
        return False, None


def ret(r):
    """The store's bool/int return. Out-params can come back as a tuple; the first item is the return."""
    if isinstance(r, tuple):
        return r[0] if r else None
    return r


def look(body, face, hair):
    a = unreal.DDAppearance()
    a.body, a.face, a.hair, a.clothes = body, face, hair, "clothes_1"
    a.skin_tone, a.hair_colour, a.cloth_colour = 0, 0, 0
    return a


def stats_for(cls):
    st = unreal.DDStats()
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        st.set_editor_property(k, 14 if k == MAIN.get(cls, "str") else 9)
    return st


def ch(s, cid):
    return next((c for c in s.get_characters() if str(fld(c, "Id", "id")) == cid), None)


def gold_of(s, cid):
    c = ch(s, cid)
    return int(fld(c, "Gold", "gold") or 0) if c else None


def pack_torches(c):
    out = 0
    for it in (fld(c, "Pack", "pack") or []):
        if "torch" in str(fld(it, "Id", "id")).lower():
            out += int(fld(it, "Count", "count") or 1)
    return out


def shot(label, p):
    """Picture of the world (not menus). Waits for the file to exist and stop growing."""
    base = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
    d = os.path.join(base, "Screenshots", "T007")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "play4_%s.png" % label)
    if os.path.exists(path):
        os.remove(path)
    pawn = unreal.GameplayStatics.get_player_pawn(world(), 0)
    if pawn is not None:
        pawn.set_actor_location(unreal.Vector(p[0], p[1], p[2]), False, False)
    state["wait"] = 0.4
    yield
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, path)
    t0 = time.time()
    last, stable = -1, 0
    while time.time() - t0 < 20.0:
        state["wait"] = 0.5
        yield
        size = os.path.getsize(path) if os.path.exists(path) else -1
        stable = stable + 1 if (size > 0 and size == last) else 0
        last = size
        if stable >= 2:
            break
    ok = os.path.exists(path) and os.path.getsize(path) > 0
    with open(path, "rb") as f:
        ok = ok and f.read(8) == PNG_SIG
    if ok:
        pics.append(path)
    say("PIC-" + label, "PASS" if ok else "FAIL", "picture %s (%s)" % (path, "PNG" if ok else "not written"))
    write_result()


def run():
    t0 = time.time()
    s = None
    while s is None and time.time() - t0 < 20.0:
        state["wait"] = 0.1
        yield
        s = store()
    if s is None:
        say("SETUP", "FAIL", "no DDGameStore in the world within 20 s")
        return
    okn, rn = call(s.new_game, "Play4 Test")
    s.set_seed(SEED)
    gid = str(fld(s.get_current_game(), "Id", "id"))
    cok, rc = call(s.new_character, "Pip", "f", look("body_f", "face_2", "hair_2"),
                   unreal.DDAlign.NEUTRAL, "thief", stats_for("thief"))
    cid = str(s.get_active_character_id())
    say("SETUP", "PASS" if (okn and cid) else "FAIL",
        "game %s (new_game ret %s), character %s (new_character raised_ok=%s)" % (gid, ret(rn), cid, cok))
    state["wait"] = 0.3
    yield

    # Torches: 3 in the pack, one lit in the hand (rule in the brief).
    added = 0
    for _ in range(3):
        okc, rc = call(s.add_item, cid, TORCH, 1)
        if okc and ret(rc):
            added += 1
    state["wait"] = 0.2
    yield
    n = pack_torches(ch(s, cid))
    say("HELP-DUN-03/torch-pack", "PASS" if (added == 3 and n == 3) else "FAIL",
        "AddItem %s ret true %d of 3; torches in pack %d (want 3)" % (TORCH, added, n))
    okt, rt = call(s.toggle_torch, cid)
    state["wait"] = 0.2
    yield
    say("HELP-DUN-03", "NOT RUN",
        "T lights a torch is a key press; store ToggleTorch called (ret %s), hand state not read (torch bag not Python-visible)" % ret(rt))

    # Save, change, load: the state must come back.
    ok_save, rs = call(s.autosave_now)
    ok_save = ok_save and bool(ret(rs))
    gold_saved = gold_of(s, cid)
    ok_dbg, rd = call(s.debug_save, 1)
    has_dbg = bool(s.has_debug_save(gid, 1))
    say("SAVE-02", "PASS" if (ok_dbg and has_dbg) else "FAIL",
        "debug_1 saved ret=%s file present=%s" % (ret(rd), has_dbg))
    say("SAVE-01", "PASS" if ok_save else "FAIL", "AutosaveNow ret=%s (the 20 s timer itself not timed here)" % ok_save)
    call(s.add_gold, cid, 77)
    state["wait"] = 0.2
    yield
    # Autosave load (LOOP-01 save-load): keeps the Game and the active character.
    okl, rl = call(s.load_game, gid)
    s = store()
    cid2 = str(s.get_active_character_id()) if s else ""
    say("LOOP-01-save-load", "PASS" if (okl and bool(ret(rl)) and cid2 == cid) else "FAIL",
        "LoadGame(autosave) ret=%s active id same=%s" % (ret(rl), cid2 == cid))
    state["wait"] = 0.2
    yield
    # Debug save 1 (taken before the 77 gold): the gold and the torches must come back from it.
    okd, rdl = call(s.debug_load, gid, 1)
    s = store()
    cid3 = str(s.get_active_character_id()) if s else ""
    gold_back = gold_of(s, cid3) if s else None
    torches_back = pack_torches(ch(s, cid3)) if s else None
    say("SAVE-03-reload", "PASS" if (okd and bool(ret(rdl)) and cid3 == cid and gold_back == gold_saved
                                    and torches_back == 3) else "FAIL",
        "DebugLoad(1) ret=%s active id same=%s gold saved=%s after load=%s (77 added after the save must be gone); torches after load=%s (want 3)"
        % (ret(rdl), cid3 == cid, gold_saved, gold_back, torches_back))
    state["wait"] = 0.2
    yield
    say("SAVE-05/06/07/08/09", "NOT RUN", "two-Game, shop-shared-stock, broken-autosave and pause-menu cases need the menu or a second Game folder; not done in this run")

    # Shop: buy a torch through the store; the store's bool return and the state both count.
    stock_before = s.stock_quantity_of(TORCH)
    gold_before = gold_of(s, cid3)
    torches_before = pack_torches(ch(s, cid3))
    okb, rb = call(s.shop_buy, cid3, TORCH)
    bought = okb and bool(ret(rb))
    stock_after = s.stock_quantity_of(TORCH)
    gold_after = gold_of(s, cid3)
    torches_after = pack_torches(ch(s, cid3))
    state_ok = (gold_after is not None and gold_before is not None and gold_after < gold_before
                and torches_after == torches_before + 1 and stock_after == stock_before - 1)
    say("LOOP-01-buy", "PASS" if (bought and state_ok) else "FAIL",
        "ShopBuy %s ret=%s; stock %s -> %s; gold %s -> %s; torches %s -> %s"
        % (TORCH, ret(rb), stock_before, stock_after, gold_before, gold_after, torches_before, torches_after))
    state["wait"] = 0.2
    yield

    # Doors, search and traps: the in-world steps need walking and key presses.
    not_run("DOOR-01..05/HELP-DUN-05/06", "walk to a door and press E or F: dd.key/dd.click not confirmed built; store AttemptDoor takes door ids not confirmed from data")
    not_run("SEARCH-01/HELP-DUN-07/10", "stand 4 m from search stone and secret door and press F: needs dd.key; hidden ids not confirmed")
    not_run("TRAP-01..04/HELP-DUN-08/09", "walk onto a plate: needs the plate position and a live character; TryDisarmTrap/SpringTrap store calls not driven here")
    not_run("TRAP-02", "50-trial resist test: needs the seeded roll loop; not run")
    not_run("LOOP-01", "full play-through (buy, equip, kill, loot, rest, save) not driven in this run")
    not_run("HELP-DUN-01/02/04", "needs a dungeon torch and door in view; read from pictures only, judged below if at all")
    not_run("SAVE-04/SAVE-06", "two Games and shared stock check not run here")

    # Six pictures of the world. Positions are the pawn's place; the test does not know the level layout well
    # enough to choose them, so they are taken where the pawn stands (teleport offsets from the start).
    pawn = unreal.GameplayStatics.get_player_pawn(world(), 0)
    base = pawn.get_actor_location() if pawn is not None else unreal.Vector(0, 0, 100)
    offsets = [(0, 0), (300, 0), (-300, 0), (0, 300), (0, -300), (200, 200)]
    for i, (dx, dy) in enumerate(offsets):
        p = (base.x + dx, base.y + dy, base.z)
        yield from shot("%d" % (i + 1), p)

    say("LOOP-01-town", "NOT RUN", "town trip by walking through the doorway not driven in this run")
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
        say("GUARD", "FAIL", "script passed %.0f s and was stopped" % GUARD_S)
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
    RESULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t007_play4_result.txt")
    if os.path.exists(RESULT):
        os.remove(RESULT)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level("/Game/Maps/DemoLevel")
    les.editor_request_begin_play()
    state["t0"] = time.time()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
