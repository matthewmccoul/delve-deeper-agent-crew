version: 1
task: T008
job: T008-sw-hobb-rumor-2 (piece: day)
author: development-software-engineer
status: built
inputs read: work/T008/briefs/T008-sw-hobb-rumor-2.md; work/T008/software_report_sw-hobb-rumor.md (prior run, needs-revision); work/T008/fact_finding/sw-hobb-rumor.1-research.md; temp notes t008-hobb, t008-giant-chests, t008-debug-readout, t008-job; GDD 02 (Watchers and Town Characters, Assessment Consequences), 03 AI Architecture, 04 Technical Strategy; the game sources DDSeer.h/.cpp, DDWatchers.h/.cpp, DDTalker.cpp; seer_lines.json; watcher_lines.json; Tests/t008_day_play_test.py
evidence label: EXECUTED (build and day-play test run in the editor; logs below). Not tested by me as QA; QA owns the verdict.

## What the brief asked
Hobb Teague's useful rumours should get said. `FillUsefulRumour` was a stub returning false, so every useful line was skipped. Acceptance: the day-play test shows a friendly or allied Hobb saying a useful rumour with its blanks filled.

## What changed (all under the game folder `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`)
- `Source/DelveDeeperTest/DDSeer.h`: new `static bool FillRumour(const UWorld*, const FString& CharacterId, const FString& Raw, bool bBlurred, FString& OutText)` on the static class `DDSeer`. Reuses the seer's own pool, kind choice, compass and distance code.
- `Source/DelveDeeperTest/DDSeer.cpp`: `FillRumour` picks a placed thing the way the seer's read does (kind first, then one thing of that kind, only things with a place). `{what}` is filled from `what_nouns` by the seer's hint kind; `{direction}` and `{distance}` use the seer's compass and `distance_words`. Blur: when `bBlurred`, the seer's 25% chance moves the direction one point. An anonymous helper `FillWhat` fills `{what}` and capitalises at sentence start. Returns false when nothing can be filled, so the line is skipped.
- `Source/DelveDeeperTest/DDWatchers.h` and `.cpp`: `HobbRumour` now takes the `UWorld` and the character id. It keeps the existing turn cursor and tier rules. For a `useful` line it calls `DDSeer::FillRumour`; if that returns false the line is skipped. The friendly stage sends `bBlurred = true`; allied sends false. `HobbStep(Rumour)` passes `GetWorld()` and the active character id.
- `Plugins/DelveDeeperContent/Content/Data/seer_lines.json`: new `what_nouns` block (ore_lift "the ore lift", chest "a chest", hidden "a hidden thing", boss "the bandit boss", body "a body", monster "a monster"), plus a PROPOSAL line in `notes`. `stairs_up` and standing kinds have no entry, so a useful line about them is skipped.
- `Tests/t008_day_play_test.py`: the friend section asks up to three times, judges each ask, and adds a `rumour useful filled` row that checks the said text against the useful templates with the blanks replaced by real values. `RUMOUR_TIERS` gives friendly `vague` and `useful`, and allied `useful`. Reads `watcher_lines.json` and `seer_lines.json` from the data folder.
- Not edited: `watcher_lines.json`, `DDTalker.cpp`.

## Evidence
- Build: `orchestration/unreal_build.sh`, log `work/unreal_logs/build_20261227T021054Z.log`. 33/33 actions, `DDSeer.cpp` and `DDWatchers.cpp` compiled, link succeeded, `Result: Succeeded`, EXIT=0. No warnings or errors from my files in that log.
- Day-play test: `orchestration/unreal_test.sh t008_day_play_test.py` (background, visible editor). Results: `work/unreal_logs/shots/test_t008_day_play_test_20261227T022419Z/t008_day_play_test_results.txt` (50 rows, END PASS). The run's `test_t008_day_play_test_20261227T022419Z.log` in `work/unreal_logs/` is empty; the run's `editor.log` and `window_log.txt` are in the same shots folder.
  - Row 29 (friendly, ask 1): said "Word is the bandits are counting their coin more than usual." (vague line).
  - Row 31 (friendly, ask 2): said "I'll tell you what I've heard: the ore lift is to the south, very near." Blanks filled, not blurred on this ask.
  - Row 32 `rumour useful filled`: PASS, "a friendly Hobb said a useful rumour with its blanks filled: True".
  - Rows 5, 27, 26, 41-45 and 49 (first-day rumour, warmer, cooled, save and load, second hero) also PASS. The second hero's score change is unchanged by this piece.
  - Allied was not reached in this run. The allied useful path uses the same `FillRumour` with blur off; this is STATIC (read) only, not run. NOT RUN: an allied day-play.
- Editor log (`python3 -I orchestration/editor_log.py`): four items, none from this piece:
  - `LogD3D12RHI` TSR 16-bit warning on NVIDIA drivers. Environment note.
  - `LogTemp` "DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)" and "6,4 (smelter_hall, puzzle_controls_site)". Minimap footprints, not touched here; the owner of the minimap or map footprints should look.
  - `LogCharacterMovement` "Max iterations 8 hit" for the character. A movement timing warning; not touched here.
- Screenshot: not taken (optional in the brief).

## Review findings
- The stub was the cause of the prior run's failure: useful lines were skipped, so the test row for useful lines could never pass. The fill now runs.
- Neutral "Word is {what} lies..." (watcher_lines.json, ~line 428) is tier `useful`, but neutral is not in `AllowedTiers`, so this path is never reached. Grammar note for the Narrative Designer: "Word is {what} lies" reads awkwardly with "the ore lift" or "a chest".
- The "a chest" / "the bandit boss" noun forms come from `what_nouns`; the game capitalises only at sentence start. Wording for the Narrative Designer to review.
- Distance phrasing: the seer's words ("very near", "a good walk") fit "lies to the south, very near". Check with the Narrative Designer.
- Allied has no `vague` line, so allied Hobb says only useful lines. If a stage has no useful line left (nothing placed, or no noun), the ask falls through to the subject's other lines.

## PROPOSALS (not approved rules)
- PROPOSAL: friendly Hobb's useful rumours use the seer's 25% blur; allied Hobb's are exact. The GDD says rumours "become more accurate and more helpful the more the beggar likes the adventurer" and leaves the blur split unresolved. The split is my choice, for the Systems Designer to confirm.
- PROPOSAL: a useful rumour is free (no gold, no journal entry, no seer_read deed). For the Systems Designer to decide.
- PROPOSAL: `what_nouns` wording (above), for the Narrative Designer.

## NOT RUN
- Allied day-play test (allied useful line in the editor).
- Packaged build; only the editor target was built.
- QA verdict on the rumour behaviour.

## Files confirmed
Checked with `ls`: `work/T008/software_report_sw-hobb-rumor-2.md` (this report), `work/T008/software_report_sw-hobb-rumor.md` (prior run, left unchanged), `work/unreal_logs/build_20261227T021054Z.log`, and `work/unreal_logs/shots/test_t008_day_play_test_20261227T022419Z/t008_day_play_test_results.txt`. All exist.

## Open ISSUES
- Owner: Systems Designer. Confirm the blur split (friendly 25%, allied exact) and whether a useful rumour is free.
- Owner: Narrative Designer. Review `what_nouns` in `seer_lines.json`, the "Word is {what} lies" neutral line, and the distance phrasing.
- Owner: Producer, for the minimap owner. The two `DDEVENT minimap footprints overlap` warnings (foreman_office and puzzle_clue_site; smelter_hall and puzzle_controls_site).
- Owner: Producer, for QA. The allied useful path is STATIC only.

FACT-FINDERS: Narrative Designer and Systems Analyst - Hobb's useful-rumour wording: "Word is {what} lies to the {direction}, {distance}" reads awkwardly; the seer-derived noun and distance phrases were not written for rumours. Needs a wording check before the next content pass, because the sentence is built at runtime.
FACT-FINDERS: CTP - whether the useful-rumour accuracy split (friendly blurred at the seer's 25%, allied exact) matches "more accurate and more helpful the more the beggar likes the adventurer"; the GDD leaves the blur unresolved, and it is a PROPOSAL until the Systems Designer confirms it.

STATUS: built
OUTPUTS: work/T008/software_report_sw-hobb-rumor-2.md; work/unreal_logs/build_20261227T021054Z.log; work/unreal_logs/shots/test_t008_day_play_test_20261227T022419Z/t008_day_play_test_results.txt; game sources listed above (DDSeer.h, DDSeer.cpp, DDWatchers.h, DDWatchers.cpp; seer_lines.json; Tests/t008_day_play_test.py)
ISSUES: see Open ISSUES above (Systems Designer, Narrative Designer, Producer for the minimap owner and QA).
