"""t008_healer_heal_test.py: paid healing at the healer (T008 paid healing, healer-rules.md section 4).

Price: talk_rules.json healer.heal_all_afflictions_gold (base 5, per_level 3) on the highest held class level.
A level-1 warrior pays 8 gold. Each step is checked from the store; the healer's own "DDEVENT healer" log lines are
kept as evidence in the rows.
  1. Brann (warrior, level 1) starts in town with 20 gold and full hit points.
  2. Brann takes 3 damage. Ask the healer for healing ("Ask for healing").
     Expect: 8 gold paid (20 -> 12), hit points back to the full value, the day unchanged.
  3. Brann is at full hit points and asks again. Expect: no charge (12 stays 12), hit points unchanged.
  4. Brann takes 3 damage again and has no gold. Ask again. Expect: nothing done, hit points stay down, gold stays 0.
Rows go to Saved/Screenshots/T008/t008_healer_heal_test_results.txt.
"""
import os
import sys
import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m

PRICE_LEVEL1 = 8  # 5 + 3 x level 1 (talk_rules.json healer.heal_all_afflictions_gold)
START_GOLD = 20   # a new character's gold (rules.md line 99; DDRules.h StartGold)
HURT = 3          # hit points taken in each hurt step


def gold_hp_day():
    h = m._hero_now() or {}
    return h.get("gold"), h.get("hp"), h.get("day"), h.get("level")


def healer_lines(off):
    return m._log_since(off, "DDEVENT healer")


def main_steps():
    yield from m.start_hero("warrior", "Brann")
    brann = str(m.HERO["id"])
    yield 1.0

    # 0. Start: level 1, full hit points, START_GOLD gold.
    g, hp_full, day0, lvl = gold_hp_day()
    if (g or 0) != START_GOLD:
        m.call(m.store(), "add_gold", brann, START_GOLD - (g or 0))
        yield 0.5
        g, hp_full, day0, lvl = gold_hp_day()
    m.say("0 start", "PASS" if (g == START_GOLD and lvl == 1) else "FAIL",
          "gold=%s hp=%s day=%s level=%s (wanted gold %d, level 1)" % (g, hp_full, day0, lvl, START_GOLD))

    # 1. Hurt, then ask the healer.
    m.call(m.store(), "damage_character", brann, HURT)
    yield 1.0
    g1, hp1, day1, _ = gold_hp_day()
    m.say("1 hurt", "PASS" if hp1 == (hp_full or 0) - HURT else "FAIL",
          "hp=%s (full %s, took %d)" % (hp1, hp_full, HURT))
    off = m._log_offset()
    yield from m.talk("healer", "Ask for healing")
    yield 2.5
    g2, hp2, day2, _ = gold_hp_day()
    paid = (g1 or 0) - (g2 or 0)
    m.say("2 price at level 1", "PASS" if paid == PRICE_LEVEL1 else "FAIL",
          "gold %s->%s paid %s (wanted %d)" % (g1, g2, paid, PRICE_LEVEL1))
    m.say("2 back to full hit points", "PASS" if hp2 == hp_full else "FAIL",
          "hp %s->%s (full %s)" % (hp1, hp2, hp_full))
    m.say("2 no day passed", "PASS" if day2 == day1 else "FAIL",
          "day %s->%s (wanted unchanged)" % (day1, day2))
    lines = healer_lines(off)
    m.say("2 healer log", "PASS" if any("result=healed" in ln for ln in lines) else "FAIL",
          " | ".join(lines) or "no DDEVENT healer line")
    yield from m.take_picture("healer_healed")

    # 3. Already at full hit points: no charge.
    off = m._log_offset()
    yield from m.talk("healer", "Ask for healing")
    yield 2.5
    g3, hp3, _, _ = gold_hp_day()
    m.say("3 full hit points, no charge", "PASS" if (g3 == g2 and hp3 == hp_full) else "FAIL",
          "gold %s->%s hp=%s (wanted gold unchanged, hp %s)" % (g2, g3, hp3, hp_full))
    lines = healer_lines(off)
    m.say("3 healer log", "PASS" if any("result=nothing_to_heal" in ln for ln in lines) else "FAIL",
          " | ".join(lines) or "no DDEVENT healer line")

    # 4. Hurt with no gold: nothing is done.
    m.call(m.store(), "damage_character", brann, HURT)
    yield 1.0
    if (g3 or 0) > 0:
        m.call(m.store(), "add_gold", brann, -(g3 or 0))
        yield 1.0
    g4, hp4, _, _ = gold_hp_day()
    off = m._log_offset()
    yield from m.talk("healer", "Ask for healing")
    yield 2.5
    g5, hp5, _, _ = gold_hp_day()
    m.say("4 short of gold, nothing done", "PASS" if (hp5 == hp4 and (g5 or 0) == 0 and hp5 < (hp_full or 0)) else "FAIL",
          "gold %s->%s hp %s->%s (wanted hp to stay down, gold 0)" % (g4, g5, hp4, hp5))
    lines = healer_lines(off)
    m.say("4 healer log", "PASS" if any("result=short" in ln for ln in lines) else "FAIL",
          " | ".join(lines) or "no DDEVENT healer line")
    yield from m.take_picture("healer_short_of_gold")


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel", results="t008_healer_heal_test_results.txt")
