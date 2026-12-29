# T008 inquiry: Hobb's outline frame (sw-outline-4, follow-up 1)

- **Version:** 1
- **Task ID:** T008-inquiry-systems-sw-outline-4-1
- **Author role:** Development Systems Analyst
- **Inputs read:**
  - `work/T008/briefs/T008-inquiry-systems-sw-outline-4-1.md`, `work/T008/briefs/T008-sw-outline-4.md`
  - `agent_design/tests/logs/T008-sw-outline-4__20261227T000127Z.json`
  - `work/unreal_logs/shots/test_dd_outline_20261227T000716Z/dd_outline_results.txt`
  - `Saved/Screenshots/T008/outline_person.png`
  - `Source/DelveDeeperTest/DDDemoHUD.cpp`, `DDSceneLayout.cpp`, `DDDemoInteractable.cpp`
  - `work/T008/fact_finding/sw-outline-3.1-analyst.md`
  - `work/T006/assets/hobb/hobb_build.py`
  - The list of files in `Content/T006/hobb/hobb/SkeletalMeshes/`
- **Evidence label:** STATIC (reading code and files) and SIMULATED (geometry worked out from the screenshot). Nothing was EXECUTED. No web search was run.

## Summary
- **Which box:** the frame uses Hobb's figure box: `Figure->Bounds` of his bare skeletal mesh on the scene layout. No code changes it. Hobb's mesh has a crate, crutch, sack and cup built into it, plus a physics asset, so this box is larger than a person.
- **Near corner:** working back from the screenshot, the box's near side is likely only about 60–100 cm from the camera, and it is about 1–1.6 m wide. A wide box that close projects to the roughly 1000 px frame we see.
- **Fallback:** the 20 cm person fallback only catches boxes that are too thin, never ones that are too wide. So yes, it should also run on a box much wider than a person. A better fix is to anchor the person box on Hobb's own body.
- **Best question it raised:** this piece has now had four engineer attempts that guessed at the box. None of them was allowed one line of output to measure it. Should the next brief allow that?

## What I noticed
- **The box used is the figure's Bounds** (STATIC). `DDFigureBoundsOf` (DDDemoHUD.cpp 427–437) takes the talker's attach parent and uses its `Bounds.GetBox()`. `AddTalker` (DDSceneLayout.cpp 422–442) attaches the talker at the figure's pivot, which is Hobb's feet. `AddBareFigure` (323–336) sets no bounds options: the source has no BoundsScale, no bComponentUseFixedSkelBounds and no bounds extension. So the box is whatever the engine computes for that mesh.
- **Hobb's mesh is a person plus his things** (STATIC, `hobb_build.py` 336–428):
  - a crate seat about 46 × 40 cm, centred on his pelvis;
  - a crutch 30 cm to one side of his pelvis, about 1.1 m tall;
  - a sack 62 cm in front of his pelvis, with a radius of about 17 cm;
  - a tin cup in his left hand.
  
  These are part of the same mesh, so they are inside its bounds.
- **There is a physics asset** (STATIC): `hobb_PhysicsAsset.uasset` sits next to `hobb.uasset`. When a skeletal mesh has a physics asset and fixed bounds are off, the engine builds its bounds from the physics bodies, not from the visible mesh. I cannot open the .uasset as text, so I can't say whether that asset is assigned, or how big and where its bodies are.
- **The props alone do not account for the whole width** (SIMULATED, assuming about a 90° field of view, so about 640 px per unit of side-distance over depth):
  - The props give a footprint of about 60 × 100 cm. Placed 150 cm away, that frames at roughly 430 px left and 130 px right of centre.
  - The screenshot measures about 597 px left and 431 px right of centre.
  - So the box is likely larger than the visible mesh, about ±1.6 × its near depth around Hobb. Physics-body or reference-pose bounds are the likely extra source. That is inferred, not measured.
- **The leaning is consistent, not proof** (SIMULATED). Hobb faces screen-left, and the sack is in front of him. The frame reaches further left than right, which fits.
- **The height looks right** (observed in the screenshot). The frame's top sits just above his head, so whatever widens the box is mostly sideways.
- **The test passed but the picture failed** (STATIC). The script marked outline_person PASS. Looking at the screenshot is what caught the fault, the same thing the giant-chest note warns about.
- **One latent hazard** (STATIC). If the figure check ever fails, the next fallback is `DDVisibleMeshBounds(GetAttachParentActor())`. For a talker, that parent is the whole ADDSceneLayout, which means the whole town. The 20 cm guard would not catch it, because that box is huge, not thin.
- **A stale comment** (STATIC). DDDemoHUD.cpp 703–704 still says no frame is drawn when a corner is behind the camera. Near-plane cutting has replaced that behaviour.
- **What worked** (STATIC). The chest frame (looking down at −41.8°) and the leaf-only door frame passed when the engineer looked at them. The earlier analyst's leaf-only proposal held.

## Patterns
- **The same fault repeats:** a box chosen by rule, never measured.
  - sw-outline-3: the door box held the wall.
  - Before sw-outline-4: Hobb's box was zero-sized.
  - Now: Hobb's box is too wide.
  
  Each time the engineer reasoned about the cause and changed the code. Each time the next picture showed a different fault. My inference: one diagnostic line of the box size per target would have settled each round in a single run. The one-test-run rule plus "remove the log line" kept that from happening.
- **The size guard only looks one way.** It was written for the zero-box failure, the one we had just seen. It says nothing about the opposite failure.
- **The cost is mostly retries.** sw-outline-4 took four starts, three of them stopped by the token pace. The finished run cost $0.138 over 100 turns, about 3.4M cache-read tokens, to reach "the likely cause is…".

## Questions I asked
- **"What is this box actually made of?"** This found the props in `hobb_build.py` and the physics asset. It was the most useful question.
- **"What would have to be true for this to work?"** The person had to be the only thing in the box. With his crate and sack in the same mesh, that is never true.
- **"Where else could this fail?"** This found the attach-parent fallback that would frame the whole town.
- **"Who would know this best?"** The Asset Curator built the mesh and its physics asset. The engine knows the real Bounds. Neither has been asked.
- **"Is this a symptom or the cause?"** The wide frame is a symptom. The cause is that a mesh's bounds are not "the person", and nothing measured them.

## What I looked into
- **No helpers and no web search.** This run allowed only Read, Glob, Grep and WebSearch.
- **What I relied on without checking:** that a skeletal mesh uses physics-body bounds when it has a physics asset and fixed bounds are off. That is from my own knowledge of Unreal Engine (medium-high confidence), not checked against UE 5.8 documentation this run. That is an evidence gap.

## Questions for the developer
- **One diagnostic line:** may the next sw-outline brief allow it? The line would print the figure box's centre and size, the eye position, the field of view and the nearest corner's depth for each target, and be removed in the same piece afterwards.
- **What the frame should hold:** should it go around Hobb alone, or Hobb with his crate, crutch and sack? This is a UI choice, not mine.

## Proposals
- **PROPOSAL 1: a body-anchored person box for talkers.** Build the 60 × 60 cm box around the figure's pelvis bone (`GetBoneLocation("pelvis")`), not around the mesh bounds. Take its height from the head bone plus about 15 cm, so seated and standing figures both fit.
  - *Other options:*
    - (a) Keep the figure Bounds, but replace any box with a side over about 120 cm with the person box at the figure's location, using the figure box's top as its height.
    - (b) Use only the physics bodies of the person's bones.
  - (a) is the smallest change. Changes no constraints or authority.
- **PROPOSAL 2: make the guard two-sided.** For talkers, the fallback runs on an invalid box, a side under 20 cm, *or* a side over about 120 cm. Remove the attach-parent (layout) step for talkers entirely. Changes no constraints or authority.
- **PROPOSAL 3: measure first in the next brief.** One run prints the box data (as above) and takes the pictures. If the numbers confirm the cause, the fix goes in during the same piece. Changes no constraints. The one-run bound stays the user's call.
- **PROPOSAL 4: a small asset check.** The Asset Curator, or the reader squad, confirms whether `hobb_PhysicsAsset` is assigned to `hobb` and whether its bodies cover the props. This decides whether option (b) above is usable.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer, then the Software Engineer: the next target-outline brief should allow one diagnostic print of the figure box, eye position, field of view and near-corner depth, and adopt Proposals 1 and 2 or the user's choice. Also fix the stale comment at DDDemoHUD.cpp 703–704. The talker attach-parent fallback (which frames the whole town) is a latent bug.
- Asset Curator: check whether `hobb_PhysicsAsset` is assigned to `hobb.uasset`, and how big its bodies are and whether they cover the crate, crutch and sack.
- User, through the Producer: should Hobb's frame include his crate, crutch and sack, or him alone? And may a diagnostic log line be used for one run?
- Evidence gap: the UE 5.8 skeletal-bounds behaviour was not checked on the web this run. FACT-FINDERS: research team - in UE 5.8, when does USkeletalMeshComponent::Bounds come from PhysicsAsset bodies vs mesh imported/extended bounds, and does it follow the current animation pose. This decides how Hobb's outline frame should be sized in the target-outline piece.
