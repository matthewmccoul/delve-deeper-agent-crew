piece: whole-game

Finish verifying Back after a death. The code is in; the test could not press Back or Begin on the creation page. Read first: `work/T008/software_report_sw-back-after-death.md` and the Analyst's answer (reply of T008-inquiry-systems-sw-back-after-death-1 under agent_design/tests/logs/). Back is in `DDMenuPages::Creation`, `DDMenuCreate.cpp`.

In this cycle: call `dd.form` before Begin; make `dd.click` log why it rejected each matching text; take a picture that includes the UI. If the page is too tall and the bottom buttons are cut off, keep the Buttons row in its own slot so it is always on screen, with the rest scrolling (a layout detail). Do not press buttons by id in place of a real press.

Accept when the test presses the real Back, sees the death page, creates a hero, and a second death shows the death page. Stop limit: two cycles.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.

Research answer: work/T008/fact_finding/inquiry-systems-sw-back-after-death-1.1-research.md. "Shot showui" is likely to include the menu but is not confirmed, so take one test picture and look at it before any check relies on it.

Also read `work/T008/fact_finding/sw-back-after-death.1-analyst.md` first: call `dd.form` before Begin, make `dd.click` say why it rejects, and take a picture that includes the menu. The menu code is in DDMenuCreate.cpp (`DDMenuPages::Creation`), not DDMenuShop.cpp. A test-only press-by-id needs the lead, so do not add one.
