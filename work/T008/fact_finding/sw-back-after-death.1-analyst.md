# Inquiry reply: T008-inquiry-systems-sw-back-after-death-1

**Version:** 1. **Task:** T008, piece whole-game. **Author:** Development Systems Analyst.

**Inputs read:**
- the inquiry brief and the job brief `work/T008/briefs/T008-sw-back-after-death.md`
- the SW reply `agent_design/tests/logs/T008-sw-back-after-death__20261227T001445Z.json`
- the editor log `work/unreal_logs/shots/test_t008_back_after_death_test_20261227T011810Z/editor.log`
- `DDTestInput.cpp`, `DDMenuCreate.cpp` (lines 685–781), `DDMenuStyle.cpp` (lines 135–219), `DDMenu.cpp` (frame at 50–85, Open, Rebuild, Save and Help pages)
- `Tests/dd_moves.py` (lines 255–284) and `Tests/t008_back_after_death_test.py` (imports only)

**Evidence:** STATIC (code reading), EXECUTED (the editor log of the 01:18Z test run, which I read but did not run), WEB (forum posts). I ran nothing. One python3 call was refused for lack of approval.

## Summary

Three separate causes look like one problem here. First, Back is probably not missing. It is most likely laid out below the bottom of a 933×742 viewport, so it is never drawn, and `dd.click` skips anything that was never drawn. Second, Begin has its own cause: its label reads "Cannot <reason>" until the form is complete, so searching for "Begin" cannot find it while anything on the form is wrong. Third, the pictures cannot show a menu. The shot helper calls `take_high_res_screenshot(1280, 720)`, which renders the 3D scene without Slate widgets, and that call is also where the "1280×720" came from. The best question it raises: should the next job fix the creation page so it fits the screen, which a player at this size needs too, rather than add a test-only way around the visibility check?

## What I noticed

**The UI's real size is 933×742, not 1280×720.** EXECUTED. The editor log, around lines 6831–6896, shows:
- the game runs inside the editor's level viewport, 933×742 Slate units at 289,134
- the death page panel fills that viewport
- `dd.click Switch` hovered and clicked a button at 311,324, size 889×35

So `dd.click` works on a button that is on screen. The 1280×720 figure in the SW's hypothesis is the picture size from `dd_moves.py:266` (STATIC). The SW's clipping guess is likely right, but the size it gave is wrong.

**Nothing on the creation page scrolls or shrinks.** STATIC.
- `SDDMenuFrame` puts the page straight into an `SBorder` (`DDMenu.cpp` lines 61–83).
- `Rebuild` only calls `SetPage(BuildPage())`.
- The creation page is `Column{Title, Row(three Panels), Buttons}`, and `Column` is a vertical box of AutoHeight slots.
- The left panel alone is a fixed 480-unit-tall preview plus a row of turn buttons, a heading and padding. The middle panel holds five sections (Name, Race, Gender, Look, Colour, with 44×44 swatches) and is probably taller still.
- The Save and Help pages use an `SScrollBox` inside a FillHeight slot, and the Save page keeps its Back button in a separate AutoHeight row below the scroll area. The creation page does neither.

My inference: the Buttons row sits below y≈742 and is clipped. A clipped widget is never painted, so its cached tick geometry stays zero, and `DdClick` drops it with `GetTickSpaceGeometry().GetLocalSize().IsNearlyZero()`. Supporting detail: "Neutral", "Warrior" and "+" were all found and pressed, and they sit higher on the page. If this is right, it is a real defect for a player at this window size, not just a test problem.

**"The page wasn't painted yet" is unlikely.** EXECUTED. `no button 'Back'` was logged about 3.5 s after `clicked 'New character'`, in the same frame the PASS row saw creation open.

**Begin fails for a second, separate reason.** STATIC plus EXECUTED.
- `BeginWords(F)` returns "Begin" only when `FirstProblem(*F)` is empty. Otherwise it returns `<ui.create.cannot> <reason>`, and the button is disabled.
- The test typed the name "Maren", picked Neutral and Warrior, and pressed "+" eight times. Nothing records how many points were left, and no `dd.form` line appears in the log.

So even with the row on screen, "Begin" might not match. **Nobody knows which cause applied to Begin in this run.**

**Why no picture shows a menu.** STATIC plus WEB. `unreal.AutomationLibrary.take_high_res_screenshot` is a HighResShot capture. Forum posts across engine versions say HighResShot and `Shot` leave out UMG and Slate, and that `Shot showui` (or `FScreenshotRequest` with its show-UI flag) includes them. I found no Epic documentation saying the same, and I have not checked UE 5.8 itself. **Unknown:** whether `showui` captures widgets added through `GameViewportClient::AddViewportWidgetContent` inside a PIE editor viewport. It probably does, since that is the game viewport's own widget layer, but nobody has tried it.

**What works.** EXECUTED.
- Switch → New character opens creation (PASS).
- `dd.type` filled the name box.
- `dd.click` found and pressed every widget that was on screen.

The input tools are sound. The failure is in layout and capture, not in the tools that press buttons.

## Patterns

The same thing happened with the giant chests (`temp_notes`): a test reported its result honestly, but the picture couldn't show what was being judged. Here the menu shots fail without saying why, because the capture can't include the menu at all. That is a pattern across pieces: **a picture-based check that cannot contain its subject** (inference).

There is a second repeat. The job brief named the wrong file for Back (DDMenuShop.cpp instead of DDMenuCreate.cpp), and the SW spent turns finding the right one. That cost is small, but briefs pointing at code locations have gone stale before. Observed once here; my belief that it repeats is an inference.

## Questions I asked

- **"What is the real size of the space this lives in?"** Answered from the log: 933×742. This changed the whole picture.
- **"Is this one failure or several that look alike?"** Several: Back's layout, Begin's label, and the picture's capture method.
- **"Who else would hit this?"** A player with a window about 740 units tall. That makes it a product issue, not only a test issue.
- **"What evidence is missing?"** A `dd.form` line before Begin, and `dd.click` saying why it rejected a match. Neither exists.
- **"Are we reinventing the wheel?"** Yes, partly. The Save page already solves "long content plus a Back button that stays visible".

## What I looked into

- My own WebSearch on HighResShot and UI, 2026-12-26. Consistent community reports, medium confidence. Not checked for UE 5.8.
- No helpers were sent. This run had Read, Glob, Grep and WebSearch only.

## The answer for the next brief

**Known:**
- The viewport is 933×742 (EXECUTED, editor.log).
- `dd.click` works on on-screen buttons (EXECUTED).
- The creation page has no scroll box or scaling (STATIC).
- Begin's label is "Cannot …" until the form is complete (STATIC).
- Pictures come from `take_high_res_screenshot(1280, 720)` in `dd_moves.py:266` (STATIC).

**Likely:**
- Back's row is clipped below the viewport and never drawn (STATIC inference).
- HighResShot leaves out the menu (WEB, medium confidence).

**Unknown:**
- Begin's actual text in that run.
- The creation page's measured height.
- Whether `showui` captures the menu frame in PIE.

**How to press the buttons:**
1. Best: make the buttons reachable, which fixes the player's problem as well (Proposal 1). `dd.click` will then work unchanged.
2. If a stopgap is needed: move the view with `dd.key` before clicking. Mouse-wheel scrolling will do nothing until a scroll box exists. Tab or arrow-key focus onto Back followed by Enter or Space is only worth trying if Slate's navigation reaches unpainted widgets, which I could not confirm.
3. Run `dd.form` immediately before `dd.click Begin`, so the log shows whether Begin read "Begin".

**How to get a picture of the menu:** take it with the UI included. Options are `Shot showui` through a console command, or a C++ `FScreenshotRequest::RequestScreenshot(path, /*bShowUI*/ true, false)` behind a test-only `dd.shot` command. Keep HighResShot for scene-only pictures. Then look at the picture and check that the menu is in it at the right size.

## Questions for the developer

1. Which window size should the creation page support? The editor viewport here is about 933×742. Should a shipped PC window be smaller than 720 tall?
2. If the creation page can't fit, which do you prefer: a scrolling middle area with the Back/Begin row pinned at the bottom, or the whole page scaled down to fit? This is a UI direction call.
3. Is a test-only "press by name" command acceptable? It would prove the code path works but not that a player can reach the button.

## Proposals

**PROPOSAL 1 (product fix, UI/UX and SW).** Lay out the creation page like the Save page:
- Put the three-panel row inside an `SScrollBox` in a FillHeight slot.
- Keep the Buttons row in its own AutoHeight slot underneath, so it always stays on screen.

Alternatives: an `SScaleBox` around the whole page, or a smaller preview (shorter than 480). This changes layout only, not rules. A UI direction choice is the lead's (question 2).

**PROPOSAL 2 (test diagnostics, SW).** Have `dd.click` log why it rejected each text that matched: zero geometry, not inside a Button, or a shorter text won. Next time "no button" will say whether the cause was clipping or the label. Test-only, no authority change.

**PROPOSAL 3 (pictures, SW).** Add a UI-inclusive screenshot path (`shot showui` or `FScreenshotRequest` with bShowUI) to `dd_moves.py` for menu checks. Test the PIE case first.

**PROPOSAL 4 (test-only press-by-id, optional; flag: it lowers the test's bar).** Add `dd.press <button key>`, which calls the action for a key in `UDDMenu::Buttons` directly. Use it only where a row says "not player-reachable verified". This would let a test pass on a button a player can't reach, so the lead should decide (question 3).

**PROPOSAL 5 (briefs, Producer).** Briefs that name code locations should say "near" and name the symbol, for example "Back in `DDMenuPages::Creation`, DDMenuCreate.cpp", rather than giving a file and line from memory.

Sources:
- [HighResShot with UUserWidget](https://forums.unrealengine.com/t/highresshot-with-uuserwidget/49110)
- [No UMG on HiResShots?](https://forums.unrealengine.com/t/no-umg-on-hiresshots/316283)
- [Taking ingame screenshots including UMG elements](https://forums.unrealengine.com/t/taking-ingame-screenshots-including-umg-elements/347903)
- [Capture Screenshot with HUD included?](https://forums.unrealengine.com/t/capture-screenshot-with-hud-included/295705)
- [F9 behaves differently than the shot command](https://forums.unrealengine.com/t/f9-behaves-differently-than-the-shot-command/462139)

STATUS: done
OUTPUTS: none
ISSUES:
- Software Engineer: in the next cycle, call `dd.form` before Begin, add rejection reasons to `dd.click`, and take a UI-inclusive picture. The brief's "DDMenuShop.cpp 753–756" should read DDMenuCreate.cpp, `DDMenuPages::Creation`.
- UI/UX Designer and lead: decide how the creation page fits about 740 units of height (scroll with pinned buttons, or scale).
- Lead: whether a test-only press-by-id is acceptable (Proposal 4). Also still open from the SW: Esc on the death-origin creation page, and where Back should go by default.
- Producer: the creation page's height was never measured. A UI-inclusive picture or a geometry dump of the Buttons row would settle it.
- FACT-FINDERS: research team. In UE 5.8, does `Shot showui`, or `FScreenshotRequest::RequestScreenshot` with bShowUI=true, capture Slate widgets added through `GameViewportClient::AddViewportWidgetContent` while running in an in-editor PIE viewport, and where is the file saved? Every menu check in T008 depends on a picture that can contain the menu, and the current HighResShot pictures cannot.
