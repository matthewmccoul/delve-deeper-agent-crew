import os; os.environ["DD_HOLD_SECONDS"] = "420"
# T007 fight fix test, second pass (brief T007-sw-fight-fix-2). Ash, with the knife equipped last, in a room with torches
# on the walls: 150 cm from a living monster and turned to it, re-aimed before each swing if it moved; swing until it dies
# (REACH). Then a second monster chases Ash, who is left at 1 HP, so its next strike kills her; watch 5 s for strikes after
# the death. The death page's Switch list must show a button for each living hero (SWITCH); click Cole, then one step as
# Cole (STEP). Walls are full height. Pictures go to Saved/Screenshots/T007. Result: Tests/t007_fight_fix_result.txt.
import json, math, os, re, shutil, time, traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
RESULT = os.path.join(HERE, "t007_fight_fix_result.txt")
MONSTERS = os.path.join(PROJECT, "Plugins", "DelveDeeperContent", "Content", "Data", "monsters.json")
PNG_SIG = b"\x89PNG\r\n\x1a\n"
SEED, NAME, FIGHT_S, CHASE_S, GUARD_S = 7007, "Ash", 150.0, 30.0, 330.0
REACH_CM, CHASE_START_CM, RANGE_CM = 150.0, 200.0, 1000.0
MAIN = {"mage": "int", "warrior": "str", "thief": "dex"}
lines = []
state = {"gen": None, "wait": 0.0, "busy": False, "done": False, "t0": 0.0, "fin": 0.0, "handle": None}


def say(msg):
    lines.append(str(msg))
    unreal.log("[T007FIGHT] " + str(msg))
    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def first_line(exc):
    return (str(exc) or type(exc).__name__).splitlines()[0]


# ---------- game helpers ----------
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


def pawn_pc():
    w = world()
    if w is None:  # no play world (between levels or after a restart): nothing to ask, so no call that warns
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


def inpack(s, cid, item):
    for i, x in enumerate(fld(ch(s, cid), "Pack", "pack")):
        if str(fld(x, "Id", "id")) == item:
            return i
    return -1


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
    unreal.log("[T007FIGHT] console: " + cmd)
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


def actors_matching(sub):  # actors whose class name contains sub (C++ names carry an A or D prefix)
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


def monster_hp(mid):  # the authored value, read from monsters.json
    try:
        with open(MONSTERS, encoding="utf-8") as fh:
            data = json.load(fh)
        rows = data if isinstance(data, list) else next((v for v in data.values() if isinstance(v, list)), [])
        row = next(r for r in rows if str(r.get("id")) == mid)
        return row.get("hp", row.get("hit_points", json.dumps(row)[:160]))
    except Exception as exc:
        return "? (%s)" % first_line(exc)


def count(txt, pat):
    return len(re.findall(pat, txt))


# ---------- pictures and keys ----------
def take(name):  # the game's own view
    path = os.path.join(shot_dir(), name)
    if os.path.isfile(path):
        os.remove(path)
    yield 0.4
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, path)
    last, same, t0 = -1, 0, time.time()
    while time.time() - t0 < 2.0:
        yield 0.2
        if os.path.isfile(path):
            size = os.path.getsize(path)
            same = same + 1 if size > 0 and size == last else 0
            last = size
            if same >= 2:
                break
    ok = os.path.isfile(path) and open(path, "rb").read(8) == PNG_SIG
    say("PICTURE %s %s | %s" % (name, "saved" if ok else "MISSING", path))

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


def showui(name):  # Slate pages: shot showui, then copy the newest PNG outside T007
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


def press(name, secs, mid=None, mid_wait=0.1, tail=0.6):  # dd.key held secs; a picture (mid) during it
    off = log_size()
    run_console("dd.key %s %s" % (name, secs))
    if mid is not None:
        yield mid_wait
        yield from mid
    yield tail
    txt = log_since(off)
    if "dd.key: no play world" in txt:
        return "blocked"
    if "dd.key: " in txt and " held " in txt:
        return "delivered"
    return "unknown"


def aim_at(mon, dist_cm, side):
    """Put the pawn dist_cm (3-D) from the monster's position, on the side it is already on, turned to the monster.
    Returns the side so the next call keeps the same side."""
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


def wait_pawn():
    for _ in range(60):
        p = pawn_pc()[0]
        if p is not None:
            return p
        yield 0.2
    return None


def run():
    s = None
    for _ in range(200):
        s = store()
        if s is not None:
            break
        yield 0.1
    if s is None:
        return say("NOT RUN - store | no DDGameStore in the play world")
    s.new_game("T007 fight fix second pass")
    s.set_seed(SEED)
    cole = make(s, "Cole", "m", "body_m", "face_1", "hair_1", "mage")
    ash = make(s, NAME, "f", "body_f", "face_2", "hair_2", "mage")  # Ash is the active adventurer
    s.heal_character(ash, 500)  # SETUP: full HP before the fight (not a test step)
    s.restore_mana(ash, 50)  # SETUP: mana (not a test step)
    s.add_item(ash, "wpn_knife", 1)
    s.equip_item(ash, inpack(s, ash, "wpn_knife"))  # SETUP: the knife is equipped LAST, so it is in the hand
    yield 1.0  # let the room load and the creatures settle
    pawn = pawn_pc()[0]
    if pawn is None:
        return say("NOT RUN - pawn | no player pawn in the play world")
    torches = actors_matching("TorchHolder")
    mons = alive_creatures()
    if not mons:
        return say("NOT RUN - monster | no living SceneCreature in the DemoLevel")

    def torch_near(m):
        return sum(1 for t in torches if dist(t, m) <= RANGE_CM)

    mon = max(mons, key=lambda m: (torch_near(m), -dist(pawn, m)))
    mid = mon_id(mon)
    say("SETUP ash=%s cole=%s; knife equipped last; monster %s at %s; torch holders within %.0f cm of it: %d (of %d in the level); "
        "monsters.json hp for %s: %s" % (ash, cole, mid, tuple(round(v) for v in P(mon)), RANGE_CM, torch_near(mon),
                                         len(torches), mid, monster_hp(mid)))

    # REACH: 150 cm from the monster, turned to it; re-aim when it has moved; swing until it dies
    side = aim_at(mon, REACH_CM, None)
    yield 0.3
    yield from take("t007_room.png")
    off0 = log_size()
    swings, reaims, heals, last_pos = 0, 0, 0, P(mon)
    t_end = time.time() + FIGHT_S
    while time.time() < t_end and alive(mon) and not is_dead(s, ash):
        hp_now = hp_of(s, ash)
        if hp_now is not None and hp_now < 9 and alive(mon):
            s.heal_character(ash, 500)  # SETUP, counted: Ash is topped up to full (capped by the game) between swings so the fight can end; not a rule
            heals += 1
            yield 0.3
        pawn = pawn_pc()[0]
        if math.dist(P(mon), last_pos) > 3.0 or abs(dist(pawn, mon) - REACH_CM) > 8.0:
            side = aim_at(mon, REACH_CM, side)
            reaims += 1
            last_pos = P(mon)
        mid_pic = take("t007_swing_mid.png") if swings == 0 else None
        res = yield from press("LeftMouseButton", 0.1, mid=mid_pic, mid_wait=0.1, tail=0.9)
        if res != "delivered":
            say("REACH stopped: the swing click was %s" % res)
            break
        swings += 1
    yield 1.0
    txt = log_since(off0)
    hit_list = re.findall(r"DDEVENT hit %s hits %s for (\d+)" % (NAME, re.escape(mid)), txt)
    misses = count(txt, r"DDEVENT miss %s swings at %s\b" % (NAME, re.escape(mid)))
    drops = [d.strip() for d in re.findall(r"DDEVENT drop[^\r\n]*", txt)]
    dmg = sum(int(x) for x in hit_list)
    died = (not alive(mon)) or count(txt, r"creature %s dies to" % re.escape(mid)) > 0
    p1 = len(hit_list) > 0 and died and not is_dead(s, ash)
    say("REACH swings=%d hits=%d misses=%d damage=%d died=%s re-aims=%d SETUP heals=%d monster=%s hp (monsters.json)=%s"
        % (swings, len(hit_list), misses, dmg, died, reaims, heals, mid, monster_hp(mid)))
    say("DROPS %s" % ("; ".join(drops) if drops else "none logged"))
    say("POINT 1 %s | knife held, monster 150 cm from the eye, %d swing(s) hit and %d missed; died=%s"
        % ("PASS" if p1 else "FAIL", len(hit_list), misses, died))

    # CHASE: a second monster chases Ash, who is left at 1 HP; its next hit kills her; watch 5 s for strikes after death
    yield from close_pages()
    pawn = yield from wait_pawn()
    others = [m for m in alive_creatures() if m != mon]
    if not others or pawn is None:
        return say("NOT RUN - chase | no second living monster or no pawn in the level")
    m2 = min(others, key=lambda m: dist(pawn, m))
    mid2 = mon_id(m2)
    if not is_dead(s, ash):
        hp0 = hp_of(s, ash)
        if hp0 is not None and hp0 > 1:
            s.damage_character(ash, hp0 - 1)  # SETUP: left at 1 HP so the next hit kills her (not a test step)
        setup = "Ash left at 1 HP (was %s)" % hp0
        aim_at(m2, CHASE_START_CM, None)
        yield 0.3
        yield from take("t007_chase.png")
        chase_log, t_chase = log_size(), time.time()
        min_d, clips = 1e9, set()
        while time.time() - t_chase < CHASE_S:
            yield 0.2
            pw = pawn_pc()[0]
            if pw is not None:
                min_d = min(min_d, dist(pw, m2))
            clips.add(clip_of(m2))
            if is_dead(s, ash):
                break
        chase_txt = log_since(chase_log)
        by_monster = is_dead(s, ash) and count(chase_txt, r"DDEVENT hit %s hits %s for" % (re.escape(mid2), NAME)) > 0
        if not is_dead(s, ash):
            s.damage_character(ash, 999)  # SHORTCUT: the chase did not kill Ash in time; only to reach the death page
            say("CHASE no kill within %d s; SHORTCUT damage_character 999 so the death page can be tested (not a chase result)"
                % CHASE_S)
        yield 0.5
        off_death = log_size()
        yield 5.0
        after = log_since(off_death)
        strikes_after = count(after, r"creature \S+ strikes ")
        hits_after = count(after, r"DDEVENT hit \S+ hits %s " % NAME)
        dead_now = is_dead(s, ash)
        p3a = by_monster and dead_now and strikes_after == 0 and hits_after == 0
        say("CHASE %s; monster %s; from %d cm, closest %.0f cm; clips seen %s; died by its hit=%s; in the 5 s after death: "
            "strikes=%d, hits on Ash=%d; Ash dead=%s" % (setup, mid2, CHASE_START_CM, min_d, sorted(clips), by_monster,
                                                        strikes_after, hits_after, dead_now))
        say("POINT 3a %s | no strike after Ash's death in 5 s" % ("PASS" if p3a else "FAIL"))
    else:
        say("CHASE NOT RUN: Ash died in the reach fight, before the chase; no chase result this run")
        say("POINT 3a NOT RUN | Ash was dead before the chase")

    # SWITCH: the death page lists every living hero; click Cole
    for _ in range(30):
        if page().startswith("open") and "death" in page():
            break
        yield 0.2
    say("DEATH PAGE state: %s" % page())
    yield from showui("t007_death_page.png")
    living = []
    for c in s.get_characters():
        cid = str(fld(c, "Id", "id"))
        if cid != ash and not is_dead(s, cid):
            living.append("%s=%s" % (str(fld(c, "Name", "name")), cid))
    cole_listed = any(x.endswith("=" + cole) for x in living)
    say("SWITCH living heroes besides Ash: %s" % (", ".join(living) if living else "none"))
    off_sw = log_size()
    run_console("dd.click Switch")
    yield 1.2
    yield from showui("t007_switch_page.png")
    run_console("dd.click Cole")
    yield 1.5
    no_btn = "no button" in log_since(off_sw)
    now = str(s.get_active_character_id())
    p2 = cole_listed and now == cole and not no_btn
    say("POINT 2 %s | Cole listed=%s; active after the click=%s (Cole is %s); 'no button' in log=%s"
        % ("PASS" if p2 else "FAIL", cole_listed, now, cole, no_btn))

    # STEP: one step as Cole
    yield from close_pages()
    pawn = yield from wait_pawn()
    if pawn is None:
        say("STEP NOT RUN: no pawn after the Switch")
        say("POINT 4 NOT RUN | no pawn after the Switch")
        return
    before = P(pawn)
    res = yield from press("W", 0.6, mid=take("t007_step.png"), mid_wait=0.1, tail=0.8)
    pawn_after = pawn_pc()[0]
    moved = math.dist(before, P(pawn_after)) if pawn_after is not None else 0.0
    p4 = res == "delivered" and moved > 20.0 and str(s.get_active_character_id()) == cole
    say("STEP key W %s; pawn moved %.0f cm; active=%s" % (res, moved, str(s.get_active_character_id())))
    say("POINT 4 %s | one step as Cole" % ("PASS" if p4 else "FAIL"))


def finish():
    if state["done"]:
        return
    state["done"], state["fin"] = True, time.time()
    say("T007 FIGHT FIX SECOND PASS END")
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
    say("T007 fight fix second pass start (DemoLevel: reach, chase, death page, Switch to Cole, one step)")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level("/Game/Maps/DemoLevel")
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
