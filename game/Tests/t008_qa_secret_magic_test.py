"""t008_qa_secret_magic_test (QA Tester, T008 qa-secret-magic): one run, three checks the engineer's run left out.

1. The magic key: a Warrior (no Unlock spell) with a magic key (con_key, bought in the shop) stands 150 cm from the
   hidden door's wall and tries the key as a player would: M, then the key's hotbar slot. The door must stay hidden
   and the key must still be in the pack.
2. Nothing gives the door away: a picture of the wall before the find (new game, Thief), plus the prompt and marker read.
3. The hotbar key: the Thief casts Unlock with hotbar key 1 ("One") until the door is found. Mana must drop on each
   cast; XP must rise by 20 once (one extra cast after the find must add none). A mana top-up between casts is a TEST
   SETTING, logged.
The door list is read first: a secret door other than e09 is used if the floor has one, else e09.
Changes no game code. Rows: Saved/Screenshots/T008/t008_qa_secret_magic_test_results.txt."""
import math
import os
import sys

import unreal
try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

UNLOCK_MANA = 3
CAST_WAIT = 4.2
MAX_CASTS = 12
SECRET_MID = (800.0, 3200.0)   # smelter_hall side of e09 (the engineer's script)
STAND_CM = 150.0
SECRET_XP = 20
MISS_TEXT = "Nothing answers."
FOUND_TEXT = "You find a hidden door."
KEY_NAMES = ["One", "Two", "Three", "Four", "Five", "Six"]


def hero():
    return m.ret(m.call(m.store(), "get_character", m.HERO["id"]))


def mana():
    c = hero()
    if c is None:
        return None
    try:
        return int(c.get_editor_property("mana"))
    except Exception:  # noqa: BLE001
        return int(c.get_editor_property("Mana"))


def xp_total():
    c = hero()
    if c is None:
        return None
    total = 0
    for cp in c.get_editor_property("classes"):
        for nm in ("xp", "Xp"):
            try:
                total += int(cp.get_editor_property(nm))
                break
            except Exception:  # noqa: BLE001
                pass
    return total


def spells():
    c = hero()
    if c is None:
        return []
    try:
        return [str(s) for s in c.get_editor_property("spells")]
    except Exception:  # noqa: BLE001
        return []


def pack_text():
    c = hero()
    if c is None:
        return "no hero"
    return ", ".join("%s x%s" % (s.get_editor_property("id"), s.get_editor_property("count"))
                     for s in c.get_editor_property("pack"))


def key_count():
    c = hero()
    if c is None:
        return None
    n = 0
    for s in c.get_editor_property("pack"):
        if str(s.get_editor_property("id")) == "con_key":
            n += int(s.get_editor_property("count"))
    return n


def hotbar_slot_of(item_id):
    """Hotbar slot as DDDemoCharacter::QuickKey counts it: spells first, then consumables in pack order.
    Consumables are told by the items.json id prefix 'con_' (con_potion, con_crystal, con_key)."""
    c = hero()
    if c is None:
        return None
    idx = len(spells())
    for s in c.get_editor_property("pack"):
        sid = str(s.get_editor_property("id"))
        if not sid.startswith("con_"):
            continue
        if sid == item_id:
            return idx
        idx += 1
    return None


def doors():
    out = []
    for d in m.find_all("DDFloorDoor"):
        out.append((str(m.ret(m.call(d, "get_door_id")) or ""), str(m.ret(m.call(d, "get_kind_text")) or ""),
                    m.ret(m.call(d, "is_revealed")), d))
    return out


def pick_secret():
    """A secret door not found yet, other than e09 if there is one; else e09."""
    all_d = doors()
    listing = "; ".join("%s kind=%s revealed=%s" % (i, k, r) for i, k, r, _ in all_d)
    secret = [x for x in all_d if "secret" in x[1].lower() and not x[2]]
    others = [x for x in secret if x[0] != "e09"]
    if others:
        return others[0], listing, "a secret door other than e09 is used: %s" % others[0][0]
    e09 = [x for x in all_d if x[0] == "e09"]
    if e09:
        return e09[0], listing, "no secret door other than e09 on the floor; e09 used"
    return None, listing, "no e09 door actor"


def door_state(door):
    return "is_revealed=%s kind=%s" % (m.ret(m.call(door, "is_revealed")), m.ret(m.call(door, "get_kind_text")))


def marker_near(door):
    loc = door.get_actor_location()
    near = [a for a in m.find_all("DDDemoInteractable") if m.dist2(a.get_actor_location(), loc) <= 300.0]
    return m.nearest(near, loc) if near else None


def place_beside(door):
    p, c = m.pawn(), m.controller()
    if p is None:
        return None
    loc = door.get_actor_location()
    vx, vy = SECRET_MID[0] - loc.x, SECRET_MID[1] - loc.y
    n = math.hypot(vx, vy) or 1.0
    tx, ty = loc.x + vx / n * STAND_CM, loc.y + vy / n * STAND_CM
    p.set_actor_location(unreal.Vector(tx, ty, p.get_actor_location().z), False, False)
    yaw = math.degrees(math.atan2(loc.y - ty, loc.x - tx))
    if c is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    return math.hypot(tx - loc.x, ty - loc.y)


def heal():
    m.call(m.store(), "heal_character", m.HERO["id"], 999)


def into_dungeon(tag):
    yield 1.0
    heal()
    yield 0.4
    down = yield from m.go_down()
    m.say("go_down %s" % tag, "PASS" if down else "NOT RUN", "walk to the dungeon: %s" % down)
    yield 3.0
    return down


# ---------------------------------------------------------------- part 1: Warrior with a magic key
def warrior_part():
    ok = yield from m.start_hero("warrior", "Brann")
    if not ok:
        m.say("key_start", "NOT RUN", "no Warrior started")
        return
    bought = yield from m.buy_item("con_key")
    if not bought:
        m.call(m.store(), "add_gold", m.HERO["id"], 20)
        yield 0.3
        bought = yield from m.buy_item("con_key")
        m.say("key_gold", "INFO", "test setting: add_gold 20 before a second buy; bought %s" % bought)
    sp = spells()
    m.say("key_hero", "PASS" if (key_count() or 0) >= 1 and "spell_unlock" not in sp else "FAIL",
          "Warrior spells %s; pack: %s" % (sp, pack_text()))
    down = yield from into_dungeon("warrior")
    if not down:
        return
    sel, listing, why = pick_secret()
    m.say("door_list", "INFO", "%s | %s" % (listing, why))
    if sel is None:
        return
    did, _, _, door = sel
    heal()
    dist = place_beside(door)
    yield 0.8
    k0, r0 = key_count(), m.ret(m.call(door, "is_revealed"))
    m.say("key_before", "INFO", "Warrior %s cm from %s; door %s; keys %s" % (
        ("%.0f" % dist) if dist else "n/a", did, door_state(door), k0))

    off = m._log_offset()
    m.key("M", 0.1)
    yield 2.0
    k1, r1 = key_count(), m.ret(m.call(door, "is_revealed"))
    hit1 = m._log_since(off, FOUND_TEXT)
    m.say("key_M", "PASS" if (not r1 and k1 == k0 and not hit1) else "FAIL",
          "M pressed: door %s; keys %s -> %s; found lines %d" % (door_state(door), k0, k1, len(hit1)))

    slot = hotbar_slot_of("con_key")
    if slot is None or slot >= len(KEY_NAMES):
        m.say("key_hotbar", "NOT RUN", "con_key hotbar slot %s is outside keys 1-6; pack: %s" % (slot, pack_text()))
        return
    heal()
    off = m._log_offset()
    m.key(KEY_NAMES[slot], 0.1)
    yield 2.0
    k2, r2 = key_count(), m.ret(m.call(door, "is_revealed"))
    hit2 = m._log_since(off, FOUND_TEXT)
    m.say("key_hotbar", "PASS" if (not r2 and k2 == k0 and not hit2) else "FAIL",
          "hotbar key %d (%s) pressed: door %s; keys %s -> %s; found lines %d; pack: %s"
          % (slot + 1, KEY_NAMES[slot], door_state(door), k1, k2, len(hit2), pack_text()))


# ---------------------------------------------------------------- parts 2 and 3: Thief, hotbar key 1
def thief_part():
    ok = yield from m.start_hero("thief", "Pip")
    if not ok:
        m.say("hot_start", "NOT RUN", "no Thief started")
        return
    sp = spells()
    m.say("hot_hero", "PASS" if sp[:1] == ["spell_unlock"] else "FAIL",
          "Thief spells %s (hotbar key 1 = the first spell)" % sp)
    down = yield from into_dungeon("thief")
    if not down:
        return
    sel, listing, why = pick_secret()
    m.say("door_list_thief", "INFO", why)
    if sel is None:
        return
    did, _, _, door = sel
    heal()
    dist = place_beside(door)
    yield 0.8
    marker = marker_near(door)
    ptxt = m._prompt_of(marker) if marker is not None else "no marker within 300 cm"
    m.say("before_find", "PASS" if (not m.ret(m.call(door, "is_revealed"))) else "FAIL",
          "%s cm from %s; door %s; nearest interactable %s; its prompt: %s (picture decides)"
          % (("%.0f" % dist) if dist else "n/a", did, door_state(door),
             marker.get_name() if marker is not None else None, ptxt))
    yield from m.shot_ui("wall_before_find")

    m0, x0 = mana(), xp_total()
    casts, found, drops = 0, False, 0
    while casts < MAX_CASTS:
        if m.ret(m.call(door, "is_revealed")):
            found = True
            break
        heal()
        mp = mana()
        if mp is None:
            break
        if mp < UNLOCK_MANA:
            # TEST SETTING, not a game rule: the Thief's pool (5) covers one Unlock (3).
            m.call(m.store(), "restore_mana", m.HERO["id"], 99)
            yield 0.3
            m.say("topup %d" % casts, "INFO", "test setting: restore_mana before cast %d (mana %s -> %s)"
                  % (casts + 1, mp, mana()))
            mp = mana()
        off = m._log_offset()
        m.key("One", 0.1)
        casts += 1
        yield CAST_WAIT
        mn = mana()
        miss, hit = m._log_since(off, MISS_TEXT), m._log_since(off, FOUND_TEXT)
        if mn is not None and mp is not None and mn == mp - UNLOCK_MANA:
            drops += 1
        m.say("cast %d" % casts, "INFO", "hotbar 1: mana %s -> %s; %s; miss line %d, found line %d"
              % (mp, mn, door_state(door), len(miss), len(hit)))
        if hit or m.ret(m.call(door, "is_revealed")):
            found = True
            break
    x1 = xp_total()
    m.say("hot_mana", "PASS" if casts and drops == casts else "FAIL",
          "mana dropped by %d on %d of %d casts" % (UNLOCK_MANA, drops, casts))
    gained = (x1 - x0) if (x0 is not None and x1 is not None) else None
    m.say("hot_found", "PASS" if found else "NOT RUN",
          "%s found by hotbar key 1 after %d casts: %s; door %s" % (did, casts, found, door_state(door)))
    m.say("hot_xp", "PASS" if found and gained == SECRET_XP else ("NOT RUN" if not found else "FAIL"),
          "XP %s -> %s (gain %s; expect %d)" % (x0, x1, gained, SECRET_XP))
    if not found:
        return
    yield from m.shot_ui("wall_after_find")
    # one more cast after the find: no second XP
    if (mana() or 0) < UNLOCK_MANA:
        m.call(m.store(), "restore_mana", m.HERO["id"], 99)
        yield 0.3
    heal()
    mp = mana()
    m.key("One", 0.1)
    yield CAST_WAIT
    x2 = xp_total()
    m.say("hot_xp_once", "PASS" if x2 == x1 else "FAIL",
          "extra cast after the find: mana %s -> %s; XP %s -> %s" % (mp, mana(), x1, x2))


def main_steps():
    yield from warrior_part()
    yield 1.0
    yield from thief_part()
    yield 0.5


m.run(main_steps, hold=240, limit=900.0, level="/Game/Maps/TownLevel", results="t008_qa_secret_magic_test_results.txt")
