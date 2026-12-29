"""t008_chest_look (Software Engineer, sw-chest-open, 2026-12-25): goes down into the dungeon, stands 150 cm in front of
chest_01 with the camera aimed at it, writes what the hero has in focus before the first E press, presses E, and passes
only when the editor log shows DDEVENT chest_hoard_hold for that chest. Three pictures: shut, open (gold still shown),
empty (about five seconds after the press)."""
import sys
sys.path.insert(0, "C:/src/a8_freeform_unreal/DelveDeeperTest/Tests")
import math
import time
import unreal
import dd_moves as m

CHEST_WANT = "chest_01"
EYE_ABOVE_CAPSULE = 50.0  # assumed eye height above the pawn's actor location, cm (check the shut picture)


def chests():
    return [c for c in m.find_all("DDChest") if m.ret(m.call(c, "GetDemoId"))]


def pick_chest():
    """chest_01 if the dungeon has it; else the chest nearest the hero (and the row says so)."""
    found = chests()
    for c in found:
        if m.ret(m.call(c, "GetDemoId")) == CHEST_WANT:
            return c, "found %s" % CHEST_WANT
    p = m.pawn()
    if not found or p is None:
        return None, "no DDChest in this level: %s" % m.class_names()
    c = m.nearest(found, p.get_actor_location())
    return c, "%s not in this level; using %s" % (CHEST_WANT, m.ret(m.call(c, "GetDemoId")))


def aim_at(chest):
    """Turn the camera to the chest and tilt it down so the whole chest is in the picture."""
    p = m.pawn()
    c = m.controller()
    cl = chest.get_actor_location()
    pl = p.get_actor_location()
    dx, dy = cl.x - pl.x, cl.y - pl.y
    d = math.hypot(dx, dy) or 1.0
    yaw = math.degrees(math.atan2(dy, dx))
    eye_z = pl.z + EYE_ABOVE_CAPSULE
    pitch = math.degrees(math.atan2((cl.z + 40.0) - eye_z, d))
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    return pitch, yaw


def focus_row(chest, cid, tag):
    """What the hero has in focus right now (the game's own focus, read by GetFocus)."""
    p = m.pawn()
    ok, f = m.call(p, "GetFocus")
    if not ok:
        m.say("focus %s" % tag, "FAIL", "GetFocus not callable: %s" % f)
        return False
    f = m._unpack(f)
    if f is None:
        m.say("focus %s" % tag, "FAIL", "nothing in focus; chest %s, %s" % (cid, m._prompt_of(chest)))
        return False
    fid = m.ret(m.call(f, "GetDemoId"))
    name = f.get_name()
    is_chest = fid == cid
    m.say("focus %s" % tag, "PASS" if is_chest else "FAIL",
          "focus is %s (demo id %r, object %s): %s"
          % ("the chest" if is_chest else "NOT the chest", fid, name, m._prompt_of(f)))
    return is_chest


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    # Step 1: go down first (dd_moves.py go_down). The hero starts in town; the chest is in the dungeon.
    yield from m.go_down()
    yield 1.0
    m.key("T", 0.2)  # the torch key (DDDemoCharacter.cpp, MapKey T): lights the torch for the pictures
    yield 1.5
    chest = None
    how = ""
    waited = 0.0
    while chest is None and waited < 12.0:  # wait for the dungeon's things to appear
        chest, how = pick_chest()
        if chest is None:
            yield 0.5
            waited += 0.5
    if chest is None:
        m.say("pick chest", "FAIL", how)
        return
    cid = m.ret(m.call(chest, "GetDemoId"))
    m.say("pick chest", "PASS", "%s; %s" % (cid, how))
    # Step 1 (cont.): about 150 cm from the chest, facing it, camera tilted so the whole chest is in the picture.
    yield from m.stand_in_front(chest, 150.0)
    yield 0.3
    pitch, yaw = aim_at(chest)
    m.say("aim", "PASS", "pitch %.1f yaw %.1f" % (pitch, yaw))
    yield 1.5
    # Step 2: the focus row, before the first E press.
    in_focus = focus_row(chest, cid, "before E")
    # Step 4a: the shut picture.
    yield from m.take_picture("chest_look_shut")
    # Step 3: press E; the outcome is read from the editor log, not from a picture.
    h0 = m._hero_now() or {}
    off = m._log_offset()
    m.key("E", 0.2)
    t_press = time.time()
    yield 0.4
    # Step 4b: the open picture, while the heap is still held up (kHoardHoldSeconds, 3 s, PROPOSAL).
    yield from m.take_picture("chest_look_open")
    yield 2.0
    hoard = m._log_since(off, "DDEVENT chest_hoard_hold " + cid)
    h1 = m._hero_now() or {}
    ok = bool(hoard)
    m.say("chest opened", "PASS" if ok else "FAIL",
          "in focus=%s; hoard lines=%s; gold %s->%s pack %s->%s"
          % (in_focus, hoard[-1:] or "none", h0.get("gold", 0), h1.get("gold", 0),
             h0.get("pack", 0), h1.get("pack", 0)))
    # Step 4c: the empty picture about five seconds after the press.
    left = 5.0 - (time.time() - t_press)
    if left > 0:
        yield left
    yield from m.take_picture("chest_look_empty")


m.run(main_steps, hold=240, limit=900.0)
