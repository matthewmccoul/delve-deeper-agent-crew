# Save and load check of the floor doors (qa-door-sleep-3)

Written by the Producer, not the QA Tester. The QA Tester's run was stopped at 1:28 AM Eastern on December 28, 2026, for the lead's torch test, before it could write its review. Its script `Tests/qa_door_sleep_3_test.py` had already finished: rows in `Saved/Screenshots/T008/qa_door_sleep_3_test_results.txt`.

- FAIL: the locked door e135, picked and open when saved, is shut and locked after the load, and the hero cannot pass (3a, 3c). About ten seconds after the load it had still not opened.
- PASS: the shut door e47 loads shut and blocks the hero (3b, 3d).
- PASS: with all still after the load, 0 of 82 doors tick (3g).
- Reported only, F2: the plain door e60, opened with E when saved, loads shut. The store never records a plain door as open.

Likely cause of the failure (read from the code, not yet tested): `UDDDoorsSubsystem::OnWorldBeginPlay` in `DDDoors.cpp` calls `SyncDoors()` before the floor has built its doors, so it finds none to open. It runs again only when the store next reports a change. That code is not part of the door-sleep change.

## After the fix (December 28, 2026, Eastern)

The cause was as written above. `DDDemoDirector.cpp` now calls `SyncDoors()` right after `Floor->BuildFloor()`. Built, and the same script run again: the picked door e135 loads open and the hero walks through it (3a, 3c PASS); the shut door still loads shut and blocks (3b, 3d PASS); 0 of 82 doors tick (3g PASS). F2 is unchanged.
