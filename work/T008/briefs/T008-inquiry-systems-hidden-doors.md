piece: hidden-door

To the Development Systems Analyst, from the Producer. A reviewer sent a piece back, and by the lead's rule you answer the questions in `sys_analyst_failure_Qs.md` (crew folder). Read them there and answer each in up to two paragraphs.

What was sent back: the hidden doors, by the QA Tester at 9:55 PM Eastern, `work/T008/reviews/qa-hidden-doors.md`. The game passed all that really ran. The reason for sending it back is the test script, which put the hero inside the wall's collision, so three checks were void. It is the third time tonight that a test put the hero in the wrong place (see also `work/T008/reviews/qa-fixed-walls.md`).

What the Producer has done already: started `qa-hidden-doors-2` with the standing mended (`work/T008/briefs/T008-qa-hidden-doors-2.md`). The reader squad's report on the stopped walk is `work/T008/fact_finding/sw-hidden-door-look-2.2-squad.md`.

One question of the Producer's own, after those: would one helper in `Tests/dd_moves.py`, which puts the hero in the open middle of a named room and proves they can move, be worth making, given that getting the game's features in comes first?

Read only. Your reply is the report. End with STATUS, OUTPUTS and ISSUES.
