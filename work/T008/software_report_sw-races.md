version: 0.1
task: T008
piece: races
author role: development-software-engineer (Software Engineer)
status: PARTIAL - build not finished (stopped on context budget)
inputs read: work/T008/briefs/T008-sw-races.md; work/T008/design/talk_rules.json (211-217); work/T008/register/T008-curator-races-8.md; work/T008/lanes/looks.curator-races-8.out; work/T008/briefs/T008-curator-races-9.md; work/T008/assets/license_races.csv; Tests/t007_import.py; Tests/t006_import.py (signatures only); DDRules.h (1-30, 116-185); DDRules.cpp (329-346, 881-920, 1202-1206); DDMenuCreate.cpp (32-34, 391-404); rules.json (1-36); looks.json (1-60); temp notes (t008-*).
evidence label: STATIC (file inspection and JSON parse). Nothing compiled, imported, built or run in Unreal. NOT RUN.

## 1. Brief pointer error
The brief says the race rules are in "section 9 of work/T008/design/talk-rules.md". That is wrong: section 9 of that file is "Function to remove". The race rules are in `work/T008/design/talk_rules.json` lines 211-217. Used those.

## 2. Done
- `Tests/t008_races_import.py` (project `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/`). Re-uses `t006_import.py` process(); imports dwarf, elf, yeti from `work/T008/assets/<race>/` to `/Game/T008/<race>/`; re-runnable (replace_existing, manifest). Collision is kept only on trap_gust and search_stone. NOT RUN in Unreal yet.
- `Plugins/DelveDeeperContent/Content/Data/rules.json`: added `stats.races` (human, elf, dwarf, yeti) with start_min, start_max, final_max, classes, resistance text, and good-at line. Values are from talk_rules.json 211-217 and are PROPOSAL. `stats.human` is kept, so existing loader code still works. JSON parses (checked with python3 -I json.load).

## 3. Not done (next steps, in order)
1. Run the importer: `orchestration/unreal_test.sh t008_races_import.py` (background, visible), read `t008_races_import_result.txt` and `python3 -I orchestration/editor_log.py`; re-run until ALL IN.
2. DDRules.h/.cpp: FDDRace struct, Races/FindRace accessors, parse `stats.races`, per-race PointBuyLegal (keep human fallback).
3. looks.json: bodies dwarf/elf/yeti; race keys in faces/hair/beards/clothes `files` matching imported parts (no beard for elf, Yeti; no beard_1 for Yeti).
4. DDCreatePreview.cpp (55-58) and DDBodies.cpp (35-39, 98): route race bodies to `/Game/T008/<race>`.
5. DDMenuCreate.cpp: Race on FCreateForm (default human); per-race bounds (lines 32-34, 132, 547, 551); FirstProblem check; SetRace; class list filtered by race (534-536); remove Never()/"Not finished yet" (391-404); good-at line per race; pass race to creation.
6. DDGameStore.h/.cpp: carry race (NewCharacter has no race parameter; save at 494 and load at 550 already read/write `race`); DDGameTypes.h line 440 comment (small Edit).
7. DDGameStore_Play.cpp (174, 185, 670-680) and DDMenuPack.cpp (210): per-race maximum.
8. DDViewArms.cpp: race arms (skin; fur for Yeti) and eye height. Eye height: no source found in work/T008 (grep found nothing). Needs a PROPOSAL value per race or a source from the Curator/Systems Designer.
9. Build `orchestration/unreal_build.sh` (EXIT=0 needed). NOT RUN so far.
10. Pictures: one per race on the creation page; one torch-lit picture of all four in the dungeon (Style Guide Agent judges from it).
11. Licence checks for race sets: AGPL and .mhclo lines not re-read; barred-name list (t008-licences.md) not yet checked against license_races.csv.

## 4. Review findings
- Race bodies are PLACEHOLDER quality (build_races.py).
- Curator open items (not mine): `clothes_1.glb` has 2,598 open edges (T007 base shirt); `elf_cloth_worn` has 2,598 open edges; elf coat not measured. Elf rework is pending in `work/T008/briefs/T008-curator-races-9.md`. The importer must be re-run after it.
- Hip-skin visible beside trousers under the shirt hem (Human and Dwarf): Curator issue, affects visual checks.
- Race resistances are inert until their effects exist. Yeti cold resistance needs a damage-type check that I have not done.
- Human was not re-imported (T007 bodies used).
- Old pictures before 10:10 AM Dec 25 show giant chests (temp note t008-giant-chests.md); do not judge them.

## 5. NOT RUN
- Importer run in Unreal; build (`unreal_build.sh`); creation-page and dungeon pictures; any save/load check of race.

## 6. ISSUES
- ISSUES (Software Engineer, to Producer): the brief's section-9 pointer is wrong (see section 1). Owner: Producer, to fix the brief.
- ISSUES: race eye heights have no source; PROPOSAL needed from the Systems Designer or the Curator. Owner: Producer.
- ISSUES: race resistance values and good-at lines are PROPOSAL, not approved rules. Owner: Producer / user.
- ISSUES: clothes open edges (2,598) on clothes_1 and elf shirt. Owner: T007 owner and Curator.
- ISSUES: build stopped before steps 1-11 of section 3 because of the context budget. Owner: next Software Engineer run on piece `races`.

FACT-FINDERS: research - Is there an approved eye height or body height per race (human, elf, dwarf, yeti) in the GDD, the Systems Designer's files, or the Curator's register, so the first-person camera can be set per race? Needed for brief item 4; without it the value is a PROPOSAL guess.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-races.md; Tests/t008_races_import.py (project); Plugins/DelveDeeperContent/Content/Data/rules.json (project, stats.races added)
ISSUES: see section 6 above.
