# The dragon run (T009): what the Producer does at each of the lead's words

The lead's order is in `producer_talk.md`, "Entry: the knock knock dragon run". Nothing here starts before the lead's words. The dragon is made in `C:\src\a7_submission`, a copy of the 1:43 PM build. The lead's names: A7 copy 1 is `C:\src\a8_freeform_unreal` (Monday's dragon), A7 copy 2 is `C:\src\a7_orb2` (the orb), A7 copy 3 is `C:\src\a7_submission` (the new dragon, the hand-in). The folders keep their names.

**Before saying it is ready:** in `C:\src\a7_submission` itself, one build, one opening of the game, the recorder, and `[start test]` with Rowan have each been tried; `orchestration/unreal_project.conf` says `C:\src\a7_submission`; the usage meter has been read; `STOP_RECORDING` and `END_TEST` are not in this folder; the chat feed for the Systems Analyst is set (`producer_talk_live.py T009 --chat <this chat's record> <byte>`).

**[start dragon]**
0. Look first: the conf says `C:\src\a7_submission`; no editor is open and the hands are stopped; no `END_TEST`, `STOP_RECORDING` or `ALARM_ON`; every lane line is `[ ]`; the usage meter is read and entered.
1. Recorder, background Bash: `exec python -I C:/src/Rep-One/dragon_run/record.py`. See that it prints RECORDING.
2. Wait 10 seconds.
3. The request desk and the Status Checker (Monitor tool), the Dev Theatre (background Bash) and a fresh crew chat window (on the left, on top; it places itself), all for T009. If a T009 crew chat window is already open, close it first and open a new one, so the chat starts empty. The alarm needs the Status Checker.
4. The four lanes, each its own background Bash, in the crew folder: `exec python3 -I orchestration/lane.py T009 <lane>` for `dragon-model`, `dragon-words`, `dragon-place`, `dragon-game`.
5. Nothing is asked of the lead. The Producer goes on telling them what happens.
6. A rejection stops at the Producer's desk: `request_desk.py T009 rejected <id>` for the Systems Analyst's three answers, and the CTP goes out beside it. Then it goes to the maker, or back to the reviewer, with a line saying why: a new brief and a new line in the lane. A line that was put off is made `[ ]` again.

**When the QA Tester, the Style Guide Agent and the Critic have approved:** the Producer reads `work/T009/analysis/open_questions.md` and answers what is still open for the dragon in one line each, then makes the file `work/T009/checker/ALARM_ON`. The Status Checker plays the alarm within seconds, on a loop. `[alarm off]` or `[stop alarm]` stops it by a hook.

**[start test]:** background Bash: `DD_UNREAL_TIMEOUT_S=1800 bash orchestration/unreal_test.sh rowan_play.py`. Minimize the crew chat window, which covers Rowan's health.

**[end test]:** make the file `C:\src\Rep-One\dragon_run\END_TEST` (the game closes), then `C:\src\Rep-One\dragon_run\STOP_RECORDING` (the video is joined and saved in `C:\Users\matth\Videos\dragon_run`). Then save the crew chat beside it, under the same name: `python -I -X utf8 <crew folder>/orchestration/crew_chat.py T009 --save "C:/Users/matth/Videos/dragon_run/<video name>_crew_chat.txt"`.

**Afterwards:** the search of what every agent opened (assignment_7_plan.md, section 2.2), and `unreal_project.conf` back to `C:\src\a8_freeform_unreal` once it is handed in.
