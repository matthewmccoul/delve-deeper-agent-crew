piece: reach

What the lead wanted: you can press E on a thing when you are close to the thing itself (the nearest side of its box), however big it is, not to a point in its middle.

Mend `Tests/reach_tour_test.py` again (project C:\src\a7_submission\DelveDeeperTest; keep ONLY_BIG = True). Last run: work/unreal_logs/shots/test_reach_tour_test_20261228T191802Z/. The pictures (Saved/Screenshots/T008/reach_tour_test_001_stop5_before.png and _003_stop6_before.png) show two script faults:

1. Stop 5: Hobb (DDTalker_0) is NOT big in the picture; he is his normal size. The row even says "middle of it 225 cm from you", same as the side, so the scale never reached what is drawn. The figure you see is probably a separate actor (see the talker/figure attachment in Source/DelveDeeperTest/DDSceneLayout.cpp and DDReachBoxOf in DDDemoInteractable.cpp: "a talker's box is its figure's box"). Scale the figure actor(s) as well as the talker (e.g. every actor from get_attached_actors, or whatever the layout uses), in-game only. Use 4x instead of 6x so the head stays in view. Print the box (get_actor_bounds on the figure) before and after scaling in the results line, so the next run can tell the scale took. Stand 225 cm from the nearest side of the scaled box; the middle must then be well past 280 cm. Tilt the view up so the dot is on his chest/head, and make sure the dot is on the figure, not on the crate under him.

2. Stop 6: the shopkeeper is not in the picture at all and the dot is on grass. Moving DDTalker_1 did not move what is drawn (same cause). Move her figure too, or do it the other way round: leave the shopkeeper where she is, move big Hobb (talker + figure) so he stands just behind her as seen from your stand, and stand 110 cm from her nearest side with the dot on her body. Picture before E must show her with the dot on her and big Hobb behind/beside her.

Check it compiles.
