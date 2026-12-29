Run folder: C:/src/Rep-One/fact_finders/reader_squad/runs/2026-12-27_04-27-AM_ET
2 readers assigned, 2 reader runs, $0.0470, 226 seconds
Biggest step, in tokens: Manager 36328, reader run 1 14013, reader run 2 17907

**When sw-gods-act-2 ended: 4:23 AM ET, Dec 27, 2026 (known).**
- The reply file's `written_at` is 2026-12-27T09:23:05Z, which is 4:23:05 AM Eastern (December is UTC-5). The job list gives the same time.
- The file name `20261227T082905Z` is the start, 3:29:05 AM ET. Its `duration_ms` (3,226,074, about 54 minutes) counted back from 09:23:05 UTC lands within 14 seconds of that name.
- Reported status: "built". The place_enemy path ran once; the kill, drop and removal paths were not run.
- Caution: the list's times do not match the file names for every run. sw-shop-key's file is 3:09 AM ET, but the list says 3:29 AM. For sw-gods-act-2 the two agree.

**Spec check: sections 2 to 4 against DDGodsAct.cpp and JudgeOne**

Coverage: both readers reached the last line of their assignments (spec 1–86, DDGodsAct.cpp 1–223, DDWatchers.cpp 1–1521). No re-tasking was needed. I opened the lines below to settle disagreements.

**Known**
1. **Day/4 and Day/3 are different rules, and the spec states both.**
   - Spec line 32 (section 3): stand-in check = `Checks[(Day / 4 + god_index) % 3]`.
   - Spec lines 77–78 (section 7): N is the enabled action count (4 for favour; 3 for disfavour until place_enemy is enabled). The fallback is `(Day / 3) % 3` "when no target is given."
   - Code, DDWatchers.cpp line 957: when the judge names no check, `Checks[(Day / 3) % 3]`. This is the fallback section 7 gives, so code and spec agree on it. The comment at 950–951 says the old rule was Day % 3.
   - The mismatch is inside the spec. Section 3 gives Day/4 with no fallback, and section 7 gives Day/3 for the fallback. The builder's note O-5 calls the fallback a bug against Day/4. That is a design choice, not a code error.
2. **PickPlaceNode does not skip the hero's node.** Spec line 27 requires it. DDGodsAct.cpp 114–140 takes the hero, but uses it only to read other gods' placed nodes (121–129). It then returns the first free of six (130–139). The builder confirms this is not built (D-5/O-1). Reader 1 wrote that the function "takes no hero position." The signature does take the hero, but the code never reads the hero's location, so the finding stands.
3. **No take-next on the place_enemy or gift paths.** Spec line 33 says to take the next action when one cannot be done. PickPlaceNode returns NAME_None when no node is free (139), and JudgeOne still logs and uses it (962–964). The gift path ignores PlaceGift's return value (line 923, per Reader 2).
4. **Section 7 is out of date on two points.**
   - Lines 75–76 say per-kind weight columns were "Not built in this pass." DDGodsAct.cpp has them: BandedMonster reads five band columns from drop_tables (Reader 1, lines 14–18 and 196–212). The builder says the same.
   - Lines 80–81 say place_enemy is deferred and "stays enabled: false." The builder says it is enabled and ran once in a test. I did not read watchers.json.
5. **Gates match section 3, and the bands are defined only in code.** Spec line 30 puts give_item on the favour list for bands 3–4 and place_enemy on the disfavour list for bands 0–1. The code matches: place_enemy gate `NewBand <= 1` (line 960), gift gate `NewBand >= 3` (line 923). The spec never defines the score-to-band map. The code does: `min(4, clamp(score, 0, 100) / 20)` (528–532, Reader 1).
6. **Stand-in amounts fit the clamps.** Spec line 34 gives ±5 loot, ±1 check, ±1 stat. The code clamps loot to ±10 (936–939), check to ±1 (949) and stat to ±1 (941–945).
7. **The game reads gods_act.json from its own data folder** (DDGodsAct.cpp line 39, per Reader 1), not from the spec's folder (spec line 7, per Reader 1). The builder's reply lists a denied Bash `cp` of gods_act.json into that data folder. It checked line counts (52 = 52) but not bytes. The game's copy is not confirmed to match the spec's table.
8. **Silent drop.** If BoostStat is empty, a stat_bonus action does nothing and logs nothing (941–945). The spec does not say what should happen.
9. **Loot bias may not reach gold and item chance.** Spec line 40 says loot_bias moves both. BandedMonster changes item weights only (Reader 1). JudgeOne sets LootBias (936–939), but where it is applied is outside every reader range.

**Likely, not confirmed**
- The builder's static claim that the stand-in and action rotations match section 3 ("4 entries per list"). If both lists have 4 enabled actions, section 7's N is 4 and agrees with section 3.
- The Day/3 fallback is probably rarely reached. The Anthropic mind always returns not-OK (Reader 2), and section 3 has the stand-in name a check. This is from code reading only.
- god_good, god_neutral and god_evil are Brannoc, Quill and Vauthe. Only code comments say so (DDGodsAct.cpp 165–179). The spec never names the ids.
- A non-active hero's placed node is not cleared at day advance (builder's O-3).

**Nobody could find out (from this check)**
- Where the stand-in chooses the check and action, and whether it takes the next action. StandInAnswer and AssessOne are used by the code but sit outside every reader range. Reader 1 guesses DDWatchersAll, which was not assigned.
- The contents of watchers.json (action lists, enabled flags, and the stat_bonus entries spec line 35 requires) and of gods_act.json.
- The spec's Checks list and its order. No report quoted it, and the order sets the rotation. The code's order is haggling, negotiation, searching (DDWatchers 948).
- Whether a placed creature persists across reload (spec section 7 open item). The builder says the spec has a one-placement-per-night cap. Spec lines 25–36 and Reader 1's findings do not mention one.
- Kill drops, placed-creature drops and drop counts. The builder says none were run.

**For the brief**
- Decide: the fallback rotation (Day/3 or Day/4), and whether the hero-node skip and take-next are required before QA.
- Check before QA: the game's gods_act.json copy, and watchers.json's action lists and enabled flags.
