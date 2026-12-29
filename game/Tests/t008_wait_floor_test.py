"""t008_wait_floor_test.py: T008 piece sw-wait-floor-2 (the day-of-death fix in DDWatchers.cpp JudgeOne).

One short run with no walking between the steps that matter:

  1. Warrior Brann. Hobb Teague's score is raised to 60 (his start is 45, so 15 above it).
  2. A coin is given to Hobb on the day of death. No greeting that day, so the deed is the only
     Hobb move since the last night (a greeting would reset the absence count).
  3. A monster kills Brann (the hero does not swing). The death page picture is taken.
  4. choose_wait: the hero waits. The wait length (OutDays) must be 7 to 12.
  5. The editor log must show Hobb's judging line with the length told ("away N days") and
     the absence term: "absence -3" for 10 or more days, "absence -2" for 7 to 9 days.
  6. A separate new game (Sela): one night at the inn. The day must go up by exactly 1, and no
     judging line may say "away" (a night is one day; the away line is for longer waits).

Limits: the wait's length is random (6 + d6), so the expected absence term is set from the
length it rolled. Only Hobb is read in the log. Rows go to
Saved/Screenshots/T008/t008_wait_floor_test_results.txt.

Run from the crew folder:
    orchestration/unreal_test.sh t008_wait_floor_test.py
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

KILL_LIMIT = 60.0        # seconds a monster has to kill the hero (as in t008_after_death_test.py)
DEATH_PAGE_WAIT = 2.6    # the death page opens about 2.1 s after death (DDBodies.cpp)
HOBB_ID = "hobb"
HOBB_SET = 60            # Hobb's start score is 45; this is 15 above it
MIN_DAYS, MAX_DAYS = 7, 12


def heal():
    """Setup before a step: heal the store's current hero to full."""
    if m._hero_now() is None:
        return None
    m.call(m.store(), "heal_character", m.HERO["id"], 99)
    return True


def creature_fallen(c):
    """True if the creature is down. IsMonsterDead takes the SPOT id (get_spot_id), not the model id."""
    if m.ret(m.call(c, "is_dead")) is True:
        return True
    spot = m.ret(m.call(c, "get_spot_id"))
    return spot is not None and m.ret(m.call(m.store(), "is_monster_dead", spot)) is True


def alive_monsters():
    return [c for c in m.find_all("DDSceneCreature") if not creature_fallen(c)]


def kill_hero(label):
    """Let the nearest living monster kill the active hero. The hero does not swing."""
    mons = alive_monsters()
    if not mons:
        m.say("%s: monster kills hero" % label, "FAIL", "no living creature to kill the hero")
        return False
    mon = m.nearest(mons, m.pawn().get_actor_location())
    m.stand_at(mon, 150.0)
    waited = 0.0
    hp = None
    while waited < KILL_LIMIT:
        hp = (m._hero_now() or {}).get("hp")
        if hp is not None and hp <= 0:
            break
        yield 0.25
        waited += 0.25
    dead = hp is not None and hp <= 0
    m.say("%s: monster kills hero" % label, "PASS" if dead else "FAIL",
          "hp=%s after %.1f s, monster %s" % (hp, waited, m._monster_id(mon)))
    return dead


def out_value(raw):
    """Out-parameter results come back as a tuple; the out value is last (see t007_play3_test.py)."""
    return raw[-1] if isinstance(raw, tuple) and raw else raw


def expected_absence(days):
    """The rule as the team decided it: 10 or more days -3, 7 to 9 days -2 (DDWatchersAll.cpp)."""
    return 3 if days >= 10 else 2


def hobb_lines_since(off):
    return [l for l in m._log_since(off, "STAND-IN") if HOBB_ID in l.lower()]


def day_now():
    return (m._hero_now() or {}).get("day")


def main_steps():
    # 1. Brann; Hobb raised to 60.
    yield from m.start_hero("warrior", "Brann")
    yield from m.read_hero()
    hid = m.HERO["id"]
    heal()
    ok_set, msg_set = m.call(m.store(), "debug_set_watcher_score", hid, HOBB_ID, HOBB_SET)
    m.say("hobb raised to %d" % HOBB_SET, "PASS" if ok_set else "FAIL",
          "debug_set_watcher_score %s -> %s" % (HOBB_ID, msg_set))
    day_death = day_now()

    # 2. A coin to Hobb on the death day, no greeting first. The coin option is its own subject.
    heal()
    ok_coin = yield from m.talk("Hobb", "Give him a coin")
    m.say("coin to Hobb on the death day", "PASS" if ok_coin else "FAIL",
          "day %s; coin option only (no 'Talk to Hobb' that day)" % day_death)

    # 3. The death.
    heal()
    yield from m.go_down()
    yield 2.0
    dead = yield from kill_hero("wait death")
    if not dead:
        return
    yield DEATH_PAGE_WAIT
    yield from m.take_picture("wait_death_page")

    # 4. Wait.
    off = m._log_offset()
    ok_wait, raw = m.call(m.store(), "choose_wait", hid)
    days = out_value(raw) if ok_wait else None
    good_len = isinstance(days, int) and MIN_DAYS <= days <= MAX_DAYS
    m.say("wait length", "PASS" if good_len else "FAIL", "choose_wait ok=%s OutDays=%s" % (ok_wait, days))
    yield 2.0
    day_after = day_now()
    m.say("wait advanced the day by the length", "PASS" if (good_len and day_after is not None and day_after - (day_death or 0) == days) else "FAIL",
          "day %s -> %s (wait %s)" % (day_death, day_after, days))

    # 5. The judging line for Hobb: the length told, and the absence term.
    lines = hobb_lines_since(off)
    if not lines or not good_len:
        m.say("hobb judged with the length", "FAIL", "no Hobb judging line after the wait (lines=%d)" % len(lines))
    else:
        line = lines[-1]
        want = "absence -%d" % expected_absence(days)
        told = "away %d days" % days
        m.say("hobb judged: %s" % want, "PASS" if want in line else "FAIL", line[-400:])
        m.say("hobb judged: %s" % told, "PASS" if told in line else "FAIL", "log line says away %d days" % days)

    # 6. A night at the inn is one day: a new game (Sela), one rest.
    yield from m.start_hero("warrior", "Sela")
    yield 2.0
    d0 = day_now()
    off2 = m._log_offset()
    yield from m.rest_at_inn()
    yield 2.0
    d1 = day_now()
    m.say("inn night is one day", "PASS" if (d0 is not None and d1 == d0 + 1) else "FAIL", "day %s -> %s" % (d0, d1))
    away = [l for l in m._log_since(off2, "STAND-IN") if "away " in l]
    m.say("inn night: no away line", "PASS" if not away else "FAIL",
          "away lines after one night: %d" % len(away))


m.run(main_steps, limit=1200.0, level="/Game/Maps/TownLevel", results="t008_wait_floor_test_results.txt")
