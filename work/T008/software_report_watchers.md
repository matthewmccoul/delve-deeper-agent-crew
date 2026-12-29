version: 1
task: T008 (job T008-sw-night-resume, piece `watchers`, done-list item 11)
author role: development-software-engineer
status: built (compile and link only); not tested in the editor
inputs read: work/T008/briefs/T008-sw-night-resume.md; work/T008/demo_done_list.md (row 11, row 10); temporary notes for T008 (gdd-first, lead-team-decides, walls, one-editor, shared-builds, side-by-side, write-once, own-report); the game sources named in the brief (DDWatchers.h/.cpp, DDGameStore.h/.cpp, DDGameStore_World.cpp, DDGameTypes.h, DDMenu.cpp)
evidence label: STATIC (code reading) and EXECUTED for compile and link only (logs below). Nothing here is tested. QA tests.

## 1. What the brief asked
- GDD, Saving and loading: if the game closes during a daily update, finished assessments are kept and not rerun, and unfinished ones resume on loading.
- Before this change: finished judgments stayed (LastDay), but nothing resumed a night cut short, and the morning lines (GMorning) lived only in memory.
- Also: refuse a backup restore while a night's judgments are running, with a plain message.

## 2. Design (PROPOSAL; the team decides, per the lead's note of 27 Dec)
- An open-night record is saved in the game save: `bNightOpen`, `NightDay`, `NightDaysAdvanced`, `NightCharacterId` (JSON keys night_open, night_day, night_days, night_character).
- AdvanceDay sets the record and saves BEFORE the first judgment, then runs the night.
- Each judgment is saved when it finishes (AssessAll's AfterEach calls AutosaveNow). A finished judgment is recorded by its watcher's LastDay, so it is skipped on resume and never rerun.
- When the night ends, the record is cleared and the game is saved.
- On load (LoadGame, DebugLoad, RestoreBackup) ResumeLoaded: restores the morning lines from the save, and if the night was open, runs the night again for the saved character (only unfinished judgments run). If the saved character is missing, the night is closed with a log line.
- Morning lines (FDDGame.Morning, a list of FDDMorningLine: watcher, magnitude, text) are saved with the game. They are cleared at the start of a day advance (ClearMorning), not at AssessAll, so the page can still read last night's lines during the night.
- RestoreBackup refuses while bNightRunning or Game.bNightOpen is set: returns false with the message "A night's judgments are still running, so the backup cannot be restored yet. Try again when they finish." and logs a load line.
- Rejected alternative: save only at the end of the night. A close mid-night would lose every finished judgment from disk.

## 3. Change list (one line each)
- DDGameTypes.h: new struct FDDMorningLine (Watcher, Magnitude, Text); FDDGame gained bNightOpen, NightDay, NightDaysAdvanced, NightCharacterId, Morning.
- DDWatchers.h / .cpp: AssessAll gained an optional AfterEach callback (called after each watcher's judgment is saved in its state); AssessAll no longer clears GMorning; new MorningSnapshot(), SetMorning(), ClearMorning() in namespace DDWatchers; FMorningRecord is now an alias of FDDMorningLine. MorningLines() unchanged.
- DDGameStore.h: bNightRunning; RunNight(); ResumeLoaded().
- DDGameStore.cpp: GAutosaveSeq and GWrittenSeq moved to the top anonymous namespace (they were used before their declaration); AutosaveNow records GWrittenSeq under GSaveLock; GameToObject / GameFromObject write and read the night and morning keys; GameToJson copies the morning lines in; NewGame clears them; LoadGame, DebugLoad, RestoreBackup call ResumeLoaded(); RestoreBackup has the night guard; RunNight() and ResumeLoaded() added.
- DDGameStore_World.cpp: AdvanceDay tail: ClearMorning, open-night record, save, RunNight (replaces the direct AssessAll call). Ambushed rest still goes through AdvanceDay only (unchanged).
- DDMenu.cpp (shared file, one small edit): PressRestoreBackup, on a refused restore, now shows the message through Ask (question page) instead of only logging it. Ask's page has Yes and No only; Yes does nothing. This is a rough stand-in for a plain notice (see ISSUES).

## 4. Build evidence
- build_20261227T093727Z.log: Result Failed (OtherCompilationError), 216.96 s. Errors at DDGameStore.cpp(951,29): C2039 'MorningSnapshot' is not a member of 'DDWatchers'; C3861; C2593 'operator =' is ambiguous. The header on disk declares MorningSnapshot inside namespace DDWatchers (DDWatchers.h lines 183 to 185). I made no change to the header in response. The cause is not known; possibly a concurrent edit by another lane. Not confirmed.
- build_20261227T094106Z.log: Result Succeeded, 43.93 s. The log does not show which lane started it; I did not confirm it was mine. The log shows no C4458 lines. DDWatchers.cpp was not recompiled in that run.
- My background build (`unreal_build.sh`, task b1leybd3k) finished with exit 0: log work/unreal_logs/build_20261227T095049Z.log, Result: Succeeded, 1.98 s. UBT reported "Target is up to date" and ran 0 compile actions, so it confirms the editor target is current with the sources, not a fresh compile. The 094106Z log remains the compile evidence for the changed files.
- EXECUTED: compile and link only. Not EXECUTED in the editor: no test was run.

## 5. Checks (NOT RUN unless noted)
- NOT RUN: an editor test of a night cut short (save mid-night, reload, the rest run). No test script was written for it.
- NOT RUN: backup restore refused in the editor (the message shows on the Restore page).
- NOT RUN: the morning page after a load shows last night's lines.
- STATIC: LastDay gating (existing) keeps finished judgments from rerunning on resume; the open-night record is cleared at the end of RunNight.
- STATIC: C4458 check on new names (FDDMorningLine, RunNight, ResumeLoaded, bNightRunning, MorningSnapshot, SetMorning, ClearMorning, GAutosaveSeq, GWrittenSeq): no C4458 warning in the 094106Z log.

## 6. Known limits (open; not fixed here)
1. Each AutosaveNow rotates autosave into autosave_previous. With a save per judgment, autosave_previous can be a mid-night state. A fallback load from it lands mid-night, and ResumeLoaded finishes that night. This is expected, but the team should decide whether mid-night states belong in the fallback slot.
2. Wait revival (ChooseWait, after AdvanceDay) is not redone on resume. If the game closes mid-night after a Wait, the body stays Home; a healer can still revive it for gold. The GDD says a Wait ends in a revival; this gap is real.
3. The backup-restore guard is mostly defensive today: AssessAll is synchronous with the stand-in mind, so the menu cannot call RestoreBackup during a night. It protects a future async mind (FDDAnthropicMind).
4. The refusal reaches the player only as a Yes/No question (Yes does nothing). A plain notice needs a small menu helper; not built.
5. ResumeLoaded does not check whether the saved character is dead. A night is opened only for the active hero in AdvanceDay, so this is not expected to matter; not tested.
6. Ambushed rest: AdvanceDay only, judged normally (unchanged from before).

## 7. Team review and fact-finder asks
- Everyone who needs to look: the Systems Analyst (morning lines kept across a load; the Wait revival gap in 2 above; the autosave_previous mid-night state in 1).
- The Producer decides the refusal display (4 above) and whether a Wait revival belongs in the night's resume rule.

## 8. Ledger and records
- Done-list row 11 ("A night cut short picks up where it stopped"): state queued before this run; now built, compile only. The row is not marked tested. Row 10 untouched.
- unfinished row added: work/T007/packets/unfinished.md (last row of the table, piece T008 night resumes).
- No approvals recorded.

## 9. Files written
- work/T008/software_report_watchers.md (this file)
- work/T007/packets/unfinished.md (one row added)
- Game sources (not under work/): DDGameTypes.h, DDWatchers.h, DDWatchers.cpp, DDGameStore.h, DDGameStore.cpp, DDGameStore_World.cpp, DDMenu.cpp (Source/DelveDeeperTest/).

## ISSUES
- Open for the team: the three gaps in section 6 (autosave_previous mid-night, Wait revival on resume, refusal display). Owner: Producer, with the Systems Analyst.
- My background build b1leybd3k: closed. Succeeded (build_20261227T095049Z.log, up to date, 0 compile actions).
- The 093727Z failure (MorningSnapshot not found) is unexplained. The 094106Z success may already cover it. Owner: Software Engineer, next run, after one build.
- FACT-FINDERS: Development Systems Analyst - please look at: (a) morning lines persisted in the save and restored on load (is a morning page after a reload correct?); (b) a close mid-night after a Wait leaves the body Home, with no revival on resume (is this a gap for the GDD's Wait rule?); (c) an autosave_previous rotated mid-night (is a mid-night fallback acceptable?).
- STATUS: built
