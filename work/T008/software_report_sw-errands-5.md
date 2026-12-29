version 1 | task T008 | author development-software-engineer | piece sw-errands-5 | status needs-revision | evidence EXECUTED (one visible run, log below)
1. Built: per-hero ore-lift keys (first hero "hero", others by id, "#r<n>" later rounds), ErrandMayOfferOreLift, next errand waits a later day, 10-day withdrawal with progress kept (dead hero's errand kept, wait days not counted). Town figure gate in DDTownFigure.cpp; header comments match.
2. Build: 10:06:01 log build_20261227T100601Z.log, Result: Succeeded, 7 actions incl. DDGameStore_Errand.cpp and DDTownFigure.cpp. The 10:06:41 build was up to date (no new compile).
3. Run: t008_sw_errands5_test.py, visible editor, log work/unreal_logs/test_t008_sw_errands5_test_20261227T101220Z.log; results shots/test_t008_sw_errands5_test_20261227T101220Z/t008_sw_errands5_test_results.txt.
4. Result: 17 of 18 rows PASS. Kill-kept slay, withdrawn slay-less bring (+1 errand:dropped, ore lift offered next day only), hero#r1 key, round-1 ore lift not same day, hero A on slay after hero B's ore lift: all PASS.
5. FAIL row "2_bring_has_no_progress": knife was equipped (status 2, refused), not in bag (status 0). Test setup only clears pack spares; game behaviour correct (equipped-only = no progress; row 7 withdrawal still PASS). Fix: unequip in setup, then re-run (not done; brief asked for one run).
6. Editor log: one warning, unrelated (TSR VALU on NVIDIA). No new errors from errand code.
7. Not exercised: the town figure's Interact path (walking not allowed); tests check store functions only.
8. Not run: t008_sw_errands4_test.py re-run for the changed migration expectation.
9. Decisions: items 3, 4, 8 closed and item 5 corrected in design/decisions-errands.md, recorded as team decisions.
10. Open: DDDemoDirector.cpp ~1406-1419 Figure ore-lift offer has no day gate (outside named files); DDGameTypes.h ~458 AcceptDay comment outdated (outside named files).
