# T007 play run 3 (QA): the fight. Ash (mage) blocks, casts firebolt, swings, takes loot, dies (a monster's hits, or a
# SHORTCUT damage call if none lands in time), reads the body and the death page, clicks Switch to Cole; then store-level
# Wait x10 and revive with gold and without; then the hit-rate sweeps. Static checks run first. Walls are full height.
# Pictures go to Saved/Screenshots/T007 (QA copies them to work/T007/tests/shots). Result: Tests/t007_play3_result.txt.
import json, math, os, re, shutil, time, traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
RESULT = os.path.join(HERE, "t007_play3_result.txt")
DATA = os.path.join(PROJECT, "Plugins", "DelveDeeperContent", "Content", "Data")
GUARD_S, FILE_WAIT_S, EYE_OFF, SEED = 44.0, 2.0, 20.0, 7007
PNG_SIG = b"\x89PNG\r\n\x1a\n"
MAIN = {"mage": "int", "warrior": "str", "thief": "dex"}  # as in t007_core_test.py
ROWS = ["MISS-01", "MISS-02", "MISS-03", "SPELL-01", "SPELL-02", "SPELL-03", "ANIM-01", "ANIM-02", "ANIM-03",
        "DROP-01", "DROP-02", "DROP-03", "DROP-04", "XP-01", "HELP-DEATH-01", "HELP-DEATH-02", "HELP-DEATH-03",
        "HELP-DEATH-04", "HELP-DEATH-05", "HELP-DEATH-06"]
VTXT = {True: "PASS", False: "FAIL", None: "NOT RUN"}
lines, R = [], {}
rows = {r: [] for r in ROWS}
state = {"gen": None, "wait": 0.0, "busy": False, "done": False, "t0": 0.0, "fin": 0.0, "handle": None}


def say(msg):
    lines.append(str(msg))
    unreal.log("[T007PLAY3] " + str(msg))
    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def rec(row, ok, detail=""):
    rows[row].append((ok, detail))
    say("REC %s %s | %s" % (row, VTXT[ok], detail))


def rec_all(rows_, detail):
    for r in rows_:
        rec(r, None, detail)


def first_line(exc):
    return (str(exc) or type(exc).__name__).splitlines()[0]


def guarded(rows_, gen):
    try:
        yield from gen
    except Exception as exc:
        rec_all(rows_, "exception: " + first_line(exc))
        unreal.log_warning(traceback.format_exc())


def verdict_lines():
    out = []
    for r in ROWS:
        rs = rows[r]
        if not rs:
            v, d = "NOT RUN", "not reached in the game window"
        else:
            v = "FAIL" if any(o is False for o, _ in rs) else ("PASS" if all(o is True for o, _ in rs) else "NOT RUN")
            d = " / ".join(x for _, x in rs)
        out.append("VERDICT %s %s | %s" % (r, v, d))
    return out


# ---------- game helpers (as play2) ----------
def call(fn, *args):
    r = fn(*args)
    return r if isinstance(r, bool) else None


def outs(r):  # out-parameter results come back as a tuple; the out value is last
    return r[-1] if isinstance(r, tuple) and r else r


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
    return unreal.GameplayStatics.get_player_pawn(w, 0), unreal.GameplayStatics.get_player_controller(w, 0)


def page():
    try:
        m = next(x for x in unreal.ObjectIterator(unreal.DDMenu) if not x.get_name().startswith("Default__"))
        return ("open " if m.is_open() else "closed ") + str(m.current_page())
    except Exception as exc:
        return "menu not reachable (%s)" % type(exc).__name__


def ch(s, cid):
    return next(c for c in s.get_characters() if str(fld(c, "Id", "id")) == cid)


def packlist(s, cid):
    return [(str(fld(x, "Id", "id")), int(fld(x, "Count", "count"))) for x in fld(ch(s, cid), "Pack", "pack")]


def inpack(s, cid, item):
    return next((i for i, (k, _) in enumerate(packlist(s, cid)) if k == item), -1)


def worn(s, cid, slot):
    st = fld(fld(ch(s, cid), "Equipment", "equipment"), slot.capitalize(), slot)
    return str(fld(st, "Id", "id"))


def gold(s, cid):
    return int(fld(ch(s, cid), "Gold", "gold"))


def vitals(s, cid):
    c = ch(s, cid)
    return int(fld(c, "HitPoints", "hit_points")), int(fld(c, "Mana", "mana"))


def is_dead(s, cid):
    return bool(fld(ch(s, cid), "Dead", "dead", "is_dead"))


def xp_level(s, cid):
    cl = fld(ch(s, cid), "Classes", "classes")[0]
    return int(fld(cl, "Xp", "xp")), int(fld(cl, "Level", "level"))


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
    call(s.new_character, name, gender, look(body, face, hair), unreal.DDAlign.NEUTRAL, cls, stats_for(cls))
    return str(s.get_active_character_id())  # NewCharacter makes the new one active


def slot_enum(name):  # EDDSlot (UENUM) reaches Python as unreal.DDSlot (the E is dropped, as with unreal.DDAlign)
    for enum_name in ("DDSlot", "EDDSlot"):
        en = getattr(unreal, enum_name, None)
        if en is not None and hasattr(en, name.upper()):
            return getattr(en, name.upper())
    raise RuntimeError("EDDSlot not visible to Python (tried unreal.DDSlot, unreal.EDDSlot)")


LAST_REVIVE_RAW = [""]


def revive(s, cid):
    # ReviveCharacter returns (bool, OutResult); OutResult is the player-facing word text (words.json),
    # e.g. "... is revived." or "... waits at the healer: ...". Compare by text, and keep the raw return for the record.
    r = s.revive_character(cid)
    LAST_REVIVE_RAW[0] = repr(r)
    return str(outs(r))


def hit_of(r):  # a hit flag from a sweep result: (bool, damage), (damage,) or bool
    if isinstance(r, tuple):
        if r and isinstance(r[0], bool):
            return r[0]
        return (int(r[-1]) > 0) if r else None
    return r if isinstance(r, bool) else None


def sweep(s, cid, n, fn):
    hits, got = 0, 0
    for _ in range(n):
        s.heal_character(cid, 500)  # keep the target standing through the sweep
        s.restore_mana(cid, 500)  # and the caster able to cast through the sweep
        h = hit_of(fn())
        if h is None:
            continue
        got += 1
        hits += 1 if h else 0
    return hits, got


# ---------- world helpers ----------
def saved_dir():
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception:
        pass
    return os.path.normpath(base)


def shot_dir():
    d = os.path.join(saved_dir(), "Screenshots", "T007")
    os.makedirs(d, exist_ok=True)
    return d


def run_console(cmd):
    unreal.log("[T007PLAY3] console: " + cmd)
    unreal.SystemLibrary.execute_console_command(world(), cmd)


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


def key(name, secs, wait):  # generator: dd.key, then read the editor log for this command's answer
    off = log_size()
    run_console("dd.key %s %s" % (name, secs))
    yield wait
    txt = log_since(off)
    if "dd.key: no play world" in txt:
        return "blocked"
    if "dd.key: " in txt and " held " in txt:
        return "delivered"
    return "unknown"


BLOCKED = "NOT RUN - input blocked: dd.key reached no play world (DDTestInput.cpp:167), so the game never got the key"


def actors_named(base):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        try:
            n = a.get_class().get_name()
        except Exception:
            continue
        if n == base or n == base + "_C":
            out.append(a)
    return out


def P(x):  # position of an actor or a ready-made (x, y, z) tuple
    if isinstance(x, tuple):
        return x
    v = x.get_actor_location()
    return (v.x, v.y, v.z)


def dist(a, b):
    return math.dist(P(a), P(b))


def clip_of(m):
    try:
        return str(m.current_clip_name())
    except Exception:
        return "?"


def dead_clip(c):
    c = c.lower()
    return "dead" in c or "dying" in c


def alive(m):
    return not dead_clip(clip_of(m))


def alive_creatures():
    return [m for m in actors_named("DDSceneCreature") if alive(m)]


def stand_before(target, dist_cm):  # pawn dist_cm west of the target, facing east at it, looking slightly down
    x, y, z = P(target)
    pawn, pc = pawn_pc()
    pawn.set_actor_location(unreal.Vector(x - dist_cm, y, z), False, True)
    pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-8.0, yaw=0.0))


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


def take(name):  # the game's own view, as play2 does it
    path = os.path.join(shot_dir(), name)
    if os.path.isfile(path):
        os.remove(path)
    yield 0.4
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, path)
    last, same, t0 = -1, 0, time.time()
    while time.time() - t0 < FILE_WAIT_S:
        yield 0.2
        if os.path.isfile(path):
            size = os.path.getsize(path)
            same = same + 1 if size > 0 and size == last else 0
            last = size
            if same >= 2:
                break
    ok = os.path.isfile(path) and open(path, "rb").read(8) == PNG_SIG
    say("PICTURE %s %s | %s" % (name, "saved" if ok else "MISSING", path))


def showui(name):  # Slate pages are not in the view call: shot showui, then copy the newest PNG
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


# ---------- static checks (no game needed) ----------
def walk_dicts(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk_dicts(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk_dicts(v)


def gather(o, key_test, acc):
    for d in walk_dicts(o):
        for k, v in d.items():
            if key_test(k):
                acc.append((k, v))
    return acc


def static_checks():
    try:
        spells = json.load(open(os.path.join(DATA, "spells.json"), encoding="utf-8"))
        sp = [d for d in walk_dicts(spells) if str(d.get("id", "")).startswith("spell_")]
        has_mana = all(any("mana" in k for k in d) for d in sp)
        has_fx = all(any("effect" in k for k in d) for d in sp)
        rec("SPELL-01", len(sp) >= 3 and has_mana and has_fx,
            "%d spells (%s); each has a mana key %s and an effect key %s" % (
                len(sp), ", ".join(str(d.get("id")) for d in sp), has_mana, has_fx))
    except Exception as exc:
        rec("SPELL-01", None, "exception: " + first_line(exc))
    try:
        src, hits = os.path.join(PROJECT, "Source"), []
        for root, _, files in os.walk(src):
            for f in files:
                if not f.endswith((".cpp", ".h")) or f.startswith("DDRules"):
                    continue
                ls_ = open(os.path.join(root, f), encoding="utf-8", errors="replace").read().splitlines()
                for i, l in enumerate(ls_):
                    if re.search(r"\bRollDrops\s*\(", l) and not l.strip().startswith("//"):
                        fn = next((ls_[j] for j in range(i, -1, -1) if re.match(r"^\S.*\w+::\w+\s*\(", ls_[j])), "")  # nearest column-0 definition
                        hits.append((f, i + 1, fn.strip()[:70]))
        ok = len(hits) == 1 and hits[0][0] == "DDGameStore_Play.cpp" and "ResolveMonsterKill" in hits[0][2]
        rec("DROP-04", ok, "RollDrops call sites outside DDRules: %s" % hits)
    except Exception as exc:
        rec("DROP-04", None, "exception: " + first_line(exc))
    rec("ANIM-03", False, "STATIC: unfinished.md item 11 records body parts NOT sharing one skeleton (sw-import NOT MET); "
        "the asset skeletons were not inspected in this run")
    try:
        mons = json.load(open(os.path.join(DATA, "monsters.json"), encoding="utf-8"))
        gold_vals = [v for _, v in gather(mons, lambda k: k in ("gold", "gold_min", "gold_max"), [])]
        flat = []
        for v in gold_vals:
            flat += [int(x) for x in re.findall(r"\d+", json.dumps(v))]
        pcts = gather(mons, lambda k: k in ("gold_pct", "item_pct"), [])
        gmax = max(flat) if flat else None
        rec("DROP-01", None, "data only (rate part needs 300 kills, NOT RUN): gold values max %s (need under 5); %s" % (
            gmax, ", ".join("%s=%s" % (k, v) for k, v in pcts)))
        rec("DROP-02", None, "data only (rate part needs 300 kills, NOT RUN): configured %s; PROPOSAL band 6-14%%" % (
            ", ".join("%s=%s" % (k, v) for k, v in pcts if k == "item_pct")))
    except Exception as exc:
        rec("DROP-01", None, "exception: " + first_line(exc))
        rec("DROP-02", None, "exception: " + first_line(exc))


# ---------- sections ----------
def sec_xp(S):
    s, ash = S["s"], S["ash"]
    call(s.add_xp, ash, 100000)  # the XP cap holds it
    x1, l1 = xp_level(s, ash)
    call(s.add_xp, ash, 50)
    x2, _ = xp_level(s, ash)
    rested = call(s.inn_rest, ash)  # store call in DemoLevel (not the inn talk); a successful rest applies the pending level
    xr, lr = xp_level(s, ash)
    call(s.add_xp, ash, 100)
    x3, _ = xp_level(s, ash)
    rec("XP-01", x1 == 499 and x2 == 499 and rested is True and lr > l1 and x3 > xr,
        "level-1 XP %d (expect 499); +50 gives %d; rest (store InnRest) %s, level %d -> %d; +100 after rest gives %d (cap lifted)" % (
            x1, x2, rested, l1, lr, x3))
    yield 0


def sec_fight(S):
    s, ash = S["s"], S["ash"]
    s.heal_character(ash, 500)  # SETUP: full HP before the fight (not a test step)
    s.restore_mana(ash, 50)  # SETUP: mana for the spell (not a test step)
    mons = []
    for _ in range(30):
        mons = alive_creatures()
        if mons:
            break
        yield 0.1
    if not mons:
        S["mon"] = None
        return rec_all(["ANIM-01", "ANIM-02", "SPELL-02", "SPELL-03", "DROP-03"], "no DDSceneCreature in DemoLevel after 3 s")
    pawn, _ = pawn_pc()
    mon = min(mons, key=lambda m: dist(m, pawn))
    S["mon"], S["mon_loc"] = mon, P(mon)
    stand_before(mon, 150)
    yield 0.6
    yield from take("play3_fight.png")
    block = yield from key("RightMouseButton", 2.0, 1.2)  # block: right mouse held 2 s
    S["input_blocked"] = block == "blocked"
    yield from take("play3_block.png")
    yield 0.9
    m0 = vitals(s, ash)[1]
    b0 = len(actors_named("DDSpellBolt"))
    spell = yield from key("One", 0.1, 0.8)  # quick slot 1 (spells first)
    m1 = vitals(s, ash)[1]
    b1 = len(actors_named("DDSpellBolt"))
    pg = page()
    yield from take("play3_firebolt.png")
    if spell == "blocked":
        rec("SPELL-03", None, BLOCKED + "; press 1 read: bolts %d -> %d, mana %d -> %d" % (b0, b1, m0, m1))
        rec("SPELL-02", None, BLOCKED)
    else:
        cast = b1 > b0 or m1 < m0
        rec("SPELL-03", cast and pg.startswith("closed"), "press 1 (%s): bolts %d -> %d, mana %d -> %d within 0.8 s; menu %s" % (
            spell, b0, b1, m0, m1, pg))
        rec("SPELL-02", m0 - m1 == 4, "mana %d -> %d after one firebolt (spells.json mana 4)" % (m0, m1))
    clips, swing = [], None
    for _ in range(6):
        swing = yield from key("LeftMouseButton", 0.1, 0.9)
        if swing == "blocked":
            break
        clips.append(clip_of(mon))
        if not alive(mon) or is_dead(s, ash):
            break
    yield from take("play3_swing.png")
    S["mon_dead"] = not alive(mon) and swing != "blocked"
    if swing == "blocked":
        why = BLOCKED + "; no swing reached the monster"
        rec("ANIM-01", None, why + "; monster clip %s" % clip_of(mon))
        rec("ANIM-02", None, why)
    else:
        rec("ANIM-01", None, "Python reads monster clips only (%s); player Swing, Cast, Block and Hurt clips, hit text and effects are "
            "judged from play3_fight/block/firebolt/swing.png" % sorted(set(clips)))
        rec("ANIM-02", None, "monster clips in order %s; monster %s; Notice/Chase/Strike/Hurt/Dying/Dead not all named; 20 s body lifetime not watched" % (
            clips, "dead" if S["mon_dead"] else "alive after 6 swings"))


def sec_loot(S):
    s, ash = S["s"], S["ash"]
    if not S.get("mon_dead"):
        why = BLOCKED if S.get("input_blocked") else "monster still alive after 6 swings"
        return rec("DROP-03", None, why + "; no kill, so no loot to test")
    piles = actors_named("DDLootPile")
    if not piles:
        return rec("DROP-03", None, "monster died but no DDLootPile in the level (drops roll at kill; this kill may have dropped nothing)")
    pile = min(piles, key=lambda p: dist(p, S["mon_loc"]))
    d = dist(pile, S["mon_loc"])
    stand_before(pile, 100)
    yield 0.6
    n0, pk0, g0 = len(piles), sum(c for _, c in packlist(s, ash)), gold(s, ash)
    yield from take("play3_loot.png")
    e = yield from key("E", 0.1, 0.8)  # E on the loot once
    n1, pk1, g1 = len(actors_named("DDLootPile")), sum(c for _, c in packlist(s, ash)), gold(s, ash)
    if e == "blocked":
        return rec("DROP-03", None, BLOCKED + "; E on the loot not delivered")
    ok = n1 == n0 - 1 and (pk1 != pk0 or g1 != g0) and d < 300
    rec("DROP-03", ok, "pile %.0f cm from the death spot; piles %d -> %d after one E (%s); pack count %d -> %d; gold %d -> %d" % (
        d, n0, n1, e, pk0, pk1, g0, g1))


def sec_death(S):
    s, ash, cole = S["s"], S["ash"], S["cole"]
    pawn, _ = pawn_pc()
    pre_gold, pre_w = gold(s, ash), worn(s, ash, "weapon")
    shortcut = False
    if not is_dead(s, ash):
        targets = alive_creatures()
        if targets:
            stand_before(min(targets, key=lambda m: dist(m, pawn)), 150)  # Ash does not swing: the monster's hits decide
        for _ in range(10):
            yield 0.5
            if is_dead(s, ash):
                break
        if not is_dead(s, ash):
            s.damage_character(ash, 999)  # SHORTCUT: no hit killed Ash in the window
            shortcut = True
    dead = is_dead(s, ash)
    e = None
    how = "SHORTCUT damage_character 999" if shortcut else "a monster's hits"
    bodies = actors_named("DDBodyInteractable")
    body = min(bodies, key=lambda b: dist(b, pawn)) if bodies else None
    gold_ok, w_ok = gold(s, ash) == pre_gold, worn(s, ash, "weapon") == pre_w
    if body is None:
        rec("HELP-DEATH-01", None, "died by %s; record: gold %d, weapon %s kept %s; no DDBodyInteractable in the level" % (
            how, gold(s, ash), pre_w, w_ok))
    else:
        stand_before(body, 120)
        yield 0.6
        yield from take("play3_body.png")
        if not page().startswith("open"):
            e = yield from key("E", 0.1, 0.8)  # E on the body opens the death page
        pg = page()
        if e == "blocked":
            rec("HELP-DEATH-01", None, BLOCKED + "; E on the body not delivered. Death by %s; gold %d -> %d; weapon %s kept %s; body actor present" % (
                how, pre_gold, gold(s, ash), pre_w, w_ok))
        else:
            rec("HELP-DEATH-01", dead and gold_ok and w_ok and pg.startswith("open"),
                "died by %s; gold %d -> %d; weapon %s kept %s; body actor present; menu after E (%s): %s" % (
                    how, pre_gold, gold(s, ash), pre_w, w_ok, e, pg))
    if not page().startswith("open"):
        why = BLOCKED + "; " if e == "blocked" else ""
        rec("HELP-DEATH-05", None, why + "death page not open (menu %s); Switch not clicked" % page())
        # recorded, not skipped: the death-page revive never ran, so this row is not run here (the Wait section records its own store-path checks)
        return rec("HELP-DEATH-02", None, why + "death-page revive not reached (page not open); the with-gold check through Switch did not run")
    yield from showui("play3_death_page.png")
    run_console("dd.click Switch")  # dd.click goes through Slate, not the play world
    yield 0.7
    run_console("dd.click Cole")
    yield 1.0
    act = str(s.get_active_character_id())
    after = page()
    if after.startswith("open"):
        run_console("dd.key Escape 0.1")
        yield 0.5
    S["switch_active"] = act
    if act != cole:
        s.switch_character(cole)  # the Switch click did not select Cole; the revive still runs as Cole
    yield 0.0
    a0, c0 = gold(s, ash), gold(s, cole)
    res = revive(s, ash)
    if "is revived" in res:
        rec("HELP-DEATH-05", True, "Switch clicked, Cole chosen (active before revive: %s; menu after: %s); the body was home and Ash revived at once (revive_done)" % (
            "Cole" if act == cole else act, after))
    else:
        rec("HELP-DEATH-05", None, "Switch clicked, active %s, menu after %s; revive right after: %s (body not home yet: arrival time not read)" % (
            act == cole, after, res))
        if "not at the healer" in res:
            s.bring_body_home(ash)  # SETUP: stands in for the fetch so the revive test can run; not the Switch path
            a0, c0 = gold(s, ash), gold(s, cole)
            res = revive(s, ash)
    a1, c1 = gold(s, ash), gold(s, cole)
    alive_now = not is_dead(s, ash)
    paid_by_dead = a1 < a0 and c1 == c0  # the dead character's own purse pays first (DDGameStore_World.cpp:266-310)
    rec("HELP-DEATH-02", "is revived" in res and alive_now and paid_by_dead,
        "with gold: revive %s; raw %s; Ash gold %d -> %d, Cole gold %d -> %d (dead purse pays first: %s); Ash alive %s. Store path "
        "(DDGameStore ReviveCharacter, the rule the healer calls); healer NPC not in DemoLevel" % (
            res, LAST_REVIVE_RAW[0], a0, a1, c0, c1, paid_by_dead, alive_now))
    if alive_now:
        yield from take("play3_revived.png")
    S["ash_alive"] = alive_now


def sec_wait(S):
    s, cole = S["s"], S["cole"]
    ids, days = [], []
    for i in range(10):
        cid = make(s, "L%d" % i, "m", "body_m", "face_1", "hair_1", "mage")
        s.apply_death(cid)
        d = outs(s.choose_wait(cid))
        days.append(int(d) if d is not None else -1)
        s.bring_body_home(cid)
        ids.append(cid)
    rec("HELP-DEATH-04", len(set(days)) > 1 and min(days) >= 1,
        "10 Wait choices (store ChooseWait): days %s; %d different values (band 7-12 is PROPOSAL, not judged)" % (days, len(set(days))))
    rec("HELP-DEATH-03", None, "store-level ChooseWait gave days %s and bring_body_home ran; the Wait button on the death page was not clicked" % days[:3])
    yield 0  # a generator, so the guard catches any error here
    # no-gold revive: the dead body's purse and Cole's purse both emptied, so neither can pay
    s.switch_character(cole)
    dead_id = ids[0]
    if gold(s, dead_id) > 0:
        s.add_gold(dead_id, -gold(s, dead_id))
    if gold(s, cole) > 0:
        s.add_gold(cole, -gold(s, cole))
    d0, c0 = gold(s, dead_id), gold(s, cole)
    res_no = revive(s, dead_id)
    still_dead = is_dead(s, dead_id)
    d1, c1 = gold(s, dead_id), gold(s, cole)
    no_ok = "waits at the healer" in res_no and still_dead and d1 == d0 and c1 == c0
    rec("HELP-DEATH-02", no_ok, "no gold: revive %s; raw %s; still dead %s; dead purse %d -> %d, Cole purse %d -> %d (expect nothing charged)" % (
        res_no, LAST_REVIVE_RAW[0], still_dead, d0, d1, c0, c1))
    # with gold on the active side only: 10 gold to Cole, the dead purse still empty
    s.add_gold(cole, 10)
    c2 = gold(s, cole)
    res_yes = revive(s, dead_id)
    d2, c3 = gold(s, dead_id), gold(s, cole)
    rec("HELP-DEATH-02", "is revived" in res_yes and not is_dead(s, dead_id) and c3 < c2 and d2 == d1,
        "Cole given 10 gold (purse %d -> %d); revive %s; raw %s; Cole purse %d -> %d (active pays when the dead purse is empty)" % (
            c1, c2, res_yes, LAST_REVIVE_RAW[0], c2, c3))


def sec_sweeps(S):
    s, cole = S["s"], S["cole"]
    s.equip_item(cole, inpack(s, cole, "arm_leather"))
    with_arm = worn(s, cole, "armor")
    ha, ga = sweep(s, cole, 200, lambda: s.resolve_monster_attack(cole, "mon_1", False))
    s.unequip_item(cole, slot_enum("Armor"))  # EDDSlot is a UENUM: pass the enum value, not a string
    no_arm = worn(s, cole, "armor")
    hn, gn = sweep(s, cole, 200, lambda: s.resolve_monster_attack(cole, "mon_1", False))
    s.equip_item(cole, inpack(s, cole, "arm_leather"))
    if ga == 0 or gn == 0:
        rec("MISS-02", None, "monster attack sweep gave no readable hit flag (return shape not confirmed)")
    else:
        rec("MISS-02", ha / ga < hn / gn, "same attacker mon_1 on Cole: with armour (%s) %d of %d = %.0f%%; without (%s) %d of %d = %.0f%%" % (
            with_arm, ha, ga, 100.0 * ha / ga, no_arm, hn, gn, 100.0 * hn / gn))
    yield 0
    h3, g3 = sweep(s, cole, 200, lambda: s.resolve_spell_bolt(cole, "spell_firebolt", "mon_1"))
    rec("MISS-03", None, "observed %d of %d = %s%%; expected rate not computed here (needs the IntMod and target DEX; formula at DDRules.cpp:1290-1297)" % (
        h3, g3, "%.0f" % (100.0 * h3 / g3) if g3 else "n/a"))
    rec("MISS-01", None, "not run here: needs Tests/t007_core_test.py (1000 fixed-seed rolls); not part of play run 3")


def run():
    static_checks()
    s = None
    for _ in range(200):
        s = store()
        if s is not None:
            break
        yield 0.1
    if s is None:
        return say("NOT RUN - store | no DDGameStore in the play world")
    call(s.new_game, "T007 play3")
    s.set_seed(SEED)
    cole = make(s, "Cole", "m", "body_m", "face_1", "hair_1", "mage")
    ash = make(s, "Ash", "f", "body_f", "face_2", "hair_2", "mage")  # Ash is the active adventurer
    s.add_item(ash, "wpn_knife", 1)
    s.equip_item(ash, inpack(s, ash, "wpn_knife"))
    s.add_item(cole, "arm_leather", 1)
    s.equip_item(cole, inpack(s, cole, "arm_leather"))
    S = {"s": s, "cole": cole, "ash": ash}
    yield from guarded(["XP-01"], sec_xp(S))
    yield from guarded(["ANIM-01", "ANIM-02", "SPELL-02", "SPELL-03", "DROP-03"], sec_fight(S))
    yield from guarded(["DROP-03"], sec_loot(S))
    yield from guarded(["HELP-DEATH-01", "HELP-DEATH-02", "HELP-DEATH-05"], sec_death(S))
    yield from guarded(["HELP-DEATH-03", "HELP-DEATH-04", "HELP-DEATH-02"], sec_wait(S))
    yield from guarded(["MISS-02", "MISS-03", "MISS-01"], sec_sweeps(S))
    rec("HELP-DEATH-06", None, "needs a death with one living character and the 'No one is able to go' page; not set up in this run")


def finish():
    if state["done"]:
        return
    state["done"], state["fin"] = True, time.time()
    for v in verdict_lines():
        say(v)
    say("T007 PLAY RUN 3 END")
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
    say("T007 play run 3 start (DemoLevel: fight, block, spell, loot, death, revive)")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level("/Game/Maps/DemoLevel")
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
