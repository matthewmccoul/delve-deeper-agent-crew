version: sw-fetch-2 v1
task: T008
author role: development-software-engineer (Software Engineer, Delve Deeper crew)
piece: day
status: needs-revision (game fix built; test not yet passing; creation-page Begin unresolved; test step 6 mended but not rerun)
inputs read: work/T008/briefs/T008-sw-fetch-2.md; temp_notes/t008-test-scripts.md and other T008 notes; work/T008/software_report_sw-fetch.md; DDMenuShop.cpp (BuildDeath); DDGameStore_World.cpp; DDGameStore_Play.cpp; DDMenuCreate.cpp; DDMenu.cpp; DDRules.cpp; rules.json; words.json; Tests/dd_moves.py; Tests/t008_healer_wait_test.py; run 4 results and editor log.
evidence labels: BUILD = EXECUTED; TEST steps = EXECUTED; reasoning on Begin = STATIC/SIMULATED.

## What changed (this job)
1. Source/DelveDeeperTest/DDMenuShop.cpp, BuildDeath (about lines 695-865): when the body is not Lying (it waits at the healer with no fee), the page keeps the "waits at the healer" line and now shows the living-hero list ("take up another living hero") and the "New character" button. Switch to a living hero does not send anybody to fetch the body (SwitchCharacter only; ChooseSwitch is called only while the body is Lying). Wait is still shown only when the body lies. Cosmetic indentation at about line 801 left as it was (deferred).
2. Plugins/DelveDeeperContent/Content/Data/words.json: added `ui.death.at_healer_pick` and `ui.death.healer_none` after `ui.death.at_healer`.
3. Tests/t008_healer_wait_test.py: written. Step 6 check mended in this context to a case-insensitive Town test (`"TOWN" in str(place_of(brann)).upper()`). NOT RERUN after this edit.

## Build
- work/unreal_logs/build_20261225T215526Z.log: DDMenuShop.cpp compiled, Succeeded.
- work/unreal_logs/build_20261225T215631Z.log: "Target is up to date", 0 actions, Result: Succeeded, EXIT=0. (Build result read from the log's Result line.)

## Test results (run 4, folder work/unreal_logs/shots/test_t008_healer_wait_test_20261225T231021Z/, log work/unreal_logs/test_t008_healer_wait_test_20261225T231021Z.log, results Saved/Screenshots/T008/t008_healer_wait_test_results.txt, 25 rows, wrapper EXIT=0)
PASS (EXECUTED):
- Lone hero Brann (warrior), no other living hero, no gold.
- Dies in dungeon; body LYING at Dungeon.
- Wait: body HOME at Town; Brann still hp=0 (nobody else fetched it).
- Death page at healer: body waits at healer; Brann still dead.
- Creation page opened (open=True, page=creation) per test hook.
- Pages closed before placing (open=False); travel to TownLevel done after close (see Issues: world pauses while a page is open).
- New hero Cole (c2) active in town; gold 20.
- Talk to healer "Bring back a body": body removed, Brann hp 13 in Town; new hero gold 20 -> 10, paid 10; Brann gold 0.
FAIL (EXECUTED):
- "4 new character from the page": Begin button stayed off. Editor log line 7668: `dd.click: no button 'Begin'` at 23:11:19, after the clicks for name (Cole), Neutral, Warrior and eight "+" presses were logged. The fallback (store new_character, close, place) was used, so this row is not a page success.
- "6 first hero lives": test bug (case-sensitive check against "<DDPlace.TOWN: 0>"). Brann was alive (hp 13) in Town. Mended (see above); not rerun.

## Begin not enabled: analysis (STATIC)
- Rules by reading: warrior req str 12 and align good/neutral (rules.json); human start_min 6, start_max 15; creation_points 27; PointBuyLegal (DDRules.cpp 1259-1274) with 8 points spent (14 - 6) gives 8 <= 27 and all values inside 6..15. So if the Strength presses and Neutral took, Begin should be on.
- Unconfirmed causes: (a) the "+" click may have hit a different stat's "+" (dd.click matches the first "+"); (b) the Neutral or Warrior click may not have set the field; (c) the name typed may not have stuck (earlier dd.type logs show it changes). Pictures do not show Slate pages (creation_page_filled.png shows only the HUD), so the page state cannot be seen from a picture.
- Not resolved. No game code was changed for it.

## Gap table (this job, brief goal)
- Body waits at healer with no fee, nobody sent: implemented in game code (BuildDeath), EXECUTED steps 0-3 pass.
- Living-hero option and new-character option on that page: code built; on-page buttons NOT verified in-game (the test used the hook, not the buttons).
- Healer takes fee from the hero standing there: EXECUTED PASS (run 4).
- New character from the page gets gold: 20 in the game (rules.json "gold": 20; DDRules.h StartGold 20), not the 10 in the brief. Recorded as the real value.
- Lone hero first survives: EXECUTED PASS after the test mend (not rerun).

## NOT RUN
- Rerun of the mended test (step 6 check) after the case-sensitive fix.
- On-page Begin and on-page living-hero buttons: clicked by the test only; their visible result not verified.
- Screenshots of Slate menus (none show pages).

## Issues (owner)
1. Brief says the new character gets 10 gold; game StartGold is 20 (DDRules.h line 114, rules.json). Lead/Systems Designer to say which is meant. Test records the real value.
2. Creation page Begin stays disabled after the test's clicks (cause unconfirmed; see analysis). Owner: Software Engineer (next pass) with a check of which "+" dd.click hits.
3. DDMenu.cpp (about 325-340) pauses the world while any page is open, so game-world travel timers stall until the page closes. Design question for the Systems Designer / Producer: should a death page or creation page pause the world at all?
4. Screenshots do not capture Slate menus; a capture question for QA/Producer.
5. Concurrent edit: one Edit to DDMenuShop.cpp failed "File content has changed since it was last read" (another agent changed the file). Re-read before any further edit. Owner: whoever else is editing DDMenuShop.cpp.
6. Not mine, not assessed: editor log warnings "DDEVENT minimap footprints overlap at 5,2 (foreman_office, puzzle_clue_site)" and "at 6,4 (smelter_hall, puzzle_controls_site)"; LogCharacterMovement "Max iterations 8 hit" for DDDemoCharacter_0. Owner: World Designer / Software Engineer (assess next).
7. Earlier items (appear resolved): DDViewArms.cpp:314 private IsTownWorld (owner sw-hand-cold-3); DDChest.h compile breakage (chest agent). Not touched by me.
8. Not mine: DDChest.h/.cpp, DDMenuShop.cpp concurrent changes, DDBodies.cpp, DDViewArms.cpp: reported only.

FACT-FINDERS: research - Is the 10-gold figure in the brief a rule the design owns (StartGold is 20 in rules.json)? Needed before the test's gold check is set.
FACT-FINDERS: Systems Analyst - Why would a creation page's Begin stay disabled after Name/Neutral/Warrior and 8 "+" clicks logged as OK? Need a way to read the page's form state from a test hook.

STATUS: needs-revision
OUTPUTS: work/T008/software_report_sw-fetch-2.md; Source/DelveDeeperTest/DDMenuShop.cpp; Plugins/DelveDeeperContent/Content/Data/words.json; Tests/t008_healer_wait_test.py; work/unreal_logs/test_t008_healer_wait_test_20261225T231021Z.log; work/unreal_logs/shots/test_t008_healer_wait_test_20261225T231021Z/
ISSUES: see the numbered list above. Open: creation-page Begin (Software Engineer); mended test not rerun (Software Engineer); 10 vs 20 gold (Systems Designer / Producer); world pause while pages open (Systems Designer / Producer); on-page buttons not verified in-game (QA Tester).
