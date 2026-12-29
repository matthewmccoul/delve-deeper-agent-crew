"""t008_hand_colour (development-software-engineer, 2026-12-25, second version).
Question: which single change on the hand's own materials removes the cold white on the hand in town?
Same view as t008_town_sky.py sky_square. Each state gets SAMPLES pictures, because the hand sways
between pictures (the first run showed a 23-unit change with no change at all), and the median and spread
of the same pixel box are written. Every change is restored before the next one.
Rows go to Saved/Screenshots/T008/t008_hand_colour_results.txt.
Lighting outside the hand is not changed here: the sun, the sky and the exposure stay as they are."""
import os, sys, zlib, struct
sys.path.insert(0, "C:/src/a8_freeform_unreal/DelveDeeperTest/Tests")
import unreal
import dd_moves as m

BOX = (840, 530, 860, 550)     # x0, y0, x1, y1 on the 1280x720 picture: back of the right fist
DIM = 0.45                     # HandBrightness in DDViewArms.cpp
PARTS = ("DDRightHand", "DDLeftHand")
SAMPLES = 3
SPEC_NAME = "Specular"
ORIG = {}                      # (part name, slot index) -> BaseColorFactor before any change
ORIG_SPEC = {}                 # (part name, slot index) -> Specular before any change (None if absent)


def read_png(path):
    with open(path, "rb") as f:
        data = f.read()
    pos, idat, w, h, bpp = 8, b"", 0, 0, 0
    while pos + 8 <= len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if kind == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", body[:10])
            bpp = {6: 4, 2: 3}[ctype]
            if depth != 8:
                raise ValueError("bit depth %d" % depth)
        elif kind == b"IDAT":
            idat += body
    raw = zlib.decompress(idat)
    stride = w * bpp
    prev = bytearray(stride)
    rows = []
    for y in range(h):
        ft = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if ft == 1:
                line[i] = (line[i] + a) & 255
            elif ft == 2:
                line[i] = (line[i] + b) & 255
            elif ft == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            elif ft == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        rows.append(line)
        prev = line
    return rows, bpp


def patch_mean(path):
    rows, bpp = read_png(path)
    x0, y0, x1, y1 = BOX
    s = [0, 0, 0]
    n = 0
    for y in range(y0, y1):
        row = rows[y]
        for x in range(x0, x1):
            k = x * bpp
            s[0] += row[k]
            s[1] += row[k + 1]
            s[2] += row[k + 2]
            n += 1
    return tuple(int(round(v / float(n))) for v in s)


def hand_slots():
    """Every material slot of the two hand parts in this world: (part name, slot index, part, material, slot name)."""
    out = []
    w = m.world()
    for comp in unreal.ObjectIterator(unreal.StaticMeshComponent):
        try:
            if comp.get_world() != w or comp.get_name() not in PARTS:
                continue
        except Exception:
            continue
        name = comp.get_name()
        mesh = comp.get_editor_property("static_mesh")
        for i in range(comp.get_num_materials()):
            mat = comp.get_material(i)
            slot = "?"
            try:
                slot = str(mesh.get_editor_property("static_materials")[i].material_slot_name)
            except Exception:
                pass
            out.append((name, i, comp, mat, slot))
    return out


def colour_of(mat):
    c = mat.get_vector_parameter_value("BaseColorFactor")
    return (c.r, c.g, c.b, c.a)


def parent_colour(mat):
    """The imported material's own BaseColorFactor, before any tint or dim."""
    try:
        par = mat.get_editor_property("parent")
        c = par.get_vector_parameter_value("BaseColorFactor")
        return (c.r, c.g, c.b, c.a)
    except Exception:
        return None


def scalar_of(mat):
    try:
        return float(mat.get_scalar_parameter_value(SPEC_NAME))
    except Exception:
        return None


def put(mat, col):
    mat.set_vector_parameter_value("BaseColorFactor", unreal.LinearColor(col[0], col[1], col[2], col[3]))


def sample(label, note):
    """SAMPLES pictures of one state, each measured on the same box; median and spread are written."""
    vals = []
    for k in range(SAMPLES):
        name = "%s_s%d" % (label, k + 1)
        ok = yield from m.take_picture(name)
        path = os.path.join(m._shot_folder(), name + ".png")
        if ok and os.path.exists(path):
            try:
                v = patch_mean(path)
                vals.append(v)
                m.say("HAND-" + name, "INFO", "box %s mean R G B = %d %d %d %s" % (str(BOX), v[0], v[1], v[2], note))
            except Exception as e:  # noqa: BLE001
                m.say("HAND-" + name, "FAIL", "could not read the picture: %s" % e)
        else:
            m.say("HAND-" + name, "FAIL", "picture not saved")
        yield 0.6
    if vals:
        med = tuple(sorted(v[i] for v in vals)[len(vals) // 2] for i in range(3))
        spread = tuple(max(v[i] for v in vals) - min(v[i] for v in vals) for i in range(3))
        m.say("HAND-" + label + "-median", "INFO", "median of %d = %d %d %d; spread R G B = %d %d %d %s" % (
            len(vals), med[0], med[1], med[2], spread[0], spread[1], spread[2], note))
    return vals


def change_dim_off(slots):
    """Change 1: take the 0.45 dim off every slot (as if HandBrightness were 1.0)."""
    for name, i, comp, mat, slot in slots:
        c = colour_of(mat)
        put(mat, (c[0] / DIM, c[1] / DIM, c[2] / DIM, c[3]))
    return "dim removed on %d slots" % len(slots)


def change_skin_sleeve_untinted(slots):
    """Change 2: skin and sleeve get no colour tint and no dim (their imported colour only)."""
    done = 0
    for name, i, comp, mat, slot in slots:
        if slot in ("skin", "sleeve"):
            base = parent_colour(mat)
            if base is not None:
                put(mat, base)
                done += 1
    return "skin/sleeve untinted on %d slots" % done


def change_specular_off(slots):
    """Change 3: Specular set to 0 on every hand slot's material instance (the brief's hypothesis)."""
    done = 0
    had = []
    for name, i, comp, mat, slot in slots:
        if ORIG_SPEC.get((name, i)) is not None:
            mat.set_scalar_parameter_value(SPEC_NAME, 0.0)
            done += 1
            had.append("%s[%d]=%.3f" % (name, i, ORIG_SPEC[(name, i)]))
    if done == 0:
        return "no Specular parameter found on any hand slot (nothing changed)"
    return "Specular set to 0 on %d slots (before: %s)" % (done, "; ".join(had[:4]))


def restore(slots):
    for name, i, comp, mat, slot in slots:
        if (name, i) in ORIG:
            put(mat, ORIG[(name, i)])
        if ORIG_SPEC.get((name, i)) is not None:
            mat.set_scalar_parameter_value(SPEC_NAME, ORIG_SPEC[(name, i)])


def probe(label, change):
    slots = hand_slots()
    if not slots:
        m.say(label, "FAIL", "no hand parts found in this world")
        return
    try:
        note = change(slots)
    except Exception as e:  # noqa: BLE001
        m.say(label, "FAIL", "change failed: %s" % e)
        restore(slots)
        return
    yield 1.0
    yield from sample(label, note)
    restore(slots)
    yield 1.0


def main_steps():
    yield from m.start_hero("warrior", "Ada")
    yield 2.0
    slots = hand_slots()
    for name, i, comp, mat, slot in slots:
        ORIG[(name, i)] = colour_of(mat)
        ORIG_SPEC[(name, i)] = scalar_of(mat)
    m.say("hand_slots", "INFO", "; ".join("%s[%d] slot=%s base=%s parent=%s spec=%s" % (
        n, i, s, tuple(round(v, 3) for v in colour_of(mat)), parent_colour(mat), scalar_of(mat))
        for n, i, c, mat, s in slots))
    p = unreal.GameplayStatics.get_player_pawn(m.world(), 0)
    c = unreal.GameplayStatics.get_player_controller(m.world(), 0)
    z = p.get_actor_location().z
    p.set_actor_location(unreal.Vector(0, 0, z + 60), False, False)
    c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=8.0, yaw=90.0))
    yield 2.5
    yield from sample("hand_probe_base", "(no change; sky_square view)")
    yield from probe("hand_probe_dim_off", change_dim_off)
    yield from probe("hand_probe_skin_sleeve_untinted", change_skin_sleeve_untinted)
    yield from probe("hand_probe_specular_off", change_specular_off)
    yield from sample("hand_probe_restored", "(after restore; must match base)")


m.run(main_steps, level="/Game/Maps/TownLevel")
