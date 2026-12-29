"""t008_enum_probe_test.py: T008 piece the-win (sw-toll), PROBE for the allied gift route.

Question: how can Python name UDDGameStore::TalkCan's EDDTalkChoice parameter (GiveGift)?
Run 3 of the allied test showed unreal.EDDTalkChoice is not exposed and a raw int is refused
("Cannot nativize 'int' as 'Choice' (EnumProperty)").

This probe only reads names and calls TalkCan (a check, no TalkDo, no gift, no gold spent).
Rows go to Saved/Screenshots/T008/t008_enum_probe_results.txt.
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

GROUP = "bandits"


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0

    names = sorted(n for n in dir(unreal) if "choice" in n.lower() or "talk" in n.lower())
    m.say("unreal names", "PASS", "%d matches: %s" % (len(names), names))

    s = m.store()
    hid = m.HERO["id"]
    tries = [
        ("str GiveGift", "GiveGift"),
        ("str EDDTalkChoice::GiveGift", "EDDTalkChoice::GiveGift"),
        ("str DDTalkChoice::GiveGift", "DDTalkChoice::GiveGift"),
        ("int 1", 1),
    ]
    for label, val in tries:
        ok, res = m.call(s, "TalkCan", hid, GROUP, val)
        m.say("talkcan " + label, "PASS" if ok else "FAIL", str(res)[:300])
        yield 0.2

    for enum_name in ("EDDTalkChoice", "DDTalkChoice"):
        enum = getattr(unreal, enum_name, None)
        if enum is None:
            m.say("enum object " + enum_name, "FAIL", "unreal.%s not present" % enum_name)
            continue
        gg = getattr(enum, "GIVE_GIFT", None) or getattr(enum, "GiveGift", None)
        m.say("enum object " + enum_name, "PASS" if gg is not None else "FAIL",
              "GiveGift value: %r" % (gg,))
        if gg is not None:
            ok, res = m.call(s, "TalkCan", hid, GROUP, gg)
            m.say("talkcan enum " + enum_name, "PASS" if ok else "FAIL", str(res)[:300])
        yield 0.2


m.run(main_steps, limit=300.0, level="/Game/Maps/TownLevel", results="t008_enum_probe_results.txt")
