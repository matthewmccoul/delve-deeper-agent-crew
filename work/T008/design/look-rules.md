# Look rules: what E acts on (step 1 of look-plan.md)

- Version: 1
- Task: T008-sys-look (piece: look)
- Author: Systems Designer
- Status: PROPOSAL. Every number on this page is a starting value for the lead to try. None is an approved rule.
- Inputs read: `work/T008/briefs/T008-sys-look.md`, `work/T008/design/look-plan.md`, `work/T008/fact_finding/looking-analyst-2.md`; game source `DDDemoCharacter.cpp` (Interact 249-281, focus 624-689), `DDDemoInteractable.cpp/.h`, the subclass headers (`DDBodies.h`, `DDChest.h`, `DDLoot.h`, `DDSceneDoor.h`, `DDSearch.h`, `DDTalker.h`, `DDTorchBarrel.h`, `DDTorchHolder.h`, `DDTownFigure.h`), the spawns in `DDDemoDirector.cpp` (410-532, 1211, 1511-1525), `Tests/dd_outline.py`.
- Evidence: STATIC (code reading only; nothing built or run).

## 1. What the code does today (STATIC)

- `Tick` picks the focus from every `ADDDemoInteractable`. It skips a thing that is out of reach (flat 2D distance >= `FocusReach()`: 280, or 170 for a torch holder), more than 250 cm above or below, has an empty prompt, or fails `DDTargetInSight`. Then: things inside a **35° yaw-only cone** come first, a non-holder beats a torch holder, the smallest angle wins inside the cone, and **outside the cone the nearest thing wins (fallback, line 672)**. The angle is measured to the actor's **root**, but the sight test aims at the **bounds centre** (`DDTargetInSight`). A new focus resets the action (R) to the first one.
- **E acts at once.** It has no confirm step (`Interact`, 249). With a focus, E runs the selected action (Use, Alt, Pick 2 s, Break, Magic, Search); R cycles the actions and Q runs Alt. **With no focus**, E disarms a noticed pressure plate near the hero (`DDTraps::NoticedPlateNear`). A dead hero does nothing.

## 2. The new rule (PROPOSAL)

1. **Eye and line.** The eye is the player controller's view point (`GetPlayerViewPoint`). The line is the camera's full forward vector, **pitch included**.
2. **Aim point.** Each thing has exactly one aim point, the one `DDTargetInSight` already uses: the centre of the bounds of the colliding components (all components if none collide), with Z at least root + 25. A door marker uses its `LinkedDoor`'s aim point (`DDSightTargetOf`). Recompute it every tick, because a door leaf that swings moves its bounds.
3. **Filters kept, unchanged:** dead hero; flat reach (`FocusReach()`, measured from the root as now); height gate |dZ| < 250; prompt not empty; `DDTargetInSight`.
4. **Angle gate.** Angle = the 3D angle between the line and (aim point minus eye). A thing qualifies only if its effective angle <= `dd.Look.Angle`. Effective angle = max(0, angle - atan(R / distance)), where R = min(half the bounds' largest horizontal extent, `dd.Look.MaxRadius`). This lets a wide door or a flat plate count when the dot is on any part of it, not only its middle. With `dd.Look.MaxRadius 0` this is exactly the plan's plain angle.
5. **Pick.** Among the things that qualify, a non-holder beats a torch holder (the give-way rule stays until a test shows it is not needed; only the lead's word removes it). Then the smallest effective angle wins. A tie (within 0.5°) goes to the nearer thing.
6. **No fallback.** If nothing qualifies, there is no focus, no outline and no prompt. E then falls through to the plate rule, as today.
7. **Hold.** A focus that is still valid gives way to a new best only after the new best has been best for `dd.Look.Hold` seconds without a break. Going from no focus to a focus happens at once. A focus that fails a filter or the angle gate is dropped at once. So the hold only damps switching between two valid things, and the R action index is not reset by flicker.
8. **Old rule kept** behind `dd.Look.Legacy 1` (the 35° flat cone plus the nearest fallback), so the lead can compare the two in one session.

| Console var (no rebuild) | Start | Range to try | Why this start |
|---|---|---|---|
| `dd.Look.Angle` | 11° | 6-20° | At 150 cm, 11° leaves about 29 cm around the aim point (54 cm at 280 cm). That is tight enough to split a chest from the door behind it, and loose enough for a small purse. |
| `dd.Look.MaxRadius` | 50 cm | 0-80 cm | Covers about half a door's width. A 2 m door would otherwise need the dot within about 30 cm of its middle. |
| `dd.Look.Hold` | 0.15 s | 0-0.3 s | Under the time a player takes to notice a prompt change. Long enough to stop flicker when two things are about 1° apart. |
| `dd.Look.Legacy` | 0 | 0/1 | Off by default; 1 brings back the old scoring. |

## 3. One row per kind

E runs the selected action **at once** for every kind (today's code). This sheet adds no confirm step. A narrow angle plus a prompt that names the action is the guard against a wrong press.

| Kind (class / EDDDemoKind) | Aim point | Reach (flat) | What may block it (sight line) | E does |
|---|---|---|---|---|
| Floor door marker (`Door`, 13 plain doors) | linked `ADDFloorDoor`'s bounds centre | 280 from the marker (door centre) | walls; a closed door's own leaf counts as the goal (attached to the linked door) | at once: open/shut; R cycles (Pick, Break, Magic where locked) |
| Storeroom door e08 (`StoreroomDoor`) | its marker's bounds (no `LinkedDoor` set; tiny 5 cm cube, +110) | 280 | the seal piece and the e08 leaf may stand in front: **check in build** (open question 3) | at once: the seal/door action; Q/M Alt/Magic |
| Secret door e09 (`SecretDoor`, "Wall") | its marker's bounds (+110 at edge middle; no `LinkedDoor`) | 280 | the solid slab until found: same risk as e13 had | at once: search or open once found |
| Stuck door e13 (`StuckDoor`) | linked door's bounds centre (sw-locks-2) | 280 from the door | walls | at once: Break (Strength roll) |
| Chest (`ADDChest`) | the BlockBox/base bounds centre | 280 | walls; lid and hoard are its own parts | at once: open/take; R: Pick 2 s, Break, Magic key |
| Torch holder (`ADDTorchHolder`) | bracket bounds on the wall | **170** | wall it hangs on counts as attached? **check in build** | at once: place or take a torch; gives way to any non-holder that qualifies |
| Torch barrel (`ADDTorchBarrel`, town) | barrel bounds centre | 280 | the shop counter or Hobb's stall | at once: take a torch (max 3) |
| Body (`ADDBodyInteractable`) | skeletal bounds on the floor (Z >= root + 25) | 280 | other bodies, loot piles (their prompt filter decides) | at once: "Carry <name> home" |
| Loot pile (`ADDLootPile`) | sack/gold mesh bounds on the floor | 280 | a body lying over it | at once: take the loot |
| Search stone (`ADDSearchStone`, found hidden place) | glint marker bounds | 280 | walls; it is not shown until found (prompt empty before) | at once: take the contents |
| Trap plate (not an interactable) | none: **not a focus kind** | "near" per `NoticedPlateNear` | n/a | E with **no focus** disarms a noticed plate. With no fallback there are more "no focus" moments, so plates get E more often (good). |
| Talker (`ADDTalker`: Hobb Teague, shopkeeper, monster groups) | the talker's own bounds (attached at the figure); **log which component** in build | 280 | stall, counter, other monsters (Pawn collision ignored) | at once: talk; R "Something else". A monster talker's prompt is empty while hostile, so it is never focused then. |
| Town figure (`ADDTownFigure`, Mysterious Figure) | its bounds centre at the drain | 280 | the drain bars, if they block Visibility (unchanged from today) | at once: quest actions |
| Scene door (`ADDSceneDoor`, town) | leaf bounds centre (**not** the root: the root is the hinge) | 280 from the hinge | the house wall around it counts as its own frame? **check** | at once: open/shut (refuses to shut on the hero) |
| Carving (`Carving`) | marker bounds; the slab `foreman_office_carving_3` counts as part of it (`DDSightPiece`) | 280 | walls | at once: read the carving text |
| Puzzle control (`Control` x3) | hidden cube at each spot | 280 | the rack, cart or furnace model, if it blocks Visibility | at once: use the control (the puzzle reads it) |
| Gold purse (`Purse`) | small cube (30x30x25 cm) | 280 | barracks furniture | at once: take (robbing the bandits) |
| Boss (`Boss`) | 2 m cylinder centre (about chest height) | 280 | bandits in front (Pawn ignored, so no) | at once: talk/toll actions |
| Descent (`Descent`) | 150 cm cube centre, +60 | 280 | nothing expected | at once: **wins the demo** if the boss allows |

## 4. Test criteria for QA (qa-look)

1. Facing a thing's aim point at 150 cm with nothing else near: it is focused. Turn 15° away (pitch or yaw): nothing is focused (no fallback). Repeat for one of each kind above.
2. Chest in front of a door marker, both in reach: the dot on the chest focuses the chest, and the dot on the door frame focuses the door. Never the nearer one by default.
3. Body lying in a doorway: looking down at the body focuses the body; looking up at the door focuses the door.
4. Torch holder beside a door: the dot between them goes to the door (give-way). The dot on the bracket alone focuses the holder.
5. Hold: sweep slowly across two things 1° apart; the prompt changes at most once per sweep and never faster than `dd.Look.Hold`.
6. Wide door: the dot at its edge, 40 cm from the middle at 150 cm: focused with `MaxRadius 50`, not focused with `MaxRadius 0`.
7. Noticed plate with nothing focused: E disarms it. With a thing focused: E acts on the thing.
8. `dd.Look.Legacy 1` brings back today's choice in cases 1-3.
9. The outline (dd_outline.py) frames whatever `GetFocus` reports, in every case above.

## 5. dd_outline.py under the new rule (STATIC)

- `outline_person` and `outline_door` use **pitch 0** and aim at the actor root. Hobb's aim point is about chest height. The door's aim point is the door's middle, which may be 40-60 cm below the eye at 150 cm, so its angle is about 15-22°. Under an 11° gate both pictures may **FAIL** for the test's reason, not the game's. `outline_chest` already pitches (to origin + 30) and should pass. `outline_none` (600 cm, beyond reach) passes under either rule.
- Fix for sw-look/qa-look: give the character a test-callable `GetLookAimPoint(Target)` that returns the aim point, and make `stands()` pitch and yaw at it. `CLEAR_CM = 300` was there to dodge the nearest fallback; it can stay as harmless.

## 6. Open questions

1. (lead) Are 11°, 50 cm and 0.15 s right to start? They can only be judged in play.
2. (lead) Keep or retire the torch-holder give-way once case 4 is tested?
3. (sw-look) e08 and e09 markers have no `LinkedDoor`, so they aim at a 5 cm cube that may sit inside a slab. That was the same fault e13 had. Link them as e13 was, or confirm that they are in sight.
4. (sw-look) If the focus moves during a 2 s Pick or a 3 s Search, does the action stop? Proposal: a timed action keeps its target until it is done or the hero leaves its reach, not when the aim drifts.
5. (lead) Should a noticed trap plate become a focus kind (aim at the plate), instead of the "no focus, plate near" rule? That is out of this sheet's scope; noted only.
6. (lead) The Descent ends the demo at once on E. Leave it like that (it is the GDD's win), or ask first?

---

## sw-look build notes (added by development-software-engineer, T008-sw-look)

This section was added after the designer's text above, which is unchanged. It records the build of §2 as a PROPOSAL. The starting numbers are not approved rules.

**Step note.** The brief says "Do step 2 ... to look-rules.md". Step 2 is the Build step. This file is the step 1 Systems Designer sheet. I built from the sheet and wrote these notes here. Nothing was overwritten.

**What was built (EXECUTED build, STATIC code).**
- Console variables (file-scope `static TAutoConsoleVariable` in `DDDemoCharacter.cpp`, same pattern as `DDSeer.cpp`):
  - `dd.Look.Angle` (float, 11) gate, degrees
  - `dd.Look.MaxRadius` (float, 50) cm cap on the target's aim spread
  - `dd.Look.Hold` (float, 0.15) seconds before focus moves to a new valid thing
  - `dd.Look.Legacy` (int32, 0). Set to 1 for the old scoring.
- `ADDDemoCharacter::Tick` calls `UpdateFocusLook` by default and `UpdateFocusLegacy` when `dd.Look.Legacy` is non-zero. The old body is moved verbatim into `UpdateFocusLegacy`.
- `UpdateFocusLook`: eye from `PC->GetPlayerViewPoint` (fallback `GetPawnViewLocation`). Line is the view rotation vector, pitch included. Aim and spread come from `DDLookAimOf(DDSightTargetOf(Cand), ...)`. Effective angle is the raw angle minus `atan(min(Spread, MaxRadius) / Dist)`, floored at 0. Gate is `<= dd.Look.Angle`. Pick order: non-holder beats holder, then smallest angle, then nearer flat distance within 0.5°. No nearest fallback. Hold timer via `LookHoldCandidate` and `LookHoldTime`. `ActionIndex` resets when the focus changes.
- Filters unchanged: dead hero has no focus, flat reach 280 cm (170 for torch holder), height gap 250 cm, non-empty prompt, `DDTargetInSight`.
- `DDLookAimOf` (in `DDDemoInteractable.cpp/.h`) is shared by focus and sight, so both agree on the aim point. `DDTargetInSight` now uses it; its eye and trace logic are unchanged.
- `ADDDemoCharacter::GetLookAimPoint(AActor*)` is a new BlueprintPure, test-callable helper (§5 fix).

**Build (EXECUTED).** `orchestration/unreal_build.sh`, Result: Succeeded, exit 0, 216 s. Log: `work/unreal_logs/build_20261227T064109Z.log`. No warnings in the two edited source files.

**Test launch (EXECUTED, one launch).** `orchestration/unreal_test.sh t008_chest_look.py`, exit 0. Log: `work/unreal_logs/test_t008_chest_look_20261227T064612Z.log` (empty). Shots and results: `work/unreal_logs/shots/test_t008_chest_look_20261227T064612Z/` (`t008_chest_look_results.txt`, `shot_01-46-39.png`, `editor.log`, `window_log.txt`). The shut picture is `Saved/Screenshots/T008/chest_look_shut.png`.
- Results: 10 rows, END PASS. Start hero, go down, stand 150 cm in front of `chest_01` (DDChest_0), aim at pitch -36.3 / yaw 115.3, focus before E is the chest with prompt "Entry hall chest, by the gallery door   E  Open the chest", E opens the chest (gold 20→23, pack 1→2, `DDEVENT chest_hoard_hold chest_01 seconds 3.0`).
- **Focus case: PASS** (EXECUTED, chest in focus from 150 cm at a pitched aim).
- **No-focus case: NOT RUN.** The chest script has no no-focus step. No new script was written, because `Tests/` is outside the paths the brief names. The Producer must decide on a one-line test or permission.

**Open question 3 (answered in part, STATIC).** e08 (`StoreroomDoor`) and e09 (`SecretDoor`) are spawned without `LinkedDoor` (`DDDemoDirector.cpp` ~505–513). Only e13 is linked (~523). e08 and e09 therefore aim at their own 5 cm cube. Whether that cube sits inside a slab has NOT been checked in game. The §5 test cases do not cover e08 or e09. Fix is a Director or data change, not part of this build. Owner: Director / lead.

**Open question 4 (answered, STATIC).** `Focus.Get()` is read only at key presses (`DDDemoCharacter.cpp`, the Pick and Search starts). Nothing afterwards reads focus. A timed action therefore keeps the target it started with, even if the aim drifts or the hero leaves reach. The proposed stop-on-leave-reach is NOT built. Owner: lead.

**Editor log (EXECUTED).** `python3 -I orchestration/editor_log.py`: 3 warnings. The TSR 16-bit VALU driver note, and two minimap footprint overlaps (5,2 foreman_office/puzzle_clue_site and 6,4 smelter_hall/puzzle_controls_site). The overlaps also appear in earlier test logs today, so they are not from this build.

**Evidence labels.** Build: EXECUTED. Focus case in the chest test: EXECUTED. Code paths, aim helper, filters, hold, CVar defaults and `e08`/`e09` link status: STATIC. Gate values, the 0.15 s hold and the tie rule are untested PROPOSAL values for the lead. No gameplay feel is claimed.
