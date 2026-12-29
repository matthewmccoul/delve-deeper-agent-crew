"""t008_qa_win_save_test.py: T008 piece whole-game, QA win-save (brief work/T008/briefs/T008-qa-win-save.md).

A tool for the last package check, not a feature. One run makes a saved game that starts one key press from the win:
Warrior "Ada", bandits brought to allied (gift + inn rest each day, as t008_toll_allied_test.py), down into the
dungeon, stood 150 cm in front of the Descent so its prompt shows. Then:
  1. checks: alive, bandit stage allied, no creature hunting her, descent prompt shows and is not barred;
  2. saves her place with the game's own save: MoveCharacter(hero, Dungeon, spot, pawn location - 100 z, control yaw)
     (what ADDDemoGameMode::SaveHeroPlace does; SaveHeroPlace is not callable from Python), then AutosaveNow;
  3. loads that save (LoadGame + ApplyActiveCharacter, the menu's load route), and checks the same prompt shows
     again without moving her; one picture;
  4. copies Saved/SaveGames/DD/<game> to Saved/WinSave/DD/<game> in the project and checks the sizes match;
  5. after the copy, presses E: the win page (descent prompt goes empty, proxy for IsDemoOver); one picture.
Store route for the gifts (TalkDo), as in the allied test. Walls are 1/8 height for testing only.

Run from the crew folder:
    orchestration/unreal_test.sh t008_qa_win_save_test.py
Rows go to Saved/Screenshots/T008/t008_qa_win_save_test_results.txt.
"""

import os
import shutil
import sys

import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

GROUP = "bandits"
DESCENT_ID = "descent"
ALLIED_BAND = 4
DAYS_MAX = 20
GIFT_GOLD = 50
TOP_UP = 800
STAND_D = 150.0
STAND_MAX = 270.0  # the Descent's focus reach is 280 cm (ADDDemoInteractable::FocusReach)
STAND_STEP = 10.0
WIN_WAIT = 15.0
LOAD_WAIT = 30.0
NEAR_CM = 60.0


def _store():
    return m.store()


def _stage():
    return m.ret(m.call(_store(), "TalkStage", m.HERO["id"], GROUP))


def _by_id(demo_id):
    for a in m.find_all("DDDemoInteractable"):
        ok, v = m.call(a, "GetDemoId")
        if ok and str(v) == demo_id:
            return a
    return None


def _prompt(a):
    ok, v = m.call(a, "GetPromptText")
    return str(v) if ok else "no prompt (%s)" % v


def _focus_is(a):
    p = m.pawn()
    if p is None or a is None:
        return False
    ok, f = m.call(p, "GetFocus")
    return bool(ok) and f is not None and f == a


def _level_view():
    c = m.controller()
    if c is None:
        return
    r = c.get_control_rotation()
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=r.yaw))


def _field(obj, *names):
    for n in names:
        try:
            return getattr(obj, n)
        except Exception:  # noqa: BLE001
            pass
        try:
            return obj.get_editor_property(n)
        except Exception:  # noqa: BLE001
            pass
    return None


def _gift_today(day):
    s = _store()
    choice = unreal.DDTalkChoice.GIVE_GIFT
    ok, can = m.call(s, "TalkCan", m.HERO["id"], GROUP, choice)
    if not ok or not _field(can, "bPossible", "b_possible"):
        m.say("gift day %d" % day, "FAIL", "TalkCan refused (%s)" % (_field(can, "Why", "why") if ok else can))
        return False
    ok, res = m.call(s, "TalkDo", m.HERO["id"], GROUP, choice, "", GIFT_GOLD)
    success = ok and bool(_field(res, "bSuccess", "b_success"))
    m.say("gift day %d" % day, "PASS" if success else "FAIL", "stage now %s (%s)" % (_stage(), res if not ok else "ok"))
    return success


def _hunters():
    out = []
    for c in m.find_all("DDSceneCreature"):
        if m.ret(m.call(c, "IsHunting")):
            out.append(str(m.ret(m.call(c, "GetMonsterId"))))
    return out


def _game_id():
    g = m.ret(m.call(_store(), "get_current_game"))
    return str(g.get_editor_property("id")) if g is not None else None


def _char():
    return m.ret(m.call(_store(), "get_character", m.HERO["id"]))


def _sizes(root):
    out = {}
    for dp, _dn, fns in os.walk(root):
        for fn in fns:
            p = os.path.join(dp, fn)
            out[os.path.relpath(p, root)] = os.path.getsize(p)
    return out


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 1.0
    ok, _ = m.call(_store(), "AddGold", m.HERO["id"], TOP_UP)
    m.say("gold top-up", "PASS" if ok else "FAIL", "AddGold %d (test setting)" % TOP_UP)

    for day in range(1, DAYS_MAX + 1):
        if (_stage() or 0) >= ALLIED_BAND:
            break
        if not _gift_today(day):
            return
        yield 0.5
        if not (yield from m.rest_at_inn()):
            m.say("rest", "FAIL", "rest_at_inn failed on day %d" % day)
            return
    stage = _stage()
    if not m.say("reach allied", "PASS" if (stage or 0) >= ALLIED_BAND else "FAIL", "bandit stage %s" % stage):
        return

    if not (yield from m.go_down()):
        m.say("enter dungeon", "FAIL", "could not walk into the dungeon")
        return
    yield 3.0

    desc = _by_id(DESCENT_ID)
    if desc is None:
        m.say("find descent", "FAIL", "no DDDemoInteractable %s" % DESCENT_ID)
        return
    m.call(_store(), "HealCharacter", m.HERO["id"], 9999)
    # Run 3 finding: the save keeps yaw but not pitch, so after a load she looks level and, at 150 cm, the Descent's aim
    # point is outside the 11-degree look window (no focus, E does nothing). So: look level (as a load leaves her) and
    # step back until the game's own focus picks the Descent; that stand is the one saved.
    stand_used, focused = None, False
    d_try = STAND_D
    while d_try <= STAND_MAX:
        m.stand_at(desc, d_try)
        _level_view()
        yield 0.4
        if _focus_is(desc):
            stand_used, focused = d_try, True
            break
        d_try += STAND_STEP
    m.say("level-view stand", "PASS" if focused else "FAIL",
          "descent in focus with a level view at %s cm (tried %.0f..%.0f)" % (stand_used, STAND_D, STAND_MAX))
    if not focused:
        return
    yield 1.0
    c = _char()
    hp = c.get_editor_property("hit_points") if c else None
    dead = _field(c, "dead", "b_dead") if c else None  # Python drops the b of bDead
    hunters = _hunters()
    prompt0 = _prompt(desc)
    ready = (hp or 0) > 0 and not dead and (_stage() or 0) >= ALLIED_BAND and not hunters \
        and prompt0.strip() != "" and "barred" not in prompt0.lower()
    m.say("ready at descent", "PASS" if ready else "FAIL",
          "hp %s dead %s stage %s hunters %s prompt [%s]" % (hp, dead, _stage(), hunters, prompt0))
    if not ready:
        return

    # 2. save her place with the game's own save (as SaveHeroPlace does), before E is pressed
    p = m.pawn()
    loc = p.get_actor_location()
    yaw = m.controller().get_control_rotation().yaw
    spot = c.get_editor_property("spot_id")
    foot = unreal.Vector(loc.x, loc.y, loc.z - 100.0)
    ok_mv, r_mv = m.call(_store(), "MoveCharacter", m.HERO["id"], unreal.DDPlace.DUNGEON, spot, foot, yaw)
    ok_sv, r_sv = m.call(_store(), "AutosaveNow")
    yield 3.0  # the autosave file is written off the game thread
    gid = _game_id()
    c = _char()
    saved_pos = c.get_editor_property("position")
    saved_ok = ok_mv and bool(r_mv) and ok_sv and bool(r_sv) and "DUNGEON" in str(c.get_editor_property("place")).upper()
    m.say("save place", "PASS" if saved_ok else "FAIL",
          "game %s; MoveCharacter %s, AutosaveNow %s; pawn (%.0f, %.0f, %.0f) yaw %.1f; saved place %s spot %s "
          "position (%.0f, %.0f, %.0f) yaw %.1f"
          % (gid, r_mv, r_sv, loc.x, loc.y, loc.z, yaw, c.get_editor_property("place"), spot,
             saved_pos.x, saved_pos.y, saved_pos.z, c.get_editor_property("yaw")))
    if not saved_ok:
        return

    # 3. load that save (the menu's route: LoadGame for the autosave, then ApplyActiveCharacter)
    ok_ld, r_ld = m.call(_store(), "LoadGame", gid)
    loaded = ok_ld and m._flag(r_ld)
    placed, pmsg = m.apply_active() if loaded else (False, "not loaded")
    m.say("load save", "PASS" if (loaded and placed) else "FAIL", "LoadGame %s; apply %s %s" % (r_ld, placed, pmsg))
    if not (loaded and placed):
        return
    waited, back = 0.0, False
    while waited < LOAD_WAIT:
        yield 1.0
        waited += 1.0
        d = _by_id(DESCENT_ID)
        pw = m.pawn()
        if d is not None and pw is not None and waited >= 4.0:
            ploc = pw.get_actor_location()
            if m.dist2(ploc, loc) < NEAR_CM and abs(ploc.z - loc.z) < NEAR_CM and _prompt(d).strip() != "" \
                    and _focus_is(d):
                back = True
                break
    desc = _by_id(DESCENT_ID)
    pw = m.pawn()
    ploc = pw.get_actor_location() if pw else unreal.Vector()
    pyaw = m.controller().get_control_rotation().yaw if m.controller() else 0.0
    prompt1 = _prompt(desc) if desc else "no descent"
    in_focus = _focus_is(desc)
    same = back and prompt1 == prompt0 and in_focus
    m.say("prompt after load", "PASS" if same else "FAIL",
          "after %.0f s: pawn (%.0f, %.0f, %.0f) yaw %.1f (saved stand %.0f, %.0f, %.0f yaw %.1f); prompt [%s] "
          "(before [%s]); descent in focus %s; hunters %s; stage %s"
          % (waited, ploc.x, ploc.y, ploc.z, pyaw, loc.x, loc.y, loc.z, yaw, prompt1, prompt0, in_focus, _hunters(),
             _stage()))
    yield from m.take_picture("winsave_loaded")
    if not same:
        return

    # 4. copy the game's whole folder, before E, and compare sizes
    saved = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
    src = os.path.normpath(os.path.join(saved, "SaveGames", "DD", gid))
    dst = os.path.normpath(os.path.join(saved, "WinSave", "DD", gid))
    try:
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        a, b = _sizes(src), _sizes(dst)
        match = bool(a) and a == b
        m.say("copy save", "PASS" if match else "FAIL",
              "%s -> %s; %d files, %d bytes; sizes match %s; files %s"
              % (src, dst, len(b), sum(b.values()), match, sorted(b.items())))
    except Exception as e:  # noqa: BLE001
        m.say("copy save", "FAIL", "copy %s -> %s failed: %s" % (src, dst, e))
        return
    if not match:
        return

    # 5. after the copy, E: the win page
    yield 0.5
    m.key("E", 0.2)
    waited, won = 0.0, False
    while waited < WIN_WAIT:
        yield 0.5
        waited += 0.5
        if _prompt(desc).strip() == "":
            won = True
            break
    m.say("descent wins", "PASS" if won else "FAIL", "prompt empty after %.1f s: %s" % (waited, won))
    yield 2.0
    yield from m.take_picture("winsave_win")
    m.say("summary", "PASS" if won else "FAIL", "win save at %s; win after E %s" % (dst, won))


m.run(main_steps, limit=1800.0, level="/Game/Maps/TownLevel", results="t008_qa_win_save_test_results.txt")
