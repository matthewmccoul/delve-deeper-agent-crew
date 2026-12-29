piece: healer

Finish paid healing (`work/T008/software_report_sw-healer.md`, items 1, 3 and 4): the price comes from `talk_rules.json`, the lines from the data. Then run it once in the editor: a hurt hero asks for healing, pays 8 gold at level 1 and is at full health with no day passed; a hero at full health pays nothing; a hero without the gold gets nothing. Decided: the healer restores no mana, and no afflictions are added for the demo. `work/T008/fact_finding/sw-healer.1-ctp.md` suggests `DDTalk.cpp` may already read `talk_rules.json`, which would save a change to the shared DDRules files: check that first.

Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Rough is fine; the rule must work. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
