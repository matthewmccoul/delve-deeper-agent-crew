version: v1 (PROPOSAL)
task: T008 (piece: day)
author: development-systems-designer
status: PROPOSAL. Nothing here is an approved rule until the user approves it.
inputs read: 08_Final_GDD_Extracted.txt (Scope; 02 Game Mechanics, all sections; Runtime AI: Daily Relationships; Coordination and Human Review); work/T008/briefs/T008-sys-day.md; work_order.md; rules.json; watchers.json; DDRules.h / DDRules.cpp; DDGameStore_World.cpp (AdvanceDay, InnRest, ChooseWait); DDGameStore_Play.cpp (AddDeed, pending levels).
evidence: STATIC (inspection of files and code). SIMULATED for the worked examples (reasoned, not run). Nothing run in Unreal or Python.
machine copy: work/T008/design/day_rules.json (same numbers).

## 0. The day, in order

When the calendar advances by one or more days (a rest attempt, or Wait after death), this order applies, once per advance:

1. Resolve the rest, if it was a rest: good rest or ambush (sections 1 and 2). A Wait has no rest step.
2. Advance the calendar by the day count (1 for rest; 6 + d6 for Wait).
3. Bring home any body whose return day has come (existing AdvanceDay behaviour).
4. Encounter rates: first recover suppressed odds (section 4), then add suppression for this interval's recorded kills.
5. Ask the seven watchers, once each, for this interval (section 5). Validate the score, then apply the stand-in or AI score by the fixed rules.
6. Write the day log line (reason: "inn rest", "ambushed rest", "wait") and save.

Rule: a day advance never runs the watchers twice for the same interval. A Wait is one interval, however long.

## 1. Rest in town (inn)  [APPROVED by user override 2026-12-23 for the heal; rest otherwise PROPOSAL]

Rule: A town rest costs no gold, heals to full hit points, takes one day, applies any pending levels, lifts the XP cap, and gives one skill point per level gained (spent by the player on any stat up to the race maximum).
Numbers: cost 0 gold; heal = full; days = 1; skill points per level = 1; XP cap lifted: yes.
Town rest never fails (GDD: "Rest in town always succeeds").
Worked example (checkable): Warrior, level 1, 499 XP, HP 12/16 (class 14 plus CON 14 modifier +2), CON 14. Rest in town. Result: level 2 (max HP becomes 20 + 2 = 22); HP 22/22 (full heal); 1 skill point to spend; XP still 499 (now counts toward level 3 at 500); XP cap lifted. Day +1. The seven watchers are asked once.

## 2. Rest in the dungeon (safe, or broken by an ambush)

Rule: A dungeon rest takes one day. An ambush may break it. A good rest heals 10 + Constitution hit points (up to max), restores fatigue, applies pending levels, lifts the XP cap, and gives skill points. A broken rest gives none of those, but the day still advances and the seven watchers are still asked.
Numbers:
- Ambush chance: 25 percent per dungeon rest (PROPOSAL; not in rules.json yet). Town rest never ambushes.
- Good rest heal: 10 + CON stat value (GDD says "10 + Constitution"; read as the stat value, not the modifier. QUESTION, see section 7).
- Fatigue restored: amount TBD (GDD names it; no value exists yet).
- Ambush effect (PROPOSAL): combat starts at once against one monster group drawn from the local table. No free heal. The rest is marked "ambushed" in the log.
Worked example (checkable): Mage, level 2 (class 13 plus CON 12 modifier +1 = max 14), CON 12, HP 2/14, no pending level. Dungeon rest, roll 1-25 (ambush). Result: no heal (still 2/14); no level; XP cap stays; day +1; combat begins. Second rest, roll 26-100 (safe). Result: heal 10 + 12 = 22, capped at max: HP 14/14; day +1. With a pending level, it would also apply and lift the XP cap.

## 3. Wait after death

Rule: Choosing Wait takes one calendar advance of 6 + d6 days (floor 1: 7 to 12 days). The body returns on that day. One interval, one set of seven assessments, for the whole wait.
Numbers: base 6; roll d6 (rules.json: wait_days_base 6, wait_days_roll 6). Days are random per death.
Worked example (checkable): Thief dies on day 20. Roll 4. Wait days = 10. Body ready on day 30. Day advances from 20 to 30 in one step; the seven watchers are asked once for the 10-day interval; the body is returned to the active set at day 30.

## 4. Fewer monsters after many kills

Rule: At each day advance, kills recorded since the last advance reduce the spawn odds of that monster type (and alignment, where the group has one) in that area. Suppressed odds recover by a percentage of the remaining gap each day. A visit alone neither reduces odds nor stops recovery.
Numbers (PROPOSAL; GDD leaves amounts TBD):
- Suppression per kill: 10 percent of spawn odds per kill, capped at 30 percent per type per interval.
- Total suppression cap per type: 60 percent.
- Recovery: 20 percent of current suppression per day (rules.json respawn.pct_per_day = 20; read as "of the remaining suppression").
Worked example (checkable): Two orc kills in the Mine Entry on day 5 (interval ends on day 6). Suppression for orcs there = 20 percent. Day 7 (no kills): 20 × 0.8 = 16 percent. Day 8: 12.8 percent. Visiting without killing does not change these numbers.
(Respawn of the dead monsters at their original spot with full hit points is the existing respawn rule in rules.json; unchanged here.)

## 5. When the seven watchers are asked

Rule: After every day advance (a rest attempt, good or broken, or a Wait), all seven watchers are asked in one batch, each about the active character only: three NPCs, three gods, and the bandit faction. The boss is part of the faction and has no separate call.
Numbers: score 0 to 100 (0 to 19 hostile, 20 to 39 threatening, 40 to 59 neutral, 60 to 79 friendly, 80 to 100 allied; GDD fixed). Timeout 15 seconds, one retry (GDD). If a call fails, the old score stands (PROPOSAL).
Stand-in (until the lead integrates the AI): Hobb Teague's rule is in watchers.json (T007-ai-hobb): score_next = clamp(score_prev + clamp(sum of capped deed points + absent penalty, -15, +15), 0, 100). The other six watchers have no profile yet (see section 7).
Worked example (checkable): Hobb at 45 (neutral). The adventurer gave coin twice in the interval (+3; one coin a day counts, so +3 once) and was absent 3 days without greeting (-1). Sum = +3 (being away does not lower a score that is at its start). Score = 48, which is still neutral.
Faction triggers (PROPOSAL; GDD 285 names attack, robbery and repeated offence): robbing or repeatedly offending the bandits is judged at night with the other deeds, here, not in the talk rules (talk-rules.md). No numbers yet.

## 6. Register

| Item | Status |
|---|---|
| Town rest heal full, free, one day | APPROVED (user override 2026-12-23, plan.md) |
| Town rest: pending levels, XP cap lift, skill point | GDD fact (applied) |
| Dungeon rest heal 10 + CON, fatigue, levels, cap | GDD fact; number and fatigue value TBD |
| Ambush chance 25 percent; ambush effect | PROPOSAL |
| Wait 6 + d6 | PROPOSAL (rules.json) |
| Suppression 10 percent per kill, cap 30 and 60; recovery 20 percent | PROPOSAL |
| Seven watchers asked once per advance; score bands | GDD fact |
| Hobb stand-in rule | PROPOSAL (watchers.json, T007) |
| Failed watcher call keeps old score | PROPOSAL |

## 7. Open questions

1. Constitution in "10 + Constitution": stat value (our read) or modifier? (Systems Designer decides with the user.)
2. Fatigue: what it is, its number and what it does. TBD.
3. Ambush: what the monster group is, and whether it strikes first. TBD.
4. Suppression: confirm the amounts and whether recovery is percent of the gap. TBD.
5. Watchers: two more NPCs, three gods and the faction have no profiles or deed rules yet. Narrative Designer to supply. Gods' effect is TBD by the GDD.
6. Multi-model failure (all five fail): the GDD leaves it to the team. TBD.

## 8. Review requests

- Software Engineer: rest order (section 0) and the inn and dungeon numbers.
- AI Integration Engineer: section 5 and the deed rules for the seven watchers.
- Narrative Designer: profiles for the other six watchers.

REVIEW: pending (not yet reviewed).
