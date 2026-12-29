version: 1.0
task: T008
author role: development-software-engineer
piece: shop-line-test
status: built (parts copy only; game project untouched)
inputs read: work/T008/briefs/T008-sw-shop-line.md; work/T008/design/shop_line_test.json; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json (read and grep only); DDTalker.cpp lines 80-110 and 355-400 (how talk lines are loaded and chosen)
evidence label: STATIC (inspection and parse check) and EXECUTED (python3 -I json parse, log: stdout of this run)

## What was done
- Wrote `work/T008/parts_in/npc_dialogue.json`: the game's file with one line added. The line is `shopkeeper_talk_06` from the approved file, appended as the 6th entry (index 5) of `npcs[id=shopkeeper].subjects[label="Talk to the shopkeeper"].lines`, after "Come back alive and I'll still be here, with more on the shelves." It is a plain string, as the approved file asks. The line before it gets a trailing comma.
- The game project was not written to. Nothing under `/mnt/c/src/a8_freeform_unreal` was changed. No build or editor run was made.

## Important: this is not a byte-for-byte copy
- `cp`, `wc` and `ls` on the game's path were refused by the sandbox (the path is outside the allowed folder for this session). So I could not copy the file with a tool or check its size or checksum.
- The copy was written with the Write tool, from the text I read with the Read tool. Line structure matches the game (see checks), but it is not a verified byte copy. The one risk is whitespace the Read view does not show, such as a trailing newline at the very end of the file. The game file has no tabs and no carriage returns (Grep count 0 for each).
- To make the byte check, run `diff` between the game's file and `work/T008/parts_in/npc_dialogue.json` from a shell that can reach the game folder. Expected result: one added line, nothing else.

## Checks
| Check | Result | Label |
|---|---|---|
| Copy parses as JSON | valid; shopkeeper "Talk to the shopkeeper" has 6 lines; line 6 is the new text | EXECUTED |
| Line count, copy vs game | copy 245, game 244 (difference is the one added line) | EXECUTED (Grep count "^") |
| CR and tab characters in the game file | none (so the copy uses the same plain line endings) | EXECUTED (Grep count) |
| Only difference from the game file | by construction (copied from the Read text, one line added); not checked byte by byte | STATIC, NOT VERIFIED byte-level |
| The game's loader reads the new line | DDTalker.cpp:99-106 reads every string in "lines" into the subject; line 397 passes the chosen line through Fill(), which only replaces {placeholders}, and the new line has none, so it shows as written | STATIC |

## Finding for the Producer: the line is not in a random pool
- The approved file says the line goes "in the random pool" for this subject. The game's data does not do that. The subject has no `"order": "random"` field (its `bRandom` is false).
- DDTalker.cpp:393-394: a non-random subject uses a cursor and goes through its lines in order, one per talk, and wraps around. So the new line is heard on the 6th talk to the shopkeeper, then again every 6 talks. It is not drawn at random.
- I did not add `"order": "random"`. That would change how the existing subject behaves, which is a design and data decision, not mine. It is left for the Narrative Designer (who wrote the line) and the Systems Designer to decide.
- If they choose random, the change is a single field in `npc_dialogue.json` for that subject (the copy is ready to take it).

## Review
- The brief asks for the line to be looked at once by everyone who needs to. Suggested reviewers, through the Producer: the Narrative Designer (the line's voice and where it goes), the Systems Designer (the cursor versus random question above), and QA Tester (once the file is in the game, to see the line in play). I have not started them; the FACT-FINDERS line below asks for the second question.

FACT-FINDERS: Systems Analyst or Systems Designer - Does the shopkeeper's "Talk to the shopkeeper" subject (no `order: random`) cycle its lines in order, so a new 6th line appears only on the 6th talk, when the approved proposal says it sits in a random pool? Needed before the file goes into the game, because the answer decides whether `order: "random"` is added to that subject.

## NOT RUN
- Byte-level diff against the game file (sandbox refused the tools).
- Any Unreal build or editor test: not needed for a parts copy; not run.
- The line appearing in a talk in the game: not tested (QA's job after the Producer copies the file in).

## Evidence in this run
- Parse check: `python3 -I -c` reading `work/T008/parts_in/npc_dialogue.json`, printed "valid JSON; shopkeeper talk lines = 6". Stdout only, no log file.

## Open ISSUES
- Byte-level diff of the parts copy against the game file: owner Producer or the user (needs a shell with access to the game folder).
- Random versus in-order for the shopkeeper's talk subject: owner Narrative Designer and Systems Designer, via the Producer.
- Review of the line text and placement: owner Narrative Designer, via the Producer.
- The Producer copies `parts_in/npc_dialogue.json` into the game project only after the review; this run did not.
