version: 1
task: T008
piece: races (Job 1 of 3: the bodies come into the project)
author role: development-software-engineer (Software Engineer)
status: built (Job 1 import complete; Elf coat unresolved, see ISSUES)
inputs read:
- work/T008/briefs/T008-sw-races-2.md
- work/T008/software_report_sw-races.md (prior report)
- temp_notes/t008-*.md (all T008 notes; in force for this run)
- Tests/t008_races_import.py, Tests/t006_import.py (not modified)
- Tests/t008_races_import_manifest.json, Tests/t008_races_import_result.txt
- work/T008/assets/{dwarf,elf,yeti}/ (source stats, not modified)
- work/T008/briefs/T008-curator-races-9.md; work/T008/register/T008-curator-races-9.md
- work/T008/fact_finding/curator-races-9.1-analyst.md (grep only)
evidence label: EXECUTED (six importer runs via orchestration/unreal_test.sh t008_races_import.py, all exit 0). Visual check: STATIC (no picture of the races was taken in this job).
code changed in this job: none

## 1. Result

The last run (b3ms0gkmy) finished with:

    in or skipped: 33 | failed: 0 | left for the next run: 0
    RESULT: ALL IN

Evidence:
- Result file: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Tests/t008_races_import_result.txt` lines 113-114 (copy: `work/unreal_logs/shots/test_t008_races_import_20261225T222653Z/t008_races_import_result.txt`).
- Log: `work/unreal_logs/test_t008_races_import_20261225T222653Z.log` (the log file read back empty in this job; the result file and the run's shots are the evidence used).
- Shots: `work/unreal_logs/shots/test_t008_races_import_20261225T222653Z/` (shot_17-27-19.png, shot_17-27-50.png, editor.log, window_log.txt).

## 2. What is in the project for Job 2 (exact)

All under `/Game/T008/<race>/<part>/`. Each part is its own folder with `<part>/SkeletalMeshes/<part>` and textures/materials beneath it.

Dwarf (12 parts, all in):
- body
- beard_1
- clothes_1, clothes_2, clothes_3
- face_1, face_2, face_3
- hair_1, hair_2, hair_3, hair_4

Elf (10 parts, all in):
- body
- clothes_1, clothes_3 (no clothes_2: see section 4)
- face_1, face_2, face_3
- hair_1, hair_2, hair_3, hair_4

Yeti (11 parts, all in):
- body
- clothes_1, clothes_2, clothes_3
- face_1, face_2, face_3
- hair_1, hair_2, hair_3, hair_4

Total: 33. Human is not imported here; Human uses the T007 bodies `/Game/T007/body_m` and `body_f`.

## 3. Skeleton finding (for Job 2 and the Software Engineer)

The result file lines 82-111 (30 lines = dwarf 11, elf 9, yeti 10 non-body parts) each print `SKELETON <race>/<part>: own skeleton ...`. Every part carries its own Skeleton asset (for example `/Game/T008/dwarf/hair_3/hair_3/SkeletalMeshes/hair_3_Skeleton`). None shares the body's skeleton: 0 of 11 dwarf, 0 of 9 elf, 0 of 10 yeti. The importer does not check whether this is a problem. Whether parts must share the body skeleton for the races to swap parts in game is for Job 2 and the Software Engineer to decide. Nothing here changes the import.

## 4. Elf coat (clothes_2): not settled

- The source `work/T008/assets/elf/clothes_2.glb` is MISSING (checked this job; the Elf folder holds body, clothes_1, clothes_3, face_1-3, hair_1-4 and no clothes_2).
- The importer therefore never visits Elf clothes_2. The project keeps the old Elf coat assets at `/Game/T008/elf/clothes_2/` (manifest entry: size 6468076, mtime 1798232067, i.e. the pre-rework coat).
- The Curator's register (`work/T008/register/T008-curator-races-9.md`) says clothes_2 was rebuilt in run 9. The disk does not show that.
- The Curator's own run output (`work/T008/lanes/looks.curator-races-9.out`) lists fix 2 (elbow splits) and fix 3 (cuff holes) as still open for the next run; fix 4 (pale placket) needs a decision.
- The Development Systems Analyst's fallback (skip the Elf coat build and turn off `remove_covered_body` for the Elf) would remove the coat from the Elf look. That changes the look, so I have not done it. Deleting the old project assets is also not mine to decide.

## 5. Importer runs (all in this session, all exit 0)

| # | Run ID | Log (work/unreal_logs/) | Result |
|---|---|---|---|
| 1 | bfxe4xcx1 | test_t008_races_import_20261225T211336Z.log | 26 in, 8 left (all Yeti); budget exceeded |
| 2 | bs59g5rxm | test_t008_races_import_20261225T213313Z.log | 34 in or skipped, 0 left, ALL IN. Elf skipped as unchanged at that time, so out of date for the Elf |
| 3 | bhvk3z9tk | test_t008_races_import_20261225T220041Z.log | 27 in or skipped, 6 left (Yeti face_2, face_3, hair_1-4); elf re-imported |
| 4 | buyiylhf0 | test_t008_races_import_20261225T221350Z.log | 10 in or skipped, 23 left; dwarf re-imported (see section 6) |
| 5 | bq3j9be2x | test_t008_races_import_20261225T222306Z.log | 20 in or skipped, 13 left; elf body and most parts re-imported |
| 6 | b3ms0gkmy | test_t008_races_import_20261225T222653Z.log | 33 in or skipped, 0 left, ALL IN (final state) |

The importer is resumable with a 30-second budget per run, so runs 1, 3, 4 and 5 stopped at the budget and the next run carried on. No run had a failed item.

## 6. Why items were re-imported

- Dwarf source GLBs were re-copied at 22:10:45-49 UTC with the same sizes but new mtimes. The stamp check (size + int mtime + rule tag) saw them as changed in run 4. From run 5 on they were SKIPped as unchanged, which is the state now.
- Elf body, clothes_1, clothes_3, face_1-3 and hair_1-4 were re-imported as changed after the Curator's files changed. The Elf source has been stable since 22:10:59 UTC (checked at 22:50 UTC), so the current Elf items are from current sources.
- Elf hair_3 and hair_4 were the last Elf items re-imported (run 6), with old assets cleared first (`cleared old assets in /Game/T008/elf/hair_3|hair_4 before re-import`).

## 7. Warnings and messages

- Bounds note on each rigged model (seen in earlier runs): `rigged bounds n/a ('SkeletalMesh' object has no attribute 'get_bounding_box')`. The import succeeds; only the bounds note is skipped. Owner: Software Engineer, later job. Not fixed here.
- Editor log (runs 4-6): `LogD3D12RHI: Warning: TSR 16-bit VALU is disabled on NVIDIA due to known compiler bugs in drivers older than 610.00.` (environment) and `LogObjectTools: Warning: Detected inconsistencies between reference gathering algorithms...` (editor). No new errors.
- Run 3's editor log had `LogEditorAssetSubsystem: Warning: DeleteDirectory: Could not remove the directory but its contained assets have been removed.` (from the delete-before-re-import step). Assets were removed; the directory stayed.
- `COLOR_0 taken out of N primitive(s)` lines are the t006 vertex-colour cleanup, as designed.
- Collision: only `trap_gust` and `search_stone` keep collision (not used by the races).

## 8. Changes

- No code changed in this job. `Tests/t008_races_import.py` and `Tests/t006_import.py` are as they were.
- The project's manifest and result file were written by the importer runs (expected).
- Nothing was written under `work/T008/code/`.
- The prior report's brief pointer was wrong: the brief's section 9 pointer to talk-rules.md is wrong (section 9 is "Function to remove"). The correct source for the race stats is `work/T008/design/talk_rules.json` lines 211-217 (PROPOSAL values; already in `rules.json` `stats.races` from the prior run).

## 9. NOT RUN

- No game picture of the races was taken or judged in this job (Job 1 is the import only).
- No visual check of Elf clothes_2, the coat fixes or the skeleton-sharing question.
- The `RESULT` line and counts were read from the result file, not from the run's log text (the log file read back empty in this job).

## 10. Open items (ISSUES)

See the ISSUES line at the end of my reply. Summary:
1. Elf clothes_2 (coat): source missing; project still holds the old coat; Curator register says rebuilt, disk says no. Needs lead or Producer decision (the analyst's fallback drops the coat and changes the look).
2. Elf coat fixes 2 (elbow splits) and 3 (cuff holes) still open per the Curator's own run output; fix 4 (pale placket) needs a decision.
3. Skeleton finding: no part shares the body skeleton (0 of 30). For Job 2 and the Software Engineer.
4. Bounds note bug (`get_bounding_box` on SkeletalMesh); Software Engineer, later job.
5. Prior open items (not Job 1): eye heights have no source (PROPOSAL needed); race resistances and good-at lines are PROPOSAL; clothes open edges (clothes_1 and Elf clothes_2/worn cloth 2,598 each); hip skin visible beside trousers (Human, Dwarf) is a Curator issue.
6. The systems analyst asked for a STATIC open-edge comparison of `elf/clothes_2.glb` and `body.glb` against `work/T007/assets/body_m/body.glb` (pending; needs a source for the Elf coat first).
