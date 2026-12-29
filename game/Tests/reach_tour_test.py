"""reach_tour_test (T011, reach by the box). One editor run: stand by the thing, dot on it,
picture BEFORE E, press E, wait 2 s, picture AFTER. One plain line per stop goes to reach_tour_test_results.txt.
It shows; it doesn't judge. The big talker is scaled in the running game only, for this run.
ONLY_BIG = True skips stops 1-4 (town talker, town door, dungeon chest, torch) and runs only stops 5 and 6 in town.
Mended by development-qa-test-writer, December 28, 2026 (stops 5 and 6 now use any talker in town, not only the beggar or figure)."""
import math
import os
import sys

import unreal
sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Tests"))
import dd_moves as m

ONLY_BIG = True      # True: only stops 5 and 6, in town. False: all six stops.
BIG_SCALE = 4.0      # the big talker's FIGURE is scaled in the running game only (the talker has no mesh)
BIG_GAP = 225.0      # cm from the big one's nearest side (about 2.25 m)
SMALL_GAP = 110.0    # cm from the small one's nearest side (about 1.1 m)
BEHIND_GAP = 40.0    # cm between the shopkeeper's far side and the big figure's near side (stop 6)


def close_menus():
    for x in unreal.ObjectIterator(unreal.DDMenu):
        try:
            if not x.get_name().startswith("Default__") and x.is_open():
                x.close()
        except Exception:
            pass


def find_thing(word, not_word=None):
    """The nearest actor whose name, class, label or npc id has `word` in it (and not `not_word`)."""
    p = m.pawn()
    if p is None:
        return None
    want = word.lower()
    hits = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(m.world(), unreal.Actor):
        words = [a.get_name(), a.get_class().get_name()]
        ok, npc = m.call(a, "get_npc_id")
        if ok and npc:
            words.append(str(npc))
        try:
            words.append(a.get_actor_label())
        except Exception:
            pass
        low = [w.lower().replace(" ", "") for w in words]
        if any(want in w for w in low) and not (not_word and any(not_word.lower() in w for w in low)):
            hits.append(a)
    return m.nearest(hits, p.get_actor_location()) if hits else None


def talkers():
    """Every actor in this level whose class name has 'talker' in it (DDTalker...)."""
    out = []
    w = m.world()
    if w is None:
        return out
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        try:
            if "talker" in a.get_class().get_name().lower():
                out.append(a)
        except Exception:
            pass
    return out


def npc_of(a):
    ok, v = m.call(a, "get_npc_id")
    return str(v) if ok and v else ""


def describe(a):
    return "%s (class %s, npc %s)" % (a.get_name(), a.get_class().get_name(), npc_of(a) or "none")


def shopkeeper_of(ts):
    """DDTalker_1 is the shopkeeper; an npc id with 'shopkeeper' in it also counts."""
    for t in ts:
        if t.get_name() == "DDTalker_1" or "shopkeeper" in npc_of(t).lower():
            return t
    return None


def unit(x, y):
    n = math.hypot(x, y) or 1.0
    return x / n, y / n


FIGURE_NOTE = []


def figure_of(t):
    """The talker's root component is ATTACHED TO the figure component that draws him (DDDemoInteractable.cpp, DDReachBoxOf).
    Its box is that component's bounds. On a failure the reason is kept in FIGURE_NOTE and printed in the results."""
    try:
        try:
            root = t.root_component
        except Exception:
            root = t.get_editor_property("root_component")
        fig = root.get_attach_parent() if root else None
        if fig is None:
            FIGURE_NOTE.append("%s: root has no attach parent" % t.get_name())
        return fig
    except Exception as e:
        FIGURE_NOTE.append("%s: %s" % (t.get_name(), e))
        return None


def owner_name(c):
    try:
        return c.get_owner().get_name()
    except Exception:
        return "?"


def is_talker(a):
    try:
        return "talker" in a.get_class().get_name().lower()
    except Exception:
        return False


def box_of(obj):
    """(centre, half-sizes) of the thing and what is attached to it (its figure), in the running game."""
    if is_talker(obj):
        fig = figure_of(obj)
        if fig is not None:
            try:
                o, e, _r = unreal.SystemLibrary.get_component_bounds(fig)
                return (o.x, o.y, o.z), (e.x, e.y, e.z)
            except Exception:
                pass
    parts = [obj]
    try:
        parts += list(obj.get_attached_actors())
    except Exception:
        pass
    lo, hi = [1e18] * 3, [-1e18] * 3
    for a in parts:
        try:
            o, e = a.get_actor_bounds(False)
        except Exception:
            continue
        for i, c, h in ((0, o.x, e.x), (1, o.y, e.y), (2, o.z, e.z)):
            lo[i] = min(lo[i], c - h)
            hi[i] = max(hi[i], c + h)
    if lo[0] > hi[0]:
        return None
    centre = tuple((lo[i] + hi[i]) / 2.0 for i in range(3))
    half = tuple((hi[i] - lo[i]) / 2.0 for i in range(3))
    return centre, half


def stand_box(obj, gap, aim_z=0.0, from_pt=None):
    """Put the pawn `gap` cm from the NEAREST side of obj's box, eyes on the box.
    The side is the one the pawn is on now, or, with from_pt, the side facing away from from_pt.
    aim_z 0 aims at the middle of the box; 0.6 aims at its upper part."""
    p, c = m.pawn(), m.controller()
    bx = box_of(obj)
    if p is None or bx is None:
        return None
    (cx, cy, cz), (ex, ey, ez) = bx
    if from_pt is not None:
        ux, uy = unit(cx - from_pt[0], cy - from_pt[1])
    else:
        pl0 = p.get_actor_location()
        ux, uy = unit(pl0.x - cx, pl0.y - cy)
    d = ex * abs(ux) + ey * abs(uy) + gap
    tx, ty = cx + ux * d, cy + uy * d
    pl = p.get_actor_location()
    p.set_actor_location(unreal.Vector(tx, ty, pl.z), False, False)
    az = cz + ez * aim_z
    yaw = math.degrees(math.atan2(cy - ty, cx - tx))
    da = math.hypot(cx - tx, cy - ty)
    pitch = math.degrees(math.atan2(az - (pl.z + 50.0), da))
    if c is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    return d


def scale_figure(t, s):
    """Scale the figure component (in-game only). The talker is attached to it, so he scales with it. Prints the box before and after."""
    fig = figure_of(t)
    before = box_of(t)
    if fig is None:
        return None, before, None
    make_movable(fig)
    try:
        fig.set_world_scale3d(unreal.Vector(s, s, s))
    except Exception as e:
        FIGURE_NOTE.append("set_world_scale3d: %s" % e)
        fig.set_relative_scale3d(unreal.Vector(s, s, s))
    return fig, before, box_of(t)


def make_movable(fig):
    """A static component refuses to move or scale at runtime: set it MOVABLE first (in-game only)."""
    try:
        fig.set_mobility(unreal.ComponentMobility.MOVABLE)
    except Exception as e:
        FIGURE_NOTE.append("set_mobility: %s" % e)


def place_behind(back, front, gap):
    """Move the BACK talker's figure (in-game only) so it stands just behind the FRONT one, as seen from the pawn.
    The figure's near side is `gap` cm past the front one's far side."""
    bf, fb, p = box_of(front), box_of(back), m.pawn()
    fig = figure_of(back)
    if bf is None or fb is None or p is None or fig is None:
        return False
    make_movable(fig)
    (fc, fe), (bc, be) = bf, fb
    pl = p.get_actor_location()
    ux, uy = unit(fc[0] - pl.x, fc[1] - pl.y)
    side_front = fe[0] * abs(ux) + fe[1] * abs(uy)
    side_back = be[0] * abs(ux) + be[1] * abs(uy)
    dist = side_front + gap + side_back
    tx, ty = fc[0] + ux * dist, fc[1] + uy * dist
    fl = fig.get_world_location()
    fig.set_world_location(unreal.Vector(fl.x + tx - bc[0], fl.y + ty - bc[1], fl.z), False, False)
    return True


def prompt_of(obj):
    for fn in ("get_prompt_text", "GetPromptText"):
        ok, v = m.call(obj, fn)
        if ok and v:
            return str(v)
    return "(no prompt text)"


def state(t):
    """What can be read of a thing: its last line, its line count, a door's turn, gold and pack."""
    h = m._hero_now() or {}
    is_door = "door" in t.get_class().get_name().lower()
    return {
        "said": m.ret(m.call(t, "get_last_said")),
        "count": m.ret(m.call(t, "get_said_count")),
        "door turn": m._door_turn(t) if is_door else None,
        "gold": h.get("gold"),
        "pack": h.get("pack"),
    }


def fmt(s):
    return ", ".join("%s=%s" % (k, v) for k, v in s.items() if v not in (None, 0, "")) or "nothing read"


def stop(num, label, obj, gap, aim_z=0.0, others=(), from_pt=None):
    row = "stop %d %s" % (num, label)
    if obj is None:
        m.say(row, "NOT RUN", "nothing like this in this map")
        return
    d = stand_box(obj, gap, aim_z, from_pt)
    if d is None:
        m.say(row, "NOT RUN", "%s has no box to stand by" % obj.get_name())
        return
    bx, p = box_of(obj), m.pawn()
    mid = ""
    if bx is not None and p is not None:
        (cx, cy, _cz), _e = bx
        pl = p.get_actor_location()
        mid = "; middle of it %d cm from you" % int(math.hypot(cx - pl.x, cy - pl.y))
    yield 0.6
    close_menus()
    things = [obj] + list(others)
    prompt = prompt_of(obj)
    yield from m.shot("stop%d_before" % num)
    before = [state(t) for t in things]
    off = m._log_offset()
    m.key("E", 0.2)
    yield 2.0
    yield from m.shot("stop%d_after" % num)
    after = [state(t) for t in things]
    answered = [t.get_name() for t, b, a in zip(things, before, after) if b != a]
    events = m._log_since(off, "DDEVENT")[-3:]
    m.say(row, "SHOWN", "%s, %d cm from its nearest side%s; prompt '%s'; after E: %s; answered: %s; events: %s"
          % (obj.get_name(), int(gap), mid, prompt, " | ".join(fmt(a) for a in after),
             ", ".join(answered) or "nothing changed", events))


def main_steps():
    while m.pawn() is None:
        yield 0.05
    yield 1.5
    close_menus()
    if not (yield from m.start_hero("warrior", "Rowan")):
        return
    yield 0.5
    close_menus()

    if not ONLY_BIG:
        # Town: stops 1 and 2
        yield from stop(1, "talker at normal distance", find_thing("shopkeeper"), 200.0)
        yield from stop(2, "town door, middle of the door (not the hinge)", find_thing("door", "doorway"), 200.0)

        # Dungeon: stops 3 and 4
        yield from m.go_down()
        yield 2.0
        close_menus()
        yield from stop(3, "chest", find_thing("chest"), 150.0)
        yield from stop(4, "torch holder at normal torch distance", find_thing("torch"), 150.0)

        # Back in town for stops 5 and 6
        yield from m.go_up()
        yield 2.0
        close_menus()

    # Stops 5 and 6, in town. Any talker will do for the big one.
    ts = talkers()
    shop = shopkeeper_of(ts)
    others = [t for t in ts if t is not shop]
    m.say("talkers in town", "FOUND", "%d: %s" % (len(ts), "; ".join(describe(t) for t in ts) or "none"))
    big = others[0] if others else shop
    if big is None:
        m.say("stop 5 BIG talker", "NOT RUN", "no talker in town")
        m.say("stop 6 small in front of big", "NOT RUN", "no talker in town")
        return
    fig, before, after = scale_figure(big, BIG_SCALE)
    m.say("stop 5 figure scale", "INFO", "%s figure %s (owner %s) scaled %gx; box before centre/half %s; after %s; notes %s"
          % (big.get_name(), fig.get_name() if fig else "NONE", owner_name(fig) if fig else "-", BIG_SCALE,
             before, after, "; ".join(FIGURE_NOTE) or "none"))
    yield 0.5
    yield from stop(5, "BIG talker (%s, figure scaled %gx), dot on its upper part" % (big.get_name(), BIG_SCALE),
                    big, BIG_GAP, aim_z=0.6)

    if others:
        # A second talker: the shopkeeper stays where she is. Stand 110 cm from her nearest side (on the side
        # the pawn is on), then move the big figure just behind her as seen from there (in-game only).
        small = shop
        if small is None:
            m.say("stop 6 small in front of big", "NOT RUN", "no shopkeeper to put in front")
            return
        if stand_box(small, SMALL_GAP) is None:
            m.say("stop 6 small in front of big", "NOT RUN", "shopkeeper has no box to stand by")
            return
        if not place_behind(big, small, BEHIND_GAP):
            m.say("stop 6 small in front of big", "NOT RUN", "could not put the big figure behind her; notes %s"
                  % ("; ".join(FIGURE_NOTE) or "none"))
            return
        yield 0.3
        yield from stop(6, "shopkeeper in front, BIG talker just behind her, dot on HER", small, SMALL_GAP,
                        aim_z=0.3, others=(big,))
    else:
        # Only one talker in town: a town door, nearest to you, with the big one behind it (nothing is moved).
        door = find_thing("door", "doorway")
        if door is None:
            m.say("stop 6 small in front of big", "NOT RUN", "no talker or door to put in front")
            return
        bx = box_of(big)
        yield from stop(6, "town door in front of the big one, dot on the DOOR", door, SMALL_GAP,
                        others=(big,), from_pt=bx[0] if bx else None)


m.run(main_steps, limit=600.0)
