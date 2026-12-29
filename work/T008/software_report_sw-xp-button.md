version: 0.1 (partial)
task: T008
piece: classes
author role: development-software-engineer
status: blocked (context budget ran out before build and test)
inputs read: work/T008/briefs/T008-sw-xp-button.md; work/T008/software_report_sw-second-class-2.md; rules.json (class, level, inn sections); DDRules.cpp l.1425-1555; DDGameStore_Play.cpp l.36-55, 580-866, 925-971, 1000-1031; DDMenuPack.cpp l.155-284; temp notes for T008.
evidence label: STATIC (inspection and one edit only). Nothing built, run or tested in this job.

## What was done

1. **Dev XP button (part 1), written, not built.**
   - File: `Source/DelveDeeperTest/DDMenuPack.cpp`, inside `DDMenuPages::Character`, placed right after `const FString CharId = Ch.Id;` and before the "Take <class>" choices. The brief named DDMenu.cpp; the Character page is built in DDMenuPack.cpp, so the button is here.
   - Wrapped in `#if !UE_BUILD_SHIPPING`.
   - Label "DEV: max XP to earning class". Enabled when the hero holds at least one class; otherwise the reason "No class held." shows.
   - Calls `UDDGameStore::AddXp(CharId, 100000)`. The GDD cap in `XpAfterGain` cuts the gain at `XpCap(level)` (one point below the next level's threshold). AddXp changes only the selected class, and it never reduces held XP. The level is not granted here; it still comes from a successful rest.
   - Read-only check: AddXp signature is `int32 AddXp(const FString&, int32)` (DDGameStore.h l.157), matching the call.

## Not done (open)

2. **MissPct mismatch on the Character page (DDMenuPack.cpp, near l.270-272), NOT mended.** It uses `SelLevel` and Str only. The store's melee rule (`ResolvePlayerSwing`) takes the best of each held class's own attack stat and level. The display should follow the store rule. Mend next job.
3. **Leveling test script (part 2), NOT written.** Planned file: `Tests/dd_leveling_two_class.py` (new file; do not rewrite `dd_moves.py`). It needs: a new human neutral hero that takes Thief or Mage; inn rests with the class choice made at each rest; the dev button; several levels in each class. Inn cost is 0 gold in rules.json, so no gold is needed.
4. **Per-level table (part 3), NOT produced.** Needed columns: each class's XP and level, combined XP, max HP, max mana, melee bonus, spell bonus, weapons and armour allowed, spells castable, skill points.
5. **Build, editor run and log check, NOT RUN.** Next job: `orchestration/unreal_build.sh` (background), then `orchestration/unreal_test.sh <script>.py`, then `python3 -I orchestration/editor_log.py`.
6. **GDD rule verdicts, not yet tested in the editor.** Read-only (STATIC) judgement so far:
   - Cap math: XpCap(1) = 499, matching the GDD example. Right.
   - Pending level and rest-gated level-up: `PendingLevels` at XP 499 on level 1 gives one pending level, applied on rest only. Right.
   - Only the selected class levels (`ApplyPendingLevels`); one skill point per level. Right.
   - Max HP and max mana use the highest value over held classes (`MaxHpOf`, `MaxManaOf`). Right, not summed.
   - Melee and spell bonus use best-held (`BestClassValue`, `ResolvePlayerSwing`). Right.
   - MissPct display (item 2). Wrong, not yet mended.
   - Cap lift on inn rest (`lifts_xp_cap` in rules.json): read in rules, but the rest code path (`DDGameStore_World.cpp`) was not read this job. Unverified.
   - Rest-page class choice (`AddXpClassButtons`, DDMenuShop.cpp l.626-690): not read this job. Unverified with two classes.

## Team questions (not decided here)

- Which level notice, negotiation, ambush and healer price should use when a hero holds several classes: the GDD does not say. The earlier job's `BestHeldLevel` choice is labelled PROPOSAL.
- The class requirement numbers (Thief Dex 12, Mage Int 12) need the Systems Designer to confirm.
- The level-9 cap uses `xp_need[10] = 20000`, the 11th value kept only for the cap. Confirm with the Systems Designer.

## Evidence

- STATIC: DDMenuPack.cpp edit (one Edit, applied; checked by reading the signature).
- NOT RUN: compile, editor test, editor log, screenshots.

## ISSUES

- Build and test of the dev button and the leveling test are still to do. Owner: next development-software-engineer job on piece `classes`.
- MissPct mismatch to mend (item 2). Owner: same.
- FACT-FINDERS: Systems Analyst - Mixed-class level for notice, negotiation, ambush and healer (BestHeldLevel is PROPOSAL, GDD silent); needed before the leveling table is judged, because the table shows the hero's level.
- FACT-FINDERS: Systems Designer (via Producer) - confirm Thief Dex 12 and Mage Int 12 requirements, and the level-9 cap using xp_need[10] = 20000.

OUTPUTS: work/T008/software_report_sw-xp-button.md; Source/DelveDeeperTest/DDMenuPack.cpp (edited, not built)
STATUS: blocked
ISSUES: see the list above.
REVIEW: not requested.
