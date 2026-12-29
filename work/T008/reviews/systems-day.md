piece: day
version: v1
task: T008
label: T008-sys-day-look
author role: development-systems-designer
status: review, not run (no game run, no Unreal run)
inputs read: work/T008/briefs/T008-sys-day-look.md; work/T008/design/day-rules.md; work/T008/design/day_rules.json; work/T008/design/watchers.md; work/T008/design/watchers.json; 08_Final_GDD_Extracted.txt (Scope, 02 Game Mechanics, Runtime AI, Coordination); decisions.md entry 2026-12-24 (body waits until the healer is paid); temp notes for T008; Saved/Screenshots/T008/t008_death_page_test_results.txt; Saved/Screenshots/T008/t008_judges_test_results.txt; DDMenuShop.cpp (death page); DDGameStore_World.cpp (lines 140-400); DDGameTypes.h (lines 63, 489-490); DDWatchers.cpp (lines 336-351); DDWatchersAll.cpp (grep for give_item).
evidence label: STATIC (code inspection) and SIMULATED (playtest logs read as written). Nothing was run by me.

## Verdict

The day loop and the death page mostly match the GDD and the 2026-12-24 ruling. One core path is broken by the code (Switch), so the death piece is not yet a yes. The judges piece is a yes for a rough stand-in, with two notes.

## 1. Wrong by the rules (must fix)

**1.1 Switch never brings the body home (STATIC, confirmed).**
- `ChooseSwitch` (DDGameStore_World.cpp ~321-342) sets the dead body to `Retrieving`, sets `RetrieverId`, and sets `ReturnDay = -1`. No day passes and the body does not move.
- The only path that brings a body home is `AdvanceDay` (~179): it collects bodies only when `State == Waiting && ReturnDay >= 0 && ReturnDay <= Day`. A `Retrieving` body never matches.
- `BringBodyHome` (~344-362) is called from that path only. `ReviveCharacter` requires `State == Home`, so a switched body can never be revived.
- Effect: the GDD's Switch ("attempt retrieval of the dead adventurer's body") has no outcome. The body is stuck, and Wait is only offered while the body is Lying, so the player is not offered a way out either.
- Against the GDD: Win and Loss Conditions; Death and Persistent World State. The Switch branch is the GDD's second loss-recovery route.
- Proposed fix (PROPOSAL, for the Software Engineer and the Systems Designer to choose): when a retriever is alive and the Switch is chosen, set a retrieval `ReturnDay = Day + RetrieveDays` (short, a few days, value TBD) and collect `Retrieving` bodies in `AdvanceDay` the same way. Or, as a minimum, a retrieval that completes at the next rest. Either way, add a test row: Switch, rest, body home, revive works.

**1.2 Debug probes left in shipping code (STATIC, confirmed).**
- `DDMenuShop.cpp:750` ("T007 death switch click ... TEMP T007 probe, remove after test") and `DDMenuShop.cpp:928` ("T007 death switch focus"). Remove both after the test. Not a rule break in play, but it must not ship.

## 2. Needs better words or a check (no rule broken yet)

**2.1 Hobb arithmetic (judges).** watchers.md's worked example gives Hobb 45→52 with two coin gifts. The judges log shows 45→49 with one coin and one greeting, and the log's expected value (49) matches the code. Fix the example in watchers.md. The rule is not wrong.

**2.2 give_item recorded but not applied (STATIC, partly).** The judges log shows `give_item` on nights 6, 8 and 10, with the logged action 'None' on 8 and 10. Code: `DDWatchersAll.cpp:380` sets a count for `give_item` and `place_enemy`; `grep` finds no code that applies a `give_item` to a creature or places an enemy. So a god can choose an action that the game does nothing with. This matches "gift items not built yet", but the log should say "chosen, not applied" rather than show a bare action. Tell the Software Engineer; accept as rough while gifts are unbuilt.

**2.3 Faction never moved (judges).** The bandits stayed at 30 for eleven nights because no gift, quest or attack was played. This is the test path, not a defect. Record it as "not exercised" in the log, not as a pass of the faction's daily move. Test the faction with one gift and one attack before the judges are called complete.

**2.4 Absence floor (not verified).** The rule says absence never drops a score below its starting value. `EnsureState` (DDWatchers.cpp 341-351) sets the start score and clamps to the watcher's min and max, but I did not find the absence code path in this pass. Verify it before the next judges test.

**2.5 CON heal (open, labelled).** `DungeonRest` heals `DungeonHealBase + Stats.Con` (the stat, not a modifier). The GDD says "10 + Constitution HP" and does not say which. Keep it as an open question in day-rules.md; do not treat it as approved.

**2.6 Hobb's name.** The T008 note calls him Hobb Teague everywhere. I did not check every on-screen string in this pass; the Producer or the QA Tester should grep for "beggar" in player-facing text.

## 3. Can wait (not needed for this piece)

- Suppression amounts and recovery percentages (day-rules PROPOSAL; GDD leaves them TBD).
- Fatigue value (TBD).
- Dungeon ambush rate 25% (PROPOSAL; test it when the balance pass comes).
- Morning-after lines for six watchers (Narrative Designer).
- Five mood words (PROPOSAL, wary to glad).
- Boss-standing source for the faction (watchers.json: OPEN; absent = 0).
- Gods' identities and action limits need the user's approval before they are rules. They are PROPOSAL now.
- Mysterious Figure reward rarity (TBD).

## 4. What works

- Wait: the body waits at the healer until the 10-gold fee is paid, per the 2026-12-24 ruling. The log shows it (found after 10 days; the healer revived him for 10 gold from the body). The Continue-after-Wait path leads to the Switch list if the hero is still dead. This matches the ruling.
- The day order in `AdvanceDay` runs the seven watchers once for the whole wait, as the GDD says.
- Town rest is free, always succeeds, advances one day, applies pending levels and lifts the XP cap (APPROVED_OVERRIDE, 2026-12-23).
- Dungeon ambush advances the day and gives no benefits, as the GDD says.
- Score bands follow the fixed 20-point split. Gods' checks are clamped to ±1, and god actions are limited to one a night by band, both seen in the log.
- Test logs: the death run (13 rows) and the judges run (66 rows) were both after the 10:10 chest fix, so their pictures are valid. Debug readout lines were not judged, per the temp note.

## Verdict reasoning

The judges piece does its job as a stand-in: scores move with actions, bands show, the day advances, and the gods act within limits. The death piece gets the Wait path right, but Switch is a dead end by code, which is wrong by the GDD. A rough piece is fine, but a dead path is not. Fix 1.1 and 1.2, then retest the Switch row.

REVIEW: reject - the Switch path leaves the dead body in Retrieving with no return path, so a Switch can never revive it (GDD Win and Loss Conditions, Death and Persistent World State); fix and add a test row.
