# Report: approved eye or body height per race (Human, Elf, Dwarf, Yeti)

## Answer

No. No approved eye height or body height exists for any race in the files I could check. The only numbers are unapproved build-script and render-check figures, and they disagree. Brief item 4 (the eye height) has no approved input. Any value set for it is a PROPOSAL.

## Notes read

- n1.md to n4.md are all present. None is missing.
- n1 (engine notes), n2 (community how-tos) and n3 (web answer) are web-only. They supply the method, not a number.
- n4 is the team's file search. I checked its key claims against the source files.

## Findings, with sources

- Yeti 2.2 m: `work/T008/assets/races/build_races.py` line 12, "Yeti (2.2 m, S = 1.30/1.26/1.30)". The header (line 4) calls the method a "PROPOSAL, rough on purpose." Line 16 gives Human as S = 1 with no metres. The Dwarf and Elf scale values are not in lines 1 to 30.
- Not approved: `work/T008/lanes/making.curator-races-2.out` line 13 says the 2.2 m height needs a look review, and "I have not recorded any approval."
- Human 1.6 m and Yeti 2.2 m: drawing comments in `work/T008/assets/races/side_by_side_2.py` line 4 (same wording in _4 to _8). These are labels for a picture, not approvals.
- Render-check heights: `work/T008/checker/briefs/20261225T122702Z.md` line 80 (and 124244Z line 131) say "human 1.75 m, dwarf 1.40 m, elf 2.00 m and yeti 2.10 m, counting hair and head." This is a checker agent's summary. I did not open the render logs in /tmp that it cites.
- Register: `work/T008/register/T008-curator-races.md` line 26 says "elf tall and narrow by project script," with no number (n4; I did not re-open it).
- Brief item 4 asks that the hero's arms fit the race and that the eye height be set: `work/T008/briefs/T008-sw-races.md` line 11.
- Engine: `BaseEyeHeight` is a Pawn float "above collision center" (n2, citing an Epic APawn page labelled UE 5.9; n1 cites a 4.27 snippet). The 64 default with a midpoint rule comes from a 2015 UE4 forum thread (n1), which is not official.
- sw-races reply: `agent_design/tests/logs/T008-sw-races__20261225T190948Z.json` contains the words "eye height." I did not read its full text, so n4's quote "No source exists for race eye heights" is not verified by me.

## Where the notes disagreed

- Human height: 1.6 m (side-by-side comment) against 1.75 m (checker summary). No source settles it.
- Yeti height: 2.2 m (build script) against 2.10 m (checker summary). The checker may be quoting a later render. Unresolved.
- Elf: 2.00 m (checker summary) is taller than the Human and is not in any design source I found. It needs a check.

## Not found

- Any approved eye height or body height for any race.
- The GDD (`08_Final_GDD_Extracted.txt`): n4 reports no race height; the only hit was story text at line 35. I did not re-run this search.
- The Systems Designer and T007 design folders: n4 reports no per-race height. I did not open `work/T008/design/talk_rules.json` or `talk-rules.md`, which may hold the rules numbers. Nobody in the notes opened them.
- The game source: n4 reports no camera or per-race height in `Source/DelveDeeperTest/`. I did not re-check it.
- Dwarf and Elf scale vectors: not in the build script header.

## Unsure (my own conclusions, no source states them)

- The Yeti's 2.2 m and the other heights look like rough scale choices, not design decisions. I have no source for that.
- Setting eye height from body height needs both the capsule half-height and the eye offset per race. The engine has no race concept, so both must come from a design-approved number.
- Any per-race eye height now is a PROPOSAL. Design should approve the body heights first, then the eye height can follow from them.
