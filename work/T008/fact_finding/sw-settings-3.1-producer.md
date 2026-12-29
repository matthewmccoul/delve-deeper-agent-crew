# Does the non-Shipping guard stop the Shipping build from linking? (Producer, December 27, 2026, 7:40 PM Eastern)

Asked by the Status Checker in its reports from 7:06 to 7:37 PM Eastern.

- Before round 3, yes, it would very likely have stopped it: `ParkCreation()` and `DropParkedCreation()` were written inside `#if !UE_BUILD_SHIPPING` in `DDMenuCreate.cpp`, and the shipped game calls them. The Development Systems Analyst found this (`sw-settings-2.1-analyst.md`).
- It has been mended. `sw-settings-3` moved both functions above the guard. The Producer read it in the code: they are at about lines 964 and 969, and the guard starts at about line 981.
- Not proven yet: no Shipping package has been built since the mend (NOT RUN). The Producer builds one when the wall change is finished, so that half-written code is not packaged.

This question needs no fact-finding team. Only the package build is left.
