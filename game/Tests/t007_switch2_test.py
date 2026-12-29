import os; os.environ["DD_HOLD_SECONDS"] = "1200"
# T007 switch 2 (brief T007-qa-switch-script). Written by development-qa-tester. NOT RUN: the editor is busy with the SW build.
# Play A (mouse): two living heroes, Ash (active, full HP) and Cole. Ash is placed on a floor spot 250 cm in front of a creature
#   that has a free line to it (logged line trace). No damage from the test. The creature must kill her within 120 s.
#   Death page: picture; dd.click Switch; list open or not (log); picture; dd.click Cole; active hero; W 1 s; distance; picture.
# Play B (keyboard): a fresh play, the same fight. Then Switch has the focus and dd.key Enter 0.1; the rest as in play A.
#   The brief does not say how Cole is picked by keyboard, so dd.click Cole finishes that switch and is marked SETUP.
# Step 4: a hero named Bartholomew Copperkettle (HUD picture); the hall with its desk (picture).
# Every step prints PASS, FAIL or SETUP into Tests/t007_switch2_result.txt. Pictures: Saved/Screenshots/T007.
# Keys and clicks go through dd.key and dd.click; pictures through the console command "shot showui" only.
import math, os, re, shutil, time, traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_switch2_result.txt")
PNG_SIG = b"\x89PNG\r\n\x1a\n"
SEED, NAME, NAME_4 = 7102, "Ash", "Bartholomew Copperkettle"
FIGHT_S, HP_EVERY_S, SPOT_CM = 120.0, 5.0, 250.0
WALK_S, MIN_CM, GUARD_S = 1.0, 50.0, 1500.0
MAIN = {"mage": "int", "warrior": "str", "thief": "dex"}
lines = []
state = {"gen": None, "wait": 0.0, "busy": False, "done": False, "t0": 0.0, "fin": 0.0, "handle": None}


def say(msg):
    lines.append(str(msg))
    unreal.log("[T007SW2] " + str(msg))
    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def step(verdict, label, text):
    say("%s %s | %s" % (verdict, label, text))


def ok_if(cond):
    return "PASS" if cond else "FAIL"


def first_line(exc):
    return (str(exc) or type(exc).__name__).splitlines()[0]


# ---------- game helpers (copied from Tests/t007_mend1_test.py) ----------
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


def store():
    if world() is None:
        return None
    return next((x for x in unreal.ObjectIterator(unreal.DDGameStore) if not x.get_name().startswith("Default__")), None)


def active_id():
    # Fetch the store fresh: a store taken earlier can be torn down with the world.
    try:
        return str(store().get_active_character_id())
    except Exception as e:
        return "unknown (%s)" % e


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


def dead(cid):
    try:
        return is_dead(store(), cid)
    except Exception:
        return False


def hp(cid):
    return hp_of(store(), cid)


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
    unreal.log("[T007SW2] console: " + cmd)
    unreal.SystemLibrary.execute_console_command(world(), cmd)


def saved_dir():
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception:
        pass
    return os.path.normpath(base)


def editor_logs():
    # T007 switch-3: a second editor instance writes DelveDeeperTest_2.log (and so on), not DelveDeeperTest.log,
    # so every DelveDeeperTest*.log in the Logs folder is read.
    folder = os.path.join(saved_dir(), "Logs")
    try:
        names = sorted(n for n in os.listdir(folder) if n.startswith("DelveDeeperTest") and n.endswith(".log"))
    except Exception:
        names = []
    return [os.path.join(folder, n) for n in names]


def log_size():
    # Returns a snapshot {file: size}; log_since reads each file from its own snapshot size.
    sizes = {}
    for path in editor_logs():
        try:
            sizes[path] = os.path.getsize(path)
        except Exception:
            sizes[path] = 0
    return sizes


def log_since(off):
    if not isinstance(off, dict):
        off = {}
    parts = []
    for path in editor_logs():
        try:
            start = off.get(path, 0)
            if os.path.getsize(path) < start:
                start = 0  # the editor started a new file: read it from the top
            with open(path, "rb") as fh:
                fh.seek(start)
                parts.append(fh.read().decode("utf-8", "replace"))
        except Exception:
            pass
    return "".join(parts)


def grab(txt, pat):
    found = re.findall(pat, txt)
    return found[-1].strip() if found else "(no log line)"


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


def desks():
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        try:
            if "desk" in (a.get_name() + " " + a.get_class().get_name()).lower():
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


def trace(world_ctx, start, end, ignore):
    try:
        return unreal.SystemLibrary.line_trace_single(
            world_context_object=world_ctx,
            start=unreal.Vector(start[0], start[1], start[2]),
            end=unreal.Vector(end[0], end[1], end[2]),
            trace_channel=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
            trace_complex=False,
            actors_to_ignore=ignore,
            draw_debug_type=unreal.DrawDebugTrace.NONE,
            ignore_self=True)
    except Exception as ex:
        raise RuntimeError("line_trace_single raised: %s" % first_line(ex))


def hit_of(res):
    if isinstance(res, tuple):
        return bool(res[0]), (res[1] if len(res) > 1 else None)
    return bool(res), None


def hit_actor_name(hit):
    try:
        a = hit.get_actor()
        return a.get_name() if a is not None else "none"
    except Exception:
        try:
            a = hit.get_editor_property("actor")
            return a.get_name() if a is not None else "none"
        except Exception:
            return "unreadable"


def showui(name):  # "shot showui", then copy the newest PNG outside T007; returns (ok, text)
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
        return False, "no PNG from shot showui"
    dst = os.path.join(shot_dir(), name)
    try:
        shutil.copy2(found, dst)
    except Exception as exc:
        return False, "not copied (%s); left at %s" % (first_line(exc), found)
    with open(dst, "rb") as fh:
        ok = fh.read(8) == PNG_SIG
    return ok, dst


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


def place(pawn, pc, tx, ty, tz, tgt):
    """Put the pawn at (tx, ty, tz) and turn it to face tgt."""
    pawn.set_actor_location(unreal.Vector(tx, ty, tz), False, True)
    mx, my, mz = P(tgt)
    run_h = math.hypot(mx - tx, my - ty)
    yaw = math.degrees(math.atan2(my - ty, mx - tx))
    pitch = max(-20.0, min(20.0, math.degrees(math.atan2(mz - tz, max(run_h, 1.0)))))
    pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


def place_facing(pawn, pc, tgt, dist_cm):
    """Put the pawn dist_cm from tgt, on the side it already is on, turned to tgt."""
    mx, my, mz = P(tgt)
    px, py, pz = P(pawn)
    dx, dy = px - mx, py - my
    n = math.hypot(dx, dy)
    sx, sy = (dx / n, dy / n) if n > 1.0 else (-1.0, 0.0)
    place(pawn, pc, mx + sx * dist_cm, my + sy * dist_cm, pz, tgt)


def find_spot(pawn):
    """A living creature with a free SPOT_CM line to a floor spot in front of it. Returns its data or None."""
    w = world()
    pz = P(pawn)[2]
    for mon in sorted(alive_creatures(), key=lambda m: dist(pawn, m)):
        mx, my, mz = P(mon)
        for k in range(16):
            ang = 2.0 * math.pi * k / 16.0
            tx, ty = mx + SPOT_CM * math.cos(ang), my + SPOT_CM * math.sin(ang)
            # floor: a line straight down at the spot must find ground
            fok, fhit = hit_of(trace(w, (tx, ty, pz + 300.0), (tx, ty, pz - 800.0), [pawn, mon]))
            if not fok:
                continue
            try:
                floor_z = fld(fhit, "location", "impact_point").z
            except Exception:
                floor_z = None
            # free line: from the creature's eye (origin + 60 cm) to the spot, nothing in between
            lok, lhit = hit_of(trace(w, (mx, my, mz + 60.0), (tx, ty, pz), [mon, pawn]))
            if lok:
                continue
            return mon, tx, ty, pz, math.degrees(ang), floor_z, (mx, my, mz)
    return None


def fight(tag, s_ash, pawn, pc):
    """Step 1: no damage from the test; wait up to FIGHT_S s for the creature to kill Ash."""
    found = find_spot(pawn)
    if found is None:
        step("FAIL", "STEP 1 " + tag, "no living creature has a free %.0f cm line to a floor spot in front of it" % SPOT_CM)
        store().damage_character(s_ash, 999)
        say("SETUP | %s: SHORTCUT damage_character 999 so the run can go on (not a creature kill)" % tag)
        return
    mon, tx, ty, tz, ang, floor_z, (mx, my, mz) = found
    mid = mon_id(mon)
    place(pawn, pc, tx, ty, tz, mon)
    say("SETUP | %s: creature %s at (%.0f, %.0f, %.0f) has a free %.0f cm line (trace from its eye at (%.0f, %.0f, %.0f) to the spot: no blocker) "
        "to floor spot (%.0f, %.0f, %.0f), %.0f degrees from it; floor z %s; Ash placed there facing it; no damage from the test"
        % (tag, mid, mx, my, mz, SPOT_CM, mx, my, mz + 60.0, tx, ty, tz, ang, floor_z))
    off, t0, next_hp = log_size(), time.time(), 0.0
    while time.time() - t0 < FIGHT_S and not dead(s_ash):
        if time.time() - t0 >= next_hp:
            say("INFO | %s: Ash HP %s at %.0f s" % (tag, hp(s_ash), time.time() - t0))
            next_hp += HP_EVERY_S
        yield 0.2
    txt = log_since(off)
    killed = dead(s_ash)
    by_mon = len(re.findall(r"DDEVENT hit %s hits %s for" % (re.escape(mid), NAME), txt)) > 0
    say("INFO | %s: Ash HP %s at the end (%.0f s); dead=%s" % (tag, hp(s_ash), time.time() - t0, killed))
    logged = [l.strip() for l in txt.splitlines() if re.search(r"T007 sight|DDEVENT", l)]
    say("INFO | %s: %d log lines hold 'T007 sight' or 'DDEVENT'; first 20, then last 10 if more than 30:" % (tag, len(logged)))
    show = logged if len(logged) <= 30 else logged[:20] + ["..."] + logged[-10:]
    for l in show:
        say("INFO |   " + l[:300])
    if killed and by_mon:
        step("PASS", "STEP 1 " + tag, "creature %s killed Ash within %.0f s (DDEVENT hit in the log)" % (mid, FIGHT_S))
    elif not killed:
        step("FAIL", "STEP 1 " + tag, "Ash still alive after %.0f s; creature %s did not kill her" % (FIGHT_S, mid))
        store().damage_character(s_ash, 999)
        say("SETUP | %s: SHORTCUT damage_character 999 so the run can go on (not a creature kill)" % tag)
    else:
        step("FAIL", "STEP 1 " + tag, "Ash dead but no 'DDEVENT hit %s hits Ash' line in the log" % mid)


def switch_steps(label, keyboard, ash, cole, off_play):
    dp = page()
    ok, pic = yield from showui("t007_%s_death_page.png" % ("kb" if keyboard else "mouse"))
    step(ok_if(dp.startswith("open") and "death" in dp and ok), label + " death page",
         "page: %s; picture: %s" % (dp, pic))

    if keyboard:
        focus = grab(log_since(off_play), r"T007 death switch focus:[^\r\n]*")
        given = "focus given" in focus
        say("INFO | %s: focus log: %s" % (label, focus))
        off = log_size()
        run_console("dd.key Enter 0.1")
        yield 0.5
        txt = log_since(off)
        probe = grab(txt, r"T007 death switch click:[^\r\n]*")
        opened = "open=1" in probe
        pok, pic = yield from showui("t007_kb_switch_page.png")
        step(ok_if(given and opened and pok), label + " Switch by keyboard",
             "Switch has focus (%s); dd.key Enter 0.1; list open=%s (probe: %s); picture: %s"
             % ("given" if given else "not given", opened, probe, pic))
        if opened:
            run_console("dd.click Cole")
            yield 1.5
            say("SETUP | %s: the brief gives no keyboard way to pick Cole; dd.click Cole finishes the switch and is not counted" % label)
        say("INFO | %s: active hero now %s (Cole is %s)" % (label, active_id(), cole))
    else:
        off = log_size()
        run_console("dd.click Switch")
        yield 0.5
        txt = log_since(off)
        probe = grab(txt, r"T007 death switch click:[^\r\n]*")
        opened = "open=1" in probe
        s = store()
        others = []
        for c in s.get_characters():
            cid = str(fld(c, "Id", "id"))
            if cid != ash and not dead(cid):
                others.append("%s=%s" % (str(fld(c, "Name", "name")), cid))
        cole_listed = any(x.endswith("=" + cole) for x in others)
        pok, pic = yield from showui("t007_mouse_switch_page.png")
        step(ok_if(opened and cole_listed and pok), label + " Switch (mouse)",
             "dd.click Switch; list open=%s (probe: %s); living heroes besides Ash: %s; Cole listed=%s; 'no button' in log=%s; picture: %s"
             % (opened, probe, ", ".join(others) or "none", cole_listed, "no button" in txt, pic))
        run_console("dd.click Cole")
        yield 3.0  # waits three seconds after the click on Cole before W (T007 switch-4)
        now = active_id()
        step(ok_if(now == cole), label + " click Cole", "active hero now %s (Cole is %s)" % (now, cole))

    yield from close_pages()
    moved, res, _ = yield from walk("W", WALK_S)
    act = active_id()
    cok, pic = yield from showui("t007_%s_cole_view.png" % ("kb" if keyboard else "mouse"))
    step(ok_if(res == "delivered" and moved > MIN_CM and act == cole and cok), label + " walk as Cole",
         "key W %s for %.1f s; distance walked %.0f cm (pass needs > %.0f cm); active %s; picture: %s"
         % (res, WALK_S, moved, MIN_CM, act, pic))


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


def play(tag, keyboard):
    off_play = log_size()
    s = None
    for _ in range(200):
        s = store()
        if s is not None:
            break
        yield 0.1
    if s is None:
        return step("FAIL", "SETUP " + tag, "no DDGameStore in the play world")
    s.new_game("T007 switch 2 " + tag)
    s.set_seed(SEED)
    # SETUP: wait until store() answers after the new game (not a test step)
    s = None
    for _ in range(200):
        s = store()
        if s is not None:
            break
        yield 0.1
    if s is None:
        return step("FAIL", "SETUP " + tag, "store() did not answer after new_game")
    cole = make(s, "Cole", "m", "body_m", "face_1", "hair_1", "mage")
    ash = make(s, NAME, "f", "body_f", "face_2", "hair_2", "mage")  # Ash is the active adventurer
    s = store()
    s.heal_character(ash, 500)  # SETUP: full HP (not a test step)
    s.restore_mana(ash, 50)  # SETUP: mana (not a test step)
    yield 1.0
    pawn = yield from wait_pawn()
    if pawn is None:
        return step("FAIL", "SETUP " + tag, "no player pawn in the play world")
    pc = pawn_pc()[1]
    say("SETUP | %s (%s): new game; Ash active with HP %s; Cole living (HP %s); the room loaded"
        % (tag, "keyboard" if keyboard else "mouse", hp(ash), hp(cole)))

    yield from fight(tag, ash, pawn, pc)  # STEP 1

    for _ in range(30):
        if page().startswith("open") and "death" in page():
            break
        yield 0.2
    label = ("STEP 3 " + tag) if keyboard else ("STEP 2 " + tag)
    yield from switch_steps(label, keyboard, ash, cole, off_play)

    if keyboard:  # STEP 4
        yield from close_pages()
        s = store()
        bart = make(s, NAME_4, "m", "body_m", "face_3", "hair_3", "warrior")
        yield 1.0
        s = store()
        try:
            name = str(fld(ch(s, bart), "Name", "name"))
        except Exception as exc:
            name = "unreadable (%s)" % first_line(exc)
        hok, pic = yield from showui("t007_hud_bartholomew.png")
        step(ok_if(active_id() == bart and name == NAME_4 and hok), "STEP 4 HUD",
             "active hero %s (id %s); stored name '%s' (want '%s'); HUD picture: %s"
             % ("is Bartholomew" if active_id() == bart else "is not him", bart, name, NAME_4, pic))
        pawn = yield from wait_pawn()
        dl = desks()
        if dl and pawn is not None:
            place_facing(pawn, pawn_pc()[1], dl[0], SPOT_CM)
            yield 1.0
            say("SETUP | hall: %d actor(s) with 'desk' in the name or class; first is %s; pawn placed %.0f cm in front of it"
                % (len(dl), dl[0].get_name(), SPOT_CM))
        else:
            say("INFO | hall: no actor with 'desk' in its name or class in this level; the hall may be another map")
        dok, pic = yield from showui("t007_hall_desk.png")
        step(ok_if(bool(dl) and dok), "STEP 4 hall", "the hall with its desk: %d desk actor(s) in this level; picture: %s" % (len(dl), pic))
        yield from close_pages()


def restart():
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.editor_request_end_play()
    for _ in range(100):
        if world() is None:
            break
        yield 0.1
    yield 1.0
    ls.editor_request_begin_play()
    for _ in range(100):
        if world() is not None and store() is not None:
            break
        yield 0.2
    yield 1.0
    say("SETUP | fresh play: play ended, play begun again (play B)")


def run():
    yield from play("A", False)
    yield from restart()
    yield from play("B", True)
    passes = sum(1 for l in lines if l.startswith("PASS "))
    fails = sum(1 for l in lines if l.startswith("FAIL "))
    say("T007 SWITCH 2 END | PASS lines %d; FAIL lines %d" % (passes, fails))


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
    say("T007 switch 2 start (play A mouse, play B keyboard, step 4 HUD and hall)")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level("/Game/Maps/DemoLevel")
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
