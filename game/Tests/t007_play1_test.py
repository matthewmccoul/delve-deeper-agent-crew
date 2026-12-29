# T007 play 1 (brief T007-qa-play-1): store makes the character (no creation-button UFUNCTION; Begin NOT RUN);
# keys not pressed, menu UFUNCTIONs stand in for Esc and tabs; no Map or Settings page in DDMenu.h (NOT RUN). Ends within 36 s.
import os
import time
import traceback

import unreal

RESULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t007_play1_result.txt")
SHOT_DIR = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "t007_shots"))
os.makedirs(SHOT_DIR, exist_ok=True)
GUARD_S = 36.0  # stop before the wrapper's 45 s hold closes the editor
lines, shots = [], []
st = {"t0": time.time(), "gen": None, "until": 0.0, "handle": None, "done": False}
def say(text):  # rewrites the result file after every check
    lines.append(text)
    unreal.log("[T007PLAY1] " + text)
    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
def step(name, fn):
    try:
        ok, detail = fn()
        say(("PASS " if ok else "FAIL ") + name + " | " + str(detail))
    except Exception as exc:
        say("NOT RUN - %s | %s" % (name, (str(exc).splitlines() or ["error"])[0]))
        unreal.log_warning(traceback.format_exc())
def field(obj, *names):
    return next((getattr(obj, n) for n in names if hasattr(obj, n)), None)
def page(menu):
    return "open=%s page=%s" % (menu.is_open(), menu.current_page())
def on_page(menu, name):
    return menu.is_open() and name in str(menu.current_page()).lower()
def shot(what):
    path = os.path.join(SHOT_DIR, "play1_%s.png" % what)
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, path)
    shots.append(path)
    say("SHOT requested play1_%s.png" % what)
def png_ok(p):
    try:
        with open(p, "rb") as fh:
            return fh.read(8) == b"\x89PNG\r\n\x1a\n"
    except OSError:
        return False
def find(name):
    return next((o for o in unreal.ObjectIterator(getattr(unreal, name))
                 if not o.get_name().startswith("Default__")), None)
def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def scenario():
    store = menu = None
    for _ in range(30):  # about 15 s for the world, store and menu
        if world() is not None:
            store, menu = find("DDGameStore"), find("DDMenu")
        if store is not None and menu is not None:
            break
        yield 0.5
    if store is None or menu is None:
        return say("NOT RUN - play session | world=%s store=%s menu=%s" % (world() is not None, store, menu))
    w = world()
    say("world, store and menu reached in play session")
    yield 1.0
    step("no Game at the start (CREATE-05 precondition)", lambda: (not store.has_game(), "has_game=%s" % store.has_game()))
    step("creation page opens by itself (CREATE-01 start)",
         lambda: (menu.is_open() and "creat" in str(menu.current_page()).lower(), page(menu)))
    shot("creation_page")
    yield 0.8

    store.new_game("T007 play 1")  # out params do not come back: ids are read from the store
    step("Game made by the store (Begin's job; Begin NOT RUN)", lambda: (store.has_game(), "has_game=%s" % store.has_game()))
    a = unreal.DDAppearance()  # body_f, face_2, hair_2, clothes_2; skin 1, hair colour 2, cloth colour 3
    a.body, a.face, a.hair, a.clothes = "body_f", "face_2", "hair_2", "clothes_2"
    a.skin_tone, a.hair_colour, a.cloth_colour = 1, 2, 3
    s = unreal.DDStats()  # 14 in Dexterity (thief), 9 in the others: 23 of 27 points, as in t007_core_test.py
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        s.set_editor_property(k, 14 if k == "dex" else 9)
    store.new_character("Ash", "o", a, unreal.DDAlign.NEUTRAL, "thief", s)
    cid = str(store.get_active_character_id())  # NewCharacter makes the new one active
    yield 0.5
    ch = next((c for c in store.get_characters() if str(field(c, "Id", "id")) == cid), None)
    step("character made with gender o, body_f (CREATE-02/03 via store, not the UI)",
         lambda: (ch is not None, "id=%s" % cid))
    if ch:
        body, place = field(field(ch, "Looks", "looks"), "Body", "body"), field(ch, "Place", "place")
        step("character body is body_f (CREATE-03)", lambda: (str(body) == "body_f", "body=%s" % body))
        step("character starts in town (CREATE-05)", lambda: ("town" in str(place).lower(), "place=%s" % place))
        step("new character is the active one (CREATE-05)",
             lambda: (str(store.get_active_character_id()) == cid, "active=%s" % store.get_active_character_id()))
        say("DATA %s: HP=%s Mana=%s Gold=%s (STAT and HUD rows)" % (
            cid, field(ch, "HitPoints", "hit_points"), field(ch, "Mana", "mana"), field(ch, "Gold", "gold")))
    else: say("NOT RUN - body, place, active and DATA checks | no character to read")

    menu.press_escape()  # a full page: closes now that a character exists
    yield 0.8
    step("Esc closes the creation page (CREATE-05 exit)", lambda: (not menu.is_open(), page(menu)))
    shot("town_view")
    yield 0.8

    menu.press_escape()  # on the world, Esc opens the pause column
    yield 0.8
    step("Esc opens the pause column (PAUSE-01)", lambda: (menu.is_open(), page(menu)))
    shot("pause_column")
    yield 0.8
    step("world paused while the menu is open (PAUSE-02, first half)",
         lambda: (unreal.GameplayStatics.is_game_paused(w), "is_game_paused=%s" % unreal.GameplayStatics.is_game_paused(w)))

    for tab, what in (("character", "character"), ("pack", "pack"), ("spells", "spells"), ("save", "save_load")):
        menu.press_nav_tab(tab)
        yield 0.8
        step("%s page opens from the tab column (PAUSE-01)" % tab, lambda t=tab: (on_page(menu, t), page(menu)))
        shot(what)
        yield 0.5
        menu.press_back()
        yield 0.6

    menu.press_nav_tab("help")
    yield 0.8
    step("help page opens (PAUSE-01)", lambda: (on_page(menu, "help"), page(menu)))
    menu.press_help_tab("keys")
    yield 0.8
    shot("help_keys")
    for tab in ("game", "town", "dungeon"):  # pressed only; no picture
        menu.press_help_tab(tab)
        yield 0.5
    step("help tabs game, town, dungeon pressed, menu still open", lambda: (menu.is_open(), page(menu)))
    menu.press_back()
    yield 0.6
    say("NOT RUN - Map page | DDMenu.h has no Map tab; not pressed. Settings page | DDMenu.h has no Settings page; not pressed. "
        "Quit | PressQuit quits to the desktop; not pressed. PAUSE-02 ten-second watch | does not fit the 45 s limit")
    menu.press_escape()  # on the tab column, Esc resumes
    yield 0.8
    step("Esc resumes the world and closes the menu (PAUSE-01/02 exit)",
         lambda: (not menu.is_open() and not unreal.GameplayStatics.is_game_paused(w), page(menu)))

    deadline = time.time() + 10.0
    while time.time() < deadline and not all(png_ok(p) for p in shots):
        yield 0.5
    for p in shots:
        step("picture written " + os.path.basename(p), lambda p=p: (png_ok(p), p))
def finish():
    if st["done"]:
        return
    st["done"] = True
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
    except Exception as exc:
        say("NOT RUN - end play | " + str(exc))
    say("finished in %.1f s wall" % (time.time() - st["t0"]))
    unreal.unregister_slate_post_tick_callback(st["handle"])
def tick(dt):  # busy guard: take_high_res_screenshot pumps this tick again while the scenario runs
    if st["done"] or st.get("busy"):
        return
    if time.time() > st["t0"] + GUARD_S:
        say("NOT RUN - rest of the run | stopped at the %d s guard" % GUARD_S)
        return finish()
    if time.time() < st["until"]:
        return
    st["busy"] = True
    try:
        st["until"] = time.time() + next(st["gen"])
    except StopIteration:
        finish()
    except Exception as exc:
        say("NOT RUN - scenario | " + str(exc))
        unreal.log_warning(traceback.format_exc())
        finish()
    st["busy"] = False
say("T007 play 1 started: town, no Game; shots to " + SHOT_DIR)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
st["gen"] = scenario()
st["handle"] = unreal.register_slate_post_tick_callback(tick)
