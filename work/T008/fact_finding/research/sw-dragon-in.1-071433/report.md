# Report: can a Python editor test read the Dev Theatre HUD feed on screen?

## Answer

Not directly, as far as any source shows. No documented Python API reads back what `DrawText` drew on the HUD canvas. But the feed words are stored in the game, so a small C++ change would let a Python test read them. That is the route I would put in the brief. It checks the stored words, not the pixels. A screenshot comparison checks the pixels but cannot tell which words appeared. Whether the editor-side test can reach objects in a running (PIE) session is unverified.

## Findings (checked against source or docs)

- Feed words are stored in `ADDDemoDirector::Messages`, a `TArray<FDDDemoMessage>` (DDDemoDirector.h:130). Each entry is a Speaker and a Text.
- The array keeps only the last 7 entries: `while (Messages.Num() > 7) RemoveAt(0)` (DDDemoDirector.cpp:886-888).
- The only accessor is `const TArray<FDDDemoMessage>& GetMessages() const`, a plain C++ getter (DDDemoDirector.h:51). It has no UFUNCTION or BlueprintCallable, so Python cannot call it as things stand. The `UFUNCTION()` at DDDemoDirector.h:88 is not checked.
- The log line is `"[Demo] %s: %s"` (DDDemoDirector.cpp:890). This is the line the current test checks.
- The HUD builds the feed each frame from `Director->GetMessages()`, falling back to finding the director in the world (DDDemoHUD.cpp:1005-1010). Rows are drawn with `DrawText` at :1074, and the feed is 56% of the clip width (:1031).
- On screen, the speaker tag is hidden when the speaker is empty, "Demo", "Log" or "Info", so only the text shows. Other speakers show "Speaker: Text" (DDDemoHUD.cpp:1019-1020). The log line therefore does not match the screen text. A read-back must apply the same rule.
- Precedent for a Python test hook: `DebugApplyActiveCharacter` is a `UFUNCTION(BlueprintCallable, Category = "DD|Test")` added "so dd_moves.py can reach it" (DDDemoGameMode.h:24-26). A feed getter could follow the same pattern. (This precedent was found by me; no note mentioned it.)
- UE 5.8 Python API, `unreal.HUD` (dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/HUD): `draw_text()` draws only. No method returns drawn text or canvas contents. The only text query is `get_text_size()`, which returns dimensions. The canvas is valid only inside `receive_draw_hud`.
- The Python editor-test guide (UE 5.9 docs, dev.epicgames.com/documentation/unreal-engine/write-editor-tests-with-python-in-unreal-engine) lists no text-reading call. It documents `take_high_res_screenshot` plus `compare_image_against_reference`, which is a pixel comparison.
- Job timing: the log file name is 11:52:45Z (6:52 AM Eastern), and `duration_ms` is 1271848 (about 21.2 min). Together they give about 7:14 AM Eastern. This assumes the file name marks the start. The other jobs' file names match their listed start times (for example, world-dragon 11:38:19Z against a 6:39 AM listing), which supports that reading, but I did not find the convention written down.

## Where the notes disagreed

- n1 and n2 say canvas text is not stored and that the test would need a new record of each drawn string. n3 found that the feed words are already stored in `Messages`. Source confirms n3. Only the drawn rows are rebuilt each frame. A read-back of `Messages` plus the speaker rule would reproduce the on-screen text, but it does not read the screen.
- n3 and n4 disagree on whether the Python route is hard. n4 says a UFUNCTION route is missing. n3 names a `UFUNCTION` getter as the likely fix, and the precedent above supports it. Both agree no route exists yet.
- n1, n2 and n3 cite the 5.9 Python test guide and the screenshot tool page. Only n3 cites a 5.8 page (the HUD API), and it does not cover the test guide. Treat the screenshot details as 5.9 until checked.
- n3 says the HUD uses `GetMessages()` only. It also falls back to a world search (DDDemoHUD.cpp:1005-1010), and it hides empty speaker tags too (:1019).
- n4 says it found no existing test that reads canvas text. I did not check the `tests` folder for that.

## Not found

- Any Python or Blueprint route that reads back canvas `DrawText` output, in the engine docs or in our code. Checked: the UE 5.8 HUD Python page, the 5.9 editor-test page, and the game's DDDemo source files.
- Any example of OCR on screenshots in UE tests.
- Whether `AutomationLibrary` screenshot calls work during PIE.
- The page dump tool's source, so the "0 text blocks" claim is unconfirmed.
- Note files: n1 to n4 all exist, so none is missing.
- Not read by me: the brief (T008-sw-dragon-in.md), the full job reply, and the GDD. I used the log only for `duration_ms`.

## Unsure (my own conclusions)

- The cleanest check is to expose a `BlueprintCallable` getter on the Director that returns the last 7 messages, with speaker and text, and have the test compare the text after applying the hidden-speaker rule. This needs a C++ build step. This is my inference, not something a source states.
- The Python test might not be able to reach the Director in a PIE world. Verify this on a small build before the brief commits to it.
- A screenshot comparison would catch layout and clipping problems that a text read-back would miss. Use both if QA needs both.
