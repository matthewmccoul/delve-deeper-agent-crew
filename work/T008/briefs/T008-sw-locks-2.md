piece: search-and-traps

E reaches locked door e45 but not locked chest_03 or stuck door e13. Read first: `work/T008/software_report_sw-locks.md`; the test is `Tests/t008_locks_test.py` in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Add a runtime readout at each E press (focus actor, sight-trace hit, hero position), find which it is (blocked sight line, wrong side of a wall, or another object holding focus), fix it, and remove the readout. Read walls at full height. Stop limit: two test runs.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
