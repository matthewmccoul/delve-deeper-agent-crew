piece: test-tools

A small job on the test tools; no game code. Two QA runs tonight lost rows because the script put the hero off the map or inside a wall. The Development Systems Analyst's advice is in the newest `agent_design/tests/logs/T008-inquiry-systems-hidden-doors__*.json` (key `result`), Proposal 1. The working way to do it is in `Tests/t008_qa_hidden_doors_test.py`, as the QA Tester mended it for the second run (`work/T008/reviews/qa-hidden-doors.md`, "Second run").

In `Tests/dd_moves.py` in `C:\src\a8_freeform_unreal\DelveDeeperTest`:
1. Add one move, `stand_in_cell(cell_or_room)`: put the hero in the open middle of a named cell or room, from the map the game loads and with the map's origin in the world; hold W for half a second; write a row with the place reached, PASS if the hero moved 20 cm or more and NOT RUN if not; and return which.
2. Give `stand_at`, `stand_at_point` and `stand_in_front` no new behaviour that could break the older scripts. In the help text at the top, say that a check whose setup failed is written NOT RUN and never FAIL.

Keep it under about forty lines. One editor run, with one short script that stands in two rooms and one corridor. Report: `work/T008/software_report_sw-stand-helper.md`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 2400 seconds. End with STATUS, OUTPUTS and ISSUES.
