# Systems Analyst inquiry: settings, the marker-1 rule

Version 1 · Task T008 · Author: Development Systems Analyst · Inquiry T008-inquiry-systems-sw-settings-4-1
Inputs read: `work/T008/briefs/T008-sw-settings-4.md`, `work/T008/software_report_sw-settings.md` (searched for Epic, marker and package), `work/T008/fact_finding/sw-settings-4.1-producer.md`, `DDMenu.cpp` lines 1320–1505. I searched the reply log `T008-sw-settings-4__20261228T015650Z.json` but did not read it, because it is one long line; the report says the same things.
Evidence: STATIC (reading code and records). I sent out no helpers and ran no web searches, because the records already answered the question.

## Summary
No. A marker-1 file that reads Epic is not always the untouched default. A player who pressed Epic on the Settings page in the 8:53 PM package would leave a file that looks exactly the same. In principle the engineer's rule could reset one choice a player made. In practice it resets nothing, because the Producer's record says only one marker-1 file was ever written. The Producer wrote it at about 8:54 PM and never opened the Settings page, and that file has since been replaced by the lead's own file, which has no marker. A bigger reset is waiting on that unmarked file: the new code gives it all the defaults once, not just quality.

## What I noticed
- **Two histories, one file (observed in code).** The 8:53 package always wrote marker 1 with every `sg` line at 3, because of the startup bug in the brief. `PressSetting` (`DDMenu.cpp` 1474–1505) applies and saves after the engine has started, so pressing Epic there would have saved `sg`=3 as well. The two cases leave the same bytes on disk. The engineer saw this too (report line 204).
- **Any other level in a marker-1 file must have been the player's choice (inferred).** A press of Low, Medium or High would have saved that level, because the engine had started by then. Leaving those files alone (line 1443) is right.
- **How many marker-1 files exist (observed, from the Producer's record).** One run, Settings page never opened, file then swapped back for the lead's. So the Epic-chosen case has no real file behind it today. It would only appear if someone started the 8:53 package again and pressed Epic before the next package replaces it.
- **The larger reset is the unmarked file (observed in code).** `Done < 1` makes `bApplyDefaults` true whatever the file holds. Quality, the frame limit, VSync and the window mode all go back to the defaults once. That is the intended migration (report line 17: "Existing players with an earlier file (Epic, no limit) get the defaults once"). I infer it takes away nothing the lead chose, because the earlier packages seem to have come before the Settings page. I could not confirm when the page first shipped in a package.
- **One unchecked assumption (inferred).** The rule relies on `Scalability::GetQualityLevels()` already holding the file's `sg` values at the moment `UDDMenu::Initialize` runs. If the engine has not yet loaded `[ScalabilityGroups]` from `GameUserSettings.ini` by then, a marker-1 file saved at High would read as the engine default of 3 and be reset by mistake. I think the engine does load them earlier, but I have not checked. The next package can check it.
- **A loop the rule could fall into (inferred).** If the readback ever fails, for example because the levels still don't take hold, the marker stays below 2. Every start then resets an Epic file to Medium, including an Epic the player chose afterwards. The Warning log line would show it.

## Patterns
This is the third round on settings in which the question could only be settled in the package, never in the editor (see the report's NOT RUN lines). The editor keeps its quality in a different file, so every migration question gets reasoned out statically and then waits for the Producer's next package. That is fine for a feature this small, but it is why a question like this one had to be asked at all.

## Questions I asked
- *Who is affected by this?* Nobody, by the Producer's record. That changes the question from "is the rule correct?" to "is it worth more code?".
- *What would change if we did nothing?* If marker-1 files were simply left alone, the one known file (now gone) would keep Epic. Either way of handling it costs about the same.
- *What is the worst case?* Someone who chose Epic gets Medium once and has to press Epic again. After that the marker reads 2 and their choice stays. It is minor and easy to undo.

## Questions for the developer
- Has anyone besides the Producer started the 8:53 PM package and pressed Epic on its Settings page? If not, the case is empty.

## Proposals
PROPOSAL: Keep the engineer's rule as it is. The only case it gets wrong has no real file behind it, and the worst result is one press to undo. The other option is to treat marker 1 like marker 2 and leave it alone. That is just as cheap, but it would keep the bug's Epic in any stray marker-1 file. Neither option changes a constraint or anyone's authority.
PROPOSAL: Add three checks to the Producer's next package check. Load a marker-1 file saved at High (`sg`=2) and confirm it stays at High; that tests the assumption about load order. Then check that the log shows `DDEVENT graphics_defaults` at Log level and not Warning, and that `GraphicsDefaultsVersion=2` is on disk, which rules out the reset loop.

STATUS: done
OUTPUTS: none
ISSUES: Producer – optional High-at-marker-1 and readback checks in the next package (proposal above); Producer/lead – confirm no one else ran the 8:53 PM package and pressed Epic.
