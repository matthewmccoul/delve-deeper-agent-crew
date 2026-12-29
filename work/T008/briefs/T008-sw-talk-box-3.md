piece: negotiate

After sw-talk-box-2 (read its report, and item 3 of section 3 in `work/T008/software_report_sw-monster-talk-3.md`, which gives the line numbers). Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`. 

Do only item 3: a short list to pick what to give or trade, with "Gold (N)" for a gift, N being what the group's bar asks for, refused plainly when the purse is short. Then one build and one short run, standing the hero by a crawler with no walking: it says its own words, takes a chosen gift, and trades. Take pictures of the list and of its words. Creatures have rules about which standing allows which choice (`talk_rules.json`): set the standing first. In Python `talk_offer` gives `(item, price)`, or `None` when there is no offer; the yes/no is dropped. The earlier trade test (`Tests/t008_trade_rules_test.py`, `offer()`, about 105) looked for three values, so it never saw an offer: mend that line, run its trade rows too (a swap of equal worth, a swap plus gold, and a purse too short), and it needs neutral standing for the dungeon question and friendly for the loot one. Mend what the run shows. Report: `work/T008/software_report_sw-talk-box-3.md`.

When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
