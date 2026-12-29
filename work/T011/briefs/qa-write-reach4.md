piece: reach

What the lead wanted: you can press E on a thing when you are close to the thing itself (the nearest side of its box), however big it is, not to a point in its middle.

Mend `Tests/reach_tour_test.py` once more (project C:\src\a7_submission\DelveDeeperTest; keep ONLY_BIG = True). Last run work/unreal_logs/shots/test_reach_tour_test_20261228T192147Z/reach_tour_test_results.txt says "DDTalker_0 figure NONE" — the script could not find the figure, so nothing was scaled and stop 6 gave up.

How the game finds the figure (Source/DelveDeeperTest/DDDemoInteractable.cpp, DDReachBoxOf, lines 94-101): the talker actor's ROOT COMPONENT IS ATTACHED TO the figure. The figure is `talker.root_component.get_attach_parent()` (a scene/mesh component, probably belonging to the town layout actor), and its box is that component's bounds. So:
- Figure = `talker.get_editor_property('root_component').get_attach_parent()` (or `talker.root_component.get_attach_parent()`).
- Before scaling or moving it, call `set_mobility(unreal.ComponentMobility.MOVABLE)` on it (it may be static, and a static component refuses to move or scale at runtime).
- Scale it 4x with `set_world_scale3d`. Print its bounds (`figure.bounds` / `get_local_bounds` or the actor bounds of its owner, whichever works) before and after in the results line.
- Stop 5: stand 225 cm from the nearest side of the scaled box, dot on his upper body (not the crate).
- Stop 6: leave the shopkeeper; move big Hobb's figure (set_world_location on that same component, after MOVABLE) so he is just behind the shopkeeper as seen from a stand 110 cm from her nearest side; dot on her body.

Check it compiles.
