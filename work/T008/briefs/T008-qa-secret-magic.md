piece: whole-game

The Software Engineer asks (sw-secret-magic.1): "QA - check the magic-key path and the hotbar-slot route for secret doors, which this run did not exercise, and check the found-door picture for any frame left before the find."

What was built: `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/software_report_sw-secret-magic.md`. A Thief found e09 with M on the third cast, and got 20 XP. One run, one script, short; start from `Tests/t008_sw_secret_magic_test.py`:

1. **The hotbar key.** The same Thief casts Unlock with its hotbar key (1) at the wall of a secret door not found yet, until it is found. If the floor has a secret door other than e09, use that one: it shows that magic works for every secret door. If there is none, say so and use e09. Mana goes down on each cast, and the XP goes up by 20 once. A mana top-up between casts is a test setting; say so.
2. **The magic key.** A Warrior with a magic key and no Unlock spell stands at the wall of a hidden door and tries the key as a player would (M, or its hotbar slot): the door stays hidden and the key is still in the pack.
3. **Nothing gives the door away.** One picture of the wall before the find: no prompt, frame or map mark at the door.

Test scripts are yours to change; do not mend the game. `unreal_test.sh` waits its own turn. Write `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/reviews/qa-secret-magic.md`, at most 12 lines, and end with `REVIEW: approve` or `REVIEW: reject - <why>`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together.
