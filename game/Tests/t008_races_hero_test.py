"""t008_races_hero_test.py: T008 piece races (sw-races-3).

Opens the creation page, picks each race (Human, Elf, Dwarf, Yeti) on it, and takes one
picture of the page per race. Then makes one hero of each race through the store
(new_character with the race), saves, loads, and checks each hero still has its race.

Uses the moves in dd_moves.py. Run from the crew folder:
    orchestration/unreal_test.sh t008_races_hero_test.py
Pictures land in work/unreal_logs/shots/<run>/ and the rows in t008_races_hero_test_results.txt.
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
STAT_KEYS = ("str", "dex", "con", "int", "wis", "cha")

# Each race: its id, the button text on the creation page, and one hero.
# Stats are legal for that race's point-buy range (race start min..max, 27 points).
#   human: min 6, spent 23 <= 27          elf: min 5, spent 24 <= 27
#   dwarf: min 7, spent 17 <= 27          yeti: min 8, spent 11 <= 27
RACES = [
    {"race": "human", "button": "Human", "name": "Ayla", "cls": "warrior",
     "body": "body_f", "face": "face_2", "hair": "hair_2", "clothes": "clothes_1",
     "stats": (14, 9, 9, 9, 9, 9)},
    {"race": "elf", "button": "Elf", "name": "Fen", "cls": "thief",
     "body": "body_elf", "face": "face_1", "hair": "hair_1", "clothes": "clothes_1",
     "stats": (8, 14, 8, 8, 8, 8)},
    {"race": "dwarf", "button": "Dwarf", "name": "Brokk", "cls": "warrior",
     "body": "body_dwarf", "face": "face_1", "hair": "hair_1", "clothes": "clothes_1",
     "stats": (14, 9, 9, 9, 9, 9)},
    {"race": "yeti", "button": "Yeti", "name": "Ushi", "cls": "warrior",
     "body": "body_yeti", "face": "face_1", "hair": "hair_1", "clothes": "clothes_1",
     "stats": (14, 9, 9, 9, 9, 9)},
]


def make_stats(vals):
    s = unreal.DDStats()
    for key, v in zip(STAT_KEYS, vals):
        s.set_editor_property(key, v)
    return s


def make_looks(r):
    a = unreal.DDAppearance()
    a.set_editor_property("body", r["body"])
    a.set_editor_property("face", r["face"])
    a.set_editor_property("hair", r["hair"])
    a.set_editor_property("clothes", r["clothes"])
    return a


def find_menu():
    """The UDDMenu instance (not the class default). None if not reachable from Python."""
    try:
        for o in unreal.ObjectIterator(unreal.DDMenu):
            if o is None or o.get_name().startswith("Default__"):
                continue
            return o
    except Exception:  # noqa: BLE001 - report as FAIL below
        return None
    return None


def page_is_open(menu):
    """True when the menu is open on the creation page. open() returns void (None), so ask the menu."""
    is_open = m.ret(m.call(menu, "is_open"))
    page = m.ret(m.call(menu, "current_page"))
    return bool(is_open) and str(page).lower() == PAGE, is_open, page


def open_page(page):
    """Open the page, then check the menu says it is open on that page. Returns True when it is."""
    menu = find_menu()
    if menu is None:
        m.say("open_page %s" % page, "FAIL", "no UDDMenu instance reachable from Python")
        return None
    ok, msg = m.call(menu, "open", page)
    yield 1.2
    good, is_open, cur = page_is_open(menu)
    m.say("open_page %s" % page, "PASS" if good else "FAIL",
          "UDDMenu.open call ok=%s (returns void, msg=%s); is_open=%s current_page=%s" % (ok, msg, is_open, cur))
    return menu if good else None


def race_pictures():
    """One picture of the creation page per race, after clicking that race's button.
    The page is opened once and checked; it is reopened only if the menu says it is not open on it.
    Each picture uses dd.shot (shot_ui), which keeps the menus in the picture. Each race is then held
    about 35 s on screen as the backup for the 30-second window shots."""
    menu = yield from open_page(PAGE)
    for r in RACES:
        if menu is None or not page_is_open(menu)[0]:
            menu = yield from open_page(PAGE)
        if menu is None:
            m.say("creation_%s" % r["race"], "FAIL", "creation page not open; no picture")
            continue
        m.click(r["button"])
        yield 2.5
        m.say("click_%s" % r["race"], "INFO", "dd.click '%s' sent; page open=%s" % (r["button"], page_is_open(menu)[0]))
        yield from m.shot_ui("creation_%s" % r["race"])
        yield 35.0  # backup: the race stays on screen long enough for one 30-second window shot


def wait_store():
    waited = 0.0
    while waited < 20.0:
        s = m.store()
        if s is not None:
            return s
        yield 0.2
        waited += 0.2
    return None


def make_heroes(s):
    """One new_character per race in the same game. Returns {race: character id}."""
    ok_g, gid = m.call(s, "new_game", "T008 races")
    m.call(s, "set_seed", 7004)
    yield 0.6
    made = {}
    for r in RACES:
        ok, cid = m.call(s, "new_character", r["name"], "f", make_looks(r),
                         unreal.DDAlign.NEUTRAL, r["cls"], make_stats(r["stats"]), r["race"])
        cid = m._unpack(cid) if ok else None
        yield 0.5
        if ok and m._valid_id(cid):
            made[r["race"]] = str(cid)
            m.say("new_character_%s" % r["race"], "PASS",
                  "%s id=%s class=%s race=%s (game %s)" % (r["name"], cid, r["cls"], r["race"], gid))
        else:
            m.say("new_character_%s" % r["race"], "FAIL", "new_character: %s" % cid)
    return made


def race_of(s, cid):
    c = m.ret(m.call(s, "get_character", cid))
    if c is None:
        return None
    return str(c.get_editor_property("race"))


def check_races(s, made, label):
    all_ok = True
    for r in RACES:
        cid = made.get(r["race"])
        got = race_of(s, cid) if cid else None
        good = got is not None and got.lower() == r["race"]
        all_ok = all_ok and good
        m.say("race_%s_%s" % (label, r["race"]), "PASS" if good else "FAIL",
              "race now '%s' (expected '%s')" % (got, r["race"]))
    return all_ok


def main_steps():
    yield from race_pictures()
    s = yield from wait_store()
    if s is None:
        m.say("store", "FAIL", "no DDGameStore after 20 s")
        return
    made = yield from make_heroes(s)
    if len(made) != len(RACES):
        m.say("heroes", "FAIL", "only %d of %d heroes made" % (len(made), len(RACES)))
    check_races(s, made, "made")
    yield from m.save_game(1)
    yield from m.load_game(1)
    s = m.store()
    check_races(s, made, "loaded")


m.run(main_steps, level="/Game/Maps/TownLevel")
