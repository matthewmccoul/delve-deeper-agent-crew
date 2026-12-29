version: 1
task: T008
label: T008-sw-rumour-words
piece: hobb-rumour
author: development-software-engineer (Software Engineer, Process B)
status: built (static edits compiled; one day-play test run; allied path NOT RUN)
inputs read: work/T008/briefs/T008-sw-rumour-words.md; work/T008/reviews/narrative-designer-rumour.md; work/T008/software_report_sw-hobb-rumor-2.md; the temporary notes for T008; Source/DelveDeeperTest/DDWatchers.cpp; DDSeer.cpp; DDSeer.h; Plugins/DelveDeeperContent/Content/Data/watcher_lines.json, seer_lines.json, watchers.json; Tests/t008_day_play_test.py
evidence label: EXECUTED (build log and test log below); STATIC (text and key checks)

## What changed (PROPOSAL wording, as the reviewer proposed; still PROPOSAL until the lead approves)

1. `Plugins/DelveDeeperContent/Content/Data/watcher_lines.json`, `hobb_bands` useful rumour lines (the only lines Hobb's useful rumour reads):
   - neutral.rumor (never reached: neutral is not an allowed tier): "They say {what} is to the {direction}, {distance}. Don't tell the bandits I said so."
   - friendly.rumor (two lines): "I'll tell you what I've heard. {what} is to the {direction}, {distance}. Or near enough." and "Keep this to yourself. They say {what} is to the {direction}, {distance}."
   - allied.rumor (three lines): "Here's one I heard from someone who'd know. {what} is to the {direction}, {distance}." / "Listen close. They say {what} is to the {direction}, {distance}. You didn't hear it from me." / "Take this one as a gift. The fellow who told me swore {what} was to the {direction}, {distance}."
   - Vague lines unchanged.
2. `Plugins/DelveDeeperContent/Content/Data/seer_lines.json`: the `what_nouns` block (read only by the rumour filler) is replaced by two blocks used only by the rumour:
   - `hobb_rumour_nouns`: ore_lift "the old ore lift", chest "a chest someone left behind", hidden "something hidden", boss "the bandit boss", body "someone's body", monster "something with teeth".
   - `hobb_rumour_distance`: very_near "close by", not_far "not far off", good_walk "a fair walk off", far "a long way off".
   - The seer's own `distance_words` ("very near", "not far", "a good walk", "far") are unchanged; the seer's hints still use them. The PROPOSAL note in that file names the new keys and the reviewer file.
3. `Source/DelveDeeperTest/DDSeer.cpp` (FillRumour): noun lookup now reads `hobb_rumour_nouns`; distance lookup now reads `hobb_rumour_distance`. Seer hint code untouched.
4. `Source/DelveDeeperTest/DDSeer.h`: comment updated to the new key names.
5. `Tests/t008_day_play_test.py` line 99: the distance list is built from `hobb_rumour_distance` (was `distance_words`).

Not changed (see ISSUES): `npc_dialogue.json` lines 36-40 (`hobb_rumour` action and the town subject lines); `hobb_lines.json` (an older copy that DDWatchers does not read; its blanks note says rumours "use the same words as the seer's lines", now out of date); `watchers.json` `rumour_by_band`.

## Answer: is `rumours_by_stage` still read?

No. It is not read by the game. Grep of the project (excluding Saved) for `rumours_by_stage` and `rumour_by_band` finds: the block itself at watcher_lines.json line 232; a changes note at lines 28-31; and the key `rumour_by_band` in watchers.json line 148. No Source file, Test file or Blueprint-side reference reads either key. The live rumour source is `hobb_bands` only. I did not delete it: the brief did not ask for removal, and the decision belongs to the Systems Analyst or Producer (ISSUES).

## Build

- Attempt 1 (`work/unreal_logs/build_20261227T031018Z.log`): FAILED in DDMenuCreate.cpp, `Widgets/Layout/SVerticalBox.h` not found. That file is not mine. My files (DDSeer, DDTalk, DDTalker, DDWatchers) compiled in that run.
- Wait two minutes, then attempt 2 (`build_20261227T032128Z.log`): FAILED in DDMenuCreate.cpp again, now `Widgets/Layout/SBoxPanel.h` not found. Another agent was still editing that file.
- Wait two more minutes, then attempt 3 (`build_20261227T032934Z.log`): Result Succeeded, "Target is up to date", exit 0. The DLL `Binaries/Win64/UnrealEditor-DelveDeeperTest.dll` is newer than every file I edited, so it was linked after my last edit. The link itself was done by a build whose log is not one of mine; I did not verify which build it was.

## Test

- Run: `orchestration/unreal_test.sh t008_day_play_test.py`, once.
- Log: `work/unreal_logs/test_t008_day_play_test_20261227T033636Z.log` (0 bytes; the runner wrote nothing to it. The editor log is `Saved/Logs/DelveDeeperTest.log`, read through editor_log.py).
- Results: `work/unreal_logs/shots/test_t008_day_play_test_20261227T033636Z/t008_day_play_test_results.txt` (49 rows, all PASS except INFO rows; END PASS).
- Relevant rows: "rumour first day" PASS (neutral vague line); "rumour friend ask 2" PASS, said "I'll tell you what I've heard. A chest someone left behind is to the south-west, close by. Or near enough." (the new friendly line with filled blanks, capitalised correctly); "rumour useful filled" PASS (friendly Hobb said a useful rumour with its blanks filled); save and load and second-character rows PASS.
- Screenshots: 6 files in the same shots folder. Not viewed by me; the change is text only.
- Editor log (`python3 -I orchestration/editor_log.py`): 4 items. D3D12 TSR warning (driver, not this change); two DDEVENT minimap footprint overlap warnings (foreman_office/puzzle_clue_site, smelter_hall/puzzle_controls_site), already known from the last run; one CharacterMovement warning ("Max iterations 8 hit ... DDDemoCharacter_0", Walking). The CharacterMovement one is new to me in this run; I did not investigate it and it does not touch the rumour text.

## NOT RUN

- Allied useful rumour line: the day-play test does not reach allied. Its three lines are checked by the filler code only (STATIC).
- Blur split: friendly lines are blurred in code (kBlurPercent 25), allied exact; the test did not check the blur on the words. Open per the earlier report.
- Narrative look at the final text in game context: not done by me; it is for the reviewers.

## Open ISSUES

- Narrative Designer: check the applied wording; check "someone's body" for dead characters; decide whether npc_dialogue.json `hobb_rumour` lines and hobb_lines.json need the same wording.
- Systems Designer: neutral useful line (never reached now); blur split for friendly/allied; whether rumours cost coin; whether asks are capped.
- Systems Analyst or Producer: whether `rumours_by_stage` and `rumour_by_band` in watchers.json should be removed (both unread).
- Producer: the `_status` line at watcher_lines.json line 329 says "except the three rumour lines marked in changes_T008"; more rumour lines changed now, so the note is out of date.
- Producer: the build is blocked by DDMenuCreate.cpp (missing `Widgets/Layout/SBoxPanel.h`), not my file; someone must fix it before the next full build.

FACT-FINDERS: Narrative Designer - review the applied Hobb rumour wording in watcher_lines.json hobb_bands and the new seer noun and distance blocks, and say whether npc_dialogue.json hobb_rumour lines and hobb_lines.json need the same change, because the words changed in game text and the reviewer's proposal is now in play.

STATUS: built
OUTPUTS: work/T008/software_report_sw-hobb-rumour-words.md; Plugins/DelveDeeperContent/Content/Data/watcher_lines.json; Plugins/DelveDeeperContent/Content/Data/seer_lines.json; Source/DelveDeeperTest/DDSeer.cpp; Source/DelveDeeperTest/DDSeer.h; Tests/t008_day_play_test.py (all under /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/); work/unreal_logs/build_20261227T032934Z.log; work/unreal_logs/test_t008_day_play_test_20261227T033636Z.log; work/unreal_logs/shots/test_t008_day_play_test_20261227T033636Z/t008_day_play_test_results.txt
ISSUES: see Open ISSUES above (owners: Narrative Designer, Systems Designer, Systems Analyst or Producer, Producer).
