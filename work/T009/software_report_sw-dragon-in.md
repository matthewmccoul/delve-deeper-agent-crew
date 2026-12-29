# Software report: T009-sw-dragon-in (piece: dragon)

- Version: 1
- Task: T009-sw-dragon-in
- Author: development-software-engineer (Opus coordinator, Haiku coders)
- Status: built
- Inputs read: the brief `work/T009/briefs/T009-sw-dragon-in.md`, `work/T009/design/dragon_jokes.json`, `dragon_place.json` and `.md`, `work/T009/fact_finding/curator-dragon.1-research.md`, `work/T009/software_report_sw-dragon-code.md`, `work/T009/analysis/digest.md` and `thoughts.md`
- Evidence: EXECUTED where a log is named; everything else STATIC

## What the player sees now
In town, a dragon stands 250 cm east of the dungeon arch and faces the road (the arch itself is clear). Walk up and the prompt says "E  Talk to Dragon". E moves the joke along: "Knock knock!", "Who's there?", the setup, "<setup> who?", the punchline. On the punchline the FireBreath clip plays (its 2 s wait is inside the clip), then he goes back to his Idle loop.

## What the pieces did
| Piece | Batch | Result | What it changed |
|---|---|---|---|
| in-data | dragon-in1 | built ($0.012) | `Content/Data/npc_dialogue.json`: added the "dragon" entry with all 10 jokes from the design file, as the last entry in npcs. `Content/Data/town_layout.json`: added the dragon line from `dragon_place.json`, after mysterious_figure. |
| in-code | dragon-in1 | refused ($0.007) | The coder thought the a7_submission path might be an older copy. I added a "path confirmed" paragraph from the t009-t010 note to the brief. |
| in-code | dragon-in2 | built ($0.010) | `DDDragonJoker.cpp:172`: the punchline now calls `StartFire()` directly, with no code delay. `DDDragonJoker.h`: removed `FireDelaySeconds`. `Tests/t009_dragon_import.py:74`: the fire material match now takes "fire" or "flame". |

My own part:
- I wrote the two briefs and reviewed the results against the brief.
- I checked with Grep: no `FireDelaySeconds` is left, `StartFire();` is at line 172, and "flame" is at import script lines 67 and 74.
- I set `Tests/walk_up.json` to walk up to the dragon and press E five times. This is a settings file, not a test script.

## What I ran (EXECUTED)
1. `orchestration/unreal_build.sh`: Succeeded, EXIT=0. Log: `work/unreal_logs/build_20261229T064257Z.log`.
2. `orchestration/unreal_test.sh t009_dragon_import.py`: EXIT=0, "T009 IMPORT OK". Log: `work/unreal_logs/test_t009_dragon_import_20261229T064421Z.log`.
   - Imported: the skeletal mesh, the skeleton, the clips dragonIdle and dragonFireBreath, and 8 materials.
   - Both fire material slots (6 and 7: flame and flame_core) were set to `/Game/T006/dragon/M_dragon_fire`, with opacity 0.35.
3. `orchestration/unreal_test.sh walk_up_test.py`: EXIT=0. Log: `work/unreal_logs/test_walk_up_test_20261229T064728Z.log`. Results: `work/unreal_logs/shots/test_walk_up_test_20261229T064728Z/walk_up_test_results.txt`.
   - The dragon was found (DDDragonJoker_0), and the prompt read "E  Talk to Dragon".
   - The five E presses gave: "Knock knock!", "Who's there?", "Hoard", "Hoard who?", "Hoard you knocking, so I thought I'd say hello!".
   - In `side_by_side.png` and `last_moment.png` he is idling, and no fire shows on his body or head while idle. The joint-scale hide works, so no fallback was needed.
   - At 16.8 s, after the punchline, his head rears up into the breath pose. Then he settles back into Idle (19 to 23 s).
4. Editor log: one warning only, the known old one ("TSR 16-bit VALU is disabled on NVIDIA..."). No new warnings or errors.

## Review findings
- The 10 jokes match the design file, and the player's line is "<setup> who?".
- The dragon's layout line matches `dragon_place.json` exactly.
- The punchline calls `StartFire` with no extra delay. `FireTimer` is still declared, and BackToIdle still uses it.
- No duplicated logic and no name mismatches.

## Not run, and it matters because...
- **The fire itself after the punchline is not confirmed by eye.** The walk-up camera stood 300 cm away and looked level at the dragon. In the breath pose his head goes to the top of the frame. At 35% opacity against the sky, the flame cannot be told apart in the downscaled frames. QA should look from a few metres back with the view tilted up, for example with the hands, `orchestration/hands.py`. I did not rerun it for a better picture, per the working note.
- **His place beside the arch was not seen in a picture from this run.** The walk-up looks at him and not at the arch. The position comes from `dragon_place.json` (STATIC). He collided as "solid", and the walk stopped at 300 cm.

## Not run, no need
- No timing of the 2 s wait. It lives inside the clip, and the brief asks for no code delay.
- No new test scripts, per the brief.

## Gap table
This was a standard job, not S0 or S1, so there is no gaps.json. Everything the brief asked for is built:
- jokes in the data;
- the layout entry;
- the import, with "fire" or "flame" accepted;
- the clip starts at the punchline;
- Idle loops;
- the fire is hidden in Idle.

## Ledger rows to look at
`agent_design/tests/run_ledger.csv`, label prefixes `T009-sw-dragon-in` and `T009-coder-dragon-in` (batches dragon-in1 and dragon-in2).
