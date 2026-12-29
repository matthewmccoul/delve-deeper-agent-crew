# Report: does GetBoneLocation return the animated or rest pose when called from AHUD::DrawHUD?

## Answer

Not settled. No source I read (the four team notes, the code, the GDD, or the web pages the notes cite) states whether `USkeletalMeshComponent::GetBoneLocation` returns the animated pose or the reference pose, or whether it can lag a frame. What the code does establish is that the call runs inside `DrawHUD`, so the timing question applies directly to Hobb's frame.

Note on the name: n1 says the question's function name was a blank placeholder, and it researched `GetBoneTransform` instead. The brief I was given names `GetBoneLocation`, so n1's sources do not cover the function asked about.

## Findings, with sources

- Call chain (verified by me, closing a gap n4 left open):
  - `ADDDemoHUD::DrawHUD()` starts at DDDemoHUD.cpp:597.
  - It calls `DDOutlineBounds` at line 731. My grep of top-level definitions shows none between 597 and the end of the file, so line 731 is inside DrawHUD.
  - `DDOutlineBounds` calls `DDTalkerBodyBox` at line 486.
  - `DDTalkerBodyBox` calls `Figure->GetBoneLocation` for "pelvis" (line 445) and "head" (line 446).
- The frame box: 60 cm square on the pelvis X/Y, from the talker actor's Z up to head Z + 15 cm (DDDemoHUD.cpp:447-448).
- Size gate: each side must be 20 to 120 cm (DDDemoHUD.cpp:454-461). Otherwise a fallback person 60 x 60 x 180 cm stands at the actor's spot (466-468).
- The code comment (426-428) says the bone box is used because the figure's own bounds include his props.
- Forum reports only (not official, not UE 5.8 specific; I did not open these threads): a bone or socket read in Tick or Event Graph can return the previous frame, and moving the tick group to post-physics reportedly fixed it. Sources are cited in n1 and n2.
- Official Epic API pages for `GetBoneTransform` and `SnapshotPose` (cited in n1 and n3) are labelled UE 5.9. Neither states animated versus reference pose.

## Where the notes disagreed

- `GetRefBonePose`: n1 and n3 cite forum thread 331278 (2015), which reports it returned the playing animation's transforms. n2 cites a forum reply saying it returns the bind pose. n2 did not read that reply, and I did not open the thread. Unresolved.
- Live pose from `GetBoneTransform`: n3 reports a forum comment saying it reads the live evaluated pose. n1 says the official page is silent. Treat as unconfirmed.
- One-frame lag: n1 and n2 both describe forum reports of a lag tied to tick order. They agree in direction only; neither gives a test result.

## Not found

- No Epic page, repo file, or GDD (08_Final_GDD_Extracted.txt) says whether the pose is animated or reference, or whether there is a lag. n4 grepped for GetBoneLocation, rest pose, seated, and Hobb in the GDD and found nothing. My grep found GetBoneLocation only at DDDemoHUD.cpp:445-446.
- No engine source was checked. n1 and n2 did not read the UE 5.8 release notes in full.
- The code holds no seated pose for Hobb. The 50 cm figure comes from the question, not from any file.
- n4's claim that the 80 cm seated box passed the size check is from a reply I did not read. Unverified.
- Missing notes: none. n1 to n4 are all present.

## Unsure (my inference, not stated by any source)

- The box height is the head bone plus 15 cm, minus the talker actor's Z. The size gate caps the box at 120 cm. A standing head near 170 cm would give a box well over 120 cm unless the actor origin sits well above the floor. I have not checked the actor origin height. If the gate fails, the 180 cm fallback person is drawn and the bone values do not matter. Check this before the next brief.
