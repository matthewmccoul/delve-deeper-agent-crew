# T004 read-back test for the torches (round 2). Builds floor1_map_squares.json in the editor, reads every torch
# holder (a bare actor whose root is a ProceduralMeshComponent named TorchBracket, with a child TorchGlow) and every
# point light the floor actor owns, computes the reference torch positions and light values in Python from the same
# map file (reference: DDDemoDirector.cpp AddTorch, lines 1044-1097; Pillars, lines 1131-1161; the town entrance's
# -Y side is skipped), and prints both for every reference torch.
# Read-back only: no test hooks in game code. Output goes to the editor log ([DDTORCH] lines).
import json
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
MAP = "floor1_map_squares.json"
MAP_PATH = os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data", MAP)
PITCH = 800.0        # ddsquare_layout.h
ROOM = 700.0         # ddsquare_layout.h
EDGE = 25.0          # reference Pillars slide and clear distance (lines 1141-1146)
APEX_Z, APEX_IN = 172.0, 3.0     # reference AddTorch Apex = FaceP + Inward*3 + Up*172
BASE_Z, BASE_IN = 210.0, 13.0    # reference BaseCenter = Apex + Inward*10 + Up*38
GLOW_Z, GLOW_IN = 228.0, 17.0    # reference GlowCenter = BaseCenter + Inward*4 + Up*18
LIGHT_Z, LIGHT_IN = 228.0, 31.0  # reference light at GlowCenter + Inward*14
LIGHT_INTENSITY = 0.6            # reference SetIntensity(0.6f), Candelas
LIGHT_RGB = (255, 206, 129)      # reference SetLightColor(1.0, 0.62, 0.22), stored as 8-bit sRGB by the engine
LIGHT_RADIUS = 800.0             # reference SetAttenuationRadius(800)
BRACKET_COLOUR = (0.20, 0.11, 0.05)  # reference bracket "Color" (DDDemoDirector.cpp line 1057)
GLOW_BASE = "/Game/Materials/M_TorchGlow"
lines = []


def log(msg):
    lines.append(str(msg))
    unreal.log("[DDTORCH] " + str(msg))


def fv(v):
    return "(%.1f, %.1f, %.1f)" % (v[0], v[1], v[2])


def dist(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5


# ---- reference (re-derived from the map file) ----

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


def reference_openings(nodes, edges):
    opens = {}
    for n in nodes.values():
        if not n.get("inside_room"):
            opens[n["id"]] = {0: [], 1: [], 2: [], 3: []}
    for e in edges:
        a = host_of(nodes, nodes[e["from"]])
        b = host_of(nodes, nodes[e["to"]])
        cells = find_hall_cells(a, b)
        if cells is None:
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
    return opens


def reference_torches(nodes, opens):
    out = []
    for rid, o in opens.items():
        r = room_rect(nodes[rid])
        for side in range(4):
            if rid == "town_entrance" and side == 0:
                continue
            if side in (0, 1):
                a0, a1 = r["x0"], r["x1"]
                face = r["y0"] if side == 0 else r["y1"]
                sign = 1.0 if side == 0 else -1.0
                along_x = True
            else:
                a0, a1 = r["y0"], r["y1"]
                face = r["x0"] if side == 2 else r["x1"]
                sign = 1.0 if side == 2 else -1.0
                along_x = False
            length = a1 - a0
            for k in (1, 2):
                c = a0 + length * k / 3.0
                for olo, ohi in o[side]:
                    if c + EDGE > olo and c - EDGE < ohi:
                        c = (olo - EDGE) if c <= 0.5 * (olo + ohi) else (ohi + EDGE)
                clear = (c - EDGE >= a0) and (c + EDGE <= a1)
                for olo, ohi in o[side]:
                    if c + EDGE > olo and c - EDGE < ohi:
                        clear = False
                if not clear:
                    continue

                def at(z, d, c=c, face=face, sign=sign, along_x=along_x):
                    return (c, face + sign * d, z) if along_x else (face + sign * d, c, z)

                apex = at(APEX_Z, APEX_IN)
                base = at(BASE_Z, BASE_IN)
                mid = tuple((apex[i] + base[i]) * 0.5 for i in range(3))
                out.append({"room": rid, "side": side, "k": k, "mid": mid,
                            "light": at(LIGHT_Z, LIGHT_IN), "glow": at(GLOW_Z, GLOW_IN)})
    return out


def owner_room(nodes, cx, cy):
    for rid, n in nodes.items():
        if n.get("inside_room"):
            continue
        r = room_rect(n)
        if r["x0"] - 60 <= cx <= r["x1"] + 60 and r["y0"] - 60 <= cy <= r["y1"] + 60:
            return rid
    return "?"


# ---- ours (read back from the editor) ----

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


def named_components(p):
    names = {}
    try:
        for c in p.get_components_by_class(unreal.SceneComponent):
            names[c.get_name()] = c
    except Exception as ex:
        log("component walk failed: %s" % ex)
    return names


def is_bracket(p):
    # Round 2 bracket: a holder whose root is the ProceduralMeshComponent "TorchBracket" (pyramid, set in code).
    return "TorchBracket" in named_components(p)


def is_light(p):
    try:
        return p.get_class().get_name() == "PointLight"
    except Exception:
        return False


def light_values(p):
    try:
        lc = p.get_component_by_class(unreal.PointLightComponent)
        col = lc.get_editor_property("light_color")
        return (lc.get_editor_property("intensity"),
                (col.r, col.g, col.b),
                lc.get_editor_property("attenuation_radius"))
    except Exception as ex:
        log("light read failed: %s" % ex)
        return (None, None, None)


def material_base_path(comp):
    try:
        mat = comp.get_material(0)
        if mat is None:
            return None
        try:
            base = mat.get_base_material()
        except Exception:
            base = mat
        return base.get_path_name() if base is not None else None
    except Exception as ex:
        return "read failed: %s" % ex


def bracket_colour(comp):
    try:
        mat = comp.get_material(0)
        c = mat.get_vector_parameter_value("Color")
        return (c.r, c.g, c.b)
    except Exception:
        return None


def loc(p):
    v = p.get_actor_location()
    return (v.x, v.y, v.z)


def main():
    nodes, edges = load_map()
    opens = reference_openings(nodes, edges)
    ref = reference_torches(nodes, opens)
    log("REFERENCE from %s: torches=%d (lights %d)" % (MAP, len(ref), len(ref)))

    actor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
        unreal.DDFloorMapActor, unreal.Vector(0, 0, 0))
    actor.set_editor_property("map_file", MAP)
    actor.build_floor()
    pieces = owned_pieces(actor)
    holders = [p for p in pieces if is_bracket(p)]
    brackets = [loc(p) for p in holders]
    lights = [p for p in pieces if is_light(p)]
    if brackets:
        log("HOLDER SAMPLE: first holder location %s (expected a bracket midpoint, e.g. z 191)" % (brackets[0],))
    log("OURS: owned pieces %d; torch holders (TorchBracket) %d; point lights %d; reference torches %d"
        % (len(pieces), len(brackets), len(lights), len(ref)))

    # Mesh readback: component names and the glow and bracket materials. Triangle counts are not readable from
    # Python; the shapes are set in code (pyramid: 4 sides + 2 base triangles; glow: 3 planes x 8 spikes = 48 triangles).
    glow_paths = {}
    colours = {}
    glow_children = 0
    for h in holders:
        parts = named_components(h)
        br = parts.get("TorchBracket")
        gl = parts.get("TorchGlow")
        if gl is not None:
            glow_children += 1
            path = material_base_path(gl)
            glow_paths[path] = glow_paths.get(path, 0) + 1
        if br is not None:
            c = bracket_colour(br)
            key = tuple(round(x, 2) for x in c) if c else None
            colours[key] = colours.get(key, 0) + 1
    classes = {}
    for h in holders:
        for nm, c in named_components(h).items():
            if nm in ("TorchBracket", "TorchGlow"):
                k = nm + ":" + c.get_class().get_name()
                classes[k] = classes.get(k, 0) + 1
    log("MESH: holders with TorchBracket %d; with child TorchGlow %d" % (len(holders), glow_children))
    log("MESH: component classes read from the editor %s" % classes)
    log("MESH: shape (STATIC, from code, not read from the engine): bracket = pyramid, 4 side triangles + base; glow = 8-spike star, 3 planes")
    log("MESH: glow material base paths %s (expected %s)" % (glow_paths, GLOW_BASE))
    log("MESH: bracket Color values %s (expected %s)" % (colours, BRACKET_COLOUR))

    pos_ok = 0
    light_ok = 0
    matched_brackets = set()
    for rn in sorted(set(e["room"] for e in ref)):
        exp = [e for e in ref if e["room"] == rn]
        our_b = [b for b in brackets if owner_room(nodes, b[0], b[1]) == rn]
        our_l = [p for p in lights if owner_room(nodes, loc(p)[0], loc(p)[1]) == rn]
        log("ROOM %s: count expected %d torches; ours %d holders, %d lights" % (rn, len(exp), len(our_b), len(our_l)))
        for e in exp:
            near = min(our_b, key=lambda b: dist(b, e["mid"])) if our_b else None
            if near is not None and dist(near, e["mid"]) <= 1.0:
                pos_ok += 1
                matched_brackets.add(near)
                log("  side %d k %d: bracket mid expected %s ours %s (dist %.2f)"
                    % (e["side"], e["k"], fv(e["mid"]), fv(near), dist(near, e["mid"])))
            else:
                log("  side %d k %d: bracket mid expected %s ours NONE within 1.0" % (e["side"], e["k"], fv(e["mid"])))
            light = min(our_l, key=lambda p: dist(loc(p), e["light"])) if our_l else None
            if light is not None:
                inten, rgb, rad = light_values(light)
                lpos = loc(light)
                same_pos = dist(lpos, e["light"]) <= 1.0
                same_vals = (inten is not None and abs(inten - LIGHT_INTENSITY) < 1e-3
                             and rgb is not None and all(abs(rgb[i] - LIGHT_RGB[i]) <= 1 for i in range(3))
                             and rad is not None and abs(rad - LIGHT_RADIUS) < 1e-3)
                if same_pos and same_vals:
                    light_ok += 1
                log("  side %d k %d: light expected %s I %.2f RGB %s R %.0f; ours %s I %s RGB (%s) R %s%s"
                    % (e["side"], e["k"], fv(e["light"]), LIGHT_INTENSITY, LIGHT_RGB, LIGHT_RADIUS,
                       fv(lpos), inten, ", ".join("%.0f" % c for c in rgb) if rgb else None, rad,
                       "" if same_pos else " (position differs)"))
            else:
                log("  side %d k %d: light expected %s ours NONE" % (e["side"], e["k"], fv(e["light"])))

    extra = len(brackets) - len(matched_brackets)
    log("TORCH POSITIONS MATCH: %d of %d reference torches (bracket mid within 1.0)" % (pos_ok, len(ref)))
    log("HOLDERS NOT MATCHED TO A REFERENCE TORCH: %d" % extra)
    log("LIGHT VALUES MATCH: %d of %d reference lights (position within 1.0; intensity, colour, radius equal)"
        % (light_ok, len(ref)))
    log("TOTAL: ours holders %d, lights %d; reference %d" % (len(brackets), len(lights), len(ref)))
    log("FLICKER: NOT RUN (needs play-in-editor; not in this test)")

    log_path = None
    try:
        log_path = os.path.join(unreal.Paths.project_log_dir(), "DelveDeeperTest.log")
    except Exception:
        pass
    if log_path and os.path.exists(log_path):
        with open(log_path, "rb") as f:
            text = f.read().decode("utf-8", errors="replace")
        problems = [l.strip() for l in text.splitlines() if "Build Floor problem" in l]
        log("Build Floor problem lines in log: %d" % len(problems))

    actor.clear_floor()
    try:
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(actor)
    except Exception as ex:
        log("destroy_actor: %s" % ex)


try:
    main()
except Exception:
    log("RAISED " + traceback.format_exc())
