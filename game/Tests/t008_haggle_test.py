"""t008_haggle_test.py: T008 piece sw-haggle-2. Play the shop haggle once a day:
talk to the shopkeeper ("Buy and sell"), select a Torch, press H (ask), E (confirm),
leave by the Leave button, and rest to the next morning. Loops over days until one win
and one loss are seen, and the next morning's try is allowed.

Price checks (the game's own rule, DDGameStore_Haggle.cpp HagglePriceFor: buy x90/100,
sell x110/100, at least 1; no win = unchanged). The hero starts with 20 gold, so one
torch (buy 2, sell 1) is used for every check:
  - first attempt of the run, before the question (no win yet): buy one torch, sell it;
  - first win: buy the torch again (expect 1, from 2), sell it again (expect 1);
  - first loss: buy the torch again (expect 2, unchanged).
The sell change cannot show at this price (sell value 1 rounds to 1); the buy change does.
Paid price = gold moved, read from the store before and after each move.
One picture: the shop page after the first win (same run, after the post-win moves).

Shopkeeper lines: checks that watcher_lines.json has haggle_won and haggle_lost lines.
What the shopkeeper says is read in the picture, not by Python.

Uses the moves in dd_moves.py for talk, rest, keys, buys, sells and pictures.
Run from the crew folder:
    orchestration/unreal_test.sh t008_haggle_test.py
Rows go to dd_moves_results.txt in the Screenshots/T008 folder.
"""

import json
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

CAP_DAYS = 12                # give up after this many in-game days
SHOP_LINE = "Buy and sell"   # shopkeeper talk line that opens the shop page (npc_dialogue.json)
ITEM_TEXT = "Torch"          # buy-list row to select for the question (words.json: torch_dark)
BUY_ITEM = "torch_dark"      # base 2, stock qty 12: the one item for every price check (sell 1)
WATCH_FILE = "Plugins/DelveDeeperContent/Content/Data/watcher_lines.json"


def _prop(c, *names):
    for n in names:
        try:
            return c.get_editor_property(n)
        except Exception:  # noqa: BLE001
            pass
    return None


def state():
    """Haggle facts for the hero: can_haggle, won flag, day tried, deeds count, gold."""
    s = m.store()
    cid = m.HERO["id"]
    c = m.ret(m.call(s, "get_character", cid))
    if c is None:
        return None
    can = m.ret(m.call(s, "can_haggle", cid))
    deeds = _prop(c, "deeds")
    return {
        "can": can,
        "won": _prop(c, "b_haggle_won", "bHaggleWon"),
        "day": _prop(c, "haggle_day", "HaggleDay"),
        "deeds": len(deeds) if deeds is not None else -1,
        "gold": _prop(c, "gold"),
    }


def _brief(st):
    if st is None:
        return "no state"
    return "can=%s won=%s day=%s deeds=%s gold=%s" % (
        st["can"], st["won"], st["day"], st["deeds"], st["gold"])


def _prompt(tk):
    """The talker's current prompt text (get_prompt_text, as the other tests read it), or None."""
    try:
        return str(tk.get_prompt_text())
    except Exception:  # noqa: BLE001
        return None


def menu_obj():
    """The UDDMenu subsystem object, or None if Python cannot reach it."""
    cls = getattr(unreal, "DDMenu", None)
    if cls is None:
        try:
            cls = unreal.load_class(None, "/Script/DelveDeeperTest.DDMenu")
        except Exception:  # noqa: BLE001
            cls = None
    if cls is None:
        return None
    for o in unreal.ObjectIterator(cls):
        if "Default__" not in o.get_name():
            return o
    return None


def menu_state():
    """{'open': bool, 'page': str} from UDDMenu, or None if unreachable."""
    mo = menu_obj()
    if mo is None:
        return None
    is_open = m.ret(m.call(mo, "is_open"))
    if is_open is None:
        is_open = m.ret(m.call(mo, "IsOpen"))
    page = m.ret(m.call(mo, "current_page"))
    if page is None:
        page = m.ret(m.call(mo, "CurrentPage"))
    return {"open": bool(is_open), "page": str(page) if page is not None else None}


def open_shop():
    """Walk to the shopkeeper, cycle the subject with R until the prompt says
    'Buy and sell' (E on index 0 only says a line), press E, confirm the shop page."""
    cands = m.find_all("DDTalker") + m.find_all("DDTownFigure")
    pick = []
    for t in cands:
        nid = m.ret(m.call(t, "get_npc_id")) or ""
        if "shopkeeper" in str(nid).lower():
            pick.append(t)
    tk = m.nearest(pick, m.pawn().get_actor_location()) if pick else None
    if tk is None:
        m.say("open shop", "FAIL", "no shopkeeper talker found")
        return False
    m.stand_at(tk, 200.0)
    yield 0.4
    prompt = None
    for _ in range(4):
        prompt = _prompt(tk)
        if prompt is None:
            break
        if SHOP_LINE.lower() in str(prompt).lower():
            break
        m.key("R", 0.2)          # next subject
        yield 0.4
    if prompt is None or SHOP_LINE.lower() not in str(prompt).lower():
        m.say("open shop", "FAIL", "prompt does not show '%s' (prompt=%s)" % (SHOP_LINE, prompt))
        return False
    m.key("E", 0.2)
    yield 1.2
    ms = menu_state()
    if ms is None:
        m.say("open shop", "FAIL", "UDDMenu not reachable from Python; shop state unknown")
        return False
    if not ms["open"] or ms["page"] != "shop":
        m.say("open shop", "FAIL", "after E: open=%s page=%s prompt='%s'" % (ms["open"], ms["page"], prompt))
        return False
    m.say("open shop", "PASS", "page=%s prompt='%s'" % (ms["page"], prompt))
    return True


def check_lines():
    """watcher_lines.json must sit in the project Data folder with won and lost shopkeeper lines."""
    path = os.path.join(unreal.Paths.project_dir(), WATCH_FILE)
    if not os.path.isfile(path):
        m.say("shopkeeper lines file", "FAIL",
              "missing %s: won/lost lines fall back to generic words" % WATCH_FILE)
        return False
    try:
        with open(path, encoding="utf-8") as f:
            sk = json.load(f).get("shopkeeper", {})
    except Exception as e:  # noqa: BLE001
        m.say("shopkeeper lines file", "FAIL", "unreadable: %s" % e)
        return False
    won = sk.get("haggle_won") or []
    lost = sk.get("haggle_lost") or []
    ok = len(won) > 0 and len(lost) > 0
    m.say("shopkeeper lines file", "PASS" if ok else "FAIL",
          "haggle_won=%d haggle_lost=%d; first won='%s'" % (len(won), len(lost), str(won[0])[:60] if won else ""))
    return ok


def haggle_price(p, sell):
    """The game's rule (HagglePriceFor): sell x110/100, buy x90/100, at least 1."""
    return max(1, (p * 110) // 100) if sell else max(1, (p * 90) // 100)


def gold_now():
    st = state()
    return None if st is None else st["gold"]


def paid_buy(item):
    """Buy one item through the shop move; return the gold it cost, or None if no gold moved."""
    g0 = gold_now()
    yield from m.buy_item(item)
    g1 = gold_now()
    if g0 is None or g1 is None or g1 >= g0:
        return None
    return g0 - g1


def paid_sell(item):
    """Sell one pack slot holding item through the shop move; return the gold it brought, or None."""
    idx = m.pack_index_of(item)
    if idx is None:
        m.say("sell %s" % item, "FAIL", "no %s in the pack" % item)
        return None
    g0 = gold_now()
    yield from m.sell_item(idx)
    g1 = gold_now()
    if g0 is None or g1 is None or g1 <= g0:
        return None
    return g1 - g0


def price_row(rec, label, pre, post, won, sell):
    """Check one paid price against the game's rule (won) or against the price before (lost)."""
    exp = haggle_price(pre, sell) if (won and pre) else pre
    ok = pre is not None and post is not None and post == exp
    m.say(label, "PASS" if ok else "FAIL",
          "pre=%s post=%s expected=%s (won=%s, %s)" % (pre, post, exp, won, "sell" if sell else "buy"))
    rec["checks"].append(ok)
    return ok


def pre_readings(rec):
    """Before the question (no win yet today): buy one torch, then sell it."""
    rec["buy_pre"] = yield from paid_buy(BUY_ITEM)
    rec["sell_pre"] = yield from paid_sell(BUY_ITEM)
    got = (rec["buy_pre"], rec["sell_pre"])
    rec["pre_done"] = None not in got
    m.say("prices before the question", "PASS" if rec["pre_done"] else "FAIL",
          "%s buy=%s sell=%s" % (BUY_ITEM, got[0], got[1]))


def attempt(day_no, rec, pics):
    """One haggle try today. Returns 'won', 'lost', 'used' (greyed) or None (no result)."""
    before = state()
    ok = yield from open_shop()
    if not ok:
        m.say("haggle day %d" % day_no, "FAIL", "could not open the shop (see open shop row)")
        return None
    yield 1.0
    if not rec["pre_done"] and before is not None and before["can"]:
        yield from pre_readings(rec)
        yield 0.6
    clicked = m.click(ITEM_TEXT)
    yield 0.6
    m.key("H", 0.2)              # ask: opens the question box
    yield 0.8
    m.key("E", 0.2)              # confirm the question
    yield 1.4
    after = state()
    if before is None or after is None:
        m.say("haggle day %d" % day_no, "FAIL", "no hero state")
        return None
    if before["can"] is False:
        m.say("haggle day %d" % day_no, "PASS",
              "greyed: already tried today, no second try (%s)" % _brief(after))
        return "used"
    if not (after["can"] is False and after["won"] is not None):
        m.say("haggle day %d" % day_no, "FAIL",
              "no result (item click=%s): %s -> %s" % (clicked, _brief(before), _brief(after)))
        return None
    outcome = "won" if after["won"] else "lost"
    m.say("haggle day %d" % day_no, "PASS",
          "%s; item click=%s; %s -> %s" % (outcome, clicked, _brief(before), _brief(after)))
    if outcome == "won":
        if rec.get("buy_won") is None and rec["pre_done"]:
            rec["buy_won"] = yield from paid_buy(BUY_ITEM)
            price_row(rec, "buy %s after a win" % BUY_ITEM, rec["buy_pre"], rec["buy_won"], True, False)
            rec["sell_won"] = yield from paid_sell(BUY_ITEM)
            price_row(rec, "sell %s after a win" % BUY_ITEM, rec["sell_pre"], rec["sell_won"], True, True)
        if not pics["won"]:
            pics["won"] = True
            yield from m.take_picture("haggle_won_shop_page")
    elif rec.get("buy_lost") is None and rec["pre_done"]:
        rec["buy_lost"] = yield from paid_buy(BUY_ITEM)
        price_row(rec, "buy %s after a loss" % BUY_ITEM, rec["buy_pre"], rec["buy_lost"], False, False)
    return outcome


def same_day_retry(day_no):
    """With the shop still open after a result: H and E again must add nothing; the button must be grey."""
    before = state()
    m.key("H", 0.2)
    yield 0.8
    m.key("E", 0.2)
    yield 1.2
    after = state()
    same = before is not None and after is not None and before == after
    m.say("same-day retry day %d" % day_no, "PASS" if same else "FAIL",
          "no second try: %s -> %s" % (_brief(before), _brief(after)))
    grey = after is not None and after["can"] is False
    m.say("haggle button grey day %d" % day_no, "PASS" if grey else "FAIL",
          "can_haggle=%s (the picture shows the button and its reason)" % (after["can"] if after else None))
    return same and grey


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    lines_ok = check_lines()
    rec = {"pre_done": False, "checks": [], "buy_pre": None, "sell_pre": None}
    pics = {"won": False}
    seen = {"won": False, "lost": False}
    retried_same_day = False
    last_outcome_day = None
    morning_ok = False
    i = 0

    for i in range(CAP_DAYS):
        if i > 0:
            yield from m.rest_at_inn()      # one day passes; the haggle is open again
            yield 1.0
        out = yield from attempt(i, rec, pics)
        if out in ("won", "lost"):
            if last_outcome_day == i - 1 and not morning_ok:
                morning_ok = True
                m.say("next morning try", "PASS", "tried again the morning after day %d" % (i - 1))
            last_outcome_day = i
            seen[out] = True
            if not retried_same_day:
                retried_same_day = True
                yield from same_day_retry(i)
        yield 0.6
        ms = menu_state()
        if ms is not None and ms["open"]:   # Escape ends the play session in the editor: leave by the Leave button
            m.click("Leave")                # ui.shop.leave = "Leave"
        yield 1.0
        if seen["won"] and seen["lost"] and morning_ok:
            break

    if not pics["won"]:
        yield from m.take_picture("haggle_no_win_seen")
    both = seen["won"] and seen["lost"]
    prices_ok = len(rec["checks"]) == 3 and all(rec["checks"])
    m.say("price checks", "PASS" if prices_ok else "FAIL",
          "rows checked=%d all=%s" % (len(rec["checks"]), all(rec["checks"]) if rec["checks"] else False))
    m.say("summary", "PASS" if (both and prices_ok) else "FAIL",
          "won=%s lost=%s morning retry=%s lines file=%s days used=%d"
          % (seen["won"], seen["lost"], morning_ok, lines_ok, i + 1))


m.run(main_steps, limit=1200.0, level="/Game/Maps/TownLevel")
