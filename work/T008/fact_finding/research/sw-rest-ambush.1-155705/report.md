# Report: sw-rest-ambush research (yaw after teleport; creature missing at 4–6 m)

## Answer first

- **Yaw after teleport:** Not settled. Our code does set controller yaw right after a teleport, and nothing we read overwrites it in the same function. No source we checked says whether a first-person camera keeps that yaw in the next frames. The only forum evidence about a yaw snap-back is from VR (2015, UE 4.8–4.10). Nobody checked this on UE 5.8 or at runtime.
- **Creature missing at 4–6 m:** Cause not found. The official docs confirm two mechanisms that can hide a First Person or World Space Representation mesh. Forum threads point to Bounds Scale or the near clip plane. Which one fits this case is our own guess.

## Notes present

All four notes exist: n1.md, n2.md, n3.md, n4.md. None is missing.

## Findings with sources

Code (checked by me):
- DDDemoGameMode.cpp:359–361: `Pawn->TeleportTo(...)`, then `PC->SetControlRotation(Rot)` in the same function. Confirmed.
- DDSceneCarry.cpp:206–207: same pattern. Confirmed by grep.
- DDDemoCharacter.cpp:66: `Camera->bUsePawnControlRotation = true`. Confirmed.
- DDDemoDirector.cpp:1435: `PC->SetControlRotation(FRotator(-10, 90, 0))`. Confirmed by grep. n4 gave 1434–1435; the call itself is on 1435.
- DDAmbush.cpp:259–261: creature yaw is `atan2(HeroLoc − Feet)`, so creatures spawn facing the hero. Confirmed.
- No file in our DelveDeeperTest source writes the control rotation after these calls, within the lines I read. I did not search the whole project for every write.

Official (from n1; I re-checked the first-person page):
- dev.epicgames.com/documentation/unreal-engine/first-person-rendering (labelled UE 5.9; body mentions "as of 5.6"): a First Person primitive vanishes if its scale is too small, because it intersects the near clip plane. World Space Representation sets Owner No See, and the camera must own the primitive. The near clip plane may need adjusting in Project Settings > Engine > General, for the whole project.
- n1 also reports that the SetControlRotation reference page says it updates the root only if `bAbsoluteRotation` is true. I did not open that page, so this is n1's claim only.

Forum only (2014–2024, not official, not verified on 5.8):
- Epic forum "SetControlRotation & HMD On broken (DK2)" (forums.unrealengine.com/t/setcontrolrotation-hmd-on-broken-dk2/333807): in VR, the HMD rotation overrides SetControlRotation for a frame. Workaround given: SetBaseRotationAndBaseOffset.
- Forum "How do I reset controller yaw and pitch" (…/287482): user matched capsule yaw to control rotation instead of resetting it.
- Forum "Incorrect rotation after teleporting player" (…/2321183): suggests ClientSetRotation. Its bResetCamera parameter is unexplained.
- Forum "Skeletal Mesh Disappears When looking in a specific Direction" (…/491250): raising Bounds Scale (one user: 3) fixed it.
- Forum "Skeletal mesh partially culled in front of the camera" (…/85890) and answers.unrealengine.com question 743420: lowering near clip plane is the usual fix. Some reports say it had no effect.

## Where the notes disagree

1. **Near clip plane as the cause.** n3 says it is a common cause and the usual fix. n1 says near clip is unlikely at 4–6 m, and that visibility flags or camera ownership are likelier. The official page supports n1's mechanism (near clip matters when scale is small), but does not say which applies here. Unresolved.
2. **Which yaw call to use.** n2 says SetControlRotation is ignored in VR. n3 suggests ClientSetRotation instead. Both are forum evidence from older UE 4 versions. Neither applies clearly to a flat-screen first-person camera.
3. **Bounds Scale vs. visibility flags.** n2 calls bounds culling most likely. n1 calls it possible but unconfirmed. Neither has a 5.8 source.

## Not found

- Any official Epic page on teleport plus control rotation.
- Any source on what `bResetCamera` does.
- Any 2025–2026 or UE 5.8 source for either problem.
- Status of UE-21676 (named in n2; not opened).
- Our test file `Tests/t008_rest_test.py`. n4 cites lines 102–112, 151, 174, 218–225 from it. Glob under crew/a8_freeform found nothing, so those citations are unverified.
- The run log `work/unreal_logs/test_t008_rest_test_20261225T205325Z.log`. n4 did not open it either.
- Runtime controller yaw or creature positions at the moment of the picture. n4 says this diagnostic was planned, not run.

## Unsure (my own conclusions)

- The file timestamps don't match the listed times. 165927Z (the ambush reply) is 11:59 AM Eastern, not 3:56 PM. The run 205325Z is 3:53 PM Eastern, which is closer to the stated time. I did not reconcile this.
- The creature may be outside the frame because of yaw or height rather than culling. Unverified.
- Creatures walk at about 36 cm/s (n4), so their position at the picture may differ from placement.
- Next check: log controller yaw, hero location and creature locations on the same frame as the picture.
