# QA report: does Charisma help over many tries? (qa-charm-1)

piece: negotiate

- **Version:** 1
- **Task ID:** T008-qa-charm-1
- **Author role:** development-qa-tester (I did not write the talk code or the rules)
- **Status:** built. Every case passes.
- **Inputs read:** the brief `work/T008/briefs/T008-qa-charm-1.md`; `work/T008/design/talk-rules.md` (formula at line 47, buy at 59, worked examples at 94 and 100); `talk_rules.json` v4 (roll block, choices); `rules.json` (races, classes, charisma); `DDTalk.cpp` (TalkCan 475-479, TalkDo 485-645, TalkOffer 385-399, DebugSetTalkScore 749); `DDRules.cpp` (Mod, PointBuyLegal, SellPriceFor 1717); `DDGameStore_Play.cpp` NewCharacter 147-216; `DDGameStore_Haggle.cpp` 84; `Tests/dd_moves.py`; `Tests/t008_talk_core_test.py`. GDD sections: 02 Encounter Choices (Negotiate), Character Creation, 03 AI Architecture, 04 Technical Strategy.
- **Evidence:** EXECUTED. Run `test_t008_qa_charm_1_test_20261227T113338Z`, exit 0.
  - Results: `work/unreal_logs/shots/test_t008_qa_charm_1_test_20261227T113338Z/t008_qa_charm_1_test_results.txt`
  - Wrapper log: `work/unreal_logs/test_t008_qa_charm_1_test_20261227T113338Z.log`
  - Editor log: `work/unreal_logs/shots/test_t008_qa_charm_1_test_20261227T113338Z/editor.log`
  - Test script: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_qa_charm_1_test.py`

## Answer

Yes. Over 1,000 tries each, the hero with CHA 16 makes peace about twice as often as the hero with CHA 8, and the same holds when asking for loot. Every count lands within 3 standard deviations of the chance the rules give, and the game's own chance matched the rule chance on every try.

| Choice | Hero | Rule chance | Expected (±1 sd) | Count of 1,000 | Result |
|---|---|---|---|---|---|
| Ask for peace (threatening, score 30) | CHA 8 | 20% | 200 ± 12.6 | **175** (17.5%, −2.0 sd) | PASS |
| Ask for peace | CHA 16 | 40% | 400 ± 15.5 | **377** (37.7%, −1.5 sd) | PASS |
| Ask for loot (friendly, score 70) | CHA 8 | 25% | 250 ± 13.7 | **261** (26.1%, +0.8 sd) | PASS |
| Ask for loot | CHA 16 | 45% | 450 ± 15.7 | **440** (44.0%, −0.6 sd) | PASS |

Charm does better: peace 377 vs 175 (PASS); loot 440 vs 261 (PASS).

## How it was run (script only, no walking)

- **The two heroes.** Yeti warriors, level 1, neutral: STR 14, DEX 10, CON 10, INT 10, WIS 10, CHA 8 or CHA 16. Both were made through the real `new_character` point buy, and the stats were read back from the store. The CHA 16 hero spends 22 of the 27 points.
  - **Why yeti:** the brief asks for CHA 8 vs 16 "or the furthest apart the point buy allows". A human tops out at CHA 15 (start range 6-15). The yeti range is 8-16, so 8 vs 16 is exact.
  - The script also checked that the point buy refuses yeti CHA 17 and human CHA 16 (PASS: no character made). The call returns None rather than a reason, so the refusal is seen only as "no hero".
- **The group.** mine_wraith (`mon_3`). It has no incline either way on peace or loot, so the chance is Charisma plus the fixed terms only.
- **Setting the standing.** I used sw-talk-names' setter `debug_set_talk_score`; it was in the build. It ran before every try: score 30 (threatening) for peace, score 70 (friendly) for loot. Setting the score back to where it was reopens a choice that a failure closed, because `IsClosed` lifts the closure when the score is at least the closing score.
- **The rule chances.** From talk-rules.md line 47 and talk_rules.json v4: 35 + 5×mod(CHA) + 3×mod(WIS) + 2×mod(INT) + 2×(level−1) + stage term (threatening −10, friendly +10) − 15 for loot, clamped to 5-85.
  - CHA 8 is mod −1 and CHA 16 is mod +3. WIS and INT 10 add 0, and level 1 adds 0. There is no gift that day and no god bonus.
  - Peace: 35 − 5 − 10 = **20%** and 35 + 15 − 10 = **40%**.
  - Loot: 35 − 5 + 10 − 15 = **25%** and 35 + 15 + 10 − 15 = **45%**.
  - The game's `talk_can` returned exactly these chances on every try (one distinct value per hero), so god favour added nothing here.
- **Every roll checked.** For each try the script compared `roll <= chance` with the reported success. No mismatches (the `odd` list is empty in all four rows).
- **Loot needed twins.** The loot-once rule (talk_rules.json `loot_once_rule`, a PROPOSAL) lets a hero take a group's loot only once. After a success, `talk_can` correctly answered `loot_taken`; the script checked this. To reach 1,000 rolls, the script made a twin with identical stats after each success (stats read back and compared). That took 262 CHA 8 heroes and 441 CHA 16 heroes.
  - So the loot sample is "the same build", not literally the same two heroes. Every roll had the same inputs, so the counts are unaffected.
  - Side effect: about 700 test heroes in this run's save. This touches only the test save.
- **Screenshot.** I looked at `shot_06-40-13.png` from this run. TownLevel is in Play-in-Editor with hero "Twin394 Lv 1 Warrior" active, Day 1, 20 gold, and no popup.
  - The folder also holds `manual_t008_olddoor_e08_mid_06-38-17.png`, which I did not take. Another agent's `unreal_shot.sh` label landed in my run's folder.

## Trading and buying: does Charisma enter?

- **By the rules: no.** The roll formula is only used by peace, ask about the dungeon, and ask for loot. Buy and trade have `"roll": false`. talk_rules.json `buy.shop_adjustment` and talk-rules.md line 59 say "The charisma shop adjustment does not apply to groups." The trade worth formula has no Charisma term. So there was no count to make for trade or buy.
- **Observed (EXECUTED):** `talk_offer` gave both heroes the same item and price at every stage (1-4) for all four groups:
  - mon_1 knife: 2/2/2/1
  - mon_2 leather: 7/6/5/5
  - mon_3 cap: 2/2/2/2
  - bandits shield: 6/5/4/4
- **Static finding D-CHARM-1 (design finding, not a failure here):** Charisma can still leak into a group's buy price through the floor in the code.
  - In `DDTalk.cpp` TalkOffer, the price is the larger of a stage-factor price and `ShopPays = HagglePriceFor(R.SellPriceFor(Sell, Mod(cha)), true)`.
  - `SellPriceFor` (`DDRules.cpp:1717`) adds the charisma shop adjustment: 2% per mod, capped at ±10%.
  - The floor binds wherever the stage factor minus the incline is under about 100%. That is at allied for ore_golem and bandits (100 − 10 = 90%).
  - For those groups and that stage, a CHA 16 hero pays the floor price, which is about 8% higher than what a CHA 8 hero pays (+6% vs −2%), once the item's sell value is large enough to survive rounding (about 9 gold or more).
  - The demo items tested were too cheap to show it. Higher CHA would make buying from a group *dearer*, which goes against the rule text.
  - Separately, the rule says the floor is "the shop's current sell price for that item". The code uses what the shop *pays the hero* for that item (its buy-back price). Which one the rule means is for the Systems Designer to say.
  - Route: Systems Designer (what the floor is, and whether Charisma is kept out of it), then Software Engineer if the code must change. Both through the Producer. Not mended (brief: mend nothing).

## Cases

| case_id | spec_ref | preconditions | steps | expected | method |
|---|---|---|---|---|---|
| CH-01 | GDD Character Creation; rules.json races | new game | make yeti warriors CHA 8 and CHA 16, other stats equal; read back | both made, stats as asked | EXECUTED |
| CH-02 | rules.json point buy | new game | ask for yeti CHA 17 and human CHA 16 | both refused | EXECUTED |
| CH-03 | talk-rules.md l.47; talk_rules.json roll, ask_for_peace | CH-01; mon_3 | 1,000× set score 30, talk_can, talk_do peace, CHA 8 | game chance 20; count within 3 sd of 200 | EXECUTED |
| CH-04 | same | same | same, CHA 16 | game chance 40; count within 3 sd of 400 | EXECUTED |
| CH-05 | brief PASS line | CH-03, CH-04 | compare counts | CHA 16 > CHA 8 | EXECUTED |
| CH-06 | talk-rules.md l.47; ask_for_loot; loot_once_rule | CH-01; mon_3 | 1,000 rolls at score 70, twin hero after each success, CHA 8 | game chance 25; count within 3 sd of 250; loot_taken after a success | EXECUTED |
| CH-07 | same | same | same, CHA 16 | game chance 45; count within 3 sd of 450 | EXECUTED |
| CH-08 | brief PASS line | CH-06, CH-07 | compare counts | CHA 16 > CHA 8 | EXECUTED |
| CH-09 | talk_rules.json buy.shop_adjustment; talk-rules.md l.59 | CH-01 | talk_offer for 4 groups at stages 1-4, both heroes | same price for both | EXECUTED (prices) + STATIC (floor code) |

## Results

| case_id | build | result | label | log path | defect_id |
|---|---|---|---|---|---|
| CH-01 | editor DLL as of 2026-12-27 11:33Z | pass | EXECUTED | work/unreal_logs/shots/test_t008_qa_charm_1_test_20261227T113338Z/t008_qa_charm_1_test_results.txt | |
| CH-02 | same | pass | EXECUTED | same | |
| CH-03 | same | pass (175/1000) | EXECUTED | same | |
| CH-04 | same | pass (377/1000) | EXECUTED | same | |
| CH-05 | same | pass | EXECUTED | same | |
| CH-06 | same | pass (261/1000) | EXECUTED | same | |
| CH-07 | same | pass (440/1000) | EXECUTED | same | |
| CH-08 | same | pass | EXECUTED | same | |
| CH-09 | same | pass for the items tested; latent Charisma path in the floor | EXECUTED + STATIC | same; DDTalk.cpp TalkOffer, DDRules.cpp:1717 | D-CHARM-1 |

## Editor log

There were two warnings, and neither is new or about this piece:
- `LogD3D12RHI` reports TSR 16-bit VALU disabled on NVIDIA.
- `LogHttp` timed out on `generate_204` (×2).

There were no errors.

STATUS: built
OUTPUTS: Tests/t008_qa_charm_1_test.py (at /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/), work/T008/qa_report_qa-charm-1.md
ISSUES:
- D-CHARM-1 (Systems Designer, then Software Engineer, through the Producer): a group's buy-price floor in TalkOffer uses the shop's Charisma-adjusted buy-back price. talk-rules says Charisma does not apply. At allied for ore_golem and bandits, a higher-CHA hero could pay more once items are worth about 9 gold or more. The rule should also say whether the floor is the shop's selling price or its buy-back price.
- Note (Producer): a screenshot from another agent (`manual_t008_olddoor_e08_mid_*.png`) was saved into this run's folder. `unreal_shot.sh` files shots under whichever run is ACTIVE.
- Note (Software Engineer, low): `new_character` returns None on a refused point buy, with no reason. Tests can only see "no hero".
