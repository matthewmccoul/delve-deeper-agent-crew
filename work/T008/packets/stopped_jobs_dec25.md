# Where the eight stopped jobs were, December 25, 2026, about 7:00 PM Eastern

The Producer stopped these by hand because the week's tokens were nearly gone. The last words of each engineer are below, as they wrote them. Files that they changed are on the disk.

## sw-seer-north
Stream: `work/T008/live/T008-sw-seer-north__development-software-engineer__20261225T225306Z.jsonl`

> The game now needs a race and the helper does not pass one, so every hero-start fails before any seer code runs. The fix is a small change to the shared helper. First I need to know what `_stats` produces and whether human accepts it.

> Human accepts the helper's stats (14 and 9 fall in its 6–15 start range) and allows all three classes. I'll make the one-line change to the shared helper, so the seer test can start a hero.

> The test script is changed. Before I run the seer test again, I'll rebuild so the test runs against current sources, since other engineers may have edited files since build 3.

> The build is EXIT=0 and up to date (log `work/unreal_logs/build_20261225T235528Z.log`). Now the seer test, once, in the background.

## sw-outline-4
Stream: `work/T008/live/T008-sw-outline-4__development-software-engineer__20261225T225008Z.jsonl`

> The look ids, colour indices, point-buy and class rules all pass on paper. One thing is left: `start_hero` ignores the result of `new_game`, and `NewCharacter` returns false straight away when there is no game. I'll check the editor log for the new_game call.

> The summary left one open item: `start_hero` ignores the `new_game` result. I'll read that part of the test script before changing anything.

> The `call` helper returns `(True, value)` whenever Python doesn't raise, so `ok_c` only says the call didn't throw. The real refusal flag sits inside the returned tuple, and the log's `new_character: None` came from that gap. I'll make `start_hero` read the flag and log the raw results (new_game, has_game, new_character) so the next run shows the cause.

> Next, one build to confirm the shared build is current before the test run.

## sw-hand-5
Stream: `work/T008/live/T008-sw-hand-5__development-software-engineer__20261225T225304Z.jsonl`

> While the dump runs, I'll re-read the tint code I'll need to edit.

> The retry did not fix it: `new_character` still returns None, and the dump file is stale from the first run. I need the refusal reason, so I'll check how the store's `new_character` reports failure.

> The dd_moves helper passes an extra `"human"` race argument, and my call omits it. I'll check the helper's signature to see whether to reuse it.

> The live `new_character` takes a race argument as the seventh parameter, and the hero must be placed by `apply_active()`. My script predates both. I'll align the call with dd_moves.

## sw-after-death
Stream: `work/T008/live/T008-sw-after-death__development-software-engineer__20261225T215227Z.jsonl`

> The types match, so I can't see the cause by reading. The harness drops the exception text, which is why the failure is uninformative. I'll make the harness keep that reason so the next run says what failed. This is a small diagnostic change in my own harness edit.

> The harness now keeps the reason. Before starting another run, I'll check that no other agent's editor session is open.

> Several other agents' tests are running right now. I'll check the one-editor note before starting my run.

> The wrapper queues runs itself, and run 4 failed oddly at its first step, which the note says is worth one more run. Only the Python harness changed, so no build is needed. I'll start the test once in the background.

## sw-races-3
Stream: `work/T008/live/T008-sw-races-3__development-software-engineer__20261225T225154Z.jsonl`

> Line 126 is an ordinary colour conversion, so the crash is probably an invalid object reached through the delegate, not a bug in that line. Before digging further, I'll look at the four pictures taken before the crash.

> All four pictures show the town, not the creation page. The page never opened, and the clicks landed on the town. The run then crashed in `new_character`. I'll read the code on the crash path before changing anything.

> The crash is reached through `OnChanged.Broadcast()` inside `NewCharacter`, which runs `Refresh` and then `ApplyTints`/`TintPart`. The reported line is probably inexact after optimisation. I'll read `TintPart` to see what it dereferences.

> Line 301 guards the mesh before the code that crashes, so the log will say more. I'll search the editor log for the hand-tint events leading up to the crash.

## sw-talk-hooks
Stream: `work/T008/live/T008-sw-talk-hooks__development-software-engineer__20261225T185010Z.jsonl`

> Line 217 is `OnChanged.Broadcast()`. So the crash is in a listener on that delegate, not in character creation. I'll read the log around the crash.

> The crash is an access violation in `DDViewArms.cpp:126` (`ArmsTintsFor`). It is reached from `OnChanged` → `UDDViewArmsComponent::Refresh` → `ApplyTints`, so the hands-view code crashes whenever the store broadcasts. That is another engineer's code. I'll read the lines to confirm the cause before I report it.

> The crash is in the hands-view code (`DDViewArms.cpp`, another engineer's file). But the first `new_character: None` failures happened earlier, at 23:50, before the crash. I'll check the log at that point.

> Nothing in the log explains the `None` at 23:50:25. The next thing to check is the helper: whether `store()` returned nothing, which would make `call` return `None` without any error. I'll read the helpers in `dd_moves.py`.

## sw-trap-looks
Stream: `work/T008/live/T008-sw-trap-looks__development-software-engineer__20261225T225058Z.jsonl`

> The top level has 11 sections, and the trap lines should sit inside one of them. I'll check the nested keys.

> The trap-line keys are not under `traps`, so I'll search the whole file for them.

> The trap lines are present in `words.json`, which parses. Next I'll check on the background test.

> The output file is still empty, so the test is still running. I'll wait a few minutes before looking again.

## sw-toll
Stream: `work/T008/live/T008-sw-toll__development-software-engineer__20261225T205536Z.jsonl`

> Only my own shell matched, so no launcher of mine is running. I'll relaunch the allied test once, in the background, with the editor visible.

> While the allied run goes, I'll read the report so I can bring its allied and hostile entries up to date.

> The report is out of date in three places: the allied run 2 entry, the hostile entry, and the cause of the `new_character` failure. I'll correct the allied entry now, while the run is still going.

> The run is still going and its output file is empty so far. I'll give the editor a couple of minutes, then check the results file the script writes as it goes.
