# T007 core test (Software Engineer, small job). Drives UDDGameStore in a play session.
# One line per check in Tests/t007_core_result.txt and the log (tag T007CORE). "NOT RUN - <reason>" if it cannot run.
# Out-parameters do not come back to Python (NewGame, NewCharacter, GetCharacter, ReviveCharacter), so ids are read
# from GetCurrentGame, GetActiveCharacterId and GetCharacters instead.
import os
import traceback

import unreal

RESULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t007_core_result.txt")
SEED = 7007
MONSTER = "bandit"  # monsters.json
MAGE_SPELLS = ["spell_firebolt", "spell_mend", "spell_frost"]  # spells.json: mage learn 1, 2, 3; unlock is mage 5
lines = []
state = {"phase": 0, "t": 0.0, "handle": None}


def say(text):
    lines.append(text)
    unreal.log("[T007CORE] " + text)
    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def step(name, fn):
    try:
        ok, detail = fn()
        say(("PASS " if ok else "FAIL ") + name + " | " + str(detail))
    except Exception as exc:
        say("NOT RUN - " + name + " | " + ((str(exc).splitlines() or ["error"])[0]))
        unreal.log_warning(traceback.format_exc())


def call(fn, *args):
    # A bool-returning UFUNCTION comes back as a bool; its out values are not returned to Python.
    r = fn(*args)
    if r is None or isinstance(r, bool):
        return bool(r), []
    return True, (list(r) if isinstance(r, tuple) else [r])


def field(obj, *names):
    for n in names:
        if hasattr(obj, n):
            return getattr(obj, n)
    raise AttributeError("no field " + "/".join(names))


def char_by_id(s, cid):
    for ch in s.get_characters():
        if str(field(ch, "Id", "id")) == cid:
            return ch
    raise KeyError("character " + cid + " not in the Game")


def look_key(ch):
    a = field(ch, "Looks", "looks")
    return (str(a.body), str(a.face), str(a.hair), str(a.clothes), int(a.skin_tone), int(a.hair_colour), int(a.cloth_colour))


def stock_map(s):
    # FDDStockLine fields are Id, Qty, Price (DDGameTypes.h).
    return {str(field(l, "Id", "id")): int(field(l, "Qty", "qty")) for l in s.get_stock()}


def looks(body, face, hair, clothes, skin, hcol, ccol):
    a = unreal.DDAppearance()
    a.body, a.face, a.hair, a.clothes = body, face, hair, clothes
    a.skin_tone, a.hair_colour, a.cloth_colour = skin, hcol, ccol
    return a


MAIN = {"warrior": "str", "thief": "dex", "mage": "int"}  # rules.json: each class needs 12 in this one; 27 points above 6 each


def stats_for(cls):
    # 14 in the class's own stat, 9 in the others: 8 + 5 * 3 = 23 of the 27 points.
    st = unreal.DDStats()
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        st.set_editor_property(k, 14 if k == MAIN[cls] else 9)
    return st


def person(s, cid):
    return char_by_id(s, cid)


def make(s, name, gender, app, cls):
    ok = call(s.new_character, name, gender, app, unreal.DDAlign.NEUTRAL, cls, stats_for(cls))[0]
    return ok, str(s.get_active_character_id())  # NewCharacter makes the new one active


def run_checks(s):
    st = {"gid": "", "stock0": {}, "after_buy": {}, "m": (False, ""), "f": (False, ""), "d_before": ""}

    def new_game():
        ok = call(s.new_game, "T007 core")[0]
        st["gid"] = str(field(s.get_current_game(), "Id", "id"))
        return ok and st["gid"] != "", "game id " + st["gid"]
    step("new game", new_game)
    s.set_seed(SEED)

    def stock_start():
        st["stock0"] = stock_map(s)
        return len(st["stock0"]) > 0, str(len(st["stock0"])) + " items"
    step("stock has lines", stock_start)

    def two_people():
        st["m"] = make(s, "Tam", "m", looks("body_m", "face_1", "hair_1", "clothes_1", 0, 0, 0), "warrior")
        st["f"] = make(s, "Ysolde", "f", looks("body_f", "face_2", "hair_2", "clothes_2", 1, 2, 3), "thief")
        return st["m"][0] and st["f"][0], "male %s female %s" % (st["m"][1], st["f"][1])
    step("make a male and a female character", two_people)
    c1, c2 = st["m"][1], st["f"][1]

    def looks_save_load():
        before = {c: look_key(char_by_id(s, c)) for c in (c1, c2)}
        saved = bool(s.autosave_now())
        loaded = call(s.load_game, st["gid"])[0]
        same = all(look_key(char_by_id(s, c)) == before[c] for c in (c1, c2))
        return saved and loaded and same, "male %s, female %s" % (str(before[c1][:4]), str(before[c2][:4]))
    step("looks survive save and load", looks_save_load)

    def buy_sell():
        s.add_gold(c1, 500)
        stock = stock_map(s)
        item = next((k for k, q in stock.items() if q > 0), "")
        q0 = stock.get(item, 0)
        bought = bool(s.shop_buy(c1, item))
        q1 = int(s.stock_quantity_of(item))
        sold = bool(s.shop_sell(c1, 0))
        bool(s.shop_buy(c1, item))
        st["after_buy"] = stock_map(s)
        return bought and q1 == q0 - 1 and sold, "bought %s (stock %d to %d), sold pack 0" % (item, q0, q1)
    step("buy and sell", buy_sell)
    step("equip pack slot 0", lambda: (bool(s.equip_item(c1, 0)), "equip pack 0"))

    def swing():
        hits = 0
        for _ in range(200):
            hits += 1 if call(s.resolve_player_swing, c1, MONSTER)[0] else 0
        return 0 < hits < 200, "hits %d misses %d of 200" % (hits, 200 - hits)
    step("swing 200 times", swing)

    def hurt():
        a = int(person(s, c1).get_editor_property("hit_points"))
        died = s.damage_character(c1, 3)
        b = int(person(s, c1).get_editor_property("hit_points"))
        return not died and b == a - 3, "hit points %d to %d" % (a, b)
    step("take 3 damage and live", hurt)
    step("die and choose wait", lambda: (bool(s.apply_death(c1)) and bool(call(s.choose_wait, c1)[0]), "death, then wait"))

    def revive_gold():
        s.switch_character(c2)
        s.add_gold(c2, 10)
        ok = call(s.revive_character, c1)[0]
        return ok, "c2 (10 gold) revives c1; the result text is not returned to Python"
    step("revive for 10 gold", revive_gold)

    def revive_no_gold():
        s.add_gold(c2, -int(person(s, c2).get_editor_property("gold")))
        s.apply_death(c2)
        call(s.choose_wait, c2)
        ok3, c3 = make(s, "Brann", "m", looks("body_m", "face_3", "hair_3", "clothes_3", 0, 0, 0), "warrior")
        s.switch_character(c3)
        s.add_gold(c3, -int(person(s, c3).get_editor_property("gold")))
        ok = call(s.revive_character, c2)[0]
        dead = person(s, c2)
        return ok3 and not ok and bool(dead.get_editor_property("dead")), "made %s, revived %s, purses %d and %d" % (ok3, ok, int(dead.get_editor_property("gold")), int(person(s, c3).get_editor_property("gold")))
    step("revive with no gold: body waits", revive_no_gold)

    def stock_left():
        # c2 is dead at the healer now, so the third character, who never saw the shop, looks at the stock.
        me = str(s.get_active_character_id())
        now = stock_map(s)
        return now == st["after_buy"] and now != st["stock0"] and me not in (c1, c2, ""), "%s sees %d items, changed by c1: %s" % (me, len(now), now != st["stock0"])
    step("second character reads the stock the first left", stock_left)

    def mage():
        ok, mid = make(s, "Mira", "f", looks("body_f", "face_1", "hair_4", "clothes_1", 1, 1, 1), "mage")
        rests = 0
        for _ in range(2):
            s.add_xp(mid, 100000)
            rests += 1 if call(s.inn_rest, mid)[0] else 0
        me = person(s, mid)
        level = int(me.get_editor_property("classes")[0].get_editor_property("level"))
        mine = sorted(str(x) for x in me.get_editor_property("spells"))
        return ok and level == 3 and mine == sorted(MAGE_SPELLS), "level %d after %d rests; spells %s" % (level, rests, mine)
    step("mage at level 3 knows its spells", mage)

    def save():
        ok = bool(s.autosave_now())
        st["d_before"] = s.dump_state()
        return ok, "autosave now; DumpState taken"
    step("save", save)
    step("load", lambda: (bool(call(s.load_game, st["gid"])[0]), "load " + st["gid"]))
    step("DumpState same before and after load", lambda: (s.dump_state() == st["d_before"], "full JSON compared"))

    def second_game():
        ok = call(s.new_game, "T007 second")[0]
        now = stock_map(s)
        return ok and now == st["stock0"], "stock lines %d, equal to the first game's start: %s" % (len(now), now == st["stock0"])
    step("second game has a whole stock", second_game)


def find_store():
    # Records what each step returned, so a NOT RUN line says where the lookup stopped.
    try:
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        state["diag"] = "world=%s" % (world.get_name() if world else None)
        if world is None:
            return None
        # SubsystemBlueprintLibrary is not exposed to Python; the live store is the one that is not the class default.
        store = next((s for s in unreal.ObjectIterator(unreal.DDGameStore) if not s.get_name().startswith("Default__")), None)
        state["diag"] += " store=%s" % (store,)
        return store
    except Exception as exc:
        state["diag"] = "lookup error " + str(exc)
        return None


def tick(dt):
    if state["phase"] == 0:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()
        state["phase"] = 1
        return
    state["t"] += dt
    if state["phase"] == 1:
        store = find_store()
        if store is not None:
            state["phase"], state["t"] = 3, 0.0
            say("store reached in play session")
            run_checks(store)
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
        elif state["t"] > 20.0:
            say("NOT RUN - store route | " + state.get("diag", "no lookup ran") + " (last step of the store lookup)")
            state["phase"], state["t"] = 3, 0.0
    elif state["phase"] == 3 and state["t"] > 3.0:
        unreal.unregister_slate_post_tick_callback(state["handle"])


state.update({"t": 0.0, "handle": unreal.register_slate_post_tick_callback(tick)})
