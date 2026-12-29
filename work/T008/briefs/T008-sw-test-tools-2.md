piece: test-tools

Four small mends, so that the last checks can be trusted. Read `work/T008/fact_finding/sw-test-tools-1.1-analyst.md`, `work/T008/fact_finding/sw-fight-view-5.1-analyst.md` and Watch 25 and Watch 26 in `work/T008/analysis/systems_08.md` first.

1. **The reader looks only at the game.** The helper that reads the words on the screen walks every window, the editor's own panels too. Give it the scope the click already has: the game's own view.
2. **A row can ask for new words.** Give the helpers one easy way to check that an exact sentence is on the page now and was not there before the press. A check in the menu test passed on words left over from the press before it.
3. **Old tests still click.** When part of a button's words matches two buttons, click the first, as before, and write a loud line in the log that names both. Refuse only when the step asks to be strict. Say in the report how a step asks for it.
4. **The dead stay down.** `DDGameStore_Play.cpp`: `HealCharacter` and `UseItem` do nothing for a character with `bDead` set (Proposal A of the second report). Revival keeps its own way and must still work.

One build and one run: the menu test (`t008_qa_menu_4_test`), with its two backup rows changed to exact sentences that are new since the press. The debugSAVE row may then fail truthfully: that command is not in the packaged game, so leave it and say so. In the same run, let a hero die, try to heal it (nothing happens), and revive it at the healer or by the game's own revival call (HP and life both come back). Ten lines at most: `work/T008/software_report_sw-test-tools-2.md` in the crew folder, `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/`.

A package is being made while you start, and it holds the build turn: `unreal_build.sh` waits for it by itself. sw-fight-view-6 is running a test in the same tree and may still edit `DDDemoCharacter.cpp`. Save whole edits at once, and if a build fails in a file that is not yours, wait a few minutes and build again. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
