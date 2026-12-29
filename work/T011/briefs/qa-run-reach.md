piece: reach

What the lead wanted: you can press E on a thing when you are close to the thing itself (the nearest side of its box), however big it is, not to a point in its middle. Torches keep their shorter reach.

Run once: `orchestration/unreal_test.sh reach_tour_test.py` (foreground, timeout 4500000). Do not run it again for a better picture.

Show me (do not judge pass/fail, do not measure):
- The results file and the folder under work/unreal_logs/shots/ for this run.
- For each stop (person, town door, chest, torch, big person looked at high, small-in-front-of-big): the before-E and after-E picture paths, and one plain line each: what prompt text showed, and what happened after E (who answered / what opened).
- The side-by-side picture path, if made.
- New warnings and errors from the editor log (orchestration/unreal_test.sh prints them; else `python3 -I orchestration/editor_log.py`), and whether any screenshot shows a popup.

If the script breaks before finishing, say at which stop and paste the error lines.
