v1 | T008-qa-win-save | development-qa-tester | status: built | inputs: brief T008-qa-win-save.md, t008_toll_allied_test.py, DDDemoGameMode.cpp, DDMenu.cpp, DDDemoCharacter.cpp | evidence: EXECUTED, work/unreal_logs/shots/test_t008_qa_win_save_test_20261227T172345Z/ (script Tests/t008_qa_win_save_test.py, exit 0, 20/20 PASS)
- Copied save: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/WinSave/DD/20261227-122410-3DA3BD (autosave 11651 B, autosave_previous 11587 B; sizes match the source).
- What is saved: Warrior Ada, alive, HP 25/25, day 4, bandits allied (stage 4), no hunters. She stands 170 cm in front of the descent, looking level (yaw 81.9), with "E  Go down the descent" in focus.
- Load in the same run: same place and facing, same prompt, descent in focus (Saved/Screenshots/T008/t008_qa_win_save_test_001_winsave_loaded.png).
- After the copy, E gave the YOU WIN page within 0.5 s ("The bandit boss let you through for nothing"; ..._002_winsave_win.png).
- At start with this save there: the game does NOT load by itself. It opens the "Save & Load" page: New Game, plus a list of games, each with its own Load button (DDDemoGameMode.cpp ~197-211, DDMenu.cpp:628). Press Load on game 20261227-122410-3DA3BD, confirm "Load this save?", then press E.
- The packaged game reads its own Saved folder, so put the folder in <packaged game>/.../Saved/SaveGames/DD/. Not run in the packaged build: that is the package check.
- Finding (run 3): the save keeps yaw but not pitch, so a stand that needs a downward look loses focus on load. I worked around it by changing the stand. No game change. Routed to Software Engineer / UI-UX as a design observation.
- Cleanup: Saved/WinSave/DD/20261227-121743-0EB719 is stale (run 3, no focus after load). Do not use it. Runs 1-3 test games remain in Saved/SaveGames/DD.
REVIEW: approve
