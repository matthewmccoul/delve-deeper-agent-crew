"""T008 sw-gods-act-5: no-walking god-act test through the inn rest path (TEST ONLY).

Run:     orchestration/unreal_test.sh t008_gods_act_5_test.py
Results: Saved/Screenshots/T008/t008_gods_act_5_test_results.txt

For each god in turn (god_neutral, then god_good, then god_evil): the god is set to 10 for four inn rests,
then to 90 for four inn rests. The other two gods are held at 50. Before EVERY rest all three gods are set
again: the stand-in judge moves a score by up to 15 a night, so a score left alone would drift off 10 or 90.
A control hero, created in the same game with all three gods at 50, is never active, so it is never judged.

After each rest:
  - the day advanced by exactly one;
  - the test hero's readout (debug_hero_numbers) equals the sum of the god_act lines of that rest
    (loot bias, per check name, per stat key), so a shift is gone after the next rest unless it is re-applied;
  - the control hero reads zero.
Per god and phase: the four acts cover the three shifts (and place_enemy or give_item), each shift at the
allowed_actions stand-in amount, with its minus or plus sign in the log.

Then drops: 2,000 rolls of each monster kind with no bias (mon_1, mon_2, mon_3) and mon_1 at -5 and +5,
through the game's own RollDrops / RollDropsBiased (debug_roll_drops). The hero gets nothing.
Counts are checked against their chances within SIGMA standard deviations.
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


RESULTS = "t008_gods_act_5_test_results.txt"
GODS = ["god_good", "god_neutral", "god_evil"]
# (tested god, the monster kind it is tied to, the god's boost_stat)
TESTS = [("god_neutral", "mon_1", "int"), ("god_good", "mon_2", "str"), ("god_evil", "mon_3", "dex")]
PHASES = [("LOW", 10, -1), ("HIGH", 90, 1)]
HELD = 50
REST_COUNT = 4
CHECKS = ["haggling", "negotiation", "searching"]
STAT_KEYS = ["str", "int", "wis", "con", "cha", "dex"]
DIS = ["loot_bias_down", "check_bonus_down", "stat_bonus_down", "place_enemy"]
FAV = ["loot_bias_up", "check_bonus_up", "stat_bonus_up", "give_item"]
DEFAULT_AMOUNTS = {
    "loot_bias_up": 5, "loot_bias_down": -5,
    "check_bonus_up": 1, "check_bonus_down": -1,
    "stat_bonus_up": 1, "stat_bonus_down": -1,
}
DROP_N = 2000
DROP_SEED = 7001
SIGMA = 4.0
DROP_CASES = [("mon_1", 0), ("mon_2", 0), ("mon_3", 0), ("mon_1", -5), ("mon_1", 5)]

ACT_RE = re.compile(r"DDEVENT god_act (\S+) (\S+) loot ([+-]?\d+) check (\S+) ([+-]?\d+) stat (\S+) ([+-]?\d+)")
JUDGE_RE = re.compile(r"STAND-IN (\S+) day (\d+): score (-?\d+) -> (-?\d+)")


# ---------- data files ----------

def _walk(obj):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from _walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v)


def _load(name):
    path = os.path.join(unreal.Paths.project_dir(), "Plugins", "DelveDeeperContent", "Content", "Data", name)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _amounts():
    """Stand-in amounts from allowed_actions in watchers.json; the defaults if the block is not found."""
    try:
        for d in _walk(_load("watchers.json")):
            if isinstance(d.get("loot_bias_up"), dict) and "stand_in_amount" in d["loot_bias_up"]:
                out = {}
                for aid, dflt in DEFAULT_AMOUNTS.items():
                    e = d.get(aid)
                    out[aid] = int(e["stand_in_amount"]) if isinstance(e, dict) and "stand_in_amount" in e else dflt
                return out, "watchers.json allowed_actions"
    except (OSError, ValueError) as exc:
        return dict(DEFAULT_AMOUNTS), "default (read failed: %s)" % exc
    return dict(DEFAULT_AMOUNTS), "default (allowed_actions not found)"


def _monsters():
    data = _load("monsters.json")
    rows = data.get("monsters") if isinstance(data, dict) else data
    return {x["id"]: x for x in rows}


# ---------- small helpers ----------

def _call(s, fn, *args):
    ok, raw = m.call(s, fn, *args)
    return bool(ok), raw


def _out(raw):
    """The string in a UFUNCTION result (plain or tuple with an out value); '' if none."""
    if isinstance(raw, (tuple, list)):
        for x in raw:
            if isinstance(x, str):
                return x
        return ""
    return raw if isinstance(raw, str) else ""


def _kv(text):
    out = {}
    for line in (text or "").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def _int(kv, key):
    try:
        return int(kv[key])
    except (KeyError, ValueError):
        return None


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _window(off):
    """Full lines of the editor log written since offset off: (acts, judges, notes). Read here, not via dd_moves,
    because dd_moves cuts each line to 160 characters."""
    try:
        with open(m._editor_log_path(), "rb") as f:
            f.seek(off)
            data = f.read()
    except OSError:
        return [], {}, []
    acts, judges, notes = [], {}, []
    for ln in data.decode("utf-8", "replace").splitlines():
        mj = JUDGE_RE.search(ln)
        if mj:
            judges[mj.group(1)] = {"day": int(mj.group(2)), "a": int(mj.group(3)), "b": int(mj.group(4))}
            continue
        ma = ACT_RE.search(ln)
        if ma:
            acts.append({
                "god": ma.group(1), "action": ma.group(2),
                "loot": int(ma.group(3)), "check": ma.group(4), "check_v": int(ma.group(5)),
                "stat": ma.group(6), "stat_v": int(ma.group(7)), "raw": ma.group(0),
            })
        elif "DDEVENT god_act" in ln and ("does nothing" in ln or "cannot be done" in ln):
            notes.append(ln[ln.find("DDEVENT"):].strip())
    return acts, judges, notes


def _acts_text(acts):
    if not acts:
        return "no acts"
    return "; ".join("%s %s L%+d C%s%+d S%s%+d" % (x["god"], x["action"], x["loot"], x["check"], x["check_v"],
                                                   x["stat"], x["stat_v"]) for x in acts)


def _g(kv, key):
    v = kv.get(key)
    return "?" if v is None else v


# ---------- one rest ----------

def _rest(s, hid, ctrl, god, set_val):
    """Set the gods (tested god to set_val, the others to HELD), make the hero active, take one inn rest."""
    for g in GODS:
        _call(s, "debug_set_watcher_score", hid, g, set_val if g == god else HELD)
    active_ok, _ = _call(s, "switch_character", hid)
    m.apply_active()
    before = m._hero_now()
    off = m._log_offset()
    rested_ok, raw_r = _call(s, "inn_rest", hid)
    rested = rested_ok and m._flag(raw_r)
    yield 1.0
    after = m._hero_now()
    acts, judges, notes = _window(off)
    _, raw_t = _call(s, "debug_hero_numbers", hid)
    _, raw_c = _call(s, "debug_hero_numbers", ctrl)
    return {
        "god": god, "set": set_val, "active_ok": active_ok, "rested": rested,
        "day_before": before.get("day") if before else None,
        "day_after": after.get("day") if after else None,
        "acts": acts, "judges": judges, "notes": notes,
        "kv_t": _kv(_out(raw_t)), "kv_c": _kv(_out(raw_c)),
    }


def _consistency(rec):
    problems = []
    kv_t, kv_c = rec["kv_t"], rec["kv_c"]
    b, a = rec["day_before"], rec["day_after"]
    acts, judges = rec["acts"], rec["judges"]
    if not rec["rested"] or b is None or a is None or a != b + 1:
        problems.append("rest did not advance one day (%s -> %s)" % (b, a))
    if not rec["active_ok"]:
        problems.append("switch_character failed")
    if "hero" not in kv_t:
        problems.append("test hero readout missing")
    if "hero" not in kv_c:
        problems.append("control readout missing")

    loot_sum = sum(x["loot"] for x in acts)
    if _int(kv_t, "loot_bias") != loot_sum:
        problems.append("loot_bias %s != acts sum %d" % (_g(kv_t, "loot_bias"), loot_sum))
    for c in CHECKS:
        exp = sum(x["check_v"] for x in acts if x["check"] == c)
        if _int(kv_t, "check_" + c) != exp:
            problems.append("check_%s %s != acts sum %d" % (c, _g(kv_t, "check_" + c), exp))
    for k in STAT_KEYS:
        exp = sum(x["stat_v"] for x in acts if x["stat"] == k)
        if _int(kv_t, "stat_" + k) != exp:
            problems.append("stat_%s %s != acts sum %d" % (k, _g(kv_t, "stat_" + k), exp))

    for key in ["loot_bias"] + ["check_" + c for c in CHECKS] + ["stat_" + k for k in STAT_KEYS]:
        if _int(kv_c, key) not in (0, None):
            problems.append("control %s = %s (expected 0)" % (key, _g(kv_c, key)))

    for g in GODS:
        want = rec["set"] if g == rec["god"] else HELD
        j = judges.get(g)
        if j is None:
            problems.append("no judge line for %s" % g)
        elif j["a"] != want:
            problems.append("%s judged from %d, set %d" % (g, j["a"], want))

    parts = ["day %s->%s" % (b, a)]
    parts.append("judged " + " ".join(
        ("%s %d->%d" % (g, judges[g]["a"], judges[g]["b"])) if g in judges else ("%s none" % g) for g in GODS))
    parts.append("acts: " + _acts_text(acts))
    parts.append("test loot %s chk h%s n%s s%s stat str%s int%s wis%s con%s cha%s dex%s" % (
        _g(kv_t, "loot_bias"), _g(kv_t, "check_haggling"), _g(kv_t, "check_negotiation"),
        _g(kv_t, "check_searching"), _g(kv_t, "stat_str"), _g(kv_t, "stat_int"), _g(kv_t, "stat_wis"),
        _g(kv_t, "stat_con"), _g(kv_t, "stat_cha"), _g(kv_t, "stat_dex")))
    parts.append("hit_mon_1 %s haggle %s peace %s search1 %s" % (
        _g(kv_t, "hit_vs_mon_1"), _g(kv_t, "haggle"), _g(kv_t, "peace_mon_1_chance"),
        _g(kv_t, "search_difficulty_1")))
    parts.append("control loot %s chk h%s n%s s%s hit_mon_1 %s haggle %s" % (
        _g(kv_c, "loot_bias"), _g(kv_c, "check_haggling"), _g(kv_c, "check_negotiation"),
        _g(kv_c, "check_searching"), _g(kv_c, "hit_vs_mon_1"), _g(kv_c, "haggle")))
    if rec["notes"]:
        parts.append("notes: " + " | ".join(rec["notes"]))
    if problems:
        parts.append("PROBLEMS: " + "; ".join(problems))
    return not problems, " ; ".join(parts)


# ---------- the shifts for one god and one phase ----------

def _shift(god, phase, sign, recs, amounts):
    if sign < 0:
        allowed = DIS
        loot_id, chk_id, stat_id = "loot_bias_down", "check_bonus_down", "stat_bonus_down"
    else:
        allowed = FAV
        loot_id, chk_id, stat_id = "loot_bias_up", "check_bonus_up", "stat_bonus_up"
    problems, seen = [], []
    for rec in recs:
        k = rec["k"]
        mine = [x for x in rec["acts"] if x["god"] == god]
        if not mine:
            seen.append("none")
            problems.append("rest %d: %s had no act (%s)" % (k, god, "; ".join(rec["notes"]) or "no note"))
            continue
        if len(mine) > 1:
            problems.append("rest %d: %s has %d act lines" % (k, god, len(mine)))
        x = mine[0]
        act = x["action"]
        seen.append(act)
        if act not in allowed:
            problems.append("rest %d: %s is not in the %s list" % (k, act, phase))
            continue
        want_loot = amounts[loot_id] if act == loot_id else 0
        want_chk = amounts[chk_id] if act == chk_id else 0
        want_stat = amounts[stat_id] if act == stat_id else 0
        if x["loot"] != want_loot:
            problems.append("rest %d: loot %+d, want %+d" % (k, x["loot"], want_loot))
        if want_chk:
            if x["check"] not in CHECKS or x["check_v"] != want_chk:
                problems.append("rest %d: check %s %+d, want a check at %+d" % (k, x["check"], x["check_v"], want_chk))
        elif x["check_v"] != 0:
            problems.append("rest %d: check %+d on a non-check act" % (k, x["check_v"]))
        if want_stat:
            if x["stat"] != _stat_of(god) or x["stat_v"] != want_stat:
                problems.append("rest %d: stat %s %+d, want %s %+d" % (k, x["stat"], x["stat_v"], _stat_of(god), want_stat))
        elif x["stat_v"] != 0:
            problems.append("rest %d: stat %+d on a non-stat act" % (k, x["stat_v"]))
    missing = [a for a in allowed if a not in seen]
    if missing:
        problems.append("not all shifts seen, missing " + ", ".join(missing))
    return problems, seen


_STAT_OF = {}


def _stat_of(god):
    return _STAT_OF.get(god, "?")


def _signs(god, recs):
    """Every nonzero value of the god's acts must show its sign in the log line (%+d)."""
    problems, negs, poss = [], 0, 0
    for rec in recs:
        for x in rec["acts"]:
            if x["god"] != god:
                continue
            k = rec["k"]
            if x["loot"]:
                negs += x["loot"] < 0
                poss += x["loot"] > 0
                if ("loot %+d" % x["loot"]) not in x["raw"]:
                    problems.append("rest %d: loot %+d not shown with sign" % (k, x["loot"]))
            if x["check_v"]:
                negs += x["check_v"] < 0
                poss += x["check_v"] > 0
                if ("check %s %+d" % (x["check"], x["check_v"])) not in x["raw"]:
                    problems.append("rest %d: check %+d not shown with sign" % (k, x["check_v"]))
            if x["stat_v"]:
                negs += x["stat_v"] < 0
                poss += x["stat_v"] > 0
                if ("stat %s %+d" % (x["stat"], x["stat_v"])) not in x["raw"]:
                    problems.append("rest %d: stat %+d not shown with sign" % (k, x["stat_v"]))
    return problems, negs, poss


# ---------- drops ----------

def _drops(s, hid, mons, mon, bias, seed):
    spec = mons[mon]
    d = spec["drops"]
    gp = _clamp(int(d["gold_pct"]) + bias, 0, 100) / 100.0
    ip = _clamp(int(d["item_pct"]) + bias, 0, 100) / 100.0
    own = {it["id"]: int(it["w"]) for it in d["items"]}
    wsum = float(sum(own.values()))
    gmin, gmax = int(d["gold_min"]), int(d["gold_max"])
    n = DROP_N

    before = m._hero_now()
    ok, raw = _call(s, "debug_roll_drops", hid, mon, n, bias, seed)
    after = m._hero_now()
    kv = _kv(_out(raw)) if ok else {}

    golds, items = {}, {}
    for k, v in kv.items():
        if re.fullmatch(r"gold_\d+", k):
            golds[int(k[5:])] = int(v)
        elif k.startswith("item_"):
            items[k[5:]] = int(v)
    gr = _int(kv, "gold_rolls")
    gt = _int(kv, "gold_total")
    nn = _int(kv, "none")
    total_items = sum(items.values())

    problems = []
    if not ok or kv.get("hero_found") != "1":
        problems.append("debug_roll_drops failed or hero not found")
    if kv.get("monster") != mon or _int(kv, "times") != n or _int(kv, "bias") != bias:
        problems.append("echo mismatch (monster/times/bias)")
    if gr is None or gt is None or nn is None:
        problems.append("missing count lines")
        return False, "%s: no counts (%s)" % (mon, _out(raw)[:80]), problems
    if nn + total_items != n:
        problems.append("none %d + items %d != %d" % (nn, total_items, n))
    stray = sorted(k for k in items if k not in own)
    if stray:
        problems.append("items not in %s's list: %s" % (mon, ", ".join(stray)))
    badamt = sorted(a for a in golds if a < gmin or a > gmax)
    if badamt:
        problems.append("gold amounts outside %d..%d: %s" % (gmin, gmax, badamt))
    if sum(golds.values()) != gr:
        problems.append("gold amounts sum %d != gold_rolls %d" % (sum(golds.values()), gr))
    if sum(a * c for a, c in golds.items()) != gt:
        problems.append("gold total %d != amounts x counts" % gt)

    eg = n * gp
    sg = math.sqrt(n * gp * (1 - gp))
    if abs(gr - eg) > SIGMA * sg:
        problems.append("gold_rolls %d outside %.0f +- %.0f" % (gr, eg, SIGMA * sg))
    ei = n * ip
    si = math.sqrt(n * ip * (1 - ip))
    if abs(total_items - ei) > SIGMA * si:
        problems.append("item total %d outside %.0f +- %.0f" % (total_items, ei, SIGMA * si))
    per_item = []
    for iid, w in own.items():
        q = w / wsum
        exp = total_items * q
        sd = math.sqrt(total_items * q * (1 - q)) if total_items > 0 else 0.0
        c = items.get(iid, 0)
        per_item.append("%s %d (exp %.0f)" % (iid, c, exp))
        if abs(c - exp) > SIGMA * sd:
            problems.append("%s %d outside %.0f +- %.0f" % (iid, c, exp, SIGMA * sd))
    namt = gmax - gmin + 1
    per_amt = []
    for a in range(gmin, gmax + 1):
        c = golds.get(a, 0)
        exp = gr / float(namt)
        sd = math.sqrt(gr * (1.0 / namt) * (1 - 1.0 / namt))
        per_amt.append("%d:%d" % (a, c))
        if abs(c - exp) > SIGMA * sd:
            problems.append("gold %d count %d outside %.0f +- %.0f" % (a, c, exp, SIGMA * sd))

    hero_same = bool(before and after and before.get("gold") == after.get("gold")
                     and before.get("pack") == after.get("pack"))
    if not hero_same:
        problems.append("hero gold or pack changed")

    text = ("%s bias %+d n %d seed %d: gold_rolls %d (exp %.0f, sd %.1f); gold %s; item_total %d (exp %.0f, sd %.1f); "
            "items %s; none %d; hero gold/pack unchanged %s"
            % (mon, bias, n, seed, gr, eg, sg, " ".join(per_amt), total_items, ei, si,
               ", ".join(per_item), nn, "yes" if hero_same else "NO"))
    return not problems, text, problems


# ---------- the run ----------

def main_steps():
    yield from m.start_hero("warrior", "Brann")
    s = m.store()
    hid = m.HERO["id"]
    if s is None or not m._valid_id(hid):
        m.say("setup hero", "FAIL", "no store or no hero")
        return

    amounts, src = _amounts()
    m.say("setup amounts", "PASS" if src.startswith("watchers") else "FAIL",
          "%s: %s" % (src, ", ".join("%s %+d" % (k, v) for k, v in sorted(amounts.items()))))

    # Control hero: same game, never made active during the rests, gods all at 50.
    ok_c, raw_c = _call(s, "new_character", "Control", "f", m._look(), unreal.DDAlign.NEUTRAL,
                        "warrior", m._stats("warrior"), "human")
    ctrl = _out(raw_c) if ok_c else ""
    if not ok_c or not m._valid_id(ctrl):
        m.say("control hero", "FAIL", "new_character failed: %s" % str(raw_c)[:120])
        return
    for g in GODS:
        _call(s, "debug_set_watcher_score", ctrl, g, HELD)
    _call(s, "switch_character", hid)
    m.apply_active()
    m.say("control hero", "PASS", "control %s created, gods at %d, never active during rests" % (ctrl, HELD))

    for god, mon, stat_key in TESTS:
        _STAT_OF[god] = stat_key
        for phase, set_val, sign in PHASES:
            recs = []
            for k in range(1, REST_COUNT + 1):
                rec = yield from _rest(s, hid, ctrl, god, set_val)
                rec["k"] = k
                recs.append(rec)
                ok, text = _consistency(rec)
                m.say("%s %s rest %d" % (god, phase, k), "PASS" if ok else "FAIL", text)

            problems, seen = _shift(god, phase, sign, recs, amounts)
            m.say("%s %s shifts" % (god, phase), "PASS" if not problems else "FAIL",
                  "acts at rests %s; %s" % (", ".join(seen), "; ".join(problems) if problems else
                                            "all shifts at their stand-in amounts, each gone after the next rest"))

            sprobs, negs, poss = _signs(god, recs)
            sign_ok = not sprobs and ((negs > 0) if sign < 0 else (poss > 0))
            m.say("%s %s signs" % (god, phase), "PASS" if sign_ok else "FAIL",
                  "negative values %d, positive values %d; %s" % (
                      negs, poss, "; ".join(sprobs) if sprobs else "every nonzero value shown with its sign"))

    for i, (mon, bias) in enumerate(DROP_CASES):
        ok, text, problems = _drops(s, hid, _monsters(), mon, bias, DROP_SEED + i)
        m.say("drops %s bias %+d" % (mon, bias), "PASS" if ok else "FAIL",
              text if ok else text + " | PROBLEMS: " + "; ".join(problems))


m.run(main_steps, limit=1500.0, results=RESULTS)
