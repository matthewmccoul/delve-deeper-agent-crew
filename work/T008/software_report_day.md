version: 0.1
task: T008
piece: day (Hobb, day gate and watchers join)
author: development-software-engineer (T008-sw-hobb)
status: PARTIAL. Scan and join plan only. No game code written, nothing built, nothing run.
inputs read: work/T008/briefs/T008-sw-hobb.md; work/T008/fact_finding/consult-systems-designer.1-ctp.md (Conclusion);
  work/T007/fact_finding/ctp-hobb.md (The answers together, points 1-17); work/T007/parts_in/DDWatchers.h (full);
  work/T007/parts_in/JOIN_hobb.md (full); DDGameStore_World.cpp lines 136-195 (AdvanceDay); grep of AdvanceDay( callers.
  NOT read this run: DDWatchers.cpp (25 KB), work/T008/design/day-rules.md, DDGameStore.cpp, DDTalker.cpp.
evidence: STATIC (read and grep only).

## What this run found (day path, as it is in the project today)

1. AdvanceDay is at DDGameStore_World.cpp:140-189. It takes (Days, Reason), adds Days to Game.Day once, rolls monster
   respawns per day, logs the day, brings home due bodies, then MarkChanged(true) at line 186. It is already one call
   per passing, so a Wait of N days is one call with Days = N. Good: the "one update for a whole Wait" rule fits here.
2. Callers (grep of "AdvanceDay("): DDGameStore_World.cpp:217 AdvanceDay(Tune.InnDays, "inn rest") and
   DDGameStore_World.cpp:239 AdvanceDay(OutDays, "wait"). Only these two. A dungeon rest does NOT call AdvanceDay
   in the code grepped. The brief says dungeon rest also goes through the day: this is a GAP, not yet found where
   the dungeon rest lives (next step: grep "Rest" in DDGameStore*.cpp and the dungeon rest caller).
3. The ambush split is not in AdvanceDay. A good rest and an ambushed rest both reach the day only through their
   callers. Which caller decides "good" or "ambushed", and whether the watchers run after an ambush, is not yet read.
   GDD: both successful and ambushed rests advance the day and trigger the assessments; only a successful rest grants
   recovery. So the assessment call must sit in the day, and the recovery grant stays in the rest caller.
4. The watchers join is NOT applied. work/T007/parts_in/JOIN_hobb.md section 4a gives the exact hook: after the loop
   that ends near DDGameStore_World.cpp:184 and before MarkChanged(true) at line 186, call
   DDWatchers::AssessAll(*Hero, Game.Day) for ActiveCharacter(). The join file also lists the header, save and load
   lines (sections 1-3) and the deed callers (sections 5-6). None is in the project yet.
5. Once-per-day mark: DDWatchers.h says AssessAll skips a watcher already updated for Day (LastDay). That is the
   "load never judges twice" mark, but its body is in DDWatchers.cpp, which was not read this run, so it is
   UNVERIFIED.

## What is missing for the brief (not built)

- Read DDWatchers.cpp and confirm: AssessAll skip rule, the stand-in arithmetic, the coin cap, and the
  absence source (see the CTP points below).
- Read the dungeon rest caller and add the day call there, through AdvanceDay, with Reason "rest dungeon".
- Decide the ambush route with the lead's rule (day runs, recovery does not).
- Apply JOIN_hobb.md sections 1-4 to the project (write each file once, straight into Source/DelveDeeperTest/).
- Rename the beggar to Hobb Teague in the project (not started here).
- Picture of Hobb talking: not started (no build, no screenshot).
- Checks: unreal_build.sh and a test of rest, Wait, save and load: NOT RUN.

## Open points the lead must decide before the join (from the CTP, work/T007/fact_finding/ctp-hobb.md)

- Coin cap: is "max_per_night 6" a cap on points (two coins give +6) or on coins (two coins give +12)? The JSON
  ("per": "count") and the design text disagree. The Producer chose the points cap. Owner not named.
- Absence source: "any deed resets the clock" (watchers.md section 7) would let a dungeon kill reset Hobb's
  clock, because UDDGameStore::AddDeed sets LastDay on every write (DDGameStore_Play.cpp:578-596). The brief says
  the count starts from the last greeting. Decide one source.
- Move limit for model answers: the validator has no ±15 check; only the stand-in has it. Add it before the real
  model is connected.
- Choice list: watchers.json does not define the allowed choices (warm, neutral, cool, wary). DDWatchers.h has
  ChoiceOf(band). Decide the list and where it lives.
- Hobb's knowledge: town gate only (knows_from) or the whole square (profile "hears everything said in the
  square"). Rumours fill from whole-world state today.
- Stand-in: log it as a stand-in in the report; nobody has yet decided what happens when all five models fail.

## Changes to DDWatchers.h

None made in this run. If the other six watchers need a change to the header, the AI Integration Engineer will say it.

## Next run (what fits in one run)

1. Read DDWatchers.cpp in two parts (AssessAll and StandInAnswer first).
2. Find the dungeon rest caller; add the day call; keep recovery in the rest caller.
3. Apply JOIN_hobb.md sections 1-4 in the project, one file per write.
4. Then build (unreal_build.sh) and test one rest and one Wait (EXECUTED only if the run is shown).

ISSUES:
- Producer: the lead must settle the four points above (coin cap, absence source, move limit and choice list,
  Hobb's knowledge) before the join is applied. This is a rule decision, not an engineering choice.
- Producer: the day piece is PARTIAL. It does not fit one run's reading room. Send the next run the "Next run" list.
- Systems Designer: day-rules.md was not read in this run; check it against the two callers above.
