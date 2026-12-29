# Keeps the Unreal editor open for HOLD_SECONDS after a test finishes, so its window can be seen and screenshotted,
# then closes the editor. Run by orchestration/unreal_test.sh as the last command in -ExecCmds, after the test script.
# A test that plays longer says so at its top: import os; os.environ["DD_HOLD_SECONDS"] = "180" (1800 at most).
# A test made with Tests/dd_moves.py says when it is over (DD_TEST_DONE), and the editor closes 5 seconds later, so
# the next one in line does not wait for nothing (the Producer, 2026-12-25).
# It uses the editor's own tick, so the window stays responsive during the hold.
# If the editor rejects the hold, it closes at once, so a run never waits for the time limit.
import os
import time
import unreal

try:
    HOLD_SECONDS = min(1800, max(45, int(os.environ.get("DD_HOLD_SECONDS") or 45)))
except ValueError:
    HOLD_SECONDS = 45
_start = time.time()
_handle = None
_done_at = None


def _close_editor():
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


def _tick(delta_seconds):
    global _done_at
    if _done_at is None and os.environ.get("DD_TEST_DONE"):
        _done_at = time.time()
    over = _done_at is not None and time.time() - _done_at > 5
    if not over and time.time() - _start < HOLD_SECONDS:
        return
    try:
        unreal.unregister_slate_post_tick_callback(_handle)
    except Exception as error:
        print("unreal_hold: could not unregister the tick: %s" % error)
    print("unreal_hold: %s; closing the editor" % ("the test is over" if over else "%d seconds passed" % HOLD_SECONDS))
    _close_editor()


try:
    _handle = unreal.register_slate_post_tick_callback(_tick)
    print("unreal_hold: holding the editor open for %d seconds" % HOLD_SECONDS)
except Exception as error:
    print("unreal_hold: could not hold the editor open (%s); closing now" % error)
    _close_editor()
