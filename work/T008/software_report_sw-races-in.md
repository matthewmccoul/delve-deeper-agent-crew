version: 1
task: T008
author role: development-software-engineer (piece sw-races-in)
status: built (creation-page pictures show the page with the race selected; body size not verifiable from the picture, see below)
inputs read: work/T008/briefs/T008-sw-races-in.md; work/T008/software_report_sw-races-3.md; work/T008/fact_finding/sw-races-3.1-analyst.md; work/T008/fact_finding/sw-races-3.2-research.md; temp_notes/gdd-first.md; Tests/t008_races_hero_test.py; Tests/dd_moves.py; work/unreal_logs/build_20261227T050357Z.log; work/unreal_logs/shots/test_t008_races_hero_test_20261227T051226Z/t008_races_hero_test_results.txt; Saved/Screenshots/T008/creation_human.png, creation_elf.png, creation_dwarf.png, creation_yeti.png
evidence label: build EXECUTED; test run EXECUTED; picture review STATIC (looked at the four PNGs); no QA

## What this piece was for
Mend the missing creation-page pictures for the four races (Human, Elf, Dwarf, Yeti) in the T008 race test. The earlier pictures showed the town, not the creation page. The brief says: do only what is still missing; build once, run once.

## What changed
- `Tests/t008_races_hero_test.py` (test script, Windows project side, not game code):
  - `page_is_open(menu)` reads `is_open` and `current_page` (both UFUNCTIONs on UDDMenu) and returns PASS only when the page really is `creation`.
  - `open_page(page)` calls `menu.open`, waits 1.2 s, checks the page is open, and logs PASS or FAIL with the values. `Open` returns void, so a `None` return is not treated as a result.
  - `race_pictures()` opens the page once, reopens only if it is no longer open, clicks each race button, waits 2.5 s, takes the picture with `m.shot_ui("creation_<race>")` (dd.shot, which captures UMG/Slate; the old HighResShot did not), and holds 35 s for the window shot.
- `Tests/dd_moves.py`: not changed.
- Game source: not changed in this piece.
- Data (`looks.json` body_* keys, changed in sw-races-3): not changed here.

## Evidence
- Build: EXECUTED. `orchestration/unreal_build.sh`, Result: Succeeded, exit 0. Log: `work/unreal_logs/build_20261227T050357Z.log`. The four files compiled and linked, so this was not an up-to-date no-op.
- Test: EXECUTED. `orchestration/unreal_test.sh t008_races_hero_test.py`, exit 0, END PASS, 23 rows. Log: `work/unreal_logs/test_t008_races_hero_test_20261227T051226Z.log`. Results: `work/unreal_logs/shots/test_t008_races_hero_test_20261227T051226Z/t008_races_hero_test_results.txt`.
  - open_page creation: PASS (is_open=True, current_page=creation)
  - PIC-UI-creation_human / elf / dwarf / yeti: PASS (saved as `Saved/Screenshots/T008/creation_<race>.png`)
  - new_character human / elf / dwarf / yeti: PASS (Ayla c1 warrior human; Fen c2 thief elf; Brokk c3 warrior dwarf; Ushi c4 warrior yeti)
  - save_game 1 PASS, load_game 1 PASS; race kept on all four heroes after load (race_loaded_* PASS)
  - Editor log: one new warning only, `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` (a driver notice, not a game error).
- Pictures: STATIC. I looked at the four creation PNGs:
  - Creation page is shown in all four (title "Create a character", name, race, gender, face, hair, beard, clothes, skin, alignment, class, stats, "Back" button).
  - The selected race is the one dimmed/highlighted in its own picture: Hum (human), Elf, Dwa (dwarf), Yeti. The race blurb under the buttons changes to match (human "No special gift", elf "Quick and clever. Thief or Mage", dwarf "Sturdy. Warrior or Thief", yeti "Big and tough. Warrior or Thief").
  - Class list follows race: human shows Warrior, Thief, Mage; elf shows Thief and Mage only; dwarf and yeti show Warrior and Thief only. Matches "class eligibility" in the GDD race rules.
  - Body preview panel (left): a figure appears in each preview, and the figure differs between races (the dwarf figure is visibly lower; the yeti figure is larger). The preview is washed in a flat purple, and the figure is faint, so its exact height cannot be read from these pictures.

## Body size: not verified
The brief asked that the body be checked at the right size. I can say the body appears in each preview and differs between races in the expected direction. I cannot say it is the right size: no approved eye height or body height exists in any source (see fact_finding/sw-races-3.2-research.md), and the picture is too faint to measure against. Treat the size as UNVERIFIED. Eye heights would be PROPOSAL only, for the Systems Designer or Producer to decide.

## Findings from the pictures (for later, not fixed here)
- Elf creation page reads "Points left: 21" with all stats at 6, while the other three races read "Points left: 27". Cause not known. It may be a state carried from earlier on the page, or the elf race's stat rules. Not investigated (gdd-first: polish and checks wait). Owner: Systems Designer / Software Engineer when the stat test is taken up.
- Race button labels are cut short ("Hum", "Dwa"). Cosmetic; leave for polish.
- Preview background is flat purple in all four pictures, which hides the body. Looks like the preview's backdrop or a lighting/render setting. Cosmetic for now; UI/UX to decide later.

## NOT RUN
- Walk-through tests and extra checks (gdd-first: left for later).
- The window shots `shot_00-12-53.png` to `shot_00-15-25.png` were not viewed; the dd.shot pictures were enough for the creation-page question.
- Nothing here is tested. QA tests.

## Open ISSUES
1. Curator's `work/T008/assets/races/build_races.py` still writes bare race body keys (`dwarf`, `elf`, `yeti`). A re-run reverts the looks.json fix (`body_*` keys), and the bodies are then refused. Owner: Asset Curator.
2. Elf coat `clothes_2.glb` is missing. Code comments say the Producer decided on Dec 25 to leave it out, but that decision is not in a decision log. Owner: Producer.
3. Race eye/body heights: no approved values. Yeti 2.2 m (build_races.py) vs 2.10 m (checker notes); Human 1.6 m vs 1.75 m. Any value is PROPOSAL only. Owner: Systems Designer / Producer.
4. Elf creation page "Points left: 21" vs 27 for the others (see above). Owner: Systems Designer / Software Engineer.
5. Race good-at lines and resistances on the creation page are PROPOSAL text, not approved rules. Owner: Systems Designer / Narrative Designer.
6. A `take_ui_picture` helper in the shared `dd_moves.py` was proposed by the Analyst. Not built. Route to the Producer; it would touch shared test code.
7. Six-argument `new_character` calls get "human" added by `dd_moves.call`. Note only.
8. FACT-FINDERS: none needed for this piece. The elf points question may be worth a Systems Analyst look when the stat test is taken up.
9. Run ledger (`agent_design/tests/run_ledger.csv`, prefix T008) was not read in this job.

STATUS: built
OUTPUTS: work/T008/software_report_sw-races-in.md; Tests/t008_races_hero_test.py (Windows project, `C:\src\a8_freeform_unreal\DelveDeeperTest\Tests\`); work/unreal_logs/build_20261227T050357Z.log; work/unreal_logs/test_t008_races_hero_test_20261227T051226Z.log; work/unreal_logs/shots/test_t008_races_hero_test_20261227T051226Z/t008_races_hero_test_results.txt; Saved/Screenshots/T008/creation_human.png, creation_elf.png, creation_dwarf.png, creation_yeti.png
ISSUES: see Open ISSUES 1-9 above (owners named in each).
