piece: fights

The words over a target in a fight: "hit" and "miss" (done-list row 15). In `Saved/Screenshots/T008/sw_plaque_float_hit.png` only the number 3 shows, near the top edge of the view. The word "hit" is a second text 30 cm above the number (`DDCombat.cpp` 475, `DDSpell.cpp` 293), so it is most likely above the edge of the screen. The "miss" word was cut off at the top in the same way (`work/T008/qa_report_qa-run-a2.md`).

1. One text and not two: "hit 3", in the hit colour, for blows and for spells. "miss" stays as it is.
2. A float is always inside the view: if its place falls above the screen or under the boxes at the top left and the map, it is drawn at the nearest free height, still over the creature's side of the screen. Its size stays steady with distance, as sw-talk-names built it.
3. A small creature that fights close to the hero stands below a level view: the crawler does not show in that picture, nor in `ambush_at_hero.png`. Do not change the camera. In the test, tilt the view down to it, and say whether it shows then. If it does not show with the view on it, that is a finding: say so.
4. The picture: the picture command takes about two seconds and a float lives 1.2 s. In the test only, slow the game (`slomo 0.1`) as the blow lands, take the picture, and set it back to 1. One picture of a hit and one of a miss, with the crawler in view.
5. In the same run talk to a creature once: the box and the log say "Cave crawler" and not mon_1.

One build, one run. Report in ten lines: `work/T008/software_report_sw-float-1.md`. If the Critical Thinking Pipeline has answered by then, read `fact_finding/sw-plaque.1-ctp.md` for how long the float should stay; do not wait for it. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Other engineers have files open in the same tree. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
