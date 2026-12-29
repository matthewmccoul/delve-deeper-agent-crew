"""t008_healer_wait_test.py: a lone hero with no gold dies; the body waits at the healer for the fee; a new character
made from the death page pays the fee; the first hero lives (December 25, 2026, sw-fetch-2).

Steps, each checked from the store (not only from the page):
  1. Brann (warrior) is the only living hero and has no gold. Brann goes down and dies in the mine. The body lies there.
  2. Wait on the death page: the body is carried home (Home, in town). Brann stays dead, nobody else is sent.
  3. Continue: the page says the body waits at the healer's for the fee. A picture of the page.
  4. New character on that page (the creation page's Begin). The new hero is active and has gold.
  5. The new hero walks to the healer and asks: "Bring back a body". The fee comes from the new hero's purse
     (Brann has none), Brann is revived (hit points above zero, in town) and the body record is gone.
Rows go to Saved/Screenshots/T008/t008_healer_wait_test_results.txt.

A new character starts with 20 gold (work/T007/design/rules.md line 99; DDRules.h StartGold) and has 10 left after the fee.
Step 4 reads the creation form with dd.form (read-only, DDMenuCreate.cpp) before Begin: the Begin label, "Points left" and
the Strength (STR) line go to the rows. dd.click's first "+" is not known to be Strength's; the readout shows which line moved.
"""
import os
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m

FEE = 10  # FDDRules Tuning ReviveFeeGold default (DDRules.h); the healer's line states it too
START_GOLD = 20  # a new character's gold (rules.md line 99; DDRules.h StartGold)


def form_readout():
    """Reads the open creation form with dd.form (read-only) and returns the "DD form:" lines the log got since the call."""
    off = m._log_offset()
    m.cmd("dd.form")
    waited = 0.0
    lines = []
    while waited < 3.0:
        yield 0.5
        waited += 0.5
        lines = m._log_since(off, "DD form:")
        if any("Begin button reads" in ln for ln in lines):
            break
    return lines


def readout_line(lines, word):
    """Returns the first readout line holding word, or None when the log has none (the caller must FAIL then)."""
    return next((ln for ln in lines if word in ln), None)


def active():
    return str(m.ret(m.call(m.store(), "get_active_character_id")))


def field(obj, name):
    try:
        return obj.get_editor_property(name)
    except Exception as e:  # noqa: BLE001
        return "?%s(%s)" % (name, e)


def all_ids():
    """Ids of every hero the store holds, or None when the store cannot list them."""
    ok, lst = m.call(m.store(), "get_characters")
    if not ok or lst is None:
        return None
    return [str(field(c, "id")) for c in lst]


def other_living(cid):
    """How many heroes other than cid have hit points above zero."""
    ok, lst = m.call(m.store(), "get_characters")
    if not ok or lst is None:
        return None
    n = 0
    for c in lst:
        if str(field(c, "id")) == str(cid):
            continue
        hp = field(c, "hit_points")
        if isinstance(hp, (int, float)) and hp > 0:
            n += 1
    return n


def body_of(cid):
    """The store's body record for cid (state, place, return_day, retriever), or None if there is none."""
    try:
        g = m.ret(m.call(m.store(), "get_current_game"))
        if g is None:
            return {"error": "no current game"}
        for b in g.get_editor_property("bodies"):
            if str(field(b, "character_id")) == str(cid):
                return {
                    "state": str(field(b, "state")),
                    "place": str(field(b, "place")),
                    "return_day": field(b, "return_day"),
                    "retriever": str(field(b, "retriever_id")),
                }
        return None
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)}


def body_row(row, cid, want_state, want_place=None):
    """One row: the body record must show the wanted state (and place) in the store."""
    b = body_of(cid)
    if b is None:
        m.say(row, "FAIL", "no body record for %s in the store" % cid)
        return False
    if "error" in b:
        m.say(row, "FAIL", "could not read bodies: %s" % b["error"])
        return False
    ok = want_state.lower() in b["state"].lower()
    if want_place is not None:
        ok = ok and want_place.lower() in b["place"].lower()
    m.say(row, "PASS" if ok else "FAIL", "state=%s place=%s return_day=%s retriever=%s (wanted %s / %s)" % (
        b["state"], b["place"], b["return_day"], b["retriever"], want_state, want_place or "any"))
    return ok


def gold_of(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    return field(c, "gold") if c is not None else None


def hp_of(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    return field(c, "hit_points") if c is not None else None


def place_of(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    return str(field(c, "place")) if c is not None else None


def level():
    return m.world().get_name()


def menu():
    """The DDMenu object (as t007 tests reach it). A page that is open pauses the world, so timers stop."""
    return next(x for x in unreal.ObjectIterator(unreal.DDMenu) if not x.get_name().startswith("Default__"))


def page_text():
    try:
        mu = menu()
        return "open=%s page=%s" % (mu.is_open(), mu.current_page())
    except Exception as e:  # noqa: BLE001
        return "menu?(%s)" % e


def die():
    """Down into the mine, and dead: the death page opens about 2.6 s later."""
    if "Town" in level():
        yield from m.go_down()
        yield 2.0
    m.call(m.store(), "damage_character", m.HERO["id"], 999)
    yield 5.0
    h = m._hero_now() or {}
    m.say("dead", "PASS" if (h.get("hp") or 0) <= 0 else "FAIL", "hero %s hp=%s level=%s" % (m.HERO["id"], h.get("hp"), level()))


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    brann = str(m.HERO["id"])
    name = m.HERO["name"]

    # 0. Lone hero, no gold.
    others = other_living(brann)
    m.say("0 lone hero", "PASS" if others == 0 else "FAIL", "other living heroes=%s (wanted 0)" % (others,))
    if others != 0:
        return
    gold = int(gold_of(brann) or 0)
    if gold > 0:
        m.call(m.store(), "add_gold", brann, -gold)
        yield 0.5
    gold0 = gold_of(brann)
    m.say("0 no gold", "PASS" if (gold0 or 0) == 0 else "FAIL", "brann gold=%s (wanted 0)" % (gold0,))

    # 1. Brann dies in the mine; the body lies there.
    yield from die()
    if not body_row("1 body after death", brann, "Lying", "Dungeon"):
        return
    yield from m.take_picture("death_page_lone_hero")

    # 2. Wait on the death page: the body is carried home and waits for the fee.
    m.click("Wait")
    yield 4.0
    body_row("2 body home after Wait", brann, "Home", "Town")
    m.say("2 Brann still dead", "PASS" if (hp_of(brann) or 0) <= 0 else "FAIL", "hp=%s (wanted 0 or less)" % (hp_of(brann),))

    # 3. Continue: the page says the body waits at the healer's for the fee.
    m.click("Continue")
    yield 2.0
    yield from m.take_picture("death_page_at_healer")
    body_row("3 body waits at healer", brann, "Home", "Town")
    m.say("3 Brann still dead", "PASS" if (hp_of(brann) or 0) <= 0 else "FAIL", "hp=%s (wanted 0 or less)" % (hp_of(brann),))

    # 4. New character from the page (the creation page's Begin).
    before = all_ids() or []
    m.click("New character")
    yield 3.0
    # The creation page's Begin stays off until a name, an alignment and a class are set (FirstProblem in DDMenuCreate.cpp).
    m.cmd("dd.type Cole")
    yield 0.5
    m.click("Neutral")
    yield 0.5
    m.click("Warrior")
    yield 0.5
    # The page starts every stat at 6; Warrior needs Strength 12 or more. dd.click matches every "+" by its text alone,
    # so the first visible "+" gets the press (not known to be Strength's). Eight presses; the readout below shows where they went.
    for _ in range(8):
        m.click("+")
        yield 0.3
    yield 0.5
    m.say("4 creation page open with Cole", "PASS" if "creat" in page_text().lower() else "FAIL", page_text())
    # Read the form before Begin (dd.form, read-only): the Begin label, "Points left" and the Strength line.
    lines = yield from form_readout()
    begin_line = readout_line(lines, "Begin button reads")
    m.say("4 Begin label", "PASS" if begin_line else "FAIL", begin_line or "no 'DD form:' Begin line in the log")
    points_line = readout_line(lines, "Points left")
    m.say("4 Points left", "PASS" if points_line else "FAIL", points_line or "no 'DD form:' Points line in the log")
    str_line = readout_line(lines, "STR line value")
    try:
        str_value = int(str_line.rsplit(" ", 1)[-1]) if str_line else None
    except ValueError:
        str_value = None
    m.say("4 Strength line (STR)", "PASS" if (str_value or 0) >= 12 else "FAIL",
          "%s (Warrior needs 12; the eight + presses %s)" % (str_line or "no 'DD form:' STR line in the log",
                                                             "reached it" if (str_value or 0) >= 12 else "did not reach it"))
    yield from m.take_picture("creation_page_filled")
    m.click("Begin")
    yield 4.0
    made = [i for i in (all_ids() or []) if i not in before]
    new = made[0] if made else None
    m.say("4 new character from the page", "PASS" if new else "FAIL",
          "new id=%s active=%s (page Begin; before=%d heroes)" % (new, active(), len(before)))
    if new is None:
        # The page did not make one. Make it with the store call the creation page makes, so the healer step still runs.
        ok_c, out = m.call(m.store(), "new_character", "Cole", "m", m._look(), unreal.DDAlign.NEUTRAL, "warrior", m._stats("warrior"))
        new = str(m._unpack(out)) if ok_c else None
        m.say("4 fallback new character", "PASS" if new else "FAIL", "store new_character -> %s (page did not make one)" % (new,))
        if new is None:
            return
        m.call(m.store(), "switch_character", new)
        yield 1.0
        # A page still open pauses the world, and the travel timer never fires in a paused world (DDMenu.cpp). Close it first.
        try:
            if menu().is_open():
                menu().close()
        except Exception as e:  # noqa: BLE001
            m.say("4 close open page", "FAIL", "could not close: %s" % e)
        yield 1.0
        m.say("4 pages closed before placing", "PASS" if "open=False" in page_text() else "FAIL", page_text())
        # The page's Begin places the new hero (ApplyActiveCharacter); a bare store call does not, so place it here.
        ok_p, msg_p = m.apply_active()
        # The new hero starts in town (Place Town): apply_active travels there, which takes a level load. Wait for it.
        waited = 0.0
        while "Town" not in level() and waited < 60.0:
            yield 1.0
            waited += 1.0
        m.say("4 fallback hero placed", "PASS" if (ok_p and "Town" in level()) else "FAIL",
              "apply_active -> %s; level=%s after %.0f s (new hero place=%s)" % (msg_p, level(), waited, place_of(new)))
    m.say("4 new hero is active", "PASS" if active() == new else "FAIL", "active=%s (wanted %s)" % (active(), new))
    gnew = gold_of(new)
    m.say("4 new hero gold", "PASS" if gnew == START_GOLD else "FAIL",
          "gold=%s (a new character starts with %d; rules.md line 99)" % (gnew, START_GOLD))
    yield from m.take_picture("new_hero_in_town")

    # 5. The new hero asks the healer to bring Brann back.
    if "Town" not in level():
        yield from m.go_up()
        yield 2.0
    gnew_before = gold_of(new)
    gbrann_before = gold_of(brann)
    yield from m.talk("healer", "Bring back a body")
    yield 2.5
    gnew_after = gold_of(new)
    gbrann_after = gold_of(brann)
    body = body_of(brann)
    hp = hp_of(brann)
    paid = (gnew_before or 0) - (gnew_after or 0)
    revived = (body is None) and (hp or 0) > 0
    m.say("5 healer revives Brann from the new hero's purse", "PASS" if revived and paid == FEE and (gbrann_after or 0) == 0 else "FAIL",
          "body record=%s hp=%s place=%s new hero gold %s->%s (paid %s, wanted %s); Brann gold %s->%s" % (
              body, hp, place_of(brann), gnew_before, gnew_after, paid, FEE, gbrann_before, gbrann_after))
    m.say("5 new hero has 10 left after the fee", "PASS" if gnew_after == START_GOLD - FEE else "FAIL",
          "gold=%s (wanted %d: %d start, %d fee)" % (gnew_after, START_GOLD - FEE, START_GOLD, FEE))
    m.say("6 first hero lives", "PASS" if (hp or 0) > 0 and "TOWN" in str(place_of(brann)).upper() else "FAIL",
          "brann hp=%s place=%s" % (hp, place_of(brann)))
    yield from m.take_picture("brann_revived")
    m.HERO["id"] = new


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_healer_wait_test_results.txt")
