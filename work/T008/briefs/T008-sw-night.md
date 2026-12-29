piece: watchers
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. This is a short job, made to fit your room. Start changing files within your first few steps. Read only what is named here.

After a night, the player must feel that the town noticed. Build section 2 of `work/T008/design/screens.md` (lines 100 to 152), with one change the Producer has settled: **no list of deeds.** The GDD rejects open displays (line 797), so the page shows the day, and what one to three people say this morning, and nothing else. The lines name in passing what the hero did; that is how the player connects the two. If nobody changed: "Nothing you did was noticed."

The gods' lines sit under `gods.good`, `gods.neutral` and `gods.evil`, while `watchers.json` calls them `god_good` and so on: match them when you read the file. A god says nothing aloud, so their line is told and not spoken.

**An up line names only a deed that raised the score, and a down line only one that lowered it**: the points of each deed are in `watchers.json`. Take the deed that moved the score most. If there is none on that side, use a line without `{deed}`, or say nothing. The Narrative Designer asked for this, because one wrong pairing would spoil the whole effect.

The lines are in `work/T008/design/watcher_lines.json`, under `morning_after`, with the phrases for `{deed}`. Copy the file into the project's data folder and read it with `UDDMapLibrary::ReadDataFile`. Then let the shopkeeper greet the hero by stage, and Hobb choose his rumour by stage, from the same file.

What counts as done: rest once after giving Hobb coins, and once after robbing one of the crew; the page comes up each time with fitting words and closes with E, Enter or Esc. One picture of each. It builds, EXIT=0.

**Hobb.** The file holds two sets of his rumours. Use `hobb_teague.hobb_bands`, the set the game already reads, and leave the other alone. At neutral a rumour stays vague: no direction and no distance. Those come from friendly upward. In `watchers.json` he is called `hobb`, in the lines `hobb_teague`: they are the same man. If a change ends on a stage with no line, say nothing.

**You asked, and here is the receipt.** The research team's answer is in `work/T008/fact_finding/ui-screens.1-research.md` ("Findings"). In short: the games that do this well save the deed as a named fact and then pick a line that names it, and small callbacks are cheap and work. A watcher names only a deed they could have seen, which is the list each one has in `watchers.json`.

Where `{deed}` opens a sentence, give the phrase a capital letter.

**The judges are joined (the Producer, 12:05 PM).** Each night `DDWatchers::AssessAll` judges the hero through `DDJudge::Judge`, for all seven, and saves the score, the reason and a god's act (`action_id`, `check_name`, `check_bonus`) in the hero's `Watchers`. `UDDGameStore::NoteDeed(id)` writes down a deed each time it happens; `watchers.json` lists the deeds each watcher hears of and the most it counts in a night. Already written down: coins, purchases, sales, haggling, a rest in the dungeon, a bandit attacked.

Write your report to `work/T008/software_report_sw-night.md`, and to no other name.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
