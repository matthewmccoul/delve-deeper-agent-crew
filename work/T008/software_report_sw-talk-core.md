version: 1
task: T008
piece: negotiate (sw-talk-core)
author: development-software-engineer
status: blocked (partial; context ran out mid-piece)
inputs read: work/T008/briefs/T008-sw-talk-core.md; work/T008/software_report_negotiate.md; work/T008/design/talk-rules.md; DDGameTypes.h (talk structs); DDWatchers.h; DDGameStore.h/.cpp (save/load hook points); talk_rules.json; DDRules/DDGameStore helper signatures (from earlier reads)
evidence: STATIC (inspection and edits only). Nothing compiled, nothing run. No ledger row yet.

## Done
1. DDGameTypes.h: `FDDTalkClosure` and `FDDTalkState` (GroupId, Score=10, CapDay, CapScore, GiftDay, GiftTerm, Closed, XpPaid, HintsTold, bLootTaken). `FDDCharacter.Talk` (TArray<FDDTalkState>). Not compiled.
2. DDGameStore.cpp: `#include "DDTalk.h"`; save line `O->SetArrayField(TEXT("talk"), DDTalk::TalkToJson(C.Talk));` after the watchers save; load line `DDTalk::TalkFromJson(JArr(O, TEXT("talk")), C.Talk);` after the watchers load. A missing key loads as empty, so old saves get starting scores on first sight. Not compiled.
3. DDTalk.h (new, about 70 lines): `EDDTalkChoice` (five choices), `FDDTalkResult` (possible, why key, roll, chance, success, score before/after, XP, line kind, group), namespace `DDTalk` with `TalkToJson`, `TalkFromJson`, `MonsterStartScore = 10`.

## NOT DONE (the rest of the brief)
- **DDTalk.cpp does not exist.** `TalkToJson` and `TalkFromJson` are declared and called but not defined. A build now fails at link. Do NOT run `unreal_build.sh` until DDTalk.cpp exists.
- DDGameStore.h: the five UDDGameStore talk member declarations (near HobbStep, about line 326) are not added.
- Per-hero, per-group score and stage helpers; the day cap, closed options, gift rule, talk roll, the five choice functions, XP once per stage, loot once per hero per group.
- `dd.talk <choice> <group>` console command (pattern: DDTestInput.cpp about lines 396–408) with a `DDEVENT talk` line.
- Build, editor_log check, test script, yes/no evidence, save/load test.
- watchers.json bandit start score check (30 in talk_rules.json, 45 default in watchers.json; not confirmed).

## Design choices still open (ISSUES)
- Roll level source: SelectedLevel (private store member), so the talk functions must be UDDGameStore members.
- Gift category mapping (weapon = slot weapon; armor = armour slots; potion = Effect heal; magic = Effect mana/open_lock_once; key = con_key; gold). Designer to confirm.
- Buy item source: my proposal is a weighted pick from the group's drop table. Flag: needs designer approval.
- Hint source for ask_about_dungeon: no hint data file exists yet. Needs World/Narrative to supply.
- Peace failure at hostile: "attacks on sight" is PROPOSAL, not an approved rule.
- Gift uses the first giftable stack because the console command has only choice and group.
- Brief says version 2; the files are v4 and v4 was followed.

## Next steps for the next engineer
1. Write DDTalk.cpp in pieces of at most 250 lines (Write, then Edit): TalkToJson/TalkFromJson first, so the link error clears; then helpers; then the five choices.
2. Add the five declarations to DDGameStore.h (small Edit, re-read the lines first).
3. Add `dd.talk`, build in background, editor_log check, test, save and load.

## Ledger
No row written. Label prefix T008.

STATUS: blocked
OUTPUTS: Source/DelveDeeperTest/DDTalk.h; Source/DelveDeeperTest/DDGameTypes.h (talk structs); Source/DelveDeeperTest/DDGameStore.cpp (include, save, load); work/T008/software_report_sw-talk-core.md
ISSUES:
- Owner: Producer. The sw-talk-core piece ran out of working room before DDTalk.cpp, the store declarations and `dd.talk` were written. Next engineer should continue from "Next steps" above. Do not build before DDTalk.cpp exists.
- Owner: Producer, for the designer: gift category mapping, buy item source, hint source, peace-failure rule at hostile (see Design choices).
- FACT-FINDERS: none requested this run.
