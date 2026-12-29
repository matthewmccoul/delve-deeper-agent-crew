"""walk_up_test: the ready-made test. It walks up to something, presses keys, and takes a picture or a GIF. It shows; it doesn't judge.

What to do is in Tests/walk_up.json:
    {"who": "shopkeeper", "press": ["E"], "seconds": 6, "gif": true, "place": "town"}
who      part of the name of the thing to walk up to (a talker's id, or the actor's name)
press    the keys, in order, about two seconds apart. Leave it empty just to look.
seconds  how long to go on watching after the last key (6 if it isn't there)
gif      about 3 frames a second while watching. unreal_test.sh joins them into walk_up.gif and side_by_side.png.
place    "town" or "dungeon"
stand    how far away to stop, in cm (250 if it isn't there; E reaches 280)
back     how far to step back after the last key, in cm, to see the whole of something big. Leave it out to stay.
By the Producer, December 28, 2026."""
import glob, json, os, sys, time
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Tests"))
import dd_moves as m

with open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Tests", "walk_up.json"), encoding="utf-8-sig") as f:
    DO = json.load(f)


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


def close_menus():
    for x in unreal.ObjectIterator(unreal.DDMenu):
        try:
            if not x.get_name().startswith("Default__") and x.is_open():
                x.close()
        except Exception:
            pass


def main_steps():
    folder = m._shot_folder()
    os.makedirs(folder, exist_ok=True)
    for old in glob.glob(os.path.join(folder, "walkup_*.png")):
        os.remove(old)
    while m.pawn() is None:
        yield 0.05
    yield 1.5
    close_menus()
    if not (yield from m.start_hero("warrior", "Rowan")):
        return
    yield 0.5
    close_menus()
    if str(DO.get("place", "town")).lower() == "dungeon":
        yield from m.go_down()
        yield 2.0
    who = find(DO["who"])
    if who is None:
        m.say("find", "NOT RUN", "nothing here has '%s' in its name" % DO["who"])
        return
    stop = float(DO.get("stand", 250.0))
    yield from m.stand_in_front(who, stop + 250.0)
    n, t0 = 0, time.time()

    def frame():
        nonlocal n
        m.cmd("dd.shot walkup_%03d" % n)
        n += 1

    gif, keys = bool(DO.get("gif")), list(DO.get("press", ["E"]))
    if gif:
        frame()
    m.key("W", 0.7)
    for _ in range(4):
        yield 0.33
        if gif:
            frame()
    yield from m.stand_in_front(who, stop)
    ok, prompt = m.call(who, "get_prompt_text")
    if not ok or not str(prompt).strip():
        # The words may belong to a part standing with the thing and not to the thing itself: ask the nearest one within 2 m.
        at, near = who.get_actor_location(), []
        for a in unreal.GameplayStatics.get_all_actors_of_class(m.world(), unreal.Actor):
            if (a.get_actor_location() - at).length() <= 200.0:
                ok2, words = m.call(a, "get_prompt_text")
                if ok2 and str(words).strip():
                    near.append(((a.get_actor_location() - at).length(), a.get_name(), str(words)))
        prompt = min(near)[2] if near else "the test could not read a prompt here; look at the picture"
    m.say("the prompt", "SEEN", str(prompt))
    back = float(DO.get("back", 0.0))
    left, since, last = float(DO.get("seconds", 6.0)), 99.0, None
    while left > 0.0 or keys:
        if keys and since >= 2.0:
            k = keys.pop(0)
            m.key(k, 0.2)
            m.say("pressed", "SEEN", k)
            since = 0.0
            left = float(DO.get("seconds", 6.0))
        if back and not keys and since >= 0.6:
            yield from m.stand_in_front(who, back)
            back = 0.0
        yield 0.33
        since += 0.33
        left -= 0.33
        if gif:
            frame()
        ok, said = m.call(who, "get_last_said")
        if ok and said and str(said) != last:
            last = str(said)
            m.say("it said", "SEEN", last)
            if not gif:
                frame()
                yield 1.0
    if not gif:
        frame()
    yield 2.0


m.run(main_steps, limit=240.0)
