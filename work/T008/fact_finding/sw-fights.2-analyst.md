**Systems Analyst reply: T008 fights (brief `T008-inquiry-systems-sw-fights-2`, piece `fights`)**

Version 1. Task T008. Author role: development-development-systems-analyst (inquiry helper, one question). Inputs read: the brief; `work/T008/briefs/T008-sw-fights.md`; `agent_design/tests/logs/T008-sw-fights__20261225T205533Z.json`; `work/T008/software_report_sw-fights.md`; `work/T008/design/fights.md`; `work/unreal_logs/shots/test_t008_fights_crawler_test_20261225T231155Z/t008_fights_crawler_results.txt`; `DDGameStore_Play.cpp` 858–951; `DDRules.cpp` 1396–1415; `monsters.json` (mon_1, mon_2). Evidence label: mixed, per point below. I ran no simulation; I have no Bash here.

## Summary

The 78% figure does not stand for the question as asked. `fights.md` (line 33) computed 78% for the 13-HP test warrior (STR 12), not for a 16-HP hero, and the 83% baseline used a 31-point buy that the game refuses (cap 27). The legal 16-HP warrior is weaker than the design's standard hero, so nobody has predicted what changes 1 to 3 do for the hero we can actually build. The six real fights (five wins, one loss, 0 to 11 HP left) are too few to test any percentage. The two-crawler problem (about 4 to 5% win) is real and needs a decision; placement is the cheaper choice, and the build has already taken it. Whether to raise HP is a creation-rule question, and I think that one belongs to the user.

## What I noticed

- **The 78% is for a different hero.** `fights.md` line 33 gives W_test (STR 12, DEX 10, CON 9, 13 HP) going from 47% to 78% after changes 1 to 3. The brief asks about 16 HP. No row in the design gives the changed numbers for 16 HP. (STATIC, from reading the design.)
- **The 16-HP baseline is unbuildable.** The design's standard buy (STR 15, CON 15, plus the rest) costs 31 points. The cap is 27 (`rules.json` `creation_points`; `FDDRules::PointBuyLegal`). The engineer's report (section 5) confirms the game refused it (`new_character: None`). The legal 27-point buy used in the test (STR 13, DEX 9, CON 14) also gives 16 HP, but with STR mod +1, not +2. (EXECUTED for the refusal, per the engineer's log; STATIC for the mod arithmetic.)
- **Why the legal hero is weaker, by the code.** Hit chance is 60 + 4 × attacker STR mod, and melee damage drops by 1 per STR mod point (`DDRules.cpp` 1396–1415). Dropping from STR mod +2 to +1 costs 4 points of hit chance per swing and 1 point of damage per hit. Against the cave crawler (DEX 14, mod +2, armour 0) the legal hero's hit chance is about 56% by hand (60 + 4 − 8). I could not turn that into a win rate without a simulation. (STATIC, by hand.)
- **The six fights.** The three fresh 16-HP runs in `t008_fights_crawler_results.txt` left 0 HP (hero fell after 10 swings), 11 HP (6 swings), and 5 HP (8 swings). Earlier run 225338Z left 4 and 7 HP. Mean HP left over the five runs with a full record is about 5.4 of 16, which is well below the design's 47%, but the design's 47% was for a different hero. (EXECUTED; the 4 and 7 figures come from the engineer's summary, not from a log I read.)
- **Monster numbers in the build.** `monsters.json` shows the cave crawler at HP 14, damage 2 to 5, attack 1.2 s, armour 0, STR 10, DEX 14. The engineer's change 1 restored the old values as noted in section 2 of its report (3 to 6, 1.0 s) in the design, but the build still has the changed values (2 to 5, 1.2 s). Which values are live is a balance question for the Systems Designer, not for me. (STATIC.)
- **The second crawler was moved, not re-tuned.** The engineer's section 8 says the mess-hall second crawler moved to `hidden_cache`, which is reachable only through a secret, locked or stuck door. That is a placement change, and it is already in the build.
- **Build and placement.** The build passed (Result Succeeded, EXIT=0). The DDSceneDoorway error from run 225338Z did not recur, but its cause is unproven. The ambush change was not played in the editor. (EXECUTED for the build; the rest as the engineer reported.)

## Patterns

- **The design's numbers and the buildable hero have drifted apart.** The design simulates a hero that the creation rules do not allow. The engineer then had to build a different hero to test. This looks like one cause, inferred from the 31-point buy and the 27-point cap: the simulation does not run the game's own legality check. That is an inference from one case; I have not checked other cells.
- **Each prediction was made for a hero that was never tested.** The 78% (13 HP), the 83% (16 HP, illegal buy) and the 47% are three different heroes. A reader can take any of them as "the number" for the warrior. I would expect this to recur whenever the design and the test use different stat sets.
- **Six fights cannot decide a percentage.** Even if the 78% were for the right hero, six runs could not confirm or reject it. A win rate needs dozens of fights, or a simulation that matches the game's rules.

## Questions I asked

- **What does the question assume?** It assumes the 78% is the 16-HP number. I checked the design (line 33): it is the 13-HP number. The assumption fails.
- **Is the baseline buildable?** I checked the point cap in `rules.json` and `PointBuyLegal`. The baseline is not buildable.
- **What changes when a hero is weaker?** I worked the hit-chance and damage formulas by hand for STR mod +1 against the crawler. I could not run the fights.
- **Who decides the placement?** A second crawler in a hidden room is a placement choice (World Designer and Systems Designer). Raising HP through creation or a CON minimum changes how the player builds a character, and the GDD ties stat minimums to race, not to a fixed HP rule. I could not find a GDD line that fixes starting HP.

## What I looked into

- No WebSearch was used for this question. It was not needed to answer the brief's question, which turns on the game's own rules and records.
- No simulation was run. The 78% and the legal-hero rate are not re-derived.
- Not read: the full live stream, `analysis/systems_01.md` and `digest.md`, `monsters.json` beyond the crawler, and the ambush test (not played).

## Questions for the developer

1. **Starting HP.** Is a warrior at 16 HP at creation acceptable, or do you want more starting HP? Raising it through the stat minimums or a CON floor changes creation rules, so the choice is yours.
2. **The second crawler.** Do you accept it placed in a hidden room (the option already built), or do you want the mess-hall fight kept and the number changed instead?
3. **The point cap.** The design's standard buy needs 31 points; the game allows 27. Should the design move to 27, or should the cap change? This is a rule, so it is yours.

## Proposals

- **PROPOSAL: re-simulate changes 1 to 3 for the legal 27-point warrior (STR 13, DEX 9, CON 14, 16 HP), and report the number as its own row.** Owner: Systems Designer, with the engineer's test log as the check. Do not cite the 78% for this hero until it is done. This does not change any rule.
- **PROPOSAL: make the simulation call the game's own point-buy check before it runs a hero.** It would have refused the 31-point buy at once. Owner: Systems Designer (the script is theirs). This is a process change only.
- **PROPOSAL: pick the placement option for the two-crawler problem (keep the numbers, move the second crawler deeper), and leave HP alone until the re-simulation is in.** The build already does this. Owner: World Designer and Systems Designer. Flag: placement only. The HP change is a creation-rule change, so it is for the user.
- **PROPOSAL: play the ambush change once in the editor before it is counted as done.** It has no test yet. Owner: QA Tester.

STATUS: done
OUTPUTS: none
ISSUES:
- Systems Designer: re-simulate changes 1 to 3 for the legal 27-point warrior (16 HP) and correct the 31-point buy in `work/T008/design/fights.md`.
- Developer (user): starting HP at 16 is acceptable or not; placement versus number for the second crawler; the 27 versus 31 point cap.
- Software Engineer: the DDSceneDoorway null-instance error is mitigated, not fixed; the ambush change has not been played; the missing `work/T008/software_report_sw-rest-ambush.md` is still missing.
- QA Tester: play the ambush change in the editor.
