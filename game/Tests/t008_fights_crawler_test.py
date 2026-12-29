"""T008 fights (Software Engineer, brief T008-sw-fights): a new warrior fights the mess-hall crawler three times,
each time from a fresh start.

Each fight: a new game and a new warrior in town (standard buy: STR 13, DEX 9, CON 14, INT/WIS/CHA 9; 27 points,
legal; 16 HP), the knife worn (already in the start kit), the dungeon doorway from town, doors e02 (town_entrance -> entry_hall)
and e03 (entry_hall -> mess_hall), then the crawler fig_enc_mess_1_1 (spot at 4950,1750) fought with dd_moves.fight_until_done.
Between fights the hero walks back out through the town doorway (dd_moves.go_up), so the dungeon level
reloads fresh and the crawler is alive again.

SETUP, not game checks: the seed differs per fight (7101, 7102, 7103); nothing is healed during a fight.
Rows: Saved/Screenshots/T008/t008_fights_crawler_results.txt.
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

RESULTS = "t008_fights_crawler_results.txt"
MESS_CRAWLER = "fig_enc_mess_1_1"
PAIRS = {"e02": ("town_entrance", "entry_hall"), "e03": ("entry_hall", "mess_hall")}
STANDARD_HP = 16


def _run(fn, label=None, retry=False):
    """Run a dd_moves call whether it is a plain function or a generator; return its value.

    A Python exception inside the step is written as a FAIL row naming the step, with the last traceback
    lines and the doorways seen (diagnosis for the run ending "DDSceneDoorway: ObjectInstance is null",
    2026-12-25). With retry=True the step is run once more after 2 s; the retry is a test move, and its row says so."""
    name = label or getattr(fn, "__name__", "step")
    for attempt in (1, 2):
        try:
            r = fn()
            if hasattr(r, "send"):
                r = yield from r
            return r
        except Exception as e:  # noqa: BLE001 - diagnosis: report the step and keep the run going
            import traceback
            tail = " | ".join(traceback.format_exc().strip().splitlines()[-4:])
            try:
                doors = m._doorway_list()
            except Exception as e2:  # noqa: BLE001
                doors = "doorway list failed: %s" % e2
            m.say("%s attempt %d" % (name, attempt), "FAIL",
                  "exception: %s | %s | doorways: %s" % (e, tail, doors))
            if not (retry and attempt == 1):
                return None
            yield 2.0
            m.say("%s retry" % name, "NOT RUN", "retrying the same step once (a test move, not a game check)")
    return None


def _stats_standard():
    """A legal point-buy (27 points, human range 6-15) that gives a warrior 16 HP:
    warrior HP = 14 + floor((CON-10)/2); CON 14 gives +2. Cost: 7+3+8+3+3+3 = 27.
    (The earlier STR 15 / CON 15 buy costs 31 and the game refuses it.)"""
    s = unreal.DDStats()
    for k, v in (("str", 13), ("dex", 9), ("con", 14), ("int", 9), ("wis", 9), ("cha", 9)):
        s.set_editor_property(k, v)
    return s


def _hp():
    h = m._hero_now()
    return h["hp"] if h else None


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


def _face(t):
    p = m.pawn().get_actor_location()
    yaw = math.degrees(math.atan2(t.y - p.y, t.x - p.x))
    m.controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))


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
        # The floor doors may still be spawning after the walk into the dungeon: wait a little.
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


def _start(n):
    """A new game and a new warrior with the standard buy, in town. Returns True when the hero exists."""
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    tag = "start fight %d" % n
    if s is None:
        m.say(tag, "FAIL", "no DDGameStore after 20 s")
        return False
    ok_g, gid = m.call(s, "new_game", "T008 fights %d" % n)
    ok_c, cid = m.call(s, "new_character", "Kel", "f", m._look(),
                       unreal.DDAlign.NEUTRAL, "warrior", _stats_standard())
    why = cid  # when ok_c is False this is the reason text from m.call
    cid = m._unpack(cid) if ok_c else None
    yield 0.6
    if not ok_c or not m._valid_id(cid):
        m.say(tag, "FAIL", "new_character: %s (ok=%s, game_store=%s)" % (why, ok_c, gid))
        return False
    m.HERO["id"], m.HERO["name"] = cid, "Kel"
    yield 0.4
    placed, pmsg = m.apply_active()
    yield 0.6
    if not placed:
        m.say(tag, "FAIL", "debug_apply_active_character: %s" % pmsg)
        return False
    m.say(tag, "PASS", "warrior Kel id=%s game=%s standard buy; hp at start %s (expected %d)"
          % (cid, gid, _hp(), STANDARD_HP))
    yield from _run(m.read_hero)
    return True


def _knife():
    """Wear the knife. The start kit already has a knife worn (rules.json start gear), so do nothing then;
    otherwise buy one in town if the pack has none, and wear it. Returns True when a knife is worn."""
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
    health_left = []
    for n in (1, 2, 3):
        if n > 1:
            back = yield from _run(m.go_up, "go_up before fight %d" % n, retry=True)
            if not back:
                # A walk back fails if the hero died in the last fight. Reload the town level by script instead,
                # so the next fight still starts fresh. This is a script move, not a game check.
                try:
                    unreal.GameplayStatics.open_level(m.world(), "/Game/Maps/TownLevel")
                    m.say("reload town fight %d" % n, "NOT RUN",
                          "walk back failed; reloaded TownLevel by script (a test move, not a game check)")
                except Exception as e:  # noqa: BLE001 - report and stop
                    m.say("reload town fight %d" % n, "FAIL", "could not reload TownLevel: %s" % e)
                    return
                yield 6.0
        started = yield from _start(n)
        if not started:
            return
        worn = yield from _knife()
        if not worn:
            m.say("fight %d" % n, "FAIL", "could not wear a knife; stopped")
            return
        m.call(m.store(), "set_seed", 7100 + n)
        ok = yield from _run(m.go_down, "go_down fight %d" % n)
        if not ok:
            m.say("fight %d" % n, "FAIL", "could not walk into the dungeon; stopped")
            return
        for eid in ("e02", "e03"):
            opened = yield from _open_door(eid)
            if not opened:
                m.say("fight %d" % n, "FAIL", "door %s did not open; stopped" % eid)
                return
        crawler = _mess_crawler()
        if crawler is None:
            m.say("fight %d" % n, "FAIL", "no creature with spot %s in the dungeon" % MESS_CRAWLER)
            return
        yield from _go_to(crawler, 300.0, "mess crawler %d" % n)
        fought = yield from m.fight_until_done(crawler, limit=60.0)
        left = _hp()
        health_left.append(left)
        m.say("fight %d health left" % n, "PASS" if fought else "FAIL",
              "%s of %d after fight %d (PASS = crawler fell; FAIL = hero fell or time ran out)"
              % (left, STANDARD_HP, n))
    m.say("fights summary", "PASS" if len(health_left) == 3 else "FAIL",
          "health left after fights 1, 2, 3: %s" % health_left)


STATE = m.run(_main, limit=1800.0, results=RESULTS)
