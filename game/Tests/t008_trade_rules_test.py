"""t008_trade_rules_test.py: design/negotiate-rules.md section 6, criteria 1, 4, 5 and 6 (store calls only, no walking).

Criterion 1 (1,000 peace tries, CHA 16 against CHA 8): NOT RUN here (needs two heroes and 1,000 tries).
Criterion 4: the game has no forced-roll hook, so the natural rolls are read. Each failure is checked against
the margin rule (margin = roll - chance; bad when margin > 25): the line kind must be _no or _no_bad, the score
must move by the mild or doubled amount, and the option must close.
Criteria 5 and 6: trades with the bandits at threatening (standing set with the debug hook).
Rows: Saved/Screenshots/T008/t008_trade_rules_test_results.txt
"""
import os
import sys
import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

C = unreal.DDTalkChoice
NONE = unreal.Name("None")
GROUP = "bandit"
THREATENING = 30
NEUTRAL = 50
FRIENDLY = 70
# talk_rules.json choices: peace from threatening, dungeon from neutral, loot from friendly (set before each try).
STANDING = {"peace": THREATENING, "dungeon": NEUTRAL, "loot": FRIENDLY}
BAD_MARGIN = 25
BAD_MULT = 2
TRIES = 40
# Mild score change per failed try (negotiate-rules section 3; loot is the harsher one).
MILD = {"peace": -5, "dungeon": -5, "loot": -10}
RES_KEYS = ("possible", "why", "rolled", "roll", "chance", "success", "score_before", "score_after",
            "xp", "line_kind", "item_id", "gold", "gold_paid", "given_item_id", "bad_fail")


def field(r, k):
    try:
        return r.get_editor_property(k)
    except Exception:
        try:
            return r.get_editor_property("b_" + k)
        except Exception:
            return None


def result(r):
    return {k: field(r, k) for k in RES_KEYS}


def check(name, ok, detail):
    m.say(name, "PASS" if ok else "FAIL", str(detail)[:300])


def info(name, detail):
    m.say(name, "INFO", str(detail)[:300])


def not_run(name, why):
    m.say(name, "NOT RUN", why)


def store():
    return m.store()


def hero():
    return m.HERO["id"]


def score(g):
    return m.ret(m.call(store(), "talk_score", hero(), g))


def set_score(v):
    # Debug hook: sets the crew's shared standing (watcher id "bandit").
    m.call(store(), "debug_set_watcher_score", hero(), "bandit", v)


def gold():
    c = m.ret(m.call(store(), "get_character", hero()))
    return int(c.get_editor_property("gold"))


def pack():
    c = m.ret(m.call(store(), "get_character", hero()))
    out = {}
    for p in c.get_editor_property("pack"):
        out[str(p.get_editor_property("id"))] = int(p.get_editor_property("count"))
    return out


def count(pk, item):
    return pk.get(item, 0)


def talk_can(group, choice):
    return result(m.ret(m.call(store(), "talk_can", hero(), group, choice)))


def talk_do(group, choice):
    return result(m.ret(m.call(store(), "talk_do", hero(), group, choice, NONE, 0)))


def trade(group, pack_item):
    return result(m.ret(m.call(store(), "talk_trade", hero(), group, pack_item)))


def offer(group):
    """talk_offer gives (item, price), or None when there is no offer. The yes/no bool may be
    returned too (UFUNCTION bool with out parameters), so take the bool when present and the
    two values after it. Returns (item_id, price) or (None, None)."""
    ok, v = m.call(store(), "talk_offer", hero(), group)
    if not ok or not isinstance(v, (tuple, list)):
        info("offer raw", "ok=%s v=%r" % (ok, v))
        return None, None
    flags = [x for x in v if isinstance(x, bool)]
    vals = [x for x in v if not isinstance(x, bool)]
    info("offer raw", "flags=%r vals=%r" % (flags, vals))
    if flags and not flags[0]:
        return None, None
    if len(vals) < 2:
        return None, None
    item = str(vals[0])
    if item in ("", "None", "NONE"):
        return None, None
    return item, int(vals[1])


def criterion4(name, choice, group=GROUP):
    """Natural rolls; a failure is checked against the margin rule and closes the option."""
    seen = {"mild": 0, "bad": 0}
    for n in range(TRIES):
        set_score(STANDING[name])
        r = talk_can(group, choice)
        if not r["possible"]:
            info("c4 %s try %d" % (name, n), "not possible: %s" % r["why"])
            return
        r = talk_do(group, choice)
        if not r["rolled"]:
            info("c4 %s try %d" % (name, n), "no roll: %s" % r["why"])
            continue
        if r["success"]:
            info("c4 %s try %d" % (name, n), "success, roll %s chance %s" % (r["roll"], r["chance"]))
            if name == "loot":
                return
            continue
        margin = int(r["roll"]) - int(r["chance"])
        bad = margin > BAD_MARGIN
        kind = "bad" if bad else "mild"
        seen[kind] += 1
        expect_kind = "%s_no%s" % (name, "_bad" if bad else "")
        expect_delta = MILD[name] * (BAD_MULT if bad else 1)
        delta = int(r["score_after"]) - int(r["score_before"])
        closed = talk_can(group, choice)
        ok = str(r["line_kind"]) == expect_kind and delta == expect_delta and not closed["possible"]
        check("c4 %s %s margin %d" % (name, kind, margin), ok,
              "line %s (want %s), score %s->%s (want %+d), closed=%s"
              % (r["line_kind"], expect_kind, r["score_before"], r["score_after"], expect_delta, not closed["possible"]))
        if seen["mild"] and seen["bad"]:
            break
    info("c4 %s seen" % name, "mild %d, bad %d (natural rolls; no forced roll)" % (seen["mild"], seen["bad"]))
    if not seen["bad"]:
        not_run("c4 %s bad failure" % name, "no margin > 25 failure in %d tries" % TRIES)


def criterion5():
    """W >= P: the pack item leaves, the group's item enters, gold and score unchanged."""
    for item in ("shd_dwarf", "hlm_dwarf", "arm_mail", "wpn_sword"):
        m.call(store(), "add_item", hero(), item, 1)
    done = False
    for item in ("shd_dwarf", "hlm_dwarf", "arm_mail", "wpn_sword"):
        set_score(THREATENING)
        offer_id, price = offer(GROUP)
        if offer_id is None:
            info("c5 offer", "talk_offer gave no item; cannot check")
            break
        g0, s0, p0 = gold(), score(GROUP), pack()
        r = trade(GROUP, item)
        if not r["possible"]:
            info("c5 %s" % item, "refused: %s (price %s)" % (r["why"], price))
            continue
        paid = int(r["gold_paid"] or 0)
        g1, s1, p1 = gold(), score(GROUP), pack()
        if paid > 0:
            info("c5 %s" % item, "W < P here: owed %d (price %d); gold %d->%d" % (paid, price, g0, g1))
            check("c6 %s gold taken = gold_paid" % item, g0 - g1 == paid and g1 >= 0,
                  "gold %d->%d, gold_paid %d" % (g0, g1, paid))
            continue
        ok = (g1 == g0 and s1 == s0 and count(p0, item) - 1 == count(p1, item)
              and count(p1, offer_id) == count(p0, offer_id) + 1 and str(r["item_id"]) == offer_id)
        check("c5 %s W>=P trade (price %d)" % (item, price), ok,
              "gold %d->%d, score %s->%s, %s -1, %s +1 (item_id %s)"
              % (g0, g1, s0, s1, item, offer_id, r["item_id"]))
        done = True
        break
    if not done:
        not_run("c5 W>=P trade", "no candidate item was worth the group's price, so W>=P was not reached")


def criterion6():
    """W < P: exactly P - W gold is taken; with less gold the trade is refused and nothing changes."""
    m.call(store(), "add_gold", hero(), -gold())
    m.call(store(), "add_item", hero(), "con_potion", 1)
    set_score(THREATENING)
    offer_id, price = offer(GROUP)
    if offer_id is None:
        not_run("c6 short", "talk_offer gave no item")
        return
    if price <= 1:
        not_run("c6 short", "group price is %d; a potion is worth 1, so nothing is owed" % price)
        return
    # Short: the hero has no gold for the rest of P - W.
    g0, s0, p0 = gold(), score(GROUP), pack()
    r = trade(GROUP, "con_potion")
    g1, s1, p1 = gold(), score(GROUP), pack()
    short = str(r["why"]) == "trade_short" or str(r["line_kind"]) == "trade_short"
    check("c6 short refused", (not r["possible"]) and short and g1 == g0 and s1 == s0 and p1 == p0,
          "possible %s, why %s, line %s, gold %d->%d (owed %d)" % (r["possible"], r["why"], r["line_kind"], g0, g1, price - 1))
    # Exactly enough: gold set to P - W (W is 1 for a potion at threatening, whatever the taste).
    owed = price - 1
    m.call(store(), "add_gold", hero(), owed)
    set_score(THREATENING)
    offer2_id, price2 = offer(GROUP)
    if (offer2_id, price2) != (offer_id, price):
        info("c6 offer", "offer changed from %s/%d to %s/%s; rechecking with the new price" % (offer_id, price, offer2_id, price2))
        if price2 is None or price2 <= 1:
            not_run("c6 exact", "new price leaves nothing owed")
            return
        owed = price2 - 1
        m.call(store(), "add_gold", hero(), owed - gold())
    g0, p0 = gold(), pack()
    r = trade(GROUP, "con_potion")
    g1, p1 = gold(), pack()
    ok = (bool(r["possible"]) and int(r["gold_paid"] or 0) == owed and g0 - g1 == owed
          and count(p0, "con_potion") - 1 == count(p1, "con_potion")
          and count(p1, offer2_id) == count(p0, offer2_id) + 1)
    check("c6 exact P-W taken", ok,
          "owed %d, gold_paid %s, gold %d->%d, potion %d->%d, %s %d->%d"
          % (owed, r["gold_paid"], g0, g1, count(p0, "con_potion"), count(p1, "con_potion"),
             offer2_id, count(p0, offer2_id), count(p1, offer2_id)))


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 0.5
    m.call(store(), "add_gold", hero(), 500)
    criterion4("peace", C.ASK_FOR_PEACE)
    yield 0.1
    criterion4("dungeon", C.ASK_DUNGEON)
    yield 0.1
    criterion4("loot", C.ASK_FOR_LOOT)
    yield 0.1
    criterion5()
    yield 0.1
    criterion6()
    not_run("c1 CHA 16 vs CHA 8", "1,000 peace tries need two heroes; not run in this short script")


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel")
