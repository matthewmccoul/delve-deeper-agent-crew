# Development Systems Analyst: thoughts on inquiry T008-inquiry-systems-analyst-failure-06-1

version 1 · task T008 · author: development-development-systems-analyst
inputs read: the inquiry brief; `orchestration/unreal_build.sh`; `orchestration/unreal_common.sh`; `work/T008/software_report_sw-errands-3.md`; `work/T008/analysis/failure_report_06.md` (the exit-code lines and "Not checked"); grep across 85 `software_report*.md` files and the live streams for Dec 27 UTC; build-evidence lines in 14 software reports.
evidence label: STATIC (inspection and grep). Nothing was run.

## Summary
Yes, the wrapper says "exit code 0" for a failed build every time, and it does so on purpose. `unreal_build.sh` ends with `exit 0` (line 23) whatever happens. It puts the real result of Build.bat in its last printed line, `EXIT=<code>`. So the "completed (exit code 0)" in Claude Code's background-job message only means the wrapper finished. It says nothing about the build. sw-errands-3 read this correctly. Of tonight's "built" replies I checked, none trusted that message: every one quoted `EXIT=` or `Result: Succeeded` from the log, and several also checked the DLL's date. The bigger hidden risk is a different one: builds that say "Target is up to date" with 0 actions, in a tree that many lanes edit at once.

## What I noticed
- **The wrapper always exits 0. Observed, STATIC.** `unreal_build.sh` line 16 saves Build.bat's code into `rc`. Line 22 prints `EXIT=$rc` and line 23 runs `exit 0`. The refusal path does the same thing (`unreal_common.sh` line 7: it prints `EXIT=126` and exits 0). The file's own header says the last line is `EXIT=<code>`. This looks like a choice made so agents read the printout, not a bug. But the background layer shows only the shell's exit status, so it says "completed (exit code 0)" every time. That message appears 186 times in 72 live streams from Dec 27 UTC alone.
- **The `EXIT=` line is reliable as far as the records show. Observed.** `run_win` returns `$p.ExitCode` from PowerShell, and it reads `$p.Handle` first, which is the usual fix for PowerShell's ExitCode coming back empty. Failed builds tonight did report `EXIT=6`. Examples: sw-flee 075525Z, sw-map-marks-4 031658Z, sw-talk-in 051217Z, sw-seer-north 000236Z, sw-look-3 build 1. I found no case of `EXIT=0` next to `Result: Failed`. One gap is inferred, not seen: if PowerShell ever returned an empty ExitCode, `exit $null` would print EXIT=0.
- **sw-errands-3's own case.** Its background job's output file was 0 bytes, and its logs say Failed (`software_report_sw-errands-3.md` lines 19 and 23). The empty output file is not explained. The wrapper always prints at least `log:` and `EXIT=`, so an empty file means the printout was lost or read from the wrong place. That is in the background-job layer, not in the script. I could not find out why.
- **How engineers back up "built". Observed, and a strength.** Across the reports I checked, engineers quote the log line and often more:
  - sw-fewer compared the DLL's date with the source files' dates;
  - sw-map-marks-4 grepped the `.pdb` for one of its own symbols;
  - sw-talk-in said plainly that two of its files had no compile line, so they were not verified.

  I found no "built" reply that rested only on the background message. But my sample was the reports whose build lines matched a grep, not all 48 "built" reports. I did not read each one's whole build section.
- **A small correction to failure_report_06. Observed.** It says the scripts have "no build turn" (line 22). That is wrong: `take_turn build` (common.sh lines 77–103) gives builds priority over tests. It does give up after 60 minutes ("going on anyway"), so a build and an editor can still overlap. The failure analyst said it had not read the scripts (line 53).

## Patterns
- **The danger is not a false "Failed → 0". It is a stale "Succeeded". Inferred.** Many lanes edit one tree. UBT's adaptive builds compile only the files that changed, so a "Succeeded" or "up to date" build can leave out files nobody touched. sw-errands-3 saw this itself: DDGodsAct.cpp:58 was still broken but missing from the newest logs, because that file was not recompiled (line 25). sw-night-2 claimed nothing new from a build run in its own job. It leaned on an older build (011759Z) from earlier in the task (line 85).
- **The same message appears for every outcome, so it carries no information. Inferred.** It has not misled anyone in the records yet. But each new agent has to learn that, and failure_report_06 passed the rumour on as "not verified".

## Questions I asked
- *What is this, really?* A report about one oddity turned out to be a choice in how the wrapper reports results. Asking that question is what moved me from "bug" to "design choice".
- *Who benefits, and who is harmed?* It helps: one printout carries the log path, the error lines and the real code. It harms: any reader that looks only at the exit status, which includes the background-job message and any future script or checker.
- *What would change if…?* If the wrapper passed on Build.bat's real code, the background message would tell the truth. But the refusal path and timeout 124 would then show up as job failures. That might be wanted.

## What I looked into
No helpers and no web searches. The question could be answered from two scripts and the reports. The PowerShell handle point comes from what I already know, not a search: confidence medium.

## Questions for the developer
- Was `exit 0` chosen on purpose, so that agents read the printout instead of a bare code? If so, should the role files or the run-command note say: "the background job always says exit code 0; read the `EXIT=` line"?

## Proposals
- **PROPOSAL A (changes orchestration, so the user decides):** end `unreal_build.sh` with `exit $rc`, so the background message matches the build. Alternative: leave the script alone and add one line to the T008 run-command temp note (the Producer can do that).
- **PROPOSAL B (no change of authority):** in briefs, define "built" as `Result: Succeeded`, plus either a compile line for the files you changed or a DLL newer than them. Most engineers already do this. Writing it down closes the "up to date" gap.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: correct failure_report_06 line 22 ("no build turn"); `take_turn build` exists, with a 60-minute fall-through.
- User: whether `unreal_build.sh` should exit with Build.bat's code (Proposal A); orchestration is theirs.
- Unresolved: why sw-errands-3's background output file was 0 bytes. Not found in the records. The owner is whoever runs the background-job layer (Producer, then user).
