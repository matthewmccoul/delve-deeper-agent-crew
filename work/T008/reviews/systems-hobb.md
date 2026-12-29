version: 1
task: T008
sub-task: T008-sys-hobb-look
piece: day
author: development-systems-designer
status: review (one look, no revision requested by this report)
inputs read:
- work/T008/briefs/T008-sys-hobb-look.md
- work/T008/design/day-rules.md (v1 PROPOSAL)
- work/T008/design/day_rules.json
- work/T008/design/watchers.json (format v2, PROPOSAL, mind_setting "stand_in")
- Plugins/DelveDeeperContent/Content/Data/watchers.json (the game's copy)
- Saved/Screenshots/T008/t008_day_play_test_results.txt (42 rows, all PASS)
- Source/DelveDeeperTest/DDWatchers.cpp (StandInAnswer ~410-460; Snapshot and assessment ~495-555; HobbStep ~841-889; NoteDailyDeed ~823-837)
- Source/DelveDeeperTest/DDWatchersAll.cpp (Judge ~270-315; no caller found outside its own files)
- Source/DelveDeeperTest/DDWatchers.h, DDGameTypes.h, DDTalker.cpp, DDGameStore_Play.cpp (AddDeed)
- temp notes for T008 (Hobb name, town daylight, reviews rule, walls, run command)
evidence label: STATIC (code and data read) and SIMULATED (the arithmetic below, reasoned from the code). Nothing was run by me. The play-test log is the team's recorded run; I have not verified it independently. Unreal was not run by me.

## Question 1: did what happened follow the design and the rules?

Mostly yes.

- The relationship is per character. Bren (second hero) starts at 45 and is unaffected by Ada's 70. Ada's score survives save and load (70, friendly, last_day 9). Matches the GDD ("relationships are held separately for each character").
- The score uses 0-100 with bands of 20 (hostile 0-19, threatening 20-39, neutral 40-59, friendly 60-79, allied 80-100). The log bands match: 45 neutral, 66 friendly, 73 friendly, 70 friendly.
- A band change sets a morning-after line once (PendingMorning). The log shows "warmer band neutral -> friendly". Matches the design.
- Absence is slow and in whole 3-day blocks (-1 from day 7; the log shows 73, 73, 72, 71, 70 over days 6-9). This follows the GDD's "absence is reported", which is the design's intent. The magnitude is a PROPOSAL.
- Each assessment happens once per advance of the day, and the day rules' order is kept (day_rules.md section 0).
- The day-rule section 1 "rest in town is free and advances one day" is what the log shows (rows 7, 13, 18, 24).

Does not follow the written rule (the one real defect in this look):

- The written rule (watchers.json, both the T008 design copy and the game's copy) gives one greet +1 and one coin +3 per night, which is +4 a night (coin max 3 a night, but the code allows one coin per in-game day, so the cap of 3 is never used).
- The play-test shows +7 per talk-plus-coin night (45 -> 52 -> 59 -> 66 -> 73). That is 3 more points each night than the rules produce.
- Static reading of StandInAnswer (DDWatchers.cpp ~420-446) gives +4 for that input. Reading the snapshot delta (~495-510) gives one unit of each deed per night. I could not find a path that doubles the coin.
- I checked the game's own watchers.json: coin points is 3 (not the T007 value of 6). So the game is not loading a six-point coin from that file. My earlier guess that it was is withdrawn.
- DDWatchersAll.cpp Judge (~270-315) would give +3 per coin unit and it reads the same watchers.json. But I found no caller of Judge outside its own files, so it is probably not on the play path. Not confirmed.
- Remaining explanations to test, in order: (a) a stale or staged copy of watchers.json with coin points 6 loaded by the editor; (b) a second coin count from the talk (DDTalker hobb_coin posting twice, or NoteDailyDeed guard missed); (c) the greet term firing on the talk day. These must be traced by the Software Engineer or AI Integration Engineer. I cannot settle it from the files.

Coin-value note: day-rules.md section 5 (worked example "gave coin twice, +6 each, capped at 6, so +6 once") conflicts with watchers.json (coin +3, one a day). The example text should be corrected to match watchers.json, or watchers.json changed by the Systems Designer, whichever is approved. Not a rule change by me.

## Question 2: does that feel right for a demo played in one sitting?

Friendship is too easy and cooling is too weak, given the numbers as played.

- Friendship: about 4 nights of talk-plus-coin takes Hobb from neutral to friendly (45 to 73 in the log). A coin costs 1 gold a day. That is cheap, and it makes "befriend the beggar" a free path for a player who visits daily. The GDD asks that improving favour be "the hardest outcome" for negotiation; this is the town beggar, not a negotiated group, so the rule is not broken, but the ease is noticeable.
- Cooling: four ignored days cost three points (73 to 70). A player who leaves Hobb alone for a week stays friendly. The GDD says neglect should be reported (the 30-day example). With the current absence term it takes about 15 days of neglect to drop a band.
- The play-test does not show refusal, passing by, rumours or the seer. So the other sides of the relationship are not yet judged. The "useful" rumour tier never appears because the seer is absent (TryUsefulRumour returns false), so friendly and allied both fall to the vague tier. That makes the reward for friendship invisible in play.

Suggested changes (PROPOSAL, numbers are stand-ins; the Systems Designer decides):

1. Fix the +7 first (see above). Then the friend climb is about 3 to 4 nights either way.
2. Cap the coin per night at one (as the code does) and lower its value to +2, or keep +3 and raise the gold cost to 2 a day. Either makes a coin-every-day friendship cost real gold.
3. Make absence bite sooner: -1 for each full 2 days unseen, cap -3 a night. Then a week of neglect drops one band.
4. Add one rule for "passed by without greeting" (already in watchers.json at -1, max 1) into the play-test so the cooling is seen, not just implied.
5. Ask the Narrative Designer to write the vague and useful rumour lines for friendly and allied, and ask the World Designer whether the seer is in the demo town now. Until then, the reward at friendly is not visible.

## What works

- The chain works end to end: talk, deed, night, score, band, morning line, save and load, second character. Every step is in the log.
- The temporary stand-in is clearly labelled and does not need an API key. This satisfies the lead's words on stand-ins.
- The score moves are clamped (±15 a night, 0-100), so no single night can swing a relationship wildly.

## What I would change, in one line each

- Trace the +7 and make the code match watchers.json (or the reverse), before the piece is marked seen-working.
- Correct day-rules.md section 5's worked example to the real coin value.
- Tune the friendship cost and the absence rate so one sitting and a week of neglect both feel different.

REVIEW: approve

STATUS: built

OUTPUTS: work/T008/reviews/systems-hobb.md

ISSUES:
- Owner: AI Integration Engineer / Software Engineer. The play-test shows +7 per talk-plus-coin night; watchers.json and the static read of DDWatchers.cpp give +4. Trace the input (stale or staged watchers.json with coin 6; double coin count from DDTalker; or the greet term on the talk day).
- Owner: Systems Designer. day-rules.md section 5 example (+6, "gave coin twice") conflicts with watchers.json (+3, one coin a day). Correct the example or the JSON.
- Owner: Systems Designer. Coin per-night cap is 3 in watchers.json but the code allows 1; decide which, and tune coin value and absence rate (absence -1 per 3 days is a PROPOSAL).
- Owner: Narrative Designer and World Designer. Useful rumours are missing for friendly and allied (seer absent in the demo town); refusal, passing by and rumours are not in the play-test.
- Owner: Producer. Do not mark the Hobb day piece "seen working" until the +7 trace is closed.
- FACT-FINDERS: Systems Analyst - explain why the T008 play-test gives +7 per talk-plus-coin night when watchers.json and the code give +4 (greet +1, coin +3), and which copy of watchers.json or which judge path (DDWatchers.cpp or DDWatchersAll.cpp) produced it. Needed before the Hobb day piece can be called working.
- Note: the lead's day-rules.md section 7 open questions (CON meaning, fatigue, ambush group, suppression numbers, other watchers' profiles, all-five-models-fail) remain TBD and are not judged here.
