piece: whole-game

Fix a stuck screen. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Route: death page, Switch, New Character, then Back. `CloseCreation` (DDMenuShop.cpp, Back is near lines 753-756) closes the menu and clears nothing: the screen stays black, the dead hero stays active, and `bHeldAfterDeath` stays true, so a second death starts no death sequence (`StartDeathSequence` returns early). This was read from code and not run.

Wanted (crew decision, work/T008/packets/crew-decisions.md): Back returns to the death page when creation was reached from a death. Back from creation otherwise stays as it is.

Accept when one editor test dies, picks New Character, presses Back, sees the death page, then creates a hero, and a second death shows the death page again. Press the real menu buttons where the test can.

Other engineers are working in this tree at the same time. Read first: the Analyst's answer in the reply of T008-inquiry-systems-ctp-after-death under agent_design/tests/logs/. Stop limit: one build and test cycle, one fix, one more.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
