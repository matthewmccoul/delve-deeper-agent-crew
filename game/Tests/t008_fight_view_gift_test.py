"""T008 fight-view-1 (Software Engineer, brief T008-sw-fight-view-1). Test-only: one run.

What it does, each run:
  1. Gifts (in town, group mon_1 = cave crawler group): a warrior gets gold and three con_potion. An item gift
     (con_potion), then a rest of one day at the inn, then a gold gift at or above the group's gift bar
     (TalkGiftBar). Both DDEVENT talk log lines are read back; a gift counts when its line kind is not gift_trifle.
  2. Fights: the mess-hall crawler (fig_enc_mess_1_1), then the nearest ore golem (monster id mon_2) in the
     dungeon. Heal to full before the fight and when HP is under 10. Walk on foot to fight distance (the game
     sets the view when the fight starts; the test does NOT set the view during the fight). A picture of the
     first "hit" on each creature (slomo 0.1 as it lands, then slomo 1). The view pitch is logged before and
     after the fight starts.

Rows: Saved/Screenshots/T008/t008_fight_view_gift_results.txt. Pictures: Saved/Screenshots/T008/.
Not a balance test. No fight rule, timer, roll or damage is changed here.
"""
import os
import sys

import unreal

try:
    import dd_moves as m
    import t008_sw_float_steps as s
except ImportError:  # the editor's Python may not have Tests/ on its path
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m
    import t008_sw_float_steps as s

RESULTS = "t008_fight_view_gift_results.txt"
GROUP = "mon_1"
GOLEM = "mon_2"
ITEM = "con_potion"
C = unreal.DDTalkChoice


def _safe(fn, label):
    """Run a step (plain function or generator); a Python exception is one FAIL row, not a stopped run."""
    try:
        r = fn()
        if hasattr(r, "send"):
            r = yield from r
        return r
    except Exception as e:  # noqa: BLE001 - report the step and keep going
        m.say(label, "FAIL", "exception: %s" % e)
        return None


def _read(r):
    keys = ("possible", "why", "success", "score_before", "score_after", "line_kind", "gold", "xp")
    out = {}
    for k in keys:
        try:
            out[k] = r.get_editor_property(k)
        except Exception:  # noqa: BLE001
            out[k] = None
    return out


def _gift(item, gold):
    """TalkDo with the GiveGift choice: an item (or None) and a gold amount."""
    args = [m.HERO["id"], GROUP, C.GIVE_GIFT, item or unreal.Name("None"), gold]
    return _read(m.ret(m.call(m.store(), "talk_do", *args)) or _Empty())


class _Empty:
    def get_editor_property(self, k):
        return None


def _gifts():
    """Item gift, a day's rest in town, then the gold gift at or above the bar. Both lines are read."""
    st = m.store()
    hero = m.HERO["id"]
    m.call(st, "add_gold", hero, 300)
    m.call(st, "add_item", hero, ITEM, 3)
    yield 0.4
    ok_b, bar = m.call(st, "talk_gift_bar", hero, GROUP)
    bar = m.ret((ok_b, bar))
    if not ok_b or bar is None:
        m.say("gift bar", "FAIL", "talk_gift_bar did not answer: %s" % (bar,))
        return False
    bar = int(bar)
    m.say("gift bar", "INFO", "gift bar for %s at its current stage: %d gold" % (GROUP, bar))

    off1 = m._log_offset()
    d1 = _gift(ITEM, 0)
    yield 0.6
    lines1 = m._log_since(off1, "DDEVENT talk")
    counts1 = d1["line_kind"] is not None and str(d1["line_kind"]) != "gift_trifle"
    m.say("gift 1 item %s" % ITEM, "PASS" if (d1["possible"] and lines1) else "FAIL",
          "possible %s why %s; line kind %s (counts: %s); score %s->%s; log: %s"
          % (d1["possible"], d1["why"], d1["line_kind"], counts1, d1["score_before"], d1["score_after"],
             lines1[-1:] if lines1 else None))

    rested = yield from _safe(m.rest_at_inn, "rest a day in town")
    yield 0.6

    off2 = m._log_offset()
    d2 = _gift(None, bar)
    yield 0.6
    lines2 = m._log_since(off2, "DDEVENT talk")
    counts2 = d2["line_kind"] is not None and str(d2["line_kind"]) != "gift_trifle"
    m.say("gift 2 gold %d after a day's rest" % bar,
          "PASS" if (rested and d2["possible"] and lines2 and counts2) else "FAIL",
          "rested %s; possible %s why %s; line kind %s (counts: %s); score %s->%s; log: %s"
          % (rested, d2["possible"], d2["why"], d2["line_kind"], counts2, d2["score_before"],
             d2["score_after"], lines2[-1:] if lines2 else None))
    return True


def _golem():
    """The nearest living ore golem (monster id mon_2) in the dungeon, or None."""
    hero = m.pawn()
    best, bd = None, None
    for c in m.find_all("DDSceneCreature"):
        if str(m._monster_id(c)) != GOLEM or m.ret(m.call(c, "is_dead")) is True:
            continue
        if hero is None:
            return c
        d = m.dist2(c.get_actor_location(), hero.get_actor_location())
        if bd is None or d < bd:
            best, bd = c, d
    return best


def _fight(target, st, label):
    """Walk to the creature, then swing until it falls or the hero does. The view is not set here."""
    sv = m.store()
    spot = m.ret(m.call(target, "get_spot_id"))
    yield from s.go_to(target, 300.0, label)
    m.call(sv, "heal_character", m.HERO["id"], 200)
    yield 0.5
    first = True
    heals = 0
    for _ in range(40):
        if m.ret(m.call(target, "is_dead")) is True:
            return "fell", heals
        if spot is not None and m.ret(m.call(sv, "is_monster_dead", spot)) is True:
            return "fell", heals
        h = m._hero_now() or {}
        if h.get("hp") is not None and h["hp"] < 10:
            m.call(sv, "heal_character", m.HERO["id"], 200)
            heals += 1
            yield 0.4
        if h.get("hp") is not None and h["hp"] <= 0:
            return "hero fell", heals
        if first:
            first = False
            hunting = m.ret(m.call(target, "is_hunting"))
            pitch = m.controller().get_control_rotation().pitch if m.controller() is not None else None
            m.say("%s view at fight start" % label, "INFO",
                  "hunting %s; view pitch %s (the game's own fight-start view; the test did not set it)"
                  % (hunting, pitch))
            yield from m.shot("fv_%s_fight_start" % label.replace(" ", "_"))
        yield from s.swing_and_watch(target, st)
    return "time ran out", heals


def _main():
    ok = yield from m.start_hero("warrior", "Kel")
    if not ok:
        return
    yield from _safe(_gifts, "gifts")

    down = yield from _safe(m.go_down, "go_down")
    if not down:
        m.say("walk to the dungeon", "FAIL", "could not walk into the dungeon; stopped")
        return
    for eid in ("e02", "e03"):
        opened = yield from s.open_door(eid)
        if not opened:
            m.say("door %s" % eid, "FAIL", "door %s did not open; stopped" % eid)
            return

    crawler = s.mess_crawler()
    if crawler is None:
        m.say("mess crawler", "FAIL", "no creature with spot %s" % s.MESS_CRAWLER)
        return
    st1 = {"seen": set(), "hit": None, "miss": None, "texts": []}
    outcome1, heals1 = yield from _fight(crawler, st1, "mess crawler")
    m.say("fight 1 cave crawler", "PASS" if (outcome1 == "fell" and st1["hit"]) else "FAIL",
          "%s; heals %d; hit float %s (picture on capture); miss %s; floats seen: %s"
          % (outcome1, heals1, st1["hit"], st1["miss"], st1["texts"][-8:]))
    if outcome1 != "fell":
        return

    golem = _golem()
    if golem is None:
        m.say("fight 2 ore golem", "FAIL", "no living creature with monster id %s in the dungeon" % GOLEM)
        return
    st2 = {"seen": set(), "hit": None, "miss": None, "texts": []}
    outcome2, heals2 = yield from _fight(golem, st2, "ore golem")
    m.say("fight 2 ore golem", "PASS" if (outcome2 == "fell" and st2["hit"]) else "FAIL",
          "%s; heals %d; hit float %s (picture on capture); miss %s; floats seen: %s"
          % (outcome2, heals2, st2["hit"], st2["miss"], st2["texts"][-8:]))


STATE = m.run(_main, limit=1800.0, results=RESULTS)
