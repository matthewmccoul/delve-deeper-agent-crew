# QA review: door-sleep

- version: 1
- task: T008-qa-door-sleep (piece: door-sleep)
- author role: development-qa-tester
- status: reviewed; one editor run made (EXIT 0). The hero died partway through, so items 3 (pick), 4 and 5 are NOT RUN.
- inputs read: `work/T008/briefs/T008-qa-door-sleep.md`; `work/T008/software_report_sw-door-sleep.md` (says built, build EXIT 0); `Plugins/DelveDeeperContent/.../Core/ddfloor_doors.cpp`, `Public/DDFloorDoor.h`, `Source/DelveDeeperTest/DDDoors.cpp`, `DDDemoDirector.cpp`; `Tests/dd_moves.py`, `Tests/door_sleep_test.py`, `Tests/t008_locks_test.py`, `Tests/t008_qa_hidden_doors_test.py`; T008 temp notes.
- evidence label: EXECUTED for the run rows (logs below); STATIC for the code findings.

The lead's words: "make the doors sleep until something opens, closes or shakes them".

## Run

- Script (mine): `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/qa_door_sleep_test.py`
- Command: `orchestration/unreal_test.sh qa_door_sleep_test.py`. EXIT 0. Script END PASS. 44 rows.
- Wrapper log: `work/unreal_logs/test_qa_door_sleep_test_20261228T055440Z.log`
- Run folder (results copy, editor.log, timed shots): `work/unreal_logs/shots/test_qa_door_sleep_test_20261228T055440Z/`
- Results: `Saved/Screenshots/T008/qa_door_sleep_test_results.txt` (project folder)
- Hero: thief "Pip", from `hero_in_dungeon()`, in DemoLevel. Stood with a 150 cm teleport on the door's axis.
- What counts as asleep: `IsActorTickEnabled()` read across all 82 `DDFloorDoor` actors, polled every 0.5 s.

## Cases and results

| case_id | spec_ref | expected | method | result | notes |
|---|---|---|---|---|---|
| 0 | lead's words | at rest, no floor door ticks | EXECUTED | pass | 82 doors, 0 ticking |
| 1a | brief 1 | E on plain e03 wakes it | EXECUTED | pass | the game's own E key |
| 1b | brief 1 | swings all the way, then sleeps | EXECUTED | pass | hinge 0→90, asleep at the end |
| 1c/1e | brief 6 | 0 ticking | EXECUTED | pass | |
| 1d | brief 1 | hero walks through | EXECUTED | pass | 762 cm past the line, W key |
| 1f | brief 1 | E close wakes it | EXECUTED | pass | |
| 1g | brief 1 | shuts all the way | EXECUTED | pass | exact shut pose, then asleep |
| 1h/1j | brief 6 | 0 ticking | EXECUTED | pass | |
| 1i | brief 1 | shut door blocks | EXECUTED | pass | W 3 s, did not cross, closest 38 cm |
| 2a | brief 2 | told to close with the hero in the opening: waits | EXECUTED | pass | E from inside the opening did not reach the door, so `ToggleDoor` was called directly (test setting). It stayed awake and open for 2 s |
| 2b | brief 2 | closes once the hero steps out | EXECUTED | pass | shut pose, then asleep |
| 2c | brief 6 | 0 ticking | EXECUTED | pass | |
| 3a | brief 3 | stuck e13: failed blows shake it | EXECUTED | FINDING (not fail) | blows 1–4 failed with no wake and no leaf movement. No game code shakes a door on a failed try (finding F1) |
| 3c | brief 3 | blow 5 broke it: wakes, swings, sleeps | EXECUTED | pass | it swung to -90 and slept |
| 3d | brief 6 | 0 ticking | EXECUTED | pass | |
| 3f | brief 3 | a shake wakes a sleeping door, it comes back to rest and sleeps | EXECUTED (direct `Shake()` call) | pass | asleep before, woke, leaf moved, back to rest, asleep after. Called directly because no game action calls Shake |
| 3g | brief 6 | 0 ticking | EXECUTED | pass | |
| 3h/3i | brief 3 | locked e45: picks, then open | — | NOT RUN | the hero was dead (see Setup trouble) |
| 4a | brief 4 | hidden e09 found: shows, wakes | EXECUTED (test call) | pass (wake only) | 10 Unlock casts never found it, so the test called `mark_secret_door_found` and reveal (not the game's own action). Revealed False→True; it woke on reveal |
| 4b–4f | brief 4, 6 | opens, can be walked through, sleeps | — | NOT RUN | ran while the death page had the world paused. The script logged FAIL rows, which are void: a paused world cannot tick a door to rest or move a hero |
| 5 | brief 5 | save with one open, load | — | NOT RUN | e45 was never opened; the hero was dead |

## Pictures (looked at)

- `Saved/Screenshots/T008/qa_door_sleep_test_001_plain_open.png`: e03 is open, with the leaf swung flat beside the right jamb. The doorway is clear, and you can see through it to the room and a far door. The torch is lit and HP is 9/9.
- `Saved/Screenshots/T008/qa_door_sleep_test_002_plain_shut.png`: e03 is shut, the planked leaf fills the doorway with no gap, and the iron bands line up. The log reads "A fight! You stand your ground." with an "X: Flee" prompt: a fight had already started there. The debug readout lines don't count.
- Timed shots `shot_00-57-39.png`, `00-58-10.png`, `00-59-11.png` show the "You have died." Wait / Switch / New character page. There were no other popups.

## Setup trouble (NOT RUN, never FAIL)

At 05:56:14 the editor log shows `DDEVENT death c1 day=1 spot=None` after `T007 creature fig_enc_hidden_1 strikes c1` (19 strikes, 05:55:52–05:56:14). A creature from the hidden-cache area by e13 attacked the 9-HP thief while the test stood at the stuck door. After that the input log reads `page open: yes (death); world paused: yes` for every key press. So every row after 3f ran in a paused world. My script healed between steps, but that was not enough. A re-run should keep the hero alive: heal before each step, or clear or avoid that encounter, or use a hero who cannot be hurt.

## Findings (to the Producer for routing)

- **F1. No game action shakes a floor door on a failed try.** Class: design finding, routed to the Systems Designer, then the Software Engineer if they want it. STATIC: the only call to `ADDFloorDoor::Shake` is `DDDoors.cpp:158`, in `FinishJob` after a failed timed break, and `DDDoors::Break` has no callers. The Director's BreakTarget returns on failure with no shake. EXECUTED: 4 failed blows on e13 made no wake and no movement. This is older than the sleep change, and the shake on a failed try is a T006 PROPOSAL, not an approved rule, so it cannot fail. The sleep change itself does wake on Shake (3f).
- **F2. A door opened with E may load shut** (unverified). Class: bug candidate, Software Engineer. STATIC: SyncDoors ForceOpens only the doors the store marks open, which are unlocked or broken ones. So a plain door, or a found secret door, opened with E is probably not saved as open. GDD 04 says autosave keeps "map discovery … encounter state". Not executed; check 5 should test it. This is older than the sleep change.
- **F3. Test setting: the hero dies during long door tests.** Class: process. Owner: QA (my script), with Producer awareness.

## What works

The sleep change does what the lead asked wherever this run could reach. Doors sleep at rest, with 0 of 82 ticking. A door wakes on an E open and an E close, swings fully, and sleeps again. The held close waits for the hero and then shuts and sleeps. A break wakes the door, it swings, and it sleeps. A direct shake wakes a sleeping door, which returns to rest and sleeps. A reveal wakes the door. A shut door still blocks and an open one lets the hero through. After every finished step, 0 doors were ticking. Nothing failed for a reason tied to sleep.

## Verdict

Approve, with a follow-up QA run needed for 3 (pick then open), 4 (found door opens and is walked through) and 5 (save and load). Those were not tested, not failed. By the code (STATIC), each of them goes through `WakeUp()` (`OpenFromUnlock`, `Reveal`, `ForceOpen`), the same path that passed here.

STATUS: built
OUTPUTS: work/T008/reviews/qa-door-sleep.md; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/qa_door_sleep_test.py
ISSUES: follow-up QA run for items 3-pick, 4, 5 with a hero kept alive (Producer); F1 to Systems Designer; F2 to Software Engineer.

REVIEW: approve
