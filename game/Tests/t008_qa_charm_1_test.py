"""t008_qa_charm_1_test.py: does a more charming hero do better at talk over many tries? (T008-qa-charm-1, QA)

Store calls only, in town, no walking. Two yeti warriors, same level, STR, DEX, CON, WIS and INT; one CHA 8, one CHA 16.
(A human cannot start above CHA 15; the yeti start range is 8 to 16, so 8 and 16 both fit the point buy.)
Peace: each hero asks the mine wraiths (mon_3, no peace incline) for peace 1,000 times at threatening (score 30),
the score set back to 30 before every try. Loot: the roll also uses Charisma; loot can be taken once per hero per group,
so twin heroes with the same stats ask at friendly (score 70) until each succeeds, 1,000 tries per CHA value in all.
Buy and trade have no roll: the group's price is recorded for both heroes at each stage.
Rows: dd_moves results for this script, in Screenshots/T008.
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

C = unreal.DDTalkChoice
NONE = unreal.Name("None")
TRIES = 1000
GROUP = "mon_3"
KEYS = ("possible", "why", "rolled", "roll", "chance", "success", "score_before", "score_after", "xp", "line_kind", "item_id", "gold")

# talk_rules.json v4 / design/talk-rules.md section 4 (read from the game copy below when present).
RULE = {"base": 35, "per_cha": 5, "per_wis": 3, "per_int": 2, "per_level": 2, "min": 5, "max": 85,
        "stage_term": [None, -10, 0, 10, 20], "loot_difficulty": 15}


def mod(v):
    return (int(v) - 10) // 2


def rule_chance(st, stage, loot=False, incline=0, level=1):
    c = (RULE["base"] + RULE["per_cha"] * mod(st["cha"]) + RULE["per_wis"] * mod(st["wis"]) + RULE["per_int"] * mod(st["int"])
         + RULE["per_level"] * (level - 1) + RULE["stage_term"][stage] - (RULE["loot_difficulty"] if loot else 0) + incline)
    return max(RULE["min"], min(RULE["max"], c))


def talk(hero, fn, group, choice):
    args = [hero, group, choice] + ([NONE, 0] if fn == "talk_do" else [])
    r = m.ret(m.call(m.store(), fn, *args))
    out = {}
    for k in KEYS:
        try:
            out[k] = r.get_editor_property(k)
        except Exception:
            try:
                out[k] = r.get_editor_property("b_" + k)
            except Exception:
                out[k] = None
    return out


def stats(cha, wis=10, intel=10):
    s = unreal.DDStats()
    for k, v in (("str", 14), ("dex", 10), ("con", 10), ("int", intel), ("wis", wis), ("cha", cha)):
        s.set_editor_property(k, v)
    return s


def make_hero(name, race, cha):
    ok, raw = m.call(m.store(), "new_character", name, "f", m._look(), unreal.DDAlign.NEUTRAL, "warrior", stats(cha), race)
    refused = (not ok) or (isinstance(raw, (tuple, list)) and any(x is False for x in raw))
    cid = m._unpack(raw) if ok else None
    if refused or not m._valid_id(cid):
        return None, "refused: %s" % (raw,)
    c = m.ret(m.call(m.store(), "get_character", cid))
    st = c.get_editor_property("stats")
    return str(cid), {k: int(st.get_editor_property(k)) for k in ("str", "dex", "con", "int", "wis", "cha")}


def near(count, n, p):
    sd = math.sqrt(n * p * (1 - p))
    return abs(count - n * p) <= 3 * sd, n * p, sd


def set_score(hero, score):
    m.call(m.store(), "debug_set_talk_score", hero, GROUP, score)


def main_steps():
    yield from m.start_hero("warrior", "Base")
    yield 0.5
    s = m.store()
    m.say("setter", "INFO", "debug_set_talk_score present: %s" % hasattr(s, "debug_set_talk_score"))

    # Read the live talk_rules.json numbers if the file is where the game keeps it.
    try:
        import json
        path = os.path.join(unreal.Paths.project_dir(), "Plugins", "DelveDeeperContent", "Content", "Data", "talk_rules.json")
        with open(path, encoding="utf-8") as f:
            j = json.load(f)
        roll = j.get("talk_roll") or j.get("roll") or {}
        m.say("rules file", "INFO", "talk_rules version %s; roll block keys %s" % (j.get("version"), sorted(roll.keys()) if isinstance(roll, dict) else roll))
    except Exception as e:  # noqa: BLE001
        m.say("rules file", "INFO", "not read: %s" % e)

    # The two heroes. Yeti CHA 8 vs CHA 16; fall back to human CHA 6 vs 15.
    race, lo, hi = "yeti", 8, 16
    lo_id, lo_st = make_hero("Dull", race, lo)
    hi_id, hi_st = make_hero("Charm", race, hi)
    if lo_id is None or hi_id is None:
        m.say("yeti heroes", "INFO", "refused (%s / %s); trying human 6 vs 15" % (lo_st, hi_st))
        race, lo, hi = "human", 6, 15
        lo_id, lo_st = make_hero("Dull", race, lo)
        hi_id, hi_st = make_hero("Charm", race, hi)
    if lo_id is None or hi_id is None:
        m.say("heroes", "FAIL", "new_character refused both pairs: %s / %s" % (lo_st, hi_st))
        return
    same = all(lo_st[k] == hi_st[k] for k in ("str", "dex", "con", "int", "wis"))
    m.say("heroes", "PASS" if same and lo_st["cha"] == lo and hi_st["cha"] == hi else "FAIL",
          "%s warriors level 1: low %s %s, high %s %s" % (race, lo_id, lo_st, hi_id, hi_st))
    # A refusal check: CHA 17 for a yeti and CHA 16 for a human must be refused by the point buy.
    bad1, why1 = make_hero("Over", "yeti", 17)
    bad2, why2 = make_hero("Over", "human", 16)
    m.say("point buy limits", "PASS" if bad1 is None and bad2 is None else "FAIL", "yeti CHA 17: %s; human CHA 16: %s" % (bad1 or why1, bad2 or why2))
    yield 0.2

    # ---- Peace, 1,000 tries each, at threatening (score 30).
    peace = {}
    for tag, hero, st in (("CHA%d" % lo, lo_id, lo_st), ("CHA%d" % hi, hi_id, hi_st)):
        want = rule_chance(st, 1)
        wins, tries, chances, odd = 0, 0, set(), []
        for i in range(TRIES):
            set_score(hero, 30)
            can = talk(hero, "talk_can", GROUP, C.ASK_FOR_PEACE)
            if not can["possible"]:
                odd.append("try %d not possible: %s" % (i, can["why"]))
                break
            r = talk(hero, "talk_do", GROUP, C.ASK_FOR_PEACE)
            chances.add(int(r["chance"]))
            tries += 1
            if r["success"]:
                wins += 1
            if (r["roll"] <= r["chance"]) != bool(r["success"]):
                odd.append("try %d roll %s chance %s success %s" % (i, r["roll"], r["chance"], r["success"]))
            if i % 100 == 99:
                yield 0.05
        game_p = (sorted(chances)[0] / 100.0) if len(chances) == 1 else None
        ok_near, mean, sd = near(wins, tries, want / 100.0)
        peace[tag] = (wins, tries, want, chances)
        m.say("peace %s" % tag, "PASS" if tries == TRIES and ok_near and game_p == want / 100.0 and not odd else "FAIL",
              "%d of %d (%.1f%%); rule chance %d%% -> expected %.0f +/- %.1f (3 sd %.0f); game chance %s; odd %s"
              % (wins, tries, 100.0 * wins / max(1, tries), want, mean, sd, 3 * sd, sorted(chances), odd[:3]))
        set_score(hero, 30)
    (w_lo, n_lo, _p, _c), (w_hi, n_hi, _q, _d) = peace["CHA%d" % lo], peace["CHA%d" % hi]
    m.say("peace: charm does better", "PASS" if w_hi > w_lo else "FAIL", "CHA%d %d of %d vs CHA%d %d of %d" % (hi, w_hi, n_hi, lo, w_lo, n_lo))
    yield 0.2

    # ---- Loot at friendly (score 70). The first two heroes, then twins with the same stats, each until it succeeds.
    for tag, first, st, cha in (("CHA%d" % lo, lo_id, lo_st, lo), ("CHA%d" % hi, hi_id, hi_st, hi)):
        want = rule_chance(st, 3, loot=True)
        wins, tries, heroes, chances, odd = 0, 0, 1, set(), []
        hero = first
        while tries < TRIES:
            set_score(hero, 70)
            r = talk(hero, "talk_do", GROUP, C.ASK_FOR_LOOT)
            if not r["possible"]:
                if str(r["why"]) == "loot_taken":
                    hid, hst = make_hero("Twin%d" % heroes, race, cha)
                    if hid is None or hst != st:
                        odd.append("twin refused or differs: %s" % (hst,))
                        break
                    hero, heroes = hid, heroes + 1
                    continue
                odd.append("not possible: %s" % r["why"])
                break
            chances.add(int(r["chance"]))
            tries += 1
            if r["success"]:
                wins += 1
                after = talk(hero, "talk_can", GROUP, C.ASK_FOR_LOOT)
                if str(after["why"]) != "loot_taken":
                    odd.append("after a success: %s" % after["why"])
            if tries % 100 == 0:
                yield 0.05
        ok_near, mean, sd = near(wins, tries, want / 100.0)
        game_p = (sorted(chances)[0] / 100.0) if len(chances) == 1 else None
        peace["loot " + tag] = (wins, tries)
        m.say("loot %s" % tag, "PASS" if tries == TRIES and ok_near and game_p == want / 100.0 and not odd else "FAIL",
              "%d of %d (%.1f%%) over %d heroes; rule chance %d%% -> expected %.0f +/- %.1f (3 sd %.0f); game chance %s; odd %s"
              % (wins, tries, 100.0 * wins / max(1, tries), heroes, want, mean, sd, 3 * sd, sorted(chances), odd[:3]))
    (lw, ln), (hw, hn) = peace["loot CHA%d" % lo], peace["loot CHA%d" % hi]
    m.say("loot: charm does better", "PASS" if hw > lw else "FAIL", "CHA%d %d of %d vs CHA%d %d of %d" % (hi, hw, hn, lo, lw, ln))
    yield 0.2

    # ---- Buy and trade: no roll. The group's price (TalkOffer) for both heroes at each stage, every group.
    for group in ("mon_1", "mon_2", "mon_3", "bandit"):
        cells = []
        for score, stage in ((30, 1), (50, 2), (70, 3), (90, 4)):
            row = []
            for hero in (lo_id, hi_id):
                m.call(s, "debug_set_talk_score", hero, group, score)
                ok, raw = m.call(s, "talk_offer", hero, group)
                row.append(str(raw))
            cells.append("stage %d: CHA%d %s | CHA%d %s" % (stage, lo, row[0], hi, row[1]))
        m.say("offer %s" % group, "INFO", "; ".join(cells))
    yield from m.shot("qa_charm_1_end")
    yield 1.0


m.run(main_steps, limit=1800.0, level="/Game/Maps/TownLevel")
