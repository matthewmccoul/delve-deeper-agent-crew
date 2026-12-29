"""T008 qa-run-a2 (QA Tester, brief T008-qa-run-a2): one new hero, one run, for the fight and talk lanes.

Checks (brief): the hero holds their place in a fight; flees and takes a free attack from each enemy (one enemy, then
two); sees "hit" and "miss" (the world float, caught on screen right after the log line); talks to each of the three
monster types and sees its own words (monster_lines.json); a trade works. The hero is kept alive by script heals
(SETUP, not a game check). Teleports are SETUP rows (NOT RUN), never game checks.
Rows: Saved/Screenshots/T008/t008_qa_run_a2_results.txt. Author: development-qa-tester. Copies helpers from
t008_sw_fight_talk_test.py (Software Engineer) unchanged where marked.
"""
import json
import math
import os
import re
import sys
import time

import unreal

try:
    import dd_moves as m
except ImportError:  # the editor's Python may not have Tests/ on its path
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

RESULTS = "t008_qa_run_a2_results.txt"
MESS_CRAWLER = "fig_enc_mess_1_1"
PAIRS = {"e02": ("town_entrance", "entry_hall"), "e03": ("entry_hall", "mess_hall")}
SEED = 7202
HERO_NAME = "Bryn"
GOLEM_HOME = unreal.Vector(2300.0, 1450.0, 0.0)
WRAITH_MID = unreal.Vector(6650.0, 2400.0, 0.0)


# ------------------------------------------------------------ helpers copied from t008_sw_fight_talk_test.py

def _hp():
    h = m._hero_now()
    return h["hp"] if h else None


def _heal():
    m.call(m.store(), "heal_character", m.HERO["id"], 99)


def _alive(step):
    hp = _hp()
    if hp is None or hp <= 0:
        m.say(step, "FAIL", "hero is down (hp %s) before this step; the run stops here" % hp)
        return False
    return True


def _door_id(d):
    ok, v = m.call(d, "get_door_id")
    return str(v) if ok and v is not None else ""


def _door_for(eid):
    pat = re.compile(r"(?<![0-9A-Za-z])%s(?![0-9])" % eid)
    pair = PAIRS.get(eid)
    for d in m.find_all("DDFloorDoor"):
        i = _door_id(d)
        if pat.search(i) or (pair and all(p in i.lower() for p in pair)):
            return d
    return None


def _where(t):
    return t.get_actor_location() if hasattr(t, "get_actor_location") else t


def _face(t):
    p = m.pawn().get_actor_location()
    t = _where(t)
    yaw = math.degrees(math.atan2(t.y - p.y, t.x - p.x))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))


def _face_away(t):
    p = m.pawn().get_actor_location()
    t = _where(t)
    yaw = math.degrees(math.atan2(p.y - t.y, p.x - t.x))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))


def _aim_at(t):
    p = m.pawn().get_actor_location()
    a = t
    if hasattr(t, "get_actor_location"):
        ok, v = m.call(m.pawn(), "GetLookAimPoint", t)
        if ok and v is not None and (abs(v.x) + abs(v.y) + abs(v.z)) > 1.0:
            a = v
        else:
            a = t.get_actor_location()
    ok_e, eye = m.call(m.pawn(), "GetPawnViewLocation")
    if ok_e and eye is not None and (abs(eye.x) + abs(eye.y) + abs(eye.z)) > 1.0:
        eye_z = eye.z
    else:
        eye_z = p.z + 110.0
    dx, dy = a.x - p.x, a.y - p.y
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(a.z - eye_z, max(math.hypot(dx, dy), 1.0)))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    return pitch


def _walk_to(obj, stop):
    stalls = 0
    d = -1.0
    for _ in range(90):
        p = m.pawn().get_actor_location()
        t = obj.get_actor_location()
        d = m.dist2(p, t)
        if d <= stop:
            return True, "arrived %d cm" % d
        h = m._hero_now()
        if h is not None and h["hp"] <= 0:
            return False, "hero hp 0 on the way"
        _face(t)
        m.key("W", 0.6)
        yield 0.9
        p2 = m.pawn().get_actor_location()
        if m.dist2(p, p2) < 25.0:
            stalls += 1
            if stalls >= 6:
                return False, "stalled at (%d, %d), %d cm from target" % (p2.x, p2.y, m.dist2(p2, t))
            m.key("A" if stalls % 2 else "D", 0.5)
            yield 0.7
        else:
            stalls = 0
    return False, "gave up after 90 steps, %d cm from target" % d


def _go_to(obj, stop, label):
    ok, msg = yield from _walk_to(obj, stop)
    if ok:
        _face(obj.get_actor_location())
        m.say(label + " on foot", "PASS", msg)
        return True
    m.say(label + " on foot", "FAIL", "FAIL ON FOOT: %s" % msg)
    m.stand_at(obj, max(stop - 30.0, 120.0))
    m.say(label + " by teleport", "NOT RUN", "teleported beside it so the play goes on; a script move, not a game check")
    yield 0.5
    return False


def _run_go(obj, stop, label):
    return (yield from _go_to(obj, stop, label))


def _open_door(eid):
    label = "door " + eid
    door = _door_for(eid)
    waited = 0.0
    while door is None and waited < 8.0:
        yield 0.5
        waited += 0.5
        door = _door_for(eid)
    if door is None:
        m.say(label, "FAIL", "no floor door matches %s" % eid)
        return False
    ok, msg = yield from _walk_to(door, 180.0)
    if not ok:
        m.say(label + " on foot", "FAIL", "FAIL ON FOOT: %s" % msg)
        m.stand_at(door, 150.0)
        yield 0.6
        m.say(label + " by teleport", "NOT RUN", "teleported beside the door; a script move")
    _face(door.get_actor_location())
    yield 0.4
    t0 = m._door_turn(door)
    m.key("E", 0.2)
    yield 1.6
    if m._door_turn(door) == t0:
        m.key("E", 0.2)
        yield 1.6
    opened = m._door_turn(door) != t0
    m.say(label, "PASS" if opened else "FAIL",
          "walk %s; E %s" % ("ok" if ok else "teleported", "turned the door" if opened else "did not turn the door"))
    return opened


def _spot(c):
    return str(m.ret(m.call(c, "get_spot_id")))


def _hunting(c):
    return m.ret(m.call(c, "is_hunting")) is True


def _dead(c):
    return m.ret(m.call(c, "is_dead")) is True


def _state_text(c):
    return "hunting=%s dead=%s talk_stopped=%s hostile=%s" % (
        m.ret(m.call(c, "is_hunting")), m.ret(m.call(c, "is_dead")), m.ret(m.call(c, "is_talk_stopped")),
        m.ret(m.call(c, "is_hostile")))


def _tap_w(secs):
    p0 = m.pawn().get_actor_location()
    for _ in range(max(1, int(round(secs / 0.5)))):
        _heal()
        m.key("W", 0.5)
        yield 0.6
    p1 = m.pawn().get_actor_location()
    return m.dist2(p0, p1)


def _wait_hunting(c, limit=12.0):
    waited = 0.0
    while waited < limit:
        if _hunting(c):
            return True
        _heal()
        yield 0.5
        waited += 0.5
    return _hunting(c)


def _calmed_kept(c, limit=5.0):
    waited = 0.0
    while waited < limit:
        if not _hunting(c):
            return True
        _heal()
        yield 0.5
        waited += 0.5
    return not _hunting(c)


def _focus_name():
    ok_f, f = m.call(m.pawn(), "GetFocus")
    if not ok_f or f is None:
        return "none"
    try:
        return str(f.get_name())
    except Exception:
        return str(f)


# ------------------------------------------------------------ QA's own helpers

def _log_lines(off, needle):
    """Like m._log_since, but the whole line (m._log_since cuts lines at 160 characters)."""
    path = m._editor_log_path()
    try:
        with open(path, "rb") as f:
            f.seek(off)
            data = f.read().decode("utf-8", "replace")
    except Exception:
        return []
    return [ln.strip() for ln in data.splitlines() if needle in ln]


def _demo_text(line):
    """'[...]LogTemp: Display: [Demo] Speaker: Text' -> (speaker, text)."""
    i = line.find("[Demo] ")
    rest = line[i + 7:] if i >= 0 else line
    j = rest.find(": ")
    if j < 0:
        return "", rest
    return rest[:j], rest[j + 2:]


def _pack():
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return {}
    out = {}
    for st in c.get_editor_property("pack"):
        k = str(st.get_editor_property("id"))
        out[k] = out.get(k, 0) + int(st.get_editor_property("count"))
    return out


def _gold():
    h = m._hero_now()
    return h["gold"] if h else None


_LINES = None


def _group_lines(group):
    """Every authored line string of this group (greeting, result, refuse), as regexes with blanks open."""
    global _LINES
    if _LINES is None:
        path = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                            "Plugins", "DelveDeeperContent", "Content", "Data", "monster_lines.json")
        try:
            with open(path, "r", encoding="utf-8") as f:
                _LINES = json.load(f)
        except Exception as e:  # noqa: BLE001
            m.say("monster_lines.json", "FAIL", "could not read %s: %s" % (path, e))
            _LINES = {}
    g = (_LINES.get("groups") or {}).get(group) or {}
    found = []

    def walk(key, v):
        if isinstance(v, str):
            found.append((key, v))
        elif isinstance(v, dict):
            for k2, v2 in v.items():
                walk(key + "." + k2, v2)
        elif isinstance(v, list):
            for i, v2 in enumerate(v):
                walk("%s[%d]" % (key, i), v2)

    for part in ("greeting", "result", "refuse"):
        walk(part, g.get(part))
    pats = []
    for key, s in found:
        body = re.escape(s.replace("*", "").strip())
        body = re.sub(r"\\\{[^}]*\\\}", ".*?", body)
        pats.append((key, re.compile("^" + body + "$", re.S)))
    return pats


def _match_group(group, text):
    """(key of the authored line it matches, or None)."""
    t = text.replace("*", "").strip()
    for key, rx in _group_lines(group):
        if rx.match(t):
            return key
    return None


def _creatures_of(group):
    return [c for c in m.find_all("DDSceneCreature") if str(m._monster_id(c)) == group]


def _talker_of(c, group):
    best, bd = None, None
    cpos = c.get_actor_location()
    for t in m.find_all("DDTalker"):
        nid = str(m.ret(m.call(t, "get_npc_id")) or "")
        if group not in nid.lower():
            continue
        d = m.dist2(t.get_actor_location(), cpos)
        if bd is None or d < bd:
            best, bd = t, d
    return best, bd


def _aim_focus(tk, row):
    focused = False
    pitch = 0.0
    for _ in range(5):
        pitch = _aim_at(tk)
        yield 0.5
        if _focus_name() == str(tk.get_name()):
            focused = True
            break
    ok_p, prompt = m.call(tk, "get_prompt_text")
    m.say(row, "PASS" if focused else "FAIL", "pitch %.1f; focus %s; talker %s; prompt '%s'"
          % (pitch, _focus_name(), tk.get_name(), prompt))
    return focused


def _talk(tk, phrase, item_word=None):
    """Cycle R to the phrase, E, then (gift/trade) cycle R to item_word and E.
    Returns (ok_menu, demo_lines [(speaker, text)], talk_events [full lines], prompt, pick)."""
    shown = None
    for _ in range(8):
        _heal()
        ok_p, shown = m.call(tk, "get_prompt_text")
        if ok_p and phrase in str(shown).lower():
            break
        m.key("R", 0.2)
        yield 0.4
    if phrase not in str(shown).lower():
        return False, [], [], str(shown), None
    off = m._log_offset()
    m.key("E", 0.2)
    yield 1.2
    pick = None
    if item_word:
        for _ in range(10):
            _heal()
            ok_p, pick = m.call(tk, "get_prompt_text")
            if ok_p and item_word in str(pick).lower():
                break
            m.key("R", 0.2)
            yield 0.4
        if item_word not in str(pick).lower():
            return False, [_demo_text(x) for x in _log_lines(off, "[Demo] ")], _log_lines(off, "DDEVENT talk"), \
                str(shown), str(pick)
        m.key("E", 0.2)
        yield 1.8
    _heal()
    demo = [_demo_text(x) for x in _log_lines(off, "[Demo] ")]
    ev = _log_lines(off, "DDEVENT talk")
    return True, demo, ev, str(shown), (str(pick) if pick is not None else None)


def _own_words(group, demo):
    """The [Demo] lines with a speaker (the creature's words), and which authored key each matches."""
    spoken = [(s, t) for s, t in demo if s.strip()]
    hits = [(s, t, _match_group(group, t)) for s, t in spoken]
    return hits


def _stage(group):
    return m.ret(m.call(m.store(), "talk_stage", m.HERO["id"], group)), \
        m.ret(m.call(m.store(), "talk_score", m.HERO["id"], group))


def _hunters():
    return [c for c in m.find_all("DDSceneCreature") if _hunting(c) and not _dead(c)]


def _start():
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    if s is None:
        m.say("A0 start", "FAIL", "no DDGameStore after 20 s")
        return False
    ok_g, gid = m.call(s, "new_game", "T008 qa-run-a2")
    ok_c, cid = m.call(s, "new_character", HERO_NAME, "f", m._look(),
                       unreal.DDAlign.NEUTRAL, "warrior", m._stats("warrior"))
    why = cid
    cid = m._unpack(cid) if ok_c else None
    yield 0.6
    if not ok_c or not m._valid_id(cid):
        m.say("A0 start", "FAIL", "new_character: %s" % (why,))
        return False
    m.HERO["id"], m.HERO["name"] = cid, HERO_NAME
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        m.say("A0 start", "FAIL", "apply_active: %s" % pmsg)
        return False
    m.say("A0 start", "PASS", "new warrior %s id=%s; hp %s; gold %s; %s" % (HERO_NAME, cid, _hp(), _gold(), m._gear_text()))
    return True


# ------------------------------------------------------------ the run

def _main():
    if not (yield from _start()):
        return
    s = m.store()
    m.call(s, "set_seed", SEED)
    for kind in ("hit", "miss"):
        old = os.path.join(m._shot_folder(), "qa_a2_float_%s.png" % kind)
        if os.path.exists(old):
            os.remove(old)
    knife = "'weapon': 'wpn_knife'" in m._gear_text()
    m.say("A0 knife worn", "PASS" if knife else "FAIL", m._gear_text())
    g0 = _gold()
    ok_b, b = m.call(s, "shop_buy", m.HERO["id"], "con_potion")
    yield 0.4
    m.say("A0 setup buy 2nd potion", "NOT RUN",
          "setup (shop is qa-town's): shop_buy con_potion -> %s; gold %s->%s; pack %s" % (b, g0, _gold(), _pack()))
    if not (yield from m.go_down()):
        m.say("A0 setup", "FAIL", "could not walk into the dungeon; stopped")
        return
    for eid in ("e02", "e03"):
        if not (yield from _open_door(eid)):
            m.say("A0 setup", "FAIL", "door %s did not open; stopped" % eid)
            return
    crawler = None
    for c in m.find_all("DDSceneCreature"):
        if _spot(c) == MESS_CRAWLER:
            crawler = c
    if crawler is None:
        m.say("A0 setup", "FAIL", "no creature at %s" % MESS_CRAWLER)
        return
    yield from _go_to(crawler, 300.0, "A0 walk to mess crawler")

    # A1 HOLD (run 1: hero stopped at the door frame, sight blocked; step into the room)
    off_s = m._log_offset()
    ok_in, msg_in = yield from _walk_to(crawler, 160.0)
    m.say("A1 setup step into the room", "PASS" if ok_in else "FAIL", msg_in)
    hunting = False
    waited = 0.0
    while waited < 40.0 and not hunting:
        _face(crawler.get_actor_location())
        hunting = yield from _wait_hunting(crawler, 2.0)
        waited += 2.0
    sight = [x[x.find("T007 sight"):] for x in _log_lines(off_s, "T007 sight %s" % MESS_CRAWLER)]
    seen = sum(1 for x in sight if "sees=1" in x)
    m.say("A1 crawler hunts on sight", "PASS" if hunting else "FAIL",
          "%s; hp %s; waited %.0f s; sight lines %d, sees=1 in %d; last %s"
          % (_state_text(crawler), _hp(), waited, len(sight), seen, sight[-1:] if sight else None))
    if not hunting:
        _face(crawler.get_actor_location())
        m.key("LeftMouseButton", 0.3)
        yield 1.5
        hunting = yield from _wait_hunting(crawler, 6.0)
        m.say("A1 setup blow to start the fight", "NOT RUN",
              "one swing so the fight starts (a blow alerts); hunting after %s; %s" % (hunting, _state_text(crawler)))
        if not hunting:
            return
    _heal()
    if not _alive("A1 hold"):
        return
    _face_away(crawler)
    yield 0.3
    moved = yield from _tap_w(1.5)
    m.say("A1 hold in fight", "PASS" if moved < 30.0 else "FAIL",
          "W taps 1.5 s moved %d cm (held if under 30); hp %s; %s" % (moved, _hp(), _state_text(crawler)))
    yield from m.shot_ui("qa_a2_hold")

    # C1 CRAWLER TALK (mon_1)
    tk, td = _talker_of(crawler, "mon_1")
    if tk is None:
        m.say("C1 crawler talk", "FAIL", "no mon_1 talker")
        return
    m.stand_at(tk, 200.0)
    m.say("C1 setup stand by talker", "NOT RUN", "teleport 200 cm from the mon_1 talker; script move")
    yield 0.4
    yield from _aim_focus(tk, "C1 aim at crawler talker")
    ok, demo, ev, prompt, pick = yield from _talk(tk, "ask for peace")
    words = _own_words("mon_1", demo)
    m.say("C1a crawler refuses peace in own words", "PASS" if (ok and words and all(k for _, _, k in words)) else "FAIL",
          "prompt '%s'; spoken %s; talk events %s" % (prompt, words, ev))
    yield from m.shot_ui("qa_a2_crawler_peace")
    p0 = _pack().get("con_potion", 0)
    ok, demo, ev, prompt, pick = yield from _talk(tk, "give a gift", "potion")
    words = _own_words("mon_1", demo)
    liked = any(k and "gift_liked" in k for _, _, k in words)
    m.say("C1b crawler gift in own words", "PASS" if (ok and ev and liked) else "FAIL",
          "pick '%s'; spoken %s; talk events %s; potions %s->%s; stage/score %s"
          % (pick, words, ev, p0, _pack().get("con_potion", 0), _stage("mon_1")))
    yield from m.shot_ui("qa_a2_crawler_gift")
    calmed = yield from _calmed_kept(crawler, 5.0)
    m.say("C1c crawler calmed by liked gift", "PASS" if calmed else "FAIL", _state_text(crawler))
    if calmed:
        _face_away(crawler)
        yield 0.3
        walked = yield from _tap_w(2.0)
        m.say("A2 walk after calm", "PASS" if walked > 100.0 else "FAIL", "W taps 2 s moved %d cm" % walked)

    # B SWINGS: hit and miss, log and on screen
    if not _alive("B swings"):
        return
    yield from _run_go(crawler, 150.0, "B back to crawler")
    off = m._log_offset()
    h_hit, h_miss, shots = [], [], []
    swings = 0
    for _ in range(14):
        if _dead(crawler) or not _alive("B swing %d" % (swings + 1)):
            break
        if m.dist2(crawler.get_actor_location(), m.pawn().get_actor_location()) > 180.0:
            yield from _run_go(crawler, 150.0, "B swing reach")
        _heal()
        _face(crawler)
        before = len(_log_lines(off, "DDEVENT"))
        m.key("LeftMouseButton", 0.3)
        swings += 1
        kind = None
        for _ in range(16):
            yield 0.1
            lines = _log_lines(off, "DDEVENT")[before:]
            if any(("DDEVENT hit %s hits" % HERO_NAME) in x for x in lines):
                kind = "hit"
                break
            if any(("DDEVENT miss %s swings at" % HERO_NAME) in x for x in lines):
                kind = "miss"
                break
        if kind and kind not in shots:
            m.cmd("dd.shot qa_a2_float_%s" % kind)
            shots.append(kind)
            yield 1.5
        else:
            yield 0.8
        lines = _log_lines(off, "DDEVENT")
        h_hit = [x for x in lines if ("DDEVENT hit %s hits" % HERO_NAME) in x]
        h_miss = [x for x in lines if ("DDEVENT miss %s swings at" % HERO_NAME) in x]
        if h_hit and h_miss and len(shots) == 2:
            break
    m.say("B1 hit and miss in log", "PASS" if (h_hit and h_miss) else "FAIL",
          "%d swings; hit lines %d, miss lines %d; first %s; %s"
          % (swings, len(h_hit), len(h_miss), [x[x.find("DDEVENT"):] for x in (h_hit[:1] + h_miss[:1])],
             _state_text(crawler)))
    folder = m._shot_folder()
    for kind in ("hit", "miss"):
        path = os.path.join(folder, "qa_a2_float_%s.png" % kind)
        waited = 0.0
        while not os.path.exists(path) and waited < 6.0:
            yield 0.5
            waited += 0.5
        m.say("B2 float shot %s" % kind, "PASS" if os.path.exists(path) else "FAIL",
              "%s taken within 0.1-1.6 s after the log line (float lasts 1.2 s); judge the PNG by eye" % path)

    # F1 FLEE from one enemy
    if _dead(crawler):
        m.say("F1 flee one", "NOT RUN", "the crawler died in the swings")
    elif not _hunting(crawler):
        yield from _wait_hunting(crawler, 4.0)
    if not _dead(crawler) and _hunting(crawler) and _alive("F1 flee one"):
        _heal()
        n_h = len(_hunters())
        hp0 = _hp()
        off2 = m._log_offset()
        m.key("X", 0.2)
        yield 2.5
        fl = _log_lines(off2, "You flee")
        mm = re.search(r"You flee! (\d+) free attack", " ".join(fl))
        n = int(mm.group(1)) if mm else None
        still = _hunting(crawler)
        m.say("F1 flee one enemy", "PASS" if (n is not None and n == n_h and not still and (_hp() or 0) > 0) else "FAIL",
              "hunters before %d; free attacks %s; hp %s->%s; crawler hunting after %s; line %s"
              % (n_h, n, hp0, _hp(), still, fl[-1:]))
        yield from m.shot_ui("qa_a2_flee_one")
    elif not _dead(crawler):
        m.say("F1 flee one", "NOT RUN", "the crawler is not hunting after the swings")

    # E1 GOLEM (mon_2): gift gold, then trade a potion
    if not _alive("E1 golem"):
        return
    golems = [c for c in _creatures_of("mon_2") if not _dead(c)]
    golem = m.nearest(golems, GOLEM_HOME) if golems else None
    if golem is None:
        m.say("E1 golem", "FAIL", "no live mon_2 creature; ids seen: %s"
              % sorted(set(str(m._monster_id(c)) for c in m.find_all("DDSceneCreature"))))
    else:
        tk, td = _talker_of(golem, "mon_2")
        m.stand_at(golem, 260.0)
        m.say("E1 setup teleport to golem", "NOT RUN", "teleport 260 cm from golem at spot %s; script move" % _spot(golem))
        yield 0.6
        if tk is None:
            m.say("E1 golem talk", "FAIL", "no mon_2 talker")
        else:
            m.stand_at(tk, 200.0)
            yield 0.4
            yield from _aim_focus(tk, "E1 aim at golem talker")
            st0 = _stage("mon_2")
            gold0 = _gold()
            ok_gb, bar = m.call(s, "talk_gift_bar", m.HERO["id"], "mon_2")
            ok, demo, ev, prompt, pick = yield from _talk(tk, "give a gift", "gold")
            words = _own_words("mon_2", demo)
            liked = any(k and "gift_liked" in k for _, _, k in words)
            m.say("E1a golem gold gift in own words", "PASS" if (ok and ev and liked) else "FAIL",
                  "gift bar %s; pick '%s'; spoken %s; events %s; gold %s->%s; stage/score %s->%s"
                  % (bar, pick, words, ev, gold0, _gold(), st0, _stage("mon_2")))
            yield from m.shot_ui("qa_a2_golem_gift")
            yield from _calmed_kept(golem, 4.0)
            ok_o, offer = m.call(s, "talk_offer", m.HERO["id"], "mon_2")
            m.say("E1 offer read", "PASS" if ok_o else "FAIL", "talk_offer -> %s; gold %s; pack %s"
                  % (offer, _gold(), _pack()))
            yield 0.3
            m.stand_at(tk, 200.0)
            yield 0.4
            yield from _aim_focus(tk, "E1 re-aim at golem talker")
            pk0, gd0 = _pack(), _gold()
            ok, demo, ev, prompt, pick = yield from _talk(tk, "offer a trade", "potion")
            words = _own_words("mon_2", demo)
            pk1, gd1 = _pack(), _gold()
            new_items = {k: v - pk0.get(k, 0) for k, v in pk1.items() if v > pk0.get(k, 0)}
            yes = [x for x in ev if "trade: yes" in x]
            paid = None
            mp = re.search(r"paid (\d+)", " ".join(yes))
            if mp:
                paid = int(mp.group(1))
            trade_words = any(k and ("result.trade" in k) for _, _, k in words)
            good = bool(ok and yes and new_items and pk1.get("con_potion", 0) == pk0.get("con_potion", 0) - 1
                        and paid is not None and gd0 - gd1 == paid and trade_words)
            m.say("E1b golem trade works", "PASS" if good else "FAIL",
                  "pick '%s'; events %s; spoken %s; potions %s->%s; new items %s; gold %s->%s (paid %s)"
                  % (pick, [x[x.find("DDEVENT"):] for x in ev], words, pk0.get("con_potion", 0),
                     pk1.get("con_potion", 0), new_items, gd0, gd1, paid))
            yield from m.shot_ui("qa_a2_golem_trade")

    # E2 WRAITH (mon_3) and F2 flee from two enemies
    if not _alive("E2 wraith"):
        return
    _heal()
    m.stand_at_point(WRAITH_MID, 0.0, 0.0)
    m.say("E2 setup teleport to ore lift", "NOT RUN", "teleport to (6650, 2400) between the two ore-lift wraiths")
    yield 0.6
    wraiths = [c for c in _creatures_of("mon_3") if not _dead(c)]
    wraith = m.nearest(wraiths, m.pawn().get_actor_location()) if wraiths else None
    if wraith is None:
        m.say("E2 wraith", "FAIL", "no live mon_3 creature")
    else:
        tk, td = _talker_of(wraith, "mon_3")
        if tk is None:
            m.say("E2 wraith talk", "FAIL", "no mon_3 talker")
        else:
            m.stand_at(tk, 200.0)
            yield 0.4
            yield from _aim_focus(tk, "E2 aim at wraith talker")
            ok, demo, ev, prompt, pick = yield from _talk(tk, "ask for peace")
            words = _own_words("mon_3", demo)
            m.say("E2a wraith refuses peace in own words",
                  "PASS" if (ok and words and all(k for _, _, k in words)) else "FAIL",
                  "prompt '%s'; spoken %s; events %s; stage/score %s" % (prompt, words, ev, _stage("mon_3")))
            yield from m.shot_ui("qa_a2_wraith_peace")
    # Wait for two or more hunters, healing.
    m.stand_at_point(WRAITH_MID, 0.0, 0.0)
    yield 0.3
    waited = 0.0
    while len(_hunters()) < 2 and waited < 15.0:
        _heal()
        yield 0.5
        waited += 0.5
    hs = _hunters()
    m.say("F2 two hunt the hero", "PASS" if len(hs) >= 2 else "FAIL",
          "hunters %d after %.1f s: %s" % (len(hs), waited, [(_spot(c), str(m._monster_id(c))) for c in hs]))
    if len(hs) >= 1 and _alive("F2 flee"):
        _heal()
        n_h = len(_hunters())
        hp0 = _hp()
        off3 = m._log_offset()
        m.key("X", 0.2)
        yield 2.5
        fl = _log_lines(off3, "You flee")
        mm = re.search(r"You flee! (\d+) free attack", " ".join(fl))
        n = int(mm.group(1)) if mm else None
        blows = [x[x.find("DDEVENT"):] for x in _log_lines(off3, "DDEVENT") if HERO_NAME in x and "Bryn hits" not in x]
        left = len(_hunters())
        m.say("F2 flee two enemies", "PASS" if (n is not None and n == n_h and n_h >= 2 and left == 0) else "FAIL",
              "hunters before %d; free attacks %s; hunters after %d; hp %s->%s; line %s; blow lines %s"
              % (n_h, n, left, hp0, _hp(), fl[-1:], blows[:4]))
        yield from m.shot_ui("qa_a2_flee_two")
    h = _hp()
    m.say("Z hero alive at end", "PASS" if (h or 0) > 0 else "FAIL", "hp %s; gold %s; pack %s" % (h, _gold(), _pack()))


STATE = m.run(_main, limit=1200.0, results=RESULTS)
