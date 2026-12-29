# The full audit

This is the long form of the one-page audit in the [README](README.md). It covers the crew of agents as a production line, for the build handed in as Assignment 7. The claims are here, and the records that support them are named beside each one. All times are US Eastern.

**Contents**

1. How the crew works
2. What it produced that is in this build
3. The dragon, from the order to the screen
4. The first dragon run, which failed, and what it changed
5. What a person still does, and what would end it
6. What went wrong and was sent back
7. What we would build differently
8. What it cost
9. The change that cut the cost
10. Stand-ins and licenses
11. What is not in this build
12. The failure log of the full demo

## 1. How the crew works

There is no program in charge. The crew is a set of Claude agents, each with a role file in [`.claude/agents/`](.claude/agents), and a set of small scripts in [`orchestration/`](orchestration) that start them, limit them and keep the records. The lead, a person, talks to one agent, the Producer. The Producer starts the others.

**The makers.** The Systems Designer writes rules and numbers. The World Designer places things. The Narrative Designer writes the words. The UI/UX Designer lays out screens. The Asset Curator makes models, textures and sounds, and looks after licenses. The Software Engineer plans the code and gives the writing of it to coders, who run on a much cheaper model. The AI Integration Engineer built the daily judgments.

**The reviewers.** The Critic compares new content with the design document. The Style Guide Agent compares its look with the style guide. The QA Tester plays it in Unreal, through a test runner that does the walking and pressing. A reviewer answers with one of two lines: approve, or reject with the reason. A rejection stops at the Producer, who sends it on.

**The watchers.** The Development Systems Analyst reads the work as it happens and sends the Producer its thoughts. The Failure Analyst looks into runs that broke. The Status Checker reports on where things stand.

**The fact-finders.** Three teams of small, cheap agents answer questions so that nobody has to guess: one does research, one reads long documents, and one, the Critical Thinking Pipeline, questions a problem from six sides. Their code is in [`fact_finders/`](fact_finders).

**How a piece moves.** The Producer writes a brief that starts with what the player will see. A script, [`orchestration/invoke_agent.sh`](orchestration/invoke_agent.sh), starts the agent with its role, its tools and its limits. The agent writes its files and ends with a status line. A second script, [`orchestration/lane.py`](orchestration/lane.py), starts the next job in the line as soon as the ones it depends on are finished, so several lines of work run at once. Each finished run adds a row to [`agent_design/tests/run_ledger.csv`](agent_design/tests/run_ledger.csv) with its cost, its turns and its tokens.

**How work gets into Unreal.** There are three roads, and none of them has a person reformatting anything.

| What the agent makes | How it gets in | Scripts |
|---|---|---|
| Rules, words, places: JSON | A coder puts it in the plugin's `Content/Data` folder, and the game reads it when it starts | [`game/Plugins/DelveDeeperContent/`](game/Plugins/DelveDeeperContent) |
| Models, textures, sounds: Python scripts that write `.glb`, `.png` and `.wav` files | An Unreal Python script imports them as assets | `game/Tests/t006_import.py`, `t007_import.py`, `t009_dragon_import.py` |
| Code: C++ | A script compiles it and reports errors back to the engineer | [`orchestration/unreal_build.sh`](orchestration/unreal_build.sh) |

A test then opens the real Unreal editor and plays the piece ([`orchestration/unreal_test.sh`](orchestration/unreal_test.sh), [`orchestration/hands.py`](orchestration/hands.py)). Unreal's packaging tool makes the Windows build.

## 2. What it produced that is in this build

The Development Systems Analyst wrote a list of what the demo needed, by comparing the design document with the game. The Producer kept it: [`demo_done_list.md`](demo_done_list.md). When it was finished, a second review looked at the game without being told what the first one had decided. It found eight real gaps in a list that was already fully ticked, and those, with a few found along the way, became rows 23 to 34. There is no row 21. The table has all 33 rows. Its last column is copied from the record, so it names some folders on our own computer.

| # | Piece | It counts as done when | What the record says |
|---|---|---|---|
| 1 | Holding your place in a fight | movement keys do nothing while a fight is on, and work when it ends | DONE: in the flee test at 4:20 AM the hero did not move during the fight and walked after it |
| 2 | Fleeing | each enemy gets one free attack, the hero gets away where they ran, small XP; no fleeing when unable to act | DONE: 13 of 13 in its own test at 4:20 AM (one crawler) |
| 3 | The gods act on the world | a god's favor or disfavor shifts drops, a stat, a haggle or negotiation chance, and places an enemy | DONE 6:59 AM: each god, angry and pleased, moved drops by 5 points, a check by 1 (haggling 45% to 40% or 50%), a stat by 1 (hitting a crawler 60% to 56% or 64%), and each was gone after the next rest (sw-gods-act-5); a placed enemy is fought and killed (sw-gods-act-3) |
| 4 | Monsters drop loot from their own tables, moved by favor | each kind drops from its own table | DONE 6:59 AM: 2,000 rolls for each of the three kinds, each dropped only from its own list and near its chances; items from a crawler 96 at disfavor, 223 plain, 294 at favor (sw-gods-act-5) |
| 5 | Lines for the three monster types | each kind shows its own words and tastes | DONE, 6:23 AM Eastern: the crawler, the golem and the wraith each answered in their own words, and the golem and the crawler each took a gift they like (qa-run-a2). The lines still say "mon_1" for the creature; sw-talk-names mends that |
| 6 | Negotiation by level, Charisma, Wisdom, Intelligence, gifts and tastes; worse failures cost more; trading for loot | a more charming hero does better over many tries; a trade works | DONE 6:40 AM: over 1,000 tries each, Charisma 16 against 8 won peace 377 times to 175 and loot 440 to 261 (qa-charm-1); a trade and gifts work by the on-screen list (qa-run-a2); a bad try costs standing |
| 7 | Fatigue | it builds up in the dungeon, has one effect, and a good rest clears it | DONE: 6 of 6 in qa-fatigue at 4:27 AM (inn, dungeon rest and revival clear it, an ambush keeps it, Weary slows the swing) |
| 8 | Paid healing | a hurt hero pays and is healed, with no day lost | DONE: in qa-menu-1 at 5:26 AM the hero paid 8 gold through the healer's talk prompt, HP 10 to 13, the day did not move; with 3 gold he was refused plainly |
| 9 | The wait after death depends on the floor, and its length reaches the judges | the morning after shows it | DONE: 16 of 16 in its own test at 4:56 AM (10 days, "away 10 days", absence -3; a night at the inn is one day); the morning page words are qa-morning |
| 10 | Backups made and restored | day, gold and relationships come back | DONE: in qa-menu-1 at 5:26 AM the Save & Load page's own buttons made a backup and restored day, gold and a relationship. Open: a dead hero has no way to the restore button (qa-menu-1.1, with the CTP) |
| 11 | A night cut short picks up where it stopped | finished judgments stay, the rest run | DONE, 6:19 AM Eastern: a night cut after three of seven judgments kept those three over a save and a load and ran the other four once each; a night cut during a Wait after death brought the hero back alive |
| 12 | The shopkeeper notices goods sold low | the deed reaches his judgment | DONE: in qa-town at 4:54 AM a plain sale gave one sold:low and his score rose 45 to 47 at the next rest |
| 13 | Hobb: one rumor a day, at random, sometimes about a god's view of you | asked twice, he repeats it | DONE: in qa-town at 4:54 AM he repeats himself on the same day and says another on the next three, two of them about gods |
| 14 | A god's gift is hinted at and found; quiet morning lines | the morning page and the log show the written words, and no god is named | DONE: in qa-morning at 5:29 AM a quiet night had its own line, a gift was hinted at with no god named, and the creature that carried it dropped it with its own message |
| 15 | "hit" as well as "miss" over a target | both show | DONE 7:12 AM: "hit 4" and "miss" each seen on screen in a fight with a crawler (sw-float-1; sw_float_hit.png, sw_float_miss.png) |
| 16 | Looking: torch holders, the storeroom door, the magic key | the second look test passes | DONE: torch holders and the storeroom door in qa-look-2; the magic key opened its door and was used up, and a dead hero was carried home, in qa-look-3 at 5:13 AM |
| 17 | Written lines for the last four hidden places | no placeholder shows | DONE, 6:10 AM Eastern: two hidden places were found and each said its own line on the screen (qa-hid-1). Taking what lies there with E does not work yet; sw-search-mend |
| 18 | No developer buttons on the player's screens | the packaged game shows none | DONE Dec 27, 10:36 AM: none seen on the packaged creation page, the town screen, or the Character, Pack & Equipment, Spells, Save & Load and Help pages (`C:\src\a8_package\shots\play_1` to `play_8`) |
| 19 | The second class levels up and changes the hero | with a developer's XP button and rests, both classes level on their own XP, and HP, mana, bonuses and proficiencies follow the best class | DONE: 52 of 52 for warrior and thief, and every check for warrior and mage, at 4:53 AM |
| 20 | A packaged PC version | it starts from cold and reaches town | DONE Dec 27, 8:13 AM: the packaged game started from cold with no saves, a human Warrior was made on the creation page, and the game began on the town map with 20 gold, the first weapon and the shield (`C:\src\a8_package\shots\play_1` to `play_4`). It is packaged once more at the end |
| 22 | The Mysterious Figure asks for more than one thing, and rarely rewards it | after the ore lift he asks the hero to slay a monster, then to bring an item; now and then a rare item is given | DONE: 18 of 18 in its own test at 4:26 AM; three small mends queued (sw-errands-5) |
| 23 | Every new hero can cast their first spell | with full mana, the lowest-Wisdom Warrior and Thief each cast it once | DONE Dec 27, 11:32 AM: the QA Tester saw a Human Warrior (Wisdom 6) cast Mend with 4 mana and an Elf Thief (Wisdom 5) open a locked door with 3 |
| 24 | Too little mana says so | press the spell's key with no mana, and a line says why | DONE Dec 27, 11:14 AM: a Mage cast Firebolt until 2 mana was left, and the next press put the line on the screen and in the log (11 of 11) |
| 25 | A found secret door pays XP | find one by searching, and the XP goes up once | DONE Dec 27, 11:33 AM: 0 to 20 XP on the first find, nothing the second time |
| 26 | Chests follow the gods' favour | the same chest gives more at high favour than at neutral | DONE Dec 27, 11:37 AM: a chest opened by a favoured hero used the favour (log), and the Systems Designer approved the rule. How much more chests give over many openings was not measured |
| 27 | The game tells its keys | the Help page and the line on the screen name search, magic, rest and flee | DONE Dec 27, 11:33 AM: both seen in pictures |
| 28 | A secret door can be found by magic | cast Unlock at the wall, and the door shows | DONE Dec 27, 11:39 AM: a Thief cast Unlock three times at the wall of e09 and found the door, with 20 XP. QA found another, e54, from the hotbar, and a magic key found nothing and was not used up (11:53 AM) |
| 29 | The map marks found traps and loot on the ground | notice a plate, drop an item, open the map: both are marked | DONE Dec 27, 11:38 AM: the trap and the dropped torch are both marked on both maps, and the trap's mark goes when the trap has gone off (pictures). QA took the torch back and its mark went too (11:46 AM) |
| 30 | Afflictions | something stops the hero, X is refused, and the healer cures for gold; a reload keeps it | **DONE, 1:29 PM.** A real pit fall stuns, darts poison, a stunned hero cannot move or flee, the healer cures for 8 gold, a night takes a day off, a save keeps it (62 rows, no FAIL; pictures seen) |
| 31 | Talking pays more XP than fighting | the numbers say so for each group | DONE Dec 27, 11:32 AM: the first stage with the crawlers paid 120 XP, the same stage again paid 0 (QA). Golems are the exception, on purpose |
| 32 | Going down the descent ends the demo in the package | the win page shows | **DONE, 1:40 PM.** In the packaged game, Ada's save at the descent was loaded and E brought up the win page (win_3_loaded, win_4_win_page) |
| 33 | No developer words in the message log | enter the dungeon: no line about a plugin, no "Demo:" label | **DONE, 1:42 PM.** In the package the dungeon opens with no such line, and the win line, which the code tags "Demo", shows without the label. "Info" is hidden by the same line of code; no line with that tag has been pictured since |
| 34 | The dungeon is in the packaged game, and a dungeon save loads there | in the package: load a game saved in the dungeon, and the hero stands where they were saved; walk in through the mine mouth | **DONE, 1:40 PM.** Rowan walked in through the mine mouth and stood in the dungeon; Ada's dungeon save loaded where she was saved (mine_2_inside, win_3_loaded) |


**On top of that list:**

- **The base the demo stands on** (tasks T003 to T007): the town and its people, the dungeon floor with its doors and torches, creating a character, combat, the pack and gear, spells, the shop, the inn, the healer, three kinds of monsters, the bandits and their boss, levels, death and rescue, the message log and autosave.
- **E works from the edge of a thing** (T011), so that something as big as a dragon can be talked to. Records: [`work/T011/`](work/T011).
- **The dragon** (T009). Section 3 follows him from start to finish.

**Four files anyone can check.** The game reads these from its `Data` folder. They are byte-for-byte the files the designer agents wrote.

| File | What the player sees | SHA-256 |
|---|---|---|
| `monster_lines.json` | What monsters say when you bargain with them | `84479abe6545ee33817f207c47b49613595315e28a297671469fe18904efdcd5` |
| `hobb_god_lines.json` | What Hobb the beggar has heard about the gods and you | `15bb44ea9884bb5b6071375f34b08c6016c009cabd8df19182b98bd3f6cd0594` |
| `gods_act.json` | How a pleased or angry god changes your luck | `a2bdcabd78b6bcde0fa1b2d16ee5047a6f0435f90e300cf4f736e468e3e4defc` |
| `bandit_trade_lines.json` | What the bandits say when you trade | `50c823023a1bfa0f4ed6ae7d5f0780ff8b7eecb4fb4352485f36409525c132a1` |

Compare the copy in `work/T008/design/` with the one in the game's ZIP, under `DelveDeeperTest\Plugins\DelveDeeperContent\Content\Data\`.

## 3. The dragon, from the order to the screen

**The order.** These are the lead's words, as they appear at the top of the Asset Curator's brief, [`T009-curator-dragon.md`](work/T009/briefs/T009-curator-dragon.md):

> * Tell the team to make a new dragon like the one in the 3d modeling plan, and to put it next to the dungeon entrance, out of the way of the arch
> * give it dialog that tells knock knock jokes, where E progresses the dialog between the two. it starts with "knock knock" from the dragon, "who's there?" from the player, "[setup" from the dragon, "[setup], who" from the player, "[punchline!]", from the dragon, who waits 2 seconds then breathes 35% opacity fire into the air.
> * the team uses the 3d modeling pipeline information to make this happen, it does not work from memory or guesses unless the guide does not have answers. the 3d modeling guide is key. this includes rigging and animation. if answers are absolutely not there, the fact-finders, especially research team, are the way forward. the guide probably has everything.

**The run.** The lead gave the word at 1:15 AM on December 29, 2026. The first agents started at 1:16 and the last reviewer approved at 2:05, which is 49 minutes. The lead did not step in between. These are all 23 runs, from the ledger.

| Started | Run | Role | Turns | Cost |
|---|---|---|---:|---:|
| 1:16 AM | `T009-narr-dragon` | Narrative Designer | 6 | $0.30 |
| 1:16 AM | `T009-world-dragon` | World Designer | 7 | $0.41 |
| 1:16 AM | `T009-sw-dragon-code` | Software Engineer | 42 | $1.79 |
| 1:16 AM | `T009-curator-dragon` | Asset Curator | 77 | $3.86 |
| 1:16 AM | `T009-analyst-systems-01` | Development Systems Analyst | 162 | $3.59 |
| 1:17 AM | `T009-critic-dragon` | Critic | 24 | $0.62 |
| 1:18 AM | `T009-coder-dragon1-2` | Coder | 11 | $0.02 |
| 1:18 AM | `T009-coder-dragon1-1` | Coder | 18 | $0.03 |
| 1:22 AM | `T009-coder-dragon2-1` | Coder | 9 | $0.01 |
| 1:36 AM | `T009-curator-dragon-fire` | Asset Curator | 16 | $0.57 |
| 1:38 AM | `T009-inquiry-systems-read-curator-dragon-1` | Development Systems Analyst | 5 | $0.27 |
| 1:40 AM | `T009-sw-dragon-in` | Software Engineer | 50 | $1.57 |
| 1:41 AM | `T009-coder-dragon-in1-1` | Coder | 5 | $0.01 |
| 1:41 AM | `T009-coder-dragon-in1-2` | Coder | 15 | $0.01 |
| 1:42 AM | `T009-coder-dragon-in2-1` | Coder | 14 | $0.01 |
| 1:50 AM | `T009-qa-dragon` | QA Tester | 10 | $0.71 |
| 1:50 AM | `T009-qa-run-dragon-look-1` | QA's test runner | 32 | $0.03 |
| 1:54 AM | `T009-qa-run-dragon-fire-1` | QA's test runner | 19 | $0.02 |
| 1:57 AM | `T009-inquiry-systems-sendback-qa-dragon` | Development Systems Analyst | 11 | $0.38 |
| 1:58 AM | `T009-qa-dragon-2` | QA Tester | 8 | $0.50 |
| 1:59 AM | `T009-qa-run-dragon-fire-look-1` | QA's test runner | 23 | $0.01 |
| 2:02 AM | `T009-inquiry-systems-read-qa-dragon-no` | Development Systems Analyst | 4 | $0.30 |
| 2:02 AM | `T009-style-dragon` | Style Guide Agent | 60 | $1.61 |


**What happened, in order.**

- **1:16 AM. Four agents start together.** The Asset Curator begins the model, the Narrative Designer the jokes, the World Designer the place, and the Software Engineer the code. They can work side by side because the Producer had fixed the names they would share: the model is `dragon`, its movements are `Idle` and `FireBreath`, and the speaker in the dialogue is `dragon`.
- **1:16 to 1:18 AM. Jokes, place and first review.** The jokes were written in under a minute. The Critic checked them, and the place, against the lead's order and the town's layout, and approved.
- **1:24 AM. The code is built.** Three coders wrote it in pieces, and the Software Engineer checked how the pieces fit. A dragon, a joke and a fire became [`DDDragonJoker.cpp`](game/Source/DelveDeeperTest/DDDragonJoker.cpp).
- **1:36 AM. The model is finished, with small fire.** The Producer's brief gave a size and did not say the fire was not part of it, so the Asset Curator shrank the flame to fit. The mistake was the Producer's. A four-minute job made the fire big again.
- **1:38 AM. The research team catches a fault before it happens.** The import script looked for parts named "fire". The Asset Curator had named them "flame". The fire would have come in solid. It was one word to fix ([the report](work/T009/fact_finding/curator-dragon.1-research.md)).
- **1:42 AM. A coder says no.** It was told to work in a folder it thought might be an older copy, so it stopped and said so. It cost less than a cent. The Software Engineer confirmed the folder and the work went on.
- **1:44 to 1:50 AM. Into Unreal.** The import succeeded. The Software Engineer walked the hero up to the dragon and pressed E five times, and all five lines came in the right order.
- **1:56 AM. QA rejects.** The dragon was right and the jokes were right, but the QA Tester saw no fire.
- **1:56 to 2:02 AM. The answer was already on film.** The Producer looked through the QA Tester's own film and found the fire in it. By rule, the Producer doesn't overrule a reviewer, so the picture went back to the QA Tester. He looked, wrote "The fire is there. I missed it in version 1," and approved ([the review](work/T009/reviews/qa-dragon.md)). The Critical Thinking Pipeline had been sent about the same rejection and came to the same answer.
- **2:05 AM. The Style Guide Agent approves,** with a score of 87.5. It asks for a more worn, less toy-like dragon in the final game ([the review](work/T009/reviews/style-dragon.md)).
- **About 2:19 AM. The lead visits.** "Beautiful. A job well done. Strong work, crew. Our dragon tells knock knock jokes."

**From file to screen.**

| What you see in the game | The file that made it | Who wrote it |
|---|---|---|
| The dragon, his breathing, his fire | [`dragon.py`](work/T009/assets/dragon/dragon.py), which writes [`dragon.glb`](work/T009/assets/dragon/dragon.glb) (SHA-256 `4de2e1a926faadcc47d0450f7380ec131c179d8552272cbdf0483ef80a68ad15`) | Asset Curator |
| His ten jokes | [`dragon_jokes.json`](work/T009/design/dragon_jokes.json), copied into `npc_dialogue.json` | Narrative Designer |
| Where he stands | [`dragon_place.json`](work/T009/design/dragon_place.json), copied into `town_layout.json` | World Designer |
| A line for each press of E, then the fire | [`DDDragonJoker.cpp`](game/Source/DelveDeeperTest/DDDragonJoker.cpp) | Coders, under the Software Engineer |
| Arriving in Unreal with a skeleton, two movements and see-through fire | [`t009_dragon_import.py`](game/Tests/t009_dragon_import.py) | Coders, under the Software Engineer |

**All ten jokes.** Each one opens with "Knock knock!" and "Who's there?"

| Setup | Punchline |
|---|---|
| Scales | Scales who? No, scales WHAT. I'm a dragon, I have scales! Look at them! |
| Ember | Ember-ber when you could just walk past a dragon? Neither do I! |
| Lettuce | Lettuce in the dungeon, it's cold out here! Well, not for me. |
| Hoard | Hoard you knocking, so I thought I'd say hello! |
| Wyrm | Wyrm-ly welcome to the mine, adventurer! Mind the arch. |
| Smoke | Smoke-ing is bad for you. Fire-breathing, though? Very healthy! |
| Claws | Claws the door, you're letting the heat out! |
| Cave | Cave me a minute, I'm still warming up! |
| Gold | Gold on, I'll check my pile. Nope, you can't have any! |
| Interrupting dragon | ROOOAAAR! Sorry. Can't help it. |


**Was he really made in this run?** The modeling guide contains an example dragon from earlier in the month, and Monday's failed run made another. So the Producer closed both to the crew and checked afterwards, in two ways. A search of all 23 agent records, 619 uses of a tool, found no agent that opened either one. One page of the guide mentions the example's file names in passing, and the Asset Curator did read that page. Then the new script was compared with the example, line by line. Of its 189 lines, 16 (8.5%) are the same. The guide's blank template, which every model starts from, shares 15 (7.9%), so almost all of the overlap is the template.

**What is rough about him.** From the spot where E works, his head and his fire are above the view, so you have to step back to see them. Two agents suggested that he turn to face the player. Nobody has built that. He is listed as a stand-in.

**What the video shows.** The recording runs from 1:15 to 2:21 AM without a break. The crew's chat is on the left. In the short version the waits are sped up, and each one says by how much. It has two additions, both labeled: a nine-second picture of the dragon's movements from the run's own folder, and, at the end, the packaged game being played by a script after the run. The rest of the game footage is from the Unreal editor.

## 4. The first dragon run, which failed, and what it changed

The dragon in this build is the crew's second. The first run was on Monday morning, December 28. It cost $8.29 for 11 finished runs, and none of it is in this build.

**It started well.** From the order going out to a dragon telling a joke in the game took 22 minutes. The fire was seen in the game soon after.

**Then it could not finish.** The lead had asked for fire at "35% opacity", meaning a look: fire you can see through. That number went from agent to agent and grew stricter at each step. The brief told the makers to set 35%, which was right, since a maker needs a number. The engineer's report listed it as "not run". The Producer passed that on to QA as something to look at. The QA Tester wrote "not verified" and rejected the dragon. The engineer then built a test that measured the opacity to within 0.005.

That test looked for the setting under the wrong name, read zero, and called working fire broken. The repair that followed replaced the visible fire with fire nobody could see, and the test passed. The fire had been right from the start.

The lead stopped it. In the lead's words, "0.005% tolerance on 'make the fire kinda seethroughish' is a enormous waste." The lead called the whole test a wash.

Fable, a separate agent, was asked to read the morning's records and say what had happened. Its account, written for the lead, is the source for this section, along with the morning's records in `work/T008/`. Its main finding was that the crew had many ways to add a check, and no way to remove one.

**What changed before the second run.**

- QA now asks one question: is this what we wanted? The answer comes from looking, not measuring.
- A number in the lead's words is a setting for the maker. Whether it was set is answered from the settings.
- One run, one test. Nobody tests again what passed and hasn't changed.
- A review is approve or reject. "Approve, but" is gone.
- After a rejection, the Development Systems Analyst answers three questions before anything is repaired: would a player see it, what will it cost, and should we solve it, work around it or move on?
- "Do we even need this?" must have an owner and an answer before a piece is closed.
- The QA Tester and the Software Engineer moved to a stronger model. They think, and helpers on a cheap model do the typing and the button pressing.
- The QA Tester's runner can now play the game a step at a time and look around, where before it could only judge still pictures.

**Did it help?** The second run had the same kind of moment: a rejection over the fire. It took six minutes to settle, where the first took the rest of the morning.

| | First run, December 28 | Second run, December 29 |
|---|---|---|
| Joke working in the game | 22 minutes | 34 minutes |
| Approved by every reviewer | never | 49 minutes |
| Finished runs | 11 | 23 |
| Cost at list price | $8.29 | $16.62 |

The second run cost more. It had more reviews and a stronger model in two roles, and it produced something that could be handed in.

## 5. What a person still does, and what would end it

| What a person does | How often in the recorded run | What would remove it |
|---|---|---|
| Decides what to make, and gives the word to start | Once | Nothing should. The design document asks for a human to direct the work and approve changes |
| Plays the result and says whether it is right | Once, at the end | The same. An agent can say that it works. Whether it is what the lead wanted is the lead's to say |
| Asks for the Windows build | Once, after the run | Let the last approval start the packaging script |
| Took one section out of a settings file | Once, by an agent at the lead's request to prepare the hand-in. It is an Android setting with a security token that shouldn't be shared | Unreal writes the setting back each time it packages the game, so the packaging script has to strip it from anything that is shared, and check for secrets |
| Uploads the build and the video | Once | A script with access to the host |

**What the Producer does belongs in this list too,** though the Producer is an agent. In this run it wrote the briefs, sent the rejection on, chose when to send the research team, and gave a wrong size that had to be put right. If the Producer's chat closed, the crew would stop at the next decision. Full automation would need those decisions to be made by an agent that isn't part of a conversation.

**In the weeks before,** the lead gave the scope of the town in detail, set the rules the crew works by, supplied an earlier project of their own as the reference for how the first rooms should be built, and corrected things after playing, such as a stray door and a dim character page. For the full demo, the order was one sentence long, and the crew chose what to build and in what order. The Producer also wrote some of the game's code itself where a piece was stuck, `DDTalk.cpp` among it, and moved the game by hand between its working folder and its packaging folder.

**How we count it against the rubric.** No output is reformatted by hand. More than one manual step of other kinds remains, and they are all in the table.

## 6. What went wrong and was sent back

The full demo's failure log, [`work/T008/failures.md`](work/T008/failures.md), has 32 entries. The Producer stopped 20 jobs by hand, eight of them at once when the week's tokens ran low. 7 ran out of time. 5 were refused because the name of the agent was typed wrong. Four stories from the records say more than the count does.

**The ceilings, December 21.** Sixteen ceilings had been built and counted. A style check then wanted a picture of their underside. Two more picture runs, an investigation and a diagnostic run later, there was still no picture, and no game file had changed. The lead called it nearly completely wasted time. It is why the crew's first rule is to get work done, and why a picture is no longer something a piece has to wait for.

**The hands, December 23 and 24.** The crew made the player's hands seven times in one night. In the last version, the hand held the knife by the blade. Each job had done what it was told, a failing check had been waved through, and nobody had asked whether hands could work the way they were being made. When someone did ask, the Critical Thinking Pipeline took 16 minutes and 17 cents to find the cause. The next approach worked on its second try. The crew's own account is [`cautionary_tale.md`](cautionary_tale.md), and every agent is pointed to it.

**The missing dungeon, December 27.** The packaged game turned out not to contain the dungeon. Every test had passed, because every test ran in the editor, and the editor could see a map that was never put in the package. It was fixed the same day. The Development Systems Analyst's question about it is still a good one: is what we test what we ship? ([`systems_09.md`](work/T008/analysis/systems_09.md))

**The list that was fully ticked, December 27.** All 21 items were done, and a second review, kept unaware of the first, found eight rules from the design document that had no effect a player could see. About as many of its other claims were wrong, and the Producer weeded those out by searching the source code. A tick had meant that the code did something. It hadn't meant that a player could reach it.

## 7. What we would build differently

**The choice.** Each test script finds its own target, does its own steps and judges its own result. When the script goes wrong, for example by looking the wrong way, the result reads the same as if the game were broken. Someone then has to work out which it was, and that someone runs on the most expensive model.

**What it has cost.**

- T011, the change to how E reaches things, was right from the first build. Its test took five runs, because the script looked for one character's figure the wrong way ([status report](work/T011/packets/status_report.md)).
- One piece of the full demo took nine runs of the editor for a brief that asked for one, and eight of those were faults in the test script (`work/T008/analysis/systems_11.md`).
- In the recorded run, the test runner stood too close to the dragon and was looking at his flank when he breathed fire. The result came back as "no fire".
- On December 27, a test printed PASS on a run that had crashed.

**The replacement.** One shared step, used by every test before any result counts. It asks the game three things: where is the hero, what is the hero looking at, and is that the thing this test is about? The game already knows, because it uses the same information to show the "E Talk to" prompt. If the answer is wrong, the test stops and reports `SETUP FAULT`, with what the hero was looking at. That goes back to the helper that wrote the script. It never reaches a reviewer, and it never counts as a rejection. `PASS` and `FAIL` are then only ever about the game, and a run that crashes can print neither.

**What we already changed.** The version of this audit planned on December 28 had a different answer: split the QA Tester in two, with a short thinking part on an expensive model and the long button-pressing part on a cheap one. That has since been built, and the recorded run used it. The QA Tester's two looks at the dragon, with all three of his runner's sessions in the game, cost $1.27 together. In the full demo, his median run cost $3.71.

## 8. What it cost

**How it is counted.** Each finished run reports its tokens, and the launcher writes the cost to the ledger at Anthropic's list price. As a check, a separate script, [`cost_report.py`](cost_report.py), added up the dragon run again from the agents' own streams. It came to $16.62, the same as the ledger. Much of this work ran inside a monthly subscription, so these figures are the list price of the tokens, and not money that was billed.

**The recorded run: $16.62.**

| Role | Runs | Cost |
|---|---:|---:|
| Development Systems Analyst | 4 | $4.54 |
| Asset Curator | 2 | $4.44 |
| Software Engineer | 2 | $3.35 |
| Style Guide Agent | 1 | $1.61 |
| QA Tester | 2 | $1.21 |
| Critic | 1 | $0.62 |
| World Designer | 1 | $0.41 |
| Narrative Designer | 1 | $0.30 |
| Coder | 6 | $0.09 |
| QA's test runner | 3 | $0.06 |
| **Total** | **23** | **$16.62** |


The dearest single run was the Asset Curator's, which modeled, rigged and animated the dragon in 77 turns for $3.86. The dearest role was the Development Systems Analyst, which watched the whole run and answered the questions about the rejection. Put another way, making the dragon cost $8.59, and checking and analyzing him cost $8.03.

**Everything in this build: $337.79, over 1,125 finished runs.**

| Task | What it made | Runs | Cost |
|---|---|---:|---:|
| T003 | First dungeon rooms, walls, the ceiling chase | 139 | $10.96 |
| T004 | Stone, torches, light | 239 | $12.66 |
| T005 | Torch and stone rework | 9 | $0.33 |
| T006 | The town, its people, the mine entrance | 129 | $18.44 |
| T007 | Combat, shop, levels, death and rescue, hands | 170 | $19.55 |
| T008 | The full demo, up to 1:45 PM on December 27 | 402 | $255.25 |
| T011 | E reaches from the edge of a thing, however large | 14 | $3.99 |
| T009 | The dragon, the recorded run | 23 | $16.62 |
| | **Everything in this build** | **1125** | **$337.79** |


By role:

| Role | Runs | Cost |
|---|---:|---:|
| QA Tester | 67 | $122.80 |
| Development Systems Analyst | 258 | $80.65 |
| Software Engineer | 360 | $63.39 |
| Asset Curator | 158 | $19.37 |
| Systems Designer | 37 | $17.82 |
| Narrative Designer | 29 | $7.22 |
| Style Guide Agent | 44 | $6.68 |
| Failure Analyst | 34 | $6.45 |
| Critic | 44 | $4.20 |
| Producer (as a crew run) | 9 | $4.15 |
| UI/UX Designer | 15 | $1.54 |
| World Designer | 15 | $1.40 |
| Inquiry helper | 24 | $1.40 |
| Coder | 12 | $0.20 |
| AI Integration Engineer | 6 | $0.18 |
| QA's test runner | 8 | $0.14 |
| QA's test writer | 4 | $0.11 |
| Asset scout | 1 | $0.06 |
| **Total** | **1125** | **$337.79** |


**The dearest step is testing.** The QA Tester is the largest line. Testing, reviewing and analysis together come to $221.04, or 65% of the total. Most of that comes from one decision. On the evening of December 26, the testing, reviewing, design and analysis roles moved from Haiku 5.5 to Opus 5.5, which costs forty times as much for each token of input. Before the change, the first 144 runs of the full demo cost $18.03. After it, the next 258 cost $237.21.

**What is left out.** Runs that were stopped or timed out have no row in the ledger. For the full demo, our recount found 44 of them, about $20, counting the whole task and not only the part in this build. Seven rows have no cost. The Producer's own chat is not counted, and it did real work. The Status Checker is not counted; its rows come to about $18 across every task. The fact-finders are not counted; at least $8.67 is on record for them during the full demo. Two practice builds, a glowing orb made twice to test the crew before the dragon, cost about $13 and are not in this build. The first dragon run, at $8.29, isn't either.

**Can a solo developer afford this?** Yes, if they ration the checking. The cost of making something is small: the dragon's model, movements, words, place and code came to $8.59. The cost of having the most expensive model watch, question and approve everything is what grows. A solo developer could run this pipeline by keeping the strong model for judgment and the cheap one for labor, looking once at each finished thing, and keeping the analysts for when something fails. A month of work at the pace of the full demo, with every checking role on the dearest model, would be hard for one person to pay at list price.

## 9. The change that cut the cost

**Before.** Runs kept their whole history, so every request carried everything the agent had read and done so far. Haiku 5.5 charges five times as much for a request of more than 100,000 tokens. On December 17 and 18, 41 Haiku runs made 545 requests. Of those, 214 were over the line, and the largest was 299,612 tokens. The runs cost $8.05. At the lower rate, the same tokens would have cost $2.45 at most, so at least $5.60, or 70% of the bill, was the higher rate.

**After.** The launcher sets each run to compact its history at 8% of the model's window, about 80,000 tokens. The agent gets a summary and carries on. From December 20 to 28 there were 43,652 Haiku requests, and one was over the line. Those 1,899 runs were billed $118.62, all at the lower rate but for that one request.

| | Before | After |
|---|---:|---:|
| Requests over 100,000 tokens | 214 of 545 (39%) | 1 of 43,652 |
| Largest prompt | 299,612 | about 80,000 as a rule |
| Share of the bill paid at the higher rate | at least 70% | almost none |

**What this comparison can't show.** The work in the two periods was different, so this compares the rate that was paid and not the cost of the same job. The change was also made in the version of the crew before this one, just before the tasks that built this game.

**One we tried that did not help.** We also moved from five-minute to one-hour caching. It rewrote about a fifth less, but writing to a one-hour cache costs more. Each request came out about 13% dearer at list price. The work was different on those days too, so that is a sign and not proof.

## 10. Stand-ins and licenses

**74 models and textures in this build are stand-ins.** Nearly all were made by the project's own scripts. They do their job in the game, and they are meant to be replaced or approved one at a time. The full reasons are in [`work/placeholders.csv`](work/placeholders.csv).

| Stand-in | Kind | Made in |
|---|---|---|
| `T004-place-drum` | stand-in | T004 |
| `T004-torch-wall-r4` | made by the project | T004 |
| `T004-torch-wall-r5` | made by the project | T004 |
| `T004-flame-r7` | free third-party asset | T004 |
| `T004-torch-fresh` | made by the project | T004 |
| `T004-torch-simple` | made by the project | T004 |
| `T004-torch-simple-r2` | made by the project | T004 |
| `T005-torch-simple-r3` | made by the project | T005 |
| `T006-door_plain` | made by the project | T006 |
| `T006-descent_stairs` | made by the project | T006 |
| `T006-seer` | made by the project | T006 |
| `T006-door_locked` | made by the project | T006 |
| `T006-door_stuck` | made by the project | T006 |
| `T006-ore_lift` | made by the project | T006 |
| `T006-furnace` | made by the project | T006 |
| `T006-carving` | made by the project | T006 |
| `T006-control_lever` | made by the project | T006 |
| `T006-purse` | made by the project | T006 |
| `T006-storeroom_seal` | made by the project | T006 |
| `T006-door_secret` | made by the project | T006 |
| `T006-door_town` | made by the project | T006 |
| `T006-door_frame` | made by the project | T006 |
| `T006-bandit` | made by the project | T006 |
| `T006-bandit_boss` | made by the project | T006 |
| `T006-mysterious-figure` | made by the project | T006 |
| `mon_1` | made by the project | T006 |
| `mon_2` | made by the project | T006 |
| `mon_3` | made by the project | T006 |
| `T006-shopkeeper` | made by the project | T006 |
| `T006-healer` | made by the project | T006 |
| `T006-innkeeper` | made by the project | T006 |
| `hobb` | made by the project | T006 |
| `T006-terrain` | made by the project | T006 |
| `T006-bld_shop` | made by the project | T006 |
| `T006-bld_inn` | made by the project | T006 |
| `T006-bld_healer` | made by the project | T006 |
| `T006-bld_seer` | made by the project | T006 |
| `T006-bld_hall` | made by the project | T006 |
| `T006-house_a` | made by the project | T006 |
| `T006-house_b` | made by the project | T006 |
| `T006-house_c` | made by the project | T006 |
| `T006-ore_shed` | made by the project | T006 |
| `T006-town_gate` | made by the project | T006 |
| `T006-mine_entrance` | made by the project | T006 |
| `T006-pine_a` | made by the project | T006 |
| `T006-pine_b` | made by the project | T006 |
| `T006-rock_a` | made by the project | T006 |
| `T006-rock_b` | made by the project | T006 |
| `T006-well` | made by the project | T006 |
| `T006-sewer_drain` | made by the project | T006 |
| `T006-cart` | made by the project | T006 |
| `T006-barrel` | made by the project | T006 |
| `T006-crate` | made by the project | T006 |
| `T006-fence` | made by the project | T006 |
| `T006-signpost` | made by the project | T006 |
| `T006-lamp_post` | made by the project | T006 |
| `T006-market_stall` | made by the project | T006 |
| `T006-mine_cart` | made by the project | T006 |
| `T006-ore_pile` | made by the project | T006 |
| `T006-rubble` | made by the project | T006 |
| `T006-support_beam` | made by the project | T006 |
| `T006-bunk` | made by the project | T006 |
| `T006-table` | made by the project | T006 |
| `T006-bench` | made by the project | T006 |
| `T006-shelf` | made by the project | T006 |
| `T006-desk` | made by the project | T006 |
| `mine_entrance_r3` | made by the project | T006 |
| `mine_entrance_r2_old` | made by the project | T006 |
| `rock_town_texture` | free third-party asset | T006 |
| `mysterious_figure_arms` | made by the project | T006 |
| `mysterious_figure_clean_lining` | made by the project | T006 |
| `T006-torch_hand` | made by the project | T006 |
| `T006-torch_barrel` | made by the project | T006 |
| `T009-dragon` | made by the project | T009 |


**Licenses.** The people of the town are built from the free MakeHuman base and clothing packs, which are CC0 or CC BY. The stone, metal, wood and cloth textures come from ambientCG and Poly Haven, both CC0. The game's ZIP has a credits file that names each CC BY piece and its author. The records are [`work/T006/packets/credits.md`](work/T006/packets/credits.md) and the `license.csv` files beside the assets.

**One question is open.** Six pieces used on the bandits, by one author, are listed as CC0 on their download page, while a line inside the files themselves says AGPL3. The game is shared by a private link and isn't sold. The pieces are named in the credits and will be replaced before any release.

## 11. What is not in this build

- **A live AI model for the seven judges.** The design calls for seven calls a day to a language model, with cheaper models to fall back on. The judging works in this build, with a simple stand-in making the judgments.
- **Work finished after 1:45 PM on December 27** and kept for the final: a settings page, a frame limit, secret doors that blend into the wall, softer torch sounds, and walking and jogging.
- **A full playthrough by a person.** The packaged game was played by a script from the first page to the dragon's fire. Each part has been played, and the ending has been reached from a saved game. Nobody has gone from a new hero to the win in one sitting.
- **A dragon you can talk to by looking him in the eye.** E works when you look at his feet, because the game measures from the ground under him. The directions say so.
- **A test on a computer that has never had Unreal on it.** The Visual C++ files the game needs are packed beside it, and we have no computer without them to prove it on.

## 12. The failure log of the full demo

Every entry in [`work/T008/failures.md`](work/T008/failures.md), in order. The launcher writes this log itself, and the agents can't edit it. Some entries are from after the cut-off for this build. An empty box in the third column means the entry names no run.

| # | When | Run | What happened, as recorded |
|---:|---|---|---|
| 1 | Dec 25, 6:29 AM | `T008-collision-map` | agent not active: development-systems-analyst |
| 2 | Dec 25, 1:45 PM | `T008-sw-haggle-2` | stopped by hand: Its test passed at 1:19 PM. It was reading an old results file from 9:06 AM by mistake. The Producer closed the job from the results. |
| 3 | Dec 25, 3:50 PM | `T008-sw-map-play` | the run was stopped after its time limit of 4500s (exit code 124) |
| 4 | Dec 25, 3:58 PM | `T008-inquiry-systems-sendback-7` | agent not active: development-systems-analyst |
| 5 | Dec 25, 6:58 PM | `T008-sw-seer-north` | stopped by hand: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern |
| 6 | Dec 25, 6:58 PM | `T008-sw-outline-4` | stopped by hand: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern |
| 7 | Dec 25, 6:58 PM | `T008-sw-hand-5` | stopped by hand: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern |
| 8 | Dec 25, 6:58 PM | `T008-sw-after-death` | stopped by hand: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern |
| 9 | Dec 25, 6:58 PM | `T008-sw-races-3` | stopped by hand: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern |
| 10 | Dec 25, 6:58 PM | `T008-sw-talk-hooks` | stopped by hand: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern |
| 11 | Dec 25, 6:58 PM | `T008-sw-trap-looks` | stopped by hand: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern |
| 12 | Dec 25, 6:58 PM | `T008-sw-toll` | stopped by hand: the Producer: the week's tokens are at 98 percent; to be picked up on Wednesday, December 30, 6 PM Eastern |
| 13 | Dec 26, 11:46 PM | `T008-sw-outline-6` | stopped by hand: polish; the lead: GDD elements first |
| 14 | Dec 26, 11:46 PM |  | stopped by hand: a check; the lead: GDD elements first |
| 15 | Dec 27, 12:38 AM | `T008-sw-body-spot` | stopped by hand: not needed: the body is already where the hero fell (analyst) |
| 16 | Dec 27, 1:51 AM | `T008-inquiry-systems-deaths` | agent not active: development-systems-analyst |
| 17 | Dec 27, 2:39 AM | `T008-analyst-systems-06` | the run was stopped after its time limit of 14400s (exit code 124) |
| 18 | Dec 27, 3:13 AM | `T008-sw-look-2` | the run was stopped after its time limit of 3600s (exit code 124) |
| 19 | Dec 27, 3:53 AM | `T008-sw-fight-talk` | the run was stopped after its time limit of 3600s (exit code 124) |
| 20 | Dec 27, 4:16 AM | `T008-qa-look-2` | the run was stopped after its time limit of 2400s (exit code 124) |
| 21 | Dec 27, 4:26 AM | `T008-qa-run-a` | stopped by hand: the trade choice it would test is not in the talk box yet; it runs as qa-run-a2 after the talk box |
| 22 | Dec 27, 4:29 AM | `T008-inquiry-wait-ctp` | agent not active: development-systems-analyst |
| 23 | Dec 27, 6:44 AM | `T008-analyst-systems-07` | the run was stopped after its time limit of 14400s (exit code 124) |
| 24 | Dec 27, 6:52 AM | `T008-sw-preview-3` | stopped by hand: One minute in, only reading. The Producer has a new measure that changes the brief; sw-preview-4 takes its place. |
| 25 | Dec 27, 7:17 AM | `T008-sw-preview-4` | stopped by hand: The Producer found the cause (a magenta default tint in our own widget). The fallbacks this job would build next would be magenta too. sw-preview-5 mends it. |
| 26 | Dec 27, 7:30 AM | `T008-sw-preview-6` | stopped by hand: The Producer: a third fault was found (the colour sum) that has to be mended before the lights. No file was changed yet. sw-preview-7 holds all three. |
| 27 | Dec 27, 10:37 AM | `T008-inquiry-systems-homestretch2-1` | agent not active: development-systems-analyst |
| 28 | Dec 27, 10:53 AM | `T008-analyst-systems-08` | the run was stopped after its time limit of 14400s (exit code 124) |
| 29 | Dec 27, 11:05 PM | `T008-qa-holder-aim` | stopped by hand: The Producer: the holder's aim point is being moved first, so this test would be of the old one. It is tested once, after the change. |
| 30 | Dec 28, 1:28 AM | `T008-qa-door-sleep-3` | stopped by hand: The lead's torch sound test goes first. The Producer starts this check again afterwards. |
| 31 | 2026-12-28 07:46:09 AM Eastern | `T008-sw-dragon-show` | stopped by hand: The lead: 0.005% tolerance on make the fire kinda seethroughish is an enormous waste. [Added by the Producer, not the lead's words: the fire stays as it is.] |
| 32 | 2026-12-28 08:28:36 AM Eastern | `T008-analyst-systems-14` | stopped by hand: The Producer: the watch is over for now. |

