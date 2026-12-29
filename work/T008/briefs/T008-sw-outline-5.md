piece: target-outline

Hobb Teague's amber frame is about four times too wide and off-centre (Saved/Screenshots/T008/outline_person.png). The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, the code is `Source/DelveDeeperTest/DDDemoHUD.cpp`. Read first: `work/T008/fact_finding/sw-outline-4.1-analyst.md` and `work/T008/software_report_sw-outline-4.md`.

Measure first: one temporary log line printing the figure box's centre and size, the eye position, the field of view and the nearest corner's depth. Then fix in the same piece, using the Analyst's Proposals 1 and 2 as the numbers support: a box of the person alone, and a fallback for a box that is too big as well as too small, with no attach-parent step for talkers. Fix the stale comment near lines 703-704. Remove the log line.

Accept when the frame sits on Hobb in the picture, and the chest, door and no-target pictures still look right. Stop limit: two test runs (measure, then confirm).

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
