piece: switch
You found that the editor's own Content Browser lay over the Switch button and took the test's clicks (`work/T008/sw_switch_report.md`). The test script now minimizes that window by itself in every run (`orchestration/unreal_window.ps1`; it writes "minimized the floating Content Browser" in the run's `window_log.txt`).

So do it once as a player would: a hero dies, the death page opens, a mouse click on Switch opens the list, a click on another hero brings that one into play. One picture of the list. If the click now goes through, take out the temporary probe in `DDMenuShop.cpp` (near line 598), build, and that is the end of it. If it doesn't, say what the log shows was under the pointer.

`sw-fallen` has just changed what happens when a hero dies; its reply is the newest word on that page.

Write your report to `work/T008/software_report_sw-switch-2.md`, and to no other name.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
