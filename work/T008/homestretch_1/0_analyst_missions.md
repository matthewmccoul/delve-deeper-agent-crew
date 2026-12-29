I've listed the code and data files, and now I'm writing up the missions.

---

**Thoughts file (inline: this run writes no files)**
Version 1 · Task T008-inquiry-systems-homestretch-1 · Author: Development Systems Analyst · Inputs read: the brief, the fact-finders README, `research_team.md`, `status_report.md` lines 1–636 of 1113, the T008 report list, and the Source, Plugins and Tests file lists · Evidence: STATIC

## Summary
Lots of the game is built. Most of it has only been checked by the crew's own scripts. Nobody has played it by hand from the start to the win. The 9:01 PM whole-game walk found that a new character could not finish. So the homestretch question is not only "which GDD items are missing". It is also "which items are wired into a path a real player can take". The missions below split that question three ways. One maps what the records say. One checks what the code does. One counts the content against the GDD's numbers. Research then looks at the win path and at how other teams decide a demo is finished. Last, a CTP turns all of that into an order of work. The best open question is which unbuilt or untested pieces actually block a by-hand win, and which only make the game more complete.

## What I noticed
- **Inferred:** "built" in the status report usually means "passed a crew script" (for example `Tests/t008_*_test.py`). QA has two reports in T008 (`qa_report_qa-wholegame-3.md`, `qa_report_qa-road-purse.md`). The gap between those two kinds of evidence is the biggest unknown, so Missions 1 and 4 each look at it from their own side.
- **Observed:** nine decisions are waiting on the lead (status report, Dec 27 1:23 AM entry). Some of them shape the win path, such as whether the direct road and the secret way are open to a new warrior. A plan that ignores them will stall, so Mission 5 must sort them by what they block.
- **Observed:** the content is data-driven. `Plugins/DelveDeeperContent/Content/Data/` holds `items.json`, `spells.json`, `monsters.json`, `traps.json`, `watchers.json`, `shop_stock.json` and others. That makes the GDD's content counts cheap to check without reading the code, so Mission 3 does exactly that.

## Questions I asked
- *What would have to be true for this to be "done"?* The GDD's win condition plus its stated counts, reachable by hand by a new character. Missions 1–4 are built around that test.
- *Who benefits?* The lead, at the demo, from one honest by-hand run. That pushes the order towards the win path first.
- *Where are the bottlenecks?* Decisions waiting on the lead, and too little QA. Both are assigned to Mission 5.

## Questions for the developer
- Does "demo complete" mean every GDD count is met, or that the win is reachable by hand with every GDD system present in some form? The order of work depends on it.
- Is a by-hand run by you, the lead, the acceptance test for the demo, or is a QA-agent walk enough?

---

## Mission 1: GDD against the records: what is built, what is tested, what is missing
team: squad
What to find out: go through every player-facing GDD element. That means each action in the Player Facing Actions table, each system, resource and content count in Scope of This Demo, and each town service, watcher and boss rule. For each one, find what the records say about it: built (which report), tested by a crew script, tested by QA, played by hand, or not mentioned. Note where the records contradict each other, or where something was later found broken.
What to make from it: one checklist table with these columns: GDD element | GDD section | state (missing / built-untested / script-tested / QA-tested / played by hand) | evidence path | notes. Then a short list of elements the records never mention.
Files:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/packets/status_report.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work_order.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/qa_report_qa-wholegame-3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/qa_report_qa-road-purse.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/failures.md

## Mission 2: What the game-rule code actually does
team: squad
What to find out: for each GDD rule, find whether the code carries it out and where (file and function). The rules to check:
- XP cap at one point below the second level up, applied on a successful rest;
- choosing which class earns XP; taking a second class; highest-value rule for multiple classes;
- skill point per level, up to race maximums;
- rest restores 10 + Constitution HP, and dungeon ambush cancels the benefits;
- flee: one free attack each, and very low XP;
- negotiation outcomes, with XP once per stage per group;
- haggle once per day;
- healer heals afflictions for gold; revival with a chance to lose Constitution or die for good;
- magic key opens one lock once;
- four door types; three trap effects; search formula inputs;
- gear and gold stay with the body; Wait runs one update for the whole wait;
- autosave and its contents; backups;
- seven watchers on stand-in code with room left for an API, and score bands of 20;
- boss toll by standing; any way down the descent wins;
- hotbar, message log, help menu.

Mark anything stubbed, hard-coded, or present in a menu but not wired up.
What to make from it: a table with these columns: rule | in code? (yes / partial / no / stub) | where | what is missing. Then a list of code paths that look unreachable from normal play (test-only entry points, for example `DDTestInput.cpp`).
Files:
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDRules.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDRules.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameTypes.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore.h
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_Play.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_World.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_Haggle.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDCombat.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSpell.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDLoot.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDoors.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTraps.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSearch.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTalk.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDServiceTown.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDBodies.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDAmbush.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDWatchers.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDWatchersAll.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMenu.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMenuPending.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMenuCreate.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDMenuPack.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoHUD.cpp
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTestInput.cpp
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt

## Mission 3: Content counts against the GDD
team: squad
What to find out: count what the data files actually hold and compare it with the GDD:
- 4 races, 3 classes, 3 alignments;
- 3 monster types, each with negotiation lines and preferences;
- 3 traps, 4 door types, 1 puzzle;
- at least 3 spells, 3 weapons, 3 armor pieces, and 3 consumables (healing potion, mana crystal, magic key);
- shop stock;
- 7 watchers (3 NPCs with Hobb Teague by name, 3 gods with identities, the bandit faction, and the boss inside the faction), each with lines for every stage;
- seer lines, the Mysterious Figure's tasks, and drop tables changed by divine favor.

Also note placeholder text, missing stages, and entries that are defined but never placed in the dungeon or town layout.
What to make from it: a table with these columns: GDD count | required | found | file | gaps. Then a list of placeholder or empty entries.
Files:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/rules.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/items.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/spells.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/monsters.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/traps.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/chests.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/hidden.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/shop_stock.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/talk_rules.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/watchers.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/watcher_lines.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/hobb_lines.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/seer_lines.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/words.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/bandit_strings.csv
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/faction_stages.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/figure_ore_lift_quest.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/figure_ore_lift_strings.csv
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/storeroom_puzzle.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/dungeon_layout.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/town_layout.json

## Mission 4: Can a new character win, and what counts as a finished demo?
team: research
What to find out:
- **Data questions:**
  - Using today's code and data, by what paths can a new level-1 character of each class reach and use the descent? Pay the toll, talk up to allied, or fight. Include the gold sources, such as the 100-gold barracks purse.
  - Which steps on each path have been run only by crew scripts (`Tests/t008_whole_game.py`, `t008_road_purse_test.py`, `t008_toll_*_test.py`), and which have never been run at all?
  - Which of the nine decisions waiting on the lead (status report, Dec 27 1:23 AM entry) sit on a win path?
- **Web questions** (no project names):
  - How do small game teams define "done" for a vertical slice or demo?
  - How do they order the last features before a demo: critical path first, or breadth first?
  - What does a minimum by-hand acceptance playthrough look like?
  - What are known problems when automated tests pass but the game cannot be played by hand?
What to make from it: one report with three parts. First, each win path, its steps and the evidence for each. Second, the lead's open decisions that block a path. Third, outside practice on demo "done" criteria and ordering, with URLs.
Files:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/packets/status_report.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/qa_report_qa-wholegame-3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/qa_report_qa-road-purse.md
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_whole_game.py
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_road_purse_test.py
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_toll_paid_test.py
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_toll_allied_test.py
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_toll_fought_test.py
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_toll_hostile_test.py
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/dungeon_layout.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/monsters.json
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/faction_stages.json

## Mission 5: How to structure and order the homestretch
team: ctp
after: Missions 1, 2, 3 and 4 (read their reports first)
What to find out: given the gaps those reports name, decide the order of work. Look at it from every side:
- Foundations before what is built on them. For example, a second class needs the XP and rest rules to work first.
- What blocks a by-hand win, and what only adds completeness.
- Which of the lead's waiting decisions must be asked first, and how to put them as one short set of questions.
- How to group the work into lanes so two lanes never touch the same files.
- Where QA and one by-hand run must come before a piece counts as done, under the gdd-first note ("rough is fine, the rule must work").
- What the lanes already running (`finish`: second class, paid healing, backups; `look`) change in the plan.

Name the question nobody has asked yet.
What to make from it: an ordered list of milestones. Each milestone gives the GDD elements in it, what it depends on, its lane, its acceptance check (a script, QA, or by hand), and any decision it needs from the lead. Add a short list of the lead's decisions in the order they are needed.
Files:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work_order.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/packets/status_report.md
(plus the four report paths from Missions 1–4, which the Producer adds when they exist)

---

STATUS: done
OUTPUTS: none (the missions are in this reply only; I wrote no files)
ISSUES:
- I could not measure file sizes: Bash was refused, and Glob gives no sizes. Producer: check that Missions 1, 2 and 3 each stay under about 300 KB before launch. The status report alone is about 150 KB. If Mission 1 goes over, give it only the status report's newest half. Mission 2 has the most risk: if it goes over, split its rule files into two squads, menus/HUD versus GameStore/rules.
- I skipped `work/T007/packets/unfinished.md` because it is very long. If Mission 1 needs it, a separate squad should read it.
- I read only lines 1–636 of the 1113 in `status_report.md`. The later part may hold entries I did not see.
- Questions for the lead (Producer to carry): what "demo complete" means (every count met, or a by-hand win with every system present), and who does the final by-hand acceptance run.
