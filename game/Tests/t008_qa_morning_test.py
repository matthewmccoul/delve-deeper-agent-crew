"""t008_qa_morning_test.py: QA run for the morning page (T008-qa-morning, done-list item 14). No walking.

1. A new warrior, no deeds: the inn page is opened straight from the menu (DDMenu.Open("inn"), the same page the
   innkeeper's "Rent a room" opens), Yes is clicked, and the morning page is pictured (dd.shot, menus drawn).
   A person reads the picture: it must show one of the three quiet lines.
2. Brannoc (god_good) is set well pleased with the store's debug_set_watcher_score (as t008_gods_act_2_test does)
   before each night, and the hero rests through the inn page until a gift is placed. That morning page is
   pictured: the gift line must come first and name no god and no item.
3. One creature of the gift's kind is killed through the store (UDDGameStore.ResolveMonsterKill, the same call
   DDSceneCreature makes), in town, at a test spot id, so there is no walk. The store's OnMessage line is
   caught, the gift item must lie on the ground at that spot, and the HUD message list is pictured.
Rows: Saved/Screenshots/T008/t008_qa_morning_test_results.txt (and the run's own folder).
"""
import os
import sys
import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

GOD = "god_good"
SCORE = 85
EMPTY = ("", "None")
NIGHTS_MAX = 12
SPOT = "qa_morning_spot"
MESSAGES = []


def _on_message(line):
    MESSAGES.append(str(line))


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


def gift_now():
    c = m.ret(m.call(m.store(), "get_character", m.HERO["id"]))
    if c is None:
        return None
    for w in c.get_editor_property("watchers"):
        if str(w.get_editor_property("watcher_id")) == GOD:
            return {
                "score": int(w.get_editor_property("score")),
                "action": str(w.get_editor_property("action_id")),
                "item": str(w.get_editor_property("gift_item")),
                "monster": str(w.get_editor_property("gift_monster")),
            }
    return None


def has_gift(g):
    return g is not None and g["item"] not in EMPTY


def gift_text(g):
    if g is None:
        return "no record"
    return "score %s action %s gift %s on %s" % (g["score"], g["action"], g["item"], g["monster"])


def game_lines(off, needle):
    return [l for l in m._log_since(off, needle) if "LogPython" not in l]


def inn_night(label):
    """Open the inn page, click Yes. Returns (rested ok, log offset before the rest)."""
    m.call(m.store(), "heal_character", m.HERO["id"], 999)
    mn = _menu()
    if mn is None:
        m.say(label + " inn page", "FAIL", "no DDMenu")
        return False, 0
    mn.open("inn")
    yield 0.8
    opened = mn.is_open() and "inn" in str(mn.current_page()).lower()
    if not opened:
        m.say(label + " inn page", "FAIL", _menu_state())
        return False, 0
    d0 = _day()
    off = m._log_offset()
    m.click("Yes")
    yield 1.5
    d1 = _day()
    ok = d0 is not None and d1 == d0 + 1 and mn.is_open()
    m.say(label + " rested", "PASS" if ok else "FAIL", "day %s -> %s; %s" % (d0, d1, _menu_state()))
    return ok, off


def close_page(label):
    m.key("E", 0.2)
    yield 1.0
    mn = _menu()
    if mn is not None and mn.is_open():
        mn.close()
        yield 0.5
    m.say(label + " page closed", "INFO", _menu_state())


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    s = m.store()
    try:
        s.on_message.add_callable(_on_message)
        m.say("message hook", "INFO", "bound to the store's OnMessage")
    except Exception as e:  # noqa: BLE001
        m.say("message hook", "INFO", "could not bind OnMessage: %s" % e)

    # 1. A quiet night.
    ok, off = yield from inn_night("quiet")
    if ok:
        yield 1.0
        judge = game_lines(off, "DDEVENT watcher ")
        m.say("quiet judge lines", "INFO", " | ".join(x[-60:] for x in judge)[:700] or "none")
        yield from m.shot_ui("qa_morning_quiet")
        m.say("quiet picture", "INFO", "qa_morning_quiet.png, day %s, line index day %% 3 = %s" % (_day(), (_day() or 0) % 3))
        yield 4.0
    yield from close_page("quiet")

    # 2. God well pleased; nights until a gift is placed.
    placed = None
    for n in range(1, NIGHTS_MAX + 1):
        before = gift_now()
        okc, msg = m.call(s, "debug_set_watcher_score", m.HERO["id"], GOD, SCORE)
        ok, off = yield from inn_night("gift night %d" % n)
        if not ok:
            yield from close_page("gift night %d" % n)
            continue
        yield 0.6
        now = gift_now()
        acts = game_lines(off, "god_act")
        m.say("gift night %d" % n, "INFO", "%s | set %s %s | acts %s" % (gift_text(now), okc, msg,
              " | ".join(x[-80:] for x in acts)[:400] or "none"))
        if not has_gift(before) and has_gift(now):
            placed = (n, now, off)
            lines = game_lines(off, "god gift placed")
            m.say("gift placed", "PASS", "night %d; %s; %s" % (n, gift_text(now), lines[-1:] if lines else "no log line"))
            yield from m.shot_ui("qa_morning_gift")
            m.say("gift picture", "INFO", "qa_morning_gift.png, day %s" % _day())
            yield 4.0
            yield from close_page("gift")
            break
        yield from close_page("gift night %d" % n)
    if placed is None:
        m.say("gift placed", "FAIL", "no gift after %d nights; last %s" % (NIGHTS_MAX, gift_text(gift_now())))
        return
    n, gift, off = placed

    # 3. Kill one creature of the gift's kind through the store (no walk).
    m.call(s, "heal_character", m.HERO["id"], 999)
    p = m.pawn()
    loc = p.get_actor_location() + p.get_actor_forward_vector() * 150.0
    MESSAGES[:] = []
    off3 = m._log_offset()
    okk, msg = m.call(s, "resolve_monster_kill", m.HERO["id"], SPOT, gift["monster"], loc)
    yield 1.0
    m.say("kill through the store", "PASS" if okk else "FAIL", "%s at %s (%s)" % (gift["monster"], SPOT, msg))
    m.say("messages caught", "INFO", " | ".join(MESSAGES)[:600] or "none")
    want = "drops something it had no business carrying"
    hit = [x for x in MESSAGES if want in x]
    m.say("found message", "PASS" if hit else "FAIL", hit[0] if hit else "no OnMessage line with '%s'" % want)
    piles = []
    for gi in m.ret(m.call(s, "ground_at", SPOT)) or []:
        try:
            it = gi.get_editor_property("item")
            piles.append("%s x%s" % (it.get_editor_property("id"), it.get_editor_property("count")))
        except Exception:  # noqa: BLE001
            pass
    there = any(x.startswith(gift["item"] + " ") for x in piles)
    m.say("gift item on the ground", "PASS" if there else "FAIL", "want %s; piles at %s: %s" % (gift["item"], SPOT, piles))
    found = game_lines(off3, "god gift")
    m.say("found logged", "INFO", found[-1:] if found else "no 'god gift' line")
    after = gift_now()
    m.say("gift spent", "PASS" if not has_gift(after) else "FAIL", gift_text(after))
    yield 0.5
    yield from m.shot_ui("qa_morning_found")
    m.say("found picture", "INFO", "qa_morning_found.png (HUD message list)")
    yield 2.0


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel", results="t008_qa_morning_test_results.txt")
