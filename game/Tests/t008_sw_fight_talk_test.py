"""T008 sw-fight-talk (Software Engineer, brief T008-sw-fight-talk): one warrior, one mess-hall crawler, one run.

Checks, in order (flee-rules.md section 1 and the brief):
  1. The crawler hunts the hero (is_hunting), with no blow from the hero yet.
  2. HELD: while it hunts, W taps do not move the hero (the Move gate blocks it during a fight).
  3. TALK: the crawler starts HOSTILE, so 'Ask for peace' is refused by design (talk-rules.md section 1:
     peace needs threatening). The talk that works before the first blow is a liked gift: the start pack's
     healing potion ('potion' is in the crawler's likes). A liked gift at hostile stops the creature for this
     encounter and sends it home (talk-rules.md section 3). Check: DDEVENT talk line with a gift, crawler calm.
  4. WALK: after the calm, W taps move the hero (more than 100 cm).
  5. SWINGS: the hero walks back and swings; the log shows the hero's own 'hit' and 'miss' lines
     (DDEVENT hit Kel hits ..., DDEVENT miss Kel swings at ...). The first blow makes the crawler hunt again.
  6. FLEE: X while the crawler hunts takes one free attack ("You flee! 1 free attack ...") and the crawler goes home.
  7. WALK after the flee.

Every step first checks that the hero is alive. A dead hero is a FAIL, and the run stops there.
SETUP, not game checks: the walks and the aim at the talker may teleport the hero; each teleport has its own
NOT RUN row. Rows: Saved/Screenshots/T008/t008_sw_fight_talk_results.txt.
"""
import math
import os
import re
import sys

import unreal

try:
    import dd_moves as m
except ImportError:  # the editor's Python may not have Tests/ on its path
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

RESULTS = "t008_sw_fight_talk_results.txt"
MESS_CRAWLER = "fig_enc_mess_1_1"
PAIRS = {"e02": ("town_entrance", "entry_hall"), "e03": ("entry_hall", "mess_hall")}
STANDARD_HP = 16
SEED = 7201
HERO_NAME = "Kel"


def _hp():
    h = m._hero_now()
    return h["hp"] if h else None


def _heal():
    """SETUP, not a game check: the crawler hits; keep the hero up with plenty of HP before each step."""
    m.call(m.store(), "heal_character", m.HERO["id"], 99)


def _alive(step):
    """True when the hero is up. A downed hero is a FAIL row for this step; the run stops."""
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
    """A location from either an actor (has get_actor_location) or a location vector."""
    return t.get_actor_location() if hasattr(t, "get_actor_location") else t


def _face(t):
    p = m.pawn().get_actor_location()
    t = _where(t)
    yaw = math.degrees(math.atan2(t.y - p.y, t.x - p.x))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))


def _face_away(t):
    """Turn the hero's view away from t, so a W that is not blocked would clearly move the hero away."""
    p = m.pawn().get_actor_location()
    t = _where(t)
    yaw = math.degrees(math.atan2(p.y - t.y, p.x - t.x))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))


def _aim_at(t):
    """Turn the hero's view (yaw AND pitch) to the 3D aim point the game's focus uses for t, so the focus window can take it.
    The focus judges the angle to GetLookAimPoint (a talker has no mesh, so its aim is its creature's body, see DDTalker.cpp).
    The eye is taken from GetPawnViewLocation when the game gives it, else pawn z + 110 cm. Returns (pitch, eye_source)."""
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
        eye_z, src = eye.z, "GetPawnViewLocation"
    else:
        eye_z, src = p.z + 110.0, "pawn z + 110 (fallback)"
    dx, dy = a.x - p.x, a.y - p.y
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(a.z - eye_z, max(math.hypot(dx, dy), 1.0)))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    return pitch, src


def _walk_to(obj, stop):
    """Walk on foot toward obj until it is within stop cm (xy). Returns (ok, text)."""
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
    """On foot first. If the walk fails, a labelled teleport so the play goes on (NOT RUN for that walk)."""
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


def _open_door(eid):
    """Walk to the floor door with this id and press E until its leaf turns. Returns True when it opened."""
    label = "door " + eid
    door = _door_for(eid)
    waited = 0.0
    while door is None and waited < 8.0:
        yield 0.5
        waited += 0.5
        door = _door_for(eid)
    if door is None:
        seen = [_door_id(d) for d in m.find_all("DDFloorDoor")]
        m.say(label, "FAIL", "no floor door matches %s; %d floor doors seen, ids: %s"
              % (eid, len(seen), ", ".join(seen[:12]) or "none"))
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


def _mess_crawler():
    for c in m.find_all("DDSceneCreature"):
        if str(m.ret(m.call(c, "get_spot_id"))) == MESS_CRAWLER:
            return c
    return None


def _hunting(c):
    return m.ret(m.call(c, "is_hunting")) is True


def _dead(c):
    return m.ret(m.call(c, "is_dead")) is True


def _state_text(c):
    return "hunting=%s dead=%s talk_stopped=%s hostile=%s clip=%s" % (
        m.ret(m.call(c, "is_hunting")), m.ret(m.call(c, "is_dead")), m.ret(m.call(c, "is_talk_stopped")),
        m.ret(m.call(c, "is_hostile")), m.ret(m.call(c, "current_clip_name")))


def _tap_w(secs):
    """Walk forward by short W taps (0.5 s each) for about secs in total. Returns how far the hero moved (cm).
    Short taps, not one long hold: the 0.6 s taps of _walk_to are the form that moved the hero in the editor."""
    p0 = m.pawn().get_actor_location()
    for _ in range(max(1, int(round(secs / 0.5)))):
        m.key("W", 0.5)
        yield 0.6
    p1 = m.pawn().get_actor_location()
    return m.dist2(p0, p1)


def _wait_hunting(c, limit=12.0):
    waited = 0.0
    while waited < limit:
        if _hunting(c):
            return True
        yield 0.5
        waited += 0.5
    return _hunting(c)


def _calmed(c, limit=5.0):
    waited = 0.0
    while waited < limit:
        if not _hunting(c):
            return True
        yield 0.5
        waited += 0.5
    return not _hunting(c)


def _calmed_kept(c, limit=5.0):
    """Like _calmed, but tops the hero up by script every half second, so the crawler's blows do not end the test."""
    waited = 0.0
    while waited < limit:
        if not _hunting(c):
            return True
        _heal()
        yield 0.5
        waited += 0.5
    return not _hunting(c)


def _talker_of(c):
    """The talker of this creature's group (npc id mon_1 for the crawler) nearest to the creature."""
    best, bd = None, None
    cpos = c.get_actor_location()
    for t in m.find_all("DDTalker"):
        nid = str(m.ret(m.call(t, "get_npc_id")) or "")
        if "mon_1" not in nid.lower():
            continue
        d = m.dist2(t.get_actor_location(), cpos)
        if bd is None or d < bd:
            best, bd = t, d
    return best, bd


def _focus_name():
    """The name of what the hero has in focus (GetFocus on the pawn). R and E act only on the focus."""
    ok_f, f = m.call(m.pawn(), "GetFocus")
    if not ok_f or f is None:
        return "none"
    try:
        return str(f.get_name())
    except Exception:
        return str(f)


def _talk_pick(tk, n, phrase, item_word=None):
    """Cycle the talker's prompt with R until the phrase shows, then press E. True when a DDEVENT talk line was written.
    phrase is lower case, e.g. 'give a gift' (the crawler is hostile: peace is refused, a liked gift is not).
    A gift opens a pick list first (the pack items, then Gold, then Back): item_word (lower case, e.g. 'potion')
    is cycled with R to, then E picks that row. R and E act on the hero's focus only, so the talker must be the
    focus first (step 3 turns the hero to it)."""
    _heal()
    shown = None
    for _ in range(6):
        _heal()
        ok_p, shown = m.call(tk, "get_prompt_text")
        if not ok_p or phrase in str(shown).lower():
            break
        m.key("R", 0.2)
        yield 0.4
    if phrase not in str(shown).lower():
        m.say("talk try %d" % n, "FAIL", "prompt never showed '%s' (last: %s); focus was %s"
              % (phrase, shown, _focus_name()))
        return False
    off = m._log_offset()
    m.key("E", 0.2)
    yield 1.2
    pick_shown = None
    if item_word:
        for _ in range(8):
            ok_p, pick_shown = m.call(tk, "get_prompt_text")
            if ok_p and item_word in str(pick_shown).lower():
                break
            m.key("R", 0.2)
            yield 0.4
        if item_word not in str(pick_shown).lower():
            m.say("talk try %d" % n, "FAIL", "pick list never showed '%s' (last: %s); focus was %s"
                  % (item_word, pick_shown, _focus_name()))
            return False
        m.key("E", 0.2)
        yield 1.8
    ev = m._log_since(off, "DDEVENT talk")
    m.say("talk try %d" % n, "PASS" if ev else "FAIL",
          "E on '%s' (prompt: %s); pick: %s; talk lines: %s"
          % (phrase, shown, pick_shown or "none", ev[-2:] or "none"))
    return bool(ev)


def _start():
    """A new game and a new warrior with the standard buy, in town. Returns True when the hero exists."""
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    if s is None:
        m.say("start fight", "FAIL", "no DDGameStore after 20 s")
        return False
    ok_g, gid = m.call(s, "new_game", "T008 sw-fight-talk")
    ok_c, cid = m.call(s, "new_character", HERO_NAME, "f", m._look(),
                       unreal.DDAlign.NEUTRAL, "warrior", m._stats("warrior"))
    why = cid
    cid = m._unpack(cid) if ok_c else None
    yield 0.6
    if not ok_c or not m._valid_id(cid):
        m.say("start fight", "FAIL", "new_character: %s (ok=%s, game_store=%s)" % (why, ok_c, gid))
        return False
    m.HERO["id"], m.HERO["name"] = cid, HERO_NAME
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        m.say("start fight", "FAIL", "debug_apply_active_character: %s" % pmsg)
        return False
    m.say("start fight", "PASS", "warrior %s id=%s game=%s standard buy; hp at start %s (expected %d)"
          % (HERO_NAME, cid, gid, _hp(), STANDARD_HP))
    yield from m.read_hero()
    return True


def _knife():
    """The start kit already wears a knife (rules.json start gear). Otherwise buy one and wear it."""
    if "'weapon': 'wpn_knife'" in m._gear_text():
        m.say("knife", "PASS", "knife already worn from the start kit; no purchase")
        return True
    idx = m.pack_index_of("wpn_knife")
    if idx is None:
        ok = yield from m.buy_item("wpn_knife")
        if not ok:
            return False
        idx = m.pack_index_of("wpn_knife")
    if idx is None:
        m.say("knife", "FAIL", "no knife in the pack")
        return False
    ok = yield from m.wear_item(idx)
    return ok


def _main():
    started = yield from _start()
    if not started:
        return
    worn = yield from _knife()
    if not worn:
        m.say("setup", "FAIL", "could not wear a knife; stopped")
        return
    m.call(m.store(), "set_seed", SEED)
    went = yield from m.go_down()
    if not went:
        m.say("setup", "FAIL", "could not walk into the dungeon; stopped")
        return
    for eid in ("e02", "e03"):
        opened = yield from _open_door(eid)
        if not opened:
            m.say("setup", "FAIL", "door %s did not open; stopped" % eid)
            return
    crawler = _mess_crawler()
    if crawler is None:
        m.say("setup", "FAIL", "no creature with spot %s in the dungeon" % MESS_CRAWLER)
        return
    yield from _go_to(crawler, 300.0, "mess crawler")

    # 1. The crawler hunts the hero, with no blow struck yet.
    hunting = yield from _wait_hunting(crawler, 12.0)
    m.say("1 crawler hunts", "PASS" if hunting else "FAIL",
          "%s; hero hp %s; no blow struck by the hero yet" % (_state_text(crawler), _hp()))
    if not hunting:
        m.say("END early", "FAIL", "the crawler never hunted; the held, talk and flee checks did not run")
        return

    # 2. Held: W taps must not move the hero while the crawler hunts (Move gate, bFightOn).
    _heal()
    if not _alive("2 held while hunting"):
        return
    _face_away(crawler)
    yield 0.3
    moved = yield from _tap_w(1.5)
    m.say("2 held while hunting", "PASS" if moved < 30.0 and _hp() > 0 else "FAIL",
          "W taps for 1.5 s moved the hero %d cm (held if under 30); hp %s; %s"
          % (moved, _hp(), _state_text(crawler)))
    yield from m.shot_ui("sw_fight_held")

    # 3. Talk: the crawler is hostile, so offer a liked gift (the start pack's healing potion) before any blow.
    _heal()
    if not _alive("3 talk"):
        return
    tk, td = _talker_of(crawler)
    if tk is None:
        m.say("3 talk", "FAIL", "no DDTalker with npc id mon_1 in the level")
        return
    m.say("3 talker", "PASS", "nearest mon_1 talker %s, %d cm from the crawler" % (tk.get_name(), td or -1))
    m.stand_at(tk, 200.0)
    yield 0.4
    # Turn the hero's view to the talker until the game's focus is the talker (R and E act on the focus only).
    focused = False
    pitch_used, eye_src = 0.0, "none"
    for _ in range(4):
        pitch_used, eye_src = _aim_at(tk)
        yield 0.5
        if _focus_name() == str(tk.get_name()):
            focused = True
            break
    ok_ap, tprompt = m.call(tk, "get_prompt_text")
    ok_fp, fprompt = m.call(m.pawn(), "GetFocus")
    fp_text = ""
    if ok_fp and fprompt is not None:
        ok_t, fp_text = m.call(fprompt, "get_prompt_text")
        fp_text = str(fp_text) if ok_t else ""
    m.say("3 aim at talker", "PASS" if focused else "FAIL",
          "hero aimed at the talker's aim point (script teleport beside it first, setup only); pitch %.1f, eye from %s; "
          "focus is %s (prompt '%s'), talker is %s (prompt '%s')"
          % (pitch_used, eye_src, _focus_name(), fp_text, tk.get_name(), tprompt))
    yield from m.shot_ui("sw_fight_talker_focus")
    gave = yield from _talk_pick(tk, 1, "give a gift", item_word="potion")
    yield 0.6
    calmed = gave and (yield from _calmed_kept(crawler, 5.0))
    m.say("3 gift calms the crawler", "PASS" if calmed else "FAIL",
          "gift line written: %s; %s; hp %s" % (gave, _state_text(crawler), _hp()))
    if not calmed:
        yield from m.shot_ui("sw_fight_not_calmed")
        m.say("END early", "FAIL", "the crawler did not calm; the walk, swing and flee checks did not run")
        return
    yield from m.shot_ui("sw_fight_calm")

    # 4. Walk after the calm (a control: W must move the hero now).
    _face_away(crawler)
    yield 0.3
    walked = yield from _tap_w(2.0)
    m.say("4 walk after calm", "PASS" if walked > 100.0 else "FAIL",
          "W taps for 2 s moved the hero %d cm; hp %s; %s" % (walked, _hp(), _state_text(crawler)))

    # 5. Swings: walk back, then swing. The log offset is taken just before the first swing.
    yield from _run_go(crawler, 150.0, "back to crawler")
    off = m._log_offset()
    swings = 0
    h_hit, h_miss = [], []
    for _ in range(10):
        if _dead(crawler) or _hp() is None or _hp() <= 0:
            break
        if m.dist2(crawler.get_actor_location(), m.pawn().get_actor_location()) > 180.0:
            yield from _run_go(crawler, 150.0, "swing reach")
        _heal()
        m.key("LeftMouseButton", 0.3)
        swings += 1
        yield 1.1
        if swings == 1:
            yield from m.shot_ui("sw_fight_swing")
        lines = m._log_since(off, "DDEVENT")
        h_hit = [x for x in lines if "DDEVENT hit %s hits" % HERO_NAME in x]
        h_miss = [x for x in lines if "DDEVENT miss %s swings at" % HERO_NAME in x]
        if h_hit and h_miss:
            break
    lines = m._log_since(off, "DDEVENT")
    m.say("5 swings show hit and miss", "PASS" if (h_hit and h_miss) else "FAIL",
          "%d swings; hero hit lines %d, hero miss lines %d; first: %s; %s; hp %s"
          % (swings, len(h_hit), len(h_miss), (h_hit + h_miss)[:2] or "none", _state_text(crawler), _hp()))
    if _dead(crawler):
        m.say("6 flee", "NOT RUN", "the crawler died in the swings; no hunt left to flee from")
        return
    if not _hunting(crawler):
        m.say("6 flee", "NOT RUN", "the crawler is not hunting after the swings; no fight to flee from")
        return
    if not _alive("6 flee"):
        return

    # 6. Flee with X: one free attack, then the crawler goes home.
    _heal()
    hp0 = _hp()
    off2 = m._log_offset()
    m.key("X", 0.2)
    yield 2.5
    flee_lines = m._log_since(off2, "You flee")
    hp1 = _hp()
    one_free = any("1 free attack" in x for x in flee_lines)
    still = _hunting(crawler)
    m.say("6 flee with X", "PASS" if (flee_lines and one_free and not still and (hp1 or 0) > 0) else "FAIL",
          "hp %s->%s; free attack line: %s; crawler hunting after flee=%s"
          % (hp0, hp1, flee_lines[-1:] or "none", still))
    yield from m.shot_ui("sw_fight_flee")

    # 7. Walk after the flee.
    if not _alive("7 walk after flee"):
        return
    _face_away(crawler)
    yield 0.3
    walked2 = yield from _tap_w(2.0)
    m.say("7 walk after flee", "PASS" if walked2 > 100.0 else "FAIL",
          "W taps for 2 s moved the hero %d cm; hp %s" % (walked2, _hp()))


def _run_go(obj, stop, label):
    """Wrapper so _go_to can be yielded from inside a loop."""
    return (yield from _go_to(obj, stop, label))


STATE = m.run(_main, limit=900.0, results=RESULTS)
