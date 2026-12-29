piece: doors

The storeroom door (e08) has two sets of code: the floor-door system (`DDDoors`, `UDDGameStore::AttemptDoor`), which rolls, gives XP and records the deed, and an older one in the director, which does none of that. In the older one (`DDDemoDirector.cpp`):

- 1371-1379: E opens the door as "break" and Q as "pick_lock", with no roll and no check that the hero is a thief.
- `HandleMagicInteract` (about 1453): M uses up the magic key and opens the door, with no `door:key` deed and no door log line. M is still bound (`EKeys::M`).

Read `work/T008/fact_finding/sw-night-resume-2.2-analyst.md` first. The door's marker hands its focus to the real door (`DDDemoInteractable.cpp` 24), so the old E and Q may be out of a player's reach; say whether they are, from the code. Whether or not they are: E, Q and M on this door go through `AttemptDoor` like every other door's, so that a roll decides, a thief picks, a key opens it once and the deed and XP are recorded. Take the old free way out. Solving the puzzle still opens the door as it does now. At 1180 add the Analyst's comment: the label is the puzzle's own mark, and rules read the store's `door:<method>` deed.

One more thing, small and of the same kind (`fact_finding/sw-night-resume-2.1-ctp.md`): the test switches in `DDGameStore.h`, `DebugArmNightCut` (64), `DebugSetWatcherScore` and `DebugSetTalkScore` (424-426), are in every build. Keep them for the editor and test builds, and make them do nothing in a shipping build: put the inside of each function in `#if !UE_BUILD_SHIPPING`, as the project does elsewhere, and leave the declarations, which Unreal's header tool reads. The same for `DebugSave` and `DebugLoad` if nothing a player uses calls them; say which it is. And the night cut stays armed when the loading of the watchers' settings fails, an early way out that skips the reset: reset it there too.

One short run at e08 with a warrior who has one magic key: E is a try that can fail and says so; Q says that they cannot pick; M opens the door, the key is gone, and the log has the deed. Report in ten lines: `work/T008/software_report_sw-old-door.md`.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Other engineers have files open in the same tree: save whole edits at once, and check that your files were in the build that you test. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
