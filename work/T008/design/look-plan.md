# The new look mechanic: plan

December 27, 2026. Built on the Systems Analyst's second look (`work/T008/fact_finding/looking-analyst-2.md`) and the pipeline report beside it.

## The rule to build
E acts on the usable thing closest to the dot. Closeness is the 3D angle from the camera's view to the thing's aim point, so up and down count. Only things within a small angle qualify; if none does, there is no focus and no prompt. Reach, the height gate, the "has a prompt" filter, the sight check and the dead-hero rule stay. The nearest-thing fallback goes. A new thing must hold the best place briefly before focus moves to it. The torch-holder rule stays until a test shows it is not needed, and it is removed only on the lead's word.

Starting numbers, both adjustable without a rebuild: angle 11 degrees, hold 0.15 seconds. They are guesses; play sets them.

## Queue (lane `look`, in this order)
1. **Design** (Systems Designer, `sys-look`). One page, `work/T008/design/look-rules.md`: the rule above made exact for every kind of usable thing (door, door marker, chest, torch holder, barrel, body, loot pile, trap or search target, talker, town figure, scene door): its aim point, its reach, what may block it. Says whether E acts at once or asks first. Done when every kind has a row.
2. **Build** (Software Engineer, `sw-look`). Change the scoring in `DDDemoCharacter.cpp` (about lines 619 to 686) to that sheet. Keep the old scoring beside it behind a console variable, so one switch goes back. Angle and hold are console variables. Done when it compiles and one launch shows a focus and a no-focus case.
3. **Test** (QA Tester, `qa-look`). One run, a table with a row per kind: aimed at it, it takes focus; turned away, nothing does; looking up and down changes the pick; two things close together pick the one under the dot; nothing is picked through a wall; a floor plate and a wide door can be picked without hunting. Also which of the old tests now fail only because they stood the hero for the old rule. Done when every row has a result.
4. **Assess** (the lead, at the keyboard). Play it with the switch both ways. Judge too loose or too fussy, and say the angle and hold. After that: delete the old scoring, and decide the torch-holder rule.

## How it is judged
It passes when every kind can be picked, no prompt shows with nothing near the dot, and it feels right to the lead. A row that fails goes back to step 2 once; a second failure on flat or wide things reopens the Analyst's other option (a trace channel with a box per kind).

## Known risks
Flat floor plates and wide doors are judged by one aim point each and may rank badly. Older tests stand the hero for the old rule. No shipped game's numbers are known. Each launch takes the screen once.
