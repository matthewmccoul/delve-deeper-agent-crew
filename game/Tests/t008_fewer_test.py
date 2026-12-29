"""t008_fewer_test.py: T008 piece fewer-monsters. Kills of one kind cut its respawn chance for later days.

Ada (warrior) kills four cave crawlers (mon_1) in the bandit area, through the store's own
ResolveMonsterKill, one spot each (the four first mon_1 spots of area_bandit in the data).
Then: check the kills recorded (dead spots, kill deeds, pending counts). Save slot 1, load it
back, and check the same state. Rest at the inn one day at a time (each rest is one day):
after each day the encounter cut for mon_1 in area_bandit should follow the rule in
rules.json "suppression" (first day: min(per kill x kills, type cap, total cap); then
recovers by the recovery percent of what remains each day), mon_1 in area_upper and
mon_2 in area_bandit stay at zero, and the dead spots plus the respawns always add up to four.
Three days in: save slot 2 and go on two more days; load slot 2 and check the day, the cut
and the dead spots match the save; then rest on until the cut is back under one point.

The expected numbers are read at run time from Plugins/DelveDeeperContent/Content/Data
(rules.json, dungeon_layout.json, floor1_map_16.json). AreaOfSpot is C++ only, so the area of
each spot is worked out here the same way BuildSpotAreas does (figure -> node -> area), and
the area the store records for each kill is checked against it.

Uses the moves in dd_moves.py for the hero, rest, save and load. Run from the crew folder:
    orchestration/unreal_test.sh t008_fewer_test.py
Rows go to t008_fewer_test_results.txt in the Screenshots/T008 folder.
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

KIND = "mon_1"                 # cave crawler
KILL_ID = "kill:mon_1"         # the deed id AddDeed writes for a kill
AREA = "area_bandit"
OTHER_AREA = "area_upper"      # mon_1 here must stay at zero cut
OTHER_KIND = "mon_2"           # ore golem in area_bandit must stay at zero cut
KILLS = 4
TOL = 0.05                     # percent points; the store works in doubles
MAX_ADV = 40                   # safety cap on the days of the run
DATA = os.path.join(unreal.Paths.project_dir(), "Plugins", "DelveDeeperContent", "Content", "Data")


def load_json(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def need(cfg, key):
    v = cfg.get(key)
    if v is None:
        raise KeyError("rules.json suppression has no '%s'" % key)
    return float(v)


def walk_figures(node, out):
    """Collect every object with kind == 'figure' from any depth of the layout json."""
    if isinstance(node, dict):
        if node.get("kind") == "figure":
            out.append(node)
        for v in node.values():
            walk_figures(v, out)
    elif isinstance(node, list):
        for v in node:
            walk_figures(v, out)


def spots_in_area(area, model):
    """Figure ids of the model in the area, in file order (the store's spot id is the figure id)."""
    layout = load_json("dungeon_layout.json")
    nodes = load_json("floor1_map_16.json").get("nodes", [])
    area_of_node = {str(n["id"]): str(n["area"]) for n in nodes if "id" in n and "area" in n}
    figs = []
    walk_figures(layout, figs)
    return [str(f["id"]) for f in figs
            if str(f.get("model")) == model and area_of_node.get(str(f.get("node"))) == area]


def game_now(s):
    return m.ret(m.call(s, "get_current_game"))


def dead_list(s):
    g = game_now(s)
    return list(g.get_editor_property("dead_monsters")) if g is not None else []


def game_day(s):
    g = game_now(s)
    return int(g.get_editor_property("day")) if g is not None else None


def cut_of(s, kind, area):
    v = m.ret(m.call(s, "get_suppression_pct", kind, area))
    return float(v) if v is not None else 0.0


def respawns_now(s):
    return list(m.ret(m.call(s, "get_last_respawns")) or [])


def kill_deeds(s, cid):
    c = m.ret(m.call(s, "get_character", cid))
    if c is None:
        return []
    return [d for d in c.get_editor_property("deeds") if str(d.get_editor_property("id")) == KILL_ID]


def kill_total(s, cid):
    return sum(int(d.get_editor_property("count")) for d in kill_deeds(s, cid))


def pending_total(s, cid):
    return sum(int(d.get_editor_property("pending")) for d in kill_deeds(s, cid))


def dead_at(s, spot):
    return [r for r in dead_list(s) if str(r.get_editor_property("spot_id")) == spot]


def expected_cut(n, first):
    """The cut after n day advances counted from the kills: the first day's cut, then recovery each later day."""
    return 0.0 if n < 1 else first * (RECOVERY_KEEP ** (n - 1))


RECOVERY_KEEP = 1.0   # set in main_steps from rules.json


def snapshot(s, book):
    return {"day": game_day(s), "cut": book["cut"], "dead": book["dead"],
            "respawned": book["respawned"], "adv": book["adv"]}


def heal(s, ada):
    m.call(s, "heal_character", ada, 999)


def advance_once(s, ada, book):
    """Move: one day at the inn, then check the cut, the dead count and the respawns against the rule."""
    heal(m.store(), ada)
    s = m.store()
    rested = yield from m.rest_at_inn()
    yield 0.5
    book["adv"] += 1
    n = book["adv"]
    cut = cut_of(s, KIND, AREA)
    exp = expected_cut(n, book["first"])
    cut_ok = abs(cut - exp) <= TOL
    monotone = n == 1 or cut <= book["cut"] + 1e-6
    resp = respawns_now(s)
    dead_now = len(dead_list(s))
    count_ok = dead_now == book["dead"] - len(resp)
    spots_ok = all(str(r.get_editor_property("area")) == AREA
                   and str(r.get_editor_property("spot_id")) in book["spots"] for r in resp)
    pend = pending_total(s, ada)
    pend_ok = pend == 0
    ok = bool(rested and cut_ok and monotone and count_ok and spots_ok and pend_ok)
    if n == 1:
        other = cut_of(s, OTHER_KIND, AREA)
        other2 = cut_of(s, KIND, OTHER_AREA)
        m.say("other kinds at zero", "PASS" if (other == 0.0 and other2 == 0.0) else "FAIL",
              "%s/%s cut %.2f; %s/%s cut %.2f" % (OTHER_KIND, AREA, other, KIND, OTHER_AREA, other2))
        ok = ok and other == 0.0 and other2 == 0.0
    book["cut"] = cut
    book["dead"] = dead_now
    book["respawned"] += len(resp)
    m.say("advance %d" % n, "PASS" if ok else "FAIL",
          "day %s; cut %.2f (rule %.2f); dead %d; respawned today %d (total %d); pending %d; "
          "counts %s; spots %s" % (game_day(s), cut, exp, dead_now, len(resp), book["respawned"], pend,
                                   "ok" if count_ok else "MISMATCH", "ok" if spots_ok else "MISMATCH"))
    return ok


def main_steps():
    global RECOVERY_KEEP
    rules = load_json("rules.json")
    cfg = rules["suppression"]
    per_kill = need(cfg, "per_kill_pct")
    type_cap = need(cfg, "per_type_interval_cap_pct")
    total_cap = need(cfg, "total_cap_pct")
    recovery = need(cfg, "recovery_pct_of_remaining_per_day")
    RECOVERY_KEEP = 1.0 - recovery / 100.0
    first = min(per_kill * KILLS, type_cap, total_cap)
    m.say("rule", "INFO", "per kill %.0f, type cap %.0f, total cap %.0f, recovery %.0f%% of remaining a day; "
          "first-day cut for %d kills = %.2f" % (per_kill, type_cap, total_cap, recovery, KILLS, first))

    spots = spots_in_area(AREA, KIND)[:KILLS]
    m.say("spots", "PASS" if len(spots) == KILLS else "FAIL",
          "%d %s spots in %s: %s" % (len(spots), KIND, AREA, spots))
    if len(spots) < KILLS:
        return

    yield from m.start_hero("warrior", "Ada")
    ada = m.HERO["id"]
    yield from m.read_hero()
    yield 0.5
    s = m.store()

    # The kills, through the store's own kill function, one spot each, all on day 1.
    pw = m.pawn()
    where = pw.get_actor_location() if pw else unreal.Vector(0.0, 0.0, 0.0)
    for i, spot in enumerate(spots):
        heal(s, ada)
        m.call(s, "resolve_monster_kill", ada, spot, KIND, where)
        yield 0.3
        recs = dead_at(s, spot)
        area_ok = len(recs) == 1 and str(recs[0].get_editor_property("area")) == AREA
        m.say("kill %d" % (i + 1), "PASS" if area_ok else "FAIL",
              "spot %s dead record area %s" % (spot, [str(r.get_editor_property("area")) for r in recs]))

    kills_ok = len(dead_list(s)) == KILLS and kill_total(s, ada) == KILLS and pending_total(s, ada) == KILLS
    deed_areas = sorted(set(str(d.get_editor_property("area")) for d in kill_deeds(s, ada)))
    m.say("kills recorded", "PASS" if kills_ok else "FAIL",
          "dead %d, kill deeds %d, pending %d, areas %s"
          % (len(dead_list(s)), kill_total(s, ada), pending_total(s, ada), deed_areas))

    book = {"adv": 0, "cut": 0.0, "dead": KILLS, "respawned": 0, "first": first, "spots": set(spots)}

    # Save slot 1 with the kills in it, load it back: the same kills, pending counts and zero cut.
    yield from m.save_game(1)
    loaded = yield from m.load_game(1)
    s = m.store()
    back_ok = (loaded and len(dead_list(s)) == KILLS and pending_total(s, ada) == KILLS
               and cut_of(s, KIND, AREA) == 0.0)
    m.say("load before first day", "PASS" if back_ok else "FAIL",
          "loaded %s; dead %d; pending %d; cut %.2f"
          % (loaded, len(dead_list(s)), pending_total(s, ada), cut_of(s, KIND, AREA)))

    # Days 1 to 3, then save slot 2 and two more days, then load slot 2 and check it went back.
    for _ in range(3):
        yield from advance_once(s, ada, book)
    snap = snapshot(m.store(), book)
    m.say("snapshot", "INFO", "day %s, cut %.2f, dead %d, respawned %d, after %d days"
          % (snap["day"], snap["cut"], snap["dead"], snap["respawned"], snap["adv"]))
    yield from m.save_game(2)
    for _ in range(2):
        yield from advance_once(m.store(), ada, book)
    loaded = yield from m.load_game(2)
    s = m.store()
    same = (loaded and game_day(s) == snap["day"] and abs(cut_of(s, KIND, AREA) - snap["cut"]) <= TOL
            and len(dead_list(s)) == snap["dead"])
    m.say("load slot 2", "PASS" if same else "FAIL",
          "loaded %s; day %s (saved %s); cut %.2f (saved %.2f); dead %d (saved %d)"
          % (loaded, game_day(s), snap["day"], cut_of(s, KIND, AREA), snap["cut"],
             len(dead_list(s)), snap["dead"]))
    book["adv"] = snap["adv"]
    book["cut"] = snap["cut"]
    book["dead"] = snap["dead"]
    book["respawned"] = snap["respawned"]

    # Keep resting until the cut is back under one point (the numbers return).
    while book["cut"] >= 1.0 and book["adv"] < MAX_ADV:
        yield from advance_once(m.store(), ada, book)

    s = m.store()
    back = book["cut"] < 1.0
    m.say("numbers return", "PASS" if back else "FAIL",
          "after %d days the %s cut in %s is %.2f" % (book["adv"], KIND, AREA, cut_of(s, KIND, AREA)))
    total_ok = len(dead_list(s)) + book["respawned"] == KILLS
    m.say("all four accounted for", "PASS" if total_ok else "FAIL",
          "dead %d + respawned %d = %d (kills %d)"
          % (len(dead_list(s)), book["respawned"], len(dead_list(s)) + book["respawned"], KILLS))
    m.say("some came back", "PASS" if book["respawned"] >= 1 else "FAIL",
          "respawns over the run: %d" % book["respawned"])


m.run(main_steps, limit=1500.0, level="/Game/Maps/TownLevel")
