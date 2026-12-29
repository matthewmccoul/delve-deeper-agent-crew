version: 1
task: T008 (job T008-sys-rumour, piece: hobb-rumour)
author: development-systems-designer
status: review, rule PROPOSAL (not approved; only the lead approves rules)
inputs read: work/T008/briefs/T008-sys-rumour.md; work/T008/software_report_sw-hobb-rumor-2.md; work/T008/fact_finding/sw-hobb-rumor-2.2-ctp.md; GDD 02 (Watchers and Town Characters, Loot/Town Services, Assessment Consequences); temp notes t008-hobb, t008-job, t008-reviews; code (read only): DDWatchers.cpp 1166-1360, DDTalker.cpp 178-249 and 294-310, DDSeer.cpp 28, 633-782, DDSeer.h 67
evidence: STATIC (code read) and SIMULATED (python3, below). No editor run, no code changed.

## Question
Confirm or change the accuracy rule for Hobb Teague's rumours: friendly is blurred (the seer's 25% chance of one compass step), allied is exact. Can a player ask again with no limit and no price?

## Answer to the code question: yes, without limit and without price
- `DDTalker::Interact` (DDTalker.cpp:219-229) calls `HobbStep(Rumour)` on every E press. Nothing above it (178-216) checks a day, a count or gold.
- `UDDGameStore::HobbStep` (DDWatchers.cpp:1353-1356) goes straight to `HobbRumour`, with no deed and no day check. The coin (1327-1340) and the refusal (1342-1350) are once per day; the rumour is not.
- `HobbRumour` (1246-1258) refills every useful line on each ask. `DDSeer::FillRumour` gives itself a new seed each call (DDSeer.cpp:657-658), so each ask picks the subject again and rolls the blur again. Distance is never blurred (690).
- DDSeer.h:67 says it outright: "Rumours cost nothing and write nothing."
- By contrast the seer (`DDSeer::Read`, 711-778): one reading a day per hero, costs gold, can fail (`SeerChance`, half price), and is blurred at the same 25%.

## What works
- Band gating is right and is most of what "more helpful" means: hostile says `none`, threatening and neutral say `vague`, friendly says `vague` and `useful`, allied says only `useful` (1228-1244). That matches the GDD: rumours "become more accurate and more helpful the more the beggar likes the adventurer".
- Friendly blurred and allied exact fits that direction, and taking the seer's 25% saves inventing a second constant. **I confirm the split as a PROPOSAL** (it is still not a rule until the lead approves it).
- It fails closed: no placed thing, or no noun for the kind, means the line is skipped. Found hidden things leave the pool (DDSeer.cpp:510). The friendly path ran in the editor (results row 32 PASS).

## What is wrong
1. **Asking again for free undoes the blur.** Each ask rolls again, so a friendly player can ask until the same subject comes back and go with the direction said most often. SIMULATED (python3, 100,000 trials per row, ties go to the true direction, which flatters the result a little): the direction is right 75% of the time from 1 ask, 92% from 3, 96% from 5. So the friendly/allied difference becomes a few more key presses. The split the brief asks me to confirm makes no difference in play.
2. **It makes a paid GDD service pointless.** The seer is the GDD's paid source ("For gold ... where monsters, items, or bodies currently are, give or take"), and in code it is limited to one a day and can fail. A friendly Hobb gives the same kinds of answer (bodies too: DDSeer.cpp:572) for free, as often as you like, and he never fails. An allied Hobb is strictly better than the seer. This is a balance fault, not a gap in polish.
3. Small: the line is chosen by a turn cursor (1265-1267) where the GDD says "chosen at random". `GRumourTurn` is kept only in memory (1176), so it starts again after a load. Neither blocks.

## Change I recommend (PROPOSAL, for the lead to approve)
**R1: one rumour per hero per in-game day. Asking again the same day repeats that day's line word for word.** It stays free, because the GDD gives the rumour no price, and Hobb's own lever is the daily coin, which already exists.
- The simplest build, with no new save field: seed `FillRumour`'s stream, and the choice of line, from hash(CharacterId, Day) and not from `GenerateNewSeed`. Same day, same answer; a load gives the same answer; the next rest gives a new one. If the day's subject has been found since, the next ask can skip it (it has left the pool), and that is acceptable.
- Possible extra, not needed: a "you already asked me today" line from the Narrative Designer, the way the seer has `already_read_today`.
- With R1 the 25% means something again: a friendly player gets one blurred lead a day, an allied player one exact lead a day, and the seer remains the paid way to get a second.

Parameters (data, adjustable): `rumour_blur_percent_friendly` = 25 (range 15-35), `rumour_blur_percent_allied` = 0, `rumours_per_day` = 1 (range 1-2). Today these are the seer's `kBlurPercent` and a hard-coded split. Putting them in tuning is the engineer's choice.

## Test criteria for QA
- At friendly, ask 5 times on one day: all 5 lines are identical. Rest, then ask: the line may differ.
- Save and load on the same day, then ask: the same line as before the save.
- Over 20 or more friendly days (or seeded runs), about 25% of useful directions are one step off and none are two or more; at allied, 0% are off. Distance is never off.
- The seer is still one a day and paid; Hobb takes no gold.
- Allied useful path run in the editor (still NOT RUN).

## Open questions (for the lead, through the Producer)
- Approve R1, or allow unlimited free rumours (then the blur is cosmetic and the split could just as well be dropped)?
- Should Hobb's rumours name bodies, or should bodies stay the seer's paid service?
- Should giving the coin that day be the condition for a useful rumour? (This would tie "asks for coin" to "can be asked for rumors"; not in the GDD.)

REVIEW: reject - the friendly/allied blur split is sound as a PROPOSAL, but rumours are free, unlimited and re-rolled on every ask (DDTalker.cpp:219, DDWatchers.cpp:1353, DDSeer.cpp:658), so asking again undoes the blur and Hobb outclasses the paid once-a-day seer; fix with one rumour per hero per day (R1).
