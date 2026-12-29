I'm sending my answer now. I read the code around the backup, the death page and the game's startup.

---

**Version 1 · T008 · Development Systems Analyst · inquiry T008-inquiry-systems-qa-menu-1-1 (piece: rest)**
Inputs read: the inquiry brief, `work/T008/fact_finding/qa-menu-1.1-ctp.md`, and in the game code: `DDGameStore.cpp` (891–905, 1074–1129, 1275–1355), `DDMenu.cpp` (140–168, 482–520, 595–625, 695–730, 1060–1135), `DDDemoGameMode.cpp` 170–219, `DDBodies.cpp` 404–466, `DDMenuCreate.cpp` 758–780. I did not read the QA reply or its brief in full, or the qa-menu-2 reply.
Evidence: STATIC (I only read the code; nothing was run).

## Summary
Your decision is sound: no restore button on the death page. But one of the two fallback routes in your draft doesn't exist in this build. There is no start menu. When the game starts with nothing loaded, it opens the character creation page (`DDDemoGameMode.cpp` 199–207). The Restore button only acts on the game that is currently loaded (`DDMenu.cpp` 1124, `CurrentGame(Hooks)`). To restore a game you first have to load it. Loading a game whose active hero is dead opens the death page straight away (`DDMenu.cpp` 160–162), and Esc does nothing there (497–500). So "start the game again and restore from the start menu" leads back to the same death page. The one route that works is: from the death page, either Switch to a living hero or make a New Character, then open the pause menu, go to Save & Load, and press Restore. No player is truly stuck, as long as making a new hero from the death page makes that hero the active one and closes the menu. The code suggests it does, but nobody has run it, and that is the one thing QA has to prove.

## What I noticed
- **The backup is a separate file and play never overwrites it** (observed: `DDGameStore.cpp` 1275, "Never rotated, never read by play or autosave"). So the CTP's open question about what dying does to the autosave mostly doesn't matter for backups. The autosave does save the dead state, and the previous autosave becomes `autosave_previous` (`DDGameStore.h` 61, and the 20-second timer at 900–905). This is inferred from the code: after about two save cycles following a death, both autosave files hold the dead hero. So "Load autosave" does not rescue anyone. Only a backup the player made earlier does.
- **A backup covers the whole world, not one hero** (observed: `MakeBackup` writes the whole `Game`). Restoring rolls back every hero, the day and the relationships. Restore is also refused while the night's judgments are running (1309–1313). On a dead hero's page that refusal could show up right after a Wait.
- **No backup means no restore at all** (observed: 1124–1126 shows "No backup yet."). For a player who never pressed Backup, a glitch death can only be handled the GDD's way: Wait, Switch, or a new hero. That fits "deliberately clunky", and the player should be told so.
- **The CTP's "trap" (a lone hero who can't pay the fee) is not a softlock.** New Character is always on the death page (`PressNewCharacter`, 601–608), and the GDD names that as Switch's way out. It is a hard road (a fresh level-1 hero has to earn the fee), but it is a road. This is inferred: I didn't check what a new hero starts with in gold, or the fee amount.

## Questions I asked
- *When would this cause a problem?* The "restart and restore" route fails in the exact case it was meant for: a game whose active hero is dead.
- *What is another alternative?* Only one route works: Switch or New Character, then pause, Save & Load, Restore.
- *How do we know the truth?* Only by running it. Two hops have never been run: Begin on the creation page after a death, and Esc to the pause menu after a Switch.

## What I looked into
I read the code myself. I sent no helpers and ran no web searches, because the code answered the question.

## Questions for the developer
- If a player never made a backup, is a glitch death supposed to go through Wait, Switch or a new hero like any other death? (I read "deliberately clunky" as yes, but that is a reading, not a ruling.)

## Proposals
- **PROPOSAL (no change to constraints):** Change the draft's second route. Instead of "restart and restore from the start menu", write "from the death page, New Character (or Switch), then Esc, Save & Load, Restore backup". In the short QA run, press only menu buttons and check four things: (1) Begin after New Character makes the new hero active and closes the menu; (2) Esc then opens the pause menu; (3) Restore brings the dead hero back alive with the backup's day and gold; (4) about 40 seconds after a death, both autosave files hold the dead state. Another option is a "Restore backup" link on the creation page when it was opened from the death page. That changes UI placement and makes backups less clunky, so it is the team's call (the lead has delegated design decisions for T008), and I'd hold it unless the run fails.

STATUS: done
OUTPUTS: none
ISSUES: Producer: the draft's "start the game again and restore from the start menu" route doesn't exist (no start menu; Restore only acts on the loaded game; loading a dead-hero game reopens the locked death page). Replace it with the New Character / Switch, then pause, Save & Load route, and have QA run it with menu buttons only. QA Tester: also confirm that both autosave files hold the dead state after a death. Not checked by me: the gold a new hero starts with versus the revival fee, the QA 50-of-54 result, and the qa-menu-2 reply.
