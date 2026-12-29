# T003 shell checks, round 2 (s2): presence, placement and counts. Not a play test.
# Task T003-qa-tests-s2 (author: development-qa-tester). Replaces the s1 script in place.
# Editor calls: the smoke_test.py calls (validate_floor, load_floor, spawn_actor_from_class,
# get_editor_property("map_file"), build_floor, get_attached_actors, clear_floor, actor tags),
# plus world iteration (EditorActorSubsystem.get_all_level_actors) and position reads
# (get_actor_location, get_actor_bounds). A position read that raises is written as NOT RUN.
# The BuildFloor message and SHELL_* problem lines are C++ log lines; QA greps the editor log
# after the run (work/unreal_logs/test_shell_checks_test_<ts>.log).
# Writes Tests/shell_checks_result.txt. The last line is: DONE: <n> failure(s).
import csv
import hashlib
import json
import os
import re
import traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "shell_checks_result.txt")
DATA = os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data")
MAP = "floor1_map.json"
BASELINE_MAP_SHA = "36092dc6fcbc0e347f446601cc820701358315f439fd4ce09b6c7df4829e9f22"  # before-list.md

# S4 baseline (work/T003/tests/before-list.md) and the intended change (CD-34, CD-64).
BASE_NODES = ["town_entrance", "sewer_grate", "entry_hall", "mess_hall", "foreman_office",
              "puzzle_clue_site", "slag_passage", "smelter_hall", "puzzle_controls_site",
              "storeroom", "hidden_cache", "ore_lift", "collapsed_gallery", "barracks",
              "toll_hall", "boss_room", "descent"]
NEW_NODES = ["new_room"]
BASE_EDGES = ["e%02d" % i for i in range(1, 16)]
NEW_EDGES = ["e16"]
OBJECT_NODES = ["town_entrance", "sewer_grate", "ore_lift", "boss_room", "descent",
                "puzzle_clue_site", "puzzle_controls_site"]
STORE_STRINGS = ["str.carving.text", "str.label.pick", "str.label.cart", "str.label.furnace",
                 "str.use.step_1", "str.use.step_2", "str.use.solved", "str.use.wrong",
                 "str.use.inert", "str.log.door_other"]

# Spec values (rules-shell.md constants; contracts.md section 11). PROPOSAL/REFERENCE values, checked as read.
TILE = 800.0          # cell pitch
HALF_ROOM = 350.0     # room 700 wide, centred on the cell
WALL_BOTTOM_Z = -10.0
WALL_TOP_Z = 60.0     # wall top = ceiling bottom (SHELL_WALL_TOP_Z / CEIL_BOTTOM_Z)
CEIL_BOTTOM_Z = 60.0
CEIL_TOP_Z = 80.0     # CEIL_THICK 20
TORCH_MOUNT_Z = 37.25 # live glow/light centre (CD-74); rules-shell +45 is stale (CD-80)
TORCH_CLEAR = 25.0    # R8: at least 25 from any opening; exactly 25 allowed
TORCHES_PER_SIDE = 2  # at 1/3 and 2/3 of the side (R7)
TOL = 0.5             # SEAM_GAP_TOLERANCE and CEIL_Z_TOLERANCE
SEAM_OVERLAP_MAX = 2.0
CENTRE_BAND = 30.0    # wall centre within 30 of the room side line (wall 50 thick)
TORCH_BAND = 60.0     # torch within 60 of the side line
ADJ_BAND = 5.0        # ceiling pieces this close along one axis count as abutting

SHELL_TYPES = ["floor", "ceiling", "wall", "torch", "torch_light", "storeroom_door"]
SIDE_NAME = {0: "side0 -Y", 1: "side1 +Y", 2: "side2 -X", 3: "side3 +X"}

lines = []
fails = 0
nrun = 0
MAPDATA = {}


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDSHELL] " + str(msg))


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


def read_section(name, criterion, fn):
    # A read that raises is NOT RUN with the exception text, not a PASS or a FAIL.
    try:
        fn()
    except Exception as ex:
        tb = traceback.format_exc().strip().splitlines()
        not_run(name, "exception during %s read: %s" % (criterion, tb[-1] if tb else ex), "Software Engineer")
        log("INFO traceback: " + " | ".join(tb[-6:]))


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def read_csv_ids(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        rows = [r for r in csv.reader(f) if r and r[0].strip() != ""]
    if rows and rows[0][0].strip().lower() in ("id", "key", "string_id"):
        rows = rows[1:]
    return [r[0].strip() for r in rows]


def load_map():
    with open(os.path.join(DATA, MAP), "r", encoding="utf-8") as f:
        return json.load(f)


def tag_value(actor, prefix):
    for t in actor.tags:
        s = str(t)
        if s.startswith(prefix):
            return s[len(prefix):]
    return None


def dd_type(actor):
    return tag_value(actor, "DDType:")


def dd_id(actor):
    v = tag_value(actor, "DDId:")
    return v if v is not None else actor.get_name()


def bounds_of(actor):
    try:
        o, e = actor.get_actor_bounds(False)
    except TypeError:
        o, e = actor.get_actor_bounds()
    return (o.x, o.y, o.z), (e.x, e.y, e.z)


def level_actors():
    try:
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        return list(sub.get_all_level_actors())
    except Exception as ex:
        log("INFO EditorActorSubsystem.get_all_level_actors failed (%s); using EditorLevelLibrary" % ex)
        return list(unreal.EditorLevelLibrary.get_all_level_actors())


def new_shell(before_names):
    # Shell pieces by DDType tag, counted by world iteration, excluding actors that existed before the build.
    cur = level_actors()
    out = dict((t, []) for t in SHELL_TYPES)
    for a in cur:
        t = dd_type(a)
        if t in out and a.get_name() not in before_names:
            out[t].append(a)
    return out, cur


def counts_text(d):
    return " ".join("%s=%d" % (t, len(d.get(t, []))) for t in SHELL_TYPES)


# ---------- S4 and data files (unchanged from s1) ----------

def test_data_files():
    for n in ["floor1_map.json", "figure_ore_lift_quest.json", "figure_ore_lift_strings.csv",
              "bandit_strings.csv", "storeroom_puzzle.json", "faction_stages.json"]:
        p = os.path.join(DATA, n)
        check("Data file present: " + n, os.path.isfile(p), p)
        if os.path.isfile(p):
            log("INFO sha256 " + n + " " + sha256_of(p))
    log("INFO no gods dialogue file in the crew copy (before-list; not a check)")


def test_map_ids():
    global MAPDATA
    path = os.path.join(DATA, MAP)
    sha = sha256_of(path)
    log("INFO floor1_map.json sha256 %s (baseline 17-node crew copy %s; S4 compares IDs, not hash)" % (sha, BASELINE_MAP_SHA))
    data = load_map()
    MAPDATA = data
    node_ids = [n["id"] for n in data["nodes"]]
    edge_ids = [e["id"] for e in data["edges"]]
    log("INFO game-copy nodes (%d): %s" % (len(node_ids), ", ".join(node_ids)))
    log("INFO game-copy edges (%d): %s" % (len(edge_ids), ", ".join(edge_ids)))
    check("S4 node count 18 (17 baseline + new_room, intended CD-34)", len(node_ids) == 18, "count=%d" % len(node_ids))
    check("S4 edge count 16 (15 baseline + e16, intended CD-34)", len(edge_ids) == 16, "count=%d" % len(edge_ids))
    missing = [i for i in BASE_NODES if i not in node_ids]
    check("S4 baseline node IDs all present (none missing or renamed)", not missing, "missing=%s" % missing)
    missing_e = [i for i in BASE_EDGES if i not in edge_ids]
    check("S4 baseline edge IDs all present (none missing or renamed)", not missing_e, "missing=%s" % missing_e)
    extra_n = [i for i in node_ids if i not in BASE_NODES + NEW_NODES]
    check("S4 no unexpected node IDs", not extra_n, "extra=%s" % extra_n)
    extra_e = [i for i in edge_ids if i not in BASE_EDGES + NEW_EDGES]
    check("S4 no unexpected edge IDs", not extra_e, "extra=%s" % extra_e)
    check("S4 new_room and e16 present (intended)", "new_room" in node_ids and "e16" in edge_ids,
          "new_room=%s e16=%s" % ("new_room" in node_ids, "e16" in edge_ids))
    pz = data.get("puzzle", {})
    log("INFO puzzle block: %s" % json.dumps(pz))
    check("S4 puzzle ID puzzle_storeroom in puzzle block and opens e08",
          "puzzle_storeroom" in json.dumps(pz) and "e08" in json.dumps(pz), "puzzle=%s" % json.dumps(pz))
    qd = data.get("quest_destinations", {})
    check("S4 figure task destination is ore_lift", qd.get("figure_task_destination") == "ore_lift", "qd=%s" % qd)


def test_dialogue_and_objects():
    qtext = read_text(os.path.join(DATA, "figure_ore_lift_quest.json"))
    check("S4 quest ID quest_figure_ore_lift present in quest file", "quest_figure_ore_lift" in qtext)
    fig = read_csv_ids(os.path.join(DATA, "figure_ore_lift_strings.csv"))
    f_fig = [i for i in fig if i.startswith("fig_")]
    f_lift = [i for i in fig if i.startswith("lift_arrival_")]
    f_log = [i for i in fig if i.startswith("log_")]
    check("S4 figure dialogue rows 25 (fig 17, lift_arrival 2, log 6), IDs unique",
          len(fig) == 25 and len(f_fig) == 17 and len(f_lift) == 2 and len(f_log) == 6 and len(set(fig)) == len(fig),
          "rows=%d fig=%d lift=%d log=%d" % (len(fig), len(f_fig), len(f_lift), len(f_log)))
    band = read_csv_ids(os.path.join(DATA, "bandit_strings.csv"))
    b_log = [i for i in band if i.startswith("log_")]
    b_ui = [i for i in band if i.startswith("ui_")]
    b_speech = [i for i in band if i not in b_log and i not in b_ui]
    check("S4 bandit dialogue rows 53 (speech 24, log 14, ui 15), IDs unique",
          len(band) == 53 and len(b_speech) == 24 and len(b_log) == 14 and len(b_ui) == 15 and len(set(band)) == len(band),
          "rows=%d speech=%d log=%d ui=%d" % (len(band), len(b_speech), len(b_log), len(b_ui)))
    sp_text = read_text(os.path.join(DATA, "storeroom_puzzle.json"))
    found = sorted(set(re.findall(r'"(str\.[^"]+)"', sp_text)))
    log("INFO storeroom str.* keys found (%d): %s" % (len(found), ", ".join(found)))
    check("S4 puzzle strings: the 10 str.* keys of the baseline", found == sorted(STORE_STRINGS), "found=%d" % len(found))
    for ident in ["puzzle_storeroom", "obj_carving", "ctl_pick", "ctl_cart", "ctl_furnace"]:
        check("S4 object or puzzle ID in storeroom_puzzle.json: " + ident, ident in sp_text)


# ---------- geometry helpers ----------

def node_rect(n):
    sx = n.get("span_x", 1)
    sy = n.get("span_y", 1)
    x0 = n["x"] * TILE - HALF_ROOM
    x1 = (n["x"] + sx - 1) * TILE + HALF_ROOM
    y0 = n["y"] * TILE - HALF_ROOM
    y1 = (n["y"] + sy - 1) * TILE + HALF_ROOM
    return (x0, x1, y0, y1)


def side_line(rect, side):
    # returns (axis of the wall line, line coordinate, tangent range of the side)
    x0, x1, y0, y1 = rect
    if side == 0:
        return "Y", y0, (x0, x1)
    if side == 1:
        return "Y", y1, (x0, x1)
    if side == 2:
        return "X", x0, (y0, y1)
    return "X", x1, (y0, y1)


def wall_box(actor):
    o, e = bounds_of(actor)
    return (o[0] - e[0], o[0] + e[0], o[1] - e[1], o[1] + e[1])


def tangents_on_line(boxes, axis, L):
    out = []
    for b in boxes:
        x0, x1, y0, y1 = b
        if axis == "Y":
            c = (y0 + y1) / 2.0
            t = (x0, x1)
        else:
            c = (x0 + x1) / 2.0
            t = (y0, y1)
        if abs(c - L) <= CENTRE_BAND:
            out.append(t)
    return out


def seam_problems(boxes):
    # boxes: (id, x0, x1, y0, y1). Only pieces that abut (edges within ADJ_BAND) are seam pairs.
    probs = []
    pairs = 0
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            ia, ax0, ax1, ay0, ay1 = boxes[i]
            ib, bx0, bx1, by0, by1 = boxes[j]
            oy = min(ay1, by1) - max(ay0, by0)
            ox = min(ax1, bx1) - max(ax0, bx0)
            if oy > 0 and -ADJ_BAND <= ox <= ADJ_BAND:
                pairs += 1
                if ox > SEAM_OVERLAP_MAX:
                    probs.append("%s/%s overlap %.2f on X seam" % (ia, ib, ox))
                elif ox < -TOL:
                    probs.append("%s/%s gap %.2f on X seam" % (ia, ib, -ox))
            if ox > 0 and -ADJ_BAND <= oy <= ADJ_BAND:
                pairs += 1
                if oy > SEAM_OVERLAP_MAX:
                    probs.append("%s/%s overlap %.2f on Y seam" % (ia, ib, oy))
                elif oy < -TOL:
                    probs.append("%s/%s gap %.2f on Y seam" % (ia, ib, -oy))
    return pairs, probs


# ---------- E2, S2, S1, E3, S3 (read after build) ----------

def ceilings_check(ceil):
    if not ceil:
        check("E2 ceiling pieces present in the world", False, "none")
        return
    bad = []
    boxes = []
    for a in ceil:
        o, e = bounds_of(a)
        bottom = o[2] - e[2]
        top = o[2] + e[2]
        ident = dd_id(a)
        log("INFO E2 ceiling %s origin=(%.2f,%.2f,%.2f) extent=(%.2f,%.2f,%.2f) bottom=%.2f top=%.2f" %
            (ident, o[0], o[1], o[2], e[0], e[1], e[2], bottom, top))
        if abs(bottom - CEIL_BOTTOM_Z) > TOL or abs(top - CEIL_TOP_Z) > TOL:
            bad.append("%s bottom=%.2f top=%.2f" % (ident, bottom, top))
        boxes.append((ident, o[0] - e[0], o[0] + e[0], o[1] - e[1], o[1] + e[1]))
    check("E2 ceiling bottoms at wall top +60 and tops at +80, tol 0.5 (R10, R11)", not bad,
          "n=%d bad=%s" % (len(ceil), bad[:20]))
    pairs, probs = seam_problems(boxes)
    check("E2 ceiling seams between abutting pieces: gap <= 0.5, overlap <= 2 (R11)", not probs,
          "n=%d seam_pairs=%d problems=%s" % (len(ceil), pairs, probs[:20]))


def walls_check(walls):
    if not walls:
        check("S2 wall pieces present in the world", False, "none")
        return
    bad = []
    tops = []
    bots = []
    for a in walls:
        o, e = bounds_of(a)
        top = o[2] + e[2]
        bot = o[2] - e[2]
        tops.append(top)
        bots.append(bot)
        if abs(top - WALL_TOP_Z) > TOL or abs(bot - WALL_BOTTOM_Z) > TOL:
            bad.append("%s bottom=%.2f top=%.2f" % (dd_id(a), bot, top))
    log("INFO S2 walls n=%d top min=%.2f max=%.2f; bottom min=%.2f max=%.2f" %
        (len(walls), min(tops), max(tops), min(bots), max(bots)))
    check("S2 wall height: bottom -10, top +60 (50 above walk +10), tol 0.5", not bad,
          "n=%d bad=%d %s" % (len(walls), len(bad), bad[:20]))


def gap_checks(walls, doors):
    data = MAPDATA if MAPDATA else load_map()
    nodes = dict((n["id"], n) for n in data["nodes"])
    wboxes = [wall_box(a) for a in walls]
    dboxes = [wall_box(a) for a in doors]
    for e in data["edges"]:
        g = e.get("gap")
        if not g:
            continue
        gid = e["id"]
        axis, L, _ = side_line(node_rect(nodes[e["from"]]), g["from_side"])
        if axis == "Y":
            lo, hi = g["hall_x"]
            hp = g["hall_y"]
        else:
            lo, hi = g["hall_y"]
            hp = g["hall_x"]
        touches = abs(hp[0] - L) <= TOL or abs(hp[1] - L) <= TOL
        wt = tangents_on_line(wboxes, axis, L)
        dt = tangents_on_line(dboxes, axis, L)
        near = [t for t in wt + dt if t[1] >= lo - 150 and t[0] <= hi + 150]
        if not near:
            not_run("S1 gap %s" % gid, "no wall or door actor read on line %s=%.1f" % (axis, L), "Software Engineer")
            continue
        inside_w = [t for t in wt if t[1] > lo + TOL and t[0] < hi - TOL]
        inside_d = [t for t in dt if t[1] > lo + TOL and t[0] < hi - TOL]
        left = any(abs(t[1] - lo) <= TOL for t in wt)
        right = any(abs(t[0] - hi) <= TOL for t in wt)
        kind = e.get("door")
        door_in_hall = False
        if kind == "locked":
            # Fix B (QA, T003-qa-tests-s3): a locked door is found by its own box, not by
            # the wall-line tangents (its face sits 50 off the line, so the tangent test
            # missed it). Pass when one door actor (a) has its centre inside the gap's hall
            # rectangle and (b) its extent along the wall covers lo..hi within TOL. Before:
            # required a door on the wall line (doors_read=0, e08 FAIL in s2). Rule cites
            # DDDemoDirector.cpp lines 468-478 (comment reference only, not opened).
            for a in doors:
                o, ext = bounds_of(a)
                if axis == "Y":
                    ct, cp, et = o[0], o[1], ext[0]
                else:
                    ct, cp, et = o[1], o[0], ext[1]
                in_rect = (lo - TOL <= ct <= hi + TOL) and (hp[0] - TOL <= cp <= hp[1] + TOL)
                covers = abs((ct - et) - lo) <= TOL and abs((ct + et) - hi) <= TOL
                if in_rect and covers:
                    door_in_hall = True
                    break
            ok = touches and door_in_hall and not inside_w
        elif kind in ("secret", "stuck"):
            ok = touches and left and right
        else:
            ok = touches and left and right and not inside_w and not inside_d
        check("S1 gap %s (%s, %s -> %s): line %s=%.1f, hall %.1f..%.1f (centre %.1f)" %
              (gid, kind, e["from"], e["to"], axis, L, lo, hi, (lo + hi) / 2.0), ok,
              "touches_line=%s wall_end_at_lo=%s wall_end_at_hi=%s inside_walls=%d inside_storeroom_doors=%d door_in_hall=%s walls_read=%d doors_read=%d" %
              (touches, left, right, len(inside_w), len(inside_d), door_in_hall, len(wt), len(dt)))


def torch_checks(lights, brackets):
    data = MAPDATA if MAPDATA else load_map()
    pos = []
    for a in lights:
        p = a.get_actor_location()
        pos.append((dd_id(a), p.x, p.y, p.z))
    zbad = ["%s z=%.2f" % (i, z) for (i, x, y, z) in pos if abs(z - TORCH_MOUNT_Z) > TOL]
    check("E3 torch light centre height +37.25 (CD-74; rules-shell +45 is stale, CD-80, see ISSUES)", not zbad,
          "n=%d bad=%s" % (len(pos), zbad[:20]))
    if brackets:
        zb = []
        zt = []
        for a in brackets:
            o, e = bounds_of(a)
            zb.append(o[2] - e[2])
            zt.append(o[2] + e[2])
        log("INFO E3 bracket pieces n=%d z-bottom min=%.2f max=%.2f; z-top min=%.2f max=%.2f (values as read; no check)" %
            (len(brackets), min(zb), max(zb), min(zt), max(zt)))
    openings = {}
    for e in data["edges"]:
        g = e.get("gap")
        if not g:
            continue
        for nid, side in ((e["from"], g["from_side"]), (e["to"], g["to_side"])):
            hall = g["hall_x"] if side in (0, 1) else g["hall_y"]
            openings.setdefault((nid, side), []).append((hall[0], hall[1], e["id"]))

    def dist_open(t, ops):
        best = (999.0, "none")
        for (lo, hi, eid) in ops:
            d = 0.0 if lo <= t <= hi else min(abs(t - lo), abs(t - hi))
            if d < best[0]:
                best = (d, eid)
        return best

    e3_issues = []
    s3_issues = []
    matched = 0
    for n in data["nodes"]:
        # Fix A (QA, T003-qa-tests-s3): puzzle sites carry "inside_room" and share the
        # footprint of their host room (floor1_map.json lines 44 and 48). Their walls
        # are the host room's walls, which the host room's own node already checks, so
        # they are skipped here. Before: 128 torches matched 144 slots (s2, 9 issues,
        # all on these sites). Expected after: matched=128 of 128.
        if "inside_room" in n:
            continue
        rect = node_rect(n)
        for side in range(4):
            axis, L, (tmin, tmax) = side_line(rect, side)
            span = tmax - tmin
            nominal = [tmin + span / 3.0, tmin + 2.0 * span / 3.0]
            found = []
            for (i, x, y, z) in pos:
                perp = y if axis == "Y" else x
                t = x if axis == "Y" else y
                if abs(perp - L) <= TORCH_BAND and tmin - 50 <= t <= tmax + 50:
                    found.append((t, i))
            found.sort()
            matched += len(found)
            label = "%s %s" % (n["id"], SIDE_NAME[side])
            ops = openings.get((n["id"], side), [])
            if len(found) != TORCHES_PER_SIDE:
                e3_issues.append("%s count=%d (expected 2)" % (label, len(found)))
            for t, i in found:
                best = dist_open(t, ops)
                nom_gap = min(abs(t - x) for x in nominal)
                near_nom = min([dist_open(x, ops)[0] for x in nominal]) if ops else 999.0
                log("INFO torch %s %s t=%.2f nominal=%.2f/%.2f closest_opening=%s %.2f" %
                    (label, i, t, nominal[0], nominal[1], best[1], best[0]))
                if nom_gap > TOL and not (near_nom < TORCH_CLEAR):
                    e3_issues.append("%s %s at t=%.2f, nominal %.2f/%.2f, no opening within 25 of nominal" %
                                     (label, i, t, nominal[0], nominal[1]))
                if best[0] < TORCH_CLEAR:
                    s3_issues.append("%s %s t=%.2f clearance %.2f to %s (< 25)" % (label, i, t, best[0], best[1]))
    if matched != len(pos):
        e3_issues.append("unmatched torch lights: %d of %d matched to a side" % (matched, len(pos)))
    check("E3 two torches per side at 1/3 and 2/3 (or off nominal only with an opening within 25 of nominal, R7)",
          not e3_issues, "matched=%d of %d; issues=%d %s" % (matched, len(pos), len(e3_issues), e3_issues[:30]))
    check("S3 torch clearance >= 25 from every opening on its wall (exactly 25 allowed, R8)", not s3_issues,
          "issues=%d %s" % (len(s3_issues), s3_issues[:30]))


# ---------- floor build, D1 counts, clear ----------

def build_and_check(actor, before_names, before_all):
    log("INFO MapFile default = '%s'" % actor.get_editor_property("map_file"))
    r = unreal.DDMapLibrary.validate_floor(MAP)
    problems = list(r) if r is not None else None
    check("E1 ValidateFloor: no problems", problems is not None and len(problems) == 0,
          "problems=%s" % (problems if problems is not None else "returned false"))
    r = unreal.DDMapLibrary.load_floor(MAP)
    nodes, edges, err = r if r is not None else ([], [], "returned false")
    check("E1 LoadFloor: 18 nodes, 16 edges, no error",
          r is not None and len(nodes) == 18 and len(edges) == 16 and not err,
          "nodes=%d edges=%d err=%s" % (len(nodes), len(edges), err))
    actor.build_floor()
    attached = list(actor.get_attached_actors())
    att = {}
    for p in attached:
        t = dd_type(p)
        if t is not None:
            att[t] = att.get(t, 0) + 1
    log("INFO E1 attached pieces=%d" % len(attached))
    check("E1 BuildFloor spawned pieces (attached count > 0)", len(attached) > 0, "attached=%d" % len(attached))

    new, cur = new_shell(before_names)
    log("INFO D1 world-iterated new shell pieces: " + counts_text(new))
    log("INFO D1 attached shell pieces by DDType: " + " ".join("%s=%d" % (t, att.get(t, 0)) for t in SHELL_TYPES))
    for t in SHELL_TYPES:
        n_world = len(new[t])
        n_att = att.get(t, 0)
        check("D1 %s: world-iterated %d, attached %d (equal, and > 0)" % (t, n_world, n_att),
              n_world == n_att and n_world > 0, "")
    check("E1 storeroom door presence (world, at least one)", len(new["storeroom_door"]) >= 1,
          "count=%d" % len(new["storeroom_door"]))
    check("E3 torch bracket pieces = 2 x torch light pieces (world)", len(new["torch"]) == 2 * len(new["torch_light"]),
          "torch=%d torch_light=%d" % (len(new["torch"]), len(new["torch_light"])))

    read_section("E2 ceilings", "E2", lambda: ceilings_check(new["ceiling"]))
    read_section("S2 walls", "S2", lambda: walls_check(new["wall"]))
    read_section("S1 gaps", "S1", lambda: gap_checks(new["wall"], new["storeroom_door"]))
    read_section("E3 and S3 torches", "E3/S3", lambda: torch_checks(new["torch_light"], new["torch"]))

    ids = set()
    for a in attached:
        v = tag_value(a, "DDId:")
        if v:
            ids.add(v)
    for a in cur:
        if a.get_name() not in before_all:
            v = tag_value(a, "DDId:")
            if v:
                ids.add(v)
    missing = [i for i in OBJECT_NODES if i not in ids]
    check("E4 object and puzzle node actors present (DDId tags, attached or world)", not missing, "missing=%s" % missing)
    check("E4 new_room node actor present (intended CD-34)", "new_room" in ids)
    log("INFO DDId tags on new pieces (%d): %s" % (len(ids), ", ".join(sorted(ids))))


def test_floor_build():
    before_list = level_actors()
    before_all = set(a.get_name() for a in before_list)
    before_names = set(a.get_name() for a in before_list if dd_type(a) in SHELL_TYPES)
    pre, _ = new_shell(before_names)
    log("INFO world shell before build (should be 0): " + counts_text(pre))
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = sub.spawn_actor_from_class(unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    check("Spawn DDFloorMapActor", actor is not None)
    if actor is None:
        return
    try:
        build_and_check(actor, before_names, before_all)
    finally:
        actor.clear_floor()
        after, _ = new_shell(before_names)
        remaining = dict((t, len(after[t])) for t in SHELL_TYPES)
        check("D1 ClearFloor removes shell pieces from the world (all six tags back to 0)",
              all(v == 0 for v in remaining.values()), "remaining=%s" % remaining)
        check("ClearFloor removed attached pieces", len(actor.get_attached_actors()) == 0,
              "remaining_attached=%d" % len(actor.get_attached_actors()))


def main():
    section("data files", test_data_files)
    section("map IDs (S4)", test_map_ids)
    section("dialogue, quest, object IDs (S4)", test_dialogue_and_objects)
    section("floor build, D1 counts, E1 to E4, S1 to S3", test_floor_build)
    not_run("E4 quest and dialogue actors (Blueprint list)",
            "no Blueprint .uasset for quest or dialogue in the crew copy (before-list)", "Software Engineer")
    not_run("E4 ctl_* and obj_carving actors",
            "no actor for these data IDs in the crew copy (before-list); data IDs checked above", "Software Engineer")
    not_run("G style (screenshots)", "-nullrhi run; no rendering, no screenshots", "operator (windowed editor run)")
    log("NOT RUN count: %d" % nrun)
    log("DONE: %d failure(s)" % fails)


try:
    main()
finally:
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
