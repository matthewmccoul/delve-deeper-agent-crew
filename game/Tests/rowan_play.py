"""rowan_play: the game, played by the lead, not a test of anything. A ready-made hero, Rowan, a human Warrior, stands in town in front of
the shopkeeper, with character creation passed over. It stays open until the file END_TEST appears (or 28 minutes). By the Producer, 2026-12-28."""
import os, sys
import unreal
try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m
END = r"C:\src\Rep-One\dragon_run\END_TEST"


def close_menu():
    for x in unreal.ObjectIterator(unreal.DDMenu):
        try:
            if not x.get_name().startswith("Default__") and x.is_open():
                x.close()
        except Exception:
            pass


def main_steps():
    if os.path.exists(END):
        os.remove(END)
    while m.pawn() is None:
        yield 0.05
    yield 1.5
    close_menu()
    if not (yield from m.start_hero("warrior", "Rowan")):
        return
    yield 0.5
    close_menu()
    shop = [t for t in m.find_all("DDTalker") if "shopkeeper" in str(m.ret(m.call(t, "get_npc_id"))).lower()]
    if shop:
        yield from m.stand_in_front(shop[0], 250.0)
    p = m.pawn().get_actor_location()
    m.say("rowan ready", "PASS" if shop else "FAIL", "pawn at %.0f, %.0f, %.0f" % (p.x, p.y, p.z))
    while not os.path.exists(END):
        yield 0.5
    os.remove(END)
    m.say("end test", "PASS", "the lead said end test")


m.run(main_steps, limit=1680.0)
