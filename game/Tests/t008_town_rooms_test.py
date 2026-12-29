"""t008_town_rooms_test.py: one picture of each town room with the person who works there (T008 hands).

Uses the moves in dd_moves.py. Rows go to Saved/Screenshots/T008/t008_town_rooms_test_results.txt.
Also lists the actors named like discs, so the round green and blue discs by the door can be found.
"""

import os
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m
import unreal

# (picture label, talker name part) for the inn, the shop, the hall and the seer's place
ROOMS = [
    ("inn", "innkeeper"),
    ("shop", "shopkeeper"),
    ("hall", "hall"),
    ("seer", "seer"),
]


def _talker(name_part):
    """The talker whose id or actor name contains name_part, nearest to the pawn (as talk() does)."""
    want = name_part.lower()
    cands = m.find_all("DDTalker") + m.find_all("DDTownFigure")
    pick = []
    for t in cands:
        nid = m.ret(m.call(t, "get_npc_id")) or ""
        if want in str(nid).lower() or want in t.get_name().lower():
            pick.append(t)
    if not pick:
        return None
    return m.nearest(pick, m.pawn().get_actor_location())


def _disc_rows():
    """Every static-mesh component on the pawn (camera and hands included), with its mesh, visibility, place and scale.

    The discs by the door are probably components on the first-person camera, not actors, so this lists components.
    Also lists actors whose name or class says disc or round.
    """
    rows = []
    pawn = m.pawn()
    for comp in pawn.get_components_by_class(unreal.StaticMeshComponent):
        try:
            mesh = comp.get_editor_property("static_mesh")
            mesh_name = mesh.get_name() if mesh else "none"
            vis = comp.get_editor_property("visible")
            loc = comp.get_editor_property("relative_location")
            scl = comp.get_editor_property("relative_scale3d")
            rows.append("COMP %s mesh=%s visible=%s rel_loc=(%.0f, %.0f, %.0f) rel_scale=(%.2f, %.2f, %.2f)"
                        % (comp.get_name(), mesh_name, vis, loc.x, loc.y, loc.z, scl.x, scl.y, scl.z))
        except Exception as e:  # keep listing the rest if one component refuses a property
            rows.append("COMP %s unreadable: %s" % (comp.get_name(), e))
    for a in m.find_all(""):
        n = a.get_name()
        c = a.get_class().get_name()
        if "disc" in (n + " " + c).lower() or "round" in n.lower():
            loc = a.get_actor_location()
            rows.append("ACTOR %s [%s] at (%.0f, %.0f, %.0f) scale %s"
                        % (n, c, loc.x, loc.y, loc.z, a.get_actor_scale3d()))
    return rows


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 0.5
    for label, who in ROOMS:
        tk = _talker(who)
        if tk is None:
            m.say("room " + label, "FAIL", "no talker matches '%s'" % who)
            continue
        m.say("room " + label, "PASS", "talker %s" % tk.get_name())
        yield from m.stand_in_front(tk, 200.0)
        yield 0.8
        yield from m.take_picture("town_room_" + label)
    rows = _disc_rows()
    m.say("discs", "PASS" if rows else "FAIL", " ; ".join(rows) or "no disc-like actor in this level")


m.run(main_steps, level="/Game/Maps/TownLevel", results="t008_town_rooms_test_results.txt")
