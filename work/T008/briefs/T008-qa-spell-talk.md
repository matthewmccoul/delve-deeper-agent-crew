piece: whole-game

Two changes of numbers have not been seen in the game yet. One run, one script, short:

1. **First spells** (`/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/decisions-first-spell.md`). Make a Human Warrior with Wisdom 6 and an Elf Thief with Wisdom 5. They start with 4 and 3 mana. The Warrior, hurt a little first, casts Mend once: HP goes up and mana drops by 4. The Thief casts Unlock once at a locked door: mana drops by 3, whether it opens or not. Cast with the hotbar key.
2. **XP for talking** (`/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/decisions-talk-xp.md`). Raise a cave crawler group from hostile to threatening by a gift: the XP goes up by 120. Reach the same stage a second time for the same hero (use the test's way of setting the standing back): 0. The editor must have been started after 11:20 AM Eastern, because the numbers are read once at the start.

Creation has 27 points, and the class's main stat must be 12 (Warrior STR, Thief DEX): a form over 27 is refused. Leave the other stats at the race's lowest. `Tests/t008_sw_nomana_test.py` makes a hero and casts by key, `Tests/dd_moves.py` has the helpers, and `Tests/t008_toll_allied_test.py` shows a gift. One picture of each spell being cast.

Do not mend the game: report what you see, each row with its numbers before and after. If a row cannot be set up, say so and go on. `unreal_test.sh` waits its own turn; the test runs in the visible editor window. Write `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/reviews/qa-spell-talk.md`, at most 15 lines, and end with `REVIEW: approve` or `REVIEW: reject - <why>`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together.
