"""t008_hand_sw3_test.py: T008 piece sw-hand-cold-3 (the hand's skin in town).

One run, three pictures, looked at by eye (no boxes, no medians):
  1. A dark-skinned hero (skin_tone 4, the darkest tone in looks.json) stands beside the shopkeeper in town.
  2. A light-skinned hero (skin_tone 0, the default) stands beside the shopkeeper in town.
  3. The same light-skinned hero goes down into the mine: the picture must not have got worse.
The DDEVENT hand_tint log lines show skin_dim=1.000 town=1 in town and skin_dim=0.450 town=0 in the mine.

Uses dd_moves (Tests/dd_moves.py) for the store calls, the stand, and the pictures.
Run from the crew folder:
    orchestration/unreal_test.sh t008_hand_sw3_test.py
Rows go to t008_hand_sw3_results.txt in the Screenshots/T008 folder.
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m


def look(skin_tone):
    """Same look as dd_moves._look(), with the skin tone set (0 light .. 4 dark)."""
    a = unreal.DDAppearance()
    a.set_editor_property("body", "body_f")
    a.set_editor_property("face", "face_2")
    a.set_editor_property("hair", "hair_2")
    a.set_editor_property("clothes", "clothes_1")
    a.set_editor_property("skin_tone", skin_tone)
    return a


def start_hero_tone(cls, name, skin_tone):
    """Start a new game with one hero of the given class and skin tone, in town."""
    s = None
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            break
        yield 0.2
        waited += 0.2
    if s is None:
        m.say("start_hero %s" % name, "FAIL", "no DDGameStore after 20 s")
        return False
    ok_g, gid = m.call(s, "new_game", "T008 hand sw3 " + cls)
    m.call(s, "set_seed", 7004)
    ok_c, cid = m.call(s, "new_character", name, "f", look(skin_tone),
                       unreal.DDAlign.NEUTRAL, cls, m._stats(cls))
    cid = m._unpack(cid) if ok_c else None
    yield 0.6
    if not ok_c or not m._valid_id(cid):
        m.say("start_hero %s" % name, "FAIL", "new_character: %s" % (cid,))
        return False
    m.HERO["id"], m.HERO["name"] = cid, name
    yield 0.4
    m.say("start_hero %s" % name, "PASS", "tone=%d class=%s id=%s game=%s" % (skin_tone, cls, cid, gid))
    return True


def find_shopkeeper():
    cands = m.find_all("DDTalker") + m.find_all("DDTownFigure")
    pick = []
    for t in cands:
        nid = m.ret(m.call(t, "get_npc_id")) or ""
        if "shopkeeper" in str(nid).lower():
            pick.append(t)
    return m.nearest(pick, m.pawn().get_actor_location()) if pick else None


def heal():
    m.call(m.store(), "heal_character", m.HERO["id"], 200)


def picture_beside_shopkeeper(label):
    tk = find_shopkeeper()
    if tk is None:
        m.say(label, "FAIL", "no shopkeeper talker found in town")
        return
    heal()
    m.stand_at(tk, 200.0)
    yield 1.2
    yield from m.take_picture(label)
    yield 0.5


def main_steps():
    ok_dark = yield from start_hero_tone("warrior", "Dara", 4)
    if ok_dark:
        yield 1.0
        yield from picture_beside_shopkeeper("beside_shopkeeper_dark_hero")

    ok_light = yield from start_hero_tone("warrior", "Ada", 0)
    if not ok_light:
        return
    yield 1.0
    yield from picture_beside_shopkeeper("beside_shopkeeper_light_hero")

    heal()
    ok_down = yield from m.go_down()
    yield 2.0
    heal()
    yield from m.take_picture("mine_light_hero")
    yield 0.5
    m.say("mine picture", "PASS" if ok_down else "FAIL", "went down=%s" % (ok_down,))


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_hand_sw3_results.txt")
