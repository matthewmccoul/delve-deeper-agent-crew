piece: fixed-walls

The Producer ran your round 3 view at 8:12 PM Eastern (`C:\src\a8_package\perf8\20261227-201137`, run1.log and run2.log; pictures in `Saved\Screenshots\PerfView`). The picture works, and it shows the view is not usable yet: a dark passage facing a shut door, logged as `room=c_11_5 yaw=90 pieces=30 torches=0`. The lead's test needs a busy, torch-lit room.

One change, in `PrepareHero` in `Source\DelveDeeperTest\DDPerfView.cpp`: the room and facing with the MOST burning torches in view wins, and the piece count only settles ties. Today the two are added together, so a room with many pieces and no torch beats a lit one. The floor has 115 torch lights (the "Build Floor" line in the log), and they hang at the walls, so when you count torches let the room's box reach about 150 cm further on each side; otherwise a torch on the wall may fall outside its own room. Take rooms only, not passages (ids that start with `c_`), unless no room has a torch. Make the pick fail with a clear `perf_view_error` line if the winner has 0 torches, so that a dark view can never pass for a test again. Keep the same choice on every run, and keep the log line's format.

Change nothing else. Files: `DDPerfView.cpp` in `C:\src\a8_freeform_unreal\DelveDeeperTest`, and a "Round 4" section in `work/T008/software_report_sw-fixed-walls.md`. Useful: `work/T008/fact_finding/sw-fixed-walls-2.1-producer.md` holds the first measurements.

Build it once. Do not start a second build while one runs. You cannot start a `-game` session: the Producer runs the view when you report "built". When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 2400 seconds. End with STATUS, OUTPUTS and ISSUES.
