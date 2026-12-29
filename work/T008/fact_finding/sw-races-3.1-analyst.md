# Analyst reply: T008-inquiry-systems-sw-races-3-1 (piece: races)

Version 1 · Task T008 · Author: Development Systems Analyst · Evidence: STATIC (code and records inspected) + WEB (forum posts) · I wrote no files.

**Inputs read:** the inquiry brief; the sw-races-3 reply log (`agent_design/tests/logs/T008-sw-races-3__20261226T115308Z.json`); its live stream (one line); `Tests/t008_races_hero_test.py`; `Tests/dd_moves.py` (`call`, `shot`, `take_picture`, `cmd`); `Saved/Screenshots/T008/t008_races_hero_test_results.txt`; `Source/.../DDMenu.h`; `Tests/t007_play3_test.py` around lines 320–365; `Tests/t008_town_talks_test.py` lines 95–119; a grep of every test for picture methods.

## Summary
These are two separate facts that looked like one mystery. First, the "None" is normal: `UDDMenu::Open` is declared `void Open(FName Page)` (`DDMenu.h:92`), so Python always gets `None` back. The test's own results file records `open_page creation | PASS | UDDMenu.open: None` all four times. Second, the four `creation_*.png` pictures show the town because the shared picture helper, `dd_moves.shot()`, uses `unreal.AutomationLibrary.take_high_res_screenshot`, and that call does not capture UI widgets. The menu was very likely open the whole time. The window shot `shot_07-08-10.png` comes from an OS-level capture, which does include UI, and it shows the creation page. The crew already learned this in T007 ("Slate pages are not in the view call: shot showui", `t007_play3_test.py:342`), but the lesson stayed in single test files and never reached the shared `dd_moves.take_picture`. That gap is the best question here: how does a lesson get from one test file into the shared helper everyone uses?

## What I noticed
- **The "None" is the return of a void function.** Observed: `DDMenu.h:91-92` and `dd_moves.call` (line 131), which returns `(True, getattr(obj, fn)(*args))`. A void UFUNCTION returns `None` in Python. `open_page` then marks PASS because `ok` was True, but that only proves the call did not throw. It does not prove the page opened. So the check itself is weak, even though the menu was very likely open.
- **The menu really opened (inferred, strong).** The window shot at 07:08:10 shows the creation page with the race row and "Points left 27". The test made its four game-view pictures in that same run (the game id in the results is `20261226-070823`). The only thing that showed a creation page was the method that includes UI.
- **`take_high_res_screenshot` leaves out Slate and UMG.** Observed in the crew's own code: `t007_play3_test.py:342`, `t007_play3b_test.py:337` and `t007_mend1_test.py:206` all keep a separate `showui()` helper for menu pages. `t008_town_talks_test.py:107` holds the page on screen for 35 s on purpose so the 30-second window shot catches it ("they show Slate menus"). It is also confirmed on the web (below).
- **Why the window shot shows only Human (inferred).** `unreal_test.sh` takes a window shot about every 30 s. Each race got about 2.4 s plus its picture wait before the loop moved on, so only one of the four races was on screen when a window shot was taken.
- **Something that works:** the store side is solid. All four heroes were made, saved, loaded and kept their race (results rows 13–26). The pictures are the only part still open.

## Patterns
- **The lesson is stuck in single files (inferred).** About a dozen T007 tests carry a private `showui()`, and the shared `dd_moves.take_picture` still uses the method that cannot see menus. Every new engineer who reaches for the shared helper will walk into the same wall. The giant-chests note says the same thing: "the chest test passed because the chest opened and paid". Here the picture step passed because a PNG file existed, not because the page was in it.
- **"PASS" here means "nothing threw", not "it happened".** `open_page` should check the state the way `t008_town_talks_test.py:97-98` does: `mn.is_open()` and `"creation" in str(mn.current_page()).lower()`.

## Questions I asked
- *What is this actually measuring?* The PASS on `open` measures "no exception", and the PASS on the picture measures "a valid PNG exists". Neither measures "the creation page is visible with the chosen race."
- *Is there already documentation on this? Are we reinventing the wheel?* Yes, it exists in the T007 tests and in `t008_town_talks_test.py`, but not in `dd_moves.py`, where people look first.
- *Who else needs to know?* Anyone taking a menu picture with `dd_moves`: the UI, shop, inn, death and creation pages.

## What I looked into
- WebSearch, 2026-12-26 (WEB, medium-high confidence; forum posts, not Epic's documentation). HighResShot does not capture UMG or HUD, because they are drawn after the scene render. `shot showui` (or `shot -showui`) includes them. One post reports the plain `shot` behaving differently from F9. Sources: [No UMG on HiResShots?](https://forums.unrealengine.com/t/no-umg-on-hiresshots/316283), [HighResShot with UUserWidget](https://forums.unrealengine.com/t/highresshot-with-uuserwidget/49110), [Taking ingame screenshots including UMG elements](https://forums.unrealengine.com/t/taking-ingame-screenshots-including-umg-elements/347903), [Capture Screenshot with HUD included?](https://forums.unrealengine.com/t/capture-screenshot-with-hud-included/295705)
- I started no helpers. The question was narrow enough to answer from the code.
- **A caution from the records:** `shot showui` has failed before, with "MISSING | shot showui wrote no PNG" in `t007_mend1_result.txt:17` and `t007_switch2_result.txt:44`. It is not fully reliable. The fallback that has worked is holding the page longer than one 30-second window shot.

## Questions for the developer
- None. This one can be answered from the records.

## Proposals
- **PROPOSAL (for the next brief on races, routed by the Producer):** change the picture step in `t008_races_hero_test.py` in three ways:
  1. After `open`, check `menu.is_open()` and `current_page()`. Do not read meaning into the `None`.
  2. Take each race's picture with a `shot showui` helper. Copy it from `t007_play3_test.py:342-365`: snapshot the time, run `shot showui`, take the newest PNG, copy it under the race's name.
  3. As a backup, hold each race on screen for about 35 s so one 30-second window shot catches every race.
  
  Then look at the pictures: is the race button highlighted, and does the body change? No change to constraints or authority.
- **PROPOSAL (for the Producer to route to the Software Engineer):** add a `take_ui_picture(label)` move to the shared `dd_moves.py`. Add a docstring line to `take_picture` saying it does not show menus. That puts the T007 lesson where the next engineer will find it. The alternative is to leave it as it is and repeat it in each brief. That is cheaper now, and this same mistake will keep coming back. No change to constraints or authority.

STATUS: done
OUTPUTS: none
ISSUES: The picture step for races (sw-races-3 item j) stays with the next Software Engineer run, using the fix above (owner: Software Engineer, routed by the Producer). The shared `dd_moves.take_picture` cannot capture menu pages, so a UI-capable move should be added (owner: Producer to route to the Software Engineer). `shot showui` has failed before in T007, so the next run should keep the 35-second hold as a backup.
