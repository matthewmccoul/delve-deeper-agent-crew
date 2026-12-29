Run folder: C:/src/Rep-One/fact_finders/reader_squad/runs/2026-12-27_06-22-AM_ET
8 readers assigned, 8 reader runs, $0.0925, 273 seconds
Biggest step, in tokens: Manager 66797, reader run 1 14225, reader run 2 13849, reader run 3 22391, reader run 4 15489, reader run 5 10112, reader run 6 10772, reader run 7 10552, reader run 8 4749

## Answer

One other class replaces its root the way ADDSearchStone does: **ADDLootPile**. It creates `Body` and calls `SetRootComponent(Body)` at DDLoot.cpp 81-82. The other seven do not replace the root.

The two that do place their visible body at its own spawn transform, not at the origin (DDSearch.cpp 406-407; DDLoot.cpp 204-212). The base class's `Mesh` and its `Label` are left behind by the swap. No code that was read places them, so whether they end up at the origin is open. The files also do not show why QA cannot focus the stone or the pile. No aim or use verdict is closed, because nobody read the hero-side focus code.

## Corrections to the brief

- `SetRootComponent` appears three times, not two. The base constructor also calls it: DDDemoInteractable.cpp 139-140 makes `Mesh` the root. That is the root both subclasses replace.
- `GetLookAimPoint` does not appear in the base class or the nine files. The aim hook is the virtual `GetOwnAimPoint` (DDDemoInteractable.h 147; its comment says the look and the sight test use it). The aim function is the free function `DDLookAimOf` (header 177; body .cpp 39-76). A `GetLookAimPoint` could exist in a file nobody read.
- ADDSearchStone's body is the root and is spawned at `Spot.Position` (DDSearch.cpp 406-407), so it is not at the origin.

## Verdicts

Aim and use are judged from these files only. "Likely" means the code here points that way. The hero-side focus code was not read.

| Class (file) | Replaces root? | Aim | Use | Lines |
|---|---|---|---|---|
| ADDSearchStone (DDSearch.cpp) | Yes, 141 | Likely yes | Likely yes | Body root 141; QueryOnly 143; spawn 406-407; Interact 191-203 |
| ADDLootPile (DDLoot.cpp) | Yes, 82 | Likely yes | Likely yes | Body 81-83; GetPrompt 105-108; Interact 110-126 (PickUpGround 125) |
| ADDChest (DDChest.cpp) | No | Likely yes, if built | Likely yes, if built | Root taken 69; BlockBox 76-77; GetActions 224-238; RunAction 260-288 |
| ADDBodyInteractable (DDBodies.cpp) | No | Not sure | Likely yes | Parts attach to base root 105; NoCollision 112; HideStandIn 145; Interact 161-167; GetActions 169-175 |
| ADDSceneDoor (DDSceneDoor.cpp) | No | Likely yes when closed; no while swinging | Likely yes; refused while swinging, or a user is within 120 cm while closing | Leaf to root 16-17; collision 26, 59; off while swinging 105, 131; Interact 34-41; refusals 78-81, 96-99 |
| ADDTalker (DDTalker.cpp) | No | Monster: likely yes while attached to a live creature. Person: not sure | Monster: likely yes while alive and attached. Person: not sure | Aim override 299-313; fallback to base aim 302-305; dead check 325-328; Interact 347-364 |
| ADDTorchBarrel (DDTorchBarrel.cpp) | No | Likely yes | Not sure | Reuses root 14; Block response 16-17; SetModel 21-40; Interact 52-62 |
| ADDTorchHolder (DDTorchHolder.cpp) | No | Likely yes, if the actor is placed on its wall | Not sure | Parts attach to root 48-59; NoCollision 53, 60; aim override 136-141; FocusReach 170 (header 32) |
| ADDTownFigure (DDTownFigure.cpp) | No | Not sure | Not sure | Constructor 15-20 has no mesh or root code; Quest unattached 17; GetActions 61; GetPrompt 104; Interact 139 |

Notes on individual classes:
- **ADDChest:** DDChest.h lines 1 and 8 say "PROPOSAL code, not built, not run." The verdict holds only if this code is built. The chest spawns at the origin (DDChest.cpp 632) and is then moved (122-123). If a chest in chests.json has no `pos`, it stays at the origin (857-861 default to zero; the data was not read). This is the only origin path found in the nine that does not depend on a root swap.
- **ADDSceneDoor:** the hinge is the actor origin (85), so the pivot is wrong if the door is placed at the origin. Placement was not read.
- **ADDTalker:** it has no mesh by design. Its aim depends on attachment to a creature (302-312). Unattached, it falls back to the base root, which has no mesh unless Setup ran.
- **ADDTorchBarrel:** the base root is a UStaticMeshComponent (DDDemoInteractable.cpp 139), so the cast at line 14 succeeds. If `SetModel` gets no model and the cube fallback fails, the barrel has no collision shape.
- **ADDTorchHolder:** the header says its root has no mesh of its own (line 34). The aim override makes the aim point independent of that.
- **ADDTownFigure:** the Quest component is created with no attachment (17). Whether it is a scene component is not shown. If it is not, it has no visible effect.

## What is known, and from where

- The base root is `Mesh`, a UStaticMeshComponent, made root at DDDemoInteractable.cpp 139-140. `Label` is attached to `Mesh` at 142.
- The root swaps are at DDSearch.cpp 141 and DDLoot.cpp 82.
- The base aim uses `GetOwnAimPoint` first, then the component bounding box (box calls at cpp 48 and 51), then the root if there is no solid box (line 55). This is per Reader 1.
- Only ADDTorchHolder (136-141) and ADDTalker (299-313) override the aim point among the nine.
- The base says the E prompt is found by distance in `DDDemoCharacter::Tick`, not by a trace (DDDemoInteractable.cpp 164-165). Header 176 says `DDLookAimOf` is used by the focus and by `DDTargetInSight`.
- Default focus reach is 280 (header 66, per Reader 1). Torch holders use 170.
- The sight test is an ECC_Visibility trace from the eye to the aim point. No hit counts as in sight (cpp 109-112, per Reader 1).

## Likely, not verified

- The stone and pile are probably aimable and usable in code. The root swap alone does not put their visible bodies at the origin.
- If either `Init` calls the base `Setup`, the base `Mesh` gets a stand-in mesh and `Label` is placed from the actor location at that moment (cpp 162, 188). A `Mesh` left unattached with a mesh could then widen the bounding box toward where it sits, and move the aim point. Neither step is confirmed.
- Engine behaviour for an unattached component is not settled. Reader 2 guessed it stays at the actor location (likely, not known). Reader 8 said a plain component does not need attaching (likely). No read verified either.

## What nobody could find out

1. The hero-side focus, aim and prompt code (`DDDemoCharacter`, named at DDDemoInteractable.cpp 165). It is not on the Producer's list, and no reader read it. It decides whether any class can be focused. This is the largest gap.
2. Whether ADDSearchStone's `Init` (declared at DDSearch.h 37) or ADDLootPile's `Init` (DDLoot.cpp, near line 94) calls the base `Setup`. No read shows it.
3. Where things are placed. None of these were read: DDSceneLayout (torch barrels), DDFindHolderPlaces (torch holders), the loot subsystem (piles), the body store (`Body.Position`, DDBodies.cpp 378), chests.json `pos`, the door and talker spawners, and town figures.
4. What the `bool` argument of `GetComponentsBoundingBox` does (called with false, then true, at cpp 48 and 51). An engine detail that nobody verified.
5. Whether ADDTrapPlate and ADDFloorDoor are built on ADDDemoInteractable. The base names both: ADDTrapPlate is cast in `DDLookAimOf` (cpp 68-73), and ADDFloorDoor is a pointer member in the base header (line 154). Their declarations are in files nobody read (DDTraps.h, per Reader 1). If either is a subclass, it is outside the nine and needs the same check. ADDSceneCreature (named at cpp 103) is also unchecked.
6. Whether the chest code is built, as above. Reader 1 reports that DDSearch.h line 3 reads "not compiled, not run." I did not open that line.

## Basis

- All eight readers covered every assigned part through its last line. No re-tasking was needed.
- Lines I opened myself: DDDemoInteractable.cpp 66-74, 137-143, 163-166; DDDemoInteractable.h 146-148, 152-155, 176-178; DDSearch.cpp 136-150, 402-409; DDChest.h 1-8. Every other citation comes from a reader report.
- The brief, the QA log and the design document were not in any reader's assignment and were not opened. These verdicts use code only, not what QA reported.
