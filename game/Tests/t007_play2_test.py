# T007 play run 2 (QA): the town. Pip (thief) takes the pack rows; Tam (warrior) walks the town: shop, inn, hall desk,
# healer, Hobb; buys, sells, equips, rests; Brann pays the healer. Walks are teleports; walls are full height.
# Pictures go to Saved/Screenshots/T007 (QA copies them to work/T007/tests/shots). Result: Tests/t007_play2_result.txt.
import math, os, re, time, traceback
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "t007_play2_result.txt")
ITEMS = os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data", "items.json")
GUARD_S, FILE_WAIT_S, EYE_OFF, SEED = 38.0, 2.5, 20.0, 7007
PNG_SIG = b"\x89PNG\r\n\x1a\n"
MAIN = {"warrior": "str", "thief": "dex"}  # as in t007_core_test.py
# eye and target per spot (t006_fin_shots SHOTS; Z up, cm)
SPOTS = {"shop_front": ((-1700, 700, 160), (-2000, 700, 160)), "shopkeeper": ((-1530, 1250, 160), (-1750, 1250, 150)),
         "inn": ((1780, 1450, 160), (2000, 1450, 150)), "healer": ((-250, -1830, 160), (-250, -2050, 150)),
         "hobb": ((-264, 3884, 160), (-420, 4040, 110))}
lines, checks, R = [], [], {}
state = {"gen": None, "wait": 0.0, "busy": False, "done": False, "t0": 0.0, "fin": 0.0, "handle": None}


def say(msg):
    lines.append(str(msg))
    unreal.log("[T007PLAY2] " + str(msg))
    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def check(row, ok, detail=""):
    checks.append(bool(ok))
    say("CHECK %s %s | %s" % (row, "PASS" if ok else "FAIL", detail))


def not_run(rows, why):
    for row in rows:
        say("CHECK %s NOT RUN | %s" % (row, why))


def attempt(rows, fn):
    try:
        fn()
    except Exception as exc:
        not_run(rows, (str(exc) or type(exc).__name__).splitlines()[0])
        unreal.log_warning(traceback.format_exc())


def call(fn, *args):
    r = fn(*args)  # void and out-parameter results come back as None: read the state back instead
    return r if isinstance(r, bool) else None


def fld(o, *names):
    for n in names:
        try:
            return o.get_editor_property(n)
        except Exception:
            pass
    raise AttributeError("no field " + "/".join(names))


def world():
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    except Exception:
        return unreal.EditorLevelLibrary.get_game_world()


def store():
    if world() is None:
        return None
    return next((x for x in unreal.ObjectIterator(unreal.DDGameStore) if not x.get_name().startswith("Default__")), None)


def pawn_pc():
    w = world()
    return unreal.GameplayStatics.get_player_pawn(w, 0), unreal.GameplayStatics.get_player_controller(w, 0)


def talker(nid):
    cls = getattr(unreal, "DDTalker", unreal.Actor)
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), cls):
        if hasattr(a, "get_npc_id") and str(a.get_npc_id()) == nid:
            return a
    raise KeyError("no talker " + nid + " in the play world")


def talk(nid, label=None):
    # Cycle the talker's subjects (R key = cycle_action) to the one with this label, then press E (alt false):
    # the subject line, then that subject's town action. Without a label, subject 0 (plain talk) is used.
    t = talker(nid)
    if label:
        names = [str(n) for n in t.get_action_names()]
        if label not in names:
            raise KeyError("no subject %r on %s: %s" % (label, nid, names))
        want = names.index(label)
        for _ in range(len(names)):
            if int(t.get_action_index()) == want:
                break
            t.cycle_action()
        if int(t.get_action_index()) != want:
            raise KeyError("could not cycle %s to %r" % (nid, label))
    t.press_e(False)
    return str(t.get_last_said())


def page():
    try:
        m = next(x for x in unreal.ObjectIterator(unreal.DDMenu) if not x.get_name().startswith("Default__"))
        return ("open " if m.is_open() else "closed ") + str(m.current_page())
    except Exception as exc:
        return "menu not reachable (%s)" % type(exc).__name__


def ch(s, cid):
    return next(c for c in s.get_characters() if str(fld(c, "Id", "id")) == cid)


def packlist(s, cid):
    return [(str(fld(x, "Id", "id")), int(fld(x, "Count", "count"))) for x in fld(ch(s, cid), "Pack", "pack")]


def inpack(s, cid, item):
    return next((i for i, (k, _) in enumerate(packlist(s, cid)) if k == item), -1)


def worn(s, cid, slot):
    st = fld(fld(ch(s, cid), "Equipment", "equipment"), slot.capitalize(), slot)
    return str(fld(st, "Id", "id"))


def stock(s):  # item -> (quantity, price)
    return {str(fld(x, "Id", "id")): (int(fld(x, "Qty", "qty")), int(fld(x, "Price", "price"))) for x in s.get_stock()}


def gold(s, cid):
    return int(fld(ch(s, cid), "Gold", "gold"))


def vitals(s, cid):
    c = ch(s, cid)
    return int(fld(c, "HitPoints", "hit_points")), int(fld(c, "Mana", "mana"))


def is_dead(s, cid):
    return bool(fld(ch(s, cid), "Dead", "dead", "is_dead"))


def xp_level(s, cid):
    cl = fld(ch(s, cid), "Classes", "classes")[0]
    return int(fld(cl, "Xp", "xp")), int(fld(cl, "Level", "level"))


def day(s):  # no Python getter for the day; read it from DumpState text, or None
    m = re.search(r"[Dd]ay\W{1,4}(\d+)", str(s.dump_state()))
    return int(m.group(1)) if m else None


def data_price(item):  # (price, sell) from items.json, as text
    m = re.search(r'"id": "%s".*?"price": (\d+), "sell": (\d+)' % item, open(ITEMS, encoding="utf-8").read())
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def look(body, face, hair):
    a = unreal.DDAppearance()
    a.body, a.face, a.hair, a.clothes = body, face, hair, "clothes_1"
    a.skin_tone, a.hair_colour, a.cloth_colour = 0, 0, 0
    return a


def stats_for(cls):  # 14 in the class's own stat, 9 in the others (as t007_core_test.py)
    st = unreal.DDStats()
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        st.set_editor_property(k, 14 if k == MAIN[cls] else 9)
    return st


def make(s, name, gender, body, face, hair, cls):
    call(s.new_character, name, gender, look(body, face, hair), unreal.DDAlign.NEUTRAL, cls, stats_for(cls))
    return str(s.get_active_character_id())  # NewCharacter makes the new one active


def shot_dir():
    base = unreal.Paths.project_saved_dir()
    try:
        base = unreal.Paths.convert_relative_path_to_full(base)
    except Exception:
        pass
    d = os.path.normpath(os.path.join(base, "Screenshots", "T007"))
    os.makedirs(d, exist_ok=True)
    return d


def shot(name, eye, tgt):  # camera at eye looking at tgt (t006_fin_shots method); PNG checked after the file settles
    d = (tgt[0] - eye[0], tgt[1] - eye[1], tgt[2] - eye[2])
    rot = unreal.Rotator()
    rot.pitch, rot.yaw, rot.roll = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0])), 0.0
    pawn, pc = pawn_pc()
    pawn.set_actor_location(unreal.Vector(eye[0], eye[1], eye[2] - EYE_OFF), False, True)  # eye = origin + 20
    pc.set_control_rotation(rot)
    yield 0.4
    path = os.path.join(shot_dir(), name)
    if os.path.isfile(path):
        os.remove(path)
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, path)
    last, same, t0 = -1, 0, time.time()
    while time.time() - t0 < FILE_WAIT_S:
        yield 0.2
        if os.path.isfile(path):
            size = os.path.getsize(path)
            same = same + 1 if size > 0 and size == last else 0
            last = size
            if same >= 2:
                break
    ok = os.path.isfile(path) and open(path, "rb").read(8) == PNG_SIG
    say("PICTURE %s %s | %s | eye %s" % (name, "saved" if ok else "MISSING", path, eye))


def safe_shot(name, eye, tgt):
    try:
        yield from shot(name, eye, tgt)
    except Exception as exc:
        say("PICTURE %s NOT RUN | %s" % (name, exc))


def run():
    s = None
    for _ in range(200):
        s = store()
        if s is not None:
            break
        yield 0.1
    if s is None:
        return say("NOT RUN - store | no DDGameStore in the play world")
    call(s.new_game, "T007 play2")
    s.set_seed(SEED)
    gid, d_start = str(fld(s.get_current_game(), "Id", "id")), day(s)
    # Pip (thief): the pack rows
    pip = make(s, "Pip", "f", "body_f", "face_2", "hair_2", "thief")
    pot0 = sum(c for i, c in packlist(s, pip) if i == "con_potion")  # the starting kit already holds some
    call(s.add_item, pip, "con_potion", 10)

    def pack02():
        got = [c for i, c in packlist(s, pip) if i == "con_potion"]
        check("PACK-02", got == [9, pot0 + 10 - 9], "potion stacks %s (start %d + 10 added; stack cap 9)" % (got, pot0))

    attempt(["PACK-02"], pack02)

    def pack03():
        for _ in range(4):
            call(s.add_item, pip, "torch_dark", 1)
        call(s.equip_item, pip, inpack(s, pip, "torch_dark"))  # one torch to hand
        held = lambda: sum(c for i, c in packlist(s, pip) if i == "torch_dark") + (worn(s, pip, "weapon") == "torch_dark")
        n = held()
        call(s.add_item, pip, "torch_dark", 1)  # a fifth is refused
        check("PACK-03", n == 3 and held() == 3, "torches held %d after 4 added and 1 equipped; after a 5th: %d" % (n, held()))

    def pack01():
        for it in ("wpn_knife", "wpn_hatchet", "wpn_staff", "shd_plank", "shd_dwarf", "hlm_cap", "hlm_dwarf",
                   "arm_padded", "arm_mail", "con_crystal", "con_key", "wpn_sword"):
            call(s.add_item, pip, it, 1)
        slots = len(packlist(s, pip))
        check("PACK-01", slots == 12, "pack slots %d after 14 kinds were offered (cap 12)" % slots)

    attempt(["PACK-03"], pack03)
    attempt(["PACK-01"], pack01)
    # Tam (warrior): the town
    a = make(s, "Tam", "m", "body_m", "face_1", "hair_1", "warrior")
    call(s.add_gold, a, 5000)
    for it in ("wpn_sword", "shd_round", "hlm_iron", "arm_leather", "torch_dark", "wpn_hatchet", "wpn_knife"):
        call(s.add_item, a, it, 1)
    yield from safe_shot("play2_shop_front.png", *SPOTS["shop_front"])
    yield from safe_shot("play2_shopkeeper.png", *SPOTS["shopkeeper"])

    def shop():
        said, p = talk("shopkeeper", "Buy and sell"), page()
        st = stock(s)
        item = min((k for k in st if st[k][0] > 0), key=lambda k: st[k][1])
        g0 = gold(s, a)
        call(s.shop_buy, a, item)
        g1 = gold(s, a)
        call(s.shop_sell, a, inpack(s, a, "wpn_hatchet"))
        g2 = gold(s, a)
        check("SHOP-01", "open" in p and bool(said) and g1 < g0 and g2 > g1,
              "line %r; menu %s; bought %s for %d; sold hatchet for %d" % (said[:50], p, item, g0 - g1, g2 - g1))
        check("HELP-TOWN-05", g1 < g0 and g2 > g1, "gold %d to %d to %d at the counter" % (g0, g1, g2))

    def sold_out():
        st = stock(s)
        R["out"] = min((k for k in st if st[k][0] > 0), key=lambda k: st[k][0])
        for _ in range(60):
            if stock(s).get(R["out"], (0, 0))[0] <= 0:
                break
            call(s.shop_buy, a, R["out"])
        say("INFO %s quantity %d after buying until empty" % (R["out"], stock(s).get(R["out"], (-1, 0))[0]))

    def lists():
        st = stock(s)
        gear = any(k.startswith(("wpn_", "shd_", "hlm_", "arm_")) for k in st)
        sup = any(k.startswith("con_") for k in st)
        check("HELP-TOWN-04", gear and sup, "%d stock lines; gear %s; supplies %s" % (len(st), gear, sup))

    attempt(["SHOP-01", "HELP-TOWN-05"], shop)
    attempt(["SHOP-02"], sold_out)
    attempt(["HELP-TOWN-04"], lists)

    def equip1():
        for it in ("wpn_sword", "shd_round", "hlm_iron", "arm_leather"):
            call(s.equip_item, a, inpack(s, a, it))
        got = {k: worn(s, a, k) for k in ("weapon", "shield", "helmet", "armor")}
        check("EQP-01", got == {"weapon": "wpn_sword", "shield": "shd_round", "helmet": "hlm_iron", "armor": "arm_leather"}, str(got))

    attempt(["EQP-01"], equip1)
    yield from safe_shot("play2_arms_sword_shield.png", (-1530, 1250, 160), (-1430, 1250, 100))

    def equip2():
        call(s.equip_item, a, inpack(s, a, "wpn_knife"))
        check("EQP-04", worn(s, a, "weapon") == "wpn_knife" and inpack(s, a, "wpn_sword") >= 0,
              "weapon %s; sword back in pack %s" % (worn(s, a, "weapon"), inpack(s, a, "wpn_sword") >= 0))
        # T (ToggleTorch) from the knife in hand: the lightest dark torch goes into the weapon slot, lit.
        # (Equipping a torch with equip_item puts it in hand already lit; ToggleTorch then puts it away, so that is not this test.)
        R["lit"] = (call(s.toggle_torch, a), worn(s, a, "weapon"))

    def torch_off():
        R["off"] = (call(s.toggle_torch, a), worn(s, a, "weapon"))
        lit_ok = R["lit"][1] == "torch_dark" and R["lit"][0] is True
        off_ok = R["off"][1] == "wpn_knife"
        check("EQP-02", lit_ok and off_ok, "T from knife: returned %s, weapon %s (lit); T again: returned %s, weapon %s (knife back)"
              % (R["lit"][0], R["lit"][1], R["off"][0], R["off"][1]))

    attempt(["EQP-04"], equip2)
    yield from safe_shot("play2_arms_torch_shield.png", (-1230, 1250, 260), (-1530, 1250, 120))
    attempt(["EQP-02"], torch_off)
    d_town = day(s)
    yield from safe_shot("play2_inn.png", *SPOTS["inn"])

    def inn():
        said, p = talk("innkeeper", "Rent a room"), page()
        call(s.add_xp, a, 100000)  # the XP cap holds it
        x1, l1 = xp_level(s, a)
        call(s.damage_character, a, 5)
        call(s.spend_mana, a, 2)
        hp0, mp0 = vitals(s, a)
        g0, d1 = gold(s, a), day(s)
        rested = call(s.inn_rest, a)
        hp1, mp1 = vitals(s, a)
        g1 = gold(s, a)
        xr, lr = xp_level(s, a)
        call(s.add_xp, a, 50)
        x2, _ = xp_level(s, a)
        d2 = day(s)
        check("HELP-TOWN-01", "inn" in p and rested is not False and hp1 > hp0, "line %r; menu %s; HP %d to %d" % (said[:40], p, hp0, hp1))
        check("INN-01", rested is not False and g1 == g0, "rest %s; gold %d to %d (no charge expected)" % (rested, g0, g1))
        check("HELP-TOWN-02", hp1 > hp0 and mp1 > mp0 and g1 == g0,
              "HP %d to %d, mana %d to %d, gold %d to %d (full value not readable from Python)" % (hp0, hp1, mp0, mp1, g0, g1))
        check("INN-02", lr > l1 and x1 < 100000 and x2 > xr, "level %d to %d after rest; XP capped at %d, after rest %d, +50 gives %d" % (l1, lr, x1, xr, x2))
        if d_start is None or d1 is None or d2 is None:
            return not_run(["HELP-TOWN-03"], "day not readable through DumpState (start %s, town %s, after rest %s)" % (d_start, d1, d2))
        check("HELP-TOWN-03", d1 == d_start and d2 == d1 + 1 and d_town == d_start,
              "day at new game %s, entering town %s, after rest %s" % (d_start, d1, d2))

    attempt(["HELP-TOWN-01", "INN-01", "HELP-TOWN-02", "INN-02", "HELP-TOWN-03"], inn)
    try:
        hd = talker("hall_desk").get_actor_location()
        hall = ((hd.x + 220, hd.y, 160), (hd.x, hd.y, 150))
    except Exception as exc:
        hall = None
        say("PICTURE play2_hall.png NOT RUN | %s" % exc)
    if hall:
        yield from safe_shot("play2_hall.png", *hall)

    def hall_talk():
        said, p = talk("hall_desk"), page()
        check("HELP-TOWN-07", "creat" in p, "line %r; menu %s (ui.create.desk not built: known gap)" % (said[:50], p))

    attempt(["HELP-TOWN-07"], hall_talk)

    def death():
        call(s.apply_death, a)
        call(s.choose_wait, a)
        call(s.bring_body_home, a)
        return is_dead(s, a)

    try:
        dead = death()
    except Exception as exc:
        dead = None
        not_run(["HELP-TOWN-06", "DLG-02"], (str(exc) or type(exc).__name__).splitlines()[0])
    b = make(s, "Brann", "m", "body_m", "face_3", "hair_3", "warrior")
    call(s.add_gold, b, 100)
    yield from safe_shot("play2_healer.png", *SPOTS["healer"])

    def healer():
        # The fee comes from the dead character's purse first (Tam), then the active one's (Brann): count both.
        ta0, tb0 = gold(s, a), gold(s, b)
        R["heal"] = talk("healer_npc", "Bring back a body")
        ta1, tb1 = gold(s, a), gold(s, b)
        paid, back = (ta0 - ta1) + (tb0 - tb1), not is_dead(s, a)
        check("HELP-TOWN-06", dead and back and paid > 0,
              "Tam dead before %s, back after %s; Tam gold %d to %d, Brann gold %d to %d; paid %d" % (dead, back, ta0, ta1, tb0, tb1, paid))
        nums = [int(x) for x in re.findall(r"\d+", R["heal"])]
        check("DLG-02", "{" not in R["heal"] and paid in nums, "line %r; paid %d; numbers in line %s" % (R["heal"][:70], paid, nums))

    if dead is not None:
        attempt(["HELP-TOWN-06", "DLG-02"], healer)
    yield from safe_shot("play2_hobb.png", *SPOTS["hobb"])
    try:
        say("INFO Hobb line %r; his face and model are judged from play2_hobb.png" % talk("hobb")[:90])
    except Exception as exc:
        not_run(["HOBB-02"], (str(exc) or type(exc).__name__).splitlines()[0])

    def reload():
        call(s.autosave_now)
        call(s.load_game, gid)
        st = stock(s)
        q = st.get(R.get("out", ""), (-1, 0))[0]
        check("SHOP-02", q == 0, "%s quantity %d after autosave, load and the later days" % (R.get("out"), q))
        price, _ = data_price("wpn_hatchet")
        h = st.get("wpn_hatchet", (0, 0))
        check("SHOP-03", h[0] > 0 and price is not None and abs(h[1] - price / 2) <= 1,
              "sold hatchet listed %s at %d gold after reload; items.json price %s (half is %s)" % (h[0] > 0, h[1], price, price and price / 2))

    attempt(["SHOP-02", "SHOP-03"], reload)


def finish():
    if state["done"]:
        return
    state["done"], state["fin"] = True, time.time()
    say("T007 PLAY RUN 2 END: %d PASS, %d FAIL of %d checks run; rows not listed are NOT RUN" % (sum(checks), len(checks) - sum(checks), len(checks)))
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()


def tick(dt):
    if state["done"]:
        if time.time() - state["fin"] > 3.0 and state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
            state["handle"] = None
        return
    if state["gen"] is None or state["busy"]:
        return  # a picture pumps the Slate tick again: skip while busy
    if time.time() - state["t0"] > GUARD_S:
        say("NOT RUN - wall-clock guard %.0f s reached; the rest did not run" % GUARD_S)
        return finish()
    state["busy"] = True
    try:
        state["wait"] -= float(dt)
        if state["wait"] <= 0:
            state["wait"] = float(next(state["gen"]) or 0.0)
    except StopIteration:
        finish()
    except Exception:
        say("EXCEPTION\n" + traceback.format_exc())
        finish()
    finally:
        state["busy"] = False


def main():
    if os.path.exists(RESULT):
        os.remove(RESULT)
    state["t0"] = time.time()
    say("T007 play run 2 start (town)")
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls.load_level("/Game/Maps/TownLevel")  # the path DDDemoGameMode.cpp uses
    ls.editor_request_begin_play()
    state["gen"] = run()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


main()
