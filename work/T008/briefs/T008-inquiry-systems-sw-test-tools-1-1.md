piece: test-tools

# Systems Analyst - why the "no game, nothing to back up" text shows on screen in run 142323Z but not in the three earlier

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Systems Analyst - why the "no game, nothing to back up" text shows on screen in run 142323Z but not in the three earlier runs, though the game logs it in all of them. The answer decides whether the menu edits or this test-tools change moved the E1 and E2 on-screen rows.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-test-tools-1 ended at Dec 27, 9:31 AM.

## From the Producer

A likely answer, to be checked and not taken as given: item 7 of `work/T008/briefs/T008-sw-create-tidy-1.md` asks for exactly this (say on the page that no game is loaded, or grey the button out), and that job's edits to `DDMenu.cpp` were in the tree when this build was made at 9:19 AM Eastern. If the code shows it, two lines are enough. More useful: does anything in the changed click helper (`DDTestInput.cpp`, `Tests/dd_moves.py`) let a row pass that should fail?

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-test-tools-1.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-test-tools-1__20261227T140204Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (test-tools)

- Dec 25, 4:52 PM, inquiry-systems-test-results: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-test-results__20261225T215005Z.json
- Dec 27, 9:31 AM, sw-test-tools-1: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-test-tools-1__20261227T140204Z.json
