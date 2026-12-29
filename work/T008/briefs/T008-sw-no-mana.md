piece: whole-game

When a hero has too little mana, pressing the spell's key does nothing at all, and nothing on the screen says why. The code returns without a word in `DDCombat.cpp`, `UDDCombatComponent::CastSpell`, at "Mana check only". The words are already written: `out_of_mana` in `Plugins/DelveDeeperContent/Content/Data/words.json` ("You reach for the magic and find nothing left in you. Rest, or drink a crystal.").

1. Show that line in the message log and on the screen, the way the game's other refusals are shown. Holding or tapping the key must not fill the log: at most once every few seconds.
2. If the Spells page or any other way of casting refuses for want of mana in silence, use the same line there.
3. Mana and spell costs keep their rules. The Systems Designer is settling the numbers beside you (`T008-sys-first-spell`) and may edit `rules.json` or `spells.json`: leave those two files alone.

One build, one run: a Mage casts Firebolt until the mana is gone and presses the key once more, with one picture of the line. Eight lines at most in `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-no-mana.md`.

sw-menu-tidy-2 is at work in the same tree and may edit `DDCombat.cpp` too (the floating words): make small edits, read the file again just before you save, and if a build fails in a part that is not yours, wait a few minutes and build again. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. `unreal_test.sh` waits its own turn. When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
