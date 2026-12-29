Version: 1
Task: T008 (job sw-second-class, piece: classes)
Author role: development-software-engineer
Status: built (compile only; feature NOT RUN in the editor)
Inputs read: work/T008/briefs/T008-sw-second-class.md; temporary notes for T008 (gdd-first, t008-one-editor, t008-side-by-side, t008-write-once, t008-debug-readout, t008-giant-chests); GDD "Character Creation and Advancement", "Systems, Resources, and Progression", "Loot, Resources, and Town Services"; the game source in /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/ (DDGameStore_Play.cpp, DDGameStore_World.cpp, DDMenuPack.cpp, DDMenuShop.cpp, DDGameStore.h, DDGameTypes.h, DDRules.h).
Evidence label: EXECUTED for the compile (build log below); STATIC for the code reading; SIMULATED for the rule behaviour. Nothing here is tested.

# 1. What the brief asked

Let a hero add a second (or later) class after creation, under the GDD rule: a class can be added once its requirements (stats, race, alignment) are met. At rest the player picks which class earns XP. Each class keeps its own XP and level. The hero shows the combined XP. The hero uses the highest value any class gives (HP, mana, bonuses, proficiencies) at each class's own level. The XP cap and pending level-up apply to the selected class.

# 2. What was already in place (STATIC, no change needed)

- Data model: `FDDCharacter.Classes` (TArray of `FDDClassProgress` {ClassId, Xp, Level}) and `SelectedClass` in DDGameTypes.h.
- JSON save and load of the classes list (DDGameStore.cpp).
- `SetSelectedClass`; XP grant to the selected class; `ApplyPendingLevels` and the XP cap on the selected class (DDGameStore_Play.cpp).
- `MaxHpOf` and `MaxManaOf` take the best over held classes.
- `BestClassValue` (DDGameStore_Play.cpp, anonymous namespace) used for the melee damage bonus and spell bonus.
- InnRest and DungeonRest apply XP to the selected class.

# 3. What was built in this job

Store (DDGameStore.h, DDGameStore_Play.cpp):
- `UDDGameStore::AddClass(CharacterId, ClassId)`: refuses with no game, no character, unknown class, a class already held, a race that does not take the class (`RaceTakesClass`), or stats or alignment that do not meet the requirements (`CanTakeClass`). Adds the class at Xp 0, Level 1, grants its StartSpell (PROPOSAL, as at creation), leaves SelectedClass alone, marks changed, broadcasts.
- `UDDGameStore::ProficientInAnyClass(Character, ItemId)`: true if any held class is proficient.
- `EquipItem`: proficiency uses `ProficientInAnyClass`; an item with a `Needs` class is equippable when that class is held (not only the selected one).

Pack and Character pages (DDMenuPack.cpp):
- Anonymous helper `ProficientInAnyHeld`; the Equip button uses it.
- Character page: a "Classes" block lists each held class ("<Class>, level N, M XP"); each class not held gets a "Take <Class>" button, enabled only when the race and requirements allow it, with the reason shown otherwise.
- Removed the unused `ClassId` local at line ~394 (checked by grep; no other use in that function).

Rest pages (DDMenuShop.cpp):
- `StoreSignature` includes the active character's SelectedClass, so the page rebuilds when the XP class changes.
- BuildRest (dungeon rest Ask step): "[now] XP to <Class>" buttons when the character holds 2 or more classes.
- New `AddXpClassButtons(World, Box)`, called from BuildInn's Ask step (inn rest). Same logic as the BuildRest block.

World (DDGameStore_World.cpp):
- Anonymous helpers `BestPickBonus`, `AnyHeldClassCanPick`, `BestSearchChance` (max over held classes, each at its own level).
- Lock pick: uses the best pick bonus; "cannot pick" only when no held class can pick.
- `UDDGameStore::PickBonus` and `CanPick` use the same helpers.
- Spot search, secret door search and the search with gods' bonus use `BestSearchChance`.

# 4. Build and checks run

- Command: `orchestration/unreal_build.sh` (background, one run).
- Log: work/unreal_logs/build_20261227T064454Z.log. Result: Succeeded, EXIT=0 (EXECUTED, compile and link only).
- Recompiled: DDGameStore_World.cpp, DDMenuPack.cpp, then linked UnrealEditor-DelveDeeperTest.dll.
- DDGameStore_Play.cpp and DDMenuShop.cpp were not recompiled. Glob order check (STATIC): their .obj files are newer than their .cpp sources and newer than DDGameStore.h and DDGameTypes.h, so the linked DLL has the current code for them.
- No compile errors or warnings from the edited files in the log (STATIC grep).
- Editor log (`python3 -I orchestration/editor_log.py`, log Saved/Logs/DelveDeeperTest.log): 3 warnings, none from this work: a D3D12 TSR note on an NVIDIA driver; two "DDEVENT minimap footprints overlap" lines (foreman_office and puzzle_clue_site at 5,2; smelter_hall and puzzle_controls_site at 6,4). The minimap overlap is for the minimap owner.

# 5. NOT RUN

- No editor run of the feature. No test script for AddClass, the Take buttons, the rest XP choice, or the best-over-classes rules. The brief's one-run rule was kept: one build, no screen run.
- So: adding a class, the rest choice, the combined XP line, and each class's own level are NOT RUN. Their behaviour is STATIC (code read) only.
- Not checked: whether the Take buttons, the rest buttons and the Classes block lay out properly on the screen (no picture taken).
- Not checked: the save file after AddClass (JSON round trip of a second class). The save code already handles the list, but this was not run.

# 6. Open ISSUES

- Melee attack stat and to-hit level still use the selected class (`MeleeClass = R.FindClass(Character->SelectedClass)`, `AttackStat` from its MeleeStatR2, `HitPct` from `SelectedLevel`). The GDD says the hero uses the highest value any class gives. The attack stat is a choice, not a value, so "highest" has no clear meaning there. The melee damage bonus already uses the best class. Owner: Producer, Systems Designer (rule decision). Not changed.
- Where a class is added: the Character page only (PROPOSAL). The store does not restrict the place. Owner: Producer, UI/UX.
- Starting spell on an added class: granted (PROPOSAL, same as creation). Owner: Systems Designer.
- Requirement numbers for each class (stats, race, alignment) are TBD in the GDD; CanTakeClass uses the values already in rules.json. Owner: Systems Designer.
- Cleanup not done: BuildRest still has its own inline copy of the class buttons, in an indentation that does not match the file. It works as written. A later pass can replace it with a call to `AddXpClassButtons`. Owner: development-software-engineer.

# 7. Files changed

- DDGameStore.h (AddClass, ProficientInAnyClass declarations)
- DDGameStore_Play.cpp (AddClass, ProficientInAnyClass, EquipItem)
- DDGameStore_World.cpp (helpers; pick, CanPick, PickBonus, search sites)
- DDMenuPack.cpp (ProficientInAnyHeld, equip check, Classes block, unused local removed)
- DDMenuShop.cpp (StoreSignature, BuildRest class buttons, AddXpClassButtons, BuildInn call)
- work/T007/packets/unfinished.md (one row added at the end)
- work/T008/software_report_sw-second-class.md (this file)

STATUS: built
OUTPUTS: work/T008/software_report_sw-second-class.md; work/T007/packets/unfinished.md; Source/DelveDeeperTest/DDGameStore.h; Source/DelveDeeperTest/DDGameStore_Play.cpp; Source/DelveDeeperTest/DDGameStore_World.cpp; Source/DelveDeeperTest/DDMenuPack.cpp; Source/DelveDeeperTest/DDMenuShop.cpp (game source paths are under /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/)
ISSUES: melee attack stat and to-hit level use the selected class (Producer, Systems Designer); class add place (Producer, UI/UX); starting spell on added class (Systems Designer); per-class requirement numbers TBD (Systems Designer); feature NOT RUN in the editor (QA Tester).
