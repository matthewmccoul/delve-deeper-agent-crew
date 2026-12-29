version: v0.1 (partial, not finished)
task: T008
piece: sw-monster-talk (negotiate)
author role: development-software-engineer
status: blocked (working room used up before the build; nothing compiled or tested)
inputs read: work/T008/briefs/T008-sw-monster-talk.md; demo_done_list.md; work/T008/design/negotiate-rules.md (v1); work/T008/design/monster_lines.json; game DDTalk.h, DDTalk.cpp (parts), talk_rules.json, DDTalker.h/.cpp (earlier read), DDGameStore.h, DDGameTypes.h, DDSeer.h
evidence label: STATIC (edits written; reading only). Nothing built, nothing run.

## Done (STATIC, not compiled)
- DDTalk.h: EDDTalkChoice::Trade added (value 5, "trade"). FDDTalkResult gained bBadFail, GoldPaid, GivenItemId.
- talk_rules.json (game Data): negotiate_v2 keys: inclined and disinclined lists per group, incline_term 10, bad_margin 25, bad_mult 2, trade_stage_pay [0,60,80,90,100], trade_taste {liked 150, disliked 50, other 100}, trade_xp 5.
- DDTalk.cpp:
  - FTalkNumbers reads the v2 keys (ReadChoiceLists, Numbers()).
  - InclineOf(Group, Choice): +10 inclined, -10 disinclined; applied to the rolled Chance (peace, dungeon, loot) and to the buy/trade price (TalkOffer).
  - ChoiceName returns "trade" for Trade.
  - KilledByHero and HasTradeItem helpers.
  - TalkCan: Trade pre-checks (killed_by_you, nothing_to_trade, nothing_to_sell).
  - TalkDo gift rule fixed: a liked gift always counts (bCounts = bLiked || value >= bar). Gold now counts when liked (gold category is "gold" for a null gift). This is the golem-gold fix.
- monster_lines.json was copied into the game Data folder by hand (Write tool). Byte equality with the crew file is NOT verified (cp was refused).

## Not done (NOT RUN / not written)
1. TalkDo severity: margin test (Roll - Chance > bad_margin gives `_no_bad`, bBadFail, cost x2). Not written.
2. offended:bandit only on a bad failure. Not written.
3. TalkTrade (W/P rules, GoldPaid, GivenItemId, XP once via PayOnce("trade"), trade / trade_short / trade_plus_gold). Not written. DDGameStore.h/.cpp declaration not written.
4. DDTalker: six subjects, clamp 0..5 (still 0..4 in MonsterTalk), pick-list for gift (pack items and gold) and trade, monster_lines.json wiring, readable hint names (map from HintKind, not the raw HintId), TalkReasonText keys nothing_to_trade / killed_by_you / hunting. Not written.
5. negotiate-rules.md is still v1. Not updated to v2.
6. Build: NOT RUN. Compile status of the edits above is unknown. DLL timestamp not checked. Editor log not read. No test run.

## Consequence for the done-list
Items 5 and 6 are NOT done. Trade cannot be reached from the talk box yet, and the gift choice is still the first pack item (FirstPackItem), so the golem still cannot be pleased by a gold gift through the UI.

## Risk
The edits to DDTalk.h and DDTalk.cpp have never been compiled. Build before anyone relies on them. A compile error here would break the shared build.

## Next steps (for the next agent on this piece)
Finish items 1 to 5 above in this order: TalkDo severity and bandit rule; TalkTrade; DDTalker wiring; then one background build (orchestration/unreal_build.sh, timeout 4500000), check the DLL timestamp, read editor_log.py; then write negotiate-rules.md v2 and an updated report.

FACT-FINDERS lines are in ISSUES.

STATUS: blocked
OUTPUTS: work/T008/software_report_sw-monster-talk.md; game edits in /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDTalk.h and DDTalk.cpp; /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/talk_rules.json and monster_lines.json
ISSUES:
- Owner: next sw-monster-talk agent. Finish the Not-done list above, then build once. Items 5 and 6 of the done-list stay open.
- Owner: Producer. The working room for this brief (about 45k) ran out before the TalkDo severity, TalkTrade and DDTalker work. Either re-issue the brief in smaller pieces or give a new room.
- FACT-FINDERS: development-systems-analyst - Trade balance: is the trade worth (sell price x stage pay x taste) too generous or too harsh against the shop's buy price? Needed before playtest.
- FACT-FINDERS: research - Inclination names and the player-facing text (inclined_text, tastes_text) for each group: Narrative must write them, but the team needs to pick which choice each group leans to. Current picks are in talk_rules.json (PROPOSAL).
- FACT-FINDERS: development-systems-analyst - Gold gift amount: the gift gold is GiftBar[stage]. Is that the right amount for the pick list, or should the hero choose the amount?
- FACT-FINDERS: development-systems-analyst - Hint display names: is the map (hidden to "a hidden spot", boss to "the boss's descent", body to "a body", ore_lift to "the ore lift", chest to "a chest", monster to "a creature", standings to "a standing" / "the bandits") acceptable, or should the Narrative Designer write them?
