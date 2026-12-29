version: 0.1
task: T008
piece: negotiate (run label T008-sw-talk)
author role: development-software-engineer
status: blocked (partial; session ran out of working room before the talk code was written)
inputs read: work/T008/briefs/T008-sw-talk.md; work/T008/design/talk-rules.md (v4); work/T008/design/talk_rules.json (v4); project DDRules.h/.cpp (talk_pass lines); rules.json; DDGameTypes.h 370-434; DDGameStore.h 296-365; DDGameStore.cpp 525-590; DDGameStore_Play.cpp 960-1030; DDWatchers.cpp 320-360; watchers.json (bandits entry); project talk_rules.json (read in full)
evidence label: STATIC (inspection and file reads only). Nothing compiled, nothing run in Unreal.

## 1. What is done

1. **TalkPassChancePct removed (STATIC).**
   - `Source/DelveDeeperTest/DDRules.cpp`: the four `GetInt(Cha, TEXT("talk_pass_..."), T.ChaTalk...)` lines in the charisma block, and the `FDDRules::TalkPassChancePct` definition, are removed.
   - `Source/DelveDeeperTest/DDRules.h`: the `TalkPassChancePct` declaration and the `ChaTalkBasePct`, `ChaTalkPerModPct`, `ChaTalkMinPct`, `ChaTalkMaxPct` fields are removed.
   - `Plugins/DelveDeeperContent/Content/Data/rules.json`: the four `talk_pass_*` keys are removed from `charisma`. The shop and toll keys stay. The file parses (json.load ok).
   - Grep for other callers was done earlier and found none. Re-check with one Grep after the next build.
   - NOT RUN: compile.

2. **Talk rules data copied (STATIC, not byte-verified).**
   - `Plugins/DelveDeeperContent/Content/Data/talk_rules.json` was written with the Write tool. It was rebuilt from the design file after a context compaction, so it is NOT a byte-for-byte copy. Non-empty line count matches the design (241 each), and it was read back in full and matches the design visually. No byte comparison tool is available here. The Producer should have it re-copied from `work/T008/design/talk_rules.json` by a process that can do a byte copy, and checked with `cmp`.

## 2. What is NOT done (the brief's real work)

- `Source/DelveDeeperTest/DDTalk.h` and `DDTalk.cpp`: not created. This is the core of the piece: per-hero per-group score and stage, the five choice functions (ask for peace, give gift, ask about dungeon, buy, ask for loot) with possible/why-not, roll, score change, XP once per stage, and line kind; the gift from a real pack item; the day cap and one gift per group per day; closed options; loot once per hero per group; the test key or console command.
- Saved talk state: not added to `FDDCharacter` (`DDGameTypes.h` 393-434). Planned: a `TArray<FDDTalkState>` beside `Watchers` (line 429); save at `DDGameStore.cpp` ~534 beside `"watchers"`; load at ~583, with a missing field reading as the default. Bandit score to be read through `DDWatchers::FindState` / `EnsureState` so the watcher keeps one score.
- Creature notice gate: not written. Planned in `DDSceneCreature.cpp` (~90-95 mood and sight; ~253 `StartNotice`; ~568-577 sight roll) — a group at peace does not attack; when struck it is hostile again.
- Kill path: not changed. Planned in `DDGameStore_Play.cpp` `ResolveMonsterKill` (972-1005): when the group already gave up its loot, keep `AddXp` and the deed and the death mark; skip `RollDrops` (~986) and `DropOnGround`.
- Boss walk-away route (10:55 AM note): not removed. Lines to remove: `bandit_strings.csv` keys `bandit_boss_hostile_return_01`, `bandit_boss_gift_hostile_refused_01`, `bandit_boss_negotiate_unavailable_hostile_01` (check for others), and the "Talk to the boss" menu path in `DDDemoDirector.cpp` (~764, ~833). Nothing about a hero who turns back is to be promised.
- Build: none run. `orchestration/unreal_build.sh` not run; no editor log read.
- Test key or console command: not added.

## 3. Problems found (ISSUES for the Producer)

1. **Bandit group id mismatch.** The design's group key is `bandit_faction`. The real watcher id is `bandits` (`watchers.json` line 504). The talk code must map `bandit_faction` to `bandits`.
2. **Bandit start score conflict.** Talk design: bandit faction starts threatening (score 30). `watchers.json` `bandits.start_score` is 45 (neutral). The GDD says the bandits "begin threatening". Watchers config belongs to the watchers piece, so I did not change it. Decision needed: which start is right. Owner: Producer / Systems Designer.
3. **Stray key in `talk_rules.json`.** `groups.bandit_boss_standing_source = "bandit_faction"` is not in the design source. Remove or confirm.
4. **`talk_pass_roll` note is wrong.** Its note says `TalkPassChancePct` was "NOT found in the code copies searched". It existed in `DDRules.cpp` and `DDRules.h` and was removed in section 1. Correct the note.
5. **Brief says version 2; files are version 4.** The brief's item 5 says "follow version 2, sections 2 to 6". The current design files are v4 (`talk-rules.md`, `talk_rules.json`). I followed v4. Producer to confirm the brief intended v4.
6. **Unverified designer claims in `talk_rules.json`.** Its note says haggle, healer, races and doors were compared with version 2 on Dec 25 at 9:23 AM, and cites "Producer's settled choice 3", "Producer rule 5/6", "day-rules.md" and "GDD 271-272". I did not check any of these. Owner: Systems Designer.
7. **Level source for the talk roll.** Resolved from code: every search and notice caller uses `SelectedLevel(*Character)` (`DDGameStore_World.cpp` 849, 933, 965, 980, 609, 816; `DDGameStore_Play.cpp` 799, 872). The talk roll will use the same.
8. **Open design questions (from `talk-rules.md` section 9, unchanged):** kill XP after talk-loot (brief item 6 says XP still pays, drops do not; implemented as planned, confirm); a failed peace into hostile (PROPOSAL, kept); hostile gifts stop the creature only before the first blow (PROPOSAL); gift item value (shop `Price`, PROPOSAL) and gift category mapping (no category field on `FDDItem`; category goes in data keyed by item id; `items.json` not yet read); judging plus talk stacking (deferred); rest cycling; boss favor feeding the faction; walk-away route (removed per 10:55 note, open question stays with the Systems Designer). Approval is not recorded by me.
9. **Monster mapping.** `mon_1`, `mon_2`, `mon_3` to cave crawler, ore golem and mine wraith: not confirmed in code or data. Needs a read of `monsters.json` before the group table is final.

## 4. Next steps for whoever picks this up

1. Read `items.json` (category mapping) and `monsters.json` (mon_1..3 mapping), once each.
2. Add `FDDTalkState` and the saved array to `DDGameTypes.h` / `DDGameStore.cpp`.
3. Write `DDTalk.h` and `DDTalk.cpp` in pieces of at most 250 lines.
4. Wire the notice gate, kill path, walk-away removal and test key.
5. Build with `orchestration/unreal_build.sh` (background), read the output, run `python3 -I orchestration/editor_log.py`, and report EXECUTED only with the log path.

## 5. Ledger and evidence
- Ledger rows: `agent_design/tests/run_ledger.csv`, prefix `T008-sw-talk`.
- Evidence: STATIC only. No build, no test, no screenshot. Nothing here is tested. QA tests.
