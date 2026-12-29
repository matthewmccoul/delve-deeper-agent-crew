# Demo_Homestretch_review #2: mission plan

**Version:** 1 · **Task:** T008-inquiry-systems-homestretch2-1 · **Author:** Development Systems Analyst (one-question helper)
**Inputs read:** the brief; `homestretch_1/0_analyst_missions.md`; `fact_finders/README.md`; `research_team.md`; `spells.json` in full; `rules.json` lines 60–99; `DDRules.cpp` (grep, lines 1498–1502); `packets/requests_now.md` lines 1–51; the file listings of Source, Data, `shots/` and `fact_finding/`.
**Evidence:** STATIC. Sizes are estimated from non-empty line counts at about 40 bytes a line. I could not measure bytes.

## Summary

Review #1 split its work by where the evidence lives: the records, the code, the data counts, the win paths, then the order of work. This time I split it by **moment of play**: town, dungeon objects, encounters, and the day turning over through to death. Each squad gets the GDD paragraphs for one moment and every code and data file behind that moment. A research team takes the questions that need pictures or data tracing, which review #1 could not see. One squad sorts the unused fact-finder answers into those about a game rule and those about polish. A CTP goes last to set the order. I answered one loose end from the data myself. A warrior's mana is the table value plus his WIS modifier, with nothing to stop it falling short of his only spell, so a warrior with WIS mod −2 has 3 mana and can never cast Mend (cost 4) at level 1. The question this raised: how many of the roughly 40 unused answers hold a GDD rule that was decided and then never built?

## What I noticed

- **Warrior and Mend (observed).** `rules.json` gives the warrior mp `[5,6,…]` with `mp_stat: wis` (lines 83–95). `DDRules.cpp:1498–1502` computes MaxMana as `max(0, base + ManaStatMod)`. In `spells.json`, Mend costs 4 and is the warrior's starting spell, with the note "every class has one spell from level 1". So any warrior with WIS mod ≤ −2 cannot cast it until level 2. It's a mismatch between two data tables, not a fault in the code. It belongs to the Systems Designer, so it is not a mission.
- **`sw-fight-view-6.1-analyst.md` now exists** (observed). Mission 5 q1 reads it first so nobody walks the path twice.
- **One request has no answer yet** (observed, `requests_now.md` line 49, 10:36 AM): `dungeon_layout.json` has no door piece for e29, c_5_3, e26 or c_3_0. That bears straight on "is there a clear path to the end room", so it goes into Mission 5 q1.
- **The desk's list of answers not used yet holds about 45 entries** (observed). About half are about pictures, hands, the preview, or tools and packaging. The rest are about game rules: talking during a fight, a calm talk ending the fight, one gift a day, trade worth, the death spot, backups, the best held level, the toll and purse, Hobb's rumour to a hostile hero, failed disarm, the seer's seed, the same-bandit-once rule, and first creation needing STR 12. Under the lead's gdd-first note, only the rule half is homestretch work.
- **Six data files never reached review #1's squads** (observed): `monster_lines`, `hobb_god_lines`, `gods_act`, `looks`, `bandit_trade_lines` and the `floor1_map*` files. Each now goes to a mission.

## Patterns

- *Inferred:* when an answer goes unused, it is mostly a question asked partway through a job whose agent ended before the answer came back. The desk marks those as "answered, not used yet", and nobody owns carrying them forward. Mission 6 sweeps them once. The process fix is in Proposals.
- *Inferred:* the loose ends (minimap overlap, plate look, the Mend cost) sit **between** two owners: data and code, or two tables. A split by evidence source keeps those pairs apart. A split by moment of play brings them together, which is why I cut it this way.

## Questions I asked

- **What would review #1 have been unable to see?** Pictures, the paths through the data, the six unread data files, and answers that came back after their job ended. Missions 5 and 6 cover these.
- **Who benefits from a rule being in the code but not reachable?** Nobody. That's why each squad mission asks "can the player reach it from the screen?" and not only "is the rule in the code?".
- **Is this redundant?** I checked every pair of missions. Missions 1–4 share only the GDD and `rules.json`, and each reads them for its own moment. Mission 5 takes only questions the squads can't answer from text.

## Missions

## Mission 1: Town, from first screen to the dungeon door
team: squad
Find out: for every GDD element of town, whether it is in the code and data **and reachable by the player**, with file:line for each. The elements are character creation (4 races with minimums and maximums, 3 alignments, point-buy, class requirements, one class at creation), shop buy and sell, haggle once a day, healer for afflictions, revival with its Constitution-loss and permadeath chances, seer, Hobb Teague's coin and rumours, and the Mysterious Figure's tasks and rare reward. Report each as present, partial (with what is missing) or absent. Also check whether a first player with no saved game can make a valid character without knowing a hidden rule.
Make: a table of element → status → evidence → the smallest piece of work that would put it in.
Files:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMenuCreate.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMenuShop.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_Haggle.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDServiceTown.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDServiceTown.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSeer.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSeer.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTownFigure.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTownFigure.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_Errand.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/rules.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/shop_stock.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/items.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/hobb_lines.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/hobb_god_lines.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/seer_lines.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/town_layout.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/figure_ore_lift_quest.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/figure_ore_lift_strings.csv
Size: about 260 KB (estimated).

## Mission 2: In the dungeon: doors, traps, search, chests, the puzzle
team: squad
Find out: for each GDD dungeon-object rule, whether it is in the code and data with file:line, and whether the player can trigger it. The rules are the 4 door types (plain; locked: pick, magic or break; stuck: break; secret, which may be plain, locked or stuck and must be found by search or magic); the 3 traps (found: disarm or avoid; triggered: goes off); the search formula inputs (INT, WIS, level, class); chest loot from authored tables modified by divine favour; the magic key opening one lock once; the one puzzle; and XP for surviving traps and searches. Also, for every interactable class built on `ADDDemoInteractable`, whether it replaces its root part in a way that would stop it being focused.
Make: a table of rule → status → evidence → smallest fix, plus a list of any interactable the player could never use.
Files:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDoors.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDoors.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTraps.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTraps.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSearch.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSearch.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDChest.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDChest.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoInteractable.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoInteractable.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDLoot.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDLoot.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/rules.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/traps.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/hidden.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/chests.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/storeroom_puzzle.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/looks.json
Size: about 225 KB (estimated). Note: I did not find which `.cpp` runs the storeroom puzzle. If the squad can't find it in these files, it reports that as a gap and does not guess.

## Mission 3: An encounter: fight, flee, negotiate, spells, the boss
team: squad
Find out, with file:line, whether each of these is in and reachable:
- the five favour stages and hostility;
- fight: full XP, and loot from tables modified by favour;
- flee: one free attack per enemy, fails only when the hero can't act, very low XP;
- negotiate: the formula inputs (level, CHA, WIS, INT, gifts, group preferences), its outcomes (favour, information, give up loot, trade), failure lowering favour, and XP once per stage change, set above combat XP;
- the 3 spells with their mana against each class's level-1 mana;
- the bandit faction: starts threatening, turns hostile when attacked;
- the boss: toll by standing (threatening, then lower at neutral and friendly, free at allied, attack at hostile).
Also: is talking allowed during a fight, and does a calm talk end the fight?
Make: a table of rule → status → evidence → smallest fix, plus a short list of places where two rules conflict.
Files:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDCombat.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDCombat.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSpell.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSpell.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTalk.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTalk.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTalker.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTalker.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSceneCreature.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSceneCreature.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/rules.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/monsters.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/monster_lines.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/talk_rules.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/spells.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/bandit_trade_lines.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/bandit_strings.csv
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/faction_stages.json
Size: about 265 KB (estimated, close to the limit). If the byte check comes in over 300 KB, move `DDSceneCreature.*` to its own small squad job. The toll code (`DDRules.cpp` TollFor) is in Mission 5 q7.

## Mission 4: The day turning over, and death
team: squad
Find out, with file:line, whether each of these is in and reachable:
- rest in town always succeeds; rest in the dungeon can be ambushed; both advance the day;
- successful rest only: restores fatigue, heals 10+CON HP up to maximum, grants pending levels, lifts the XP cap;
- the XP cap rule (one below the second threshold above the current level, per selected class);
- picking which class earns XP at rest; a skill point per level, up to the race maximum;
- multiple classes taking the highest value each class provides;
- seven assessments at once on the stand-in, with scores in 0–100 bands;
- gods acting from authored options;
- encounter-rate suppression after kills, with recovery each day;
- Wait (one update for the whole wait, its length taken into account) and Switch (another or a new character);
- gear and gold staying with the body.
Make: a table of rule → status → evidence → smallest fix.
Files:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDAmbush.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDAmbush.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDBodies.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDBodies.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDWatchersAll.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDWatchersAll.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGodsAct.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGodsAct.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_World.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/rules.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/watchers.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/gods_act.json
Size: about 250 KB (estimated). `DDWatchers.cpp` and `watcher_lines.json` are left out to stay under the limit. The question here is whether the seven assessments run and reach the game, not how the stand-in words them. Saving is in Mission 5 q5.

## Mission 5: What the squads can't read: paths, pictures, save contents
team: research (data researchers only; no web questions)
Find out:
- **q1.data.** Is there a clear path from the floor's entry stairs to the boss and the descent? List each door on the path with its type and how a new warrior gets through it. Report whether door pieces exist for e29, c_5_3, e26 and c_3_0 (the request at 10:36 AM is still unanswered). Read `sw-fight-view-6.1-analyst.md` first and don't repeat it.
- **q2.data.** Why do two minimap footprints overlap at squares 5,2 and 6,4? Is it in the data or in how `DDMinimap.cpp` draws?
- **q3.data.** Look at the play_1–8 pictures. Which items in the GDD's "Player Feedback" list appear on screen (name, HP, mana, hotbar, inventory, stats, day/date, rest outcome, minimap with fog, message log, help menu), and which never appear?
- **q4.data.** After a trap plate is found, does anything change how it looks? Check `DDTraps.cpp` and `looks.json` against `sw-trap-looks.1-analyst.md`.
- **q5.data.** Does the save hold everything the GDD lists: character progress, inventory, map discovery, day, action counters, encounter state, relationships, completed assessments kept, unfinished ones resumed? Are backups present, and are they clunky to reach?
- **q6.data.** Are relationships held per character, and are map discovery and encounter rates shared across the world?
- **q7.data.** Is `TollFor` (`DDRules.cpp` lines 1678–1682) called anywhere, and does the boss's toll follow standing?
Make: the reviewer's report, at most 900 words: one answer per question, each marked found, partial or absent, with evidence.
Files:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-fight-view-6.1-analyst.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-trap-looks.1-analyst.md
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/dungeon_layout.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/floor1_map.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/floor1_map_16.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/floor1_map_squares.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/looks.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMinimap.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSceneLayout.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTraps.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_Play.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameTypes.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDRules.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoDirector.cpp
/mnt/c/src/a8_package/shots/play_1_start.png
/mnt/c/src/a8_package/shots/play_2_filled.png
/mnt/c/src/a8_package/shots/play_3_after_begin.png
/mnt/c/src/a8_package/shots/play_4_menu.png
/mnt/c/src/a8_package/shots/play_4b_character_end.png
/mnt/c/src/a8_package/shots/play_5_pack.png
/mnt/c/src/a8_package/shots/play_6_spells.png
/mnt/c/src/a8_package/shots/play_7_save_load.png
/mnt/c/src/a8_package/shots/play_8_help.png
(Each researcher gets only the files for its own question. The t008-giant-chests note applies: check that the play_* pictures were taken after 10:10 AM on Dec 25 before judging light from them.)

## Mission 6: The unused answers that carry a game rule
team: squad
Find out: the desk lists about 45 answers as "answered, not used yet" (`requests_now.md` lines 1–48; the times are Eastern). For the ones about a **game rule**, report what each answer concluded and whether a decision file or the code now follows it. Those are:
- talking during a fight, and whether a calm talk ends it;
- one gift a day;
- trade worth;
- the death spot and positions that go stale;
- backups after a death;
- the best held level for notice, negotiation and ambush;
- the toll and the barracks purse;
- Hobb's rumour to a hostile hero;
- a failed disarm;
- the seer's seed;
- the same-bandit-once rule;
- first creation needing STR 12;
- the interactable's root part;
- the stuck door e13.
Skip the picture, hand, preview, tools and packaging answers. Those are polish and go on the polish list.
Make: a list of answer → rule → used or not → what a builder must do.
Files (my best match from request to report, by name; *inferred*. If one doesn't match its request, the squad says so):
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/packets/requests_now.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-fight-talk-2.1-research.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-fights.2-analyst.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-talk-in-3.1-analyst.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-talk-names.2-ctp.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-monster-talk.4-analyst.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-back-after-death-2.1-analyst.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/inquiry-systems-analyst-failure-05-1.1-squad.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-backups.1-analyst.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-second-class-2.1-analyst.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-purse-taken.1-analyst.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/qa-road-purse.1-ctp.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-hobb-rumor.2-research.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sys-disarm.1-research.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-seer-seed-2.1-analyst.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-night-2.1-analyst.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-first-start.1-ctp.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/qa-hid-1.1-squad.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/sw-chest-lock-4.1-analyst.md
Size: not known. The reports are probably 5–15 KB each, so about 200 KB.

## Mission 7: The order of the work
team: ctp
after: Missions 1–6
Find out: from the gaps Missions 1–6 found, what order puts GDD elements into the game soonest, foundations first. Which gaps block others: the path to the boss, door pieces, save contents? Which can run side by side in lanes that never touch the same file? `DDGameStore*` and `DDRules` are shared, so who holds them, and when? What goes on the polish list instead?
Make: an ordered list of work, each piece with its files and lane, and each ending in something that can be shown working ("does this door open?", not a walk through every room).
Files:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work_order.md
(plus the six reports from Missions 1–6 once they exist)

## Questions for the developer

None. The lead has ruled that the team decides.

## Proposals

- **PROPOSAL (to the Systems Designer, data only):** fix the warrior–Mend mismatch in one of three ways:
  - (a) Mend costs 3;
  - (b) the warrior's level-1 mp rises to 6 or more;
  - (c) MaxMana has a floor of the warrior's starting spell's cost.
  Option (a) is the smallest. None of the three changes constraints or authority; it's a team decision under lead-team-decides.
- **PROPOSAL (process):** when the desk marks an answer "answered, not used yet" and the job that asked has ended, put the answer's path into the next brief for that piece automatically. CLAUDE.md already asks for this (the receipt line). The list shows it is often not happening. Alternative: a weekly sweep like Mission 6. This doesn't change constraints.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: check the byte sizes of the Mission 1–4 and Mission 6 file lists before launch. I could only estimate from line counts, and Mission 3 is close to 300 KB.
- Producer: Mission 6 matches requests to report files by name only. Correct it against `requests_log.jsonl` if it holds the answer paths.
- Systems Designer: warrior mana vs Mend (Proposals). Evidence: `rules.json` lines 83–95, `DDRules.cpp` lines 1498–1502, `spells.json`.
- Not found: which source file runs the storeroom puzzle. The Mission 2 squad is told to report it if it is missing.