piece: reach

What the lead wanted: you can press E on a thing when you are close to the thing itself (the nearest side of its box), however big it is, not to a point in its middle. Torches keep their shorter reach.

Project: C:\src\a7_submission\DelveDeeperTest (the one in orchestration/unreal_project.conf). Engineer's report: work/T011/software_report_sw-reach.md.

Write ONE test script, `Tests/reach_tour_test.py`, that goes round several things in one editor run, using the moves in `Tests/dd_moves.py` (look at `Tests/walk_up_test.py` for how walking up, pressing E, taking a picture and writing a results file are done; copy that pattern). Do not edit any game file or map; anything changed for the test (scale) is changed only in the running game and only for that run.

Stops, in order. At each: walk up, put the dot on the thing, take a picture BEFORE E (to show the prompt), press E, wait ~2 s, take a picture AFTER. Write one plain line per stop to the results file: what prompt text showed (if any) and what happened after E (dialogue line, door opened, chest opened, etc.).
1. A person (the shopkeeper or another town talker), at a normal distance.
2. A town door, standing near the door's handle side / middle of the door, not its hinge.
3. A chest (in the dungeon map, if that is where chests are; load it the way other tests do).
4. A torch holder, at normal torch distance.
5. A BIG person: scale one talker up about 6x in the running game. Stand about 2-2.5 m from the nearest side of its body (far from its middle), and tilt the view up so the dot is on its UPPER part (chest/head), not its middle. Picture before and after E.
6. Small in front of big: keep the big talker, and stand so a small interactable (another talker, a torch, or a door/chest nearby; move the small talker in front of or beside the big one if needed, in-game only) is between you and the big one, dot on the SMALL one. Picture before and after E; note which one answered.

If a stop cannot be reached (no such thing in the map), write that line and go on to the next stop; don't fail the whole run.
Also make one side-by-side picture of all the stops if the pattern in walk_up_test.py makes that easy.

Check the script loads (syntax) but you do not need to run it in the editor; the runner will. Say in your reply the script's path and how to run it (`orchestration/unreal_test.sh reach_tour_test.py`).
