version: 0.2
task: T008
piece: healer
author: development-software-engineer
status: built (compiles; one editor test run, passed all 16 rows). Not QA-tested.
inputs read: work/T008/briefs/T008-sw-healer-2.md; work/T008/software_report_sw-healer.md (pass 1); work/T008/fact_finding/sw-healer.1-ctp.md; temp notes for T008 (gdd-first, lead-team-decides, t008-debug-readout); talk_rules.json (healer block); words.json; npc_dialogue.json (healer subject); DDTalk.h/.cpp; DDGameStore_World.cpp; DDTalker.h/.cpp; Tests/dd_moves.py; Tests/t008_healer_heal_test.py
evidence label: EXECUTED (build log and editor test log below). Per-row results are the test's own output, not QA's verdict.

## What was built this pass (written straight into the project)
1. Price read from data, not typed in. `DDGameStore_World.cpp`, file-static `HealerPriceFor(int32 Level)`: reads `talk_rules.json` once, takes `healer.heal_all_afflictions_gold` `base` and `per_level`, returns base + per_level x Level. If the file or keys are missing it logs a Warning and uses the fallback 5 and 3. The old hard-coded `5 + 3 * BestHeldLevel` and its TODO are removed.
2. `HealAtHealer` (same file), rules as the brief:
   - Dead, permanently dead or unknown hero: refused, nothing charged (`healer_refused`).
   - HP already at maximum: no charge (`healer_nothing`), log `result=nothing_to_heal`.
   - Gold below price: nothing paid, nothing healed (`healer_short`), log `result=short gold=<n> price=<n>`.
   - Otherwise: gold taken, HP set to maximum (`healer_healed`), log `result=healed hp=<before>-><max> price=<n>`.
   - Mana, fatigue, pending levels, XP cap untouched. No day passes.
3. Result lines moved out of C++ into `Plugins/DelveDeeperContent/Content/Data/words.json` (added after `revive_no_body`): `healer_refused`, `healer_nothing`, `healer_short`, `healer_healed`. Blank names checked against what the code passes (`before`, `max`, `price`, `gold`). words.json validated as JSON.
4. `Source/DelveDeeperTest/DDTalker.h` line ~15: the town action comment now lists `healer_heal`.
5. Earlier pass (unchanged here): `healer_heal` branch in DDTalker RunTownAction; "Ask for healing" subject in `npc_dialogue.json` calls it.

## Checks run
- words.json: `python3 -I` JSON load, OK.
- Build: `orchestration/unreal_build.sh`, Result Succeeded, EXIT=0, no error lines. Log `work/unreal_logs/build_20261227T073703Z.log`. EXECUTED (compile and link).
- Editor test: `orchestration/unreal_test.sh t008_healer_heal_test.py` (one run, visible editor, 2026-12-27 ~07:39Z). Results `Saved/Screenshots/T008/t008_healer_heal_test_results.txt`; editor log `Saved/Logs/DelveDeeperTest.log`. EXECUTED. All 16 rows PASS:
  - Level 1 warrior, 20 gold, 3 damage: talk "Ask for healing"; paid 8 (20 -> 12); HP 10 -> 13; day unchanged; `DDEVENT healer ... result=healed hp=10->13 price=8`. Picture `Saved/Screenshots/T008/healer_healed.png`.
  - At full HP, talk again: no charge (12 -> 12); `result=nothing_to_heal`.
  - 3 damage, 0 gold, talk: nothing done (gold 0, HP 10 stays); `result=short gold=0 price=8`. Picture `Saved/Screenshots/T008/healer_short_of_gold.png`.
- Editor log scan (`python3 -I orchestration/editor_log.py`): one warning, unrelated (LogD3D12RHI TSR 16-bit VALU on NVIDIA driver). No `talk_rules` fallback warning, so the price came from the data file. The log also shows the test's own `Error test:` lines from the engine's unified-error self-test at startup; not from this piece.

## Still open (not built here)
1. Affliction clearing: no poison, disease, paralysis, stun, curse, blindness or fatigue exists in Source. The healer heals lost HP only. The brief's "heals all afflictions" is therefore only the HP part. Owner: Systems Designer (which afflictions exist), then SW.
2. Mana restore: not included (healer-rules.md section 7 proposes none). Team ruling needed if wanted. Owner: the team (decisions-*.md), per the lead-team-decides note.
3. Pass-1 gap "DDRules does not load the healer block" is closed by reading the file directly in the store (HealerPriceFor), not by a shared DDRules change.
4. Revival (`ReviveCharacter`, fee from `rules.json` death.revive_fee_gold) is unchanged.
5. Test rows 2 and 4 use "gold 0->0 hp 10->10" wording in the results file; the pass criteria were met as written.
6. Not run: no walk-through of the town, no other healer subjects, no check that the dialogue line reads well in the box. Those are polish/later per the gdd-first note.

## Ledger
Rows with label prefix T008 in `agent_design/tests/run_ledger.csv` (not checked in this pass).

STATUS: built
OUTPUTS: work/T008/software_report_sw-healer.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_World.cpp; .../DDTalker.h; .../Plugins/DelveDeeperContent/Content/Data/words.json; .../Tests/t008_healer_heal_test.py; work/unreal_logs/build_20261227T073703Z.log; .../Saved/Screenshots/T008/t008_healer_heal_test_results.txt
ISSUES: (1) affliction clearing has no game content yet, owner Systems Designer; (2) mana restore at the healer is a team decision, owner the team (decisions-*.md); (3) no QA pass yet, owner QA Tester.
