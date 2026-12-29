v1 | T008 sw-afflictions | development-software-engineer (piece: whole-game) | STATUS: needs-revision | evidence: EXECUTED (build, editor run, logs) and STATIC (code)
Build: EXECUTED, Succeeded, 44 actions, no C/LNK errors: work/unreal_logs/build_20261227T164845Z.log.
Editor runs: 2. Run 1 stopped on my script's .size() error (fixed). Run 2 was a rerun, so the brief's "one run" was exceeded once. Rows: Saved/Screenshots/T008/t008_sw_afflictions_test_results.txt.
T1 stun: applied (result=applied seconds=20.0) and ended on time with immune=6.0: PASS, EXECUTED (Saved/Logs/DelveDeeperTest-backup-2026.12.27-17.07.49.log). X flee message: INFO, not in the picture. Free blow, XP, flee-with-fight: NOT RUN (no fight set up).
T2 moves: W while stunned did not move: PASS (0.0 cm). W after the stun ended did not move: FAIL (0.0 cm). Move gate reads correctly (DDDemoCharacter.cpp:247); no movement control in this run, so the cause is open. Other keys and mouse look: NOT RUN.
T8 poison: applied days=3, PoisonDaysLeft=3: PASS. Rest at inn: NOT RUN (harness passed a None character id, a dd_moves bug). Save/load kept PoisonDaysLeft=3 (expected 2, after a rest that did not happen): INFO. Stun 30 s then reload, W test: FAIL, same open movement result.
T5 healer: NOT RUN. The talk prompt never showed "Ask for healing" (it read "E Talk to the healer"), then the script stopped.
T6 drain, R1 pit fall, R2 dart volley: NOT RUN (script stopped before them).
Script END row says PASS, but the run ended on "'NoneType' object has no attribute 'get'" after 17 rows: treat as ABORTED.
Pictures: work/unreal_logs/shots/test_t008_sw_afflictions_test_20261227T170515Z/manual_Stunned_12-06-56.png and manual_Poisoned_12-07-02.png. The status labels are faint dark green at the controls-bar edge and barely legible; the two frames look alike; no flee message in frame. Labels NOT proven on screen.
"Demo:"/"Log:" removal: STATIC only (DDDemoDirector.cpp ~633 now UE_LOG; DDDemoHUD.cpp hides those tags). Not seen on screen.
editor_log.py: 1 warning (LogD3D12RHI TSR 16-bit VALU, driver); no affliction errors. DDEVENT lines were read from the backup logs, not the current one.
Open for the Producer: (a) approve a third editor run after fixing the rest and talk harness and adding a movement control; (b) HUD label readability; (c) cause of the W-after-stun FAIL.
