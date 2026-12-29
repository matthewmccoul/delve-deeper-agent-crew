"""t008_seer_test.py: T008 piece seer (more kinds). Pay the seer for a reading ("Pay for a reading", npc_dialogue.json).

Cases on one hero (warrior "Ada", in town):
 1. Too little gold: gold is set to 3, under the price. The reading takes nothing: gold stays 3, no hint is
    kept, no deed is recorded and no DDEVENT seer_read line is written.
 2. Kinds loop: one paid reading per in-game day (rest at the inn between days), up to MAX_DAYS, gold set to 33
    before each. A good vision keeps one hint; kind, blur, day, thing and position are read from the editor log
    line "DDEVENT seer_read <id> ok kind=.. blur=.. day=.. thing=.. at=X,Y". Each kind is checked once, the first
    time it comes up: monster, chest, god_standing, faction_standing (and body only if a dead hero's body lies in
    the world). A failed vision costs half the price, keeps no hint and uses the day; it is checked when it comes
    up, and its half price is checked against the good price once a good reading has shown it.
 3. Same-day refusal: right after the first reading that uses a day (no rest), a second paid reading is tried with
    gold 33. It must be refused: gold, hints and the seer deed unchanged, and no new DDEVENT seer_read line.
One picture: the first good reading on screen.

Outcomes are judged from store state (gold, seer hints, the seer_read deed's Count and LastDay) and the editor log.
They are NOT judged from the talker's LastSaid: DDSeer::Read() returns the line and DDTalker posts it (DDTalker.cpp
line 324) without setting LastSaid or SaidCount. "Reached" (the paid subject was said) IS read from LastSaid and
SaidCount, because the paid line is set by the talker's own action.

Each kept hint is compared with where its thing really is: the logged point (at=) against the true position; the
direction with the blur from the log; the distance word against a Python mirror of DDSeer::WalkSteps.
Truth sources: a placed creature (DDSceneCreature, by spot id) or chest (DDChest, by chest id) actor when one is
loaded in this level, else the layout position (dungeon_layout.json); a body from the store (the body actor has
no CharacterId getter, so the store position is the only source).
Distance is NOT RUN when a floor node has more than one layout position, because the C++ then depends on
traversal order. The origin is town_entrance when it has a position, else from_town (DDSeer::Entrance); a
conflicting origin is NOT RUN.

The price is set in C++ (DDSeer::PriceFor) and is not a UFUNCTION: the good price is the gold taken on the first good
reading; the failed-vision check compares with half of it (rounded down, as the C++ integer division does).

Walls are temporary and are not a rule here (see the crew's rule on 1/8th walls): nothing in this test looks over
them.

Uses the moves in dd_moves.py for start, rest, pictures and rows. Run from the crew folder:
    orchestration/unreal_test.sh t008_seer_test.py
Rows go to t008_seer_test_results.txt in the Screenshots/T008 folder.
"""

import json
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

SEER_NAME = "seer"                                      # talker id or name contains this
PAID_SAID = "The cards want gold before they speak."    # the line the paid subject says (npc_dialogue.json)
PAY_PROMPT = "Pay for a reading"                        # the subject the prompt must show before E
DEED_ID = "seer_read"                                   # the deed id MarkSeerRead writes
TOO_LITTLE = 3                                          # gold under the reading price
ENOUGH = 33                                             # gold for a paid reading
MAX_DAYS = 16                                           # days tried in the kinds loop
SEED_BASE = 7004                                        # store seed for day 0 of the kinds loop (start_hero's seed)
SEED_STEP = 1000                                        # seeds 1000 apart between readings (brief T008-sw-seer-north)
SAME_STATE_SLOT = 47                                    # save slot for the same-state seed check (brief T008-sw-seer-seed-2)
SAME_STATE_SEEDS = (9001, 9002, 9003, 9001)             # the last repeats the first: same seed, same state, same reading
NEW_KINDS = ["monster", "chest", "body", "god_standing", "faction_standing"]   # the four kinds of this piece + body
MAIN_KINDS = ["monster", "chest", "god_standing", "faction_standing"]
STANDING = ("god_standing", "faction_standing")
HINT_CAP = 3                                            # DDGameStore_Play.cpp AddSeerHint keeps the last 3 hints
DATA_DIR = os.path.join(unreal.Paths.project_dir(), "Plugins", "DelveDeeperContent", "Content", "Data")
START_ID = "town_entrance"                              # the code's walk start when it has a position
ORIGIN_ID = "from_town"                                 # the code's Entrance() when town_entrance has no position
DIRS = ["north", "north_east", "east", "south_east", "south", "south_west", "west", "north_west"]
BANDS = ["hostile", "threatening", "neutral", "friendly", "allied"]
GODS = ["god_good", "god_neutral", "god_evil"]
TOL_ACTOR = 150.0                                       # cm, actor pivot against the logged or stored point
TOL_LAYOUT = 2.0                                        # cm, layout point against the logged point (log prints %.0f)
LOG_WAIT = 1.0                                          # s, time for the editor log to be written
LOG_RE = re.compile(r"DDEVENT seer_read (\S+) (ok|fail)\b(.*)")

ROW_STATUSES = []                                       # every row's status, for the summary


def row(label, status, detail):
    ROW_STATUSES.append(status)
    m.say(label, status, detail)
    return status == "PASS"


# ---------- reading the game ----------

def _field(o, *names):
    """A field of a struct or object, by snake or camel name; None when it cannot be read."""
    for n in names:
        try:
            v = getattr(o, n)
        except Exception:  # noqa: BLE001
            v = None
        if v is None:
            try:
                v = o.get_editor_property(n)
            except Exception:  # noqa: BLE001
                v = None
        if v is not None:
            return v
    return None


def _json(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def _walk(node, fn):
    if isinstance(node, dict):
        fn(node)
        for v in node.values():
            _walk(v, fn)
    elif isinstance(node, list):
        for v in node:
            _walk(v, fn)


def _pos3(v):
    return isinstance(v, list) and len(v) >= 3 and all(isinstance(x, (int, float)) for x in v[:3])


def _invert(d):
    return {v: k for k, v in d.items()}


def _authored(lines, kind):
    """The authored line list (or stage dict) for a kind: under hints, else at the top level."""
    return (lines.get("hints") or {}).get(kind) or lines.get(kind) or {}


def char():
    return m.ret(m.call(m.store(), "get_character", m.HERO["id"]))


def seer_deed(c):
    """(count, last_day) of the seer_read deed; (0, -1) when there is none; None when the deeds cannot be read.
    The hero keeps ONE entry per deed id: a repeat raises Count and LastDay, not the length of the list."""
    deeds = _field(c, "deeds", "Deeds")
    if deeds is None:
        return None
    for d in deeds:
        if str(_field(d, "id", "Id")) == DEED_ID:
            cnt = _field(d, "count", "Count")
            ld = _field(d, "last_day", "LastDay")
            return (int(cnt) if cnt is not None else 0, int(ld) if ld is not None else -1)
    return (0, -1)


def state():
    """Gold and day (from the hero read), the seer deed, and the seer hints kept (from the character)."""
    h = m._hero_now()
    c = char()
    if h is None or c is None:
        return None
    hints_raw = _field(c, "seer_hints", "SeerHints")
    return {
        "gold": h.get("gold"),
        "day": h.get("day"),
        "place": str(h.get("place")),
        "deed": seer_deed(c),
        "hints": [str(x) for x in hints_raw] if hints_raw is not None else None,
    }


def readable(st):
    return (st is not None and st["gold"] is not None and st["day"] is not None
            and st["deed"] is not None and st["hints"] is not None)


def _brief(st):
    if st is None:
        return "no state"
    n = "unreadable" if st["hints"] is None else len(st["hints"])
    return "gold=%s day=%s deed=%s hints=%s" % (st["gold"], st["day"], st["deed"], n)


def took_deed(b, a):
    """The seer_read deed went up by one and is dated today: the reading used the day."""
    return (readable(b) and readable(a)
            and a["deed"][0] == b["deed"][0] + 1 and a["deed"][1] == a["day"])


def hint_added(b, a):
    """One hint was added by this reading. The store keeps only the last HINT_CAP hints, so once the list is full
    the count stays at HINT_CAP and the new hint is the last one, with the older ones shifted down by one."""
    bh, ah = b["hints"], a["hints"]
    if bh is None or ah is None:
        return False
    if len(bh) < HINT_CAP:
        return len(ah) == len(bh) + 1 and ah[:len(bh)] == bh
    return len(ah) == HINT_CAP and ah[:-1] == bh[1:]


def set_gold(target):
    """Brings the hero's gold to target with AddGold (a negative amount takes gold away)."""
    st = state()
    if not readable(st):
        return False
    diff = target - st["gold"]
    if diff != 0:
        m.call(m.store(), "add_gold", m.HERO["id"], diff)
    now = state()
    return readable(now) and now["gold"] == target


def _seer():
    """The nearest talker whose id or name holds SEER_NAME, or None."""
    cands = m.find_all("DDTalker") + m.find_all("DDTownFigure")
    pick = []
    for t in cands:
        nid = m.ret(m.call(t, "get_npc_id")) or ""
        if SEER_NAME in str(nid).lower() or SEER_NAME in t.get_name().lower():
            pick.append(t)
    return m.nearest(pick, m.pawn().get_actor_location()) if pick else None


def game_bodies():
    """Every body in the game (Lying or Waiting), or None when the game cannot be read."""
    g = m.ret(m.call(m.store(), "get_current_game"))
    if g is None:
        return None
    b = _field(g, "bodies", "Bodies")
    return list(b) if b is not None else None


def parse_log(lines):
    out = []
    for ln in lines:
        mt = LOG_RE.search(ln)
        if mt:
            out.append((mt.group(2), dict(re.findall(r"(\w+)=(\S+)", mt.group(3)))))
    return out


def paid_read(label):
    """One press of the paid subject with the seer. Walks to the seer, presses R until the prompt shows
    PAY_PROMPT (the way dd_moves.talk does), presses E once, then waits for the log. Returns a dict:
    reached (the paid line was said: LastSaid is PAID_SAID and SaidCount rose), before and after (state),
    recs (parsed DDEVENT seer_read lines written by this press) and raw (the log lines)."""
    res = {"reached": False, "before": state(), "after": None, "recs": [], "raw": [], "prompt": ""}
    tk = _seer()
    if tk is None:
        row("talk %s" % label, "FAIL", "no seer talker in the level")
        return res
    off = m._log_offset()
    said0 = m.ret(m.call(tk, "get_said_count")) or 0
    m.stand_at(tk, 200.0)
    yield 0.4
    shown = ""
    for _ in range(6):
        ok_p, v = m.call(tk, "get_prompt_text")
        shown = str(v) if ok_p else ""
        if PAY_PROMPT.lower() in shown.lower():
            break
        m.key("R", 0.2)
        yield 0.4
    res["prompt"] = shown
    if PAY_PROMPT.lower() not in shown.lower():
        row("talk %s" % label, "FAIL", "prompt never showed '%s' (last: %s)" % (PAY_PROMPT, shown))
        return res
    m.key("E", 0.2)
    yield 1.6
    last = str(m.ret(m.call(tk, "get_last_said")) or "")
    said1 = m.ret(m.call(tk, "get_said_count")) or 0
    res["reached"] = last == PAID_SAID and said1 > said0
    yield LOG_WAIT
    res["after"] = state()
    res["raw"] = m._log_since(off, "DDEVENT seer_read")
    res["recs"] = parse_log(res["raw"])
    row("talk %s" % label, "PASS" if res["reached"] else "FAIL",
        "paid line said=%s (said %s->%s; last said %r)" % (res["reached"], said0, said1, last[:60]))
    return res


# ---------- the cases ----------

def too_little_case():
    """Gold under the price: nothing is taken, nothing is kept, no reading is recorded."""
    set_ok = set_gold(TOO_LITTLE)
    yield 0.5
    r = yield from paid_read("too little")
    b, a = r["before"], r["after"]
    if not (readable(b) and readable(a)):
        return row("too little gold", "FAIL", "hero state unreadable: %s" % _brief(b))
    gold_ok = set_ok and a["gold"] == b["gold"] == TOO_LITTLE and r["reached"]
    ok1 = row("too little gold: nothing taken", "PASS" if gold_ok else "FAIL",
              "gold set %s; %s -> %s; paid line said=%s" % (TOO_LITTLE, _brief(b), _brief(a), r["reached"]))
    kept_ok = a["hints"] == b["hints"] and a["deed"] == b["deed"] and not r["recs"] and r["reached"]
    ok2 = row("too little gold: nothing kept, no reading recorded", "PASS" if kept_ok else "FAIL",
              "hints %s -> %s; deed %s -> %s; DDEVENT lines=%d"
              % (len(b["hints"]), len(a["hints"]), b["deed"], a["deed"], len(r["recs"])))
    return ok1 and ok2


def same_state_case():
    """The same paid reading in the same state, with only dd.seer.testseed changed. The game is saved once before
    the first reading and loaded back before every reading, so the hero, the day, the seer deed (unused today),
    the hints, the gold and the world are the same each time. Seeds SAME_STATE_SEEDS are read in turn; the last
    seed repeats the first, so it also shows the reading is repeatable. A second hero is not used: the hero id is
    part of the seer's hash, so a second hero would change the reading whatever the seed."""
    pre = state()
    ok_save = yield from m.save_game(SAME_STATE_SLOT)
    yield 0.5
    got = []  # (seed, reading key or None, note)
    for seed in SAME_STATE_SEEDS:
        m.cmd("dd.seer.testseed %d" % seed)
        ok_load = yield from m.load_game(SAME_STATE_SLOT)
        yield 0.5
        set_ok = set_gold(ENOUGH)
        yield 0.5
        r = yield from paid_read("same state seed %d" % seed)
        b, a = r["before"], r["after"]
        if not (ok_save and ok_load and set_ok and r["reached"] and readable(b) and readable(a)):
            got.append((seed, None, "save ok=%s load ok=%s gold set=%s paid line said=%s state %s"
                        % (ok_save, ok_load, set_ok, r["reached"], _brief(b))))
            continue
        if not r["recs"]:
            got.append((seed, None, "no DDEVENT seer_read line; gold -%d" % (b["gold"] - a["gold"])))
            continue
        status, kv = r["recs"][-1]
        kept = a["hints"][-1] if hint_added(b, a) else None
        key = (status, kv.get("kind", "?"), kv.get("thing", ""), kept)
        got.append((seed, key, "day %s deed %s hints before %d" % (b["day"], b["deed"], len(b["hints"]))))
        row("same state seed %d: reading" % seed, "PASS" if kept is not None or status == "fail" else "FAIL",
            "status=%s kind=%s thing=%s hint=%s" % (status, key[1], key[2], kept))
    m.cmd("dd.seer.testseed 0")
    # the last press used today's reading: load the saved game again so the day loop starts unused
    back = yield from m.load_game(SAME_STATE_SLOT)
    yield 0.5
    st_back = state()
    same = readable(st_back) and readable(pre) and st_back["deed"] == pre["deed"] and st_back["hints"] == pre["hints"]
    row("same state: game restored after the check", "PASS" if (back and same) else "FAIL",
        "load ok=%s; before %s; after %s" % (back, _brief(pre), _brief(st_back)))
    keys = [k for _, k, _ in got]
    first, again = keys[0], keys[-1]
    if first is None or again is None:
        row("same state: same seed gives the same reading", "NOT RUN",
            "a reading could not be made in one of the two same-seed presses (%s)" % got[0][2])
    else:
        row("same state: same seed gives the same reading", "PASS" if first == again else "FAIL",
            "seed %d read twice: %s vs %s" % (SAME_STATE_SEEDS[0], first, again))
    distinct = set(k for k in keys[:-1] if k is not None)
    if len(distinct) == 0:
        row("same state: different seeds give different readings", "NOT RUN", "no reading was made")
    else:
        row("same state: different seeds give different readings", "PASS" if len(distinct) >= 2 else "FAIL",
            "%d distinct readings from seeds %s; %s"
            % (len(distinct), list(SAME_STATE_SEEDS[:-1]), "; ".join(str(x) for x in got[:-1])))
    return True


def same_day_case():
    """A second paid reading on a day that a reading has already used: refused, nothing charged, nothing logged.
    Called right after a reading that used the day. The authored refusal line cannot be read (see module note)."""
    set_ok = set_gold(ENOUGH)
    yield 0.5
    r = yield from paid_read("same day")
    b, a = r["before"], r["after"]
    if not (readable(b) and readable(a)):
        row("same day refusal", "FAIL", "hero state unreadable: %s" % _brief(b))
        return False
    ok = (set_ok and r["reached"] and a["gold"] == b["gold"] == ENOUGH
          and a["hints"] == b["hints"] and a["deed"] == b["deed"] and not r["recs"])
    row("same day refusal: nothing taken, kept or recorded", "PASS" if ok else "FAIL",
        "%s -> %s; deed %s -> %s; hints %s -> %s; DDEVENT lines=%d; paid line said=%s"
        % (_brief(b), _brief(a), b["deed"], a["deed"], len(b["hints"]), len(a["hints"]),
           len(r["recs"]), r["reached"]))
    row("same day refusal: authored line said", "NOT RUN",
        "DDSeer::Read returns already_read_today and DDTalker posts it (DDTalker.cpp line 324), but that post "
        "does not set LastSaid or SaidCount, and a refusal writes no log line; the line cannot be read from here")
    return ok


def kinds_case(lines, lay, bodies0):
    """One paid reading per in-game day, rest at the inn between days. Returns a dict of what came up."""
    out = {"seen": {}, "fails": [], "good_price": None, "any_read": False, "same_day": None, "readings": []}
    seen = out["seen"]
    pictured = False
    for n in range(MAX_DAYS):
        if n > 0:
            rested = yield from m.rest_at_inn()
            yield 1.0
            if not rested:
                row("kinds day %d" % n, "FAIL", "rest at the inn did not advance the day; kinds loop stopped")
                break
        # Seeds 1000 apart per reading. The seer's dice come from the seer-only test seed (console variable
        # dd.seer.testseed, read by DDSeer::Read); the store's set_seed does not reach the seer.
        seed = SEED_BASE + SEED_STEP * n
        m.cmd("dd.seer.testseed %d" % seed)
        set_ok = set_gold(ENOUGH)
        yield 0.5
        r = yield from paid_read("day %d" % n)
        b, a = r["before"], r["after"]
        if not r["reached"] or not readable(b) or not readable(a) or not set_ok:
            row("kinds day %d" % n, "FAIL", "paid line not reached or gold not set (%s)" % _brief(b))
            break
        out["any_read"] = True
        drop = b["gold"] - a["gold"]
        used = took_deed(b, a)
        if not r["recs"]:
            if drop == 0 and a["deed"] == b["deed"] and a["hints"] == b["hints"]:
                row("kinds day %d" % n, "NOT RUN",
                    "no DDEVENT line and nothing taken or kept: the reading gave no option (nothing_left?)")
            else:
                row("kinds day %d" % n, "FAIL", "no DDEVENT line, but gold -%d deed %s->%s hints %s->%s"
                    % (drop, b["deed"], a["deed"], len(b["hints"]), len(a["hints"])))
            continue
        if out["same_day"] is None and used:
            out["same_day"] = yield from same_day_case()
            yield 0.8
        status, kv = r["recs"][-1]
        if status == "fail":
            no_hint = a["hints"] == b["hints"]
            row("failed vision day %d" % n, "PASS" if (used and no_hint and drop > 0) else "FAIL",
                "gold -%d; deed used today=%s (count %s->%s, last day %s); no hint kept=%s"
                % (drop, used, b["deed"][0], a["deed"][0], a["deed"][1], no_hint))
            out["fails"].append((n, drop))
            continue
        # a good vision
        new_hint = hint_added(b, a)
        if out["good_price"] is None and drop > 0:
            out["good_price"] = drop
        if not pictured and new_hint:
            yield from m.take_picture("seer_reading")
            pictured = True
        kind = kv.get("kind", "?")
        thing = kv.get("thing", "")
        first = seen.get(kind, 0) == 0
        seen[kind] = seen.get(kind, 0) + 1
        if new_hint:
            out["readings"].append((seed, kind, thing, a["hints"][-1]))
        if not (new_hint and used and drop > 0):
            row("kind %s day %d" % (kind, n), "FAIL",
                "good vision: hint kept=%s deed used today=%s gold -%d" % (new_hint, used, drop))
            continue
        if kind not in NEW_KINDS:
            # not one of this piece's kinds (hidden, stairs_up, ore_lift...): kept and used is enough; not judged here
            continue
        if first:
            kept = a["hints"][-1]
            st_status, detail = check_kind(lines, lay, kind, thing, kv, kept, game_bodies())
            row("kind %s (day %d)" % (kind, n), st_status, "%s | hint: %s" % (detail, kept))
        if all(k in seen for k in MAIN_KINDS) and out["fails"]:
            break
    m.cmd("dd.seer.testseed 0")  # back to the seer's normal seed (0 = off)
    return out


def seed_spread_summary(out):
    """Readings with seeds 1000 apart must not all be the same. Only the good readings of the day loop count.
    Caveat (stated in the row): the days also differ in the world, so this shows the seed is used, not that one
    seed alone decides the reading; a same-state comparison would need a second hero on the same day."""
    rs = out["readings"]
    if len(rs) < 2:
        row("seeds 1000 apart give different readings", "NOT RUN",
            "fewer than two good readings with a hint kept (%d)" % len(rs))
        return
    things = set((kind, thing) for _, kind, thing, _ in rs)
    texts = set(h for _, _, _, h in rs)
    ok = len(texts) >= 2
    row("seeds 1000 apart give different readings", "PASS" if ok else "FAIL",
        "%d good readings, seeds %s; %d different things, %d different hint texts (caveat: the world also changes "
        "between days)" % (len(rs), [s for s, _, _, _ in rs], len(things), len(texts)))


def kinds_summary(out):
    seen = out["seen"]
    for k in MAIN_KINDS:
        if k not in seen:
            row("kind %s came up" % k, "NOT RUN",
                "did not come up in the %d days tried" % MAX_DAYS if out["any_read"] else "no reading was made")
    if "body" not in seen:
        bodies = game_bodies()
        if bodies is None:
            why = "the game's bodies cannot be read from the store"
        elif not bodies:
            why = "no dead hero's body lies in the world (store bodies: 0), so there is nothing to point at"
        else:
            why = "%d body(ies) in the world, but the body kind did not come up in the days tried" % len(bodies)
        row("kind body came up", "NOT RUN", why)
    if not out["fails"]:
        row("failed vision came up", "NOT RUN", "none in the days tried")
    good = out["good_price"]
    for n, drop in out["fails"]:
        if good is None:
            row("failed vision day %d: half price" % n, "NOT RUN",
                "no good reading has shown the price, so half of it is not known")
        else:
            row("failed vision day %d: half price" % n, "PASS" if drop == good // 2 else "FAIL",
                "gold -%d; good price %d, half (rounded down) %d" % (drop, good, good // 2))
    if out["same_day"] is None:
        row("same day refusal", "NOT RUN", "no reading used a day, so there was no same-day reading to refuse")


# ---------- standing, layout and hint checks ----------

def _watch_scores(c):
    out = {}
    ws = _field(c, "watchers", "Watchers") if c is not None else None
    for w in (ws if ws is not None else []):
        wid = _field(w, "watcher_id", "WatcherId")
        sc = _field(w, "score", "Score")
        if wid is not None and sc is not None:
            out[str(wid)] = int(sc)
    return out


def band_key(score):
    s = max(0, min(100, int(score)))
    return BANDS[min(4, s // 20)]


def standing_check(kind, stage):
    """faction_standing: the stage is the band of the bandits' score. god_standing: the stage is the band of one of
    the three gods (the code picks one at random and the text does not name it). Default score 45 (neutral)."""
    scores = _watch_scores(char())
    if not scores:
        return "NOT RUN", "watcher scores not readable from the hero"
    if stage not in BANDS:
        return "FAIL", "stage %s is not one of the five bands" % stage
    if kind == "faction_standing":
        band = band_key(scores.get("bandits", 45))
        return ("PASS" if stage == band else "FAIL"), "stage %s; bandits score band %s" % (stage, band)
    bands = sorted({band_key(scores.get(g, 45)) for g in GODS})
    return ("PASS" if stage in bands else "FAIL"), "stage %s; god bands %s" % (stage, ",".join(bands))


def check_kind(lines, lay, kind, thing, kv, text, bodies):
    """Status and detail for the first good reading of one kind."""
    if kind in STANDING:
        got = match_hint(lines, kind, thing, text)
        s_status, s_detail = standing_check(kind, thing)
        if got is None:
            return "FAIL", "kept text is not the authored line for stage %s; %s" % (thing, s_detail)
        return s_status, "authored line for stage %s; %s" % (thing, s_detail)
    return check_hint(lines, lay, kind, thing, kv, text, bodies)


def map_cell_check(lay):
    """STATIC. The map is drawn north up (DDMinimap): grid x grows to the east, grid y grows down, to the south.
    From town_entrance the storeroom must sit south-west and the boss room south, on the map's own cells. The
    world must give the same directions: each room's world point is the middle of its layout objects (a room has
    several objects at different points, so no single one is the room), taken from the same origin the seer uses."""
    floor = _json("floor1_map_16.json")
    cells = {}
    for n in floor.get("nodes", []):
        if isinstance(n, dict) and "id" in n and isinstance(n.get("x"), (int, float)) and isinstance(n.get("y"), (int, float)):
            cells[n["id"]] = (float(n["x"]), float(n["y"]))
    want = {"storeroom": "south_west", "boss_room": "south"}
    bad, not_run = [], []
    if START_ID not in cells:
        row("map cells north up", "NOT RUN", "town_entrance has no grid cell in floor1_map_16.json")
        return
    grid_origin = cells[START_ID]
    origin = lay.origin()
    for key, direction in want.items():
        if key not in cells:
            bad.append("%s has no grid cell" % key)
            continue
        got = DIRS[dir_index(grid_origin, cells[key])]
        if got != direction:
            bad.append("%s on the map is %s, expected %s" % (key, got, direction))
        cen = lay.centre(key)
        if cen is None or origin is None:
            not_run.append("%s: world centre NOT RUN (no layout objects, or origin unclear)" % key)
            continue
        world = DIRS[dir_index(origin, cen)]
        if world != got:
            bad.append("%s: world says %s, map says %s" % (key, world, got))
    status = "FAIL" if bad else ("NOT RUN" if not_run else "PASS")
    detail = "; ".join(bad + not_run) if (bad or not_run) else (
        "storeroom south_west and boss_room south on the map; world agrees (%s)" % ", ".join(
            "%s=%s" % (k, DIRS[dir_index(grid_origin, cells[k])]) for k in want))
    row("map cells north up", status, detail)


class Layout:
    """Positions and walk graph mirrored from the data. A key with more than one position is a conflict:
    the C++ then depends on traversal order, so those answers are NOT RUN."""

    def __init__(self):
        self.pos = {}
        self.conflict = set()
        by_key = {}

        def visit(o):
            if _pos3(o.get("pos")):
                p = tuple(float(x) for x in o["pos"][:3])
                if isinstance(o.get("id"), str):
                    by_key.setdefault(o["id"], set()).add(p)
                if isinstance(o.get("node"), str):
                    by_key.setdefault(o["node"], set()).add(p)

        _walk(_json("dungeon_layout.json"), visit)
        self.all_pos = by_key
        for key, ps in by_key.items():
            if len(ps) == 1:
                self.pos[key] = next(iter(ps))
            else:
                self.conflict.add(key)
        floor = _json("floor1_map_16.json")
        self.nodes = [n["id"] for n in floor.get("nodes", []) if isinstance(n, dict) and "id" in n]
        self.adj = {}
        for e in floor.get("edges", []):
            a, b = e.get("from"), e.get("to")
            if a and b:
                self.adj.setdefault(a, set()).add(b)
                self.adj.setdefault(b, set()).add(a)

    def walk_steps(self, p):
        """Mirror of DDSeer::WalkSteps: nearest positioned floor node (strict <, first wins), then BFS from
        town_entrance over the floor edges. None when unknown or unreachable."""
        best, bd = None, None
        for n in self.nodes:
            if n in self.pos:
                q = self.pos[n]
                d = math.hypot(q[0] - p[0], q[1] - p[1])
                if bd is None or d < bd:
                    best, bd = n, d
        if best is None:
            return None
        dist = {START_ID: 0}
        queue = [START_ID]
        for cur in queue:
            for nb in self.adj.get(cur, ()):
                if nb not in dist:
                    dist[nb] = dist[cur] + 1
                    queue.append(nb)
        return dist.get(best)

    def centre(self, key):
        """Middle of every layout point that carries this id or node (a room has several objects at different
        points, so no single one is the room). None when nothing carries the key."""
        ps = self.all_pos.get(key)
        if not ps:
            return None
        n = float(len(ps))
        return (sum(p[0] for p in ps) / n, sum(p[1] for p in ps) / n, sum(p[2] for p in ps) / n)

    def origin(self):
        """Mirror of DDSeer::Entrance: town_entrance when it has a position, else from_town. None when unclear."""
        if START_ID in self.conflict:
            return None
        if START_ID in self.pos:
            return self.pos[START_ID]
        if ORIGIN_ID in self.conflict:
            return None
        return self.pos.get(ORIGIN_ID)


def dir_index(origin, p):
    """Mirror of DDSeer::CompassIndex (the map's way, DDMinimap draws north up): east is +X, south is +Y,
    so north is -Y. Bearing runs clockwise from north: atan2(dX, -dY). 0 north, 45-degree steps."""
    dx = p[0] - origin[0]
    dy = p[1] - origin[1]
    b = math.degrees(math.atan2(dx, -dy))
    if b < 0:
        b += 360.0
    return int(math.floor(b / 45.0 + 0.5)) % 8


def steps_word(s):
    """Mirror of DDSeer::DistanceWord with kVeryNearMax 3, kNotFarMax 7, kGoodWalkMax 13."""
    if s is None or s < 0 or s > 13:
        return "far"
    if s <= 3:
        return "very_near"
    if s <= 7:
        return "not_far"
    return "good_walk"


def template_re(tpl):
    parts = re.split(r"\{(\w+)\}", tpl)
    out = []
    for i, part in enumerate(parts):
        out.append(re.escape(part) if i % 2 == 0 else "(?P<%s>.+?)" % part)
    return re.compile("".join(out))


def match_hint(lines, kind, stage, text):
    """(fields, template) when text is an authored line of this kind (and stage), else None."""
    if stage is not None:
        for line in (_authored(lines, kind).get(stage) or []):
            if line == text:
                return {}, line
        return None
    for tpl in _authored(lines, kind):
        mt = template_re(tpl).fullmatch(text)
        if mt:
            return mt.groupdict(), tpl
    return None


def chest_data_pos(thing):
    """Authored position of a chest from chests.json (the subsystem spawns each chest at this point)."""
    for c in _json("chests.json").get("chests", []):
        if c.get("id") == thing:
            p = c.get("pos") or []
            if len(p) >= 3:
                return (float(p[0]), float(p[1]), float(p[2]))
    return None


def truth_for(kind, thing, lay, bodies):
    """(position, source, tolerance) for where the thing really is, or None."""
    if kind == "monster":
        for a in m.find_all("DDSceneCreature"):
            if str(m.ret(m.call(a, "get_spot_id")) or "") == thing:
                loc = a.get_actor_location()
                return (loc.x, loc.y, loc.z), "actor", TOL_ACTOR
    if kind == "chest":
        # GetChestId() is a plain C++ getter, not a UFUNCTION, so Python cannot read the id from the actor.
        # Identify the chest actor by its authored place instead: the one spawned at that point.
        want = chest_data_pos(thing)
        if want is None:
            return None
        best = None
        for a in m.find_all("DDChest"):
            loc = a.get_actor_location()
            d = math.dist((loc.x, loc.y, loc.z), want)
            if best is None or d < best[0]:
                best = (d, loc)
        if best is not None and best[0] <= TOL_LAYOUT:
            loc = best[1]
            return (loc.x, loc.y, loc.z), "chest actor at its chests.json place", TOL_ACTOR
        return None
    if kind == "body":
        if bodies is None:
            return None
        for b in bodies:
            if str(_field(b, "character_id", "CharacterId") or "") == thing:
                p = _field(b, "position", "Position")
                if p is not None:
                    return (p.x, p.y, p.z), "store body", TOL_ACTOR
        return None
    if thing in lay.pos and thing not in lay.conflict:
        return lay.pos[thing], "layout", TOL_LAYOUT
    return None


def check_hint(lines, lay, kind, thing, kv, text, bodies):
    """Compares one kept hint with where its thing really is. Returns (status, detail)."""
    if "thing" not in kv or "at" not in kv:
        # The log line has no thing= / at= fields: the running binary predates the DDSeer.cpp edits.
        # Without them the code-side check would use the true point and could fail on old bugs.
        return "NOT RUN", ("build did not write thing=/at= (binary predates the DDSeer.cpp edits); "
                           "log fields: %s" % ",".join(sorted(kv.keys())))
    got = match_hint(lines, kind, None, text)
    if got is None:
        return "FAIL", "kept text is not an authored %s line" % kind
    fields = got[0]
    d_key = _invert(lines.get("directions", {})).get(fields.get("direction"))
    s_key = _invert(lines.get("distance_words", {})).get(fields.get("distance"))
    if d_key is None or s_key is None:
        return "FAIL", "direction or distance words are not in seer_lines.json"
    try:
        blur = int(kv.get("blur", ""))
    except ValueError:
        return "NOT RUN", "blur missing from the log line"
    tr = truth_for(kind, thing, lay, bodies)
    if tr is None:
        why = ""
        if kind == "chest":
            why = " (the chest's authored place is not a DDChest actor in TownLevel, where this test runs)"
        return "NOT RUN", "no true position for %s %s%s" % (kind, thing, why)
    truth, src, tol = tr
    origin = lay.origin()
    if origin is None:
        return "NOT RUN", "origin (town_entrance or from_town) is unclear in the layout"
    hint_idx = DIRS.index(d_key)
    true_idx = (dir_index(origin, truth) + blur) % 8

    at = None
    at_status, at_txt = "NOT RUN", "no at= in the log line (line cut?)"
    if "at" in kv:
        try:
            ax, ay = [float(v) for v in kv["at"].split(",")]
            at = (ax, ay)
            gap = math.hypot(ax - truth[0], ay - truth[1])
            at_status = "PASS" if gap <= tol else "FAIL"
            at_txt = "logged at=%.0f,%.0f vs %s %.0f,%.0f gap=%.0f (tol %.0f)" % (
                ax, ay, src, truth[0], truth[1], gap, tol)
        except ValueError:
            at_status, at_txt = "FAIL", "at= unreadable: %s" % kv["at"]
    code_pt = at if at is not None else (truth[0], truth[1])
    code_idx = (dir_index(origin, code_pt) + blur) % 8
    dir_code = hint_idx == code_idx
    dir_true = hint_idx == true_idx
    if lay.conflict & set(lay.nodes):
        dist_status, dist_txt = "NOT RUN", "a floor node has more than one layout position"
    else:
        want = steps_word(lay.walk_steps(code_pt))
        dist_status = "PASS" if want == s_key else "FAIL"
        dist_txt = "hint=%s mirror=%s" % (s_key, want)
    parts = [at_status,
             "PASS" if dir_code else "FAIL",
             "PASS" if dir_true else "FAIL",
             dist_status]
    if "FAIL" in parts:
        status = "FAIL"
    elif "NOT RUN" in parts:
        status = "NOT RUN"
    else:
        status = "PASS"
    return status, ("hint dir %s; code dir %s; true dir %s (blur %+d, %s); distance %s; %s"
                    % (DIRS[hint_idx], DIRS[code_idx], DIRS[true_idx], blur,
                       "match" if dir_true else "WRONG", dist_txt, at_txt))


# ---------- the run ----------

def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    yield from m.read_hero()
    st = state()
    if not readable(st):
        row("state readable", "NOT RUN",
            "gold, day, the seer_read deed or the seer hints cannot be read from the hero (%s)" % _brief(st))
        return
    lines = _json("seer_lines.json")
    lay = Layout()
    map_cell_check(lay)
    bodies0 = game_bodies()
    a = yield from too_little_case()
    yield from same_state_case()
    out = yield from kinds_case(lines, lay, bodies0)
    kinds_summary(out)
    seed_spread_summary(out)
    fails = ROW_STATUSES.count("FAIL")
    not_run = ROW_STATUSES.count("NOT RUN")
    if fails:
        status = "FAIL"
    elif not_run:
        status = "NOT RUN"
    else:
        status = "PASS"
    row("summary", status,
        "too little gold ok=%s; kinds seen=%s; good price=%s; failed visions=%d; same-day refusal=%s; "
        "rows FAIL=%d NOT RUN=%d" % (a, sorted(out["seen"].keys()), out["good_price"], len(out["fails"]),
                                     out["same_day"], fails, not_run))


m.run(main_steps, limit=2400.0, level="/Game/Maps/TownLevel", results="t008_seer_test_results.txt")
