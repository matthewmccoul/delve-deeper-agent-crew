# Keeps the Unreal editor open for HOLD_SECONDS after a test finishes, so its window can be seen and screenshotted,
# then closes the editor. Run by orchestration/unreal_test.sh as the last command in -ExecCmds, after the test script.
# A test that plays longer says so at its top: import os; os.environ["DD_HOLD_SECONDS"] = "180" (300 at most).
# It uses the editor's own tick, so the window stays responsive during the hold.
# If the editor rejects the hold, it closes at once, so a run never waits for the time limit.
import os
import time
import unreal

try:
    HOLD_SECONDS = min(300, max(45, int(os.environ.get("DD_HOLD_SECONDS") or 45)))
except ValueError:
    HOLD_SECONDS = 45
_start = time.time()
_handle = None


def _close_editor():
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


def _tick(delta_seconds):
    if time.time() - _start < HOLD_SECONDS:
        return
    try:
        unreal.unregister_slate_post_tick_callback(_handle)
    except Exception as error:
        print("unreal_hold: could not unregister the tick: %s" % error)
    print("unreal_hold: %d seconds passed; closing the editor" % HOLD_SECONDS)
    _close_editor()


try:
    _handle = unreal.register_slate_post_tick_callback(_tick)
    print("unreal_hold: holding the editor open for %d seconds" % HOLD_SECONDS)
except Exception as error:
    print("unreal_hold: could not hold the editor open (%s); closing now" % error)
    _close_editor()
