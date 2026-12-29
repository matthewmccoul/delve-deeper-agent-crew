I've read the review, the test script, the map data and the game's code. Here is what I found.

## Summary
I think the hero died because of where the test put them, not because healing was too weak. The script stood the thief on cell (7,5), the side of door e13 it calls `STUCK_NEAR`. In the map data, (7,5) is the "Hidden cache" room, the home of the encounter `enc_hidden_cache` (a mon_type_1 monster). The test called that creature, then kept moving the hero back onto its doorstep for every blow on the door. The script did heal before each blow (about every 4.5 s), but the log shows 19 strikes in 22 s against a 9-HP thief. No heal between steps can keep up with that. The game has no switch that makes the hero unhurtable and no call to hold a creature back, so a re-run has to change where the hero stands or what happens to the creature. The best question is whether door tests should start by checking that the cell has no encounter.

## What I noticed
- **Where the hero stood (STATIC, observed).** In `Tests/qa_door_sleep_test.py:44`, `STUCK_NEAR = (7, 5)`, with the comment "e13 hidden_cache side (toll_hall (8,5) is the far side)". In `Plugins/DelveDeeperContent/Content/Data/floor1_map_16.json` (lines 139–157), the room `hidden_cache` at x 7, y 5 holds the encounter `enc_hidden_cache`, kind monster, `mon_type_1`. The creature's name in the log, `fig_enc_hidden_1`, matches that slot.
- **Healing (STATIC, observed).** `check_stuck` (lines 364–378) calls `stand_side()` before each blow, and `stand_side()` heals 99 (line 116). Each blow then waits about 4 s (1.5 s watching, 2.5 s pause). The review says the creature struck 19 times between 05:55:52 and 05:56:14 (`work/T008/reviews/qa-door-sleep.md`, "Setup trouble"). I am inferring the damage per hit; the log I read does not give it. But a thief with 9 HP being hit about once a second can die between two heals.
- **No safe mode in the game (STATIC, observed).** I searched `Source/DelveDeeperTest` for anything that makes the hero unhurtable, calms creatures or removes them, and found nothing. The only debug hooks are `DebugSetWatcherScore`, `DebugSetLootBias`, `DebugHeroNumbers`, `DebugRollDrops`, `DebugSetTalkScore`, saving and loading, and the night cut (`DDGameStore.h:462-470`). `HealCharacter` only heals; it does not protect.
- **What went right.** The test treated the death as setup trouble and marked the rows NOT RUN, not FAIL. It also noticed that the rows written after the death page paused the world were void (cases 4b–4f). That is the rule working.
- **The script kept running after the death.** It went on through cases 4 and 5 in a paused world and wrote FAIL rows that the reviewer then had to void by hand.

## Patterns
- More than twenty test scripts in `Tests/` each define their own `heal()` / `heal_now()` (for example `t008_locks_test.py:33`, `t008_qa_hidden_doors_test.py:62`, `door_sleep_test.py:27`). `dd_moves.py` has none. Every QA run rebuilds the same keep-alive idea, and none checks whether the cell it stands in has a monster. My guess (inference) is that this keeps happening: a death voided rows in `t008_sw_afflictions_test.py:395` and `t008_qa_run_a2_test.py:597` too.
- Where the door code stands the hero is chosen by "which side of the door", not by "which side is empty". The other side of e13 is toll_hall (8,5). I did not check whether that room has encounters of its own; it may be the bandits' toll hall.

## Questions I asked
- *What is the root cause, not the symptom?* The symptom is "heal not enough". The root cause looks like "the test stands on an encounter cell".
- *Who benefits from a shared fix?* Every QA author who writes another `heal()`.
- *What would change if this weren't here?* A door test has no need for creatures at all, so taking them out of the test costs it nothing.

## What I looked into
I started no helpers and did no web search: the records answered the question. Confidence is high that (7,5) is the creature's room, and medium that standing there is why it attacked (the log shows the strikes started while the test was at e13).

## Proposals (for the next QA brief on door-sleep; none changes constraints or authority)
- **PROPOSAL A (cheapest, no code change).** Stand the hero for e13 on the toll_hall side (8,5), after first checking in `floor1_map_16.json` that the cell has no encounter. Before each door step, read the cell's `encounters` and skip any cell that has one. Put locked door e45 and the save/load check (case 5) before e13 in the run order, so a death there cannot void them.
- **PROPOSAL B (test only).** Heal within each blow, not just before it, and use a sturdier hero (`hero_in_dungeon()` defaults to warrior). Pick and Unlock need a thief, so make one thief for those steps alone. This helps but does not fix the cause.
- **PROPOSAL C (test only).** Add a shared guard to `dd_moves.py`: after each step, check for the death page or `DDEVENT death`, and if it shows, mark every row left as NOT RUN and stop. That ends the void FAIL rows. Since QA may not edit the shared file, this needs routing to the Software Engineer or whoever owns `dd_moves.py`.
- **PROPOSAL D (game code, Software Engineer).** A test-only call that stops encounters spawning or makes the hero unhurtable. It would be the strongest fix, but the game's code has no such call now, and adding one is a change to the code, so it is the Producer's call to route.

## What nobody has checked yet
How much damage `fig_enc_hidden_1` does per hit; whether toll_hall (8,5) has its own encounter; and whether `heal_character` works while the death page is up.

STATUS: done
OUTPUTS: none
ISSUES: Producer – put Proposal A (and C if it is wanted) in the next qa-door-sleep brief, and route Proposal D to the Software Engineer if a test-safe mode is wanted. Unknown: whether cell (8,5) has encounters; QA should check `floor1_map_16.json` before the re-run.
