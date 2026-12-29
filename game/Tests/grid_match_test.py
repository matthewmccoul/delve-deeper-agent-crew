# T004 read-back test for the floor grid. Builds floor1_map_squares.json in the editor, reads piece
# bounds, tags and materials, and reads the "Build Floor" lines the actor wrote to the editor log.
# Expected counts are read from floor1_map_squares.json itself: room slabs = nodes without inside_room,
# sites = nodes with inside_room, hall strips = edges.
# Read-back only: no test hooks in game code. Writes Tests/grid_match_result.txt.
import json
import os
import re
import traceback
from collections import Counter

import unreal

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grid_match_result.txt")
MAP = "floor1_map_squares.json"
STRIP_TOP = 9.75  # T004 part C: hall strip top (DDFloorMapActor.cpp, Z scale 0.195)
MAP_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Plugins", "DelveDeeperContent",
                        "Content", "Data", MAP)
lines = []


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDGRID] " + str(msg))


def field(x, name):
    for getter in (lambda: getattr(x, name), lambda: x.get_editor_property(name)):
        try:
            return str(getter())
        except Exception:
            pass
    return None


def tag_value(p, prefix):
    for t in p.tags:
        s = str(t)
        if s.startswith(prefix):
            return s[len(prefix):]
    return None


def has_tag(p, name):
    return any(str(t) == name for t in p.tags)


def rect_of(p):
    o, e = p.get_actor_bounds(False)
    return (round(o.x - e.x, 1), round(o.x + e.x, 1), round(o.y - e.y, 1), round(o.y + e.y, 1),
            round(o.z - e.z, 1), round(o.z + e.z, 1))


def rect_text(want, hit):
    if not hit:
        return "RECT %s: missing" % want
    return "RECT %s: X %s..%s Y %s..%s" % (want, hit[0], hit[1], hit[2], hit[3])


def find_log():
    for folder in (unreal.Paths.project_log_dir, lambda: os.path.join(unreal.Paths.project_saved_dir(), "Logs")):
        try:
            return os.path.join(folder(), "DelveDeeperTest.log")
        except Exception:
            pass
    return None


def material_info(p):
    """Returns (text, base material path or None) for the piece's slot 0 material."""
    comp = p.get_component_by_class(unreal.StaticMeshComponent)
    mat = comp.get_material(0) if comp else None
    if mat is None:
        return "no material", None
    base_path = None
    try:
        base_path = mat.get_base_material().get_path_name()
    except Exception:
        base_path = None
    info = "name=%s path=%s base=%s" % (mat.get_name(), mat.get_path_name(), base_path)
    return info, base_path


def on_checker(base_path):
    return base_path is not None and "M_TintedGrid" in base_path


def map_data():
    with open(MAP_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def expected_counts():
    jnodes = map_data().get("nodes", [])
    sites = sum(1 for n in jnodes if n.get("inside_room"))
    return len(jnodes), sites, len(jnodes) - sites, len(map_data().get("edges", []))


def site_types():
    # Site types are the node types that sit inside a room (puzzle_clue, puzzle_controls in the squares map).
    # They are read from the map, not matched by a name suffix.
    return sorted({n.get("type") for n in map_data().get("nodes", []) if n.get("inside_room")})


def main():
    log_path = find_log()
    start = os.path.getsize(log_path) if log_path and os.path.exists(log_path) else 0
    log("editor log: %s (start offset %d)" % (log_path, start))

    exp_nodes, exp_sites, exp_slabs, exp_strips = expected_counts()
    log("EXPECT from %s: nodes=%d sites=%d room slabs=%d hall strips=%d"
        % (MAP, exp_nodes, exp_sites, exp_slabs, exp_strips))

    r = unreal.DDMapLibrary.load_floor(MAP)
    nodes, edges, err = r if r is not None else ([], [], "returned false")
    node_ids = [field(n, "id") for n in nodes]
    edge_ids = [field(e, "id") for e in edges]
    log("MAP %s nodes=%d (expect %d) edges=%d (expect %d) err=%s"
        % (MAP, len(nodes), exp_nodes, len(edges), exp_strips, err))
    log("node ids: %s" % node_ids)
    log("edge ids: %s" % edge_ids)

    actor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
        unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    actor.set_editor_property("map_file", MAP)
    actor.build_floor()
    pieces = actor.get_attached_actors()
    log("pieces attached: %d" % len(pieces))

    ddtypes = Counter()
    for p in pieces:
        ddtypes[tag_value(p, "DDType:") or "(no DDType)"] += 1
    log("DDType counts: %s" % dict(ddtypes))
    kinds = site_types()
    sites = sum(ddtypes[k] for k in kinds)
    log("sites (DDType in %s): %d (expect %d)" % (kinds, sites, exp_sites))

    hall_ids = set(i for i in edge_ids if i)
    room_ids = set(i for i in node_ids if i)
    floors = [p for p in pieces if has_tag(p, "DDSurface:floor")]
    room_slabs = []
    hall_strips = []
    for p in floors:
        did = tag_value(p, "DDId:")
        rc = rect_of(p)
        if did in hall_ids:
            hall_strips.append((did, p, rc))
        elif did in room_ids:
            room_slabs.append((did, p, rc))
        else:
            log("unclassified floor piece DDId=%s rect=%s" % (did, rc))
    log("floor pieces (DDSurface:floor): %d; room slabs: %d (expect %d); hall strips: %d (expect %d)"
        % (len(floors), len(room_slabs), exp_slabs, len(hall_strips), exp_strips))

    for want in ["mess_hall", "entry_hall"]:
        hit = [rc for (d, p, rc) in room_slabs if d == want]
        log(rect_text(want, hit[0] if hit else None))
    for want in ["e02", "e03", "e04"]:
        hit = [rc for (d, p, rc) in hall_strips if d == want]
        log(rect_text(want, hit[0] if hit else None))

    if floors:
        rc = rect_of(floors[0])
        log("SLAB z bottom %s top %s thickness %.1f (expect -10..+10, 20); walking surface z=%s"
            % (rc[4], rc[5], rc[5] - rc[4], rc[5]))

    # Starting material of every room slab and every hall strip.
    slab_ok = 0
    for did, p, rc in sorted(room_slabs, key=lambda t: t[0]):
        text, base = material_info(p)
        if on_checker(base):
            slab_ok += 1
        log("START MATERIAL room slab %s: %s checker=%s" % (did, text, on_checker(base)))
    strip_ok = 0
    strip_top_ok = 0
    for did, p, rc in sorted(hall_strips, key=lambda t: t[0]):
        text, base = material_info(p)
        if on_checker(base):
            strip_ok += 1
        # T004 part C: hall strip top is Z 9.75 (0.25 under the slab top at Z 10), so no Z-fighting.
        top_ok = abs(rc[5] - STRIP_TOP) <= 0.05
        if top_ok:
            strip_top_ok += 1
        log("STRIP TOP hall strip %s: z top %.2f (expect %.2f) %s"
            % (did, rc[5], STRIP_TOP, "ok" if top_ok else "DIFFER"))
        log("START MATERIAL hall strip %s: %s checker=%s" % (did, text, on_checker(base)))
    log("slabs on checker: %d of %d; strips on checker: %d of %d; strip tops at %.2f: %d of %d"
        % (slab_ok, len(room_slabs), strip_ok, len(hall_strips), STRIP_TOP, strip_top_ok, len(hall_strips)))

    actor.clear_floor()
    try:
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(actor)
    except Exception as ex:
        log("destroy_actor: %s" % ex)

    problems = []
    if log_path and os.path.exists(log_path):
        with open(log_path, "rb") as f:
            f.seek(start)
            text = f.read().decode("utf-8", errors="replace")
        problems = [l.strip() for l in text.splitlines() if "Build Floor problem" in l]
        for s in [l.strip() for l in text.splitlines() if "Build Floor themed" in l or "Build Floor:" in l]:
            log("LOG " + s)
        m = re.search(r"Build Floor themed surfaces: (\d+)", text)
        log("THEMED SURFACES (build log line): %s" % (m.group(1) if m else "line not found"))
    else:
        log("editor log not found; problems not read; themed surfaces not read")
    log("Build Floor problem lines since start: %d" % len(problems))
    for pr in problems:
        log("PROBLEM " + pr)
    all_on = (len(room_slabs) == exp_slabs and len(hall_strips) == exp_strips and slab_ok == len(room_slabs)
              and strip_ok == len(hall_strips) and strip_top_ok == len(hall_strips))
    log("ALL ON CHECKER: %s" % ("yes" if all_on else "no"))


try:
    main()
except Exception:
    log("RAISED " + traceback.format_exc())
log("DONE")
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
