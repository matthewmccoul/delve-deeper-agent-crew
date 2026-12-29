# Report: what ends a UE 5.x PIE session by itself (BeginTearingDown / bSessionEnded=true)

## Answer
Not determined. No source we could read says what sets `bSessionEnded=true`, or shows that a window focus change or a second editor command ends PIE. The only documented ways to end PIE from code are explicit end-play requests. The likeliest automated trigger is the automation/functional-test framework ending PIE, but nothing in our logs or game code confirms it for these runs.

## Findings
- Our logs (second-hand, from the reply): the -3-1 reply reports two teardowns, "BeginTearingDown UEDPIE_0_DemoLevel" with "bSessionEnded=true", at 05:48:55.826 UTC (12:48:55 AM ET, run 054823Z) and 05:20:17 UTC (12:20 AM ET, run 051558Z). I confirmed the 05:48:55.826 line in the reply text. I did not open editor.log (the reply cites about lines 6415-6427 and 12939-12944). Source: agent_design/tests/logs/T008-inquiry-systems-sw-chest-lock-3-1__20261227T055543Z.json.
- The same reply says no test script calls end-play before the teardown; its only end-play call is `finish()` -> `editor_request_end_play` (dd_moves.py:350), which runs after the teardown. Not independently checked.
- Game code: a grep of DelveDeeperTest/Source found no RequestEndPlayMap, EndPlayMap, or EndPIE call. The only exit path is DDMenu.cpp:772-782 (Quit calls Hooks.QuitGame, else FPlatformMisc::RequestExit). QuitGame is left unbound (DDMenu.cpp:189, 774; DDMenu.h:58).
- Automation (Epic forum, Apr-May 2025): Blueprint functional tests reuse one PIE session; loading each map ends the previous PIE, and PIE shuts down when the run finishes. Fix: bind `FAutomationTestFramework::Get().OnTestEndEvent` and call `GUnrealEd->RequestEndPlayMap()` unless `KeepPIEOpen()` is set (C++ only). https://forums.unrealengine.com/t/functional-tests-trigger-pie-but-do-not-end-it/2527026 . No engine version is stated.
- Teardown crash, same-call stop and start (GitHub, BoundHound issue #28, opened Nov 17 2026, UE 5.8 launcher build): `stop_pie()` followed by a new play start in the same Python call crashed the editor, with "BeginTearingDown" then an IsSet() assert. The fix in v1.0.1 (PR #29) rejects a start while a session is running, queued or ending. Workaround: end the call so the engine ticks, then start in a new call. This is a third-party plugin's own request path, not an engine-initiated teardown. https://github.com/exetorius/BoundHound/issues/28
- Window close path (forum post, June 2024, no engine version, no replies): claims closing the PIE window calls `UEditorEngine::EndPlayMap`, then `TeardownPlaySession`, then `UWorld::BeginTearingDown`. The poster says this order looks backwards. The page does not describe a Quit Game node. https://forums.unrealengine.com/t/player-state-copy-properties-event-is-called-when-window-is-shutting-down/1919708
- Official: `UEditorEngine::RequestEndPlayMap()` "Request that the current PIE/SIE session should end" (UE 5.9 API page, per n1). Python runs only in the editor, not inside PIE (official scripting docs, per n3).

## Where the notes disagreed
- Forum thread authorship: n3 calls the April 2025 thread "Epic staffer" and "official-ish". I read the page: the replier has an "EG." prefix, but no staff label or Epic statement appears in the text. Treat it as unofficial.
- Focus: n1 and n2 found no source linking focus to PIE stops. n4 cites a "LogSlate: Updating window title bar state" line before the 05:20 teardown. The reply itself calls this an inferred hint. I could not check editor.log, so it stays unconfirmed.
- Window-close path: n4 says the forum post says a Quit Game node calls EndPlayMap, and calls the forum path "the most plausible route". I read the post: it covers window close only, is from 2024, has no replies, and the poster disputes the call order. The claim is unconfirmed for UE 5.8 and should not carry the answer.
- Teardown crash: n2 gives it a date of Nov 2026 and implies a general case. The page shows one third-party plugin on UE 5.8, a start-while-stopping race. It is a real example of a second command during teardown, but not proof that the engine ends PIE on its own.

## Notes check
- n1, n2, n3 and n4 are all present. Nothing is missing. The folder also holds q1-q4 and review files, which are not in my list and were not read.

## Not found
- What sets `bSessionEnded`, or what `BeginTearingDown` callers exist in engine source. The engine source was not read.
- The editor.log lines around both teardowns (not opened). Whether the focus/title-bar line is the trigger.
- UE-164222 and UE-355954 (403 in n1; not opened by me).
- Whether `KeepPIEOpen()` and the OnTestEndEvent hook still exist unchanged in UE 5.8.
- Whether `set_keep_python_script_alive` affects PIE.
- Whether a dd.click could hit "Quit to desktop" (not checked).

## Unsure (our inference, not stated by any source)
- The most likely candidates, in order: an automation or functional-test end-of-test call; a window-close request from the editor; a second play request during teardown. The next step is to read the editor.log lines before each teardown and see which of these came first.
