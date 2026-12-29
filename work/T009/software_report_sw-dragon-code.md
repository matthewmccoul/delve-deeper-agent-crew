Version 1 | Task T009, job sw-dragon-code (piece: dragon) | development-software-engineer | Status: built
Inputs read: work/T009/briefs/T009-sw-dragon-code.md (with T009-narr-dragon, T009-curator-dragon, T009-sw-dragon-in for the hand-offs); DDTalker.h/.cpp, DDDemoInteractable.h, DDSceneLayout.cpp (parts); agent_design/3d_model_pipeline/11_engine_notes.md.
Evidence: the build is EXECUTED (log below). Game behaviour is STATIC (code read), not run.

# Dragon code: knock-knock jokes and the fire after the punchline

**What the player will see:** they walk up to the dragon in town and press E, once per line. Dragon: "Knock knock!" Player: "Who's there?" Dragon: the setup. Player: "<setup> who?" Dragon: the punchline. Two seconds later the dragon plays FireBreath once and goes back to Idle. This happens even if the player has walked off. The next E starts a new joke, never the same one twice in a row.

## Pieces
- Contract: `work/T009/code/contracts/dragon.md`.
- **joker** (Haiku coder, batch dragon1, $0.03). New files `Source/DelveDeeperTest/DDDragonJoker.h/.cpp`, class `ADDDragonJoker : ADDDemoInteractable`, and three small edits to `DDSceneLayout.cpp`:
  - the include;
  - `TalkIdFor`: model `dragon` maps to `dragon`;
  - `AddTalker`: for `dragon` it spawns the joker on the figure with `FindIdleClip("dragon")` and `FindClip("dragon","FireBreath")`, and destroys it if `Configure` fails.
  - DDTalker is untouched. The player's lines carry the player's name (from the store, or "You" if there is none). The fire delay is `FireDelaySeconds = 2.0f` in the header.
- **joker-fix1** (Haiku coder, batch dragon2, $0.01). The first build failed with C4458: locals `Id` and `Mesh` hid members of ADDDemoInteractable. The coder renamed them to `NpcId` and `SkelMesh`.
- **import** (Haiku coder, batch dragon1, $0.02). New file `Tests/t009_dragon_import.py`, modelled on t007_import.py:
  - imports `work/T009/assets/dragon/dragon.glb` to `/Game/T006/dragon` and reports whether the idle and firebreath clips are there;
  - makes `M_dragon_fire` (translucent, opacity 0.35) and puts it on every slot whose slot or material name contains "fire";
  - prints `T009 IMPORT OK` or `T009 IMPORT FAILED: <why>`.
- **My part:** the contract, the briefs and the review. I wrote no code.

## Review
Both pieces match the contract: names, signatures, the five steps, the timers, the feed (`ADDDemoDirector` and then `ADDTownFigure` `PostTalk`, the same as ADDTalker), and the edits to DDSceneLayout kept to three. The only fault was the shadowing error above, and the coder fixed it.

## What I ran
- `orchestration/unreal_build.sh`, first run: failed, three C4458 errors. Log: `work/unreal_logs/build_20261229T062142Z.log`.
- `orchestration/unreal_build.sh` after the fix: **Result: Succeeded**, EXIT=0. Log: `work/unreal_logs/build_20261229T062306Z.log`.
- `run_check.sh python3 ... ast.parse` on t009_dragon_import.py: printed "parsed", EXIT=0.

## Not run, and it matters because...
- **The import script** has not run in Unreal, because dragon.glb does not exist yet. The material calls (`blend_mode`, shading model, `set_material`) have not been checked against UE 5.8. sw-dragon-in runs it: `orchestration/unreal_test.sh t009_dragon_import.py`.
- **The game itself** (jokes on E, fire after 2 s, back to Idle) has not run. It needs the model, the jokes in npc_dialogue.json and the placement, which all come with sw-dragon-in (walk_up_test.py).

## Not run, no need
- A separate C++ unit test. The build proves the code compiles, and QA tests the behaviour.

## Notes for the next jobs
- **Data shape for sw-dragon-in:** add `{ "id": "dragon", "name": "Dragon", "subjects": [], "jokes": [ {"setup": "...", "punchline": "..."} ] }` to the `"npcs"` array. With no jokes, the dragon stands there and won't talk, and the log says `T009 dragon: no jokes`.
- **The fire's material or slot name must contain "fire"** for the script to make it see-through. If it doesn't, the script prints the real slot names, and sw-dragon-in can widen the match.
- **The player's line is "<setup> who?"** (trailing punctuation stripped, then "who?"). That is my reading of the lead's "[setup], who".
- **Reach:** the joker stands at the figure's origin with a reach of 360 cm. On a 400 cm dragon, check in the walk-up that E is offered from the front.
