piece: target-outline
The amber line around what the hero looks at is written (`work/T008/software_report_sw-outline.md`), and the Producer is building it now. Finish it. The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`.

1. A target behind a wall gets neither the line nor the prompt: one trace from the eye to the target, and nothing solid between them but the target itself. A door is its own target.
2. The line marks what the E key would act on. Monsters get none.
3. Build. Run `Tests/dd_outline.py` once and look at its pictures: a person, a chest and a door each with the line, and a chest too far away without it. Doors of the mine are `DDFloorDoor` actors (`dd_moves.find_door`).

`orchestration/unreal_build.sh` and `orchestration/unreal_test.sh dd_outline.py` need nobody's approval. Run each by itself. The other script you tried was the Producer's, and the note that named it is corrected.

Write your report to `work/T008/software_report_sw-outline-2.md`, and to no other name.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
