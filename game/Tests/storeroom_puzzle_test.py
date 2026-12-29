"""storeroom_puzzle_test.py: T008 storeroom puzzle (job sw-puzzle).

Plays the one puzzle once, in the dungeon:
  1. read the carving (picture "carving_read")
  2. Pick rack (step 1 ok: progress must grow)
  3. Furnace first (wrong: progress must go back to empty)
  4. right order: carving, Pick rack, Ore cart, Furnace (solve)
  5. door e08 open (picture "storeroom_open")
  6. save slot 1, load slot 1: solved state and open door must hold

Before each press the hero must look at the object (GetFocus on the pawn).
If not, the script moves the hero around the object (BEARINGS x DISTANCES) and
checks the focus at each place; if none works it records FAIL, with the trail of
every attempt, and does not press E.

Rows go to Saved/Screenshots/T008/storeroom_puzzle_results.txt.
Run it with: orchestration/unreal_test.sh storeroom_puzzle_test.py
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

CONTROLS = {"ctl_pick": "Pick rack", "ctl_cart": "Ore cart", "ctl_furnace": "Furnace"}
WANT = ["obj_carving"] + list(CONTROLS)
DISTANCES = (150.0, 120.0, 190.0)  # cm from the object, tried in turn until it is in focus
BEARINGS = (0.0, 90.0, 180.0, 270.0)  # degrees around the object; the hero is moved to each in turn


def _objects():
    found = {}
    for a in m.find_all("DDDemoInteractable"):
        ok, v = m.call(a, "GetDemoId")
        if ok and str(v) in WANT and str(v) not in found:
            found[str(v)] = a
    return found


def _puzzle():
    d = m.find("DDDemoDirector")
    if d is None:
        return None
    try:
        return d.get_editor_property("Puzzle")
    except Exception:  # noqa: BLE001
        return None


def _progress():
    p = _puzzle()
    return m.ret(m.call(p, "GetProgress")) if p is not None else None


def _size(p):
    """Number of steps in a progress value (a list, or a number); -1 if unknown."""
    try:
        return len(p)
    except TypeError:
        try:
            return int(p)
        except (TypeError, ValueError):
            return -1


def _pstate():
    p = _puzzle()
    if p is None:
        return "puzzle=none"
    prog = m.ret(m.call(p, "GetProgress"))
    st = m.ret(m.call(p, "GetStateName"))
    door = m.ret(m.call(p, "IsDoorOpen"))
    return "progress=%s state=%s door_open=%s" % (prog, st, door)


def _focus():
    """The DemoId of the interactable the hero is looking at ('none' if nothing)."""
    p = m.pawn()
    if p is None:
        return "no pawn"
    ok, f = m.call(p, "GetFocus")
    if not ok:
        return "GetFocus failed"
    if f is None:
        return "none"
    ok2, v = m.call(f, "GetDemoId")
    return str(v) if ok2 else "unknown"


def _door_e08():
    for d in m.find_all("DDFloorDoor"):
        ok, v = m.call(d, "GetDoorId")
        if ok and str(v) == "e08":
            return d
    return None


def _door_open():
    d = _door_e08()
    if d is None:
        return None
    return m.ret(m.call(d, "IsTargetOpen"))


def _place(o, bearing, d):
    """Put the hero d cm from o at the given bearing, facing o. Returns where it stood."""
    ol = o.get_actor_location()
    p = m.pawn()
    c = m.controller()
    a = math.radians(bearing)
    tx = ol.x + d * math.cos(a)
    ty = ol.y + d * math.sin(a)
    p.set_actor_location(unreal.Vector(tx, ty, p.get_actor_location().z), False, False)
    if c is not None:
        yaw = math.degrees(math.atan2(ol.y - ty, ol.x - tx))
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return "%d cm at bearing %d (pawn %d,%d)" % (d, bearing, tx, ty)


# ---- sight, as the game makes it (T008 sw-carving, look step) ----------------------------------------------------
# Mirrors DDDemoCharacter::Tick (focus gate, 35 degree cone) and DDDemoInteractable.cpp DDTargetInSight / DDSightTargetOf.
REACH = 280.0  # FocusReach() base value; torch holders use 170 and are not mirrored by name here
CONE = 35.0    # degrees, focus cone


def _v(x):
    if x is None:
        return "?"
    return "(%d,%d,%d)" % (x.x, x.y, x.z)


def _game_eye(p):
    """The eye the game uses: the pawn's view location."""
    try:
        v = p.get_pawn_view_location()
        if isinstance(v, tuple):
            v = v[0]
        if isinstance(v, unreal.Vector):
            return v
    except Exception:  # noqa: BLE001
        pass
    s = p.get_actor_location()
    return unreal.Vector(s.x, s.y, s.z + 60.0)


def _game_aim(o):
    """The game's aim: middle of the target's bounds, Z at least 25 cm above its root."""
    root = o.get_actor_location()
    ok, box = m.call(o, "GetComponentsBoundingBox", False)
    if ok and box is not None and hasattr(box, "min") and hasattr(box, "max"):
        mid = unreal.Vector((box.min.x + box.max.x) * 0.5, (box.min.y + box.max.y) * 0.5,
                            (box.min.z + box.max.z) * 0.5)
        src = "bounds"
    else:
        origin, _extent = o.get_actor_bounds(False)
        mid = origin
        src = "actor_bounds"
    return unreal.Vector(mid.x, mid.y, max(mid.z, root.z + 25.0)), src


def _hit_parts(h):
    """Actor, component and impact point of a HitResult, read through its tuple (as t006 does)."""
    if h is None:
        return None
    try:
        t = tuple(h.to_tuple())
    except Exception:  # noqa: BLE001
        try:
            t = tuple(unreal.GameplayStatics.break_hit_result(h))
        except Exception:  # noqa: BLE001
            return None
    acts = [x for x in t if isinstance(x, unreal.Actor)]
    comps = [x for x in t if isinstance(x, unreal.SceneComponent)]
    vecs = [x for x in t if isinstance(x, unreal.Vector)]
    return {"actor": acts[0] if acts else None, "comp": comps[0] if comps else None,
            "impact": vecs[1] if len(vecs) > 1 else None}


def _game_trace(p, eye, aim):
    """The game's sight trace: complex, viewer ignored. The trace type is QUERY1, which the project's default
    collision setup maps to Visibility (ECC_Visibility); the Python API has no line_trace_single_by_channel.
    Returns (blocked, parts, channel name)."""
    res = unreal.SystemLibrary.line_trace_single(
        world_context_object=m.world(), start=eye, end=aim,
        trace_channel=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, trace_complex=True,
        actors_to_ignore=[p], draw_debug_type=unreal.DrawDebugTrace.NONE, ignore_self=True)
    name = "QUERY1 = Visibility by default, complex"
    items = res if isinstance(res, tuple) else (res,)
    blocked = False
    hit = None
    for x in items:
        if isinstance(x, bool):
            blocked = blocked or x
        else:
            hit = x
    parts = _hit_parts(hit)
    if parts is not None and parts["actor"] is not None:
        blocked = True  # a hit with an actor blocks, whatever the bool says
    return blocked, parts, name


def _is_or_attached(a, target):
    """True if the actor is the target or hangs off it (DDTargetInSight's rule)."""
    cur = a
    for _ in range(8):
        if cur is None or target is None:
            return False
        if cur.get_path_name() == target.get_path_name():
            return True
        cur = cur.get_attach_parent_actor()
    return False


def _sight_goal(o):
    """DDSightTargetOf: a door marker looks at its door; anything else looks at itself.

    linked_door is not readable from Python, so a marker's door is found by its number: marker e19 -> DDFloorDoor_19.
    """
    try:
        d = o.get_editor_property("linked_door")
        if d is not None:
            return d, "linked door"
    except Exception:  # noqa: BLE001
        pass
    try:
        num = str(o.get_demo_id()).lstrip("e")
        if num.isdigit():
            for door in m.find_all("DDFloorDoor"):
                if door.get_name() == "DDFloorDoor_" + num:
                    return door, "door by number"
    except Exception:  # noqa: BLE001
        pass
    return o, "itself"


def _sight(p, o):
    """(passes, text): passes when the trace hits nothing, or hits the goal or something attached to it."""
    goal, how = _sight_goal(o)
    eye = _game_eye(p)
    aim, src = _game_aim(goal)
    blocked, parts, chan = _game_trace(p, eye, aim)
    if not blocked:
        return True, "clear to aim %s (%s, aim from %s, goal %s)" % (_v(aim), chan, src, how)
    a = parts["actor"] if parts else None
    comp = parts["comp"].get_name() if parts and parts["comp"] is not None else "?"
    ok = _is_or_attached(a, goal)
    piece = ""
    # T008 sw-puzzle option A: a hit on a layout piece the goal lists as DDSightPiece:<id> counts as the goal.
    if not ok and parts and parts["comp"] is not None:
        for t in _actor_tags(goal):
            if t.startswith("DDSightPiece:"):
                pid = t[len("DDSightPiece:"):]
                ok2, has = m.call(parts["comp"], "ComponentHasTag", pid)
                if ok2 and has:
                    ok = True
                    piece = " (sight piece %s)" % pid
    return ok, "hits %s / %s at %s (%s, goal %s): %s%s" % (
        a.get_name() if a else "unnamed", comp, _v(parts["impact"]) if parts else "?", chan, how,
        "PASS, the target" if ok else "BLOCKED", piece)


def _actor_tags(a):
    try:
        return [str(t) for t in a.get_editor_property("tags")]
    except Exception:  # noqa: BLE001
        return []


def _prompt(a):
    try:
        return str(a.get_prompt_text())
    except Exception as ex:  # noqa: BLE001
        return "ERR %s" % ex


def _cone(p, a):
    """Angle from the view direction (flat), and flat distance, as Tick measures them."""
    me = p.get_actor_location()
    c = a.get_actor_location()
    dx, dy = c.x - me.x, c.y - me.y
    dist = math.hypot(dx, dy)
    if dist < 1.0:
        return 0.0, dist
    yaw = math.radians(m.controller().get_control_rotation().yaw)
    dot = max(-1.0, min(1.0, (math.cos(yaw) * dx + math.sin(yaw) * dy) / dist))
    return math.degrees(math.acos(dot)), dist


def _survey(label, target, where):
    """INFO rows: the target's sight, then every other interactable in reach with its gates, angle and the winner."""
    p = m.pawn()
    me = p.get_actor_location()
    t_ok, t_text = _sight(p, target)
    m.say(label + "_target", "INFO", "%s | %s | pawn %s, target %s | sight %s | prompt '%s'" % (
        where, target.get_name(), _v(me), _v(target.get_actor_location()), t_text, _prompt(target)))
    ranked = []
    for a in m.find_all("DDDemoInteractable"):
        ok_id, did = m.call(a, "GetDemoId")
        did = str(did) if ok_id else "?"
        ang, dist = _cone(p, a)
        if dist >= REACH:
            continue
        dz = abs(me.z - a.get_actor_location().z)
        prompt = _prompt(a)
        has_prompt = prompt.strip() != "" and not prompt.startswith("ERR")
        s_ok, s_text = _sight(p, a)
        passes = dz < 250.0 and has_prompt and s_ok
        in_cone = ang <= CONE
        holder = "TorchHolder" in a.get_class().get_name()
        if passes:
            ranked.append((did, in_cone, holder, ang, dist))
        m.say("%s_%s" % (label, did), "INFO", "%s | dist %d | dz %d (%s) | angle %.0f (%s) | prompt %s | sight %s | %s" % (
            did, dist, dz, "gate ok" if dz < 250.0 else "gate FAIL", ang, "in cone" if in_cone else "outside",
            "yes" if has_prompt else "EMPTY", "pass" if s_ok else "blocked", s_text))
    win = None
    for c in ranked:
        if win is None:
            win = c
            continue
        if c[1] != win[1]:
            better = c[1]
        elif c[2] != win[2]:
            better = not c[2]
        else:
            better = (c[3] < win[3]) if c[1] else (c[4] < win[4])
        if better:
            win = c
    wid = win[0] if win else "none"
    f_ok, f = m.call(p, "GetFocus")
    game = "none"
    if f_ok and f is not None:
        ok2, v = m.call(f, "GetDemoId")
        game = str(v) if ok2 else "unknown"
    m.say(label + "_winner", "INFO", "rebuilt winner %s | game focus %s | agrees %s" % (
        wid, game, "yes" if wid == game else "NO"))


def _look(objs, demo_id, tag):
    """Two places (bearings 0 and 180, 150 cm), the hero facing the object at each. No game change."""
    o = objs.get(demo_id)
    if o is None:
        m.say("look_" + tag, "FAIL", "no object %s in this level" % demo_id)
        return
    for n, bearing in enumerate((0.0, 180.0), start=1):
        try:
            where = _place(o, bearing, DISTANCES[0])
            yield 0.5
            _survey("look_%s_%d" % (tag, n), o, where)
        except Exception as ex:  # noqa: BLE001
            m.say("look_%s_%d" % (tag, n), "FAIL", "look error (play steps still run): %s" % ex)


def _first_hit(o):
    """What the game's sight test sees for o from the hero's eye (the trail's entry)."""
    try:
        ok, text = _sight(m.pawn(), o)
        return ("sight PASS" if ok else "sight BLOCKED") + ": " + text
    except Exception as ex:  # noqa: BLE001
        return "sight error %s" % ex


def _aim(o, demo_id):
    """Find a place from which the hero looks at o.
    Returns (aimed, what the hero looks at, where, trail of every attempt)."""
    focus = "none"
    where = "none"
    trail = []
    for bearing in BEARINGS:
        for d in DISTANCES:
            where = _place(o, bearing, d)
            yield 0.5
            focus = _focus()
            try:
                pz = "prompt '%s'" % o.get_prompt_text()
            except Exception as ex:  # noqa: BLE001
                pz = "prompt error %s" % ex
            try:
                heights = "pawn z %d, object z %d" % (m.pawn().get_actor_location().z, o.get_actor_location().z)
            except Exception:  # noqa: BLE001
                heights = "heights ?"
            trail.append("%s -> %s; %s; %s; %s" % (where, focus, _first_hit(o), pz, heights))
            if focus == demo_id:
                return True, focus, where, trail
    return False, focus, where, trail


def _press(objs, demo_id, label, expect_name, picture=None, moves=None):
    """Aim at one object, read its prompt, press E, record the puzzle state.
    moves: "advance" (progress must grow), "reset" (progress must be empty) or None.
    Returns progress after."""
    o = objs.get(demo_id)
    if o is None:
        m.say(label, "FAIL", "no object %s in this level" % demo_id)
        return _progress()
    try:
        aimed, focus, where, trail = yield from _aim(o, demo_id)
    except Exception as e:  # noqa: BLE001
        m.say(label, "FAIL", "exception while aiming at %s: %s" % (demo_id, e))
        return _progress()
    if not aimed:
        m.say(label, "FAIL", "hero does not look at %s (looks at %s); E not pressed | object at %s | trail %s | %s"
              % (demo_id, focus, o.get_actor_location(), "; ".join(trail), _pstate()))
        return _progress()
    d = where
    prompt = m._prompt_of(o)
    before_prog = _progress()
    before = _pstate()
    try:
        m.key("E", 0.2)
        yield 1.2
        if picture:
            yield from m.take_picture(picture)
    except Exception as e:  # noqa: BLE001
        m.say(label, "FAIL", "exception while pressing: %s" % e)
        return _progress()
    after_prog = _progress()
    after = _pstate()
    moved = True
    if moves == "advance":
        moved = _size(after_prog) > _size(before_prog)
    elif moves == "reset":
        moved = _size(after_prog) == 0
    ok = expect_name in prompt and moved
    m.say(label, "PASS" if ok else "FAIL",
          "looks at %s from %s cm | %s | before %s | after %s" % (focus, d, prompt, before, after))
    return after_prog


def main_steps():
    yield from m.start_hero("warrior", "Puzzle")
    yield from m.go_down()
    yield 3.0

    objs = _objects()
    m.say("objects", "PASS" if len(objs) == len(WANT) else "FAIL",
          "found %d of %d: %s" % (len(objs), len(WANT), sorted(objs)))
    m.say("puzzle_loaded", "PASS" if _puzzle() is not None else "FAIL", _pstate())

    # 0. look (no game change): the game's sight and focus, at two places in front of the carving
    #    and two in front of the Pick rack, with every other interactable in reach ranked
    yield from _look(objs, "obj_carving", "carving")
    yield from _look(objs, "ctl_pick", "pick")

    # 1. read the carving, with a picture
    yield from _press(objs, "obj_carving", "read_carving", "Read the carving", picture="carving_read")

    # 2. first control, right: progress must grow
    yield from _press(objs, "ctl_pick", "pick_rack_first", "Pick rack", moves="advance")

    # 3. Furnace before the Ore cart: wrong order, progress must reset to empty
    p = yield from _press(objs, "ctl_furnace", "furnace_wrong", "Furnace", moves="reset")
    m.say("wrong_order_resets", "PASS" if _size(p) == 0 else "FAIL",
          "progress after Furnace out of order: %s" % (p,))

    # 4. right order from the start: carving, Pick rack, Ore cart, Furnace
    yield from _press(objs, "obj_carving", "read_carving_again", "Read the carving")
    yield from _press(objs, "ctl_pick", "pick_rack_solve", "Pick rack", moves="advance")
    yield from _press(objs, "ctl_cart", "ore_cart_solve", "Ore cart", moves="advance")
    yield from _press(objs, "ctl_furnace", "furnace_solve", "Furnace", moves="advance")
    solved = _door_open()
    m.say("solve_opens_e08", "PASS" if solved else "FAIL",
          "door e08 open=%s | %s" % (solved, _pstate()))

    # 5. look at the open storeroom, with a picture
    door = _door_e08()
    if door is not None:
        yield from m.stand_in_front(door, 200.0)
        yield 0.5
        yield from m.take_picture("storeroom_open")
    else:
        m.say("storeroom_open", "FAIL", "no door e08 found")

    # 6. save, load, and check the solved state holds
    pre = _pstate()
    pre_door = _door_open()
    yield from m.save_game(1)
    yield from m.load_game(1)
    yield 3.0
    post = _pstate()
    post_door = _door_open()
    held = bool(pre_door) and bool(post_door) and pre == post
    m.say("save_load_holds", "PASS" if held else "FAIL",
          "before save: %s door=%s | after load: %s door=%s" % (pre, pre_door, post, post_door))


m.run(main_steps, limit=1500.0, results="storeroom_puzzle_results.txt")
