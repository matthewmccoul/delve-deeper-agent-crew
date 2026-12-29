# The two scripts as they were before builds went first (December 25, 2026, 8:10 AM Eastern)

Waiting builds now go before waiting tests, because tests in a row kept every build out for twenty minutes. To put the old way back, copy the two files here over the ones of the same name in `orchestration/`.

`unreal_window.ps1` is here too, as it was before the test script began to minimize the floating Content Browser, which lay over the game and took the clicks.

Changed again on December 25 at 11:12 AM Eastern: the longest wait for a turn is 30 minutes and not 8. To go back, set `DD_TURN_WAIT_S:-1800` to `DD_TURN_WAIT_S:-480` in `orchestration/unreal_common.sh`.
