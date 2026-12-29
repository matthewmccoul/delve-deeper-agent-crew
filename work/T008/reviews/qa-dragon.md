version: v1
task ID: T008
piece: dragon
author role: development-qa-tester (Process B)
status: reviewed - reject (joke round passes; fire timing, fire opacity, idle-fire and arch clearance not shown)
inputs read: work/T008/briefs/T008-qa-dragon.md; work/T008/briefs/T008-curator-dragon.md; work/T008/design/dragon_place.md; work/T008/reviews/style-dragon.md; work/T008/reviews/critic-dragon.md; work/T008/software_report_sw-dragon-code.md; work/T008/software_report_sw-dragon-in.md; work/T008/fact_finding/curator-dragon.1-research.md; agent_design/3d_model_pipeline/08_clips.md and 11_engine_notes.md; temp notes (all-times-eastern, gdd-first, lead-team-decides); GDD 03, 02 (Encounter/Resources), 04 (Saving)
evidence label: EXECUTED for the joke lines and the fire picture; STATIC for placement; SIMULATED where stated

## Run
- Command: `orchestration/unreal_test.sh t008_dragon_test.py` (one run, background; this run only)
- Editor: opened by this run, 7:15 AM Eastern; exit code 0; closed by the run at 7:16 AM Eastern
- Log: work/unreal_logs/test_t008_dragon_test_20261228T121534Z.log
- Result file: work/unreal_logs/shots/test_t008_dragon_test_20261228T121534Z/t008_dragon_test_results.txt
- Editor log: work/unreal_logs/shots/test_t008_dragon_test_20261228T121534Z/editor.log. Its only warning is an NVIDIA driver notice from the RHI (TSR 16-bit VALU disabled), not dragon-related.
- Pictures: the test's own pictures are in the project, `Saved/Screenshots/T008/` (`t008_dragon_test_001_dragon.png` at 250 cm, `t008_dragon_test_002_fire.png` at 900 cm). The run folder holds only the editor start picture (`shot_07-16-01.png`). No pictures were taken at idle or at the entrance.

## Lead's words checked
| Check | Result | Evidence |
|---|---|---|
| Dragon beside the dungeon entrance, out of the arch's way | NOT RUN in this run. Placement is on paper only (World Designer, clear of arch and doorway). No picture shows the entrance. | dragon_place.md (STATIC/SIMULATED) |
| E carries the five lines, right speaker on each | PASS | EXECUTED: J1 "[Demo] Dragon: Knock knock." J2 "[Demo] Rowan: Who's there?" J3 dragon setup line "Water." J4 "[Demo] Rowan: Water, who?" J5 "[Demo] Dragon: Water you doing, knocking jokes out of a dragon?" (log + result file rows J1-J5 PASS) |
| E advances the dialogue (one line per press) | PASS for the five presses in this run. E during the breath is ignored: not tested. | EXECUTED (result file rows) |
| Dragon waits 2 s after the punchline, then breathes | NOT VERIFIED. Test reports INFO: fire picture 4.55 s after the punchline key press (target 2.6 s). That interval includes the walk back to 900 cm, so it does not measure the 2 s wait. | EXECUTED (result row "fire timing") |
| Fire is see-through at 35% | NOT VERIFIED. Test does not read opacity. The 900 cm picture shows a pale, orange-tinged flame at the head; it looks light, but nothing is measured. Curator research (UNKNOWN) says 35% BLEND on UE 5.8 is untested. | EXECUTED picture (visual only); research file |
| No fire visible while the dragon idles | NOT VERIFIED. No picture before the punchline; the 250 cm picture cuts off the head, where the flame sits. | Picture 001 (partial) |
| Dragon in one piece | PASS (visual) at 900 cm: body, four legs with claws, wing and head with flame all joined. The head is cut off at 250 cm, so the head is not checked there. | EXECUTED picture 002 |
| Punchline ends with "!" (lead's "[punchline!]") | MINOR deviation: the punchline ends in "?", as the joke text is written. | Result row J5; critic-dragon.md |

## Defects and routing
1. **Not verified: fire timing (2 s after punchline).** Class: process (test). The test measures the fire from the key press with a walk in between. Routed owner: Software Engineer, to time the breath from the punchline without moving the camera. Re-test needed.
2. **Not verified: 35% see-through fire.** Class: process (no evidence). The test does not read opacity. Routed owner: Curator and AI Integration Engineer (sidecar has no Unreal path); research for the Unreal 5.8 route. A canary or a measured alpha read is needed.
3. **Not verified: fire absent at idle.** Class: process (test framing). Needs a picture before the punchline with the head in frame. Routed owner: Software Engineer (test).
4. **Not verified: entrance clearance.** Class: process (test). Needs one picture from the entrance looking at the dragon. Routed owner: World Designer (placement check in engine), Software Engineer (test shot).
5. **Head cut off at 250 cm.** Class: process (test framing). Routed owner: Software Engineer.
6. **Punchline mark.** Class: content, MINOR. Two punchlines end in "?" against the template "!". Routed owner: Narrative Designer. Lead's "!" is a template note, not a rule; decide with the team.
7. **Style items** (M1 smooth surfaces, M4 side-view read): not QA rules. Already in style-dragon.md (accept, score 87.5); no action for this verdict.

## What works
- The joke round works in the editor: the five lines, the speakers, and E advancing each line (EXECUTED).
- The dragon is in the level and is one piece in the picture; the flame appears by 4.55 s (EXECUTED picture).
- The editor opened, ran and closed cleanly (exit 0).

## Verdict reason
The joke round passes, but the 2-second wait, the 35% see-through flame, the no-fire-at-idle check and entrance clearance were not shown by this run, so the lead's words are not yet verified; the fix is a test change plus one re-run.

REVIEW: reject - the five joke lines and speakers pass in the editor, but the 2-second fire timing, the 35% see-through fire, the no-fire-at-idle check and the arch clearance are not yet shown by this run.
