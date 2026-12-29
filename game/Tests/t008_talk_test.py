"""t008_talk_test.py: the talk hooks in the dungeon (T008 piece sw-talk-hooks).

Uses dd_moves (Tests/dd_moves.py) and the store's talk calls, as t008_talk_core_test.py does.
0. Warrior Ada starts a game (start_hero); the store makes new heroes in the same world (new_character).
1. For each new hero in turn: gifts a potion a day, asks for peace until one ask succeeds, then asks for loot
   once at friendly (seeded rolls). A refused loot ask moves on to the next new hero (brief: ask with new heroes
   until a loot ask succeeds).
2. The hero who gave up loot is made active, gets gear, and goes down to the dungeon.
3. The hero stands beside the cave crawler (mon_1): it does not hunt or strike (one picture).
4. The hero strikes it: the group is hostile again (stage 0) and the crawler hunts.
5. The hero kills it: the kill pays XP and drops nothing (log "loot given up in talk: no drops"; gold and pack unchanged).
Rows: dd_moves results for this script, in Screenshots/T008.
"""
import math
import os
import random
import sys
import unreal

try:
    import dd_moves as m
except ImportError:
    sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
    import dd_moves as m

C = unreal.DDTalkChoice
GROUP = "mon_1"
NAMES = ["Ada", "Bram", "Cael", "Dria", "Eske", "Fen", "Gorin", "Hild",
         "Ivo", "Jory", "Kell", "Lira", "Maud", "Nessa", "Orla", "Pell",
         "Quill", "Rhun", "Sable", "Tamsin", "Uld", "Vesk", "Wren", "Yara"]


def talk(fn, choice, item=None, gold=0):
    args = [m.HERO["id"], GROUP, choice] + ([item or unreal.Name("None"), gold] if fn == "talk_do" else [])
    r = m.ret(m.call(m.store(), fn, *args))
    keys = ("possible", "why", "rolled", "roll", "chance", "success", "score_before", "score_after", "xp", "line_kind", "gold")
    out = {}
    for k in keys:
        try:
            out[k] = r.get_editor_property(k)
        except Exception:
            try:
                out[k] = r.get_editor_property("b_" + k)
            except Exception:
                out[k] = None
    return out


def seed_for(tag, n, day):
    """A well-spread seed per (roll kind, hero, day). Small consecutive seeds gave correlated first rolls in runs 6-7
    (16 loot rolls all 58-90), so the seed is drawn from a hash instead; the rule code is unchanged."""
    return random.Random("t008-%s-%d-%d" % (tag, n, day)).randint(1, 2 ** 31 - 2)


def check(name, ok, detail):
    m.say(name, "PASS" if ok else "FAIL", str(detail)[:300])


# The creature's own sight rule (DDSceneCreature.cpp SeesPlayer, lines 324-361; crawler data monsters.json mon_1).
EYE_CM = 20.0      # DDSceneCreature.h EyeCm: the eye sits this far above the creature's location
SIGHT_CM = 1200.0  # monsters.json mon_1 sight_cm (SightRangeCm)
CAMERA_CM = 64.0   # DDDemoCharacter.cpp line 65: the first-person camera sits this far above the pawn's origin


def _object_types():
    """The two channels SeesPlayer queries: WorldStatic and WorldDynamic (DDSceneCreature.cpp lines 351-352).
    The editor names them ObjectTypeQuery.ECC_WORLD_STATIC and ECC_WORLD_DYNAMIC (the OBJECT_TYPE_QUERY1/2
    names are deprecated, run 9 log)."""
    return [unreal.ObjectTypeQuery.ECC_WORLD_STATIC, unreal.ObjectTypeQuery.ECC_WORLD_DYNAMIC]


def trace(start, end, ignore):
    """A sightline trace over WorldStatic and WorldDynamic, as SeesPlayer does. Returns (blocked, hit_result)."""
    return unreal.SystemLibrary.line_trace_single_for_objects(
        world_context_object=m.world(),
        start=unreal.Vector(start[0], start[1], start[2]),
        end=unreal.Vector(end[0], end[1], end[2]),
        object_types=_object_types(),
        trace_complex=False,
        actors_to_ignore=ignore,
        draw_debug_type=unreal.DrawDebugTrace.NONE,
        ignore_self=True)


def _attached(actor):
    """The actors attached to the crawler: SeesPlayer ignores them too."""
    try:
        return list(actor.get_attached_actors())
    except Exception:
        return []


def hit_name(hit):
    """The name of the actor a trace hit, or 'none'."""
    try:
        a = hit.get_actor()
        return a.get_name() if a is not None else "none"
    except Exception:
        return "unreadable"


def hit_of(res):
    if isinstance(res, tuple):
        return bool(res[0]), (res[1] if len(res) > 1 else None)
    return bool(res), None


def clear_spot(crawler, dists, label):
    """Stand the hero where the crawler can see it by its own rule (SeesPlayer): the eye is the crawler's location
    plus EYE_CM up; the hero's location is within SIGHT_CM of the eye; and the WorldStatic/WorldDynamic trace from
    the eye to the hero is NOT blocked (the crawler, the hero and the crawler's attached actors are ignored).
    The spot is dists[i] cm from the crawler at the hero's own height. Returns True if placed. If no spot
    qualifies, the hero is NOT moved and the sightline check is recorded FAIL (no silent fallback)."""
    p = m.pawn()
    if p is None:
        check("sightline %s" % label, False, "no pawn")
        return False
    pl = p.get_actor_location()
    ol = crawler.get_actor_location()
    eye = (ol.x, ol.y, ol.z + EYE_CM)
    tgt = (ol.x, ol.y, ol.z + 60.0)  # the aim: the body's centre, a little above the eye
    ignore = [p, crawler] + _attached(crawler)
    base = math.degrees(math.atan2(pl.y - ol.y, pl.x - ol.x))
    for d in dists:
        for k in range(12):
            b = math.radians(base + 30.0 * k)
            cx, cy = ol.x + d * math.cos(b), ol.y + d * math.sin(b)
            seen = (cx, cy, pl.z)
            if math.dist(eye, seen) > SIGHT_CM:
                continue
            blocked, hit = hit_of(trace(eye, seen, ignore))
            if not blocked:
                return _place(p, crawler, cx, cy, pl.z, tgt, d,
                              "creature sight rule: eye +%d cm, unblocked, within %d cm" % (EYE_CM, SIGHT_CM), label)
    check("sightline %s" % label, False,
          "no spot at %s cm with an unblocked creature-sight line; hero not moved" % (dists,))
    return False


def view_probe(crawler, label):
    """Record where the camera really is and what the view's centre line first hits, before the picture.
    Rows are INFO: they explain a picture, they do not pass or fail it."""
    c = m.controller()
    p = m.pawn()
    ol = crawler.get_actor_location()
    pl = p.get_actor_location() if p is not None else None
    rot = c.get_control_rotation() if c is not None else None
    txt = "crawler (%.0f, %.0f, %.0f); hero (%s); camera z %s; control rot pitch %s yaw %s" % (
        ol.x, ol.y, ol.z,
        ("%.0f, %.0f, %.0f" % (pl.x, pl.y, pl.z)) if pl is not None else "none",
        ("%.0f" % (pl.z + CAMERA_CM)) if pl is not None else "none",
        round(rot.pitch, 1) if rot is not None else None, round(rot.yaw, 1) if rot is not None else None)
    if pl is not None:
        txt += "; hero to crawler %.0f cm" % math.dist((pl.x, pl.y, pl.z), (ol.x, ol.y, ol.z))
    m.say("view probe %s" % label, "INFO", txt)


def _place(p, crawler, cx, cy, z, tgt, d, how, label):
    """Move the hero to (cx, cy, z) and aim the view at the crawler's body; record it. The aim starts from the
    camera, which is CAMERA_CM above the pawn's origin, not from the origin itself (that was the run-2 mistake:
    the crawler sat below the bottom edge of the picture)."""
    p.set_actor_location(unreal.Vector(cx, cy, z), False, False)
    cam_z = z + CAMERA_CM
    horiz = math.hypot(tgt[0] - cx, tgt[1] - cy) or 1.0
    pitch = -math.degrees(math.atan2(cam_z - tgt[2], horiz))
    yaw = math.degrees(math.atan2(tgt[1] - cy, tgt[0] - cx))
    c = m.controller()
    if c is not None:
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    check("sightline %s" % label, True,
          "hero at x %.0f y %.0f z %.0f, %.0f cm from crawler (%s); aim pitch %.1f yaw %.1f"
          % (cx, cy, z, d, how, pitch, yaw))
    return True


def stage():
    return m.ret(m.call(m.store(), "talk_stage", m.HERO["id"], GROUP))


def find_crawler():
    for c in m.find_all("DDSceneCreature"):
        if str(m._monster_id(c)) == GROUP:
            return c
    return None


def new_hero(name):
    """A new character in the same world (no new game), made active. Returns its id or None."""
    s = m.store()
    ok, cid = m.call(s, "new_character", name, "f", m._look(), unreal.DDAlign.NEUTRAL, "warrior", m._stats("warrior"))
    cid = m._unpack(cid) if ok else None
    if not ok or not m._valid_id(cid):
        return None
    m.HERO["id"], m.HERO["name"] = cid, name
    m.call(s, "switch_character", cid)
    return cid


def seek_loot(s, n, name):
    """Peace, then friendly, then one loot ask for the active hero. Returns True if the group gave up its loot."""
    peace = False
    for day in range(10):
        if day:
            # One gift a day per group; a new day also lets a refused ask's score recover.
            m.call(s, "advance_day", 1, "test")
            yield 0.2
        m.call(s, "set_seed", seed_for("peace", n, day))
        m.say("gift %s day %d" % (name, day), "INFO", talk("talk_do", C.GIVE_GIFT, "con_potion"))
        if not peace:
            r = talk("talk_do", C.ASK_FOR_PEACE)
            m.say("peace %s day %d" % (name, day), "INFO", r)
            peace = bool(r["possible"] and r["success"])
        if peace and stage() >= 3:
            m.call(s, "set_seed", seed_for("loot", n, day))
            r = talk("talk_do", C.ASK_FOR_LOOT)
            m.say("loot ask %s day %d" % (name, day), "INFO", r)
            if r["rolled"]:
                # One roll per hero: success keeps this hero; a refusal moves on to the next new hero.
                return bool(r["success"])
            if str(r["why"]) != "not_in_stage":
                return False
        if stage() == 0:
            return False
    return False


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 0.5
    s = m.store()
    tried = []
    winner = None
    for n, name in enumerate(NAMES):
        if n:
            if new_hero(name) is None:
                m.say("new hero %s" % name, "FAIL", "new_character refused")
                break
        hero = m.HERO["id"]
        m.call(s, "add_gold", hero, 300)
        m.call(s, "add_item", hero, "con_potion", 12)
        m.call(s, "heal_character", hero, 200)
        got = yield from seek_loot(s, n, name)
        tried.append("%s:%s" % (name, "gave-up" if got else "refused"))
        if got:
            winner = hero
            break
    check("loot given up in talk (new heroes)", winner is not None, "heroes tried: %s" % ", ".join(tried))
    if winner is None:
        return

    # The hero who gave up loot is now the active one: gear, then down to the dungeon.
    m.call(s, "switch_character", winner)
    m.HERO["id"] = winner
    # A fair fight for a 13-HP warrior at the kill step: sword, round shield, iron helm, leather jerkin (items.json).
    for item in ("wpn_sword", "shd_round", "hlm_iron", "arm_leather"):
        m.call(s, "add_item", winner, item, 1)
        yield 0.3
        idx = m.pack_index_of(item)
        if idx is not None:
            yield from m.wear_item(idx)
    yield from m.go_down()
    yield 2.0
    crawler = find_crawler()
    check("crawler found", crawler is not None, GROUP)
    if crawler is None:
        return
    stage_before = stage()
    check("hero still at peace going down", stage_before >= 1, "stage %s, hero %s" % (stage_before, m.HERO["name"]))

    # 3. Beside it, at peace: no attack. One picture. The hero stands 120-250 cm from the crawler with a clear
    # object-type sightline to it, and the view is aimed at its body (clear_spot sets the rotation).
    sight = clear_spot(crawler, (150.0, 120.0, 200.0, 250.0), "beside crawler")
    # The aim is slightly up (positive pitch) because the body's centre is above the hero's pawn height.
    yield 1.0
    view_probe(crawler, "beside crawler")
    rot = m.controller().get_control_rotation() if m.controller() is not None else None
    check("view on crawler", rot is not None, "control rotation pitch %s yaw %s" % (
        round(rot.pitch, 1) if rot else None, round(rot.yaw, 1) if rot else None))
    hp0 = (m._hero_now() or {}).get("hp")
    yield from m.take_picture("beside_crawler_at_peace")
    yield 6.0
    hunting = m.ret(m.call(crawler, "is_hunting"))
    hp1 = (m._hero_now() or {}).get("hp")
    check("at peace: does not attack", sight and hunting is False and hp1 == hp0 and stage() >= 1,
          "sightline %s, hunting %s, hp %s->%s, stage %s" % (sight, hunting, hp0, hp1, stage()))

    # 4. Strike it: hostile again, and it hunts. A swing can miss, so swing up to four times until a blow lands.
    sight2 = clear_spot(crawler, (120.0, 150.0), "strike position")
    view_probe(crawler, "strike position")
    yield 0.4
    swings = 0
    for _ in range(4):
        m.key("LeftMouseButton", 0.3)
        swings += 1
        yield 1.5
        if stage() == 0:
            break
    yield 1.5
    hunting = m.ret(m.call(crawler, "is_hunting"))
    dead = m.ret(m.call(crawler, "is_dead"))
    check("struck: hostile again (stage 0) and it hunts", sight2 and stage() == 0 and hunting is True,
          "sightline %s, swings %d, stage %s, hunting %s, dead %s" % (sight2, swings, stage(), hunting, dead))

    # 5. Kill it: pays XP, drops nothing. Up to three fights, healing between them (the attacks are shown in the trail).
    gold0, pack0 = m._gold_pack(m._hero_now())
    off = m._log_offset()
    killed = False
    for attempt in range(3):
        m.call(s, "heal_character", winner, 200)
        yield 0.5
        if crawler is None or m.ret(m.call(crawler, "is_dead")) is True:
            killed = True
            break
        killed = yield from m.fight_until_done(crawler)
        if killed or (m._hero_now() or {}).get("hp", 1) <= 0:
            break
    gold1, pack1 = m._gold_pack(m._hero_now())
    lines = m._log_since(off, "given up in talk")
    check("kill after loot given up: no drops", killed and bool(lines) and gold1 == gold0 and str(pack1) == str(pack0),
          "killed %s, gold %s->%s, pack %s->%s, log %s" % (killed, gold0, gold1, str(pack0)[:120], str(pack1)[:120], lines[-1:] if lines else None))


m.run(main_steps, limit=900.0, level="/Game/Maps/TownLevel")
