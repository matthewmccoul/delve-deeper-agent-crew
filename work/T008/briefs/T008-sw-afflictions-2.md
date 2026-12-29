piece: whole-game

The afflictions are built (`/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-afflictions.md`; rules in `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/afflictions.md`). The last test proved very little, because of the script. Mend the script, mend one thing on the screen, and run it.

**The screen.** "Stunned" and "Poisoned" cannot be read: dark green words, half under the key line (`DDDemoHUD.cpp` 200-216; picture `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/unreal_logs/shots/test_t008_sw_afflictions_test_20261227T170515Z/manual_Poisoned_12-07-02.png`). Put them where nothing covers them and nothing is behind them but the dark panel, for example at the right end of the name row or in a panel row of their own, in a bright colour. A player must see at a glance that the hero is stunned or poisoned.

**The script, `Tests/t008_sw_afflictions_test.py`.** What I found by reading it:
1. `m.key("W", 1.0)` only starts the key and returns at once. The script reads the hero's place in the same instant, so 0.0 cm says nothing, neither while stunned nor after. Wait about 1.3 seconds before the second reading. The hero also stands against a closed door: use S, and first a control (S moves an unhurt hero).
2. `m.HERO["id"]` is empty when the hero comes from the creation page, so the rest at the inn and `_hero_now()` had no hero. Set it from `get_active_character_id` right after Begin.
3. "Ask for healing": `Tests/t008_healer_heal_test.py` reached it before. Use its way.
4. The Poisoned picture was taken while the hero was still stunned. Take the pictures from the script (`m.shot_ui`) at the moment each word is up.
5. The END row must not say PASS when the script broke off.

**Your two questions, answered from the files.** The healer's price comes from `talk_rules.json` (healer, base 5, per_level 3); `DDGameStore_World.cpp` 727-750 reads it, and 5 and 3 in the code are only for a missing file. So a level 1 hero pays 8 gold. For a fight to flee from: `Tests/` has flee tests; use the set-up of one that passed (cave crawlers are the weakest).

**What must be seen, in one run if you can:**
- a control step moves the hero; stunned, S does nothing; after the stun, S moves the hero again;
- X in a fight while stunned: the line "You are stunned and cannot flee!", no free blow for the flee, no XP; after the stun, X flees;
- a real fall into the pit stuns, and a real dart volley can poison (repeat the volley until it does, and give the number);
- poisoned in the dungeon: HP goes down by 1 every 15 seconds;
- the healer cures the poison for 8 gold, and with nothing wrong takes nothing;
- one night at the inn takes one day off the poison, and a save keeps it;
- pictures of "Stunned" and "Poisoned" that can be read, and the message log without "Demo:" and "Log:".

If a row fails, find out whether it is the script or the game, mend it, and run once more. That is allowed here. `unreal_test.sh` waits its own turn; qa-win-save is testing in the same tree and changes no game code. Write `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-afflictions-2.md`, at most 20 lines, and end with the STATUS line. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
