"""t008_god_gift_test.py: a god's gift (DDWatchers.cpp PlaceGift, DDGameStore_Play.cpp ResolveMonsterKill).

Town first: Hobb, a coin and a rest each night until Brannoc (god_good) is friendly and a give_item night
places one gift (one item, one creature kind, carried by that god's watcher state). Checks: the pack does not
change when the gift is placed, the log line says so, a further give_item night leaves the one gift in place,
and save then load keep it. Then the dungeon: the hero is healed, and one creature of the gift's kind is killed
through the store (UDDGameStore.ResolveMonsterKill, the same call DDSceneCreature makes). The item must lie on
the ground at that creature's spot, the pack must not change, the "found" log line must appear and the gift
must be spent.
Rows: dd_moves results for this script, in Screenshots/T008/t008_god_gift_test_results.txt.
"""
import os
import sys
import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

GOD = "god_good"
EMPTY = ("", "None")
NIGHTS_MAX = 20


def gift_now():
    """The god's watcher state on the hero: score, action, and the gift (item and creature kind)."""
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return None
    for w in c.get_editor_property("watchers"):
        if str(w.get_editor_property("watcher_id")) == GOD:
            return {
                "score": int(w.get_editor_property("score")),
                "action": str(w.get_editor_property("action_id")),
                "item": str(w.get_editor_property("gift_item")),
                "monster": str(w.get_editor_property("gift_monster")),
            }
    return None


def has_gift(g):
    return g is not None and g["item"] not in EMPTY


def game_lines(off, needle):
    """Log lines the game wrote (not this script's own result rows, which echo the same words as LogPython)."""
    return [l for l in m._log_since(off, needle) if "LogPython" not in l]


def gift_text(g):
    if g is None:
        return "no record"
    return "score %s action %s gift %s on %s" % (g["score"], g["action"], g["item"], g["monster"])


def night():
    """Talk to Hobb, give a coin, rest. Returns (pack before the rest, pack after, log offset before the rest)."""
    yield from m.talk("hobb", "Talk to Hobb")
    yield from m.talk("hobb", "Give him a coin")
    p0 = (m._hero_now() or {}).get("pack")
    off = m._log_offset()
    yield from m.rest_at_inn()
    yield 1.0
    p1 = (m._hero_now() or {}).get("pack")
    return p0, p1, off


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 0.5
    s = m.store()

    # 1. Nights in town until a gift is out.
    placed = None
    for n in range(1, NIGHTS_MAX + 1):
        before = gift_now()
        p0, p1, off = yield from night()
        yield 0.6
        now = gift_now()
        m.say("night %d" % n, "INFO", "%s | pack %s->%s" % (gift_text(now), p0, p1))
        if not has_gift(before) and has_gift(now):
            placed = (n, now, p0, p1, off)
            break
    if placed is None:
        m.say("gift placed", "FAIL", "no gift out after %d nights; last %s" % (NIGHTS_MAX, gift_text(gift_now())))
        return
    n, gift, p0, p1, off = placed
    lines = game_lines(off, "god gift placed")
    m.say("gift placed on night %d" % n, "PASS" if has_gift(gift) else "FAIL", gift_text(gift))
    m.say("pack unchanged at placement", "PASS" if p0 == p1 else "FAIL", "pack %s->%s" % (p0, p1))
    m.say("placement logged", "PASS" if lines else "FAIL", lines[-1:] if lines else "no 'god gift placed' line")
    m.say("gift is a usable kind", "PASS" if gift["monster"] not in ("bandit", "bandit_boss") else "FAIL",
          "%s / %s" % (gift["item"], gift["monster"]))

    # 2. Two more nights with the gift out: no second gift, the same one stays.
    for k in range(2):
        before = gift_now()
        off2 = m._log_offset()
        yield from night()
        yield 0.6
        now = gift_now()
        again = game_lines(off2, "god gift placed")
        same = now["item"] == before["item"] and now["monster"] == before["monster"]
        m.say("gift held, extra night %d" % (k + 1), "PASS" if same and not again else "FAIL",
              "%s; new placement lines %s" % (gift_text(now), again[-1:] if again else "none"))

    # 3. Save and load keep the gift.
    held = gift_now()
    yield from m.save_game(1)
    yield from m.load_game(1)
    yield 1.5
    back = gift_now()
    same = back is not None and held is not None and back["item"] == held["item"] and back["monster"] == held["monster"]
    m.say("save and load keep the gift", "PASS" if same else "FAIL",
          "saved %s | loaded %s" % (gift_text(held), gift_text(back)))
    if not same or not has_gift(back):
        return
    gift = back

    # 4. Dungeon: heal, walk down, kill one creature of the gift's kind through the store.
    m.call(s, "heal_character", m.HERO["id"], 999)
    yield 0.4
    ok = yield from m.go_down()
    yield 1.5
    kids = m.find_all("DDSceneCreature")
    kinds = sorted(set(str(m._monster_id(c)) for c in kids))
    match = [c for c in kids if str(m._monster_id(c)) == gift["monster"]]
    m.say("creature of the gift kind in the dungeon", "PASS" if match else "FAIL",
          "%d creatures; gift kind %s; kinds here %s" % (len(kids), gift["monster"], kinds))
    if not match:
        return
    c = match[0]
    spot = m.ret(m.call(c, "get_spot_id"))
    loc = c.get_actor_location()
    mid = m._monster_id(c)
    pk0 = (m._hero_now() or {}).get("pack")
    off3 = m._log_offset()
    okk, msg = m.call(s, "resolve_monster_kill", m.HERO["id"], spot, mid, loc)
    yield 1.0
    pk1 = (m._hero_now() or {}).get("pack")
    m.say("kill through the store", "PASS" if okk else "FAIL",
          "ResolveMonsterKill %s at %s (%s)" % (mid, spot, msg))

    # The gift is a ground pile at the creature's spot: one item, count 1, from this gift.
    piles = []
    for gi in m.ret(m.call(s, "ground_at", spot)) or []:
        try:
            it = gi.get_editor_property("item")
            if str(it.get_editor_property("id")) == gift["item"] and int(it.get_editor_property("count")) == 1:
                piles.append(str(gi.get_editor_property("spot_id")))
        except Exception:  # noqa: BLE001
            pass
    m.say("gift item on the ground", "PASS" if piles else "FAIL",
          "%s x1 at %s; piles found %d" % (gift["item"], spot, len(piles)))
    found = game_lines(off3, "god gift")
    m.say("found logged", "PASS" if found else "FAIL", found[-1:] if found else "no 'god gift found' line")
    m.say("pack unchanged by the drop", "PASS" if pk0 == pk1 else "FAIL", "pack %s->%s" % (pk0, pk1))
    after = gift_now()
    m.say("gift spent", "PASS" if after is not None and not has_gift(after) else "FAIL", gift_text(after))


m.run(main_steps, limit=1800.0, level="/Game/Maps/TownLevel", results="t008_god_gift_test_results.txt")
