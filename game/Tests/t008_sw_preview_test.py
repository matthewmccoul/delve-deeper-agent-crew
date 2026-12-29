"""t008_sw_preview_test.py: T008 piece sw-preview-8 acceptance run (creation preview: skin colour, light default).

The light sweep (0.0005, 0.002, 0.01, 0.05) was run earlier in run test_t008_sw_preview_test_20261227T125955Z.
This run uses the built-in default of dd.preview.lightscale (0.05 after sw-preview-8) with no console override.

Opens the creation page and waits 31 s, so the first picture is taken after the redraw run has stopped.
Then:
    human palest (dd.skin 0) is set, redrawn (dd.preview.redraw), waited 10 s and photographed with the window UI;
    human darkest (dd.skin 4) the same;
    Yeti is clicked and the palest skin is photographed the same way.

dd.skin <n> and dd.preview.redraw only exist in a non-shipping build; the run is refused by the game otherwise.
Numbers: 0 is the palest and 4 the darkest skin tone (looks.json skin_tones).

Run from the crew folder:
    orchestration/unreal_test.sh t008_sw_preview_test.py
Pictures land in work/unreal_logs/shots/<run>/ and the rows in
Saved/Screenshots/T008/t008_sw_preview_test_results.txt.
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

PAGE = "creation"
PALEST = 0        # skin tone number: palest (#F2D2B6)
DARKEST = 4       # skin tone number: darkest (#573822)
SETTLE = 10.0     # seconds after dd.preview.redraw before a picture


def find_menu():
    """The UDDMenu instance (not the class default). None if not reachable from Python."""
    try:
        for o in unreal.ObjectIterator(unreal.DDMenu):
            if o is None or o.get_name().startswith("Default__"):
                continue
            return o
    except Exception:  # noqa: BLE001
        return None
    return None


def page_is_open(menu):
    is_open = m.ret(m.call(menu, "is_open"))
    page = m.ret(m.call(menu, "current_page"))
    return bool(is_open) and str(page).lower() == PAGE, is_open, page


def open_page():
    menu = find_menu()
    if menu is None:
        m.say("open_page", "FAIL", "no UDDMenu instance reachable from Python")
        return None
    ok, msg = m.call(menu, "open", PAGE)
    yield 1.2
    good, is_open, cur = page_is_open(menu)
    m.say("open_page", "PASS" if good else "FAIL",
          "UDDMenu.open ok=%s msg=%s; is_open=%s current_page=%s" % (ok, msg, is_open, cur))
    return menu if good else None


def skin_picture(skin, who):
    """Set the skin by its number, redraw at the default light, wait, picture. Writes one row per picture."""
    m.cmd("dd.skin %d" % skin)
    m.cmd("dd.preview.redraw")
    yield SETTLE
    m.say("%s_skin%d_default" % (who, skin), "INFO", "dd.skin %d, default dd.preview.lightscale, redraw sent" % skin)
    yield from m.shot_ui("sw8acc_%s_skin%d" % (who, skin))


def main_steps():
    menu = yield from open_page()
    if menu is None:
        m.say("creation", "FAIL", "creation page not open; no pictures")
        return

    # 0. Let the page's own redraw run finish (it stops by 30 s at most).
    yield 31.0
    m.say("settle", "INFO", "waited 31 s after open; redraw run should have stopped")

    # 1. Human palest and darkest at the default light.
    yield from skin_picture(PALEST, "human")
    yield from skin_picture(DARKEST, "human")

    # 2. Yeti at the default light, skin 0 kept.
    m.click("Yeti")
    yield 31.0
    m.say("click_yeti", "INFO", "dd.click 'Yeti' sent; page open=%s" % page_is_open(menu)[0])
    yield from skin_picture(PALEST, "yeti")


m.run(main_steps, level="/Game/Maps/TownLevel")
