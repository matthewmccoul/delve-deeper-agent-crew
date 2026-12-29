version: 1
task: T008 (piece: dungeon-rest)
author: development-software-engineer
status: partial - dungeon rest store function built and compiled; key, ambush fight, deed area and monsters NOT done
inputs read: work/T008/briefs/T008-sw-rest.md; work/T008/design/day-rules.md; work/T008/design/day_rules.json; temp notes t008-*.md; project Source/DelveDeeperTest (DDGameStore_World.cpp, DDRules.h/.cpp, DDGameTypes.h, DDGameStore.h, DDGameStore_Play.cpp, DDSceneLayout.cpp, DDServiceTown.cpp, DDDemoCharacter.cpp); Plugins/DelveDeeperContent/Content/Data/rules.json
evidence label: STATIC (code inspection) and EXECUTED (build only, logs below). Nothing tested in the editor. Not tested: QA tests.

## 1. What was built

Brief scope was sections 2 and 4 of day-rules.md: dungeon rest with ambush risk, and fewer monsters of a kind after kills. The brief says: build the dungeon rest first, see it build, then the monsters. Stopped at the room limit after the first step.

### Done
- **Data (PROPOSAL numbers, from day_rules.json):** `Plugins/DelveDeeperContent/Content/Data/rules.json` has two new top-level sections, `dungeon_rest` (days 1, ambush_chance_pct 25, heal_base 10) and `suppression` (per_kill_pct 10, per_type_interval_cap_pct 30, total_cap_pct 60, recovery_pct_of_remaining_per_day 20, visit_alone_changes_nothing true). Heal amount is 10 + the Constitution stat itself (Producer's decision). Fatigue is marked TBD. The existing `respawn` section is untouched. I read "beside rules.json" as sections in the same file, in the same folder; state this if it is wrong.
- **Rules loader:** `DDRules.h` gets `DungeonRestDays`, `DungeonHealBase`, `DungeonAmbushPct`, `SuppressPerKillPct`, `SuppressIntervalCapPct`, `SuppressTotalCapPct`, `SuppressRecoverPct`, and `bool RollAmbush(FRandomStream&) const`. `DDRules.cpp` loads the two sections in `LoadAll` (before the `shop` block) and implements `RollAmbush` as `Percent(Rng, T.DungeonAmbushPct)`.
- **Enum:** `DDGameTypes.h` gets `EDDRestOutcome : uint8 { Refused, Rested, Ambushed }` (shared file, small Edit).
- **Store function:** `DDGameStore.h` declares `UFUNCTION(BlueprintCallable, Category = "DD") EDDRestOutcome DungeonRest(const FString& CharacterId, bool bHunted);`. `DDGameStore_World.cpp` implements it before `ChooseWait`:
  - Refused if there is no game, no character, the character is dead, `Place != EDDPlace::Dungeon`, or `bHunted`.
  - Ambush roll first (`Rules.RollAmbush(Rng)`). Ambushed: `AdvanceDay(DungeonRestDays, "ambushed rest")`, log, broadcast, return `Ambushed`. Gives nothing.
  - Safe rest: HP = min(MaxHp, HP + 10 + Stats.Con); Mana = MaxMana; `ApplyPendingLevels`; `AdvanceDay(DungeonRestDays, "dungeon rest")`; log, broadcast, return `Rested`.
  - Not done in it: clearing TrapsSprung (the inn does this; the dungeon spec does not say so, so I did not add it).
- **Pending-row for the Producer:** one row added to `work/T007/packets/unfinished.md` after the Seer row (table row "T008 dungeon rest, part 1").

### Build evidence (EXECUTED, build logs only)
- `work/unreal_logs/build_20261225T155922Z.log`: compile steps 10/35 (DDGameStore.cpp), 13/35 (DDGameStore_World.cpp), 19/35 (DDRules.cpp) with no `error C` lines. Link failed: LNK1104 / UBA 9001, the editor (UnrealEditor.exe, not opened by me) held `UnrealEditor-DelveDeeperTest.dll`. EXIT non-zero.
- `work/unreal_logs/build_20261225T160539Z.log`: same link lock after `sleep 60`. EXIT=6.
- `work/unreal_logs/build_20261225T161113Z.log`: after a second `sleep 60`: "Target is up to date", Result: Succeeded, EXIT=0. The up-to-date result probably means another agent's build linked my edits; I did not confirm that from the log. Treat as built, not tested.

Note: other agents edited `DDGameStore.h` and `DDGameStore_World.cpp` during my work; I kept their current lines.

### Not done (open)
1. **Key or menu line.** No player can rest in the dungeon yet. Needed: a new UInputAction in `DDDemoCharacter.h/.cpp` (member, MakeAction, MapKey, BindAction, handler calling `Store->DungeonRest(Active, bHunted)`), or a menu line; a confirm page (pattern: `DDMenuShop.cpp` BuildInn, `DDMenuPages` in `DDMenu.h`) with one plain sentence that the rest can be broken; words in `words.json` (for example `ui.rest.dungeon.*`). Refuse while hunted.
2. **Ambush fight.** `DungeonRest` returns `Ambushed`; the caller must start one fight with one group of the nearby kind, a few steps away, through the usual AddFigure / encounter path (`DDSceneLayout.cpp` ~373–407, `DDDemoDirector`). Not built.
3. **Deed area (brief item).** `FDDDeed` gets an `Area` field; `AddDeed` takes the area; the kill site (`DDGameStore_Play.cpp` ~980) passes it from `floor1_map.json`; `DeedToJson` / `DeedFromJson` (`DDGameStore.cpp` ~305/314) default to empty for old saves. Not built. One record only: no second deed list.
4. **Monster suppression (part 2).** World-state record per (area, monster kind) with suppression % and pending kills; at AdvanceDay: S = S x 0.8^days, then + min(pending x 10, 30), cap 60, pending reset; respawn chance reduced by suppression (`AdvanceDay` uses `Rules.RollRespawn`); spawn check in `AddFigure`; save/load with default-empty load (`DDGameStore.cpp` save ~681–695, load ~743+). Not built.
5. **Day order.** The design order (resolve rest, advance calendar, bodies home, encounter recovery then new suppression, seven watchers once, log + save) is only partly in place: the calendar step exists; suppression steps do not.
6. **Tests and pictures.** No test script yet. Needed: one picture of the choice and one of an ambush via `orchestration/unreal_shot.sh`, looked at before the next test; `Tests/dd_moves.py` for moves; results in `Saved/Screenshots/T008/<script>_results.txt`. Pictures only from the 10:10 build or later (giant chest fix).
7. **Save/load test.** An older save without the area must still load: not checked (depends on item 3).

## 2. Review findings
- A duplicate-logic risk: `DungeonRest` and `InnRest` both call `AdvanceDay` and `ApplyPendingLevels`. Kept separate on purpose (the inn gives full HP, not 10 + CON, and clears traps). Not a bug, but the two should be reviewed together when the monsters step is built.
- The Refused path does not log. The caller must show the refusal reason from the `EDDRestOutcome` value; no words exist for it yet.

## 3. Final gap table (this run)
| Item | Status | Evidence |
|---|---|---|
| Dungeon rest data | built | rules.json sections dungeon_rest, suppression (STATIC) |
| Rules loader + RollAmbush | built, compiled | DDRules.h/.cpp; build_20261225T155922Z.log steps 19 (EXECUTED build) |
| DungeonRest store function | built, compiled | DDGameStore_World.cpp; DDGameStore.h declaration (EXECUTED build) |
| Key / menu / confirm sentence | missing | none |
| Ambush fight spawn | missing | none |
| Deed area | missing | none |
| Monster suppression | missing | none |
| Save/load of new state | missing | none |
| Tests in editor | NOT RUN | none |

## 4. NOT RUN
- Editor test of the rest (no script, no key).
- Ambush fight.
- Suppression, respawn, save/load.
- Any picture.

## 5. ISSUES
- Owner: Producer, Systems Designer - definition of "hunted" for blocking a rest (currently a parameter from the caller; the scene must compute it from awake creatures in view or chasing).
- Owner: Systems Designer - fatigue has no number (TBD); rest gives mana and HP only, per the Producer's decision.
- Owner: Systems Designer - alignment in the suppression key (kind only, or kind + alignment).
- Owner: Systems Designer - respawn chance interaction with suppression (my reading: RespawnPct x (1 - S/100), PROPOSAL).
- Owner: Producer - which spawns count as "nearby" for the ambush group.
- Owner: Software Engineer (next run) - items 1–7 above.

FACT-FINDERS: CTP - Is "hunted" (blocking a dungeon rest) a rule the Systems Designer must set, and what counts as hunted (in view, chasing, within a range, any awake creature of the level)? Blocks the key/menu step.
FACT-FINDERS: Development Systems Analyst - Two parallel rest functions (InnRest and DungeonRest) share AdvanceDay and ApplyPendingLevels; is the duplication acceptable before the monsters step, or should one shared helper be built first?

STATUS: needs-revision (partial: stopped at the room limit after the dungeon rest store function; key, ambush fight, deed area and monsters remain)
OUTPUTS: work/T008/software_report.md; Plugins/DelveDeeperContent/Content/Data/rules.json; Source/DelveDeeperTest/DDRules.h; Source/DelveDeeperTest/DDRules.cpp; Source/DelveDeeperTest/DDGameTypes.h; Source/DelveDeeperTest/DDGameStore.h; Source/DelveDeeperTest/DDGameStore_World.cpp; work/T007/packets/unfinished.md; work/unreal_logs/build_20261225T155922Z.log; work/unreal_logs/build_20261225T160539Z.log; work/unreal_logs/build_20261225T161113Z.log
ISSUES: see section 5 above (owners: Producer, Systems Designer, Software Engineer next run)
