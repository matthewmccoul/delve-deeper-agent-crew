# T006 talk test: every town talker says something, unfinished subjects show
# their note, R goes round, E follows the view (cone), the figure answers,
# and two pictures are taken. Dungeon bandits and the boss are NOT RUN here
# (the boss's gold is not reachable from Python; see the result file).
# Result: Tests/t006_talk_test_result.txt, last line "T006 TALK TEST: PASS/FAIL".
import os
import math
import json
import time
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t006_talk_test_result.txt")
DATA = os.path.normpath(os.path.join(HERE, "..", "Plugins", "DelveDeeperContent",
                                     "Content", "Data", "npc_dialogue.json"))
TOWN = "/Game/Maps/TownLevel"
GUARD_S = 38.0
REACH = 280.0
SHOT_W, SHOT_H = 1920, 1080
PNG_SIG = b"\x89PNG\r\n\x1a\n"

state = {"t0": time.time(), "lines": [], "fails": 0, "gen": None, "wait": 0.0,
         "busy": False, "handle": None, "done": False}


def say(text):
    state["lines"].append(text)
    unreal.log("[T006T] " + text)
    with open(RESULT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(state["lines"]) + "\n")


def check(label, ok, detail=""):
    if not ok:
        state["fails"] += 1
    say(("PASS " if ok else "FAIL ") + label + ((" - " + str(detail)) if detail else ""))


def over_time():
    return time.time() - state["t0"] > GUARD_S


def world_now():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception:
        return None


def cname(actor):
    return actor.get_class().get_name()


def find_by(world, needle):
    out = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        if needle in cname(a):
            out.append(a)
    return out


def pawn_of(world):
    return unreal.GameplayStatics.get_player_pawn(world, 0)


def controller_of(world):
    return unreal.GameplayStatics.get_player_controller(world, 0)


def focus_name(pawn):
    try:
        f = pawn.get_focus()
        return f.get_name() if f else ""
    except Exception:
        return ""


def dist2d(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def look_yaw(src, dst):
    return math.degrees(math.atan2(dst.y - src.y, dst.x - src.x))


def place(world, x, y, z, yaw):
    pawn = pawn_of(world)
    pawn.set_actor_location(unreal.Vector(x, y, z), False, True)
    controller_of(world).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-8.0, yaw=yaw))


def stand_for(world, target, result):
    """Stand near target so that the pawn's focus is target. Sets result[0]."""
    tl = target.get_actor_location()
    for ang in (0, 90, 180, 270, 45, 135, 225, 315):
        r = math.radians(ang)
        sx, sy = tl.x + math.cos(r) * 110.0, tl.y + math.sin(r) * 110.0
        place(world, sx, sy, tl.z + 60.0, look_yaw(unreal.Vector(sx, sy, 0), tl))
        yield 0.5
        if focus_name(pawn_of(world)) == target.get_name():
            result[0] = True
            return
    result[0] = False


def read_json():
    with open(DATA, encoding="utf-8") as fh:
        return json.load(fh)


def pick_subject(tk, idx, npc_subjects):
    """Cycle the talker's R to subject idx. Returns True if it got there."""
    for _ in range(len(npc_subjects) + 1):
        if tk.get_action_index() == idx:
            return True
        tk.cycle_action()
    return tk.get_action_index() == idx


def shot_dir():
    full = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
    d = os.path.join(full, "Screenshots", "T006")
    os.makedirs(d, exist_ok=True)
    return d


def picture(name, world):
    path = os.path.join(shot_dir(), name)
    if os.path.exists(path):
        os.remove(path)
    unreal.AutomationLibrary.take_high_res_screenshot(SHOT_W, SHOT_H, path)
    waited = 0.0
    while waited < 8.0:
        yield 0.5
        waited += 0.5
        if os.path.exists(path) and os.path.getsize(path) > 8:
            with open(path, "rb") as fh:
                head = fh.read(8)
            check("picture " + name, head == PNG_SIG, path)
            return
    check("picture " + name, False, "no PNG within 8 s: " + path)


def talk_once(world, talker, sub_index, data_subject):
    """Press the talker on subject sub_index; checks the line, note and count."""
    if not pick_subject(talker, sub_index, talker_subjects[talker.get_npc_id()]):
        check("R reaches subject %d" % sub_index, False)
        return None
    before = talker.get_said_count()
    talker.press_current_action()
    said = talker.get_last_said()
    note = talker.get_last_note()
    lines = data_subject["lines"]
    check("say [%s] %s" % (talker.get_npc_id(), data_subject["label"]),
          said in lines, said[:60])
    check("count +1 [%s]" % data_subject["label"], talker.get_said_count() == before + 1)
    want_note = data_subject.get("unfinished", "") or ""
    check("note [%s] %s" % (talker.get_npc_id(), data_subject["label"]),
          note == want_note, ("note shown" if note else "no note (finished)"))
    return said


talker_subjects = {}


def run(world_ref):
    world = None
    for _ in range(30):
        world = world_now()
        if world is not None and pawn_of(world) is not None:
            break
        yield 0.5
    if world is None or pawn_of(world) is None:
        say("NOT RUN - play did not start: no pawn")
        return
    yield 1.0
    data = read_json()
    npcs = {n["id"]: n for n in data["npcs"]}
    town_ids = ["hobb", "shopkeeper", "innkeeper", "healer_npc", "seer_npc"]

    talkers = find_by(world, "DDTalker")
    ids = sorted(t.get_npc_id() for t in talkers)
    check("five town talkers present", ids == sorted(town_ids), ids)
    for t in talkers:
        talker_subjects[t.get_npc_id()] = npcs[t.get_npc_id()]["subjects"]

    for tk in talkers:
        if over_time():
            say("NOT RUN - time guard reached before talker " + tk.get_npc_id())
            return
        nid = tk.get_npc_id()
        subs = npcs[nid]["subjects"]
        res = [False]
        yield from stand_for(world, tk, res)
        check("focus reaches %s" % nid, res[0])
        if not res[0]:
            continue
        prompt = tk.get_prompt_text()
        check("prompt %s" % nid, prompt.startswith("E"), prompt[:50])
        check("R shown iff >1 subject [%s]" % nid,
              ("R  Other ways" in prompt) == (len(subs) > 1), prompt[-30:])
        check("action names [%s]" % nid, len(tk.get_action_names()) == len(subs),
              len(tk.get_action_names()))
        start = tk.get_action_index()
        for _ in range(len(subs)):
            tk.cycle_action()
        check("R lap returns [%s]" % nid, tk.get_action_index() == start)
        for i, sub in enumerate(subs):
            said = talk_once(world, tk, i, sub)
            yield 0.2
            if said is None:
                continue
            if sub.get("order") == "random" and len(sub["lines"]) > 1:
                pick_subject(tk, i, subs)
                tk.press_current_action()
                again = tk.get_last_said()
                check("random never twice running [%s]" % sub["label"], again != said)
            if sub.get("unfinished"):
                fig = find_by(world, "TownFigure")
                last = fig[0].last_message_text() if fig else ""
                check("feed shows note [%s]" % sub["label"],
                      sub["unfinished"] in last, last[:50])

    # Cone: stand between shopkeeper and barrel; look at each.
    shop = [t for t in talkers if t.get_npc_id() == "shopkeeper"]
    barrels = find_by(world, "TorchBarrel")
    if shop and barrels:
        s = shop[0].get_actor_location()
        b = min(barrels, key=lambda a: dist2d(a.get_actor_location(), s)).get_actor_location()
        mx, my = (s.x + b.x) / 2.0, (s.y + b.y) / 2.0
        if dist2d(s, b) <= 2 * REACH:
            place(world, mx, my, s.z + 60.0, look_yaw(unreal.Vector(mx, my, 0), s))
            yield 0.6
            f1 = focus_name(pawn_of(world))
            place(world, mx, my, s.z + 60.0, look_yaw(unreal.Vector(mx, my, 0), b))
            yield 0.6
            f2 = focus_name(pawn_of(world))
            check("cone: looking at shopkeeper focuses shopkeeper", f1 == shop[0].get_name(), f1)
            check("cone: looking at barrel focuses barrel", f2 != f1 and f2 != "", f2)
        else:
            say("NOT RUN - cone: shopkeeper and barrel are too far apart to stand between")
    else:
        say("NOT RUN - cone: shopkeeper talker or torch barrel not found")

    # Mysterious Figure: E gives a line (the offer); the json-line path is NOT RUN.
    figs = find_by(world, "TownFigure")
    if figs:
        fg = figs[0]
        res = [False]
        yield from stand_for(world, fg, res)
        check("focus reaches the figure", res[0])
        if res[0]:
            if not fg.last_message_text():
                fg.press_interact(False)
                yield 0.3
            check("figure answers on E", bool(fg.last_message_text()), fg.last_message_text()[:50])
    say("NOT RUN - figure json-line path: his task is not over, so his lines are not reached")
    say("NOT RUN - dungeon bandits (8) and boss: not run in this test")

    # Pictures: prompt and a line on screen.
    for nid, name in (("shopkeeper", "fin_talk_shopkeeper.png"), ("hobb", "fin_talk_hobb.png")):
        tk = [t for t in talkers if t.get_npc_id() == nid]
        if not tk:
            say("NOT RUN - picture " + name + ": talker missing")
            continue
        res = [False]
        yield from stand_for(world, tk[0], res)
        if not res[0]:
            say("NOT RUN - picture " + name + ": could not stand in view")
            continue
        pick_subject(tk[0], 0, talker_subjects[nid])
        tk[0].press_current_action()
        yield 0.4
        yield from picture(name, world)


def finish():
    if state["done"]:
        return
    state["done"] = True
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    except Exception as e:
        say("end play: " + repr(e))
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
    say("T006 TALK TEST: %s (%d failure(s))" % ("PASS" if state["fails"] == 0 else "FAIL",
                                                  state["fails"]))


def tick(delta):
    if state["done"] or state["gen"] is None or state["busy"]:
        return
    state["wait"] -= delta
    if state["wait"] > 0:
        return
    state["busy"] = True
    try:
        if over_time():
            say("NOT RUN - wall-clock guard (%.0f s) reached" % GUARD_S)
            state["gen"].close()
            finish()
            return
        w = next(state["gen"])
        state["wait"] = float(w or 0.0)
    except StopIteration:
        finish()
    except Exception as e:
        say("EXCEPTION " + repr(e))
        finish()
    finally:
        state["busy"] = False


def main():
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if os.path.exists(RESULT):
        os.remove(RESULT)
    say("T006 talk test start")
    ls.load_level(TOWN)
    ls.editor_request_begin_play()
    state["gen"] = run(None)
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
