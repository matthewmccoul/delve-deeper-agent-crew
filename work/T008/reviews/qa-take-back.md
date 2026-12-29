v1 | T008-qa-take-back | development-qa-tester | status: built | inputs: brief, software_report_sw-drop-feet.md, DDGameStore_World.cpp (SpringTrap), traps.json, rules.json | evidence: EXECUTED
Run: `orchestration/unreal_test.sh t008_sw_mapmarks_test.py`, EXIT=0, 20 rows. Log: work/unreal_logs/test_t008_sw_mapmarks_test_20261227T164555Z.log; results and shots: work/unreal_logs/shots/test_t008_sw_mapmarks_test_20261227T164555Z/
Test change (only the test script, Tests/t008_sw_mapmarks_test.py): part_take now looks for the pile again near the drop point just before taking it. The notice step now uses a trap other than the pit, so the pit is left armed for the death row. New part_death_xp added.
1 Take back: PASS. The pile was found at 4871,1842,10 (the last run used a stale pile at 0,0,0), and E took it: piles near the drop 1->0, torch_dark in the pack 0->1, and the pickup event was logged. In the large map, the loot icon and the trap cross are present in large_marks_on and gone in large_marks_off (Saved/Screenshots/T008/…002 and …004). Last run's failure: the test's fault, not the game's.
2 Trap death gets no XP: PASS. At hp 1, trap_pit_01 was sprung through the store's spring_trap (resisted=False), a direct store call, not by walking onto the plate. Result: hp 1->0, dead=True, xp 5->5. Shot 11-46-52 shows HP 0/9 and "The dark takes you. Choose: wait…".
For comparison, the first trap (dart, the hero lived) gave 0->5 XP, per rules.json trap_triggered=5.
Editor log: one warning, the known NVIDIA TSR 16-bit VALU driver note. Nothing new from the game, and no popups in the shots.
Small content note (Narrative, not a fail): taking back your own dropped torch prints "You find Dark wood torch tucked away where nobody was looking."
Not run: save/reload of the taken pile (not in the brief).
REVIEW: approve
