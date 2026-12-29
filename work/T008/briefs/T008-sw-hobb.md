piece: day
**An answer that changes this job.** The Critical Thinking Pipeline read the code, and the day is mostly there already: `AdvanceDay` runs from the inn's rest and from Wait. Do not build a second one. What is missing on that path: asking the watchers, a good rest told apart from one an ambush broke, one single update for a long Wait, and a mark for each finished judgment so that a load never judges twice. More in `work/T008/fact_finding/consult-systems-designer.1-ctp.md`, under "Conclusion"; read only that part.

The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, tests in `Tests/`, pictures in `Saved/Screenshots/T008/`. Hobb's daily opinion of the hero is written and not in the game yet: `work/T007/parts_in/DDWatchers.h` and `.cpp`, with the joining lines in `JOIN_hobb.md`. Read `work/T007/fact_finding/ctp-hobb.md` first, the part with the answers together. His rules were cleared up: his coins count for six points a day at most, his count of days away starts from the last greeting, and he knows only what happens at the town gate.

Nine of the eleven roles said the same thing about our plan: the day is the spine, and nothing owned it. So with Hobb, make the day itself right. One function in the game store is the only way a day passes: rest in town, rest in the dungeon, and Wait after a death all go through it. It runs once for each passing (once for a whole Wait, with its length), it is saved, and a load never runs it twice. Everything daily hangs on it: the watchers now, the monsters' numbers next. `AdvanceDay` in `DDGameStore_World.cpp` is the start of it. The Systems Designer is writing the rules at the same time in `work/T008/design/day-rules.md`: use it if it is there, and do not wait for it.

Hobb is the pattern for all seven watchers, so what you join here will be used six more times. Keep the "brain" behind one small function: today a simple stand-in decides, and later the lead puts an API there. No key and no network call anywhere.

The AI Integration Engineer is designing the other six at the same time, from the same header. If you must change `DDWatchers.h`, say exactly what at the end of your reply.

What counts as done, in one run: give Hobb coins, rest at the inn, and his score goes up and his words get warmer; turn him down for a few days and they cool; the score is there after a save and a load; two heroes in one Game have their own scores. Rumors get better as he likes you more. One picture of him talking.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. Reports that bear on this are named above.
