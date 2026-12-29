piece: dragon-import

Task T009, piece `import`, for development-software-engineer.

## Goal
Write the Unreal editor Python script that brings the new dragon model into the game: `work/T009/assets/dragon/dragon.glb`
(rigged, clips `Idle` and `FireBreath`) into `/Game/T006/dragon`, exactly the way `Tests/t007_import.py` brings its models
in, so the scene layout finds the skeletal mesh and both clips. Then make the fire see-through: every material slot of the
dragon's skeletal mesh whose slot name or material name contains `fire` (case-insensitive) gets a translucent material with
opacity `FIRE_OPACITY = 0.35` (a constant at the top). Keep the fire's colour: read the base colour from the imported fire
material if the API lets you, else use `(1.0, 0.45, 0.1)`. The model file does not exist yet; do not wait for it.

## Read (only these)
- `work/T009/code/contracts/dragon.md` (section "Import script" and "Fixed names")
- `/mnt/c/src/a7_submission/DelveDeeperTest/Tests/t007_import.py` (your model: copy its structure, paths handling, import
  options and logging style; change only what this dragon needs)
- `agent_design/3d_model_pipeline/11_engine_notes.md` (what Unreal does with such a file: alphaMode BLEND, scale channels)

## Write (only this)
- new `/mnt/c/src/a7_submission/DelveDeeperTest/Tests/t009_dragon_import.py`

Requirements: the .glb path is found the same way t007 finds its source files (if t007 uses a fixed Windows path to the
crew's work folder, use the same root with `work/T009/assets/dragon/dragon.glb`). If the file is missing, print
`T009 IMPORT FAILED: no dragon.glb at <path>` and stop. After import, print each asset made under `/Game/T006/dragon`
(class and path), print whether clips with `idle` and `firebreath` in their names exist, then do the fire material, save
the assets, and print `T009 IMPORT OK` or `T009 IMPORT FAILED: <why>`. If no slot has `fire` in its name, print
`T009 fire: no fire slot found; slots are <names>` and still end OK (the engineer decides next). The translucent material:
create `/Game/T006/dragon/M_dragon_fire` (Material, blend mode TRANSLUCENT, unlit or default lit, emissive = base colour,
opacity = a Constant expression of FIRE_OPACITY) with `unreal.MaterialEditingLibrary`, then assign it to those slots with
`skeletal_mesh.set_material(index, mat)` or by editing `materials` entries' `material_interface`; save.

## Checks
`orchestration/run_check.sh python3 -c "import ast,sys; ast.parse(open(sys.argv[1]).read()); print('parsed')" /mnt/c/src/a7_submission/DelveDeeperTest/Tests/t009_dragon_import.py`
must print `parsed` and EXIT=0. Do not run Unreal.

## Stop limits
Stop and report TOO-LARGE if you must read a file not listed. Stop after 25 turns. Reply with what you wrote, the asset
paths the script expects to create, and anything in t007 you could not mirror.
