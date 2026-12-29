piece: reach

What the lead wanted: you can press E on a thing when you are close to the thing itself (the nearest side of its box), however big it is, not to a point in its middle.

Mend `Tests/reach_tour_test.py` (project C:\src\a7_submission\DelveDeeperTest). The run in work/unreal_logs/shots/test_reach_tour_test_20261228T191401Z/reach_tour_test_results.txt did stops 1-4 fine, but stops 5 and 6 said NOT RUN: "no beggar or mysterious figure in town". The big thing does not have to be the beggar or the figure.

To save editor time, make stops 1-4 skip by default this time (a flag at the top, e.g. ONLY_BIG = True) so the next run does only stops 5 and 6, in town.

Stop 5, big person: pick any DDTalker actor in town (any class with "Talker" in it; list all you find in the results file). If there is a talker other than the shopkeeper (DDTalker_1), use it as the big one; if the shopkeeper is the only one, use the shopkeeper. Scale it about 6x in the running game only. Stand about 2-2.5 m from the nearest side of its (scaled) body, far from its middle (its middle should be well beyond 2.8 m), and tilt the view UP so the dot is on its upper body/head. Picture before E, press E, picture after E, line saying the prompt text and who answered.

Stop 6, small in front of big: keep the big one. Put a small interactable between you and the big one, with the dot on the small one: if there is a second talker, move it (in-game only) about 1.1 m in front of you, standing in front of the big one; if not, use a town door or other small interactable that is near, standing so the big one is behind or beside it. Picture before and after E; line saying which one answered.

Keep the picture names stop5_* and stop6_*. Check it compiles; the runner will run it.
