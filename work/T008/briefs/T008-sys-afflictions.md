piece: whole-game

The GDD has two rules that the game cannot show yet, because nothing in it afflicts a hero:
- "For gold, a healer instantly heals all afflictions."
- "Fleeing fails only if the adventurer cannot act, for example when paralyzed or stunned."

Write the smallest set of afflictions that makes both rules true in play. Rough is fine, a rule left out is not. The Critical Thinking Pipeline has been through it (`/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/homestretch_2/mission7.out`, sections 4, 5 and 13). What it found:
- Poison alone does not make the flee rule true. One status that stops a hero from acting does.
- If that status lasts until the healer, a hero in the dungeon can never flee again. So it has to wear off by itself after a short time. But if everything wears off, nobody ever needs the healer. Settle this. One way is two afflictions, a short one that stops the hero from acting and a lasting one that the healer cures. Another is one affliction with a short and a lasting part. Take what is smallest and honest.
- A new field that is not saved is gone after a reload.

Decide and write down: each affliction's name, what a player sees and feels, its source in play (which trap or which creature's blow, the chance, whether Dexterity or Constitution resists it), how long it lasts in seconds or days, what it stops (acting, fleeing, moving, casting), what it does to HP if anything, what ends it (time, the healer, a night's rest, death and revival), the healer's price (the GDD: "Rates are TBD"; one price for HP and afflictions together is simplest), the words for the log, the HUD and the healer, and the test that shows each rule. No hero may be left with no way to do anything. Say what is the GDD's and what is a PROPOSAL.

Look first at what there is: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDGameStore_World.cpp` (HealAtHealer near 754, SpringTrap near 1681), `DDDemoCharacter.cpp` (FleeKey near 647, CanAct near 740), `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/traps.json`, `monsters.json`, `rules.json`, and `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/` (flee-rules.md, healer-rules.md, fatigue-rules.md). Change no game file: the Software Engineer builds from your page.

Write `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/afflictions.md`, at most two pages, so that an engineer can build it without asking. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together.
