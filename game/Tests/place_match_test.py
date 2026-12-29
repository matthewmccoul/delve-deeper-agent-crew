# T004 placement read-back (play in editor). Starts play in the editor, waits on the editor tick, reads the
# player pawn, ends play, then reads the "[DemoPlace]" lines the director wrote to the editor log in BeginPlay
# (one per placed interactable and static mesh actor: name, id, world position, scale). Each placed element is
# compared with the reference formula: 800 pitch, 700 rooms, room rect = node cell +/- 350 (spans widen it).
# Expected values were worked from Plugins/DelveDeeperContent/Content/Data/floor1_map_squares.json.
# Read-back only: no test hooks in game code. Writes Tests/place_match_result.txt.
import os
import re
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "place_match_result.txt")
POS_TOL = 1.0
SCALE_TOL = 0.02
WAIT_S = 6.0
lines = []
state = {"handle": None, "phase": 0, "t0": 0.0}

# (label, id in the log or None, expected position, expected scale)
EXPECT = [
    ("start platform (31 x 63 x 0.2 cube)", None, (1200.0, -4700.0, 0.0), (31.0, 63.0, 0.2)),
    ("stepping stone 1 (400 square)", None, (1400.0, -1216.67, 0.0), (4.0, 4.0, 0.2)),
    ("stepping stone 2 (400 square)", None, (1600.0, -683.33, 0.0), (4.0, 4.0, 0.2)),
    ("storeroom seal", None, (0.0, 3200.0, 160.0), (6.8, 6.8, 3.0)),
    ("door e08 (hall pair smelter_hall-storeroom)", "e08", (400.0, 3200.0, 110.0), (0.15, 2.0, 2.0)),
    ("e09 secret marker (smelter_hall-new_room mid)", "e09", (800.0, 3600.0, 110.0), (0.05, 0.05, 0.05)),
    ("e13 stuck marker (hidden_cache-toll_hall mid)", "e13", (2000.0, 4000.0, 110.0), (0.05, 0.05, 0.05)),
    ("ore lift pillar (+,+)", None, (2725.0, 2725.0, 160.0), (0.25, 0.25, 3.0)),
    ("ore lift pillar (+,-)", None, (2725.0, 2075.0, 160.0), (0.25, 0.25, 3.0)),
    ("ore lift pillar (-,+)", None, (2075.0, 2725.0, 160.0), (0.25, 0.25, 3.0)),
    ("ore lift pillar (-,-)", None, (2075.0, 2075.0, 160.0), (0.25, 0.25, 3.0)),
    ("ore lift drum", None, (2400.0, 2400.0, 45.0), (1.4, 1.4, 0.7)),
]
START_EXPECT = (1200.0, -2050.0, 110.0)
LINE_RE = re.compile(r"\[DemoPlace\] (.*?) id=(\S+) pos=X=(-?[\d.]+) Y=(-?[\d.]+) Z=(-?[\d.]+) scale=(.*)$")
VEC_RE = re.compile(r"X=(-?[\d.]+) Y=(-?[\d.]+) Z=(-?[\d.]+)")


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDPLACE] " + str(msg))


def find_log():
    for folder in (unreal.Paths.project_log_dir, lambda: os.path.join(unreal.Paths.project_saved_dir(), "Logs")):
        try:
            return os.path.join(folder(), "DelveDeeperTest.log")
        except Exception:
            pass
    return None


def read_from(path, offset):
    if not path or not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        f.seek(offset)
        return f.read().decode("utf-8", errors="replace").replace("\r", "")


def near(a, b, tol):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def parse_places(text):
    found = []
    for raw in text.split("\n"):
        m = LINE_RE.search(raw)
        if not m:
            continue
        name, ident = m.group(1), m.group(2)
        pos = (float(m.group(3)), float(m.group(4)), float(m.group(5)))
        sm = VEC_RE.search(m.group(6))
        scale = (float(sm.group(1)), float(sm.group(2)), float(sm.group(3))) if sm else None
        found.append({"name": name, "id": ident, "pos": pos, "scale": scale})
    return found


def analyse():
    text = read_from(state.get("log_path"), state.get("offset", 0))
    places = parse_places(text)
    log("DemoPlace lines read from the editor log: %d" % len(places))
    if not places:
        log("PLACEMENT: DIFFERS")
        log("DIFFERS: no [DemoPlace] lines in the editor log; play may not have started the director (see log).")
        return
    used = set()
    diffs = []
    for label, ident, want_pos, want_scale in EXPECT:
        best = None
        for i, p in enumerate(places):
            if i in used:
                continue
            if ident is not None:
                if p["id"] != ident:
                    continue
            elif not near(p["pos"], want_pos, POS_TOL):
                continue
            best = i
            break
        if best is None:
            log("%s: expected pos %s scale %s; NOT FOUND in the play world" % (label, want_pos, want_scale))
            diffs.append("%s: not found" % label)
            continue
        used.add(best)
        p = places[best]
        pos_ok = near(p["pos"], want_pos, POS_TOL)
        scale_ok = p["scale"] is None or near(p["scale"], want_scale, SCALE_TOL)
        log("%s: printed %s %s pos %s (expected %s) scale %s (expected %s) id=%s"
            % (label, p["name"], "OK" if pos_ok else "OFF", p["pos"], want_pos,
               p["scale"] if p["scale"] else "not printed", want_scale, p["id"]))
        if not pos_ok or not scale_ok:
            diffs.append("%s: pos %s vs %s, scale %s vs %s" % (label, p["pos"], want_pos, p["scale"], want_scale))
    extra = [p for i, p in enumerate(places) if i not in used]
    log("other placed actors in the play world (not in the expected list): %d" % len(extra))
    for p in extra:
        log("  extra: %s id=%s pos %s scale %s" % (p["name"], p["id"], p["pos"], p["scale"]))
    if state.get("pawn") is None:
        diffs.append("start position: NOT READ (%s)" % state.get("pawn_note", "no pawn position"))
    elif not near(state["pawn"], START_EXPECT, POS_TOL):
        diffs.append("start position: printed %s vs expected %s" % (state["pawn"], START_EXPECT))
    else:
        log("start position: printed %s (expected %s) OK" % (state["pawn"], START_EXPECT))
    if diffs:
        log("PLACEMENT: DIFFERS")
        for d in diffs:
            log("DIFFERS: " + d)
    else:
        log("PLACEMENT: MATCHES")


def finish():
    try:
        unreal.unregister_slate_post_tick_callback(state["handle"])
    except Exception as error:
        log("could not unregister the tick: %s" % error)
    try:
        analyse()
    except Exception:
        log("analysis failed:\n" + traceback.format_exc())
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def tick(delta_seconds):
    try:
        if state["phase"] == 0:
            if time.time() - state["t0"] < WAIT_S:
                return
            try:
                world = unreal.EditorLevelLibrary.get_game_world()
                pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
                loc = pawn.get_actor_location()
                state["pawn"] = (round(loc.x, 2), round(loc.y, 2), round(loc.z, 2))
            except Exception as error:
                state["pawn"] = None
                state["pawn_note"] = "pawn read failed: %s" % error
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
            state["phase"] = 1
            state["t1"] = time.time()
            return
        if time.time() - state["t1"] < 2.0:
            return
        finish()
    except Exception:
        log("tick failed:\n" + traceback.format_exc())
        try:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        except Exception:
            pass
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")


def main():
    state["log_path"] = find_log()
    state["offset"] = os.path.getsize(state["log_path"]) if state["log_path"] and os.path.exists(state["log_path"]) else 0
    log("editor log: %s (start offset %d)" % (state["log_path"], state["offset"]))
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
    except Exception:
        log("NOT RUN - editor_request_begin_play failed:\n" + traceback.format_exc())
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        return
    state["t0"] = time.time()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    log("play requested; reading the play world after %.0f seconds" % WAIT_S)


main()
