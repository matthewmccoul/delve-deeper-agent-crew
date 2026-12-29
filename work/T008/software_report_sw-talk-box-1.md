version 1 | task T008 | author development-software-engineer | piece: negotiate (sw-talk-box-1) | status built, not tested | inputs: T008-sw-talk-box-1 brief, talk-rules.md 58, temp notes gdd-first / lead-team-decides / t008-debug-readout, DDTalk.h/.cpp, DDTalker.cpp | evidence: STATIC (code read) + EXECUTED (build only, logs below)
1. Item 1 (DDTalk.cpp): the seer hint keeps only things with a place (hidden, monster, boss, chest; ore_lift, body and standing kinds dropped), and HintNameOf gives a readable name ("a secret door", "the boss's room", "a chest", "a cave crawler area" etc.), carried in new FString HintName (DDTalk.h). DDTalker.cpp reads it: "They say: %s is %s, %s."
2. Item 2 (DDTalker.cpp): MonsterTalk clamps the choice to 0..5; Trade (5) offers the first pack item like GiveGift; Trade label "Offer a trade" added in ConfigureMonster.
3. Trade rule (DDTalk.cpp TalkCan): a monster group that the hero killed refuses trade ("killed_by_you"); bandits are exempt, and their Needs stays 1, so they trade at threatening or better.
4. Speech: LineKind "trade" says "They trade with you, and take your gold." when GoldPaid > 0, else "They trade with you."; too-little-gold reason "trade_short" added. Speech is hard-coded and rough.
5. Files changed: DDTalk.h, DDTalk.cpp, DDTalker.cpp (Source/DelveDeeperTest/). No file in work/T008/code/.
6. Build: unreal_build.sh logs build_20261227T093505Z.log (DDTalker.cpp compiled, Succeeded) and build_20261227T093137Z.log (DDTalk.cpp and DDTalker.cpp compiled, no error on their lines; the failure was MeleeMissPctOf in DDGameStore_Play.cpp and DDMenuPack.cpp, not mine). Later logs 095046Z and onward: Succeeded, "up to date".
7. C4458 check: no C4458 in any build log from 09:00 to 09:55 today.
8. NOT RUN: no test, no in-game check, no walk-through (per brief). Trade gold deduction and bandit re-trade are unverified in play.
9. ISSUES: (a) team to confirm chest counts as a room and hidden spot kind maps to "a secret door" (hidden spots are loose_stone, rubble_heap, floor_gap); (b) bandit "one of them is there to talk to" rests on the talk opening on a bandit creature, not checked separately; (c) trade speech is hard-coded and monster area names are hard-coded (monster_lines.json result.trade could replace later); (d) DDTalk.h HintId comment still lists body and ore_lift (cosmetic, not changed).
10. FACT-FINDERS: Systems Designer and Narrative Designer - confirm the hint wording, the chest/hidden kind choices and the trade speech, because a fixed wording now ships in the demo.

STATUS: built
OUTPUTS: work/T008/software_report_sw-talk-box-1.md; Source/DelveDeeperTest/DDTalk.h; Source/DelveDeeperTest/DDTalk.cpp; Source/DelveDeeperTest/DDTalker.cpp
ISSUES: see item 9 and 10 above; owner Producer to route the FACT-FINDERS line to Systems Designer and Narrative Designer.
