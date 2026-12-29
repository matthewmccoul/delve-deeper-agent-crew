import os; os.environ["DD_HOLD_SECONDS"] = "420"
# T007 mend 1, part 3 (brief T007-sw-mend-3): play it once. Two heroes, Ash (active) and Cole. Hold W 1 s and print the
# distance walked; open the pack (Tab), picture, close it (Escape), walk again; set Ash to 1 HP and let a monster kill her;
# picture of the death page; click Switch, picture; click Cole; walk 1 s as Cole, print the distance, picture of his view.
# Keys and clicks go through dd.key and dd.click; pictures through the console command "shot showui" only.
# Result: Tests/t007_mend1_result.txt. Pictures: Saved/Screenshots/T007.
import json, math, os, re, shutil, time, traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_mend1_result.txt")
PNG_SIG = b"\x89PNG\r\n\x1a\n"
SEED, NAME, GUARD_S = 7101, "Ash", 420.0
WALK_S, MIN_CM, CHASE_START_CM, CHASE_S = 1.0, 50.0, 200.0, 40.0
MAIN = {"mage": "int", "warrior": "str", "thief": "dex"}
lines = []
state = {"gen": None, "wait": 0.0, "busy": False, "done": False, "t0": 0.0, "fin": 0.0, "handle": None}


def say(msg):
    lines.append(str(msg))
    unreal.log("[T007MEND1] " + str(msg))
    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def first_line(exc):
    return (str(exc) or type(exc).__name__).splitlines()[0]


# ---------- game helpers (copied from Tests/t007_fight_fix_test.py) ----------
def fld(o, *names):
    for n in names:
        try:
            return o.get_editor_property(n)
        except Exception:
            pass
    raise AttributeError("no field " + "/".join(names))


def world():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception:
        return unreal.EditorLevelLibrary.get_game_world()


def active_id():
    # Fetch the store fresh: a store taken earlier can be torn down with the world (run 2 STEP 9 error).
    try:
        return str(store().get_active_character_id())
    except Exception as e:
        return "unknown (%s)" % e


def store():
    if world() is None:
        return None
    return next((x for x in unreal.ObjectIterator(unreal.DDGameStore) if not x.get_name().startswith("Default__")), None)


def pawn_pc():
    w = world()
    if w is None:
        return None, None
    return unreal.GameplayStatics.get_player_pawn(w, 0), unreal.GameplayStatics.get_player_controller(w, 0)


def page():
    try:
        m = next(x for x in unreal.ObjectIterator(unreal.DDMenu) if not x.get_name().startswith("Default__"))
        return ("open " if m.is_open() else "closed ") + str(m.current_page())
    except Exception as exc:
        return "menu not reachable (%s)" % type(exc).__name__


def ch(s, cid):
    return next(c for c in s.get_characters() if str(fld(c, "Id", "id")) == cid)


def is_dead(s, cid):
    return bool(fld(ch(s, cid), "bDead", "b_dead", "dead", "Dead"))


def hp_of(s, cid):
    try:
        return int(fld(ch(s, cid), "HitPoints", "hit_points", "hp"))
    except Exception:
        return None


def look(body, face, hair):
    a = unreal.DDAppearance()
    a.body, a.face, a.hair, a.clothes = body, face, hair, "clothes_1"
    a.skin_tone, a.hair_colour, a.cloth_colour = 0, 0, 0
    return a


def stats_for(cls):  # 14 in the class's own stat, 9 in the others
    st = unreal.DDStats()
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        st.set_editor_property(k, 14 if k == MAIN[cls] else 9)
    return st


def make(s, name, gender, body, face, hair, cls):
    s.new_character(name, gender, look(body, face, hair), unreal.DDAlign.NEUTRAL, cls, stats_for(cls))
    return str(s.get_active_character_id())  # NewCharacter makes the new one active


def run_console(cmd):
    unreal.log("[T007MEND1] console: " + cmd)
    unreal.SystemLibrary.execute_console_command(world(), cmd)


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


def shot_dir():
    d = os.path.join(saved_dir(), "Screenshots", "T007")
    os.makedirs(d, exist_ok=True)
    return d


def actors_matching(sub):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        try:
            if sub in a.get_class().get_name():
                out.append(a)
        except Exception:
            continue
    return out


def P(x):
    v = x.get_actor_location()
    return (v.x, v.y, v.z)


def dist(a, b):
    return math.dist(P(a), P(b))


def clip_of(m):
    try:
        return str(m.current_clip_name())
    except Exception:
        return "?"


def alive(m):
    c = clip_of(m).lower()
    return not ("dead" in c or "dying" in c)


def alive_creatures():
    return [m for m in actors_matching("SceneCreature") if alive(m)]


def mon_id(m):
    try:
        return str(m.get_monster_id())
    except Exception:
        return "?"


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


def showui(name):  # Slate pages: "shot showui", then copy the newest PNG outside T007
    t_before = time.time()
    run_console("shot showui")
    yield 1.0
    found, last, same, t0 = None, -1, 0, time.time()
    while time.time() - t0 < 6.0:
        cands = newest_pngs(t_before)
        if cands:
            size = os.path.getsize(cands[0])
            same = same + 1 if size > 0 and size == last else 0
            last = size
            if same >= 2:
                found = cands[0]
                break
        yield 0.3
    if not found:
        return say("PICTURE %s MISSING | shot showui wrote no PNG outside T007" % name)
    dst = os.path.join(shot_dir(), name)
    try:
        shutil.copy2(found, dst)
    except Exception as exc:
        return say("PICTURE %s NOT COPIED | %s | left at %s" % (name, first_line(exc), found))
    ok = open(dst, "rb").read(8) == PNG_SIG
    say("PICTURE %s %s | %s (from %s)" % (name, "saved" if ok else "BAD PNG", dst, found))


def close_pages():
    for _ in range(2):
        if not page().startswith("open"):
            return
        run_console("dd.key Escape 0.1")
        yield 0.5


def wait_pawn():
    for _ in range(60):
        p = pawn_pc()[0]
        if p is not None:
            return p
        yield 0.2
    return None


def aim_at(mon, dist_cm, side):
    """Put the pawn dist_cm (3-D) from the monster, on the side it is already on, turned to the monster."""
    pawn, pc = pawn_pc()
    mx, my, mz = P(mon)
    px, py, pz = P(pawn)
    if side is None:
        dx, dy = px - mx, py - my
        n = math.hypot(dx, dy)
        side = (dx / n, dy / n) if n > 1.0 else (-1.0, 0.0)
    horiz = math.sqrt(max(1.0, dist_cm * dist_cm - (mz - pz) ** 2))
    tx, ty = mx + side[0] * horiz, my + side[1] * horiz
    pawn.set_actor_location(unreal.Vector(tx, ty, pz), False, True)
    run_h = math.hypot(mx - tx, my - ty)
    yaw = math.degrees(math.atan2(my - ty, mx - tx))
    pitch = max(-20.0, min(20.0, math.degrees(math.atan2(mz - pz, run_h))))
    pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    return side


def walk(key, secs):
    """Hold a key for secs; return (cm the pawn moved, key result, log text of the key)."""
    pawn = yield from wait_pawn()
    if pawn is None:
        return 0.0, "no pawn", ""
    before = P(pawn)
    off = log_size()
    run_console("dd.key %s %s" % (key, secs))
    yield secs + 0.5
    txt = log_since(off)
    after = pawn_pc()[0]
    moved = math.dist(before, P(after)) if after is not None else 0.0
    if "dd.key: no play world" in txt:
        res = "blocked"
    elif "dd.key: " in txt and " held " in txt:
        res = "delivered"
    else:
        res = "unknown"
    return moved, res, txt

def grab(txt, pat):
    found = re.findall(pat, txt)
    return found[-1].strip() if found else "(no log line)"


def run():
    s = None
    for _ in range(200):
        s = store()
        if s is not None:
            break
        yield 0.1
    if s is None:
        return say("NOT RUN - store | no DDGameStore in the play world")
    s.new_game("T007 mend 1 part 3")
    s.set_seed(SEED)
    cole = make(s, "Cole", "m", "body_m", "face_1", "hair_1", "mage")
    ash = make(s, NAME, "f", "body_f", "face_2", "hair_2", "mage")  # Ash is the active adventurer
    s.heal_character(ash, 500)  # SETUP: full HP (not a test step)
    s.restore_mana(ash, 50)  # SETUP: mana (not a test step)
    yield 1.0  # let the room load
    pawn = yield from wait_pawn()
    if pawn is None:
        return say("NOT RUN - pawn | no player pawn in the play world")
    say("SETUP ash=%s (active) cole=%s; two heroes in one world" % (ash, cole))

    # STEP 1: hold W for 1 s as Ash; the distance walked is what counts
    moved, res, _ = yield from walk("W", WALK_S)
    p1 = res == "delivered" and moved > MIN_CM
    say("STEP 1 %s | walk Ash: key W %s for %.1f s; pawn moved %.0f cm (pass needs > %.0f cm)"
        % ("PASS" if p1 else "FAIL", res, WALK_S, moved, MIN_CM))

    # STEP 2: open the pack (Tab)
    off = log_size()
    run_console("dd.key Tab 0.1")
    yield 0.8
    txt = log_since(off)
    pk = page()
    p2 = pk.startswith("open")
    say("STEP 2 %s | pack: key Tab; page now: %s; log: %s" % ("PASS" if p2 else "FAIL", pk, grab(txt, r"page open:[^\r\n]*")))
    yield from showui("t007_pack.png")

    # STEP 3: close the pack (Escape)
    yield from close_pages()
    pk = page()
    alive3 = pawn_pc()[0] is not None
    # Pass only when the menu was reached and reports closed, and the play world is still there.
    p3 = pk.startswith("closed") and alive3
    say("STEP 3 %s | close: page now: %s; play world alive: %s" % ("PASS" if p3 else "FAIL", pk, alive3))

    # STEP 4: walk again, 1 s, as Ash
    moved, res, _ = yield from walk("W", WALK_S)
    p4 = res == "delivered" and moved > MIN_CM
    say("STEP 4 %s | walk Ash again: key W %s for %.1f s; pawn moved %.0f cm (pass needs > %.0f cm)"
        % ("PASS" if p4 else "FAIL", res, WALK_S, moved, MIN_CM))

    # STEP 5: Ash to 1 HP (SETUP, said here), then a monster attacks her until she dies
    pawn = yield from wait_pawn()
    mons = alive_creatures()
    if not mons or pawn is None:
        return say("NOT RUN - monster | no living SceneCreature or no pawn in the level")
    mon = min(mons, key=lambda m: dist(pawn, m))
    mid = mon_id(mon)
    hp0 = hp_of(s, ash)
    if hp0 is not None and hp0 > 1:
        s.damage_character(ash, hp0 - 1)  # SETUP: Ash set to 1 HP (not a test step)
    say("STEP 5 setup: Ash set to 1 HP (was %s) by damage_character; monster %s placed %.0f cm from her"
        % (hp0, mid, CHASE_START_CM))
    aim_at(mon, CHASE_START_CM, None)
    off5, t5 = log_size(), time.time()
    while time.time() - t5 < CHASE_S and not is_dead(s, ash):
        yield 0.2
    txt5 = log_since(off5)
    by_mon = len(re.findall(r"DDEVENT hit %s hits %s for" % (re.escape(mid), NAME), txt5)) > 0
    if not is_dead(s, ash):
        s.damage_character(ash, 999)  # SHORTCUT: the monster did not kill her in time; only to reach the death page
        say("STEP 5 no kill within %d s; SHORTCUT damage_character 999 (not a monster kill)" % CHASE_S)
    p5 = is_dead(s, ash) and by_mon
    say("STEP 5 %s | Ash dead=%s; killed by monster %s's hit in the log=%s; %s"
        % ("PASS" if p5 else "FAIL", is_dead(s, ash), mid, by_mon, grab(txt5, r"DDEVENT hit [^\r\n]*")))

    # STEP 6: the death page
    for _ in range(30):
        if page().startswith("open") and "death" in page():
            break
        yield 0.2
    dp = page()
    p6 = dp.startswith("open") and "death" in dp
    say("STEP 6 %s | death page: %s" % ("PASS" if p6 else "FAIL", dp))
    yield from showui("t007_death_page.png")

    # STEP 7: click Switch, wait half a second, picture; the list must offer Cole
    living = []
    for c in s.get_characters():
        cid = str(fld(c, "Id", "id"))
        if cid != ash and not is_dead(s, cid):
            living.append("%s=%s" % (str(fld(c, "Name", "name")), cid))
    cole_listed = any(x.endswith("=" + cole) for x in living)
    off7 = log_size()
    run_console("dd.click Switch")
    yield 0.5
    txt7 = log_since(off7)
    yield from showui("t007_switch_page.png")
    probe = grab(txt7, r"T007 death switch click:[^\r\n]*")
    p7 = cole_listed and "open=1" in probe
    say("STEP 7 %s | Switch: living heroes besides Ash: %s; Cole listed=%s; probe: %s; 'no button' in log=%s; route lines: %s"
        % ("PASS" if p7 else "FAIL", ", ".join(living) or "none", cole_listed, probe, "no button" in txt7,
           " || ".join(l.strip() for l in txt7.splitlines() if re.search(r"witch|route|no button", l))[:600]))

    # STEP 8: click Cole
    run_console("dd.click Cole")
    yield 1.5
    now = active_id()
    p8 = now == cole
    say("STEP 8 %s | click Cole: active hero now %s (Cole is %s)" % ("PASS" if p8 else "FAIL", now, cole))

    # STEP 9: walk 1 s as Cole, print the distance, picture of his view
    yield from close_pages()
    moved, res, _ = yield from walk("W", WALK_S)
    act9 = active_id()
    p9 = res == "delivered" and moved > MIN_CM and act9 == cole
    say("STEP 9 %s | walk Cole: key W %s for %.1f s; pawn moved %.0f cm (pass needs > %.0f cm); active %s"
        % ("PASS" if p9 else "FAIL", res, WALK_S, moved, MIN_CM, act9))
    yield from showui("t007_cole_view.png")
    say("T007 MEND1 PART 3 END | PASS steps: %d of 9" % sum(1 for p in (p1, p2, p3, p4, p5, p6, p7, p8, p9) if p))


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
    say("T007 mend 1 part 3 start (two heroes; walk, pack, death by monster, Switch to Cole, walk as Cole)")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level("/Game/Maps/DemoLevel")
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
