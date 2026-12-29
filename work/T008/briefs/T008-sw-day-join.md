piece: day
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. This is a short job, made to fit your room. Start changing files within your first few steps. Read only what is named here.

Join `DDWatchers.h` and `DDWatchers.cpp` (Hobb's daily opinion of the hero) to the game. The plan is ready; carry it out.

1. The Producer has already copied the files into the project. Do not read or retype them whole.
2. Open `work/T007/parts_in/JOIN_hobb.md` and make its changes, one after another. For each: Grep the project for the anchor text (the line numbers are old), read a few lines around it, Edit. Go on to the next.
3. `orchestration/unreal_build.sh`, and mend what it complains about, until it ends with EXIT=0. Other engineers are building too: if a file that is not yours stops the build, wait a few minutes and build again.

The one before you found that a day already passes through one function, `AdvanceDay` in `DDGameStore_World.cpp`, called by the inn's rest and by Wait, and that the join is section 4a: `DDWatchers::AssessAll(*Hero, Game.Day)` before `MarkChanged(true)`. A long Wait is one call with its length.

The Producer has settled the four open points: (1) Hobb's coins count for six points a day at most; (2) his count of days away starts from the last greeting; (3) an answer moves the score by 15 at most either way, and the choices allowed are warm, neutral, cool and wary: put both into the check of the answer; (4) he knows what happens at the town gate, for now. Also make sure that a load never judges the same day twice.

Playing it is the next job's work, not yours. If your room runs out, stop and say which change you had reached, so the next one starts there. "Built" means it builds with your changes in.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
