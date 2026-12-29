"""t008_sw_afflictions_test.py: T008 job sw-afflictions-2 (piece: whole-game).

Rows for the afflictions (work/T008/design/afflictions.md): stun, poison, healer cure, rest and save,
a real pit fall, real dart volleys, the poison drain in the dungeon, and the cannot-flee message in a fight.
Test hero: creation page (name Pip, Neutral, STR to 12, Warrior, Begin). Full-height walls are the rule.
Pictures "Stunned" and "Poisoned" are taken with m.shot_ui while the word is on screen.
Rows go to Saved/Screenshots/T008/t008_sw_afflictions_test_results.txt.

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw_afflictions_test.py
"""

import math
import os
import re
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m


PIT = (6500.0, 1400.0, 0.0)    # trap_pit_01
DART = (4650.0, 2400.0, 0.0)   # trap_dart_01
FLEE_XP = 5


def menu():
    for x in unreal.ObjectIterator(unreal.DDMenu):
        if x is not None and not x.get_name().startswith("Default__"):
            return x
    return None


def moved(a, b):
    """Distance in cm between two vectors (the Unreal vector type has no size())."""
    return math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2)


def poison_of(s):
    """PoisonDaysLeft from the store's state dump; None when the dump does not show it."""
    txt = str(m.ret(m.call(s, "dump_state")))
    mt = re.search(r"poison_days_left\W+(\d+)", txt)
    return int(mt.group(1)) if mt else None


def check(row, cond, text):
    m.say(row, "PASS" if cond else "FAIL", text)


def tail(lines):
    return " || ".join(lines)[-420:] or "none"


def pawn_loc():
    return m.pawn().get_actor_location()


def xp_total():
    """Sum of the XP of every class the hero has (FDDClassProgress.xp)."""
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return None
    total = 0
    for cp in c.get_editor_property("classes"):
        total += int(cp.get_editor_property("xp"))
    return total


def texts(row):
    """Page text: a click on a name that matches nothing writes the diag line with the page in it."""
    off = m._log_offset()
    m.click("zzqqnomatch")
    yield 0.6
    lines = [ln for ln in m._log_since(off, "dd.click") if "diag" in ln]
    t = " || ".join(lines) or "no diag line"
    m.say(row, "INFO", "text read: %s" % t)
    return t


def wait_log(off, needle, limit):
    """Generator: True when needle shows in the log since off, polled every 0.5 s up to limit seconds."""
    waited = 0.0
    while waited < limit:
        if m._log_since(off, needle):
            return True
        yield 0.5
        waited += 0.5
    return bool(m._log_since(off, needle))


def heal():
    m.call(m.store(), "HealCharacter", m.HERO["id"], 999)
    yield 1.0


def go_up_rest_down():
    """Rest in town clears the day's sprung plates, so the next fall or volley can spring again."""
    yield from m.go_up()
    yield 1.0
    yield from m.rest_at_inn()
    yield 1.0
    yield from m.go_down()
    yield 1.0


def create_hero():
    """Creation page: name, Neutral, STR to 12, Warrior, Begin (the test setting in the brief)."""
    mn = menu()
    m.call(mn, "open", "creation")
    yield 1.2
    m.cmd("dd.type Pip")
    yield 0.6
    m.click("Neutral")
    yield 0.8
    for _ in range(6):
        m.click("+ beside:str")
        yield 0.4
    m.cmd("dd.form")
    yield 0.6
    m.click("Warrior")
    yield 0.8
    m.click("Begin")
    yield 4.0
    m.call(mn, "close")
    yield 0.8


def pit_fall():
    """A real fall: heal, then stand on the pit plate."""
    yield from heal()
    off = m._log_offset()
    m.stand_at_point(unreal.Vector(PIT[0], PIT[1], PIT[2]), d=0.0)
    yield 3.0
    return m._log_since(off, "DDEVENT")


def dart_volley():
    """A real volley: heal, then stand on the dart plate."""
    yield from heal()
    off = m._log_offset()
    m.stand_at_point(unreal.Vector(DART[0], DART[1], DART[2]), d=0.0)
    yield 3.0
    return m._log_since(off, "DDEVENT")


def main_steps():
    s = m.store()
    for _ in range(40):
        if s is not None and bool(m.ret(m.call(s, "has_game"))):
            break
        yield 0.5
        s = m.store()
    if not (s is not None and bool(m.ret(m.call(s, "has_game")))):
        yield from create_hero()
        s = m.store()

    # Brief item 2: the id comes from the raw store call, and the name is set by the script.
    raw = m.ret(m.call(s, "get_active_character_id"))
    check("A1 hero id valid", m._valid_id(raw), "active character id=%s" % str(raw))
    if m._valid_id(raw):
        m.HERO["id"] = raw
    m.HERO["name"] = "Pip"
    yield 1.0

    # ---- B: control. S moves an unhurt hero (the hero stands against a closed door, so W is not used).
    p0 = pawn_loc()
    m.key("S", 1.0)
    yield 1.3
    check("B1 control: S moves unhurt hero", moved(pawn_loc(), p0) > 1.0,
          "pawn moved %.1f cm" % moved(pawn_loc(), p0))

    # ---- C: stun in town, the Stunned picture, S does nothing while stunned, then moves again.
    off_c = m._log_offset()
    m.cmd("dd.afflict stun 20")
    yield 0.5
    lines = m._log_since(off_c, "DDEVENT afflict")
    check("C1 stun applied", any("result=applied" in x for x in lines), tail(lines))
    yield from m.shot_ui("Stunned")
    p0 = pawn_loc()
    m.key("S", 1.0)
    yield 1.3
    check("C2 stunned: S does nothing", moved(pawn_loc(), p0) < 1.0,
          "pawn moved %.1f cm while stunned" % moved(pawn_loc(), p0))
    ended = yield from wait_log(off_c, "kind=stun ended", 25.0)
    check("C3 stun ends", ended, tail(m._log_since(off_c, "kind=stun")))
    yield 0.5
    p0 = pawn_loc()
    m.key("S", 1.0)
    yield 1.3
    check("C4 after stun: S moves again", moved(pawn_loc(), p0) > 1.0,
          "pawn moved %.1f cm after stun ended" % moved(pawn_loc(), p0))

    # ---- D: healer at full HP takes nothing (the stun is over, so talk works).
    before = m._hero_now()
    off_d = m._log_offset()
    yield from m.talk("healer", "Ask for healing")
    yield 1.0
    after = m._hero_now()
    lines = m._log_since(off_d, "DDEVENT healer")
    check("D1 healer, nothing to heal, no charge",
          any("result=nothing_to_heal" in x for x in lines)
          and before is not None and after is not None and before["gold"] == after["gold"],
          "gold %s->%s | %s" % (before and before.get("gold"), after and after.get("gold"), tail(lines)))

    # ---- E: poison in town, the Poisoned picture, healer cures it for 5 + 3 x level gold.
    off_e = m._log_offset()
    m.cmd("dd.afflict poison")
    yield 0.5
    lines = m._log_since(off_e, "DDEVENT afflict")
    d0 = poison_of(m.store())
    check("E1 poison applied, 3 days", any("result=applied" in x for x in lines) and d0 == 3,
          "PoisonDaysLeft=%s | %s" % (d0, tail(lines)))
    yield from m.shot_ui("Poisoned")
    before = m._hero_now()
    off_e = m._log_offset()
    yield from m.talk("healer", "Ask for healing")
    yield 1.0
    after = m._hero_now()
    lines = m._log_since(off_e, "DDEVENT healer")
    price = 5 + 3 * int(before.get("level", 1))
    d1 = poison_of(m.store())
    check("E2 healer cures poison for gold",
          any("result=healed" in x for x in lines) and (before["gold"] - after["gold"]) == price
          and d1 in (0, None),
          "gold %s->%s (price %s) poison=%s | %s" % (before["gold"], after["gold"], price, d1, tail(lines)))
    check("E3 day unchanged by healer", after["day"] == before["day"],
          "day %s->%s" % (before["day"], after["day"]))

    # ---- K (town part): the message log reads without "Demo:" and "Log:".
    t = yield from texts("K1 page read in town")
    check("K1 no Demo: or Log: in the page read", "Demo:" not in t and "Log:" not in t, t[-200:])

    # ---- F: real pit fall (stun). The pit's resist roll can hold; then rest and try once more.
    ok = yield from m.go_down()
    yield 1.0
    off_f = m._log_offset()
    lines = yield from pit_fall()
    if not any("afflict" in x and "result=applied" in x for x in lines):
        m.say("F0 pit attempt 1", "INFO", "no stun on attempt 1: %s" % tail(lines))
        yield from go_up_rest_down()
        off_f = m._log_offset()
        lines = yield from pit_fall()
    check("F1 real pit fall stuns", any("afflict" in x and "result=applied" in x for x in lines),
          "went down=%s | %s" % (ok, tail(lines)))
    check("F2 pit trap line seen", any("trap" in x for x in lines), tail(lines))
    ended = yield from wait_log(off_f, "kind=stun ended", 8.0)
    check("F3 pit stun ends", ended, tail(m._log_since(off_f, "kind=stun")))
    yield 6.5  # the 6 s stun immunity after the stun ends

    # ---- G: real dart volleys until one poisons. Not poisoned before (healer cured it in E).
    volleys = 0
    poisoned = False
    for attempt in range(1, 4):
        if attempt > 1:
            yield from go_up_rest_down()
        volleys = attempt
        lines = yield from dart_volley()
        if poison_of(m.store()) and poison_of(m.store()) > 0:
            poisoned = True
            break
    check("G1 real dart volley poisons", poisoned,
          "volleys=%d poison=%s | %s" % (volleys, poison_of(m.store()), tail(lines)))

    # ---- H: poison drain in the dungeon, 1 HP per 15 s tick.
    if poisoned:
        off_h = m._log_offset()
        seen = yield from wait_log(off_h, "kind=poison tick", 20.0)
        check("H0 first poison tick seen", seen, tail(m._log_since(off_h, "kind=poison")))
        if seen:
            off_h2 = m._log_offset()
            hp_a = m._hero_now()["hp"]
            yield 62.0
            hp_b = m._hero_now()["hp"]
            # Each tick line says hp=a->b. Count the ticks in the window by their own numbers, not by hp_a.
            pairs = []
            for x in m._log_since(off_h2, "kind=poison tick"):
                mt = re.search(r"hp=(\d+)->(\d+)", x)
                if mt:
                    pairs.append((int(mt.group(1)), int(mt.group(2))))
            n = len(pairs)
            steps_ok = all(a - b == 1 for a, b in pairs)
            last_ok = n > 0 and pairs[-1][1] == hp_b
            check("H1 drain is 1 HP per tick", n >= 3 and steps_ok and last_ok,
                  "hp %s->%s, ticks in 62 s=%d, steps=%s" % (hp_a, hp_b, n, pairs))
    else:
        m.say("H1 poison drain", "NOT RUN", "no poison from the dart volleys, so no drain row")

    # ---- I: fight. Stunned hero: X says "You are stunned and cannot flee!", no free blow, no XP.
    # Set-up (not a game rule): the fight starts at full HP and with no poison, so the poison ticks
    # cannot wear the hero down in the fight. Each night at the inn takes one day off poison.
    pl = poison_of(m.store())
    tries = 0
    while pl is not None and pl > 0 and tries < 4:
        yield from m.go_up()
        yield 1.0
        yield from m.rest_at_inn()
        yield 1.0
        yield from m.go_down()
        yield 1.0
        pl = poison_of(m.store())
        tries += 1
    check("I0 poison cleared before the fight", pl == 0, "PoisonDaysLeft=%s after %d nights" % (pl, tries))
    yield from heal()
    creatures = m.find_all("DDSceneCreature")
    cr = m.nearest(creatures, pawn_loc())
    name = m.HERO["name"]
    m.stand_at(cr, 120.0)
    yield 1.0
    # Any creature that notices the hero counts (the nearest one before the fight may not be the one that does).
    waited = 0.0
    hunters = []
    while waited < 8.0 and not hunters:
        hunters = [c for c in creatures if m.ret(m.call(c, "is_hunting")) is True]
        if not hunters:
            yield 0.5
            waited += 0.5
    check("I1 creature hunting", bool(hunters), "waited %.1f s" % waited)
    if hunters:
        cr = hunters[0]
    # The blow sweeps along the camera's forward direction, so the hero must face the creature before each click
    # (set-up as in t008_sw_flee_2_test.py). A hit is "<name> hits"; a miss is "<name> swings at".
    landed = False
    mine = []
    for _ in range(6):
        if m.ret(m.call(cr, "is_dead")) is True:
            break
        off_s = m._log_offset()
        m.stand_at(cr, 120.0)
        yield 0.3
        m.key("LeftMouseButton", 0.3)
        yield 0.8
        mine = [ln for ln in m._log_since(off_s, "DDEVENT") if (name + " hits") in ln or (name + " swings at") in ln]
        if any((name + " hits") in ln for ln in mine):
            landed = True
            break
    check("I2 hero lands a blow", landed, tail(mine) if mine else "no hero swing logged")
    yield from heal()
    off_b = m._log_offset()
    m.cmd("dd.afflict stun 3")
    yield 0.4
    lines = m._log_since(off_b, "DDEVENT afflict")
    check("I3 stun applied in the fight", any("result=applied" in x for x in lines), tail(lines))
    # Set-up only: monsters keep hitting a stunned hero, so top HP up during the stun to keep the fight on.
    yield from heal()
    t_before = yield from texts("I4 page before X")
    off_x = m._log_offset()
    xp0 = xp_total()
    m.key("X", 0.1)
    yield 0.8
    yield from m.shot_ui("Cannot flee")
    t_after = yield from texts("I5 page after X")
    x_lines = m._log_since(off_x, "DDEVENT")
    check("I6 stunned X: message logged", any("You are stunned and cannot flee!" in x for x in x_lines), tail(x_lines))
    check("I7 stunned X: no flee, no free blow, no XP",
          not m._log_since(off_x, "You flee!") and xp_total() == xp0,
          "xp %s->%s | %s" % (xp0, xp_total(), tail(m._log_since(off_x, "You flee!"))))
    # The page dump in this editor build shows no text blocks (textblocks=0), so the on-screen words are
    # read from the picture PIC-UI-Cannot flee, not from the page. The log line is I6.
    m.say("I8 picture of the cannot-flee text", "INFO",
          "picture saved (PIC-UI-Cannot flee); page dump after X: %s" % t_after[-120:])
    ended = yield from wait_log(off_b, "kind=stun ended", 8.0)
    check("I9 stun ends", ended, tail(m._log_since(off_b, "kind=stun")))
    # No long wait here: the monster keeps hitting after the stun, so the hero is topped up and flees at once.
    yield from heal()
    alive = (m._hero_now().get("hp") or 0) > 0 and not m._log_since(off_b, "DDEVENT death")
    fight_on = not m._log_since(off_b, "The fight is over.")
    check("I9b hero alive and fight on before the flee", alive and fight_on,
          "alive=%s fight_on=%s" % (alive, fight_on))
    off_f = m._log_offset()
    xp1 = xp_total()
    if alive and fight_on:
        m.key("X", 0.1)
        yield 1.5
        summary = m._log_since(off_f, "You flee!")
        mt = re.search(r"You flee! (\d+) free attack", summary[-1]) if summary else None
        check("I10 flee after the stun: summary line", mt is not None, tail(summary))
        hits_on_us = [x for x in m._log_since(off_f, "DDEVENT hit") if (" hits " + name) in x]
        check("I11 one free attack on the flee", len(hits_on_us) == 1, "monster hits on hero=%d" % len(hits_on_us))
        check("I12 fight is over", bool(m._log_since(off_f, "The fight is over.")), "fight over line")
        check("I13 flee XP", xp_total() - xp1 == FLEE_XP, "xp %s->%s (expect +%d)" % (xp1, xp_total(), FLEE_XP))
        yield 3.0
        p0 = pawn_loc()
        m.key("S", 1.0)
        yield 1.3
        check("I14 walk away after flee", moved(pawn_loc(), p0) >= 50.0,
              "pawn moved %.1f cm" % moved(pawn_loc(), p0))
    else:
        for row in ("I10 flee after the stun: summary line", "I11 one free attack on the flee",
                    "I12 fight is over", "I13 flee XP", "I14 walk away after flee"):
            m.say(row, "NOT RUN", "hero dead or fight over before the flee (see I9b)")

    # ---- J: rest at the inn takes one day off poison; a save keeps it; a stun does not survive a reload.
    if not alive:
        for row in ("J1 rest at inn takes one day off poison", "J2 save/load keeps poison",
                    "J3 reload does not keep a stun"):
            m.say(row, "NOT RUN", "hero dead before J (see I9b); the rows need a living hero")
        return
    yield from m.go_up()
    yield 1.0
    d_before = poison_of(m.store())
    if not d_before:
        m.cmd("dd.afflict poison")
        yield 0.5
        d_before = poison_of(m.store())
    day_before = m._hero_now()["day"]
    yield from m.rest_at_inn()
    yield 1.0
    d_after = poison_of(m.store())
    day_after = m._hero_now()["day"]
    check("J1 rest at inn takes one day off poison",
          d_after == max(0, (d_before or 0) - 1) and day_after == day_before + 1,
          "poison %s->%s, day %s->%s" % (d_before, d_after, day_before, day_after))
    yield from m.save_game(1)
    yield from m.load_game(1)
    d_load = poison_of(m.store())
    check("J2 save/load keeps poison", d_load == d_after, "poison after reload=%s (expect %s)" % (d_load, d_after))
    m.cmd("dd.afflict stun 30")
    yield 0.5
    yield from m.save_game(1)
    yield from m.load_game(1)
    p0 = pawn_loc()
    m.key("S", 1.0)
    yield 1.3
    check("J3 reload does not keep a stun", moved(pawn_loc(), p0) > 1.0,
          "pawn moved %.1f cm after reload" % moved(pawn_loc(), p0))


m.run(main_steps, limit=1500.0, level="/Game/Maps/TownLevel",
      results="t008_sw_afflictions_test_results.txt")
