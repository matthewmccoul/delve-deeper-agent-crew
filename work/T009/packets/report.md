# T009, the dragon: final report

Tuesday, December 29, 2026. Started 1:16 AM Eastern, approved by the last reviewer at 2:05 AM Eastern.

**What was done.** A new dragon was modeled, rigged and animated from the 3D modeling guide, placed beside the mine arch in the hand-in copy (`C:\src\a7_submission`), and given ten knock-knock jokes that go forward one line for each press of E. About 2 seconds after the punchline he breathes fire into the air at 35% opacity.

**What was run.** The project was built and the model was imported (`work/unreal_logs/test_t009_dragon_import_20261229T064421Z.log`, after the last change to the flame). The Software Engineer walked up to him once and all five lines came in order. The QA Tester's runners played him three times (`work/unreal_logs/hands/20261229T065106Z`, `20261229T065410Z`, `20261229T065911Z`). The fire is seen in the second of these, `film_006_09.jpg`.

**Reviews.** Critic: approved. QA Tester: rejected once for a missing fire, then approved after seeing the fire in his own film. Style Guide Agent: approved, 87.5.

**Was he made from nothing?** Two checks, done after the run. All 23 agent records of the task were searched (619 tool calls): no agent opened the guide's example dragon (`reference/characters/dragon.py`, `reference/clips/dragon_firebreath.py`) or any earlier dragon. The guide's page on clips, which the Asset Curator read, names the example files in one line. Line by line, 16 of the new script's 189 lines (8.5%) match the example dragon, and 15 (7.9%) match the guide's blank template that every model starts from.

**The lead's visit.** The lead walked up to him in the game at about 2:19 AM and did the dance. In the lead's words: "Beautiful. A job well done. Strong work, crew. Our dragon tells knock knock jokes."

**Known limits.**
- From where E works, his head and the fire are above the view, even looking up 35 degrees. A few paces back they are in view.
- The dragon is a placeholder, made by the project. The Style Guide Agent wants the final model more worn and less like a toy.
- The recording is `C:\Users\matth\Videos\dragon_run\2026-12-29_011529.mp4`, with the crew chat beside it.
- NOT RUN: a packaged build of the game with the dragon in it.

**Decisions needed.** Whether to keep the dragon as he is or leave him listed as a placeholder (`work/placeholders.csv`, T009-dragon).

## In plain words

The dragon you asked for is in town, next to the mine. He tells knock-knock jokes and breathes see-through fire after each one. It took the crew 49 minutes.

Everyone who needed to look at him has said yes. When you visit, step back after the punchline and look up, or you will miss the fire. You have been to see him, and he told you his jokes.
