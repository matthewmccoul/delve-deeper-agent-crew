# T003 door checks, run qa-doors-s0 (task T003-qa-doors-s0, author: development-qa-tester). Not a play test.
# Reads, in one editor run: e16 (plain, no slab: Q1), e09 secret slab before find (Q2), e13 stuck slab before break (Q4),
# the e08 storeroom door at load (Q6 setup), validate_floor/load_floor (Q7, same calls as shell_checks_test.py).
# Q6 routes are read at component level only (DDPuzzleComponent.open_other), labelled as such; the E/Q/M routes are NOT RUN.
# Q3 (find e09) and Q5 (break e13) are NOT RUN: the director's FindSecretDoor / BreakStuckDoor are not Python-callable.
# Writes Tests/doors_checks_result.txt. The last line is: DONE: <n> failure(s).
import os
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "doors_checks_result.txt")
MAP = "floor1_map.json"

lines = []
fails = 0
nrun = 0


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDDOORS] " + str(msg))


def check(name, ok, detail=""):
    global fails
    if not ok:
        fails += 1
    log(("PASS " if ok else "FAIL ") + name + (("  | " + str(detail)) if detail != "" else ""))


def not_run(name, reason, supplier):
    global nrun
    nrun += 1
    log("NOT RUN " + name + "  | reason: " + reason + "  | supplier: " + supplier)


def section(name, fn):
    try:
        fn()
    except Exception:
        check(name + " raised", False, traceback.format_exc())


def tag_list(actor):
    return [str(t) for t in actor.tags]


def tag_value(actor, prefix):
    for s in tag_list(actor):
        if s.startswith(prefix):
            return s[len(prefix):]
    return None


def level_actors():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    return list(sub.get_all_level_actors())


def actors_with_id(door_id, door_type=None):
    out = []
    for a in level_actors():
        if tag_value(a, "DDId:") == door_id:
            if door_type is None or ("DDDoor:" + door_type) in tag_list(a):
                out.append(a)
    return out


def read_hidden(actor):
    # In-game hidden flag. Returns (ok, value, detail). A read that raises is reported, not guessed.
    last = ""
    for prop in ["hidden", "b_hidden"]:
        try:
            return True, bool(actor.get_editor_property(prop)), "property " + prop
        except Exception as ex:
            last = str(ex)
    return False, None, last


def read_collision(actor):
    try:
        return True, bool(actor.get_actor_enable_collision()), "get_actor_enable_collision"
    except Exception as ex:
        return False, None, str(ex)


def describe(actors):
    return "n=%d names=%s" % (len(actors), [a.get_name() for a in actors])


# ---------- Q7: validator and loader (same calls as shell_checks_test.py E1) ----------

def test_q7_floor_data():
    r = unreal.DDMapLibrary.validate_floor(MAP)
    problems = list(r) if r is not None else None
    check("Q7 D1/D2 ValidateFloor: no problems", problems is not None and len(problems) == 0,
          "problems=%s" % (problems if problems is not None else "returned false"))
    r = unreal.DDMapLibrary.load_floor(MAP)
    nodes, edges, err = r if r is not None else ([], [], "returned false")
    check("Q7 D1/D2 LoadFloor: 18 nodes, 16 edges, no error",
          r is not None and len(nodes) == 18 and len(edges) == 16 and not err,
          "nodes=%d edges=%d err=%s" % (len(nodes), len(edges), err))


# ---------- Q1, Q2, Q4, Q6 setup: read door state after build_floor ----------

def test_floor_doors():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = sub.spawn_actor_from_class(unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    check("Spawn DDFloorMapActor (door run)", actor is not None)
    if actor is None:
        return
    try:
        actor.build_floor()

        # Q1 (D7): plain door e16 has no slab. Absent = open gap.
        e16 = actors_with_id("e16")
        check("Q1 D7 e16 (plain) has no door slab: no actor tagged DDId:e16 in the world",
              len(e16) == 0, describe(e16))
        plain = [a for a in level_actors() if "DDDoor:plain" in tag_list(a)]
        check("D7 no slab tagged DDDoor:plain anywhere (all plain doors are open gaps)",
              len(plain) == 0, describe(plain))

        # Q2 (D4, before find) and Q4 (D5, before break): slab drawn (not hidden) and solid (collision on).
        for door_id, door_type, label in [("e09", "secret", "Q2 D4 before find"),
                                          ("e13", "stuck", "Q4 D5 before break")]:
            slabs = actors_with_id(door_id, door_type)
            check("%s: one %s slab for %s present" % (label, door_type, door_id), len(slabs) == 1, describe(slabs))
            if len(slabs) != 1:
                continue
            a = slabs[0]
            ok_h, hidden, hd = read_hidden(a)
            if ok_h:
                check("%s: %s slab not hidden (drawn)" % (label, door_id), hidden is False, "hidden=%s via %s" % (hidden, hd))
            else:
                not_run("%s: %s slab drawn (hidden flag)" % (label, door_id),
                        "in-game hidden flag not readable from Python (%s)" % hd, "Software Engineer")
            ok_c, col, cd = read_collision(a)
            if ok_c:
                check("%s: %s slab collision on (solid)" % (label, door_id), col is True, "collision=%s via %s" % (col, cd))
            else:
                not_run("%s: %s slab collision read" % (label, door_id),
                        "collision read raised: %s" % cd, "Software Engineer")

        # Q6 setup: storeroom door e08 is closed at load (locked slab present; storeroom door piece present).
        e08 = actors_with_id("e08", "locked")
        check("Q6 setup: e08 storeroom door slab present at load (DDDoor:locked)", len(e08) == 1, describe(e08))
        sd = [a for a in level_actors() if "DDType:storeroom_door" in tag_list(a)]
        check("Q6 setup: storeroom door piece present at load (DDType:storeroom_door)", len(sd) >= 1, describe(sd))
    finally:
        actor.clear_floor()
        left = [a for a in level_actors() if tag_value(a, "DDId:") in ("e08", "e09", "e13", "e16")]
        check("Cleanup: ClearFloor removes door slabs", len(left) == 0, describe(left))


# ---------- Q6: storeroom routes, component level only ----------

def test_q6_component_routes():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    outer = sub.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
    try:
        for route in ["pick_lock", "break", "magic_key"]:
            tag = "Q6 component only (route %s; NOT the E/Q/M key path)" % route
            pz = unreal.new_object(unreal.DDPuzzleComponent, outer)
            log("  PuzzleFile='%s' MapFile='%s'" % (pz.get_editor_property("puzzle_file"), pz.get_editor_property("map_file")))
            r = pz.load_puzzle()
            check(tag + ": puzzle loads", r is not None and pz.is_loaded(), "out=%s" % (r,))
            check(tag + ": e08 closed at load", not pz.is_door_open(), "state=%s" % pz.get_state_name())
            o1 = pz.open_other(route)
            check(tag + ": first open opens the door via the route",
                  pz.is_door_open() and pz.get_opened_via() == route,
                  "result=%s open=%s via=%s" % (o1, pz.is_door_open(), pz.get_opened_via()))
            o2 = pz.open_other(route)
            check(tag + ": second call does not re-lock (door still open, same route)",
                  pz.is_door_open() and pz.get_opened_via() == route,
                  "result=%s open=%s via=%s" % (o2, pz.is_door_open(), pz.get_opened_via()))
            xp = pz.claim_xp()
            check(tag + ": no reward (ClaimXp empty after the route)", str(xp) == "", "claim_xp=%r" % (xp,))
    finally:
        outer.destroy_actor()


# ---------- NOT RUN rows ----------

def test_not_run_rows():
    not_run("Q3 D4 find e09 via FindSecretDoor (slab hidden, collision off, new_room drawn, RevealPieces('e09') not called, one log line)",
            "DDDemoDirector::FindSecretDoor(const FString&) is plain C++ (not UFUNCTION) in DDDemoDirector.h; "
            "the director exists only at Play, not in the editor world; no Python path to E on the e09 marker",
            "Software Engineer (Python-callable hook or play-in-editor input path); Producer (accept the test hook)")
    not_run("Q5 D5 break e13 via BreakStuckDoor (slab hidden, collision off, one log line)",
            "DDDemoDirector::BreakStuckDoor() is private C++ (not UFUNCTION); director exists only at Play; "
            "no Python path to E on the e13 marker",
            "Software Engineer (Python-callable hook or play-in-editor input path); Producer")
    not_run("Q6 route E (break) on e08 through the key path (opens once, no re-lock, no reward)",
            "ADDDemoDirector::HandleInteract is not Python-callable and keys are Enhanced Input bound at Play; "
            "only the component call DDPuzzleComponent.open_other('break') is reachable (see component row)",
            "Software Engineer (Python-callable hook for ADDDemoInteractable::Interact or a play input path)")
    not_run("Q6 route Q (pick_lock) on e08 through the key path (opens once, no re-lock, no reward)",
            "same as route E: no Python path to Interact(true) on the e08 storeroom door",
            "Software Engineer (Python-callable hook or play input path)")
    not_run("Q6 route M (magic_key) on e08 through the key path (opens once, no re-lock, no reward)",
            "ADDDemoDirector::HandleMagicInteract(ADDDemoInteractable*) is plain C++ and not reachable from Python; "
            "M binding is in DDDemoCharacter (Enhanced Input, Play only)",
            "Software Engineer (Python-callable hook or play input path); Producer (M binding is outside the notes list)")


def main():
    section("Q7 validator and loader", test_q7_floor_data)
    section("Q1 Q2 Q4 Q6 setup: floor doors", test_floor_doors)
    section("Q6 component routes", test_q6_component_routes)
    section("NOT RUN rows", test_not_run_rows)
    log("NOT RUN count: %d" % nrun)
    log("DONE: %d failure(s)" % fails)


try:
    main()
finally:
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
