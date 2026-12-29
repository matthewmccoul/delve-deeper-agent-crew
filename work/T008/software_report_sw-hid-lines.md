version: 1 | task: T008 | piece: hidden | author: development-software-engineer | status: built | inputs: work/T008/briefs/T008-sw-hid-lines.md, work/T008/qa_report_qa-town.md, work/T008/fact_finding/sw-xp-button-3.1-analyst.md, temp notes (T008) | evidence: STATIC, BUILD, EXECUTED (logs cited)

1. Fix 1, hidden place's own found_line: DDGameStore_World.cpp SearchHidden (~1334-1342) says the spot's found_line, else the generic hidden_<kind> line. STATIC only: hid_01 was never found (0 finds in 122 F presses over runs 1-3), so the line is NOT SEEN on screen. The brief's picture of one found place is NOT OBTAINED.
2. Fix 2, Hobb's rumour kept in save: DDGameTypes.h (FDDHobbRumour, FDDGame.HobbRumours), DDWatchers.cpp/.h (RumourSnapshot, SetRumours, ClearRumours), DDGameStore.cpp (save/load hobb_rumours). EXECUTED, PASS in runs 2 and 3: day 1->1 and identical text after load. Pictures: Saved/Screenshots/T008/hid_hobb_before_load.png, hid_hobb_after_load.png.
3. Fix 3, rest lines in the message log: DDMenuShop.cpp BuildInn (~677-681) and BuildRest (~990) say rest.wake on a successful rest; DDChest.cpp UDDChestSubsystem::Say falls back to the town figure's PostTalk, because the town has no director (AddMessage was private: C2248, fixed). EXECUTED and ON SCREEN in run 3: "Info: You wake rested." in Saved/Screenshots/T008/hid_inn_after_night.png. Dungeon success line: STATIC only (not run).
4. Fix 4, miss-chance label: DDMenuPack.cpp (~286) uses ui.char.miss_ref ("Miss chance {pct}% (unarmored foe)", words.json line 132), pct = MeleeMissPctOf. STATIC only. The Character page never opened in runs 2-3, so NOT VERIFIED on screen. The decision (PROPOSAL A) is the Systems Designer's to record; I have not recorded it.
5. Builds (work/unreal_logs/): build_20261227T102242Z.log up to date EXIT 0; build_20261227T104754Z.log FAILED C2248 EXIT 6 (fixed); build_20261227T104812Z.log Succeeded EXIT 0. Evidence: BUILD (binary not inspected).
6. Runs (work/unreal_logs/): run 1 test_t008_hid_lines_test_20261227T102931Z.log EXIT 0 (go-down check was a test bug, fixed); run 2 test_t008_hid_lines_test_20261227T104043Z.log EXIT 0; run 3 shots folder shots/test_t008_hid_lines_test_20261227T105105Z/ (editor.log, t008_hid_lines_results.txt, 100 rows, EXIT 0). The top-level run 3 log is 0 bytes.
7. Search anomaly, OPEN: 0 finds in 122 F presses (12 + 30 + 80). Checked STATIC: the search keys load (rules.json 401-413), no DDRules warning, hidden.json loads, FinishSearch runs each press (DDEVENT search found=nothing), reach is 350 cm against a 400 cm limit, the chance floor is 5% (about 0.2% to miss 122 times by chance). Cause not found; balance NOT changed.
8. Step D (Character page): the test opened it in the dungeon after go_down, and the page did not open. Likely cause, unconfirmed; the next check would open it in town.
9. NOT RUN: hid_01 found-line picture; Character miss row picture; dungeon rest success line; the search cause. No fourth run: the brief asked for one short run, and no stated reason is enough yet.
10. Pictures are in DelveDeeperTest/Saved/Screenshots/T008/ (not in work/); nothing in this report was tested by QA.

OUTPUTS: work/T008/software_report_sw-hid-lines.md
ISSUES:
- Search anomaly (0 finds in 122 presses): Software Engineer and Systems Analyst, next run needs a stated reason.
- Miss-chance decision (PROPOSAL A, label "Miss chance {pct}% (unarmored foe)"): Systems Designer records it in work/T008/design/decisions-rules.md.
- Footprint overlaps in the minimap (foreman_office / puzzle_clue_site at 5,2; smelter_hall / puzzle_controls_site at 6,4): World Designer.
- t008-giant-chests.md was not read (truncated in the hook output): Producer.
- Character page step D: Software Engineer, next run in town.
- FACT-FINDERS: Development Systems Analyst - 122 F presses found nothing for hid_01 at a 5-6% chance, though the hidden list loads, the reach check passes and each press runs FinishSearch. Is Hidden() populated at runtime, and should each miss be logged per spot for testing (diagnostic only, no balance change)?
STATUS: built
