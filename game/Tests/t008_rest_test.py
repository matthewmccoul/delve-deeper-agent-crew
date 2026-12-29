"""t008_rest_test.py: T008 piece dungeon-rest (sw-rest-ambush). A broken dungeon rest starts a fight.

One hero (warrior "Ada"), taken from town into the dungeon. The hero is walked from the mine mouth into
the mine (the room lies south, yaw 180, as in t008_minimap_test.py). The script then rests in the dungeon
(Z, then Yes) until an ambush places creatures (DDAmbush.cpp "[T008 ambush] ... into hero room" line), up
to ATTEMPTS rests. A rest that is not ambushed advances a day and is fine; the script heals the hero before
each rest, so a fight is never started by the rest itself. A "[T008 ambush]" diagnostic that says the hero
is not in a room makes the script walk a little further in before the next rest.

After an ambush, the cases are:
 1. Placed: 1 to 3 creatures from the same kind (the hero's room kind, or the nearest room's kind), alive,
    each 4 to 6 m (400 to 600 cm, 2D) from the hero.
 2. Hunting: at least one of them is awake and hunting the hero (DDSceneCreature::IsHunting) within 12 s.
 3. Attack: the hero is hit (HP falls) or a creature plays an attack clip within 20 s.
One picture: the scene right after the creatures start hunting, with the creatures visible.

Rule notes (not tested here): a placed creature is ordinary (normal XP and loot, same path as a blow), and it
is gone when the level is loaded again (it is not in FigureSpots). Neither is run in this script: NOT RUN.
The walls in the test setting are 1/8 height; the rule is checked at full reference height.

Run from the crew folder:
    orchestration/unreal_test.sh t008_rest_test.py
Rows go to t008_rest_test_results.txt in the Screenshots/T008 folder.
"""

import math
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

ATTEMPTS = 20        # dungeon rests tried until an ambush (the chance is a PROPOSAL 25 %, DDRules DungeonAmbushPct)
NEAR_MIN = 400.0     # cm, 4 m (PROPOSAL, DDAmbush.cpp MinDistCm)
NEAR_MAX = 600.0     # cm, 6 m (PROPOSAL, DDAmbush.cpp MaxDistCm)
MAX_CREATURES = 3    # the brief: three creatures at most
TAG = "[T008 ambush]"
PLACED = "into hero room"   # the DDAmbush.cpp line that says creatures were placed (not a diagnostic)
NOT_IN_ROOM = "not in a room"
PREFIX = "amb_"      # the spot id of an ambush creature (DDAmbush.cpp UniqueId "amb_<model>_<serial>_<index>")
ROOM_STEP_CM = 2 * 800.0   # the mine mouth is cell 7,0; two cells in +Y is cell 7,2, inside the entry hall
                           # (800 cm cells, ddsq::Pitch; the same step t008_minimap_test.py uses)
HUNT_WAIT = 12.0     # seconds to wait for a creature to start hunting
HIT_WAIT = 20.0      # seconds to watch for the hero to be hit or a creature to attack


def _hero():
    return m._hero_now() or {}


def _in_dungeon():
    return "DUNGEON" in str(_hero().get("place", "")).upper()


def _is_placed(line):
    return PLACED in line


def _ambush_creatures():
    """The live-or-dead creatures whose spot id starts with PREFIX (the ones the ambush made)."""
    out = []
    for c in m.find_all("DDSceneCreature"):
        sid = str(m.ret(m.call(c, "get_spot_id")) or "")
        if sid.startswith(PREFIX):
            out.append(c)
    return out


def _loc(obj):
    v = obj.get_actor_location()
    return "(%d, %d, %d)" % (round(v.x), round(v.y), round(v.z))


def _to_room(why):
    """Move the hero from the mine mouth into the entry hall (cell 7,2), a test setting like t008_minimap_test.py.
    Returns the place text after the move, or None when there is no pawn."""
    p = m.pawn()
    if p is None:
        return None
    before = _loc(p)
    v = p.get_actor_location()
    p.set_actor_location(unreal.Vector(v.x, v.y + ROOM_STEP_CM, v.z), False, False)
    yield 0.6
    print("[T008 rest] %s: pawn %s -> %s; place %s" % (why, before, _loc(p), _hero().get("place")))
    return _hero().get("place")


def _measure_now():
    """2D distances (cm, rounded) from the hero to each ambush creature, read at this moment, and the creatures."""
    p = m.pawn()
    cs = _ambush_creatures()
    if p is None:
        return [], cs
    return [round(m.dist2(c.get_actor_location(), p.get_actor_location())) for c in cs], cs


def _face(target):
    """Turn the camera (controller yaw) toward a creature, so the picture shows it. Test setting only."""
    p = m.pawn()
    c = m.controller()
    if p is None or c is None or target is None:
        return False
    pl = p.get_actor_location()
    tl = target.get_actor_location()
    yaw = math.degrees(math.atan2(tl.y - pl.y, tl.x - pl.x))
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return True


def rest_once():
    """One dungeon rest: heal, press Z, press Yes, and close the page if no ambush came.
    The distances are read as soon as the ambush log lines appear, before the creatures can walk.
    Returns (ambush log lines, day before, day after, distances at placement, creatures at placement)."""
    m.call(m.store(), "heal_character", m.HERO["id"], 999)
    yield 0.5
    d0 = _hero().get("day")
    off = m._log_offset()
    m.key("Z", 0.2)
    yield 1.0
    m.click("Yes")
    lines = []
    waited = 0.0
    while waited < 3.0:
        yield 0.25
        waited += 0.25
        lines = m._log_since(off, TAG)
        if lines:
            break
    dists, cs = _measure_now()
    if not lines:
        m.click("Continue")
        yield 0.8
    d1 = _hero().get("day")
    return lines, d0, d1, dists, cs


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    went = yield from m.go_down()
    yield 3.0                                  # let the dungeon's things load
    if not went:
        m.say("enter dungeon", "FAIL", "could not walk into the dungeon from town")
        return
    yield from m.read_hero()
    place = yield from _to_room("first")       # from the mine mouth into the entry hall
    if place is None or "DUNGEON" not in str(place).upper():
        m.say("enter the room", "FAIL", "after the move the place reads %s (not DUNGEON)" % place)
        return

    placed = []
    diag = []
    tries = 0
    days_up = 0
    near_at_place = []
    cs_at_place = []
    for n in range(ATTEMPTS):
        tries = n + 1
        lines, d0, d1, dists, cs = yield from rest_once()
        if d0 is not None and d1 is not None and d1 > d0:
            days_up += 1
        placed = [l for l in lines if _is_placed(l)]
        if placed:
            near_at_place, cs_at_place = dists, cs
            break
        if lines:
            diag = lines
            if any(NOT_IN_ROOM in l for l in lines):
                yield from _to_room("nudge after rest %d" % tries)   # still outside a room: one more step in
    if not placed:
        p = m.pawn()
        where = _loc(p) if p is not None else "no pawn"
        last = " | ".join(diag)[:300] if diag else "no ambush line at all"
        m.say("ambush after dungeon rest", "FAIL",
              "no creatures placed in %d dungeon rests (%d advanced the day); hero at %s; last diagnostic: %s"
              % (tries, days_up, where, last))
        return
    m.say("ambush after dungeon rest", "PASS",
          "ambush on rest %d: %s" % (tries, " | ".join(placed)[:300]))

    # Read at placement, before any time passes (rest_once measured them as the log line appeared).
    p = m.pawn()
    if p is None:
        m.say("creatures placed", "FAIL", "no pawn in the level")
        return
    cs = cs_at_place
    ids = sorted(set(str(m.ret(m.call(c, "get_monster_id")) or "") for c in cs))
    dists = near_at_place
    dead = [c for c in cs if m.ret(m.call(c, "is_dead")) is True]
    count_ok = 1 <= len(cs) <= MAX_CREATURES
    kind_ok = len(ids) == 1
    near_ok = bool(dists) and all(NEAR_MIN <= d <= NEAR_MAX for d in dists)
    placed_ok = count_ok and kind_ok and near_ok and not dead
    m.say("creatures placed", "PASS" if placed_ok else "FAIL",
          "%d creature(s), kind %s, 2D distance from hero %s cm (rule %d-%d), dead %d"
          % (len(cs), ids, dists, NEAR_MIN, NEAR_MAX, len(dead)))
    if not cs:
        return

    hp0 = _hero().get("hp")
    hunting = False
    waited = 0.0
    while waited < HUNT_WAIT:
        if any(m.ret(m.call(c, "is_hunting")) is True for c in cs):
            hunting = True
            break
        yield 0.5
        waited += 0.5
    m.say("creatures hunting", "PASS" if hunting else "FAIL",
          "hunting=%s after %.1f s (hero hp at start %s)" % (hunting, waited, hp0))

    # One picture: the creatures are awake and hunting, and the hero is still in the room.
    # The camera turns to the nearest creature first, so the picture shows it (the room's view otherwise
    # faces the door and the creatures are behind the hero).
    if cs and dists:
        nearest = cs[dists.index(min(dists))]
        turned = _face(nearest)
        print("[T008 rest] camera turned to nearest creature: %s" % turned)
        yield 0.6
    yield from m.take_picture("ambush")

    hit = False
    attack_seen = False
    waited = 0.0
    while waited < HIT_WAIT:
        hp = _hero().get("hp")
        if hp0 is not None and hp is not None and hp < hp0:
            hit = True
        for c in cs:
            clip = str(m.ret(m.call(c, "current_clip_name")) or "").lower()
            if "attack" in clip:
                attack_seen = True
        if hit or attack_seen:
            break
        yield 0.5
        waited += 0.5
    attacks = hit or attack_seen
    m.say("creatures attack", "PASS" if (hunting and attacks) else "FAIL",
          "hit=%s attack clip=%s after %.1f s; hero hp %s -> %s"
          % (hit, attack_seen, waited, hp0, _hero().get("hp")))

    ok = placed_ok and hunting and attacks
    m.say("summary", "PASS" if ok else "FAIL",
          "placed=%s hunting=%s attacks=%s; rests tried %d; fight, XP, loot and the reload rule NOT RUN here"
          % (placed_ok, hunting, attacks, tries))


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_rest_test_results.txt")
