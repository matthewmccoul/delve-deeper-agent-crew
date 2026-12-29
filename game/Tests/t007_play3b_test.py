import os; os.environ["DD_HOLD_SECONDS"] = "180"
# T007 play run 3b (QA): the fight again, with real key presses (dd.key works now). Copy of t007_play3_test.py with the
# helpers kept. Order: close pages; fire bolt (key 1); block and swing pictures; swings until the monster dies or Ash does;
# loot; the death page (does it open by itself?); Switch to Cole; Cole presses E on the body; revive with less than 10
# gold, then with 10; second death of Ash; Wait. Walls are full height. Pictures go to Saved/Screenshots/T007.
# Result: Tests/t007_play3b_result.txt.
import json, math, os, re, shutil, time, traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
RESULT = os.path.join(HERE, "t007_play3b_result.txt")
DATA = os.path.join(PROJECT, "Plugins", "DelveDeeperContent", "Content", "Data")
GUARD_S, FILE_WAIT_S, EYE_OFF, SEED = 165.0, 2.0, 20.0, 7007
FIGHT_S = 60.0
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
    unreal.log("[T007PLAY3B] " + str(msg))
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


# ---------- game helpers (as play3) ----------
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


LAST_REVIVE_RAW = [""]


def revive(s, cid):
    # ReviveCharacter returns (bool, OutResult); OutResult is the player-facing word text (words.json),
    # e.g. "... is revived." or "... waits at the healer: ...". Compare by text, and keep the raw return for the record.
    r = s.revive_character(cid)
    LAST_REVIVE_RAW[0] = repr(r)
    return str(outs(r))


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
    unreal.log("[T007PLAY3B] console: " + cmd)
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


def events(txt):  # DDEVENT lines: (kind, details)
    return [(k, d.strip()) for k, d in re.findall(r"DDEVENT (\w+) ([^\r\n]*)", txt)]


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


def press(name, secs, mid=None, mid_wait=0.0, tail=0.8):  # generator: dd.key held secs; a picture (mid) taken during it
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


def mon_hp(m):  # the monster's hit points, if Python can read them (not known to be exposed)
    try:
        return int(fld(m, "HitPoints", "hit_points", "Hp", "hp"))
    except Exception:
        return None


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


def take(name):  # the game's own view, as play3 does it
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


def close_pages():  # generator: Escape until no page is open (two tries)
    for _ in range(2):
        if not page().startswith("open"):
            return
        run_console("dd.key Escape 0.1")
        yield 0.5


def await_death(s, cid, pawn, secs):  # generator: a monster's hits for up to secs; then one SHORTCUT damage call
    if is_dead(s, cid):
        return False
    targets = alive_creatures()
    if targets:
        stand_before(min(targets, key=lambda m: dist(m, pawn)), 150)
    for _ in range(int(secs * 2)):
        yield 0.5
        if is_dead(s, cid):
            return False
    s.damage_character(cid, 999)  # SHORTCUT: no hit killed the character in the window (flagged in the row)
    return True


# ---------- sections ----------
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
        return rec_all(["ANIM-01", "ANIM-02", "SPELL-02", "SPELL-03", "DROP-03", "MISS-02", "MISS-03"],
                       "no DDSceneCreature in DemoLevel after 3 s")
    pawn, _ = pawn_pc()
    mon = min(mons, key=lambda m: dist(m, pawn))
    S["mon"], S["mon_loc"] = mon, P(mon)
    stand_before(mon, 150)
    yield 0.6
    yield from close_pages()
    yield from take("play3b_fight.png")

    # block: right mouse held 2 s; the picture is taken half way through the hold
    blk = yield from press("RightMouseButton", 2.0, mid=take("play3b_block.png"), mid_wait=0.5, tail=1.0)
    S["input_blocked"] = blk == "blocked"
    yield 0.9

    # SPELL-02/03: fire bolt, quick slot 1 (dd.key One); mana before and after
    m0 = vitals(s, ash)[1]
    b0 = len(actors_named("DDSpellBolt"))
    spell = yield from press("One", 0.1, mid=take("play3b_cast.png"), mid_wait=0.05, tail=0.3)
    m1 = vitals(s, ash)[1]
    b1 = len(actors_named("DDSpellBolt"))
    pg = page()
    if spell == "blocked":
        rec("SPELL-03", None, BLOCKED + "; press 1 read: bolts %d -> %d, mana %d -> %d" % (b0, b1, m0, m1))
        rec("SPELL-02", None, BLOCKED)
    else:
        rec("SPELL-03", (b1 > b0 or m1 < m0) and pg.startswith("closed"),
            "press 1 (%s): bolts %d -> %d, mana %d -> %d within ~0.6 s; menu %s" % (spell, b0, b1, m0, m1, pg))
        rec("SPELL-02", m0 - m1 == 4, "mana %d -> %d after one firebolt (spells.json mana 4)" % (m0, m1))
    yield 0.6

    # swings until the monster dies or Ash does (or FIGHT_S); HP polled 4 times per swing
    t_fight = time.time()
    off_f = log_size()
    hp_start = vitals(s, ash)[0]
    hp_prev, marks, swings, clips, swing_blocked = hp_start, [], 0, [], False
    while time.time() - t_fight < FIGHT_S and alive(mon) and not is_dead(s, ash):
        mid = take("play3b_swing_mid.png") if swings == 0 else None
        res = yield from press("LeftMouseButton", 0.1, mid=mid, mid_wait=0.0, tail=0.0)
        if res == "blocked":
            swing_blocked = True
            break
        swings += 1
        clips.append(clip_of(mon))
        for _ in range(4):
            yield 0.25
            hp = vitals(s, ash)[0]
            if hp != hp_prev:
                marks.append("%.1fs %d->%d" % (time.time() - t_fight, hp_prev, hp))
                hp_prev = hp
    yield 0.4
    hp_end = vitals(s, ash)[0]
    dead_ash = is_dead(s, ash)
    S["mon_dead"] = (not alive(mon)) and not swing_blocked

    ev = events(log_since(off_f))
    p_swings = sum(1 for k, d in ev if k == "miss" and " swings at " in d)
    p_dmg = []
    for k, d in ev:
        m = re.match(r"^Ash hits .+ for (\d+)$", d)
        if k == "hit" and m:
            p_dmg.append(int(m.group(1)))
    m_hits = []
    for k, d in ev:
        m = re.match(r"^.+ hits Ash for (\d+)( \(blocked\))?$", d)
        if k == "hit" and m:
            m_hits.append((int(m.group(1)), bool(m.group(2))))
    m_miss = sum(1 for k, d in ev if k == "miss" and re.match(r"^.+ misses Ash$", d))
    hurts = []  # "Ash took N, M left": N damage, M hit points left
    for k, d in ev:
        m = re.match(r"^Ash took (\d+), (\d+) left", d)
        if k == "hurt" and m:
            hurts.append((int(m.group(1)), int(m.group(2))))
    hurt_sum, hit_sum = sum(n for n, _ in hurts), sum(n for n, _ in m_hits)
    if dead_ash:
        cons = hurt_sum >= hp_start and hurt_sum == hit_sum
    else:
        cons = hurt_sum == hit_sum == hp_start - hp_end
    blow_txt = ", ".join("%d->%d" % (m_ + n, m_) for n, m_ in hurts[:8]) or "none"
    mh = mon_hp(mon)
    base = "swings %d (clips %s), monster-kill %s, Ash %s, HP %d at start, %d at end; picture-free log counts since the first swing" % (
        swings, sorted(set(clips)), "yes" if S["mon_dead"] else "no", "dead" if dead_ash else "alive", hp_start, hp_end)
    if swing_blocked:
        base = BLOCKED + "; " + base
    if swings == 0 and not swing_blocked:
        rec("ANIM-01", None, "no swing reached the monster")
    rec("ANIM-01", None, ("block: %s; cast: %s; swing: picture taken during the first swing's hold; blocked input: %s. "
                          "Judged on the pictures play3b_block.png, play3b_cast.png, play3b_swing_mid.png (see play3b.md)") % (
        blk, spell, S["input_blocked"]))
    rec("ANIM-02", None, "monster clips in order %s; monster %s; Python reads monster clips only; the Notice/Chase/Strike/Hurt/Dying "
                         "sequence is judged from these clips, the 20 s body lifetime not watched" % (
        clips, "dead" if S["mon_dead"] else "alive after the fight"))
    rec("MISS-02", (len(m_hits) + m_miss > 0) and cons if (m_hits or m_miss) else None,
        "monster blows: %d hits (%d blocked), %d misses; HP per blow (before->after) %s; hurt sum %d, hit sum %d, HP lost %d; "
        "counts consistent: %s; %s" % (len(m_hits), sum(1 for _, b in m_hits if b), m_miss, blow_txt, hurt_sum, hit_sum,
                                      hp_start - hp_end, cons, base) if (m_hits or m_miss) else
        "no monster blow in %.0f s; %s" % (time.time() - t_fight, base))
    rec("MISS-03", None, "player swings %d, hits %d (damage %s), misses %d (swing - hit); monster HP readable from Python: %s; "
                         "the monster's hit points through the hits are judged from the log and the kill (%s)" % (
        p_swings, len(p_dmg), p_dmg[:8], max(0, p_swings - len(p_dmg)),
        "no" if mh is None else mh, "dead" if S["mon_dead"] else "alive"))
    S["fight_hp"] = (hp_start, hp_end)


def sec_loot(S):
    s, ash = S["s"], S["ash"]
    if not S.get("mon_dead"):
        why = BLOCKED if S.get("input_blocked") else "monster still alive, or Ash died first"
        return rec("DROP-03", None, why + "; no kill, so no loot to test")
    piles = actors_named("DDLootPile")
    if not piles:
        return rec("DROP-03", None, "monster died but no DDLootPile in the level (drops roll at kill; this kill may have dropped nothing)")
    pile = min(piles, key=lambda p: dist(p, S["mon_loc"]))
    d = dist(pile, S["mon_loc"])
    stand_before(pile, 100)
    yield 0.6
    n0, pk0, g0 = len(piles), sum(c for _, c in packlist(s, ash)), gold(s, ash)
    yield from take("play3b_loot.png")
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
    yield from close_pages()
    pre_gold, pre_w = gold(s, ash), worn(s, ash, "weapon")
    shortcut = yield from await_death(s, ash, pawn, 10.0)
    how = "SHORTCUT damage_character 999 (no hit killed Ash in 10 s)" if shortcut else "a monster's hits"
    # does a page open by itself? no input for up to 12 s after the death is seen
    by_itself = None
    for _ in range(24):
        if page().startswith("open"):
            by_itself = _ * 0.5
            break
        yield 0.5
    S["by_itself"] = by_itself
    dead = is_dead(s, ash)
    bodies = actors_named("DDBodyInteractable")
    body = min(bodies, key=lambda b: dist(b, pawn)) if bodies else None
    gold_ok, w_ok = gold(s, ash) == pre_gold, worn(s, ash, "weapon") == pre_w
    if body is None:
        rec("HELP-DEATH-01", None, "died by %s; no DDBodyInteractable in the level" % how)
        return
    stand_before(body, 120)
    yield 0.6
    yield from take("play3b_body.png")
    e = None
    if by_itself is None and not page().startswith("open"):
        e = yield from press("E", 0.1, tail=0.8)  # E on the body, because no page opened by itself
    pg = page()
    opened = pg.startswith("open")
    seen = ("opened by itself %.1f s after the death was seen" % by_itself) if by_itself is not None else (
        "did NOT open by itself within 12 s (text or nothing)")
    if e == "blocked":
        rec("HELP-DEATH-01", None, BLOCKED + "; E on the body not delivered; %s" % seen)
    else:
        rec("HELP-DEATH-01", dead and gold_ok and w_ok and opened,
            "died by %s; %s; E pressed: %s; menu now %s; gold %d -> %d; weapon %s kept %s; body actor present" % (
                how, seen, e, pg, pre_gold, gold(s, ash), pre_w, w_ok))
    if not opened:
        rec("HELP-DEATH-05", None, "death page not open (menu %s); Switch not clicked" % pg)
        rec("HELP-DEATH-02", None, "death-page revive not reached (page not open)")
        return

    # HELP-DEATH-05: Switch, then Cole
    yield from showui("play3b_death_page.png")
    run_console("dd.click Switch")  # dd.click goes through Slate, not the play world
    yield 0.7
    run_console("dd.click Cole")
    yield 1.0
    act = str(s.get_active_character_id())
    after = page()
    if after.startswith("open"):
        run_console("dd.key Escape 0.1")
        yield 0.5
    if act != cole:
        s.switch_character(cole)  # SETUP: the click did not select Cole; the carry runs as Cole
    rec("HELP-DEATH-05", act == cole, "Switch clicked, Cole clicked; active after the clicks: %s (Cole %s); menu after %s; "
                                       "Ash's body stays on the floor until a retriever presses E on it" % (
        "Cole" if act == cole else act, cole, after))

    # Cole carries the body home: a real E on the body, as Cole
    bodies = actors_named("DDBodyInteractable")
    body2 = min(bodies, key=lambda b: dist(b, pawn)) if bodies else None
    if body2 is None:
        rec("HELP-DEATH-02", None, "no DDBodyInteractable for the carry; revive not run")
        return
    stand_before(body2, 120)
    yield 0.6
    carry = yield from press("E", 0.1, tail=0.8)
    yield from take("play3b_carry.png")

    # HELP-DEATH-02: revive with less than 10 gold (both purses under 10), then with 10
    a0, c0 = gold(s, ash), gold(s, cole)
    less_part, r1 = None, ""
    if a0 < 10 and c0 < 10:
        r1 = revive(s, ash)
        charged1 = gold(s, ash) != a0 or gold(s, cole) != c0
        less_part = ("waits at the healer" in r1) and not charged1
        say("REVIVE <10 | %s | raw %s | gold Ash %d -> %d, Cole %d -> %d" % (
            r1, LAST_REVIVE_RAW[0], a0, gold(s, ash), c0, gold(s, cole)))
    a1, c1 = gold(s, ash), gold(s, cole)
    if a1 < 10 and c1 < 10:
        call(s.add_gold, cole, 10 - c1)  # SETUP: Cole holds 10 gold; Ash's purse is under 10, so Cole pays
    a2, c2 = gold(s, ash), gold(s, cole)
    r2 = revive(s, ash)
    a3, c3 = gold(s, ash), gold(s, cole)
    revived = "is revived" in r2 and not is_dead(s, ash)
    payer = "Ash" if a3 < a2 else ("Cole" if c3 < c2 else "nobody")
    expect = "Ash" if a2 >= 10 else "Cole"
    paid_ok = revived and payer == expect and (a2 - a3 in (0, 10)) and (c2 - c3 in (0, 10))
    say("REVIVE 10 | %s | raw %s | gold Ash %d -> %d, Cole %d -> %d | payer %s (expect %s)" % (
        r2, LAST_REVIVE_RAW[0], a2, a3, c2, c3, payer, expect))
    if carry == "blocked":
        rec("HELP-DEATH-02", None, BLOCKED + "; the carry E was not delivered; revive %s" % r2)
    elif less_part is False or not revived or not paid_ok:
        rec("HELP-DEATH-02", False, "less than 10: %s (%s); 10 gold: %s, payer %s (expect %s); raw %s; carry E %s" % (
            "not run" if less_part is None else ("ok" if less_part else "FAIL"), r1, r2, payer, expect, LAST_REVIVE_RAW[0], carry))
    else:
        rec("HELP-DEATH-02", True if less_part else None,
            "less than 10: %s; 10 gold: revived, paid by %s (expect %s), Ash %d -> %d, Cole %d -> %d; carry E %s; raw %s%s" % (
                "waits at the healer, nothing charged" if less_part else "not run (both purses were at 10 or more)",
                payer, expect, a2, a3, c2, c3, carry, LAST_REVIVE_RAW[0],
                "" if less_part else " (the less-than-10 part cannot be set up: no gold removal call)"))
    if not is_dead(s, ash):
        yield from take("play3b_revived.png")
    S["ash_alive"] = not is_dead(s, ash)


def sec_wait(S):
    s, ash, cole = S["s"], S["ash"], S["cole"]
    pawn, _ = pawn_pc()
    if not S.get("ash_alive"):
        return rec("HELP-DEATH-03", None, "NOT RUN - Ash not alive after the revive; no second death to Wait on")
    s.switch_character(ash)  # SETUP: Ash active for the second death (store call, not a play step)
    yield 0.4
    yield from close_pages()
    shortcut = yield from await_death(s, ash, pawn, 6.0)
    how = "SHORTCUT damage_character 999" if shortcut else "a monster's hits"
    by_itself = None
    for _ in range(24):
        if page().startswith("open"):
            by_itself = _ * 0.5
            break
        yield 0.5
    dead = is_dead(s, ash)
    if not page().startswith("open"):
        bodies = actors_named("DDBodyInteractable")
        if bodies:
            stand_before(min(bodies, key=lambda b: dist(b, pawn)), 120)
            yield 0.6
        yield from press("E", 0.1, tail=0.8)
    if not page().startswith("open"):
        return rec("HELP-DEATH-03", None, "second death by %s; no death page after E; Wait not clicked" % how)
    yield from showui("play3b_wait_page.png")
    off = log_size()
    run_console("dd.click Wait")  # dd.click goes through Slate: Wait
    yield 1.0
    txt = log_since(off)
    waited = "DDEVENT wait " in txt
    yield from showui("play3b_wait_found.png")
    rec("HELP-DEATH-03", dead and waited and page().startswith("open"),
        "second death by %s (page by itself: %s); Wait clicked; log wait event %s; menu after %s; the found line and Continue are "
        "judged on play3b_wait_found.png" % (how, "yes" if by_itself is not None else "no",
                                               "yes" if waited else "no", page()))


def run():
    s = None
    for _ in range(200):
        s = store()
        if s is not None:
            break
        yield 0.1
    if s is None:
        return say("NOT RUN - store | no DDGameStore in the play world")
    call(s.new_game, "T007 play3b")
    s.set_seed(SEED)
    cole = make(s, "Cole", "m", "body_m", "face_1", "hair_1", "mage")
    ash = make(s, "Ash", "f", "body_f", "face_2", "hair_2", "mage")  # Ash is the active adventurer
    s.add_item(ash, "wpn_knife", 1)
    s.equip_item(ash, inpack(s, ash, "wpn_knife"))
    s.add_item(cole, "arm_leather", 1)
    s.equip_item(cole, inpack(s, cole, "arm_leather"))
    S = {"s": s, "cole": cole, "ash": ash}
    rec("XP-01", None, "NOT RUN - not in play 3b's order and not blocked by the keys (run in play 3)")
    rec("SPELL-01", None, "NOT RUN - static data check, run in play 3 (spells.json), not in play 3b's order")
    rec("ANIM-03", None, "NOT RUN - static: the body parts not sharing one skeleton is recorded in unfinished.md item 11; not re-run here")
    rec("DROP-01", None, "NOT RUN - static data check (monsters.json gold), run in play 3; not in play 3b's order")
    rec("DROP-02", None, "NOT RUN - static data check (monsters.json pct), run in play 3; not in play 3b's order")
    rec("DROP-04", None, "NOT RUN - static call-site scan, run in play 3; not in play 3b's order")
    rec("MISS-01", None, "NOT RUN - store-level 200-roll sweep, run in play 3; not in play 3b's order (the 1000-roll check passed in t007_core_test)")
    rec("HELP-DEATH-04", None, "NOT RUN - store-level Wait cycles x10, run in play 3; not in play 3b's order")
    rec("HELP-DEATH-06", None, "NOT RUN - needs a death with one living character and the 'No one is able to go' page; not set up in this run")
    yield from guarded(["ANIM-01", "ANIM-02", "SPELL-02", "SPELL-03", "DROP-03", "MISS-02", "MISS-03"], sec_fight(S))
    yield from guarded(["DROP-03"], sec_loot(S))
    yield from guarded(["HELP-DEATH-01", "HELP-DEATH-02", "HELP-DEATH-05"], sec_death(S))
    yield from guarded(["HELP-DEATH-03"], sec_wait(S))


def finish():
    if state["done"]:
        return
    state["done"], state["fin"] = True, time.time()
    for v in verdict_lines():
        say(v)
    say("T007 PLAY RUN 3B END")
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
    say("T007 play run 3b start (DemoLevel: block, spell, swings, loot, death, Switch, carry, revive, Wait)")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level("/Game/Maps/DemoLevel")
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
