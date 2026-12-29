"""T008 fight view, round 5 (sw-fight-view-5), piece: fights.

Test-only. Starts a warrior, walks into the dungeon, opens the two doors, wears a knife, then fights the
nearest ore golem (monster id mon_2) to its end. The pawn is TELEPORTED to 110 cm from the golem (m.stand_at);
there is no on-foot walk (sw-fight-view-6). The hero is healed to full before the first swing, and topped up
before any swing when HP is below TOP_UP_BELOW, so the hero is never let fall to 0 (a dead hero cannot be healed
back). Before the first swing the golem must hold focus and the angle line must be in the log, or the run stops.

Per swing it logs: the creature alive before and after, the smallest and largest angle the engine logged to
the aim point during the swing (log line "T008 fight-view-5 angle=..", written by UpdateFocusLook while the
hero's current focus is in a fight), whether the fight-keep window was on, and whether the focus held on the
golem at the end of the swing. Only swings where the creature is alive both before and after are counted.

After the third swing, with the golem alive, the hero turns 90 degrees away (control yaw +90, pitch kept),
logs whether the focus let go, turns back and logs whether it returned. Then the fight goes on to its end.

The first swing takes one picture mid-swing (fv5_golem_midswing): the key is pressed, 0.15 s pass, then the
picture is taken. The 1/8-height walls are a test setting only.
Results: Saved/Screenshots/T008/t008_sw_fight_view5_results.txt (through m.run).
"""
import os
import sys

import unreal

try:
    import dd_moves as m
    import t008_sw_float_steps as s
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m
    import t008_sw_float_steps as s

GOLEM = "mon_2"
STAND_CM = 110.0
TILT_WAIT_SEC = 2.0
LOG_NEEDLE = "T008 fight-view-5 angle"
KEEP_DEFAULT_DEG = 13.0
FIGHT_KEEP_DEG = 35.0
TURN_DEG = 90.0
TURN_AT_SWING = 3
SWINGS_MAX = 60
PRE_WAIT_SEC = 4.0      # wait this long for the golem to hunt (the angle line needs a fight) before the gate stops the run
TOP_UP_BELOW = 12.0     # one golem hit is at most 8 and checks come about every 1.5 s, so top up below 12 (max HP is about 13)


def _golem():
    """The nearest living ore golem in the dungeon, or None."""
    hero = m.pawn()
    best, bd = None, None
    for c in m.find_all("DDSceneCreature"):
        if str(m._monster_id(c)) != GOLEM or m.ret(m.call(c, "is_dead")) is True:
            continue
        if hero is None:
            return c
        d = m.dist2(c.get_actor_location(), hero.get_actor_location())
        if bd is None or d < bd:
            best, bd = c, d
    return best


def _alive(target):
    return m.ret(m.call(target, "is_dead")) is not True


def _focus_now():
    """The hero's focus object, or None. GetFocus is a UFUNCTION on ADDDemoCharacter."""
    ok, f = m.call(m.pawn(), "GetFocus")
    if not ok:
        return None
    return m._unpack(f)


def _is_focus_of(f, target):
    """True when the focus is attached to this creature (name compare)."""
    if f is None:
        return False
    parent = m.ret(m.call(f, "GetAttachParentActor"))
    return parent is not None and parent.get_name() == target.get_name()


def _focus_text(f):
    if f is None:
        return "no focus"
    text = m.ret(m.call(f, "GetPromptText"))
    parent = m.ret(m.call(f, "GetAttachParentActor"))
    pname = parent.get_name() if parent is not None else "no attach parent"
    return "focus %s; prompt '%s'; attach parent %s" % (f.get_name(), text, pname)


def _rot(pc):
    """(pitch, yaw) of the controller, or (None, None)."""
    try:
        r = pc.get_control_rotation()
        return round(r.pitch, 1), round(r.yaw, 1)
    except Exception:  # noqa: BLE001
        return None, None


def _angles(off):
    """(values, keep flags) of the angle log lines written after byte offset off."""
    vals, keep = [], []
    for ln in m._log_since(off, LOG_NEEDLE):
        parts = dict(p.split("=", 1) for p in ln.split() if "=" in p)
        try:
            vals.append(float(parts["angle"]))
            keep.append(parts.get("fightkeep") == "1")
        except (KeyError, ValueError):
            pass
    return vals, keep


def _hero_down(sv):
    """True or False from the active hero's bDead flag (FDDCharacter, read through get_character, as
    dd_moves._hero_now does). None when the flag cannot be read. ActiveHeroIsDown is plain C++ (not a
    UFUNCTION), so Python cannot call it; that was the fault in the first run of this script."""
    c = m.ret(m.call(sv, "get_character", m.HERO["id"]))
    if c is None:
        return None
    for name in ("b_dead", "bDead"):
        try:
            return bool(c.get_editor_property(name))
        except Exception:  # noqa: BLE001
            continue
    return None


def _wait_topup(sv, secs):
    """Wait secs in half-second steps; top the hero up whenever HP is below TOP_UP_BELOW (no wait is left unchecked)."""
    t = 0.0
    while t < secs:
        yield 0.5
        t += 0.5
        hp, _down = _state(sv)
        if hp is not None and hp < TOP_UP_BELOW:
            m.call(sv, "heal_character", m.HERO["id"], 200)
            m.say("top up during a wait", "INFO", "hp %s below %g during the wait; healed to full" % (hp, TOP_UP_BELOW))


def _state(sv):
    """(hp, down) of the active hero now."""
    h = m._hero_now() or {}
    return h.get("hp"), _hero_down(sv)


def _swing(target, sv, n, first=False):
    """One swing. Returns one row dict for the log and the totals."""
    alive_before = _alive(target)
    hp_b, down_b = _state(sv)
    off = m._log_offset()
    if first:
        m.key("LeftMouseButton", 0.3)
        yield 0.15
        yield from m.shot("fv5_golem_midswing")
        yield 0.75
    else:
        yield from s.swing_and_watch(target, {"seen": set(), "hit": None, "miss": None, "texts": []})
    vals, keep = _angles(off)
    f = _focus_now()
    hp_a, down_a = _state(sv)
    row = {
        "n": n,
        "alive_before": alive_before,
        "alive_after": _alive(target),
        "amin": min(vals) if vals else None,
        "amax": max(vals) if vals else None,
        "nlines": len(vals),
        "fightkeep": any(keep),
        "held": _is_focus_of(f, target),
        "hp_before": hp_b,
        "hp_after": hp_a,
        "down_before": down_b,
        "down_after": down_a,
    }
    m.say("swing %02d" % n, "INFO",
          "hp before %s, after %s; hero down before %s, after %s; alive before %s, after %s; "
          "angle min %s max %s (%d lines, fight-keep %s); focus held %s; %s"
          % (row["hp_before"], row["hp_after"], row["down_before"], row["down_after"],
             row["alive_before"], row["alive_after"], _fmt(row["amin"]), _fmt(row["amax"]),
             row["nlines"], row["fightkeep"], row["held"], _focus_text(f)))
    return row


def _fmt(v):
    return "n/a" if v is None else "%.2f" % v


def _turn_test(target):
    """Turn the hero 90 degrees away with the golem alive, log focus let go, turn back, log focus returns."""
    pc = m.controller()
    p0, y0 = _rot(pc)
    if p0 is None:
        m.say("turn test", "FAIL", "could not read the controller rotation; turn test skipped")
        return
    off = m._log_offset()
    pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=p0, yaw=y0 + TURN_DEG))
    yield 1.0
    f_away = _focus_now()
    away_vals, _ = _angles(off)
    lets_go = not _is_focus_of(f_away, target)
    m.say("turn away 90 deg", "PASS" if lets_go else "FAIL",
          "yaw %s -> %s; creature alive %s; focus lets go %s; angle max %s (%d lines); %s"
          % (y0, y0 + TURN_DEG, _alive(target), lets_go, _fmt(max(away_vals) if away_vals else None),
             len(away_vals), _focus_text(f_away)))

    off2 = m._log_offset()
    pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=p0, yaw=y0))
    yield 1.0
    f_back = _focus_now()
    back_vals, _ = _angles(off2)
    returns = _is_focus_of(f_back, target)
    m.say("turn back", "PASS" if returns else "FAIL",
          "yaw back to %s; creature alive %s; focus returns %s; angle min %s (%d lines); %s"
          % (y0, _alive(target), returns, _fmt(min(back_vals) if back_vals else None),
             len(back_vals), _focus_text(f_back)))


def _fight(target, sv, spot, start_off):
    """Teleport beside the golem, gate on focus and the angle line, then swing to the end. Returns (outcome, rows)."""
    if not m.stand_at(target, STAND_CM):
        m.say("fv5 ore golem teleport", "FAIL", "could not place the pawn beside the golem; stopped")
        return "no teleport", []
    m.say("fv5 ore golem teleport", "PASS",
          "TELEPORT, not a walk: pawn placed %g cm from the golem by m.stand_at" % STAND_CM)
    m.call(sv, "heal_character", m.HERO["id"], 200)
    yield 0.4

    # Gate before the first swing: the golem holds focus and the angle line is in the log.
    waited = 0.0
    while True:
        ok_now = _is_focus_of(_focus_now(), target) and bool(m._log_since(start_off, LOG_NEEDLE))
        if ok_now or waited >= PRE_WAIT_SEC:
            break
        yield 0.5
        waited += 0.5
    f = _focus_now()
    focus_ok = _is_focus_of(f, target)
    line_ok = bool(m._log_since(start_off, LOG_NEEDLE))
    hp, down = _state(sv)
    gate = focus_ok and line_ok and down is not None
    m.say("before the first swing", "PASS" if gate else "FAIL",
          "focus on golem %s; angle line in log %s (waited %.1f s); hp %s; hero down %s (None = flag not readable); %s"
          % (focus_ok, line_ok, waited, hp, down, _focus_text(f)))
    if not gate:
        return "gate failed before the first swing", []

    pc = m.controller()
    p0, y0 = _rot(pc)
    rows = []
    turned = False
    for n in range(1, SWINGS_MAX + 1):
        if not _alive(target):
            return "fell", rows
        if spot is not None and m.ret(m.call(sv, "is_monster_dead", spot)) is True:
            return "fell", rows
        hp, down = _state(sv)
        if down is True:
            m.say("hero down before swing %02d" % n, "FAIL", "hp %s; hero is down; the script stops here" % hp)
            return "hero down before swing %d" % n, rows
        if hp is not None and hp < TOP_UP_BELOW:
            m.call(sv, "heal_character", m.HERO["id"], 200)
            yield 0.4
            m.say("top up before swing %02d" % n, "INFO",
                  "hp %s below %g; healed to full before the swing" % (hp, TOP_UP_BELOW))
        if n == 1:
            rows.append((yield from _swing(target, sv, n, first=True)))
            yield from _wait_topup(sv, TILT_WAIT_SEC)
            p1, y1 = _rot(pc)
            m.say("tilt after the first swing", "INFO",
                  "pitch %s -> %s; yaw %s -> %s (tilt sets pitch only)" % (p0, p1, y0, y1))
        else:
            if not turned and n == TURN_AT_SWING and _alive(target):
                yield from _turn_test(target)
                turned = True
            rows.append((yield from _swing(target, sv, n)))
        last = rows[-1]
        if last["down_after"] is True or (last["hp_after"] is not None and last["hp_after"] <= 0):
            m.say("hero down after swing %02d" % n, "FAIL",
                  "hp %s; hero is down after this swing; the script stops here" % last["hp_after"])
            return "hero down after swing %d" % n, rows
        yield 0.3
    return "time ran out", rows


def _summary(rows):
    """Totals over swings where the creature was alive both before and after the swing. Writes one row per total."""
    counted = [r for r in rows if r["alive_before"] and r["alive_after"]]
    held = [r for r in counted if r["held"]]
    lost = [r for r in counted if not r["held"]]
    maxes = [r["amax"] for r in counted if r["amax"] is not None]
    over_keep = [r for r in counted if r["amax"] is not None and r["amax"] > KEEP_DEFAULT_DEG]
    over_keep_held = [r for r in over_keep if r["held"]]
    m.say("swing total (creature alive at the swing)", "INFO", "%d swings counted" % len(counted))
    m.say("swings with focus held", "INFO", "%d held, %d lost" % (len(held), len(lost)))
    m.say("largest angle in any swing", "INFO", _fmt(max(maxes) if maxes else None))
    m.say("swings with the aim past the narrow %g deg keep limit" % KEEP_DEFAULT_DEG, "INFO",
          "%d swings; focus held on %d of them" % (len(over_keep), len(over_keep_held)))
    if lost:
        m.say("lost swings, cause", "INFO",
              "; ".join("swing %02d: angle max %s, fight-keep %s" % (r["n"], _fmt(r["amax"]), r["fightkeep"])
                        for r in lost))


def _main():
    start_off = m._log_offset()
    ok = yield from m.start_hero("warrior", "Kel")
    if not ok:
        return
    down = yield from _safe(m.go_down, "go_down")
    if not down:
        m.say("walk to the dungeon", "FAIL", "could not walk into the dungeon; stopped")
        return
    for eid in ("e02", "e03"):
        opened = yield from s.open_door(eid)
        if not opened:
            m.say("door %s" % eid, "FAIL", "door %s did not open; stopped" % eid)
            return
    knifed = yield from s.knife()
    if not knifed:
        m.say("knife", "FAIL", "could not wear a knife; stopped")
        return

    golem = _golem()
    if golem is None:
        m.say("ore golem", "FAIL", "no living creature with monster id %s in the dungeon" % GOLEM)
        return
    sv = m.store()
    spot = m.ret(m.call(golem, "get_spot_id"))
    outcome, rows = yield from _fight(golem, sv, spot, start_off)
    _summary(rows)
    m.say("fight ore golem", "PASS" if outcome == "fell" else "FAIL",
          "%s after %d swings" % (outcome, len(rows)))


def _safe(fn, label):
    """Run one step; a failure is a FAIL row, not a crash."""
    try:
        return (yield from fn())
    except Exception as e:  # noqa: BLE001
        m.say(label, "FAIL", "exception: %s" % e)
        return None


m.run(_main, results="t008_sw_fight_view5_results.txt")
