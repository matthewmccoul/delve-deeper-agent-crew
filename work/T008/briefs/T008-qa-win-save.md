piece: whole-game

The last package check must show the win page in the packaged game. The packaged game has no test commands, so it needs a saved game that starts one key press away from the win. Please make that save. One run, one script; this is a tool for the check and not a new feature.

1. Start from `Tests/t008_toll_allied_test.py` (that route ended on the win page before). Make a Warrior "Ada", bring the bandits to allied, go down, and stand her in front of the descent, close enough that its prompt to go down shows. She must be alive, with the bandits allied, and nothing hunting her.
2. **Save before E is pressed.** Write her place with the game's own save, so that the saved place, facing and height are where she stands (`ADDDemoGameMode::SaveHeroPlace`, or `MoveCharacter` with the foot height, which is the pawn's height minus 100, and then `AutosaveNow`).
3. Prove it: load that save in the same run, and the same prompt shows again without moving. Take one picture. Do not go down before the copy is made, so that the save is not changed.
4. Copy that game's whole folder from `Saved/SaveGames/DD/<game>` (in the project `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`) to `Saved/WinSave/DD/<game>` in the same project, from inside the test script, and check that the sizes match.
5. After the copy, press E: the win page shows. One picture.

Test scripts are yours to change; do not mend the game. `unreal_test.sh` waits its own turn; sw-afflictions is testing in the same tree. Write `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/reviews/qa-win-save.md`, at most 12 lines, with the full path of the copied folder and what the game does at start when that save is there (does it load it by itself, or is there a page with a button to press?). End with `REVIEW: approve` if the save works, or `REVIEW: reject - <why>`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together.
