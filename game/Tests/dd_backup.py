"""dd_backup.py: T008 backups check. Make a backup, spend gold, restore the backup, check the gold came back.

Writes Saved/Screenshots/T008/dd_backup_results.txt (via dd_moves.run).
"""

import os
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m


def main_steps():
    yield from m.start_hero("warrior", "Backup Test")
    s = m.store()
    gid = None
    g = m.ret(m.call(s, "get_current_game"))
    if g is not None:
        gid = g.get_editor_property("id")

    before = yield from m.read_hero()
    if before is None:
        m.say("backup_start", "FAIL", "no hero to test with")
        return

    had_before = m.ret(m.call(s, "has_backup", gid))
    m.say("has_backup_before", "PASS" if had_before is False else "FAIL", "has_backup before make: %s" % had_before)

    ok, made = m.call(s, "make_backup")
    yield 0.8
    m.say("make_backup", "PASS" if ok else "FAIL", "make_backup: %s" % (made,))

    has_now = m.ret(m.call(s, "has_backup", gid))
    m.say("has_backup_after", "PASS" if has_now is True else "FAIL", "has_backup after make: %s" % has_now)

    yield from m.buy_item("torch_dark")
    spent = yield from m.read_hero()
    if spent is not None and before is not None:
        changed = spent["gold"] != before["gold"]
        m.say("gold_spent", "PASS" if changed else "FAIL",
              "gold before=%s after buy=%s" % (before["gold"], spent["gold"]))

    ok, msg = m.call(s, "restore_backup", gid)
    yield 1.5
    m.say("restore_backup", "PASS" if ok else "FAIL", "restore_backup: %s" % (msg,))

    placed, pmsg = m.apply_active()
    yield 0.6
    back = yield from m.read_hero()
    if back is not None and before is not None:
        same = back["gold"] == before["gold"] and back["day"] == before["day"]
        m.say("gold_restored", "PASS" if same else "FAIL",
              "gold before=%s after restore=%s; day before=%s after restore=%s; apply: %s"
              % (before["gold"], back["gold"], before["day"], back["day"], pmsg))


m.run(main_steps)
