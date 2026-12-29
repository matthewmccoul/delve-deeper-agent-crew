"""t008_sw_mapmarks_test.py: T008 piece sw-map-marks (one build, one run).

Thief, a new hero made on the store (start_hero, not the creation-page UI). Goes down to the dungeon.
Searches (F) from 300 cm until the nearest armed plate is noticed; 300 cm keeps the hero in the plate's
own cell. Steps out to 600 cm (the next cell) and drops a torch there, so the loot mark and the trap
mark are in different cells. Pictures: the small map, then the large map (N), with both marks.
Then disarms the plate (E at 150 cm); if it stays armed, springs it on the store. Takes the torch
(pick_up). Pictures again: both marks should be gone.
Rows: Saved/Screenshots/T008/t008_sw_mapmarks_test_results.txt. Pictures: Saved/Screenshots/T008/.
Heals the hero before each step (monsters). Run from the crew folder:
orchestration/unreal_test.sh t008_sw_mapmarks_test.py
"""

import math
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

SEARCH_TRIES = 30
ITEM = "torch_dark"
ST = {}  # plate, trap id, drop point, pile
DEATH_TRAP = "trap_pit_01"


def item_count(item_id):
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return None
    return sum(int(s.get_editor_property("count")) for s in c.get_editor_property("pack")
               if str(s.get_editor_property("id")) == str(item_id))


def hero_xp():
    """XP of the selected class, hit points and the dead flag."""
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return None, None, None
    sel = str(c.get_editor_property("selected_class"))
    xp = None
    for cp in c.get_editor_property("classes"):
        if str(cp.get_editor_property("class_id")) == sel:
            xp = cp.get_editor_property("xp")
    return xp, c.get_editor_property("hit_points"), c.get_editor_property("dead")


def heal():
    m.call(m.store(), "heal_character", m.HERO["id"], 99)
    yield 0.3


def dist_cm(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def piles_near(p, radius=200.0):
    out = []
    for pile in m.find_all("DDLootPile"):
        try:
            if dist_cm(pile.get_actor_location(), p) < radius:
                out.append(pile)
        except Exception:  # noqa: BLE001
            continue
    return out


def wait_for_plates():
    # The dungeon's things may arrive a little after the doorway: wait up to 15 s.
    for _ in range(15):
        if m.find_all("DDTrapPlate"):
            break
        yield 1.0
    return m.find_all("DDTrapPlate")


def is_noticed(plate):
    return bool(m.ret(m.call(plate, "IsNoticed")))


def is_armed(plate):
    return bool(m.ret(m.call(plate, "IsArmed")))


def part_notice(plates):
    # QA take-back (T008): leave the pit for the death row at the end (1d6, always at least 1 damage);
    # gust does 0 damage and the darts can both be resisted.
    others = [p for p in plates if str(m.ret(m.call(p, "GetTrapId"))) != DEATH_TRAP]
    plate = m.nearest(others or plates, m.pawn().get_actor_location())
    tid = str(m.ret(m.call(plate, "GetTrapId")))
    ST["plate"], ST["tid"] = plate, tid
    pre = is_noticed(plate)
    m.say("plate unnoticed before search " + tid, "PASS" if not pre else "FAIL",
          "IsNoticed=%s before any search" % pre)
    yield from heal()
    m.stand_at(plate, 300.0)
    yield 0.5
    tries = 0
    for tries in range(1, SEARCH_TRIES + 1):
        m.call(m.store(), "heal_character", m.HERO["id"], 99)
        m.key("F")
        yield 1.2
        if is_noticed(plate):
            break
    noticed, armed = is_noticed(plate), is_armed(plate)
    ok = noticed and armed
    m.say("notice trap " + tid, "PASS" if ok else "FAIL",
          "IsNoticed=%s IsArmed=%s after %d search press(es)" % (noticed, armed, tries))
    return ok


def part_drop():
    # 600 cm from the plate: the next cell (cells are 800 cm wide), so the pile's mark is not on the trap's.
    yield from heal()
    m.stand_at(ST["plate"], 600.0)
    yield 0.6
    drop = m.pawn().get_actor_location()
    ST["drop"] = drop
    before = len(piles_near(drop))
    m.call(m.store(), "add_item", m.HERO["id"], ITEM, 1)
    yield 0.5
    idx = m.pack_index_of(ITEM)
    if idx is None:
        m.say("drop torch", "FAIL", "%s not in the pack after add_item" % ITEM)
        return False
    ok_call, msg = m.call(m.store(), "drop_item", m.HERO["id"], idx, 1)
    yield 1.0
    after = len(piles_near(drop))
    for _ in range(8):
        if after > before:
            break
        yield 0.5
        after = len(piles_near(drop))
    piles = piles_near(drop)
    ST["pile"] = piles[0] if piles else None
    ok = bool(ok_call and after > before and ST["pile"] is not None)
    pile_z = ST["pile"].get_actor_location().z if ST["pile"] is not None else None
    pawn_z = m.pawn().get_actor_location().z
    m.say("drop torch", "PASS" if ok else "FAIL",
          "drop_item call=%s (%s); piles near drop before=%d after=%d; pile z=%s pawn z=%s (feet = pawn - 100)"
          % (ok_call, msg, before, after, pile_z, pawn_z))
    return ok


def pictures(label):
    # The small map is in the HUD; N opens the large map (not in town). Both are whole-window pictures.
    yield from m.shot_ui("small_" + label)
    m.key("N")
    yield 1.2
    yield from m.shot_ui("large_" + label)
    m.key("N")
    yield 0.8


def part_clear():
    plate, tid = ST["plate"], ST["tid"]
    yield from heal()
    m.stand_at(plate, 150.0)
    yield 0.5
    for _ in range(3):
        m.key("E")
        yield 1.5
        if not is_armed(plate):
            break
    # Read the store's own flags after E: a failed disarm springs the trap by rule (decisions-rules.md section 1).
    disarmed = bool(m.ret(m.call(m.store(), "IsTrapDisarmed", tid)))
    sprung = bool(m.ret(m.call(m.store(), "IsTrapSprung", tid)))
    how = "E: disarmed" if disarmed else ("E: sprung (failed disarm)" if sprung else "E did nothing")
    if is_armed(plate):
        how = "store spring_trap (test fallback; E did not clear it)"
        m.call(m.store(), "spring_trap", m.HERO["id"], tid, False)
        yield 1.0
        sprung = bool(m.ret(m.call(m.store(), "IsTrapSprung", tid)))
    armed = is_armed(plate)
    m.say("clear trap " + tid, "PASS" if not armed else "FAIL",
          "IsArmed=%s IsTrapDisarmed=%s IsTrapSprung=%s; route=%s" % (armed, disarmed, sprung, how))
    return not armed


def part_take():
    drop = ST["drop"]
    if ST.get("pile") is None:
        m.say("take torch", "NOT RUN", "no pile found after the drop")
        return False
    yield from heal()
    # QA take-back (T008): piles are destroyed and drawn again at every store change (UDDLootSubsystem::Redraw),
    # so the pile held since the drop is stale. Find the pile again near the drop point just before taking it.
    near = piles_near(drop)
    pile = m.nearest(near, drop) if near else None
    if pile is None:
        m.say("take torch", "FAIL", "no pile within 200 cm of the drop point when it was time to take it")
        return False
    pl = pile.get_actor_location()
    before = len(piles_near(drop))
    torch0 = item_count(ITEM)
    yield from m.pick_up(pile)
    yield 1.0
    after = len(piles_near(drop))
    torch1 = item_count(ITEM)
    ok = after < before and torch1 is not None and torch0 is not None and torch1 > torch0
    m.say("take torch", "PASS" if ok else "FAIL",
          "pile found again at %.0f,%.0f,%.0f; piles near drop %d->%d; %s in pack %s->%s"
          % (pl.x, pl.y, pl.z, before, after, ITEM, torch0, torch1))
    return ok


def part_death_xp():
    """A hero killed by a trap gets no trap_triggered XP (SpringTrap, DDGameStore_World.cpp).
    1 HP left, then the pit goes off on the store, unresisted (1d6, at least 1 damage). No yield in between,
    so no monster can strike first."""
    tid = DEATH_TRAP
    if m.ret(m.call(m.store(), "IsTrapSprung", tid)) or m.ret(m.call(m.store(), "IsTrapDisarmed", tid)):
        m.say("trap death no xp", "NOT RUN", "%s already cleared earlier in the run" % tid)
        return False
    yield from heal()
    xp0, hp0, _d = hero_xp()
    m.call(m.store(), "damage_character", m.HERO["id"], int(hp0) - 1)
    xp1, hp1, dead1 = hero_xp()
    m.call(m.store(), "spring_trap", m.HERO["id"], tid, False)
    xp2, hp2, dead2 = hero_xp()
    sprung = bool(m.ret(m.call(m.store(), "IsTrapSprung", tid)))
    yield 1.0
    ok = bool(hp1 == 1 and not dead1 and sprung and dead2 and xp2 == xp1)
    m.say("trap death no xp", "PASS" if ok else "FAIL",
          "%s spring_trap(resisted=False) at hp %s (dead=%s): sprung=%s; hp %s->%s dead=%s; xp %s->%s (full hp %s, xp %s)"
          % (tid, hp1, dead1, sprung, hp1, hp2, dead2, xp1, xp2, hp0, xp0))
    return ok


def main_steps():
    yield from m.start_hero("thief", "Pip")
    m.say("hero stats", "INFO", "start_hero sets thief dex 14 (brief said main stat 12); marks do not depend on it")
    m.say("creation page route", "NOT RUN", "start_hero uses the store API; the creation-page UI was not driven")
    yield from m.go_down()
    yield 2.0
    plates = yield from wait_for_plates()
    m.say("plates", "INFO", "DDTrapPlate found=%d" % len(plates))
    if not plates:
        m.say("summary", "FAIL", "no trap plate in the dungeon")
        return
    ok_notice = yield from part_notice(plates)
    if not ok_notice:
        m.say("summary", "FAIL", "plate not noticed; no marks to show")
        return
    ok_drop = yield from part_drop()
    # Pictures are taken even if the drop failed: the picture then shows what the map really says.
    yield from pictures("marks_on")
    xp_a = hero_xp()[0]
    ok_clear = yield from part_clear()
    m.say("xp for the first trap (lived)", "INFO", "selected-class xp %s->%s" % (xp_a, hero_xp()[0]))
    ok_take = yield from part_take()
    yield from pictures("marks_off")
    m.say("reload check", "NOT RUN", "not in this run (the brief's run list has no save and reload)")
    both = bool(ok_clear and ok_take)
    m.say("both marks gone", "PASS" if both else "FAIL",
          "trap cleared=%s; loot taken=%s" % (ok_clear, ok_take))
    yield from part_death_xp()


m.run(main_steps, limit=1500.0, level="/Game/Maps/TownLevel",
      results="t008_sw_mapmarks_test_results.txt")
