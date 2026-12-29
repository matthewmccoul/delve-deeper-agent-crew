piece: negotiate

After sw-talk-box-1 (read its report, and items 3 and 4 of section 3 in `work/T008/software_report_sw-monster-talk-3.md`, which gives the line numbers). Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`. 

Do only item 4: the creatures' own words. Copy `monster_lines.json` and `bandit_trade_lines.json` (both in `work/T008/design/`) into `Plugins/DelveDeeperContent/Content/Data/` if they are not there, read them, fill the blanks from the game, and use them in place of the fixed words in `DDTalker.cpp`. A missing line falls back to the plain words. For a purse too short for a gift, say plainly "You do not have that much gold." Also one word: a loose stone, a rubble heap and a floor gap are not doors, so `HintNameOf` in `DDTalk.cpp` calls them "something hidden"; only a real secret door is "a secret door". One build. No test. Report in ten lines: `work/T008/software_report_sw-talk-box-2.md`.

When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
