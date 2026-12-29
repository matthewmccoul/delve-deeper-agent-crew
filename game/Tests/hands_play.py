"""hands_play: the game's half of the hands. The other half, which the crew runs, is orchestration/hands.py (its top says how).
The game stands frozen until an order arrives in Saved/hands/order_<n>.json, plays it while filming 3 frames a second, freezes again,
and answers in answer_<n>.json. It closes by itself when no order has come for 4 minutes. By the Producer, December 29, 2026."""
import json, math, os, sys, time
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Tests"))
import dd_moves as m

RUN = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Saved/hands").replace("\\", "/")
SHOTS = m._shot_folder()
TURN = 120.0  # degrees a second


def freeze(on):
    w = m.world()
    if w:
        unreal.GameplayStatics.set_game_paused(w, on)


def close_menus():
    for x in unreal.ObjectIterator(unreal.DDMenu):
        try:
            if not x.get_name().startswith("Default__") and x.is_open():
                x.close()
        except Exception:
            pass


def focus_name():
    f = m.ret(m.call(m.pawn(), "get_focus")) if m.pawn() else None
    return f.get_name() if f else ""


# ---- the look feed: names what the dot is on. A line as thin as this can slip through a crack in a door.
NEAR, FAR, WIDE, NARROW = 550.0, 6100.0, 11.0, 1.0  # cm and degrees: forgiving within 18 feet, the dot itself out to 200 feet
THINGS = {"key": None, "list": []}
KINDS, PIECES = {}, []
try:
    with open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Plugins/DelveDeeperContent/Content/Data/town_layout.json"), encoding="utf-8") as _f:
        PIECES = json.load(_f)["pieces"]
        KINDS = {q.get("id"): q.get("kind") for q in PIECES}
except Exception as _e:
    print("hands: no layout kinds: %s" % _e)


def things():
    """Everything with a name in this place, with its real box in the game: (name, type, low corner, high corner, component)."""
    w = m.world()
    key = w.get_path_name() if w else None
    if key == THINGS["key"]:
        return THINGS["list"]
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if w else []:
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            for tag in c.get_editor_property("component_tags"):
                kind = KINDS.get(str(tag))
                if kind in ("figure", "building", "static") and str(tag) != "town_terrain":
                    o, e, _ = unreal.SystemLibrary.get_component_bounds(c)
                    out.append((str(tag).replace("_npc", "").replace("_", " "), {"figure": "person"}.get(kind, "building" if kind == "building" else "thing"), o - e, o + e, c))
        for cls, name in (("DDOrb", "the orb"), ("DDTorchBarrel", "torch barrel"), ("DDSceneDoorway", "way to the " + str(m.ret(m.call(a, "get_editor_property", "ToMap")) or "?"))):
            if a.get_class().get_name() == cls:
                o, e = a.get_actor_bounds(False)
                out.append((name, "thing", o - e, o + e, a))
    for a in m.find_all("DDTalker"):  # a person is a talker fastened to a body: the body's own box counts
        body = a.get_editor_property("root_component").get_attach_parent()
        if body:
            o, e, _ = unreal.SystemLibrary.get_component_bounds(body)
            who = str(m.ret(m.call(a, "get_npc_id")) or "somebody").replace("_npc", "").replace("_", " ")
            out.append((who, "person", o - e, o + e, body))
    if key and "Town" in key:
        for q in PIECES:
            if q.get("kind") == "building":
                (x, y, z), (sx, sy, sz) = q["pos"], q["size"]
                if int(q.get("yaw") or 0) % 180 == 90:
                    sx, sy = sy, sx
                out.append((q["id"].replace("_", " "), "building", unreal.Vector(x - sx / 2, y - sy / 2, z), unreal.Vector(x + sx / 2, y + sy / 2, z + sz), None))
    THINGS.update(key=key, list=out)
    print("hands: %d named things in %s" % (len(out), key))
    return out


def find(name):
    """The nearest thing whose id, name or label has these letters in it."""
    want, hits = name.lower().replace(" ", ""), []
    for a in unreal.GameplayStatics.get_all_actors_of_class(m.world(), unreal.Actor):
        ok, npc = m.call(a, "get_npc_id")
        words = [a.get_name(), a.get_class().get_name(), str(npc) if ok else ""]
        try:
            words.append(a.get_actor_label())
        except Exception:
            pass
        if any(want in w.lower().replace(" ", "") for w in words):
            hits.append(a)
    return m.nearest(hits, m.pawn().get_actor_location()) if hits else None


def words_up():
    """The words on the screen for the thing in focus, and the last thing each person has said."""
    f = m.ret(m.call(m.pawn(), "get_focus")) if m.pawn() else None
    prompt = str(m.ret(m.call(f, "get_prompt_text")) or "") if f else ""
    said = {}
    for t in m.find_all("DDTalker"):
        q = m.ret(m.call(t, "get_last_said"))
        if q:
            said[str(m.ret(m.call(t, "get_npc_id")))] = str(q)
    return {"prompt": prompt, "said": said}


def look():
    """What the dot is on: (name, type, feet), or None."""
    p, c = m.pawn(), m.controller()
    if p is None or c is None:
        return None
    eye, rot = c.get_player_view_point()
    line = unreal.MathLibrary.get_forward_vector(rot)
    E, L, me = (eye.x, eye.y, eye.z), (line.x, line.y, line.z), p.get_actor_location()
    best = None
    for name, kind, lo, hi, thing in things():
        A, B = (lo.x, lo.y, lo.z), (hi.x, hi.y, hi.z)
        gap = math.hypot(max(A[0] - me.x, 0, me.x - B[0]), max(A[1] - me.y, 0, me.y - B[1]))
        if gap > FAR or all(A[i] <= E[i] <= B[i] for i in range(3)):
            continue
        t0, t1 = 0.0, 1e9
        for i in range(3):
            if abs(L[i]) < 1e-6:
                if not A[i] <= E[i] <= B[i]:
                    t1 = -1.0
            else:
                u, v = sorted(((A[i] - E[i]) / L[i], (B[i] - E[i]) / L[i]))
                t0, t1 = max(t0, u), min(t1, v)
        if t0 <= t1:
            angle, q = 0.0, [E[i] + L[i] * t0 for i in range(3)]
        elif kind == "building":
            continue
        else:
            along = max(0.0, sum(((A[i] + B[i]) / 2 - E[i]) * L[i] for i in range(3)))
            q = [min(max(E[i] + L[i] * along, A[i]), B[i]) for i in range(3)]
            d = [q[i] - E[i] for i in range(3)]
            size = math.sqrt(sum(x * x for x in d)) or 1.0
            angle = math.degrees(math.acos(max(-1.0, min(1.0, sum(d[i] * L[i] for i in range(3)) / size))))
        if angle > (WIDE if gap <= NEAR else NARROW):
            continue
        # People and small things come before a building or a gate whose box they stand in or behind.
        big = max(B[0] - A[0], B[1] - A[1]) > 400.0
        rank = (big, round(angle / 0.5), gap)
        if best and rank >= best[0]:
            continue
        hit = unreal.SystemLibrary.line_trace_single(p, eye, unreal.Vector(*q), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [p], unreal.DrawDebugTrace.NONE, True)
        if hit is not None:
            h = hit.to_tuple()
            if h[0] and h[3] < math.dist(q, E) - 15.0 and (thing is None or (h[9] != thing and h[10] != thing)):
                continue
        best = (rank, (name, kind, int(round(gap / 30.48))))
    return best[1] if best else None


def truth(n, extra):
    row = {"n": n, "at": round(time.time(), 1)}
    try:
        p, c = m.pawn(), m.controller()
        l, r = p.get_actor_location(), c.get_control_rotation()
        row.update(x=round(l.x), y=round(l.y), z=round(l.z), yaw=round(r.yaw), pitch=round(r.pitch))
        row["place"] = str((m._hero_now() or {}).get("place", ""))
        f = m.ret(m.call(p, "get_focus"))
        row["focus"] = f.get_name() if f else ""
        for t in m.find_all("DDTalker"):
            said = m.ret(m.call(t, "get_last_said"))
            if said:
                row.setdefault("said", {})[str(m.ret(m.call(t, "get_npc_id")))] = str(said)
    except Exception as e:
        row["error"] = str(e)[:150]
    row.update(extra)
    with open(RUN + "/truth.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return row


def play(n, acts):
    """One order: the actions one after another, filmed at 3 frames a second."""
    frames, state = [], {"next": time.time() + 0.33, "top": -1e9}

    def film(force=False):
        p = m.pawn()
        try:
            seen = look()
        except Exception as e:
            seen, state["look_error"] = None, str(e)[:200]
        if seen and not (seen[1] == "thing" and seen[0].split()[0] in ("rock", "tree", "lamp", "fence") and seen[2] > 18):
            state.setdefault("passed", {})[seen[0]] = seen
        state["look"] = seen
        if p:
            state["top"] = max(state["top"], p.get_actor_location().z)
            if m.ret(m.call(p.get_movement_component(), "is_falling")):
                state["air"] = [round(p.get_actor_location().x), round(p.get_actor_location().y)]
        if m.world() and (force or time.time() >= state["next"]):
            name = "hands_%04d_%02d" % (n, len(frames))
            m.cmd("dd.shot " + name)
            frames.append(name)
            state["next"] = time.time() + 0.333

    freeze(False)
    for a in acts:
        kind, amount = a[0], a[1]
        end = time.time()
        if kind in ("W", "S", "A", "D"):
            # like a held key that is let go when words come up on the screen or something is in the way
            p, was, begun, trail = m.pawn(), focus_name(), time.time(), []
            while time.time() < end + amount:
                p = m.pawn()
                if p is None:
                    state["why"] = "You went through a doorway into another place."
                    break
                d = p.get_actor_forward_vector() if kind in "WS" else p.get_actor_right_vector()
                p.add_movement_input(d, -1.0 if kind in "SA" else 1.0)
                l, now = p.get_actor_location(), time.time()
                trail = [q for q in trail if now - q[0] < 0.4] + [(now, l.x, l.y)]
                f = focus_name()
                if f and f != was:
                    state["why"] = "You stopped walking because words came up on the screen: there is something here you can press E on."
                    break
                was = f
                if now - begun > 0.6 and math.hypot(l.x - trail[0][1], l.y - trail[0][2]) < 25.0:
                    state["why"] = "You stopped walking because you bumped into something."
                    break
                film()
                yield 0.0
            if "why" in state:
                break
        elif kind in ("yaw", "pitch"):
            c, done, last = m.controller(), 0.0, time.time()
            while c and abs(done) < abs(amount):
                now = time.time()
                step = min(TURN * (now - last), abs(amount) - abs(done)) * (1 if amount > 0 else -1)
                last, done = now, done + step
                r = c.get_control_rotation()
                pitch = (r.pitch + 180.0) % 360.0 - 180.0
                if kind == "yaw":
                    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=r.yaw + step))
                else:
                    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=max(-80.0, min(80.0, pitch + step)), yaw=r.yaw))
                film()
                yield 0.0
        elif kind == "aim":
            # the mouse (the lead, December 28, 2026): the spot in the picture, turned into a direction by the game's own camera
            c = m.controller()
            w, h = c.get_viewport_size()
            eye, way = c.deproject_screen_position_to_world(a[1] * w, a[2] * h)
            there = unreal.MathLibrary.conv_vector_to_rotator(way)
            spot, last = eye + way * 5000.0, time.time()
            while True:
                now, r = time.time(), c.get_control_rotation()
                pitch = (r.pitch + 180.0) % 360.0 - 180.0
                dy, dp = (there.yaw - r.yaw + 180.0) % 360.0 - 180.0, (there.pitch + 180.0) % 360.0 - 180.0 - pitch
                far = math.hypot(dy, dp)
                k = 1.0 if far < 0.001 else min(1.0, TURN * max(now - last, 0.001) / far)
                last = now
                c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=max(-80.0, min(80.0, pitch + dp * k)), yaw=r.yaw + dy * k))
                film()
                yield 0.0
                if k >= 1.0:
                    break
            yield 0.05
            at = c.project_world_location_to_screen(spot, False)
            at = at if at is None or hasattr(at, "x") else at[-1]
            if at is not None:
                state["aim"] = {"size": [w, h], "asked": [round(a[1] * w, 1), round(a[2] * h, 1)], "off_by": [round(at.x - w / 2.0, 2), round(at.y - h / 2.0, 2)]}
        elif kind == "goto":
            who = find(amount)
            if who is None:
                state["why"] = "Nothing here has '%s' in its name." % amount
                break
            yield from m.stand_in_front(who, float(a[2]))
        elif kind == "wait":
            end += amount
            while time.time() < end:
                film()
                yield 0.0
        else:
            m.key(kind, 0.12)
            end += 1.0
            while time.time() < end:
                film()
                yield 0.0
    t0 = time.time()
    while (m.pawn() is None or m.controller() is None) and time.time() - t0 < 20:
        yield 0.2
    if time.time() - t0 > 0.5:
        yield 2.0
    film(True)
    yield 0.12
    freeze(True)
    t0 = time.time()
    while time.time() - t0 < 6 and not all(os.path.exists(os.path.join(SHOTS, f + ".png")) for f in frames):
        yield 0.05
    return frames, state


def main_steps():
    while m.pawn() is None:
        yield 0.05
    yield 1.5
    close_menus()
    if not (yield from m.start_hero("warrior", "Rowan")):
        return
    yield 1.0
    close_menus()
    n = 0
    frames, st = yield from play(0, [["wait", 0.7]])
    row = truth(0, {})
    with open(RUN + "/answer_0.tmp", "w") as f:
        json.dump({"frames": frames, "look": st.get("look"), "passed": list(st.get("passed", {}).values()), "x": row.get("x"), "y": row.get("y"), "yaw": row.get("yaw"), "pitch": row.get("pitch"), **words_up()}, f)
    os.replace(RUN + "/answer_0.tmp", RUN + "/answer_0.json")
    while True:
        n += 1
        path = RUN + "/order_%d.json" % n
        t0 = time.time()
        while not os.path.exists(path):
            if os.path.exists(RUN + "/STOP") or time.time() - t0 > 240.0:
                freeze(False)
                return
            yield 0.05
        yield 0.03
        with open(path, encoding="utf-8") as f:
            acts = json.load(f)["acts"]
        t0 = time.time()
        frames, st = yield from play(n, acts)
        extra = {"acts": acts, "took": round(time.time() - t0, 2)}
        extra["look"], extra["passed"] = st.get("look"), list(st.get("passed", {}).values())
        if "aim" in st:
            extra["aim"] = st["aim"]
        if "look_error" in st:
            extra["look_error"] = st["look_error"]
        if "air" in st:
            extra["in_air_at"] = st["air"]
        row = truth(n, extra)
        with open(RUN + "/answer_%d.tmp" % n, "w") as f:
            json.dump({"frames": frames, "why": st.get("why", ""), "look": st.get("look"), "passed": list(st.get("passed", {}).values()), "x": row.get("x"), "y": row.get("y"), "yaw": row.get("yaw"), "pitch": row.get("pitch"), **words_up()}, f)
        os.replace(RUN + "/answer_%d.tmp" % n, RUN + "/answer_%d.json" % n)


m.run(main_steps, limit=1620.0)
