piece: search-and-traps
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, data in `Plugins/DelveDeeperContent/Content/Data/`. This is a short job, made to fit your room. Start changing files within your first few steps. Read only what is named here.

The demo needs three traps. One works: the gust, `trap_02` in `traps.json`, coded in `DDTraps.cpp`. Add the other two, a pit and a dart volley. Their places are in section 2 of `work/T008/design/places.md`, ready to paste.

1. Put both into `traps.json`.
2. Give each kind its own effect in `DDTraps.cpp`, beside the gust. The pit drops the hero, hurts by 1d6, and leaves them standing at its edge, never below the floor. The darts hurt by 1d4 twice, each with its own roll to resist. Keep the numbers in `traps.json`. Finding, disarming and walking round work as they do for the gust.
3. A found trap can be seen: use what the gust uses, in a shape that fits.
4. Only a Thief can pick a lock: the GDD says some cannot. In `rules.json` give each class `can_pick`, true for the Thief alone, and let the lock code read it. A hero who can't gets one plain sentence saying so, and still has the magic key, the spell and breaking it. A try that failed can be tried again.
5. Put something behind the four empty secret doors, as the table in section 4 proposes, in `hidden.json`.

Then run it once: set off both new traps, find and disarm each, and try a lock with a Warrior and a Thief. One picture of each trap. If `Tests/dd_moves.py` is there, use its moves.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
