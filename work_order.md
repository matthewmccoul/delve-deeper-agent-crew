# Work order: Delve Deeper, the full demo

## Now, December 28, 2026 (this is newer than everything below)

| Piece | What it is | The lead asked for it in | Where it stands |
|---|---|---|---|
| orb (T010) | A floating cyan orb in town that says "I am The Orb.", made in a practice copy of the 1:43 PM build | "Entry: the plan for The Works, and the go-ahead" and "Entry: record The Orb too" | Seen working, 12:09 PM: `work/unreal_logs/shots/test_walk_up_test_20261228T170412Z/walk_up.gif`. Approved by the Style Guide Agent and the QA Tester |
| reach (T011) | Press E when you are close to the thing itself, by the box around it, and not to its middle. Built in the hand-in copy, where the dragon will be made | "Entry: use the box, not the middle" | Seen working, 2:29 PM: Hobb made four times his size answered E from 225 cm off his side, 690 cm from his middle (`work/unreal_logs/shots/test_reach_tour_test_20261228T192709Z/`). Approved by the QA Tester. To look at when the dragon is in: the orange outline went round giant Hobb's crate and not round him |
| orb again (T012) | The Orb, made new by the crew with the naps gone, in a copy of the hand-in game | "Entry: the orb again" | Seen working, 3:21 PM: walk up, press E, and the log reads "The Orb: I am The Orb." (`work/unreal_logs/shots/test_walk_up_test_20261228T201945Z/side_by_side.png`). Approved by the Style Guide Agent (second look) and the QA Tester. 20 minutes 51 seconds from start to approval, with one send-back for its looks. To look at: up close it is a soft blur more than a ball, and the orange outline sits too high |
| dragon (T009) | A new knock-knock dragon beside the dungeon entrance, made in the hand-in copy | "Entry: the knock knock dragon run" | Seen working, 2:05 AM, December 29: he stands beside the mine arch, tells his jokes on E and breathes see-through fire (`work/unreal_logs/hands/20261229T065410Z/film_006_09.jpg`). Approved by the Critic, the QA Tester (on his second look; on the first he missed the fire in his own film) and the Style Guide Agent. To know: from where E works his head is above the view, so step back or look up for the fire |

**Since December 27, 2:40 AM Eastern, the list that counts is `demo_done_list.md`.** It came from Demo_Homestretch_review #1, which the lead asked for ("queue the features; Demo_Homestretch_review #1" in `producer_talk.md`). The rows below are the older record.

## Where we stopped, December 25, 2026, 7:09 PM Eastern (this is newer than the rows below)

The week's tokens reached 98%, so the Producer stopped the crew. They start over on **Wednesday, December 30, at 6 PM Eastern**. The game builds. To go on: make the lines marked `[-]` in `work/T008/lanes/` into `[ ]`, start the lanes, the Dev Theatre, the Status Checker and the desk, and enter the usage meter.

**First, in this order:**
1. **sw-after-death** (play): a new game after a death works at 7:06 PM: town, daylight, Hobb's door, down the mine, a door opened, a crawler beaten. Left: the talk with Hobb in the test, and a second death. The mend is in, so this is short.
2. **qa-wholegame-3** (play): the third walk through the whole game.
3. **sw-fetch-3** (making): a new hero from the page, the way a player does it.
4. **sw-carving** (screens): the clue that cannot be read. Look first, then mend.
5. **sw-toll** (win): the gift that wins the boss over. The game's list of talk choices cannot be seen from the test (`EDDTalkChoice` is not exposed to Python), so the test cannot choose the gift.
6. **sw-races-3**, then **sw-races-4** (races): the page for choosing a race. In the test the page never came up, and the pictures show the town.
7. **sw-talk-hooks**, then **sw-talkbox** (rules): peace, loot given up, and the page for talk.

**Then:** sw-trap-looks, sw-locks, sw-seer-north, sw-hand-5, sw-outline-4, sw-map-marks-2 and ux-map-look-3, sw-night-2, and the Systems Designer's three looks (fights, rest, day).

**style-chests-3** needs one more picture first: from where the hero stands, the hand hides the gold.

Last changed: December 25, 2026, 4:01 PM Eastern

The lead asked for all of this in `producer_talk.md`, "Entry: build it, then run it towards the full demo (2026-12-25, about 6:05 AM Eastern)". Where a piece came from an earlier entry, the row says so. The Producer writes this file by hand. The jobs are task T008.

## Being worked on, in this order

| Piece | What it is | The lead asked for it in | Where it stands | Sent back | Teams really sent |
|---|---|---|---|---|---|
| day | One daily update that everything hangs from: rest, Wait, levels, and Hobb as the first to judge you | the ten ideas, 5 and 10 | Built and played at 11:04 AM, 42 of 42 steps: talk and a coin make Hobb a friend in three days, being ignored cools him slowly, a save keeps it, and a second hero has a score of their own. The Systems Designer approved it at 11:58 AM. A coin a day is worth 3 points now, not 6. Better rumors are being joined (`sw-hobb-rumor`). A dead hero can no longer act; waking up in town after Wait is being built | 0 | 1 |
| chests | Treasure chests that open and hold loot | the ten ideas, 3 | They open, shut, give their loot and stay empty after a load. The third set of models was made at 3:49 PM; `sw-chest-new-tops` brings it in, then the Style Guide Agent looks at it in the game | 1 | 0 |
| target-outline | A thin amber outline around what the hero is looking at | the style guide, rule U2 | Built, third try: the line shows round doors and chests. None showed round people; a mend for that is built and being tested. The Development Systems Analyst is looking at the size of the line round doors | 0 | 0 |
| hands | The torch flame sits on the torch; a dark-skinned hero has dark hands | "a new chapter, with the fact-finders" (Dec 24) | In town the dark hero's hand is right and the light hero's is chalk white (measured in the 3:38 PM pictures). `sw-hand-cold-4` makes one small change, then the Style Guide Agent looks. The town's light stays as it is | 1 | 0 The Style Guide Agent looked at 9:54 AM and sent it back: the hand looks like a pale glove in town. The cause was not the hand: giant chests stood over the town and shut out the sun (found by the lead and the Producer, mended in the 10:10 AM build). New pictures come first; the rooms get lamps only if they are still dark, and then the look is repeated. To polish later: the torch and the blade look new and should look used. |
| whole-game | One play from a new hero to the boss's stairs, played early and again as pieces land | the full demo | The first walk through the whole list ran at 2:25 PM: the town worked, a warrior and a thief each beat a cave crawler, and the main hero died to an ore golem, so the way to the boss is not walked yet. `sys-fights` works out fairer numbers for the first fights; then the QA Tester walks it again | 0 | 0 |
| fights | A new hero can win the first fights | the full demo | The Systems Designer found the cause at 3:54 PM: two crawlers and two golems stand too near the entrance. `sw-fights` moves them and makes the crawler a little weaker; then the QA Tester walks the whole game again | 0 | 0 |
| the-win | The bandit boss guards the stairs, you get past him one way or another, and going down wins the demo | the full demo | Paying the toll wins: the hero paid 100 gold, went down the descent, saw YOU WIN and came back to town (5:20 PM, all checks passed, the hero was placed at the boss). The walk to the boss, the talk and the fight are not proven yet | 0 | 1 |
| watchers | Seven judges with simple stand-in brains: Hobb, the shopkeeper, the Mysterious Figure and his errands, three gods, the bandits | the full demo | The words were sent back once, mended, and approved by the Critic. All seven judge the hero every night since 12:06 PM (the engineer built most of it, the Producer joined it). Eleven nights were played at 12:14 PM and a save kept them all. Being away no longer makes enemies (in the next build). Still to build: a god leaves an item with a creature, and the deeds that need a talk, a debt or an errand | 1 | 1 |
| negotiate | Talk your way past a creature; the boss's toll by standing | the full demo | Rules (version 4) and words (version 3) approved by the Critic at 11:18 AM, after two send-backs. The inside is written (`DDTalk.cpp`, the Producer) and its test passed at 12:18 PM: gifts, peace, buying, a hint, the daily limits and saving; a yes to asking for loot is still to be seen. Then two jobs: the creatures and the boss (`sw-talk-hooks`), and the box the player sees (`sw-talkbox`). Fight and flee work | 2 | 1 |
| minimap | A map that uncovers as you walk | the ten ideas, 4 | Built again: a key, and a shape for each mark; all checks passed at 5:17 PM. The UI/UX Designer is looking for the second time | 1 | 1 |
| seer | The seer's paid reading | the ten ideas, 7 | Built. The seer tells of chests, hidden things and monsters by where they lie, with one reading a day, and keeps the hints; in the 5:04 PM test no check failed and six were not reached. The Development Systems Analyst is looking at how often each kind of hint comes up, and then the Systems Designer reviews it | 0 | 1 |
| fewer-monsters | Kill many of one kind and fewer come, for a while | the full demo | The rules are written and the numbers are in the game's data; to be built in `sw-fewer`, after the watchers | 0 | 0 |
| dungeon-rest | Sleep in the dungeon, with the risk of an ambush | the full demo | The ambush works in the game (3:54 PM): a rest is broken, crawlers come from the next rooms and attack. `sw-fights` limits how many come by the hero's level, then the Systems Designer looks | 0 | 0 |
| search-and-traps | Searching by your stats; secret doors; the second and third traps; doors that are truly locked or stuck | the ten ideas, 8 | The gust trap and hidden places work. The pit and the darts are built and go off (11:33 AM). A new hero had no chance of finding any trap; mended by the Producer at 11:40 AM, and at 11:47 AM a thief found the pit and disarmed it. The darts can be found too; their disarming is tried again when the new models go in. They still speak the gust's line, and the Narrative Designer is writing their own | 0 | 0 |
| puzzle | One puzzle, finished | the full demo | A test version is in; how it plays is written; queued to build | 0 | 0 |
| races | Elf, Dwarf and Yeti, beside Human | the full demo | Split into three small jobs at 3:55 PM: the bodies come in (`sw-races-2`), a new hero can be any race (`sw-races-3`), the arms and the eyes fit (`sw-races-4`). `curator-races-9` is still mending the Elf's coat. The Style Guide Agent judges all four once, in the game, by torchlight | 2 | 3 |
| classes | The class page, and taking a second class | the full demo | Waiting | 0 | 0 |
| haggle | Haggling once a day; the healer's paid healing | the full demo | Built, and played with real prices at 1:19 PM: a win brings a 2-gold torch down to 1, a loss leaves it at 2, one try a day, gray button when it is used up. The shopkeeper's own lines went into the game at 1:45 PM and have not been seen yet. The Systems Designer approved the first version at 12:00 PM. Still to build: the healer's paid healing (GDD line 325) | 0 | 0 |
| sound | Sounds for the main actions, the dungeon and the town | the full demo | Seventeen sounds made; being joined now. A person has to listen | 0 | 0 |
| screens | The talking box, how a night's change is shown, the bigger map, what is hard to read | the full demo | Designed; built as part of the talking, the night and the map | 0 | 1 |
| town-look | Town in broad daylight, checked against the lead's picture | the lead's town words (Dec 23) | In the game; a style look is owed | 0 | 0 |
| switch | Dying: Wait, Switch, and the hero who can't pay | "a new chapter, with the fact-finders" (Dec 24) | Wait, the fee, and the hero who can't pay were played by mouse at 1:09 PM and work. Switch puts another hero in play, but nobody has played that hero fetching the body, and the Systems Designer sent it back for that at 1:52 PM. `sw-fetch` plays it and mends what it finds; then the Systems Designer looks again | 1 | 0 |
| manual | The in-game manual | the full demo | Four short help pages | 0 | 0 |
| backups | Older saves, kept and made clunky to reach | the full demo | Autosave and test saves work | 0 | 0 |
| fixed-walls | Dungeon walls, floors and ceilings fixed in place and sharing shapes, so the game runs lighter | after the demo | SEEN WORKING, December 27, 9:17 PM: approved by the QA Tester (`work/T008/reviews/qa-fixed-walls.md`, picture `t008_qa_fixed_walls_test_001_open_door_e02.png`); measured in `work/T008/fact_finding/speed-tests-8.md`. The unbroken ten-second walk is still owed | 0 | 2 |
| settings | A Settings page, starting at Medium and 60 frames | after the demo | SEEN WORKING in the finished game, December 27, 11:03 PM, by the Producer: starts at Medium and 60; Low and 30 were chosen and were still there after a restart; plain dark cover, no white (pictures `C:/src/a8_package/shots/final_1` to `final_7`) | 0 | 2 |
| sound-levels | Town and torch about half as loud as a hit, or quieter; a torch in a holder fades with distance | the lead, "Entry: the ambient sounds, about half as loud as the hit" | In the finished game. Town measured there by microphone, December 27, 11:03 PM: loudest moment about 45% of a hit. The torch was measured in the editor only, at the same volume | 0 | 1 |
| holder-aim | Looking at an empty wall torch holder and pressing E puts a torch in, and E again takes it back | found while testing the torch sound | SEEN WORKING, December 27, by the QA Tester (`work/T008/reviews/qa-holder-aim.md`; pictures `t008_qa_holder_aim_test_001` to `005`) | 0 | 2 |
| door-sleep | A dungeon door does no work until something opens, closes or shakes it | the lead, "Entry: the doors sleep" | SEEN WORKING December 28 (reviews/qa-door-sleep.md, -2, -3; the picked door that loaded locked is mended) | 0 | 0 |
| torch-tone | The torch crackle is softer, half as loud, with a slight reverb; the dungeon hum is at half | the lead, "Entry: the torch, the hum, the walk and the jog, tuned live" | SEEN WORKING December 28 (the lead: "Keep all this its gold"; t008_lead_picks_results.txt) | 0 | 0 |
| walk-jog | He walks at 5 mph and jogs at 10, Shift switches; the hands swing with his paces | the lead, "Entry: the torch, the hum, the walk and the jog, tuned live" | SEEN WORKING December 28 (the lead: "Keep all this its gold"; t008_lead_picks_results.txt) | 0 | 0 |
| hidden-door | A secret door looks like plain wall until it is found | after the demo | SEEN WORKING, December 27, 10:10 PM: all six, from every side, approved by the QA Tester (`work/T008/reviews/qa-hidden-doors.md`, "Second run"; pictures `t008_qa_hidden_doors_test_002` to `018`) | 1 | 4 |

Already in the game from T007, and part of the whole: making a hero with points, alignment and class; the pack, gear and quick slots; four spells; three weapons, shields, helmets and coats; potions, crystals and keys; the shop, the inn, the healer's revival; three monsters, bandits and the boss; levels; Wait and getting the body back; the HUD and message log; autosave.

## Put off, and coming back

| Piece | What it is | Why it was put off | Comes back |
|---|---|---|---|

## Seen working

What T007 finished is in `work/T007/packets/status_report.md`. New rows go here.

| Piece | What it is | Shown by | Reviewers |
|---|---|---|---|

## When this list runs out

The lead's standing order is in `producer_talk.md`, "Entry: keep going while the user is away (2026-12-24, about 8:45 AM Eastern)": go over the GDD again for a new ten.

## The new look mechanic (from "Entry: plan the new look mechanic")
Plan: work/T008/design/look-plan.md. Queued in lane `look`, not started: design, build, test, then the lead plays it.
