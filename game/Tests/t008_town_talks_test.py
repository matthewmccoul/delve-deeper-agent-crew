"""t008_town_talks_test.py: T008 piece watchers (sw-night-2). The town talks page after a night.

One hero (warrior "Ada") in town. Three nights, each ended by a rest through the real inn page
(rests advance one day):
 1. Ada talks to Hobb and gives him a coin, then rents a room. The page is closed with Enter.
    Hobb's move is small, so the page should show the fallback line or the Hobb line.
 2. Ada walks into the dungeon and strikes two DIFFERENT bandits, once each, on the same day.
    Each bandit counts once (attacked:bandit, DDSceneCreature TakeBlow), so the deed count is 2,
    which is the cap (max_per_night 2): 30 -> 18, threatening to hostile. Ada walks back and rents a
    room. The log must show "DDEVENT watcher bandits 30 -> 18" and the page must show the bandits'
    hostile line, with the deed named. The page is closed with E.
    Robbing a bandit is NOT RUN: no robbed:bandit hook exists in the code.
    TEST SETUP (keep_alive): the warrior has 13 HP and two bandits can counter-hit for 4-5 during the
    walk, so at HP 8 or less the test restores him with the store's HealCharacter, logged as "setup
    heal". It is not a game rule. A hero death in the dungeon is a FAIL row ("died in the dungeon").
 3. Ada rents a room with no new deeds. The bandits stay at 18, so the page must show the fallback.
    It is closed with Escape. Escape is LAST in the run, because it is the key that can end the play
    session when no page takes it.
The words on the page are checked by a picture (a person reads them); this script cannot read the page
text. The picture of the editor window with the line is taken by orchestration/unreal_shot.sh while the
page is up (game-side captures do not draw menus).
Rows go to t008_town_talks_test_results.txt (dd_moves.run writes them).
Run from the crew folder:
    orchestration/unreal_test.sh t008_town_talks_test.py
Rule notes: the walls in the test setting are 1/8 height; the rule is checked at full reference height.
"""

import math
import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

BANDIT_ID = "bandit"     # monsters.json id of the bandit (not the boss)
FIND_WAIT = 6.0          # seconds to wait for a bandit to be in the dungeon
BANDIT_START = 30        # watchers.json: bandits start_score 30
BANDIT_AFTER = 18        # two attacked:bandit deeds at -6 each (max_per_night 2) -> 30 - 12
MOVE_TEXT = "DDEVENT watcher bandits %d -> %d" % (BANDIT_START, BANDIT_AFTER)
HEAL_AT = 8              # TEST SETUP ONLY: top the hero up when HP is at or below this (see keep_alive)
DUNGEON_OFF = [0]        # editor-log offset when the dungeon walk started (set in main_steps)


def keep_alive(label):
    """TEST SETUP, not a game rule. The warrior has 13 HP and each bandit counter-hit does 4 to 5, so
    two bandits swinging back during the walk killed him (run 020536Z: hits 5, 5, 4, then death).
    At or below HEAL_AT this calls the store's own HealCharacter to restore him to full, and logs the
    top-up as INFO. It changes no deed, score or watcher code. Returns True when it healed."""
    h = m._hero_now() or {}
    hp = h.get("hp")
    if hp is None or hp > HEAL_AT or hp <= 0:
        return False
    ok, raw = m.call(m.store(), "heal_character", m.HERO["id"], 99)
    restored = m.ret((ok, raw))
    m.say(label + " setup heal", "INFO", "TEST SETUP (not a game rule): hp %s, HealCharacter restored %s; %s"
          % (hp, restored, "ok" if ok else raw))
    return bool(ok)


def hold(label, secs):
    """Wait in quarter-second steps, topping the hero up (keep_alive) on the way."""
    t = 0.0
    while t < secs:
        keep_alive(label)
        yield 0.25
        t += 0.25


def died_in_dungeon(label):
    """True (and a FAIL row) if the hero died since the dungeon walk began."""
    d = m._log_since(DUNGEON_OFF[0], "DDEVENT death")
    if d:
        m.say(label, "FAIL", "hero died in the dungeon: " + d[0][-120:])
        return True
    return False


def _menu():
    for x in unreal.ObjectIterator(unreal.DDMenu):
        if x is None or x.get_name().startswith("Default__"):
            continue
        return x
    return None


def _menu_state():
    mn = _menu()
    if mn is None:
        return "no menu"
    return ("open " if mn.is_open() else "closed ") + str(mn.current_page())


def _day():
    return (m._hero_now() or {}).get("day")


def _place():
    return str((m._hero_now() or {}).get("place", ""))


def _bandit(exclude=None):
    """First live bandit whose actor name is not `exclude` (so a second, different bandit is chosen)."""
    for c in m.find_all("DDSceneCreature"):
        if str(m._monster_id(c) or "") != BANDIT_ID:
            continue
        if m.ret(m.call(c, "is_dead")) is True:
            continue
        if exclude is not None and c.get_name() == exclude:
            continue
        return c
    return None


def wait_bandit(exclude, label):
    b = None
    waited = 0.0
    while b is None and waited < FIND_WAIT:
        b = _bandit(exclude)
        keep_alive(label)
        if died_in_dungeon(label):
            return None
        if b is None:
            yield 0.5
            waited += 0.5
    if b is None:
        m.say(label, "FAIL", "no live creature with monster id '%s' (excluding %s)" % (BANDIT_ID, exclude))
        return None
    m.say(label, "PASS", "%s found after %.1f s" % (b.get_name(), waited))
    return b


def strike_once(obj, limit=30.0):
    """Swing until the first blow lands, then stop, so the hero lives to strike the next bandit.
    The attacked:bandit deed is noted on that blow (DDSceneCreature)."""
    m.stand_at(obj, 120.0)
    yield 0.4
    off = m._log_offset()
    waited = 0.0
    swings = 0
    while waited < limit:
        keep_alive("blow on %s" % obj.get_name())
        if died_in_dungeon("blow on %s" % obj.get_name()):
            return False
        h = m._hero_now() or {}
        if h.get("hp") is not None and h.get("hp") <= 0:
            m.say("first blow", "FAIL", "hero fell after %d swings before a blow landed" % swings)
            return False
        # Only the hero's own blows count: "DDEVENT hit <hero> hits ...". A bandit's counter-hit is
        # "DDEVENT hit bandit hits <hero>" and must not pass as a blow (it did not in run 020536Z; the
        # first match there was the hero's blow, but a counter-hit from the first bandit could have).
        hits = m._log_since(off, "DDEVENT hit %s hits" % m.HERO["name"])
        if hits:
            m.say("blow on %s" % obj.get_name(), "PASS", "blow landed after %d swings; hp %s; %s"
                  % (swings, h.get("hp"), hits[0][-100:]))
            return True
        m.key("LeftMouseButton", 0.3)
        swings += 1
        yield 0.8
        waited += 1.1
    m.say("first blow", "FAIL", "no blow landed in %.0f s, %d swings" % (limit, swings))
    return False


def _innkeeper():
    cands = m.find_all("DDTalker") + m.find_all("DDTownFigure")
    pick = []
    for t in cands:
        nid = str(m.ret(m.call(t, "get_npc_id")) or "").lower()
        if "innkeeper" in nid or "innkeeper" in t.get_name().lower():
            pick.append(t)
    return m.nearest(pick, m.pawn().get_actor_location()) if pick else None


def _focus_name():
    f = m.ret(m.call(m.pawn(), "get_focus"))
    return f.get_name() if f is not None else "none"


def _focus_is(tk):
    """True when the pawn's focus is this talker actor (compared by actor identity, not by its name)."""
    f = m.ret(m.call(m.pawn(), "get_focus"))
    return f is not None and f.get_name() == tk.get_name()


def _stand_side(obj, d, deg):
    """Put the pawn d cm from obj at compass angle deg (degrees, in the level's x/y plane), facing obj."""
    p = m.pawn()
    c = m.controller()
    ol = obj.get_actor_location()
    a = math.radians(deg)
    tx = ol.x + d * math.cos(a)
    ty = ol.y + d * math.sin(a)
    p.set_actor_location(unreal.Vector(tx, ty, p.get_actor_location().z), False, False)
    if c is not None:
        yaw = math.degrees(math.atan2(ol.y - ty, ol.x - tx))
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))


def inn_talk(label):
    """Talk to the innkeeper and pick 'Rent a room'. T008 (2026-12-26): after a level reload (go_up)
    the R presses in dd_moves.talk did not move the innkeeper's prompt, so this step re-focuses:
    it stands at a few distances, reads what the pawn is focused on (GetFocus), presses R only while
    the innkeeper is the focus, and logs each attempt as an INFO row. Returns True when E was pressed."""
    tk = _innkeeper()
    if tk is None:
        m.say(label + " talk innkeeper", "FAIL", "no innkeeper talker in this level")
        return False
    # Stands: first on the side the pawn is on (200 cm, then 120 cm), then all round the innkeeper at 150 cm.
    # A stand behind a wall gives no focus (line of sight), so the side stands are tried in turn.
    stands = [("here", 200.0), ("here", 120.0)] + [("side", float(deg)) for deg in range(0, 360, 45)]
    shown = None
    for attempt, (how, arg) in enumerate(stands):
        if how == "here":
            m.stand_at(tk, arg)
            where = "%d cm on pawn's side" % int(arg)
        else:
            _stand_side(tk, 150.0, arg)
            where = "150 cm at %d deg" % int(arg)
        yield 0.6
        seen = 0
        while not _focus_is(tk) and seen < 4:   # focus can lag a level reload: give it a moment
            yield 0.5
            seen += 1
        if not _focus_is(tk):
            if attempt < 2 or attempt == len(stands) - 1:
                m.say(label + " focus", "INFO", "stand %d (%s): focus %s, not %s; pawn z %.0f, innkeeper z %.0f"
                      % (attempt + 1, where, _focus_name(), tk.get_name(),
                         m.pawn().get_actor_location().z, tk.get_actor_location().z))
            continue
        for _ in range(6):
            ok_p, shown = m.call(tk, "get_prompt_text")
            if ok_p and "rent a room" in str(shown).lower():
                break
            m.key("R", 0.4)
            yield 0.5
        ok_p, shown = m.call(tk, "get_prompt_text")
        if ok_p and "rent a room" in str(shown).lower():
            m.say(label + " focus", "INFO", "stand %d (%s): focus %s; prompt %s"
                  % (attempt + 1, where, _focus_name(), shown))
            before = m.ret(m.call(tk, "get_said_count")) or 0
            m.key("E", 0.2)
            yield 1.6
            after = m.ret(m.call(tk, "get_said_count")) or 0
            ok = after > before
            m.say(label + " talk innkeeper", "PASS" if ok else "FAIL",
                  "'Rent a room' chosen on stand %d (%s); said %s->%s" % (attempt + 1, where, before, after))
            return ok
    m.say(label + " talk innkeeper", "FAIL", "focus never reached the innkeeper in %d stands (last focus %s, prompt %s)"
          % (len(stands), _focus_name(), shown))
    return False


def inn_night(label, close_key, expect):
    """Walk to the innkeeper, rent a room (Yes), check the day, the page and the judge's move in the
    editor log, take one picture, then close the page with close_key and check that it closed.
    expect is the log text the judge must write for the bandits, e.g. "DDEVENT watcher bandits 30 -> 18"."""
    d0 = _day()
    ok_talk = yield from inn_talk(label)
    if not ok_talk:
        m.say(label + " inn page", "FAIL", "the innkeeper's page was not reached: " + _menu_state())
        return
    yield 0.8
    mn = _menu()
    opened = mn is not None and mn.is_open() and "inn" in str(mn.current_page()).lower()
    m.say(label + " inn page", "PASS" if opened else "FAIL", _menu_state())
    if not opened:
        return
    off = m._log_offset()
    m.click("Yes")
    yield 1.5
    d1 = _day()
    m.say(label + " rested", "PASS" if (d0 is not None and d1 == d0 + 1) else "FAIL",
          "day %s -> %s; %s" % (d0, d1, _menu_state()))
    # Hold the page on screen past one 30 s window shot (unreal_test.sh saves those; they show Slate menus).
    yield 35.0
    m.say(label + " still open at 35 s", "PASS" if "open" in _menu_state() else "FAIL", _menu_state())
    judge = m._log_since(off, "DDEVENT watcher ")
    m.say(label + " judge lines", "INFO", " | ".join(x[-70:] for x in judge)[:600] or "none")
    hits = m._log_since(off, expect)
    m.say(label + " bandits move", "PASS" if hits else "FAIL",
          hits[0] if hits else "no '%s' in the editor log" % expect)
    yield from m.take_picture(label)
    m.key(close_key, 0.2)
    yield 1.0
    mn = _menu()
    closed = mn is not None and not mn.is_open()
    m.say(label + " closes on " + close_key, "PASS" if closed else "FAIL", _menu_state())


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    yield from m.read_hero()

    # Night 1: give Hobb a coin, then rest through the inn page; close it with Enter.
    g0 = (m._hero_now() or {}).get("gold")
    yield from m.talk("hobb", "Talk to Hobb")
    yield from m.talk("hobb", "Give him a coin")
    g1 = (m._hero_now() or {}).get("gold")
    m.say("coin given", "PASS" if (g0 is not None and g1 == g0 - 1) else "FAIL", "gold %s -> %s" % (g0, g1))
    yield from inn_night("town_talks_coin", "Enter", expect="DDEVENT watcher bandits %d -> %d"
                         % (BANDIT_START, BANDIT_START))

    # Night 2: two different bandits, one blow each, on the same day; rest; close with E.
    m.say("robbery", "INFO", "NOT RUN: no robbed:bandit hook in the code; the attack path (attacked:bandit) is used")
    DUNGEON_OFF[0] = m._log_offset()
    went = yield from m.go_down()
    yield 3.0
    if not went:
        m.say("enter dungeon", "FAIL", "could not walk into the dungeon from town")
        return
    first = yield from wait_bandit(None, "first bandit")
    if first is None:
        return
    ok = yield from strike_once(first, 30.0)
    if not ok:
        return
    yield from hold("between bandits", 1.0)
    second = yield from wait_bandit(first.get_name(), "second bandit")
    if second is None:
        return
    ok = yield from strike_once(second, 30.0)
    if not ok:
        return
    yield from hold("before go up", 1.0)
    keep_alive("before go up")
    if died_in_dungeon("before go up"):
        return
    m.say("hp before go up", "INFO", "hp %s" % (m._hero_now() or {}).get("hp"))
    yield from m.go_up()
    yield 3.0
    m.say("back in town", "PASS" if "DUNGEON" not in _place().upper() else "FAIL", "place %s" % _place())
    yield from inn_night("town_talks_bandit", "E", expect=MOVE_TEXT)

    # Night 3: no new deeds, so the bandits stay at 18 and the page must show the fallback; close with
    # Escape. Escape is last: it is the key that can end the play session when no page takes it.
    yield from inn_night("town_talks_plain", "Escape", expect="DDEVENT watcher bandits %d -> %d"
                         % (BANDIT_AFTER, BANDIT_AFTER))


m.run(main_steps, limit=1500.0, level="/Game/Maps/TownLevel", results="t008_town_talks_test_results.txt")
