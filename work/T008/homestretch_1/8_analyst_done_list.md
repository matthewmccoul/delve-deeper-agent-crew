# Thoughts: what the demo still needs, and the order to build it in

- **Version:** 1
- **Task:** T008-inquiry-systems-homestretch-2 (piece: whole-game; Demo_Homestretch_review #1, last step)
- **Author role:** development-development-systems-analyst
- **Inputs read:**
  - the brief, `work/T008/briefs/T008-inquiry-systems-homestretch-2.md`
  - in `work/T008/homestretch_1/`: `0_analyst_missions.md`, `mission2a.out`, `mission2b.out`, `mission3.out`, `mission4_report.md`, `mission6a.out`, `mission6b.out`, `5_ctp_report.md` and `7_producer_check.md`
  - in `work/T008/design/`: `decisions-rules.md`, `decisions-words.md`, `decisions-hand.md`, `decisions-look-2.md` and `healer-rules.md`
  - `work/T008/packets/crew-decisions.md`, and the lanes `work/T008/lanes/finish.md` and `work/T008/lanes/look.md`
  - the GDD
  - I did not read `mission1`.
- **Evidence label:** STATIC (reading the records and the fact-finders' code reads). The web sources are the ones mission 4 cited; I ran no new searches. I ran nothing; this run has no Bash.

## Summary

The demo is closer to done than the size of the reports suggests. Most of the GDD is in the code. What is left is six missing systems, about a dozen partial ones, and one thing nobody has ever done: a new character winning by hand with gold they earned, in the build the lead will actually play. The fact-finders kept finding "missing" things that were really outside the files they were given (ambush, hotbar, help, creation, placement of traps and chests, the toll), so the true list is shorter than the raw reports. The real limit on order is file ownership, not the order of dependencies. The 25 items fall into six lanes that each own their own source files. But there is only one Unreal project, so builds have to take turns. The question nobody has asked: has anyone ever run a packaged build? It has the debug code compiled out and no API key, and it is the build the lead will play.

## What I noticed

- **Scripts that pass hide the gap.** The only win on record used 87 gold given at setup. The crew's scripts move or heal the hero; the fought-toll test heals the hero every swing. Mage, thief and allied routes have never been walked (`mission4_report.md`, `5_ctp_report.md`). The cause is observed.
- **"Missing" often meant "not in the files I was given".**
  - Ambush is called at DDMenuShop 977-983 (mission 6b), though missions 2a and 6a said it had no caller.
  - Traps and chests are placed by DDTraps and DDChest from their own JSON (mission 6b), though mission 3 counted none placed.
  - Hotbar, help and creation exist (mission 2b), though missions 2a and 6b said no.
  - The cause is observed: the readers' scopes were split.
- **The Producer's check (`7_producer_check.md`) is the most reliable record**, because it settles each conflict from code and tests. I took its rulings unless a code read says otherwise.
- **What works, and why.** Content counts are met. Most rules in the store code are real: XP cap, second class, best-value rule, revival rolls, magic key, trap effects, search formula, suppression, autosave contents (mission 2a). The pieces that work were each built against one GDD line and checked against it. My inference is that this is why they work.
- **Two lanes are already running** (finish and look), and their queued jobs already touch DDWatchers and DDMenuShop. Any new lane has to fit around those files.

## The done-list

These are the items that still need doing. Each one names its GDD line, what is true today, and a test that shows it is done. I left out polish and anything already working and tried.

1. **Flee.**
   - *GDD:* Encounter Choices and Outcomes, Flee: each enemy gets one free attack, fleeing fails only if the hero can't act, very low XP.
   - *Today:* none of it exists (mission 6a, Producer check).
   - *Test:* a new warrior flees two crawlers, takes two free attacks shown in the log, ends where they ran to, and gets a small XP gain. A stunned hero cannot flee.
2. **The hero holds a fixed position in combat.**
   - *GDD:* Systems, Exploration and combat.
   - *Today:* the hero is not held (mission 6a).
   - *Test:* movement keys do nothing while a fight is on, and work again when it ends.
3. **God interventions beyond the gift.**
   - *GDD:* Assessment Consequences, Gods: drop rates, stats, check rates, placing enemies.
   - *Today:* loot_bias and place_enemy have nothing that uses them. There is no stat action. The check bonus covers searching only. give_item works (mission 6b).
   - *Test:* a god at hostile or allied visibly changes one drop, one stat, the haggle or negotiation chance, and one enemy placement, each named in the log.
4. **Monster-type negotiation lines.**
   - *GDD:* AI Architecture, Narrative Designer row; Encounter Choices and Outcomes, Negotiate (the "loves gold, hates weapons" preferences).
   - *Today:* none of the 3 types has lines; only the boss does (mission 3).
   - *Test:* negotiating with each of the three types shows that type's own words and preference.
5. **Negotiation formula.**
   - *GDD:* level, CHA, WIS, INT, gifts, preferences; failure lowers favor by its severity; trading for loot.
   - *Today:* the chance uses level only, with no severity scale and no trade (mission 6a).
   - *Test:* the same hero with higher Charisma succeeds more often over 20 tries in a test script. A bad failure drops favor more than a mild one. A trade for loot works.
6. **Fatigue.**
   - *GDD:* Player Facing Actions, Rest; Systems, Recovery.
   - *Today:* not built (DGS 649).
   - *Test:* fatigue rises while delving, has one effect, and a good rest clears it while an ambushed rest does not.
   - This is a minimal version. Cutting fatigue would change scope, which is the lead's call, and the gdd-first note says to put it in.
7. **Healing at the healer for gold.**
   - *GDD:* Loot, Resources, and Town Services, Healer.
   - *Today:* sw-healer needs revision, and the healer's line still reads "(Healing is not finished yet.)" (npc_dialogue 134).
   - *Test:* a wounded, poisoned hero pays 5+3×level, comes back at full HP with no afflictions, and the day stays the same.
8. **Wait uses the floor, and its length reaches the judges.**
   - *GDD:* Death and Persistent World State, Waiting; Systems, Time.
   - *Today:* no floor input, and the length is not passed on (Producer check, mission 6b).
   - *Test:* Wait after death advances N days, with N from floor 1 and a roll. The morning page reports N days away, and that number is in the judges' input.
9. **Backups: create and restore.**
   - *GDD:* Saving and loading.
   - *Today:* one previous copy is kept and there is no restore (mission 2a); sw-backups is running.
   - *Test:* make a backup, play a day, restore, and see the day, gold and relationships as they were. It should take more than one click.
10. **An interrupted night picks up where it left off.**
    - *GDD:* Saving and loading.
    - *Today:* finished judgments are kept, but nothing resumes; GMorning and GRumourTurn live in memory only (mission 6b).
    - *Test:* quit during the morning update and reload. The unfinished watchers run, and the finished ones do not run again.
11. **The shopkeeper's "sells low" favor key.**
    - *GDD:* Watchers and Town Characters, Shopkeeper.
    - *Today:* the key is missing, and max_per_night defaults to 0 instead of 1 (mission 6b).
    - *Test:* sell an item cheap, rest, and the shopkeeper's input shows the deed.
12. **Hobb's one rumor a day, and a gods-standing rumor.**
    - *GDD:* Watchers and Town Characters, Hobb's paragraph (the GDD calls him "Beggar").
    - *Today:* sw-hobb-rumor is queued, and there is no gods-standing rumor. Hobb's key paths in watchers.json 146-150 do not match watcher_lines.json (mission 3).
    - *Test:* one rumor per day, sometimes about a god's view of the hero, getting more accurate as his favor rises.
13. **Gift and morning words.**
    - *GDD:* Player Feedback, Dialogue boxes.
    - *Today:* queued as sw-morning-words (`decisions-words.md`).
    - *Test:* a god's gift is named on the morning page and in the log.
14. **The word "hit" in floating text.**
    - *GDD:* Player Feedback, Animations and floating text.
    - *Today:* only the damage number and "miss" are shown (mission 6a).
    - *Test:* a landed blow shows "hit" over the target.
15. **The magic key on e08, and the look mechanic.**
    - *Today:* in the look lane (sw-look-2, sw-look-3, then qa-look-2), per `decisions-look-2.md`.
    - *Test:* qa-look-2 passes, and the key is used up at e08.
16. **Real lines for hid_17 to hid_20** (mission 3).
    - *Test:* finding each one shows a written line, not a placeholder.
17. **Body position at death.**
    - *Today:* the stored position is stale (sw-body-position is queued, `crew-decisions.md`).
    - *Test:* die in room X, Switch, and the body is in room X.
18. **No debug features on player screens.**
    - *Today:* debugSAVE and debugLOAD buttons are on the save page (DDMenu 1034-1038), and DDLogTalkerFrame is marked "TEMPORARY" with no `#if` guard (DDDemoHUD 471-528). Esc does not close the death page (mission 2b).
    - *Test:* a shipping build shows none of these.
    - The source is mission 4's web checklist (Bugnet: no debug features in the build), not the GDD, but a player-facing debug button breaks "a demo that plays".
19. **Fight loot from authored, favor-modified tables.**
    - *GDD:* Encounter Choices, Fight; Loot.
    - *Today:* loot is a flat random roll (33% gold, 10% item), and chest favor_mult is 1.0 everywhere (missions 6a and 3).
    - *Test:* each monster type drops from its own table, and an allied god's bias shifts it. This shares a consumer with item 3.
20. **A packaged PC build.**
    - *GDD:* Software Engineer row, "packaged PC builds".
    - *Today:* none exists (Producer check).
    - *Test:* a cold start of the packaged build reaches the town.
21. **A by-hand win from a new character with earned gold,** for a warrior, a mage and a thief, in the packaged build.
    - *GDD:* Win and Loss Conditions.
    - *Today:* never done (CTP, mission 4).
    - *Test:* QA plays from creation to the descent with no setup gold and no healing, and records the run. One run should go through allied standing as well. This item takes in qa-long-way and the CTP's own question.

Two items are only checks, not jobs yet:

- **The Mysterious Figure's errands are wired.** Mission 6b's "No" came from files that did not include the quest code. Verify before building anything.
- **The barracks purse is actually placed.** Mission 4 found no layout slot, while DDDemoDirector 441 keeps bPurseTaken. The earned-gold win in item 21 settles it.

## The order

The rule for builds: there is one Unreal project. A build compiles every lane's half-made edits, so each code job edits and builds in one sitting, and lanes take turns at `orchestration/unreal_build.sh`, one build token at a time. A lane holds edits only while it holds the token.

| lane | agent | job name | what to do | depends on | shared files |
|---|---|---|---|---|---|
| finish (running) | development-software-engineer | sw-backups | create and restore backups (item 9) | none | DDGameStore_World, DDMenu save page |
| finish | development-software-engineer | sw-healer-2 | healer heal for gold, and fix the npc_dialogue 134 line (item 7) | sw-backups | DDGameStore_World, DDServiceTown, npc_dialogue.json |
| finish | development-systems-designer | des-fatigue | short rules: what raises fatigue, its one effect, what clears it | none (can run now, data only) | design/ |
| finish | development-software-engineer | sw-fatigue | build the minimal fatigue rules (item 6) | des-fatigue, sw-healer-2, ship-code | DDGameStore_World, DDMenuShop, DDDemoHUD (one readout line), rules.json |
| finish | development-software-engineer | sw-wait-floor | floor-based Wait with a roll, and pass the length into the night call (item 8, store side) | sw-fatigue | DDGameStore_World, DDMenuShop |
| finish | development-software-engineer | sw-body-position | store the body position at death (item 17) | sw-wait-floor | DDGameStore_Play / DDDemoDirector (check first) |
| watchers | development-software-engineer | sw-hobb-rumor | move this job here from the finish lane; one rumor a day, the gods-standing rumor, fix the key paths (item 12) | none | DDWatchers, watchers.json, watcher_lines.json |
| watchers | development-systems-designer | des-gods | a small set: one stat effect, the loot_bias size, a haggle and negotiation check bonus, one place_enemy option; monster drop tables per type | none (data) | design/, monsters.json |
| watchers | development-software-engineer | sw-gods-act | code that acts on loot_bias, stat, place_enemy and the haggle bonus; drop tables by type (items 3 and 19); expose the negotiation bonus as one value | des-gods, sw-hobb-rumor | DDWatchers, DDWatchersAll, DDLoot, DDGameStore_Haggle, DDRules |
| watchers | development-software-engineer | sw-shop-key | the "sells low" deed, and max_per_night set to 1 (item 11) | sw-gods-act | DDGameStore_Haggle, watchers.json |
| watchers | development-software-engineer | sw-morning-words | gift line and quiet mornings (item 13); also use the Wait length on the judge side (item 8) | sw-shop-key, plus sw-wait-floor finished (it touches DDMenuShop near line 600) | DDWatchers, DDMenuShop (around line 600 only) |
| watchers | development-software-engineer | sw-night-resume | save GMorning and GRumourTurn, and resume an unfinished night (item 10) | sw-morning-words | DDWatchers, DDGameStore save fields |
| combat | development-systems-designer | des-flee | the flee XP number; what "cannot act" covers; how the position is held | none | design/ |
| combat | development-software-engineer | sw-flee | flee with free attacks, failure, XP and the log line (item 1) | des-flee | DDCombat, DDSceneCreature |
| combat | development-software-engineer | sw-hold | fixed position in combat; floating "hit" (items 2 and 14) | sw-flee | DDDemoCharacter, DDCombat |
| talk | development-narrative-designer | nar-monster-lines | voice, preferences and negotiation lines for mon_1 to mon_3 (item 4) | none (data) | talk_rules.json or a new monster-lines file |
| talk | development-systems-designer | des-negotiate | the formula: level, CHA, WIS, INT, gifts, preferences, the severity scale, trade prices | none | design/ |
| talk | development-software-engineer | sw-monster-talk | per-type lines, the formula, trade for loot, and reading the god bonus value (item 5) | nar-monster-lines, des-negotiate, sw-gods-act (for the bonus value only) | DDTalk, DDTalker |
| look (running) | development-software-engineer | sw-look-2, then sw-look-3 | as in the lane, including the e08 key (item 15) | already in hand | DDSearch, DDDoors |
| look | development-narrative-designer | nar-hid-lines | real lines for hid_17 to hid_20 (item 16) | none; merge after sw-look-3 | hidden.json |
| look | development-qa-tester | qa-look-2 | as queued | sw-look-3 | none |
| ship | development-software-engineer | ship-code | guard the debug buttons and DDLogTalkerFrame with `#if !UE_BUILD_SHIPPING`; Esc closes the death page (item 18) | none; short, run first | DDMenu (1034-1038), DDDemoHUD (471-528) |
| ship | development-software-engineer | ship-package | packaged PC build and a cold start (item 20) | every code lane finished | none (it is the build) |
| ship | development-qa-tester | qa-final-win | warrior, mage and thief by hand to the descent with earned gold, in the packaged build; one run through allied standing (item 21) | ship-package | none |

Five test runs can each cover several jobs at once:

- **QA run A,** after the combat and talk lanes: one new warrior fights a crawler, flees golems, and negotiates with a wraith. That covers items 1, 2, 4, 5 and 14.
- **QA run B,** after the finish and watchers lanes: rest in the dungeon (fatigue, ambush), die and Wait, read the morning page (the days away, the gift), heal at the healer, make and restore a backup, then quit during a morning and reload. That covers items 6 to 13 and 17.
- **qa-look-2** covers items 15 and 16.
- **qa-final-win** covers item 21, and through it items 18 and 20 and the purse check.
- **Run alongside:** the checks on the Figure's errands and the purse slot can be done by any reader now.

## Patterns

- **One sign of a missing feature, two different causes.** A reader saying "no" meant either the feature truly was not built (flee, fatigue, god actions) or it was in a file the reader was not given (ambush, hotbar, help, placement). Split scopes create false gaps that look exactly like real ones. Shared sources create false agreement, as the CTP points out. These are opposite errors with the same root: what a reader concludes follows from what it was given to read. That is an inference, and it fits every conflict I checked.
- **The stale record.** The work order said flee works, and the code has none. Records written from status notes drift away from the code. The Producer's check corrected them from the code. That is observed.
- **Tests that prove a mechanism but not the game.** The chest that opened while 95 metres wide, the toll fought with healing on every swing, the win with setup gold. Each passes its own check and says nothing about a player's run. Inferred, and it repeats.

## Questions I asked

- **Who benefits from this?** Who benefits from having fought-toll scripts that heal the hero? The test's author, not the lead. That led to the earned-gold test in item 21.
- **What is the evidence?** Asked of every "No". It turned up five false gaps (section 3 below).
- **Where are the bottlenecks?** Not dependencies: the single build and DDWatchers/DDMenuShop, which three queued jobs share. That shaped the lanes.
- **What would happen if we did nothing?** About fatigue: the CTP calls it the cleanest cut. Not building it leaves a GDD system missing, and cutting it is the lead's call on scope, so a minimal version is cheaper than asking.
- **Why is this a problem?** About XP per creature versus per group: it changes numbers, not whether the game plays. It found nothing worth a job.

## What I looked into

- No helpers ran (this run has no Bash) and I ran no new searches.
- Mission 4's web sources back the shape of the final test. Confidence medium; these are mission 4's links and I did not re-check them:
  - Bugnet's demo checklist: clean stop, no debug features in the build, saving works.
  - GameCloud: a cold install.
  - Multiverse: 1,100 passing tests alongside a failed playtest.

## 3. What the fact-finders said that I think is wrong or does not matter

- **Wrong:** mission 3's "traps, chests and hidden entries have no placed entry." It looked only in dungeon_layout; DDTraps and DDChest place them from their own files (mission 6b). Hidden entries are found by lookup, which is how searching works.
- **Wrong:** missions 2a and 6a's "DDAmbush::Begin has no caller." DDMenuShop 977-983 calls it.
- **Wrong, because of scope:** hotbar and help "no" (2a); creation and help "no" (6b); floating text "no" (6b; "miss" and numbers exist); condition not shown (6a; HUD 377).
- **Wrong:** mission 2a's "the toll uses Charisma." The live toll is by standing in DDDemoDirector 787-825. TollFor in DDRules 1678-1682 looks like dead code; worth deleting so nobody "fixes" the wrong one.
- **Does not matter:** the inn-gold "conflict." The cost is 0 in data, and the full heal is the lead's rule from Dec 23.
- **Does not matter much:** XP paid per creature rather than per group. The total for a group is the same. It is a number to tune, not a missing system.
- **Stale:** the CTP conflict "flee works per the work order." The work order was wrong; flee is item 1.
- **Unverified, not wrong yet:** "Mysterious Figure: NO." The quest code was not in that reader's files. Check before building.
- **Does not matter:** "locked/stuck doors not enforced" (DGS 913). They work in tests (Producer check); that line is probably a second path.
- **I would not follow:** the CTP's leaning toward cutting fatigue. A cut changes scope, and a minimal version is about one engineer job.

## 4. The question nobody has asked

**Has anyone ever run the build the lead will actually play: packaged, shipping, with no API key and no debug code?** Every test so far ran in the editor, where DDTestInput and the debug paths exist and where scripts move and heal the hero. In a shipping build those are compiled out. Mission 6b says the god actions run only on the judge path, while the stand-in AssessOne lacks alignment and linked-NPC terms. So nobody knows whether, with no key, a by-hand play ever moves a watcher across a band and makes something visible change. That is the GDD's one "Wow" system. If the packaged build cannot start cleanly, or the stand-in never moves a watcher in twenty minutes of honest play, every item above can pass and the demo still does not play as the GDD describes it. That is why ship-package is a lane of its own and not an afterthought, and why qa-final-win should note which watchers changed band.

## Questions for the developer

None need the lead. The team decides under the lead-team-decides note. One is for the Producer: is a packaged PC build part of "done"? I have assumed yes, because the GDD's Software Engineer row lists packaged PC builds as an output.

## Proposals

- **PROPOSAL:** lanes own files, not topics, and builds go one at a time with a token.
  - *Alternative:* keep the topic lanes as they are, accept the conflicts, and run a merge job after each round.
  - Does not change constraints.
- **PROPOSAL:** move sw-hobb-rumor and sw-morning-words from the finish lane to a watchers lane, so that the finish lane only edits the store and town files.
  - Does not change constraints.
- **PROPOSAL:** keep fatigue in, in its minimal version, and do not cut it.
  - Cutting it would change scope and need the lead.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: confirm whether a packaged PC build counts as "done". I assumed yes (GDD, Software Engineer row).
- Producer: re-home sw-hobb-rumor and sw-morning-words into a watchers lane, and add the build-token rule to the lane files. Proposals only.
- Producer: delete or mark TollFor (DDRules 1678-1682) as dead code once someone confirms nothing calls it.
- FACT-FINDERS: reader squad - Read the Mysterious Figure's quest and errand code (DDTalk, DDTalker, figure_ore_lift_quest.json and anything that reads it) and say whether errands are given, tracked and rewarded in play. Mission 6b said "No" from files that lacked this code, and we must not build something that already exists, or miss something that doesn't.
- FACT-FINDERS: reader squad - Check whether anything calls DDRules TollFor (1678-1682), and how the 100-gold barracks purse is placed (DDDemoDirector near line 441, against dungeon_layout.json). The earned-gold win depends on that purse, and mission 4 found no layout slot for it.
- FACT-FINDERS: research team - What does a clean packaged Unreal shipping build need for a small C++ project with a content plugin: cook settings, things that are compiled out, common first-run failures? Nobody on the crew has packaged this project, and the final test depends on it.
