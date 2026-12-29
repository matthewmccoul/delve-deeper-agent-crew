# T004 bullet 3 read-back test for the walls. Builds floor1_map_squares.json in the editor, reads every
# DDType:wall piece's bounds and tags, computes the reference BuildWalls pieces in Python from the same map
# file (reference: DDDemoDirector.cpp BuildWalls, lines 881-1169), and compares them box by box.
# Read-back only: no test hooks in game code. Writes Tests/wall_match_result.txt.
import json
import os
import traceback
from collections import Counter

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "wall_match_result.txt")
MAP = "floor1_map_squares.json"
MAP_PATH = os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data", MAP)
PITCH = 800.0        # ddsquare_layout.h
ROOM = 700.0         # ddsquare_layout.h
THICK = 50.0         # reference BuildWalls Thick
WALL_BOTTOM = -10.0  # reference WallBottom
WALL_TOP = 410.0     # reference WallTop
GROW = 2.0           # reference PieceZ: FBox.ExpandBy(2)
ROOM_NAMES = ["entry_hall", "mess_hall", "smelter_hall", "storeroom", "collapsed_gallery"]
lines = []


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDWALL] " + str(msg))


def fmt(ivals):
    return "[" + ", ".join("%.1f..%.1f" % (a, b) for a, b in ivals) + "]"


def has_tag(p, name):
    return any(str(t) == name for t in p.tags)


def tag_value(p, prefix):
    for t in p.tags:
        s = str(t)
        if s.startswith(prefix):
            return s[len(prefix):]
    return None


def rect_of(p):
    o, e = p.get_actor_bounds(False)
    return (round(o.x - e.x, 1), round(o.x + e.x, 1), round(o.y - e.y, 1), round(o.y + e.y, 1),
            round(o.z - e.z, 1), round(o.z + e.z, 1))


def find_log():
    try:
        return os.path.join(unreal.Paths.project_log_dir(), "DelveDeeperTest.log")
    except Exception:
        return None


# ---- reference (DDDemoDirector.cpp BuildWalls, re-derived from the map file) ----

def load_map():
    with open(MAP_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    nodes = {n["id"]: n for n in data.get("nodes", [])}
    return nodes, data.get("edges", [])


def span(n):
    return int(n.get("span_x", 1)), int(n.get("span_y", 1))


def host_of(nodes, n):
    if n.get("inside_room"):
        return nodes.get(n["inside_room"], n)
    return n


def room_rect(n):
    sx, sy = span(n)
    x, y = n["x"], n["y"]
    return {"x0": x * PITCH - ROOM / 2, "x1": (x + sx - 1) * PITCH + ROOM / 2,
            "y0": y * PITCH - ROOM / 2, "y1": (y + sy - 1) * PITCH + ROOM / 2}


def find_hall_cells(a, b):
    asx, asy = span(a)
    bsx, bsy = span(b)
    for ya in range(a["y"], a["y"] + asy):
        for xa in range(a["x"], a["x"] + asx):
            for yb in range(b["y"], b["y"] + bsy):
                for xb in range(b["x"], b["x"] + bsx):
                    if abs(xa - xb) + abs(ya - yb) == 1:
                        return (xa, ya), (xb, yb)
    return None


def hall_rect(ca, cb):
    cx = (ca[0] + cb[0]) * 0.5 * PITCH
    cy = (ca[1] + cb[1]) * 0.5 * PITCH
    if ca[1] == cb[1]:
        ext_x, ext_y = 100.0, 200.0
    else:
        ext_x, ext_y = 200.0, 100.0
    return {"x0": cx - ext_x / 2, "x1": cx + ext_x / 2, "y0": cy - ext_y / 2, "y1": cy + ext_y / 2}


def along(lo, hi, opn, emit):
    cur = lo
    for olo, ohi in sorted(opn):
        if olo > cur:
            emit(cur, min(olo, hi))
        cur = max(cur, ohi)
    if cur < hi:
        emit(cur, hi)


def reference_pieces(nodes, edges):
    opens = {}
    for n in nodes.values():
        if not n.get("inside_room"):
            opens[n["id"]] = {0: [], 1: [], 2: [], 3: []}
    for e in edges:
        a = host_of(nodes, nodes[e["from"]])
        b = host_of(nodes, nodes[e["to"]])
        cells = find_hall_cells(a, b)
        if cells is None:
            log("REF no hall cells for edge %s" % e["id"])
            continue
        h = hall_rect(*cells)
        cx = (h["x0"] + h["x1"]) * 0.5
        cy = (h["y0"] + h["y1"]) * 0.5
        for host in (a, b):
            if host.get("inside_room") or host["id"] not in opens:
                continue
            r = room_rect(host)
            o = opens[host["id"]]
            if cy >= r["y1"]:
                o[1].append((h["x0"], h["x1"]))
            elif cy <= r["y0"]:
                o[0].append((h["x0"], h["x1"]))
            elif cx >= r["x1"]:
                o[3].append((h["y0"], h["y1"]))
            elif cx <= r["x0"]:
                o[2].append((h["y0"], h["y1"]))
    pieces = []

    def emit_box(rid, side, x0, x1, y0, y1):
        if x1 - x0 < 1 or y1 - y0 < 1:
            return
        pieces.append({"room": rid, "side": side, "nom": (x0, x1, y0, y1),
                       "box": (x0 - GROW, x1 + GROW, y0 - GROW, y1 + GROW,
                               WALL_BOTTOM - GROW, WALL_TOP + GROW)})

    for rid, o in opens.items():
        r = room_rect(nodes[rid])
        x0, x1, y0, y1 = r["x0"], r["x1"], r["y0"], r["y1"]
        if rid != "town_entrance":
            along(x0 - THICK, x1 + THICK, o[0], lambda lo, hi: emit_box(rid, 0, lo, hi, y0 - THICK, y0))
        along(x0 - THICK, x1 + THICK, o[1], lambda lo, hi: emit_box(rid, 1, lo, hi, y1, y1 + THICK))
        along(y0, y1, o[2], lambda lo, hi: emit_box(rid, 2, x0 - THICK, x0, lo, hi))
        along(y0, y1, o[3], lambda lo, hi: emit_box(rid, 3, x1, x1 + THICK, lo, hi))
    return pieces, opens


def complement(r0, r1, ivals):
    gaps = []
    cur = r0
    for a, b in sorted(ivals):
        if a > cur:
            gaps.append((cur, min(a, r1)))
        cur = max(cur, b)
    if cur < r1:
        gaps.append((cur, r1))
    return gaps


def owner_room(nodes, cx, cy):
    for rid, n in nodes.items():
        if n.get("inside_room"):
            continue
        r = room_rect(n)
        if r["x0"] - 60 <= cx <= r["x1"] + 60 and r["y0"] - 60 <= cy <= r["y1"] + 60:
            return rid
    return "?"


def nominal_of_ours(rc, side):
    """Our box (expanded by GROW) back to the nominal piece: along range, thickness, z."""
    xlo, xhi, ylo, yhi, zlo, zhi = rc
    if side in (0, 1):
        along_r = (xlo + GROW, xhi - GROW)
        thick = (yhi - ylo) - 2 * GROW
    else:
        along_r = (ylo + GROW, yhi - GROW)
        thick = (xhi - xlo) - 2 * GROW
    return along_r, thick, (zlo + GROW, zhi - GROW)


def owned_pieces(actor):
    found = {}
    for p in actor.get_attached_actors():
        found[p.get_name()] = p
    try:
        for p in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
            try:
                owner = p.get_owner()
                if owner is not None and owner.get_name() == actor.get_name():
                    found[p.get_name()] = p
            except Exception:
                pass
    except Exception as ex:
        log("level actor walk failed: %s" % ex)
    return list(found.values())


def main():
    nodes, edges = load_map()
    ref, opens = reference_pieces(nodes, edges)
    ref_boxes = Counter(tuple(int(round(v)) for v in p["box"]) for p in ref)
    log("REFERENCE from %s: rooms=%d edges=%d wall pieces=%d (box = nominal grown by %.0f; z %.0f..%.0f nominal)"
        % (MAP, len(opens), len(edges), len(ref), GROW, WALL_BOTTOM, WALL_TOP))

    log_path = find_log()
    start = os.path.getsize(log_path) if log_path and os.path.exists(log_path) else 0

    actor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
        unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    actor.set_editor_property("map_file", MAP)
    actor.build_floor()
    pieces = owned_pieces(actor)
    walls = [p for p in pieces if has_tag(p, "DDType:wall") and not has_tag(p, "DDWallPart:lintel")]
    # T004 door part A: lintels are extra pieces over the cut openings; they are counted apart, not against the reference walls.
    lintels = [p for p in pieces if has_tag(p, "DDWallPart:lintel")]
    doors = [p for p in pieces if has_tag(p, "DDType:storeroom_door")]
    log("owned pieces: %d; DDType:wall: %d (reference %d); DDType:storeroom_door: %d"
        % (len(pieces), len(walls), len(ref), len(doors)))
    for d in doors:
        log("STOREROOM DOOR box X %s..%s Y %s..%s Z %s..%s" % rect_of(d))

    ours = []
    for p in walls:
        rc = rect_of(p)
        side = tag_value(p, "DDWallSide:")
        side_i = int(side) if side is not None and side.isdigit() else -1
        ours.append({"rc": rc, "side": side_i})
    our_boxes = Counter(tuple(int(round(v)) for v in p["rc"]) for p in ours)
    matched = sum((our_boxes & ref_boxes).values())
    extra = our_boxes - ref_boxes
    missing = ref_boxes - our_boxes
    log("BOX MATCH: %d of reference %d; ours not in reference %d; reference not in ours %d"
        % (matched, len(ref), sum(extra.values()), sum(missing.values())))
    for box, n in list(extra.items())[:12]:
        log("  OURS ONLY x%d box X %s..%s Y %s..%s Z %s..%s" % ((n,) + box[:2] + box[2:4] + box[4:6]))
    for box, n in list(missing.items())[:12]:
        log("  REFERENCE ONLY x%d box X %s..%s Y %s..%s Z %s..%s" % ((n,) + box[:2] + box[2:4] + box[4:6]))

    # Per named room: each wall piece (ours and reference) with side, along start/end, thickness, z; then gaps.
    for rn in ROOM_NAMES:
        if rn not in nodes:
            log("ROOM %s not in map" % rn)
            continue
        r = room_rect(nodes[rn])
        log("ROOM %s rect X %.1f..%.1f Y %.1f..%.1f (reference thickness %.0f, z %.0f..%.0f)"
            % (rn, r["x0"], r["x1"], r["y0"], r["y1"], THICK, WALL_BOTTOM, WALL_TOP))
        ref_side = {s: [] for s in range(4)}
        for p in ref:
            if p["room"] != rn:
                continue
            x0, x1, y0, y1 = p["nom"]
            s = p["side"]
            a, b = ((x0, x1), y1 - y0) if s in (0, 1) else ((y0, y1), x1 - x0)
            ref_side[s].append((a[0], a[1]))
            log("  REF side %d along %.1f..%.1f thick %.1f z %.1f..%.1f"
                % (s, a[0], a[1], b, WALL_BOTTOM, WALL_TOP))
        our_side = {s: [] for s in range(4)}
        for o in ours:
            xlo, xhi, ylo, yhi, zlo, zhi = o["rc"]
            if owner_room(nodes, (xlo + xhi) / 2, (ylo + yhi) / 2) != rn:
                continue
            along_r, thick, zs = nominal_of_ours(o["rc"], o["side"])
            our_side[o["side"]].append(along_r)
            log("  OURS side %d along %.1f..%.1f thick %.1f z %.1f..%.1f (box X %s..%s Y %s..%s Z %s..%s)"
                % ((o["side"], along_r[0], along_r[1], thick, zs[0], zs[1]) + o["rc"]))
        for s in range(4):
            if s in (0, 1):
                face = (r["x0"] - THICK, r["x1"] + THICK)
            else:
                face = (r["y0"], r["y1"])
            if rn == "town_entrance" and s == 0:
                continue
            log("  GAPS side %d face %s: ours %s; reference %s"
                % (s, fmt([face]), fmt(complement(face[0], face[1], our_side[s])),
                   fmt(complement(face[0], face[1], ref_side[s]))))

    # Read the editor log since the start offset for problem lines the actor wrote.
    problems = []
    if log_path and os.path.exists(log_path):
        with open(log_path, "rb") as f:
            f.seek(start)
            text = f.read().decode("utf-8", errors="replace")
        problems = [l.strip() for l in text.splitlines() if "Build Floor problem" in l]
    log("Build Floor problem lines since start: %d" % len(problems))
    for pr in problems[:10]:
        log("PROBLEM " + pr)

    actor.clear_floor()
    try:
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(actor)
    except Exception as ex:
        log("destroy_actor: %s" % ex)

    verdict = (len(walls) == len(ref) and len(lintels) == 32 and matched == len(ref) and sum(extra.values()) == 0
               and sum(missing.values()) == 0 and not problems)
    log("WALLS: %s" % ("MATCHES" if verdict else "DIFFERS"))


try:
    main()
except Exception:
    log("RAISED " + traceback.format_exc())
log("DONE")
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
