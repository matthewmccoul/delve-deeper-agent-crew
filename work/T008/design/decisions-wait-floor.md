version: 1
task: T008
author: development-software-engineer (piece sw-wait-floor, done-list item 9)
status: decided by the team for the demo build (PROPOSAL numbers, rough; see Open)
inputs read: GDD "02 Game Mechanics" (Death and Persistent World State; Systems, Time), "03 AI Architecture", work/T008/design/day-rules.md section 3 and 5, demo_done_list.md item 9
evidence label: STATIC (code and data edited; not built or run at time of writing)

# Decision: the wait after death depends on the floor, and its length reaches the judges

Recorded as the team's decision under the lead's standing authorization (lead, Dec 27: "all 9 questions are to be answered and decided by the team"). This is not the lead's words.

## What is decided
1. Choosing Wait takes one calendar advance of `wait_days_base + d(wait_days_roll)` days on floor 1: 6 + d6 = 7 to 12 days (mean 9.5). This is the GDD's "around ten days on the first floor". Unchanged from day-rules.md section 3.
2. The wait is scaled by floor depth. Each floor deeper than 1 scales both the base and the roll by `death.wait_floor_growth_pct` (PROPOSAL: 100, so each floor deeper doubles the wait). Floor 1 is the multiplier 1.0, so the first floor is exactly 6 + d6.
3. The demo has one floor only (DDDemoDirector: the play world holds one floor). So the floor-dependent part is never reached in play. It is in the code so the later floors use the same rule.
4. The whole wait is ONE advance of the calendar. Its full length (for example 10 days) is passed to the seven watchers in that one judging. The judges' request now carries `DaysAdvanced` (the advance's length) as well as `DaysSinceSeen`. A rest passes its one day.
5. Score behaviour does not change in this piece. The stand-in absence term already reads the days since the watcher last saw the hero, which for a Wait equals its length. `DaysAdvanced` is shown in the reason text ("away N days") only when N > 1.

## Why
- GDD: "Choosing Wait triggers a single daily update for the whole wait, which takes its length into account. A one-day absence and a 30-day absence are both reported."
- Rough is accepted (lead: "sloppy if you have to"). The rule works; the look is not polished.

## Alternatives rejected
- Seven separate daily judgings for a Wait: rejected; the GDD says one update for the whole wait, and the day-rules say one interval.
- A fixed wait with no floor term: rejected; the GDD says the delay depends on floor depth and a roll.

## Open (not decided; for the Systems Designer or the lead)
- The growth figure (100% per floor) is a placeholder. The GDD gives only "around ten days on the first floor" and "years on much deeper future floors". The real per-floor curve is TBD. Floor 2 and later need a number before a second floor is built.
- Whether the Anthropic judging path serialises `DaysAdvanced` into its prompt is NOT done (no prompt builder in the code reads the days fields yet). The stand-in judge is the one that reads it.
