piece: in-code
Task: T009. Piece: in-code (second try).

PATH CONFIRMED by the Software Engineer: /mnt/c/src/a7_submission/DelveDeeperTest is the correct, current game for this task. `orchestration/unreal_project.conf` sets REPO_WIN=C:\src\a7_submission (the hand-in game, "A7 copy 3"), and the Producer's task note for T009 says code goes into this project. It is not a frozen copy. Make the edits there; do not stop to ask again.

Goal: two tiny edits so that the dragon's fire comes 2 seconds after the punchline (the 2 s wait is already inside the FireBreath clip, so the code must start the clip at once) and so that the importer makes the fire see-through (the fire materials are named `flame` and `flame_core`, not `fire`). Change nothing else.

Files to read and write (the only ones):
- /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDragonJoker.cpp
- /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDragonJoker.h
- /mnt/c/src/a7_submission/DelveDeeperTest/Tests/t009_dragon_import.py

Exact changes:
1. DDDragonJoker.cpp, line 172:
   `GetWorldTimerManager().SetTimer(FireTimer, this, &ADDDragonJoker::StartFire, FireDelaySeconds, false);`
   becomes
   `StartFire(); // the FireBreath clip holds the 2 s wait itself (the flame comes at 2.0 s into the clip)`
   Do NOT use a timer with 0 seconds: Unreal clears a timer whose rate is 0.
2. DDDragonJoker.h, line 69: delete the line `static constexpr float FireDelaySeconds = 2.0f;`. Then make sure no other line in the .cpp or .h still uses `FireDelaySeconds` (grep). Leave `FireTimer` declared even if unused.
3. t009_dragon_import.py, function `fire_slots` (lines 66-76): a slot counts as fire when its slot name OR material name, lower-cased, contains "fire" OR "flame". Update the docstring on line 67 to say 'fire' or 'flame'. Every matching slot is still collected (keep the loop as it is).

Do not touch DDSceneLayout.cpp or any other file. Do not build Unreal.

Acceptance checks (run each):
orchestration/run_check.sh grep -n "FireDelaySeconds\|StartFire();" /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDragonJoker.cpp /mnt/c/src/a7_submission/DelveDeeperTest/Source/DelveDeeperTest/DDDragonJoker.h
  (expected: one `StartFire();` line in the .cpp at the punchline step, and no FireDelaySeconds anywhere)
orchestration/run_check.sh grep -n "flame" /mnt/c/src/a7_submission/DelveDeeperTest/Tests/t009_dragon_import.py
orchestration/run_check.sh python3 -c "import ast;ast.parse(open('/mnt/c/src/a7_submission/DelveDeeperTest/Tests/t009_dragon_import.py').read());print('parsed')"

Stop limits: if you would need to read any other file, stop and report TOO-LARGE. Stop after 15 turns.
End with STATUS, OUTPUTS, ISSUES.
