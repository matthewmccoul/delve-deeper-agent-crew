# Race eye heights and the Elf coat (b): report

## Answer
No source we can reach gives an approved eye height for any race. Epic's docs describe how the engine stores eye height, not per-race values. Our own files have no approved race eye height or body height either. The Elf coat decision (b) looks already made in code and a script comment (Producer, Dec 25), but the sw-races-3 report still lists it as open. The Producer should confirm.

## Notes
All four notes are present (n1.md to n4.md). None is missing.

## Findings with sources
- Engine: BaseEyeHeight is a public Pawn float, described as "Base eye height above collision center". The page gives no default. RecalculateBaseEyeHeight is described only as "Set BaseEyeHeight based on current state". Source: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/APawn (I fetched this page; it has text. n1 could not read an older URL, so n1's "no text" note does not apply here.)
- Engine, forum (not official, UE4 era): changing Base Eye Height had no visible effect on a first-person Blueprint, and the advice was to move the camera component. https://forums.unrealengine.com/t/base-eye-height-isnt-doing-anything/71432 (n2 lines 3-5; n4 line 10)
- Engine, Epic tutorial: the first-person camera sits on a child skeletal mesh with an editable camera offset. https://dev.epicgames.com/documentation/unreal-engine/coder-04-adding-a-firstperson-camera-mesh-and-animation (n3 line 11)
- Forum (not official, older versions): head-socket camera attach can fail or be pulled off by montages in UE 5.5. https://forums.unrealengine.com/t/gasp-first-person-camera-not-sticking-to-head-socket-during-animation/2358378 (n3 line 12)
- Our build scripts: Yeti 2.2 m (build_races.py line 12); "a 2.2 m yeti and a 1.6 m human" (side_by_side_2.py line 4).
- Our checker notes: human 1.75 m, dwarf 1.40 m, elf 2.00 m, yeti 2.10 m, "counting hair and head" (checker/briefs/20261225T122702Z.md line 80). This is second-hand; I did not open the render log it cites.
- Our sw-races-3 report: race eye heights have no source (software_report_sw-races-3.md line 73, issue c). Elf coat clothes_2.glb listed as missing (line 72, issue b).
- Elf coat: build_races_with_elf_coat.py line 3 and make_coat_copy.py line 18 both say "December 25 (Producer decision); build_races.py now leaves clothes_2 out for the Elf." build_races.py lines 1426 and 1453 leave the Elf without the coat in run 10.
- Population data, not race-specific (snippets only, not opened): NCSU 2017 tables give US adult standing eye height in inches; men 50th percentile 64.57, women 59.72. https://www.ergocenter.ncsu.edu/wp-content/uploads/sites/18/2017/09/Anthropometric-Summary-Data-Tables.pdf (n3 line 6)

## Where the notes or sources disagreed
- Yeti height: build scripts say 2.2 m; checker render notes say 2.10 m. The checker figure is measured differently (hair and head), and the two may come from different renders. Not resolved.
- Human height: 1.6 m in side_by_side_2.py against 1.75 m in the checker notes. Not resolved.
- Elf coat status: the code and comments say the Producer decided on Dec 25 to leave the coat out. The sw-races-3 report says the decision is still needed and the source file is missing. n4 did not check that clothes_2.glb exists on disk. Both may be true: a decision in code, not in a decision log.
- Base Eye Height: n2 and n4 cite a forum post saying it does not change the camera. The Epic page says what the property is, not what it does to the camera. These do not conflict, but the forum view is UE4-era and unconfirmed for UE 5.8.

## Not found
- Any Epic or engine source giving race eye heights or per-race eye-height settings (searched official 5.8 release notes, ACharacter and APawn pages, n1, n2).
- Any approved per-race eye or body height in the GDD, T008 design and register, T008 assets, or game source under Source/DelveDeeperTest/ (n4).
- A UE 5.8 write-up of a race-scaled skeleton camera setup (n2, n3).
- Not checked by our notes: the Epic forum beyond the threads cited, the engine source on GitHub, 5.8.1 to 5.8.4 patch notes, the render logs, and design/talk_rules.json.
- This team's notes do not address when job sw-races-3 ended on Dec 26; that question is outside this report.

## Unsure (my conclusions, no source states them)
- A default base eye height of 64 cm is likely (n1 cites a forum title mentioning a 64 cm offset). Not confirmed against engine source. Drop it unless verified.
- A per-race camera offset on the camera component or a head socket is the least-failing route in UE 5.8. Untested.
- The Producer's Dec 25 decision is probably the answer to (b), but it lives in a script comment, not a decision log.
- A per-race eye height would have to be a PROPOSAL until the Producer or Systems Designer approves it. A starting point could be the human's eye share of its height, but the human height is not confirmed.
