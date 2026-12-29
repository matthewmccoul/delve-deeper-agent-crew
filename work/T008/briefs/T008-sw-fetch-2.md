piece: day
Fetching a dead hero's body works from start to end: 20 of 20 steps at 4:13 PM Eastern on December 25 (`/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/t008_fetch_test_results.txt`). One dead end is left.

When the dead hero already lies at the healer and there is no gold for the fee, the page after death offers nothing, because Switch and "New character" are hidden (`DDMenuShop.cpp`, the early return for a body that is not Lying; read `work/T008/software_report_sw-fetch.md` first). The lead's rule stands: the body waits at the healer until the fee is paid. The Producer decided the rest: the player can always go on with somebody else, who can earn the gold and pay.

So on that page, keep the line that says the hero waits there for the fee, and offer two ways on: take up another living hero, if there is one, or make a new character. Neither sends anybody to fetch the body, because it is already in town. Check that the healer takes the fee from the hero who stands there when the dead one has too little.

Change only that. It builds, EXIT=0. Write one short test, `Tests/t008_healer_wait_test.py`: a lone hero with no gold dies, waits until the body is home, makes a new character from the page, gets 10 gold, and pays the healer; the first hero lives. Read `temp_notes/t008-test-scripts.md` first. Report: `work/T008/software_report_sw-fetch-2.md`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
