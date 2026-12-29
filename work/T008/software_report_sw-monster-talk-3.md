version: 0.1
task: T008
piece: negotiate (job sw-monster-talk-3)
author role: development-software-engineer
status: blocked (context budget ran out before any edit or build)
inputs read: work/T008/briefs/T008-sw-monster-talk-3.md; work/T008/fact_finding/sw-monster-talk.3-analyst.md; work/T008/fact_finding/sw-monster-talk.4-analyst.md; work/T008/software_report_sw-monster-talk.md (lines 8-45); work/T008/design/monster_lines.json (lines 1-60); work/T008/design/bandit_trade_lines.json; game DDTalker.h (full), DDTalker.cpp (lines 1-60, 150-601), DDTalk.h (full), DDGameStore.h (415-460), DDTalk.cpp (20-170, 340-689)
evidence label: STATIC (inspection only). Nothing compiled, nothing run.

# 1. Result

No code was changed in this run. No build and no test were run. The Trade choice, the pick list, the word wiring and the readable hint names are NOT done. This run ran out of context while reading. I stopped rather than leave DDTalker.cpp half-edited, because a half-edit would break the shared build.

# 2. What is already in the game (STATIC, read this run)

- `DDTalk.h:19`: EDDTalkChoice includes `Trade` (UMETA "trade").
- `DDGameStore.h:421-423`: TalkDo(CharacterId, Group, Choice, FName GiftItem, int32 GiftGold) and TalkTrade(CharacterId, Group, FName PackItem) are declared.
- `DDTalk.cpp:452-454`: TalkDo routes Trade to TalkTrade.
- `DDTalk.cpp:430-438`: TalkCan has the Trade pre-checks (killed_by_you, nothing_to_trade, nothing_to_sell).
- `DDTalk.cpp:508-523`: the gift counts rule is in place: `(Gift && bLiked) || (Gift ? Gift->Price : GiftGold) >= N.GiftBar[Stage]`. The fact-finder's bug at line 516 is fixed in this file. The earlier report that called it unfixed is out of date.
- `DDTalk.cpp:591`: `offended:bandit` is added on bad failures only.
- `DDTalk.cpp:616-689`: TalkTrade is implemented. It prices by Sell x PayPct x Taste, computes Owed = Price - Worth, returns `trade_short` when Owed > gold, does the swap with rollback when the pack is full, pays once with PayOnce("trade"), and sets LineKind "trade".
- `DDTalker.cpp:162-181` ConfigureMonster: 5 hard-coded labels, no Trade subject yet.
- `DDTalker.cpp:442`: `Clamp(Index, 0, 4)`. Must become 0..5 when Trade is added.
- `DDTalker.cpp:456-466`: the gift still uses `Store->FirstPackItem(Who)`. No pick list yet.
- `DDTalker.cpp:513-518`: the hint line prints the raw `Did.HintId`. Not yet readable.
- `DDTalker.cpp:519-558`: the fallback Said strings. monster_lines.json is not read yet.
- `DDTalker.cpp:414-428` TalkReasonText: no keys for nothing_to_trade, killed_by_you, or the gold-short answer yet.
- `DDTalk.cpp:545-564` AskDungeon: no place-only filter yet (`bHasPlace`).

# 3. Remaining work (the next run should start here)

1. DDTalk.cpp, AskDungeon (about line 547): keep only things with a place (drop god_standing and faction_standing). Wait for the Systems Designer's answer on which kinds a monster may point at (talk-rules.md:58 says room, monster area, secret door). Build the readable name in the same place: "Hidden spot", "Boss's descent", "Ore lift", "Chest"; for a monster use `groups[<kind>].name`; for a body use "<hero name>'s body", or "A body" if the name is unknown. No articles.
2. DDTalker.cpp, ConfigureMonster: add the Trade subject as a 6th label, taken from monster_lines.json `choice_labels.trade` ("Offer a trade"). Change the clamp at line 442 to 0..5.
3. DDTalker.cpp, gift and trade pick list: a short list of pack items, plus "Gold (N)" at GiftBar[stage] for gifts (N from talk_rules.json), greyed or refused with "not enough gold" when the purse is short. Replace the FirstPackItem call at 456-466. Pass GiftGold to TalkDo for the gold entry. For trades, list the pack items and call TalkTrade.
4. DDTalker.cpp, words: read monster_lines.json (`result[LineKind]`, `refuse[Why]`, `greeting[stage]`, `blanks`) and bandit_trade_lines.json (groups 'bandit' and 'bandit_boss'). Fill blanks from game state. Replace the fallback Said strings at 519-558. Add TalkReasonText keys for nothing_to_trade, killed_by_you and the gold-short answer. For bandit trades, use the bandit group's lines (`bandit` crew, `bandit_boss` boss). If a line is missing, fall back to the plain text.
5. Build once: `orchestration/unreal_build.sh` (background, timeout 4500000). Check that `Binaries/Win64/UnrealEditor-DelveDeeperTest.dll` is newer than the last edit. Check for C4458.
6. Test once: hero talks to a crawler (mon_1), sees its own words, gives a chosen gift, and trades. Use `orchestration/unreal_test.sh <script>.py` (short form) and `orchestration/unreal_shot.sh <label>`. Read the editor log with `python3 -I orchestration/editor_log.py`.

# 4. NOT RUN

- Build: NOT RUN (no edits made).
- Editor test, screenshots, editor log: NOT RUN.
- Copy check of monster_lines.json and bandit_trade_lines.json into the game Data folder: NOT RUN (byte equality not verified).

# 5. ISSUES

- Blocked on context budget, owner: Producer. Give the next development-software-engineer run this report and the list in section 3.
- Gating rule question, owner: Systems Designer. Does Trade reopen with a bandit after the hero kills a crew member? The bandit lines say the door stays open; the rule is not decided.
- Monster hint kinds for AskDungeon, owner: Systems Designer. Confirm which kinds a monster may point at (room, monster area, secret door).
- "Not enough gold for a gift" refusal line, owner: Narrative Designer. Only a plain fallback exists now.
- Boss name not set, owner: Narrative Designer. bandit_trade_lines.json uses no {boss_name}.

FACT-FINDERS: Systems Designer - confirm which kinds a monster may hint at in the AskDungeon answer (room, monster area, secret door?), and whether Trade reopens with the bandits after the hero kills a crew member. Both are needed before the hint filter and the bandit trade gate are final.

STATUS: blocked
OUTPUTS: work/T008/software_report_sw-monster-talk-3.md
ISSUES: see section 5 above (owners named). Blocked on context budget; no code changed in this run.
