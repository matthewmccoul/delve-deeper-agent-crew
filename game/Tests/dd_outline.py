"""dd_outline.py: T008 piece target-outline (sw-outline-3).

The target the hero is looking at (its focus) gets a 2 px Torch amber outline (style guide U2).
Pictures, one each, with the focus the game reports written beside each one:
  outline_person  Hobb Teague (DDTalker) in town, 150 cm away, the hero turned to face him.
  outline_chest   the nearest chest in the dungeon, 150 cm away, facing it and looking down at it from the
                  hero's eye (pitch from EYE_CM to a point CHEST_AIM_CM above the chest), as a player would.
  outline_door    the nearest plain floor door (DDFloorDoor, via dd_moves.find_door), with its Door marker as the
                  E target: the hero stands 150 cm from the marker, facing it, and the outline frames the door.
  outline_none    the chest again, 600 cm away, facing it: nothing in focus, so no outline.

Each picture tries up to 8 stand points (the best ones first) and keeps the first where the game's own focus is the
named target (or None for outline_none). So a wall between the stand and the target, or another interactable near
the stand, is found by the game's focus, not guessed here. Every focus row is a PASS or a FAIL: a FAIL is a finding,
not a script error; the picture is taken either way. Whether each outline is the right size, colour and place is
judged by reading the PNG, not by this script. Heals the hero before each step (monsters).
Rows: Saved/Screenshots/T008/dd_outline_results.txt.
Run from the crew folder: orchestration/unreal_test.sh dd_outline.py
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

WAIT_TICKS = 0.8   # the focus is set on the hero's tick; give it a few frames
RES = []           # (row, status) of every row this script wrote
CLEAR_CM = 300.0   # a stand point keeps every other interactable at least this far away (focus reach + margin)
TRIES = 8          # stand points tried per picture, the best first
EYE_CM = 64.0      # the hero's camera sits this far above the capsule (DDDemoCharacter: Camera at z 64)
CHEST_AIM_CM = 30.0  # a player looking at a chest looks down at a point this far above its origin
# Every ADDDemoInteractable subclass: chests, talkers, loot, torches, doors' markers... (the game's focus candidates).
# Floor doors and trap plates are not focus candidates on their own (a door is focused through its Door marker).
INTERACTABLE_CLASSES = ["DDDemoInteractable", "DDChest", "DDTalker", "DDTownFigure", "DDLootPile",
                        "DDTorchHolder", "DDTorchBarrel", "DDSearchStone", "DDSceneDoor", "DDBodyInteractable"]


def say(row, status, text):
    RES.append((row, status))
    m.say(row, status, text)


def heal_now():
    m.call(m.store(), "heal_character", m.HERO["id"], 99)
    yield 0.3


def focus_name():
    # The name of what the hero is looking at, as the game reports it (GetFocus on the character).
    # Returns (ok, name): name is "" when nothing is in focus.
    ok, v = m.call(m.pawn(), "GetFocus")
    if not ok:
        return False, "GetFocus not exposed to Python (%s)" % (v,)
    if v is None or str(v) in ("", "None", "nullptr"):
        return True, ""
    return True, (v.get_name() if hasattr(v, "get_name") else str(v))


def wait_for(cls_suffix, secs=15):
    # Things of a new level may arrive a little after the doorway (t008 note): wait up to `secs`.
    for _ in range(secs):
        if m.find_all(cls_suffix):
            break
        yield 1.0
    return len(m.find_all(cls_suffix))


def find_talker(part):
    for t in m.find_all("DDTalker"):
        nid = m.ret(m.call(t, "get_npc_id")) or ""
        if part in str(nid).lower() or part in t.get_name().lower():
            return t
    return None


def interactables():
    out = []
    for suffix in INTERACTABLE_CLASSES:
        out += m.find_all(suffix)
    return out


def stands(target, d, want_none=False, aim_up=None):
    """Candidate stand points d cm from target, facing it, on the hero's current floor level, best first.

    16 directions at 22.5 degrees. Each gives (gap, here, x, y, yaw): gap = distance to the nearest OTHER
    interactable, here = distance from the hero's current place. Without want_none the points that keep
    CLEAR_CM are listed first, nearest the hero first; with want_none the widest gap comes first.
    aim_up: when given, the hero looks down (or up) at a point aim_up cm above the target's origin, from
    the camera height EYE_CM above the stand, the way a player looks at a chest; None keeps pitch 0.
    Returns up to TRIES tuples (x, y, z, yaw, gap, pitch)."""
    p = m.pawn()
    tl = target.get_actor_location()
    pl = p.get_actor_location()
    eye_z = pl.z + EYE_CM
    # T008 look (sw-look-3): the pitch goes to the game's own aim point for the target (GetLookAimPoint on the pawn),
    # the same point the focus and the sight test use. aim_up is only the fallback when that call gives no point.
    aim = m.ret(m.call(p, "GetLookAimPoint", target))
    has_aim = aim is not None and (abs(aim.x) + abs(aim.y) + abs(aim.z)) >= 1.0
    if not has_aim and aim_up is not None:
        aim = unreal.Vector(tl.x, tl.y, tl.z + aim_up)
    others = [o for o in interactables() if o.get_name() != target.get_name()]
    cands = []
    for k in range(16):
        a = math.radians(k * 22.5)
        sx, sy = tl.x + d * math.cos(a), tl.y + d * math.sin(a)
        gap = min([math.hypot(o.get_actor_location().x - sx, o.get_actor_location().y - sy)
                   for o in others] or [99999.0])
        here = math.hypot(sx - pl.x, sy - pl.y)
        yaw = math.degrees(math.atan2(tl.y - sy, tl.x - sx))
        # UE pitch is positive looking up; an aim point below the eye gives a negative pitch.
        pitch = 0.0
        if aim is not None:
            da = math.hypot(aim.x - sx, aim.y - sy)
            pitch = math.degrees(math.atan2(aim.z - eye_z, da))
        cands.append((gap, here, sx, sy, yaw, pitch))
    if want_none:
        order = sorted(cands, key=lambda c: -c[0])
    else:
        clear = sorted([c for c in cands if c[0] >= CLEAR_CM], key=lambda c: c[1])
        rest = sorted([c for c in cands if c[0] < CLEAR_CM], key=lambda c: -c[0])
        order = clear + rest
    return [(c[2], c[3], pl.z, c[4], c[0], c[5]) for c in order[:TRIES]]


def place(x, y, z, yaw, pitch=0.0):
    p = m.pawn()
    c = m.controller()
    p.set_actor_location(unreal.Vector(x, y, z), False, False)
    if c is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


def picture(label, target, d, what, want_none=False, aim_up=None):
    # Try stand points until the game's focus is the target (or None), then take the picture and write the row.
    yield from heal_now()
    if target is None:
        say("pic-" + label, "NOT RUN", "%s: target not found in the level" % what)
        return
    expect = "None" if want_none else target.get_name()
    tried, name, gap, found, ok, pitch = 0, "", 0.0, False, True, 0.0
    for x, y, z, yaw, g, pitch in stands(target, d, want_none, aim_up):
        place(x, y, z, yaw, pitch)
        yield WAIT_TICKS
        tried += 1
        ok, name = focus_name()
        gap = g
        if not ok:
            break
        if (name == "") if want_none else (target.get_name() in name):
            found = True
            break
    if not ok:
        say("focus-" + label, "INFO", "%s; %s" % (what, name))
    else:
        say("focus-" + label, "PASS" if found else "FAIL",
            "%s; focus=%s, expected %s; stand %s cm from %s, look pitch %.1f deg, nearest other interactable %.0f cm, stand %d of up to %d tried"
            % (what, name or "None", expect, d, target.get_name(), pitch, gap, tried, TRIES))
    yield from m.take_picture(label)


def part_town():
    yield from m.start_hero("warrior")
    yield from wait_for("DDTalker")
    hobb = find_talker("hobb")
    yield from picture("outline_person", hobb, 150.0, "person: Hobb Teague (DDTalker)")


def door_marker(door):
    # The E target of a floor door is its Door marker (ADDDemoInteractable, kind Door, LinkedDoor = the door).
    # It sits at the door centre, +110 cm; the nearest interactable to the door is that marker.
    if door is None:
        return None
    marks = m.find_all("DDDemoInteractable")
    near = m.nearest(marks, door.get_actor_location()) if marks else None
    if near is None:
        return None
    dx = near.get_actor_location().x - door.get_actor_location().x
    dy = near.get_actor_location().y - door.get_actor_location().y
    if (dx * dx + dy * dy) ** 0.5 > 200.0:
        return None
    return near


def part_dungeon():
    yield from heal_now()
    yield from m.go_down()
    yield from wait_for("DDChest")
    yield from wait_for("DDFloorDoor")
    chests = m.find_all("DDChest")
    chest = m.nearest(chests, m.pawn().get_actor_location()) if chests else None
    yield from picture("outline_chest", chest, 150.0, "chest (ADDChest), looked down at",
                       aim_up=CHEST_AIM_CM)

    # The door is chosen by where the hero is now, after the chest, so the outline moves from chest to door.
    door = m.find_door("plain")
    marker = door_marker(door)
    what = "door (DDFloorDoor %s, E target = its Door marker %s)" % (
        door.get_name() if door else "none", marker.get_name() if marker else "none")
    yield from picture("outline_door", marker, 150.0, what)

    # No target: the chest, 600 cm away, with the point chosen farthest from every interactable.
    yield from heal_now()
    if chest is None:
        say("pic-outline_none", "NOT RUN", "no chest in the level for the no-target picture")
        return
    yield from picture("outline_none", chest, 600.0, "no target: the chest from 600 cm, looked down at",
                       want_none=True, aim_up=CHEST_AIM_CM)


def main_steps():
    yield from part_town()
    yield from part_dungeon()
    not_run = [r for r, s in RES if s == "NOT RUN"]
    fails = [r for r, s in RES if s == "FAIL"]
    say("summary", "FAIL" if fails else "PASS",
        "FAIL rows=%s; NOT RUN rows=%s; pictures are judged from the PNG files, not here" % (fails, not_run))


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel")
