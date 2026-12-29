piece: day
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. After a hero dies, the player can pick Switch, and another hero goes to fetch the body. All of today's tests stopped at the page. Nobody has played the fetching.

The Systems Designer rejected the piece because it saw no way home for the body (`work/T008/reviews/systems-day.md`, 1.1). The Systems Analyst found the way: `ADDBodyInteractable::CarryHome` in `DDBodies.cpp` (lines 185 to 201), E on the body where it lies, calls `BringBodyHome`, which takes a body in any state but Home. That is what the GDD asks for (lines 48 and 49: another adventurer attempts the retrieval), so do NOT build a timed return for Switch. The Analyst's whole answer: the log of `T008-inquiry-systems-sendback-6`, or ask the Producer.

1. A test, `Tests/t008_fetch_test.py`, with `Tests/dd_moves.py` and the start of `Tests/t008_death_page_test.py`: a hero dies in the mine, the player picks Switch, the second hero goes down, stands at the body, presses E, and the body is home; then the healer revives the dead hero for gold. Check the body's state after every step, not only the page. Take one picture of the body on the floor with its prompt.
2. If the body can't be seen, found or reached, mend that.
3. After Switch, tell the player in one line where the body lies (the words go in `words.json`).
4. The seer's list of bodies (`DDSeer.cpp`, about line 540) leaves out a body somebody has gone to fetch. Put it in.
5. Take out the two old T007 probe lines in `DDMenuShop.cpp` (about 750 and 928).
6. If the body is already at the healer, the page should say that the hero waits there for the fee, and not send anybody to fetch it.

Tests and builds go only through `orchestration/unreal_build.sh` and `orchestration/unreal_test.sh`. Report: `work/T008/software_report_sw-fetch.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
