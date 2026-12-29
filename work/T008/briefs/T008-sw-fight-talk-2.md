piece: fights

sw-fight-talk ran out of time waiting for the editor and wrote no report. Its code is in and compiles, and `Tests/t008_sw_fight_talk_test.py` is rewritten and parses. The first run proved less than it seemed: the hero died after 19 damage, so "calmed" was a death page, and a hostile crawler refuses to talk of peace by design and only takes gifts. The new test gives a potion, which crawlers like, before any blow.

Read `work/T008/briefs/T008-sw-fight-talk.md`. Check by reading that each thing it asks for is in the code (the gate, `SendHome()`, the first blow, `TakeBlow`, Hobb's lines from `hobb_god_lines.json`); add what is missing, and build if you changed anything. Run the test once and mend what it shows. Keep the hero alive: plenty of HP by script is fine. Write `work/T008/software_report_sw-fight-talk.md` early.

When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
