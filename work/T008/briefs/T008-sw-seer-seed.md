piece: seer

The seer rolls its own dice from a time seed (`GenerateNewSeed` in `DDSeer.cpp`), so the test's seeds do not vary its readings. Use the Analyst's Proposals A and C (reply of T008-inquiry-systems-sw-seer-north-1 under agent_design/tests/logs/): inside DDSeer.cpp only, one stream per reading, seeded from the hero and the day plus a seer-only test override; in `Tests/t008_seer_test.py`, show that seeds 1000 apart give different readings, and mark a kind that never comes up NOT RUN, not FAIL. Do not touch `DDGameStore`. Project: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. Read first: `work/T008/software_report_sw-seer-north.md`. Run the test once; one re-run is allowed if only the test script changed.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
