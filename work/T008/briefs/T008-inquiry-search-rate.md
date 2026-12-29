piece: hidden

A question for you to decide, Systems Designer; the lead gave the team such decisions on December 27. Read `work/T008/fact_finding/sw-hid-lines.1-analyst.md` first.

An ordinary warrior with WIS 9 and INT 9 finds the easiest hidden place 6 times in 100 searches, and a search takes 3 seconds (`rules.json` "search": base 20, 5 for each WIS bonus, 4 for each INT bonus, 2 for each level above 1, 10 for a thief, less 5 for each point of difficulty, never under 5 or over 95). The Systems Analyst thinks that is too thin for an ordinary hero. The GDD wants Intelligence, Wisdom, level and class to decide the chance, so a warrior stays worse than a thief.

Tell me: (1) which numbers to change, if any, with the chance they give for a WIS 9 / INT 9 warrior, the same warrior at level 5, and a thief with WIS 14 and INT 14, at difficulty 1 and at the hardest difficulty in `hidden.json`; check that traps and secret doors, which use the same numbers, still make sense. (2) What should a successful walk-by notice do (`DDSearch.cpp` 374: its result is thrown away today)? `design/` or the T007 rules may already say. Numbers only, no new mechanics. Answer in the reply in one page or less, with the exact `rules.json` keys and values, marked PROPOSAL; I record the decision for the team.
