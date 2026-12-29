**Answer to the brief (T008-inquiry-systems-sw-outline-3-1, piece target-outline)**

**Version:** 1 · **Task:** T008 · **Author role:** development-development-systems-analyst (helper inquiry) · **Inputs read:** the brief; `DDDemoHUD.cpp` (lines 377–694); `DDDemoInteractable.cpp` (lines 18–46) and `.h` (lines 165–170); `dd_outline.py`; the sw-outline-3 reply log · **Evidence label:** STATIC for code reading, SIMULATED for the geometry, WEB none, EXECUTED none.

**Summary.** The two canvas sizes most likely come from two HUD draws in one session (an editor viewport plus a PIE window, or a stray second editor run), not from one HUD drawing at two sizes. The diagnostic log's static state is shared across all HUD instances, so it alternates between the two. That is a logging effect and does not by itself make the door frame wrong. The door frame is too large because its box comes from every visible mesh of the linked door actor, so any wall piece on that actor widens it, and near-eye perspective can stretch it further. The chest stand at 220–260 cm is sound by geometry, provided the eye height and FOV assumptions hold, which I have not verified. I did not write any file: the brief names no output path.

**What I noticed (with what is known and from where)**

- Known (STATIC): `DDOutlineBounds` (`DDDemoHUD.cpp` 400–417) takes the visible mesh bounds of the target, falls back to the attach-parent actor (the Hobb fix), and then to the components' bounds. `DDVisibleMeshBounds` (377–398) combines the boxes of every visible mesh component of one actor. For a door, `DDSightTargetOf` (`DDDemoInteractable.cpp` 18–28) maps the Door marker to its `LinkedDoor` actor, so the frame is built from whatever meshes that door actor carries.
- Known (STATIC): `DDOutlineScreenBox` (424–504) clamps the projected box to `0..ClipW` and `0..ClipH`. A box whose corners project far above or below the canvas is therefore cut off at the edges, which matches the top and bottom clipping in the run-3 door picture.
- Inferred: the 933×742 canvas (aspect about 1.26) looks like an editor viewport panel; 1280×720 looks like a PIE window. The alternation in `DDOUTLINE` lines would then mean two viewports drawing in one session. The engine's `AHUD::Project` and `DrawRect` were not read, so I cannot confirm they share one canvas.
- Process fact (STATIC, from the reply log): the run exceeded the three-run limit (stray run, ticket 269110), and two unattributed sessions ran at 21:59 and 22:02–22:10 UTC (that is 4:59 and 5:02–5:10 PM Eastern). Two editors writing to the same log would produce exactly this alternation. This is the most direct explanation I can find for the two sizes, and it is a process problem.
- Simulated: with a 90° horizontal FOV, the vertical half-FOV is about 29.4° at 16:9 and about 38.4° at 933×742. A door box corner close to the eye projects far off-canvas, which explains a stretched and clipped frame even if the box is correct.

**Patterns**

- The two canvas sizes and the clipped frame look like two separate things. The first is probably from concurrent editor instances. The second is probably the box content plus perspective. Neither needs the other. (Inference.)
- The door result is the same kind of fault seen with Hobb: the outline is computed from a wider set of meshes than the thing the player sees. The Hobb fix narrowed the fallback. The door likely needs the same narrowing, applied to the door leaf only. (Inference.)

**Questions I asked**
- *Is this redundant, or does it run twice?* Yes: `DrawHUD` runs once per viewport, and the static log state is shared across all of them. This makes the alternation look like a bug where none exists in the frame itself.
- *Where does the other copy come from?* The stray run and the two unattributed sessions at 4:59 and 5:02–5:10 PM Eastern are the only other candidates in the records.
- *What is the outline measuring?* The door actor's visible meshes, not the door leaf. This is the gap to close.
- *Is the rule right, or only the number?* The rule should be stated as an angle, not a distance (see below).

**What I looked into**
- Only the code I could read in the game's source. Not checked: the door actor's components (the Blueprint or `.uasset`, which I cannot read as text), `DDChest` mesh setup, and the engine source.
- No web search done. The question is about this project's code, not general practice.

**Answers to the two questions**

1. *Two canvas sizes and the door frame.* The two sizes most likely come from two draws in one session (editor plus PIE, or a stray editor). That explains the log alternation, not the frame. The door frame is too large because the box includes every visible mesh of the door actor, and it is clipped because the corners project beyond the canvas near the eye. Both explanations are INFERRED until a run with one editor, a log per viewport, and a door box printed in world units confirms them.

2. *Chest stand 220–260 cm.* Sound by geometry. If the eye is about 100 cm high (not verified) and the chest centre is at floor level, the look-down at 150 cm is about 34°, beyond the 29.4° half-FOV at 16:9. At 240 cm it is about 23°, inside it. This matches the Producer's picture: the chest sits below the frame at 150 cm. The rule is better stated as "chest centre within about 20° of pitch 0, at the viewer's eye height", so that the stand adjusts if the eye or FOV changes. Both the eye height and the FOV setting are NOT RUN checks.

**Questions for the developer**
- Should the outline test run with one editor only, and should the log name each viewport so that two sizes can be told apart?
- Is a wall piece on the door's actor meant to be part of the door outline? (The Producer suggested it is not.)

**Proposals**

- **PROPOSAL (small mend, not written by me):** in `DDDemoHUD.cpp`, `DDOutlineBounds` (lines 400–417) should take the box of the door leaf component only (the mesh named for the door), not all visible meshes of the linked actor, when the target is a door. The change is a name or tag filter in `DDVisibleMeshBounds` (377–398). Confirm the leaf's component name first, since I could not read it.
- **PROPOSAL (process):** run one editor per test, and check the task's run count before starting. The stray run and the two unattributed sessions are the likeliest source of the two canvas sizes.
- **PROPOSAL (test rule):** replace the fixed "about 150 cm" stand with a rule in `dd_outline.py`: stand so that the target's centre is within about 20° of pitch 0 at the viewer's eye height. This keeps the rule valid if the eye height or FOV changes. It does not change a game rule.

No constraints or authority are changed by these proposals.

**Output:** none. The brief names no output path; if one is given, I will write this answer there.

STATUS: done
OUTPUTS: none
ISSUES: (1) Brief names no output path for the thoughts file; Producer to name one for the next run. (2) Door actor's component setup (Blueprint or `.uasset`) and `AHUD::Project`/`DrawRect` canvas behaviour are not checked; owner: sw-outline next brief. (3) Eye height and FOV setting are not verified; owner: Software Engineer, to print them in the next test. (4) Stray editor run (ticket 269110) and two unattributed sessions at 21:59 and 22:02–22:10 UTC; owner: Producer, to check the run count and stop extra editors.
