"""t008_fetch_test.py: a hero dies in the mine, the player picks Switch, and a second hero fetches the body (December 25, 2026).

Steps, each checked from the store's bodies (not only from the page):
  1. Brann (warrior) has gold for the fee, goes down and dies in the mine. The body lies there.
  2. Switch on the death page, then a click on Cole: the body is Retrieving, with Cole as retriever.
  3. Cole walks down to the mine. The body is on the floor. A picture of it with its prompt.
  4. Cole stands in front of the body and presses E: the body is carried home (Home, in town).
  5. Cole walks up to town and talks to the healer: "Bring back a body". The fee is paid from Brann's purse
     and Brann is revived (hit points above zero, in town).
Rows go to Saved/Screenshots/T008/t008_fetch_test_results.txt.
"""
import os
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m

FEE = 10  # FDDRules Tuning ReviveFeeGold default (DDRules.h); the healer's line states it too


def active():
    return str(m.ret(m.call(m.store(), "get_active_character_id")))


def new_hero(name):
    ok, out = m.call(m.store(), "new_character", name, "m", m._look(), unreal.DDAlign.NEUTRAL, "warrior", m._stats("warrior"))
    return str(m._unpack(out)) if ok else None


def level():
    return m.world().get_name()


def field(obj, name):
    try:
        return obj.get_editor_property(name)
    except Exception as e:  # noqa: BLE001
        return "?%s(%s)" % (name, e)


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


def body_row(row, cid, want_state, want_place=None, want_retriever=None):
    """One row: the body record must show the wanted state (and place, retriever) in the store."""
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
    if want_retriever is not None:
        ok = ok and str(want_retriever) == b["retriever"]
    m.say(row, "PASS" if ok else "FAIL", "state=%s place=%s return_day=%s retriever=%s (wanted %s / %s / %s)" % (
        b["state"], b["place"], b["return_day"], b["retriever"], want_state, want_place or "any", want_retriever or "any"))
    return ok


def body_actor(name):
    """The body actor on the floor whose prompt names this hero ("E  Carry <name> home"), nearest to the pawn."""
    found = []
    for a in m.find_all("DDBodyInteractable"):
        ok, v = m.call(a, "GetPromptText")
        if ok and name.lower() in str(v).lower():
            found.append(a)
    p = m.pawn()
    if not found or p is None:
        return None
    return m.nearest(found, p.get_actor_location())


def gold_of(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    return field(c, "gold") if c is not None else None


def hp_of(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    return field(c, "hit_points") if c is not None else None


def place_of(cid):
    c = m.ret(m.call(m.store(), "get_character", cid))
    return str(field(c, "place")) if c is not None else None


def die():
    """Down into the mine, and dead: the page opens about 2.6 s later."""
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
    cole = new_hero("Cole")
    m.call(m.store(), "switch_character", brann)
    yield 0.5
    m.say("two heroes", "PASS" if cole and active() == brann else "FAIL", "brann=%s cole=%s active=%s" % (brann, cole, active()))

    # The fee comes from the dead hero's own purse first: make sure Brann can pay it.
    gold = int(gold_of(brann) or 0)
    if gold < 3 * FEE:
        m.call(m.store(), "add_gold", brann, 3 * FEE - gold)
        yield 0.5
    gold0 = gold_of(brann)
    m.say("gold for the fee", "PASS" if (gold0 or 0) >= FEE else "FAIL", "brann gold=%s fee=%s" % (gold0, FEE))

    # 1. Brann dies in the mine; the body lies there.
    yield from die()
    if not body_row("1 body after death", brann, "Lying", "Dungeon"):
        return

    # 2. Switch, then Cole.
    m.click("Switch")
    yield 1.5
    m.click("Cole")
    yield 5.0
    m.HERO["id"] = cole
    m.say("2 Cole active", "PASS" if active() == cole else "FAIL", "active=%s (wanted %s)" % (active(), cole))
    body_row("2 body after Switch", brann, "Retrieving", "Dungeon", cole)

    # 3. Cole walks down to the mine; the body should be on the floor.
    yield from m.go_down()
    yield 2.0
    body_row("3 body while Cole is in the mine", brann, "Retrieving", "Dungeon", cole)
    body = body_actor(name)
    m.say("3 body on the floor", "PASS" if body is not None else "FAIL",
          "body actor found=%s (prompt names %s)" % (body is not None, name))
    if body is None:
        return

    yield from m.stand_in_front(body, 150)
    ok_p, pr = m.call(body, "GetPromptText")
    m.say("3 body prompt", "PASS" if ok_p and "Carry" in str(pr) else "FAIL", "GetPromptText=%r" % (str(pr),))
    yield from m.take_picture("body_on_floor")

    # 4. E: the body is carried home.
    m.key("E", 0.2)
    yield 2.5
    body_row("4 body after E", brann, "Home", "Town")
    m.say("4 body off the floor", "PASS" if body_actor(name) is None else "FAIL",
          "body actor still on the floor=%s" % (body_actor(name) is not None))
    b = body_of(brann) or {}
    m.say("4 retriever cleared", "PASS" if b.get("retriever") in ("", "None", "NAME_None") else "FAIL",
          "retriever=%s" % b.get("retriever"))

    # 5. Cole walks up to town and asks the healer to bring Brann back.
    yield from m.go_up()
    yield 2.0
    gold_before = gold_of(brann)
    yield from m.talk("healer", "Bring back a body")
    yield 2.5
    m.HERO["id"] = brann
    body = body_of(brann)
    gold_after = gold_of(brann)
    hp = hp_of(brann)
    paid = (gold_before or 0) - (gold_after or 0)
    revived = (body is None) and (hp or 0) > 0
    m.say("5 healer revives Brann", "PASS" if revived and paid == FEE else "FAIL",
          "body record=%s hp=%s place=%s gold %s->%s (paid %s, wanted %s)" % (
              body, hp, place_of(brann), gold_before, gold_after, paid, FEE))
    m.HERO["id"] = cole


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_fetch_test_results.txt")
