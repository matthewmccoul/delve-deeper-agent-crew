"""t008_day_play_test.py: T008 piece day. Joins Hobb Teague and the daily watcher assessment.

Ada (warrior) greets Hobb and gives him a coin on four days, resting at the inn after each day.
Hobb's score should rise each night and his band should warm (neutral to friendly). Then four
nights ignored, to see the score cool. Save, load: the score and the day are unchanged after the
load, and the load judges no day again. A second hero, Bren, then gets a score of his own while
Ada's stays as it was. One picture: Hobb talking, on the last greeting.
Two rumour rows: the hero asks for a rumour on the first day (before any coin) and again once Hobb
is friendly; each line Hobb says must come from the pool of his stage at that time.

Uses the moves in dd_moves.py for the hero, talk, rest, save, load and pictures. Reads the scores
from the store: FDDCharacter.watchers, the entry with watcher_id "hobb".
Run from the crew folder:
    orchestration/unreal_test.sh t008_day_play_test.py
Rows go to dd_moves_results.txt in the Screenshots/T008 folder.
"""

import json
import os
import re
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

COIN_DAYS = 4        # greet and give a coin, then rest, this many days
IGNORE_DAYS = 4      # rest this many days with no talk at all
BANDS = ["hostile", "threatening", "neutral", "friendly", "allied"]
START_SCORE = 45     # watchers.json start_score for hobb


def band(score):
    return min(4, max(0, int(score)) // 20)


def hobb_state(cid):
    """{'score', 'last_day', 'choice'} for Hobb on this hero; no record yet means the start score."""
    s = m.store()
    c = m.ret(m.call(s, "get_character", cid))
    if c is None:
        return None
    for w in c.get_editor_property("watchers"):
        if str(w.get_editor_property("watcher_id")) == "hobb":
            return {"score": int(w.get_editor_property("score")),
                    "last_day": int(w.get_editor_property("last_day")),
                    "choice": str(w.get_editor_property("last_choice"))}
    return {"score": START_SCORE, "last_day": -1, "choice": "(no record yet)"}


def fmt(st):
    if st is None:
        return "no state"
    return "score=%s band=%s last_day=%s choice=%s" % (
        st["score"], BANDS[band(st["score"])], st["last_day"], st["choice"])


def gold_now():
    h = m._hero_now()
    return h["gold"] if h else None


# Rumour tiers each stage may say (DDWatchers::HobbRumour). "useful" lines are said once the seer's
# blanks fill (T008 sw-hobb-rumor-2): friendly says vague and useful, allied says useful only.
RUMOUR_TIERS = {"hostile": ["none"], "threatening": ["vague"], "neutral": ["vague"],
                "friendly": ["vague", "useful"], "allied": ["useful"]}
FRIEND_ASKS = 3      # the friendly pool has three lines; this many asks reach a useful one (turns per stage)


def hobb_said():
    """The last line Hobb said, read from his talker (DDTalker.GetLastSaid)."""
    cands = m.find_all("DDTalker") + m.find_all("DDTownFigure")
    pick = [t for t in cands if "hobb" in str(m.ret(m.call(t, "get_npc_id")) or "").lower()]
    if not pick:
        return ""
    tk = m.nearest(pick, m.pawn().get_actor_location())
    return str(m.ret(m.call(tk, "get_last_said")) or "")


DATA = os.path.join(unreal.Paths.project_dir(), "Plugins", "DelveDeeperContent", "Content", "Data")


def stage_rumours(key):
    """(tier, text) of Hobb's stage key that the talk may say, from watcher_lines.json."""
    with open(os.path.join(DATA, "watcher_lines.json"), encoding="utf-8") as f:
        bands = json.load(f)["hobb_teague"]["hobb_bands"]
    return [(r["tier"], r["text"]) for r in bands[key]["rumor"] if r["tier"] in RUMOUR_TIERS[key]]


def useful_pattern(template):
    """A regex for a useful line with its blanks filled: {what} any words, {direction} and {distance} from seer_lines.json."""
    with open(os.path.join(DATA, "seer_lines.json"), encoding="utf-8") as f:
        seer = json.load(f)
    dirs = "|".join(re.escape(v) for v in seer["directions"].values())
    dists = "|".join(re.escape(v) for v in seer["hobb_rumour_distance"].values())
    parts = re.split(r"(\{what\}|\{direction\}|\{distance\})", template)
    pat = ""
    for p in parts:
        if p == "{what}":
            pat += "(.+?)"
        elif p == "{direction}":
            pat += "(" + dirs + ")"
        elif p == "{distance}":
            pat += "(" + dists + ")"
        else:
            pat += re.escape(p)
    return re.compile(pat, re.IGNORECASE)   # IGNORECASE: the noun's first letter is capitalised at a sentence start


def rumour_row(label, st):
    """Judge the rumour Hobb said, against the stage he was at when the hero asked (st, read before the ask).
    Returns the tier said ('vague', 'useful', 'none', ...) or '' when it fails."""
    key = BANDS[band(st["score"])]
    said = hobb_said()
    pool = stage_rumours(key)
    tier = ""
    for t, text in pool:
        if t == "useful":
            if '{' not in said and useful_pattern(text).fullmatch(said):
                tier = t
                break
        elif said == text:
            tier = t
            break
    ok = bool(tier)
    m.say(label, "PASS" if ok else "FAIL",
          "stage %s (%s); said '%s'; the stage's rumours: %s" % (key, fmt(st), said, [x[1] for x in pool]))
    return tier


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    ada = m.HERO["id"]
    yield from m.read_hero()
    yield 0.5

    start = hobb_state(ada)
    m.say("start score", "INFO", fmt(start))
    prev = start["score"]
    start_band = band(prev)

    # First day: the hero asks for a rumour before any coin. Hobb is at his start stage, so he says one of its lines.
    first = hobb_state(ada)
    yield from m.talk("hobb", "Ask for a rumor")
    rumour_row("rumour first day", first)

    # Coin days: greet, give a coin, rest at the inn; the score should rise each night.
    for d in range(COIN_DAYS):
        yield from m.talk("hobb", "Talk to Hobb")
        if d == COIN_DAYS - 1:
            yield from m.take_picture("hobb_talking")
        g0 = gold_now()
        yield from m.talk("hobb", "Give him a coin")
        g1 = gold_now()
        m.say("coin day %d gold" % (d + 1), "PASS" if (g0 is not None and g1 == g0 - 1) else "FAIL",
              "gold %s -> %s" % (g0, g1))
        yield from m.rest_at_inn()
        yield 1.0
        now = hobb_state(ada)
        m.say("coin night %d" % (d + 1), "PASS" if now["score"] > prev else "FAIL",
              "score %s -> %s; %s" % (prev, now["score"], fmt(now)))
        prev = now["score"]

    warmer = band(prev) > start_band
    m.say("warmer", "PASS" if warmer else "FAIL",
          "band %s -> %s (score %s -> %s)" % (BANDS[start_band], BANDS[band(prev)], start["score"], prev))

    # Friend: once Hobb is friendly, the hero asks for a rumour; it is a different kind from the first-day row.
    friend = hobb_state(ada)
    if band(friend["score"]) >= BANDS.index("friendly"):
        # Asks take turns through the stage's pool, so up to FRIEND_ASKS asks reach a useful line.
        # Each ask is judged; the useful row says whether a useful line came out with its blanks filled.
        said_useful = False
        for k in range(FRIEND_ASKS):
            yield from m.talk("hobb", "Ask for a rumor")
            tier = rumour_row("rumour friend ask %d" % (k + 1), friend)
            if tier == "useful":
                said_useful = True
                break
        m.say("rumour useful filled", "PASS" if said_useful else "FAIL",
              "a friendly Hobb said a useful rumour with its blanks filled: %s" % said_useful)
    else:
        m.say("rumour friend", "FAIL", "Hobb is not friendly after the coin days (%s); no friend rumour asked"
              % fmt(friend))

    # Ignore days: no talk, only rests. The score should cool once the absence rule applies.
    coin_end = prev
    for d in range(IGNORE_DAYS):
        yield from m.rest_at_inn()
        yield 1.0
        now = hobb_state(ada)
        m.say("ignored night %d" % (d + 1), "INFO", "score %s -> %s; %s" % (prev, now["score"], fmt(now)))
        prev = now["score"]
    cooled = prev < coin_end
    m.say("cooled", "PASS" if cooled else "FAIL", "score %s -> %s after %d ignored days" % (
        coin_end, prev, IGNORE_DAYS))

    # Save, load: nothing about Hobb or the day may change, and no day is judged again.
    yield from m.save_game(1)
    pre = hobb_state(ada)
    pre_day = m._hero_now()["day"]
    yield from m.load_game(1)
    yield 1.5
    post = hobb_state(ada)
    post_day = m._hero_now()["day"]
    same = pre == post and pre_day == post_day
    m.say("save and load", "PASS" if same else "FAIL",
          "before: %s day=%s | after load: %s day=%s" % (fmt(pre), pre_day, fmt(post), post_day))

    # Second hero: Bren gets a score of his own; Ada's score must not move.
    s = m.store()
    ok_n, out = m.call(s, "new_character", "Bren", "f", m._look(), unreal.DDAlign.NEUTRAL,
                       "warrior", m._stats("warrior"))
    bren = m._unpack(out) if ok_n else None
    yield 0.6
    if not ok_n or not bren:
        m.say("second hero", "FAIL", "new_character: %s" % (out,))
        return
    m.call(s, "switch_character", bren)
    yield 0.6
    active = m.ret(m.call(s, "get_active_character_id"))
    m.say("second hero active", "PASS" if str(active) == str(bren) else "FAIL",
          "Bren=%s active=%s" % (bren, active))
    m.HERO["id"] = bren

    b0 = hobb_state(bren)
    yield from m.talk("hobb", "Talk to Hobb")
    yield from m.talk("hobb", "Give him a coin")
    yield from m.rest_at_inn()
    yield 1.0
    b1 = hobb_state(bren)
    a1 = hobb_state(ada)
    own = b1["score"] != b0["score"] and a1 == post
    m.say("second hero score", "PASS" if own else "FAIL",
          "Bren %s -> %s | Ada unchanged=%s (%s)" % (fmt(b0), fmt(b1), a1 == post, fmt(a1)))


m.run(main_steps, limit=1500.0, level="/Game/Maps/TownLevel")
