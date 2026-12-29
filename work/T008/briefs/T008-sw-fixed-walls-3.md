piece: fixed-walls

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.

Small job: put the speed-test view in the right room, before the Producer runs the lead's eight tests with it.

The Producer ran `-DDPerfView` twice on December 27, 7:01 to 7:03 PM Eastern (`C:\src\a8_package\perf8\20261227-190059`). It works: it stands, times itself, writes the CSV and closes. Two things are wrong with it:

1. It logged `perf_view_pick room=c_11_5 yaw=90 pieces=30 torches=0`. The lead's test needs a busy, torch-lit room. The floor has 95 torch holders and the same log shows torches being made, so find out why the count is 0 (perhaps the torches are not placed yet when the room is picked, or the count looks for the wrong thing) and mend it. Choose the room and direction with the most wall, floor and ceiling pieces and burning torches in view. Log the choice, and make it the same on every run.
2. There is no picture. When the measuring is over (after `csvprofile stop`, so that it cannot disturb the numbers) save one screenshot of the view, and log its path: `DDEVENT perf_view_shot <path>`.

Change nothing else. Paths: `Source\DelveDeeperTest\DDPerfView.*` in `C:\src\a8_freeform_unreal\DelveDeeperTest`, and a "Round 3" section in `work/T008/software_report_sw-fixed-walls.md`. In that report also mark the two 158-draw-call captures of round 1 as not valid: they never drew the scene (see `work/T008/fact_finding/sw-fixed-walls.2-analyst.md`).

You asked (sw-fixed-walls.1) how Unreal 5.8 groups draw calls and what its CSV recorder counts. The answer is in `work/T008/fact_finding/sw-fixed-walls.1-research.md`. Read it before you start.

Build once. You cannot start a `-game` session: the Producer runs the view when you report "built". Stop limit: 2400 seconds. End with STATUS, OUTPUTS and ISSUES.
