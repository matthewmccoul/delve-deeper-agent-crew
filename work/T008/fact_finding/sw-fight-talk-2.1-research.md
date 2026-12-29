**Answer (proposal, not a team decision):** Nothing in the GDD or design notes forbids aiming at the creature's body centre or ignoring the talker's own body in the sight test, and nothing requires it. The code already does both. The GDD has no aim or sight rule, so the question is a design call for the team.

**Findings (verified by me unless marked)**
- All four notes n1–n4 are present. None is missing.
- GDD 400–401, "Selection and targeting", only says the adventurer and selected creature are "clearly identified". GDD 267–269, Flee, has no sight rule. (08_Final_GDD_Extracted.txt)
- The talk sight test ignores only the talker's own creature body; other bodies still block. Comment says the aim point lies inside that body. (DDDemoInteractable.cpp 96–106)
- `ADDTalker::GetOwnAimPoint` returns the centre of the creature's component bounding box. (DDTalker.cpp 299–313)
- `DDLookAimOf` gives the default aim point: the middle of solid bounds, at least 25 cm above the root. It then lets `ADDDemoInteractable` and `ADDTrapPlate` override it, using their own aim points. (DDDemoInteractable.cpp 39–73)
- Epic documents that a trace can ignore an explicit actor list (`AddIgnoredActor`). The notes' Epic pages are labelled 5.9, not 5.8. (n1, citing Epic's trace and AddIgnoredActor pages)
- Not verified by me: the design-note claims from n4 (talk-rules_v3.md lines 2, 12, 42, marked PROPOSAL; flee-rules.md 18–19, mouse look still works in a fight).

**Where the notes disagreed**
- n1 says Epic supports ignoring a talker's own components. n2 and n3 cite forum reports that the Ignore Self flag alone fails. The code uses the explicit ignore list, so the forum failures are probably not a problem here. These reports are old and mostly UE4-era.
- n2 describes a target-side `CanBeSeenFrom` override as the common approach. This project does not use that structure; it uses `DDLookAimOf` in the sight test. n2 is forum-only, so I did not weight it.
- n3 lists alternatives (multiple aim points, shape traces, a dedicated sight channel). These are design options, not facts about this project.

**Not found**
- Any Epic or forum text on aiming at a body centre while ignoring the talker's own body. The notes cover each part separately.
- Any 5.8-specific trace or collision change. The 5.8 release notes were not useful.
- Any GDD or design text on aim points, body centres, or whether creature bodies block sight.
- Whether the current build contains the sight change. n4 reports that UBT said "Target is up to date" after the C++ edits. I did not check the job reply or the logs.

**Unsure (my conclusions, not stated by any source)**
- I did not confirm that `ADDTalker` derives from `ADDDemoInteractable`. If it doesn't, `DDLookAimOf` never calls `GetOwnAimPoint`, and the talker's aim would be the default centre. The team should check this before the next brief.
- Whether a talker hidden behind its own body is a fairness problem. No source addresses it.

**Not written.** I used all 12 tool calls, and writing the file would need a 13th. This report is the full content; the team can save it to report.md. Note: the notes' claims about the design files (talk-rules, flee-rules) are reported from n4 and not checked by me.

note not written: the Write call would have been the 13th tool call, past the 12-call limit.
