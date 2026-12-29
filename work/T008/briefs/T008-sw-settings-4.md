piece: settings

The packaged game was built and opened tonight, so the Shipping compile and link of the Settings page are proven. One thing in it does not work, and the Producer found the cause.

What happened: the first start wrote `FrameRateLimit=60` and `GraphicsDefaultsVersion=1` to `GameUserSettings.ini`, but every `sg.*Quality` line stayed at 3 (Epic). The new default, Medium, never took hold, and the marker now says it did.

The cause, from the engine source (`GameUserSettings.cpp`): `ApplyNonResolutionSettings` calls `Scalability::SetQualityLevels` only when `GEngine->IsInitialized()` is true. `UDDMenu::Initialize` in `Source\DelveDeeperTest\DDMenu.cpp` runs while the engine is still starting, so that step is most likely skipped, and `SaveSettings` then writes the old levels back.

Do this:
1. Make Medium really apply on the first start and get saved: either wait until the engine has started, or set the levels through `Scalability::SetQualityLevels` and save them. Your choice; the simplest that works. Write the marker only after the levels read back as Medium (`Scalability::GetQualityLevels`), and log one line, `DDEVENT graphics_defaults quality=<n> fps=<n>`.
2. Raise the marker to 2, because a file written by tonight's package holds 1 with Epic in it. A player's later choices must still stay as they are.
3. Check in the same read that a press on the Settings page saves the quality: there the engine has started, so it should be right already. Say what you find.

Project: `C:\src\a8_freeform_unreal\DelveDeeperTest`. Change `DDMenu.cpp` (and its header if you must) and nothing else. Build the editor target once. An editor test can't show this, because the editor keeps its quality in another file: the Producer proves it with the next package. Report: a new section in `work/T008/software_report_sw-settings.md` if that file is there, else `work/T008/software_report_sw-settings-4.md`. Already answered: `work/T008/fact_finding/sw-settings-3.1-producer.md`. When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 2400 seconds. End with STATUS, OUTPUTS and ISSUES.
