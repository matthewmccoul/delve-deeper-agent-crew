# T004 bullet 5 read-back test for the ceilings. Builds floor1_map_squares.json in the editor (no play), reads
# every DDType:ceiling piece's bounds, tags, collision profile and base material, computes the reference
# ceiling per room in Python from the same map file (reference: DDDemoDirector.cpp BuildWalls, lines 1163-1166,
# PieceZ at 969-978), and compares them room by room. Read-back only: no test hooks in game code.
# Writes Tests/ceiling_match_result.txt.
import json
import os
import traceback
from collections import Counter

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ceiling_match_result.txt")
MAP = "floor1_map_squares.json"
MAP_PATH = os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data", MAP)
PITCH = 800.0        # ddsquare_layout.h
ROOM = 700.0         # ddsquare_layout.h
THICK = 50.0         # reference BuildWalls Thick (line 883)
CEIL_BOTTOM = 410.0  # reference WallTop (line 885)
CEIL_TOP = 430.0     # reference CeilingThick 20 (line 886)
GROW = 2.0           # reference PieceZ: FBox.ExpandBy(2) (line 978)
lines = []


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDCEIL] " + str(msg))


def fmt_rect(r):
    return "X %.1f..%.1f Y %.1f..%.1f Z %.1f..%.1f" % r


def has_tag(p, name):
    return any(str(t) == name for t in p.tags)


def rect_of(p):
    o, e = p.get_actor_bounds(False)
    return (round(o.x - e.x, 1), round(o.x + e.x, 1), round(o.y - e.y, 1), round(o.y + e.y, 1),
            round(o.z - e.z, 1), round(o.z + e.z, 1))


def find_log():
    try:
        return os.path.join(unreal.Paths.project_log_dir(), "DelveDeeperTest.log")
    except Exception:
        return None


# ---- reference (DDDemoDirector.cpp BuildWalls ceiling loop, re-derived from the map file) ----

def load_map():
    with open(MAP_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    nodes = {n["id"]: n for n in data.get("nodes", [])}
    return nodes


def span(n):
    return int(n.get("span_x", 1)), int(n.get("span_y", 1))


def room_rect(n):
    sx, sy = span(n)
    x, y = n["x"], n["y"]
    return {"x0": x * PITCH - ROOM / 2, "x1": (x + sx - 1) * PITCH + ROOM / 2,
            "y0": y * PITCH - ROOM / 2, "y1": (y + sy - 1) * PITCH + ROOM / 2}


def reference_ceilings(nodes):
    # A room is a node without inside_room (the same rule the reference uses for its Rooms map).
    out = {}
    for rid in sorted(nodes):
        n = nodes[rid]
        if n.get("inside_room"):
            continue
        r = room_rect(n)
        x0 = r["x0"] - THICK - GROW
        x1 = r["x1"] + THICK + GROW
        y0 = r["y0"] - THICK - GROW
        y1 = r["y1"] + THICK + GROW
        out[rid] = (x0, x1, y0, y1, CEIL_BOTTOM - GROW, CEIL_TOP + GROW)
    return out


def owner_room(ref, cx, cy):
    for rid, b in ref.items():
        if b[0] <= cx <= b[1] and b[2] <= cy <= b[3]:
            return rid
    return "?"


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


def mesh_component(p):
    try:
        return p.get_component_by_class(unreal.StaticMeshComponent)
    except Exception:
        return None


def collision_of(p):
    comp = mesh_component(p)
    if comp is None:
        return "NO MESH COMPONENT"
    try:
        return str(comp.get_collision_profile_name())
    except Exception as ex:
        return "UNREAD (%s)" % ex


def material_of(p):
    comp = mesh_component(p)
    if comp is None:
        return "NO MESH COMPONENT", "?"
    try:
        mat = comp.get_material(0)
    except Exception as ex:
        return "UNREAD (%s)" % ex, "?"
    if mat is None:
        return "NONE", "?"
    path = mat.get_path_name()
    parent = "?"
    try:
        par = mat.get_editor_property("parent")
        if par is not None:
            parent = par.get_path_name()
    except Exception:
        pass
    return path, parent


def main():
    nodes = load_map()
    ref = reference_ceilings(nodes)
    ref_boxes = Counter(tuple(int(round(v)) for v in b) for b in ref.values())
    log("REFERENCE from %s: rooms=%d; ceiling per room = room rect grown %.0f (wall thick %.0f + grow %.0f), "
        "z %.0f..%.0f (410..430 grown by %.0f)"
        % (MAP, len(ref), THICK + GROW, THICK, GROW, CEIL_BOTTOM, CEIL_TOP, GROW))

    log_path = find_log()
    start = os.path.getsize(log_path) if log_path and os.path.exists(log_path) else 0

    actor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
        unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    actor.set_editor_property("map_file", MAP)
    actor.build_floor()
    pieces = owned_pieces(actor)
    ceilings = [p for p in pieces if has_tag(p, "DDType:ceiling")]
    hidden = [p for p in ceilings if has_tag(p, "DDHidden:") or any(str(t).startswith("DDHidden:") for t in p.tags)]
    log("owned pieces: %d; DDType:ceiling: %d (reference %d); ceilings carrying a DDHidden tag: %d"
        % (len(pieces), len(ceilings), len(ref), len(hidden)))

    ours = []
    for p in ceilings:
        rc = rect_of(p)
        ours.append({"rc": rc, "collision": collision_of(p), "mat": material_of(p)})

    our_boxes = Counter(tuple(int(round(v)) for v in o["rc"]) for o in ours)
    matched = sum((our_boxes & ref_boxes).values())
    extra = our_boxes - ref_boxes
    missing = ref_boxes - our_boxes
    log("BOX MATCH: %d of reference %d; ours not in reference %d; reference not in ours %d"
        % (matched, len(ref), sum(extra.values()), sum(missing.values())))
    for box, n in list(extra.items())[:12]:
        log("  OURS ONLY x%d box X %s..%s Y %s..%s Z %s..%s" % ((n,) + box))
    for box, n in list(missing.items())[:12]:
        log("  REFERENCE ONLY x%d box X %s..%s Y %s..%s Z %s..%s" % ((n,) + box))

    # Per room: the reference ceiling next to ours, all rooms.
    by_room = {}
    for o in ours:
        xlo, xhi, ylo, yhi, zlo, zhi = o["rc"]
        rid = owner_room(ref, (xlo + xhi) / 2, (ylo + yhi) / 2)
        by_room.setdefault(rid, []).append(o)
    rooms_ok = 0
    for rid in sorted(ref):
        b = ref[rid]
        exp = (b[0], b[1], b[2], b[3], b[4], b[5])
        got = by_room.get(rid, [])
        if len(got) == 1 and tuple(int(round(v)) for v in got[0]["rc"]) == tuple(int(round(v)) for v in exp):
            rooms_ok += 1
            verdict = "match"
        else:
            verdict = "MISMATCH"
        ours_txt = "; ".join(fmt_rect(o["rc"]) for o in got) if got else "NONE"
        log("ROOM %s expected %s; ours %s; %s (pieces %d)"
            % (rid, fmt_rect(exp), ours_txt, verdict, len(got)))
    for rid in sorted(by_room):
        if rid not in ref:
            log("ROOM ? unmatched ceiling(s) %s" % ", ".join(fmt_rect(o["rc"]) for o in by_room[rid]))

    # Collision and base material, from the first ceiling (all ceilings are built the same way).
    if ours:
        log("COLLISION (first ceiling): %s; reference FlushRoom sets BlockAll (DDDemoDirector.cpp line 999)"
            % ours[0]["collision"])
        log("BASE MATERIAL (first ceiling): %s; parent %s" % ours[0]["mat"])
        cols = Counter(o["collision"] for o in ours)
        log("COLLISION over all ceilings: %s" % ", ".join("%s x%d" % (k, v) for k, v in cols.items()))
        mats = Counter(o["mat"][0] for o in ours)
        log("MATERIAL over all ceilings: %s" % ", ".join("%s x%d" % (k, v) for k, v in mats.items()))
    else:
        log("COLLISION / MATERIAL: no ceiling pieces to read")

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

    verdict = (len(ceilings) == len(ref) and matched == len(ref) and sum(extra.values()) == 0
               and sum(missing.values()) == 0 and rooms_ok == len(ref) and not hidden and not problems)
    log("CEILINGS: %s" % ("MATCHES" if verdict else "DIFFERS"))


try:
    main()
except Exception:
    log("RAISED " + traceback.format_exc())
log("DONE")
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
