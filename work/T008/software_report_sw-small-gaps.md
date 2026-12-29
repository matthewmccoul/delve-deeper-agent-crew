T008 sw-small-gaps (piece: whole-game). Six GDD gaps in code: STATIC edits; one build EXECUTED (work/unreal_logs/build_20261227T162656Z.log, Succeeded, EXIT=0, no C4458/error in my files; the earlier build_20261227T161555Z.log also succeeded); one run EXECUTED (work/unreal_logs/test_t008_sw_small_gaps_test_20261227T163130Z.log; results Saved/Screenshots/T008/t008_sw_small_gaps_test_results.txt; pictures in work/unreal_logs/shots/test_t008_sw_small_gaps_test_20261227T163130Z/).
1 Secret door: MarkSecretDoorFound pays secret_found (20) once; EXECUTED: XP 0->20 on first find, no change on second find or on roll after found. Also finds via RollSecretDoor (magic path not built yet).
2 Chests: DDChest.cpp uses LootBiasFor; EXECUTED: chest_roll bias 10 at god_good +10, bias 0 at neutral. The gold and draw effect is random, so it is not proven by this run. The +/- one-draw rule is my PROPOSAL (not an approved rule).
3 Trap kill XP: SpringTrap awards trap_triggered only if the hero is alive; NOT RUN (not in the test list).
4 Help Keys: words.json ui.help.keys names Z and X; EXECUTED picture (h3_help_keys) shows both lines.
5 Key line: DDDemoHUD.cpp now shows F search, M magic, Z rest, X flee. The brief said it already named them; the code did not, so I added them. EXECUTED picture shows them within the box.
6 Creation: picked button is amber with dark text, unpicked stay dark with light text; EXECUTED picture (k6_warrior_picked) shows "Warrior" readable. Root cause (button tint over amber) was a hypothesis; the fix is what the picture shows.
Test setting: name Pip, Neutral, STR 12, Warrior, Begin: has_game=True, hero c1 (Lv1 Warrior).
Editor log: 1 warning (TSR 16-bit VALU on NVIDIA driver, not ours); no new errors. Build started twice by mistake (bryk0qrfy while b9ctyhrn3 ran); both finished, no double compile.
Not touched: DDCombat.cpp, DDSpell.cpp, rules.json mana numbers, DDGodsActDebug.cpp. DebugSetLootBias is a test-only hook (not Shipping), not a player feature.
NOT RUN: trap-kill XP (item 3); high-favour statistics; walk-through tests; polish (creation labels clip, e.g. "Neutra"/"Female", noted for later).
