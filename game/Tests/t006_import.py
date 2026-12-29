"""T006 importer: imports every new or changed work/T006/assets/<model>/<model>.glb into /Game/T006/<model>/.

Run INSIDE the Unreal Editor through orchestration/unreal_test.sh t006_import.py (a visible window).
Writes t006_import_result.txt next to itself and prints one [T006IMP] line per model.

Rules (plan.md, brief T006-sw-kit):
  - Static or rigged (skin = skeletal mesh with its clips). Materials and textures are kept.
  - Nanite OFF on static meshes (project setting is off too).
  - Static meshes get usable collision: complex geometry used as simple, so a walk-in building has a real shape.
  - Rigged GLBs import with their clips; the looping clip is named Idle in the GLB.
  - Changed = GLB size or modified time differs from the manifest (Tests/t006_import_manifest.json), or the asset is missing.
  - Nothing here touches the dungeon floor builder, walls or torches.
  - Vertex colour: a GLB with COLOR_0 and no textures (it would come in white) gets the shared matt
    material /Game/T006/Materials/M_T006_VertexColour (vertex colour to base colour, roughness 0.9).
    T006 fix 1: a GLB with any COLOR_0 is imported from a copy that keeps every COLOR_0 and gives each part
    without one a white COLOR_0 (fill_vertex_colour). The painted shading is kept, and textured parts keep their texture.
    Models with COLOR_0 are re-imported once under the stamp T006-vc-v3; rigged models under T006-rig-v4.
    T006 fix 2 (rig-v4, point 0 of the creatures-2 brief): rigged models with pictures have COLOR_0 taken out
    (strip_vertex_colour) so the picture shows; mysterious_figure keeps the fill. Rigged models without pictures keep the fill.

Status: written in T006 without a run. Every line of output says what happened; nothing is assumed.
"""
import json
import os
import struct
import tempfile
import unreal

ASSETS = r"\\wsl.localhost\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T006\assets"
DEST_ROOT = "/Game/T006"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "t006_import_result.txt")
MANIFEST = os.path.join(HERE, "t006_import_manifest.json")
TAG = "[T006IMP]"
LINES = []
FAILS = []


def out(text):
    LINES.append(str(text))
    unreal.log(TAG + " " + str(text))


def fail(text):
    FAILS.append(str(text))
    out("FAIL " + str(text))


def load_manifest():
    try:
        with open(MANIFEST, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_manifest(data):
    try:
        with open(MANIFEST, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1, sort_keys=True)
    except Exception as ex:
        fail("write manifest (" + str(ex) + ")")


def find_models():
    """Return [(model, glb_path)] for work/T006/assets/<model>/<model>.glb only."""
    found = []
    try:
        names = sorted(os.listdir(ASSETS))
    except Exception as ex:
        fail("list assets folder " + ASSETS + " (" + str(ex) + ")")
        return found
    for name in names:
        if name.startswith("_"):
            continue
        folder = os.path.join(ASSETS, name)
        glb = os.path.join(folder, name + ".glb")
        if os.path.isdir(folder) and os.path.isfile(glb):
            found.append((name, glb))
    return found


def classify(paths):
    counts = {}
    for p in paths:
        try:
            obj = unreal.EditorAssetLibrary.load_asset(str(p))
        except Exception:
            obj = None
        kind = type(obj).__name__ if obj is not None else "unloaded"
        counts[kind] = counts.get(kind, 0) + 1
    return counts


def import_glb(glb, dest):
    task = unreal.AssetImportTask()
    task.filename = glb
    task.destination_path = dest
    task.destination_name = ""
    task.automated = True
    task.replace_existing = True
    task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return [str(p) for p in task.imported_object_paths]


def set_nanite_off(sm):
    s = sm.get_editor_property("nanite_settings")
    s.enabled = False
    sm.set_editor_property("nanite_settings", s)


def set_collision_usable(sm):
    """Complex collision used as the simple shape, so walls and floors block and a hollow building can be walked into."""
    body = sm.get_editor_property("body_setup")
    if body is None:
        return "no body setup"
    flag = getattr(unreal.CollisionTraceFlag, "CTF_USE_COMPLEX_AS_SIMPLE", None)
    if flag is None:
        return "NOT RUN (CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE missing in this editor)"
    body.set_editor_property("collision_trace_flag", flag)
    return "complex as simple"


def bounds_cm(obj):
    try:
        box = obj.get_bounding_box()
        mn, mx = box.min, box.max
        return "(%.0f x %.0f x %.0f cm)" % (mx.x - mn.x, mx.y - mn.y, mx.z - mn.z)
    except Exception as ex:
        return "bounds n/a (" + str(ex)[:60] + ")"


MASTER_PATH = "/Game/T006/Materials/M_T006_VertexColour"


def glb_info(path):
    """Read the JSON chunk of a GLB: does any primitive carry COLOR_0, and how many images."""
    with open(path, "rb") as f:
        head = f.read(12)
        if len(head) < 12 or head[0:4] != b"glTF":
            raise ValueError("not a GLB file")
        clen, ctype = struct.unpack("<I4s", f.read(8))
        data = json.loads(f.read(clen).decode("utf-8"))
    info = {"vertex_colour": False, "images": len(data.get("images", [])), "rigged": "skins" in data}
    for mesh in data.get("meshes", []):
        for prim in mesh.get("primitives", []):
            if "COLOR_0" in prim.get("attributes", {}):
                info["vertex_colour"] = True
    return info


WHITE_VEC4 = b"\x00\x00\x80\x3f"  # float32 1.0, little endian


def fill_vertex_colour(glb):
    """T006 fix 1: a copy of the GLB that KEEPS every COLOR_0 (the painted shading) and gives each primitive
    that has none a white one: float VEC4, all 1.0, same count as its POSITION. The source GLB is not touched.
    The copy keeps the model's own file name (in its own temp folder), so the imported asset is named like the model."""
    with open(glb, "rb") as f:
        raw = f.read()
    if len(raw) < 20 or raw[0:4] != b"glTF":
        raise ValueError("not a GLB file")
    clen = struct.unpack("<I", raw[12:16])[0]
    data = json.loads(raw[20:20 + clen].decode("utf-8"))
    rest = raw[20 + clen:]
    if len(rest) < 8 or rest[4:8] != b"BIN\x00":
        raise ValueError("GLB has no BIN chunk (external buffers not handled)")
    blen = struct.unpack("<I", rest[0:4])[0]
    bin_data = bytearray(rest[8:8 + blen])
    trailing = rest[8 + blen:]
    buffers = data.get("buffers", [])
    if not buffers or "uri" in buffers[0]:
        raise ValueError("buffer 0 is not the embedded BIN chunk")
    accessors = data.setdefault("accessors", [])
    views = data.setdefault("bufferViews", [])
    added = 0
    for mesh in data.get("meshes", []):
        for prim in mesh.get("primitives", []):
            attrs = prim.setdefault("attributes", {})
            if "COLOR_0" in attrs or "POSITION" not in attrs:
                continue
            count = accessors[attrs["POSITION"]]["count"]
            while len(bin_data) % 4:
                bin_data.append(0)
            offset = len(bin_data)
            bin_data += WHITE_VEC4 * count
            views.append({"buffer": 0, "byteOffset": offset, "byteLength": 16 * count})
            accessors.append({"bufferView": len(views) - 1, "byteOffset": 0,
                              "componentType": 5126, "count": count, "type": "VEC4"})
            attrs["COLOR_0"] = len(accessors) - 1
            added += 1
    while len(bin_data) % 4:
        bin_data.append(0)
    buffers[0]["byteLength"] = len(bin_data)
    body = json.dumps(data, separators=(",", ":")).encode("utf-8")
    body += b" " * ((4 - len(body) % 4) % 4)
    new_bytes = (b"glTF" + raw[4:8] + b"\x00\x00\x00\x00"
                 + struct.pack("<I4s", len(body), b"JSON") + body
                 + struct.pack("<I4s", len(bin_data), b"BIN\x00") + bytes(bin_data) + trailing)
    new_bytes = new_bytes[:8] + struct.pack("<I", len(new_bytes)) + new_bytes[12:]
    folder = tempfile.mkdtemp(prefix="t006_vc_")
    path = os.path.join(folder, os.path.basename(glb))
    with open(path, "wb") as f:
        f.write(new_bytes)
    out("  %s: white COLOR_0 added to %d primitive(s) that had none" % (os.path.basename(os.path.dirname(glb)), added))
    return path


def strip_vertex_colour(glb):
    """T006 fix 2 (rule T006-rig-v4): a copy of the GLB with COLOR_0 taken out of every primitive, so a rigged
    model with pictures comes in with its textures and no painted layer (the black patches on the clothes).
    The BIN chunk is kept as it is; the source GLB is not touched. The copy keeps the model's file name."""
    with open(glb, "rb") as f:
        raw = f.read()
    if len(raw) < 20 or raw[0:4] != b"glTF":
        raise ValueError("not a GLB file")
    clen = struct.unpack("<I", raw[12:16])[0]
    data = json.loads(raw[20:20 + clen].decode("utf-8"))
    rest = raw[20 + clen:]
    removed = 0
    for mesh in data.get("meshes", []):
        for prim in mesh.get("primitives", []):
            attrs = prim.get("attributes", {})
            if "COLOR_0" in attrs:
                del attrs["COLOR_0"]
                removed += 1
    body = json.dumps(data, separators=(",", ":")).encode("utf-8")
    body += b" " * ((4 - len(body) % 4) % 4)
    new_bytes = (b"glTF" + raw[4:8] + b"\x00\x00\x00\x00"
                 + struct.pack("<I4s", len(body), b"JSON") + body + rest)
    new_bytes = new_bytes[:8] + struct.pack("<I", len(new_bytes)) + new_bytes[12:]
    folder = tempfile.mkdtemp(prefix="t006_strip_")
    path = os.path.join(folder, os.path.basename(glb))
    with open(path, "wb") as f:
        f.write(new_bytes)
    out("  %s: COLOR_0 taken out of %d primitive(s)" % (os.path.basename(os.path.dirname(glb)), removed))
    return path


def make_master():
    """One shared matt material: vertex colour to base colour, roughness 0.9. Made once, reused."""
    if unreal.EditorAssetLibrary.does_asset_exist(MASTER_PATH):
        return unreal.EditorAssetLibrary.load_asset(MASTER_PATH)
    try:
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_T006_VertexColour", "/Game/T006/Materials", unreal.Material, unreal.MaterialFactoryNew())
        vc = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionVertexColor, -400, 0)
        unreal.MaterialEditingLibrary.connect_material_property(vc, "", unreal.MaterialProperty.MP_BASE_COLOR)
        rough = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 200)
        rough.set_editor_property("r", 0.9)
        unreal.MaterialEditingLibrary.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
        unreal.MaterialEditingLibrary.recompile_material(mat)
        unreal.EditorAssetLibrary.save_loaded_asset(mat)
        out("material " + MASTER_PATH + " made (vertex colour to base colour, roughness 0.9)")
        return mat
    except Exception as ex:
        fail("vertex colour material (" + str(ex)[:80] + ")")
        return None


def apply_vc(model, glb, paths):
    """If the GLB has vertex colour and no textures, give its meshes the shared vertex colour material."""
    notes = []
    try:
        info = glb_info(glb)
    except Exception as ex:
        return ["GLB read NOT done (" + str(ex)[:50] + ")"]
    if not info["vertex_colour"]:
        return notes
    if info["images"] > 0:
        notes.append("vertex colour used on import (textures kept)")
        return notes
    master = make_master()
    if master is None:
        notes.append("vertex colour NOT set (material missing, see log)")
        return notes
    for p in paths:
        try:
            obj = unreal.EditorAssetLibrary.load_asset(str(p))
        except Exception:
            obj = None
        if not isinstance(obj, (unreal.StaticMesh, unreal.SkeletalMesh)):
            continue
        try:
            if isinstance(obj, unreal.StaticMesh):
                slots = obj.get_editor_property("static_materials")
                for i in range(len(slots)):
                    obj.set_material(i, master)
            else:
                slots = obj.get_editor_property("materials")
                for slot in slots:
                    slot.set_editor_property("material_interface", master)
                obj.set_editor_property("materials", slots)
            unreal.EditorAssetLibrary.save_loaded_asset(obj)
            notes.append("vertex colour material on %d slot(s)" % len(slots))
        except Exception as ex:
            notes.append("vertex colour NOT set (" + str(ex)[:60] + ")")
    return notes


def process(model, glb, manifest):
    dest = DEST_ROOT + "/" + model
    stat = os.stat(glb)
    stamp = {"size": stat.st_size, "mtime": int(stat.st_mtime)}
    try:
        info = glb_info(glb)
    except Exception as ex:
        fail("read GLB %s (%s)" % (model, str(ex)[:60]))
        return False
    # T006 rule v4 (fix 2 of the clothes): every rigged model is imported again once under this stamp.
    # A rigged model with pictures has COLOR_0 taken out of every part (strip_vertex_colour). mysterious_figure
    # keeps the filled version (his dark face), and a rigged model with no pictures keeps it too, or it would come in white.
    # Models without a skeleton keep the v3 rule: every COLOR_0 kept, parts without one given a white one (fill_vertex_colour).
    if info["rigged"]:
        stamp["rule"] = "T006-rig-v4"
    elif info["vertex_colour"]:
        stamp["rule"] = "T006-vc-v3"
    source = glb
    if info["rigged"] and info["images"] > 0 and model != "mysterious_figure":
        try:
            source = strip_vertex_colour(glb)
        except Exception as ex:
            fail("strip vertex colour for %s (%s)" % (model, str(ex)[:80]))
            return False
    elif info["vertex_colour"]:
        try:
            source = fill_vertex_colour(glb)
        except Exception as ex:
            fail("white vertex colour for %s (%s)" % (model, str(ex)[:80]))
            return False
    old = manifest.get(model)
    existing = []
    try:
        existing = unreal.EditorAssetLibrary.list_assets(dest, recursive=True, include_folder=False)
    except Exception:
        existing = []
    if old == stamp and len(existing) > 0:
        out("SKIP %s: unchanged since last import (%d assets there)" % (model, len(existing)))
        skip_notes = apply_vc(model, glb, existing)
        if skip_notes:
            out("  %s: %s" % (model, "; ".join(skip_notes)))
        return True
    why = "new" if old is None else "changed"
    if existing:
        # Assets already there and the GLB is being imported again: clear its old folder first. Re-importing a rigged model over its old skeleton
        # fails ("cannot merge bone tree"), so the old assets are removed and the import builds them fresh.
        try:
            unreal.EditorAssetLibrary.delete_directory(dest)
            out("cleared old assets in %s before re-import" % dest)
        except Exception as ex:
            fail("clear %s before re-import (%s)" % (dest, ex))
    try:
        imported = import_glb(source, dest)
    except Exception as ex:
        fail("import %s (%s)" % (model, ex))
        return False
    if not imported:
        fail("import %s returned no assets (see editor log)" % model)
        return False
    counts = classify(imported)
    notes = []
    for p in imported:
        try:
            obj = unreal.EditorAssetLibrary.load_asset(p)
        except Exception:
            obj = None
        if isinstance(obj, unreal.StaticMesh):
            try:
                set_nanite_off(obj)
                notes.append("nanite off")
            except Exception as ex:
                notes.append("nanite NOT set (" + str(ex)[:50] + ")")
            try:
                notes.append("collision " + set_collision_usable(obj))
            except Exception as ex:
                notes.append("collision NOT set (" + str(ex)[:50] + ")")
            try:
                unreal.EditorAssetLibrary.save_loaded_asset(obj)
            except Exception as ex:
                fail("save static mesh %s (%s)" % (p, ex))
            notes.append("bounds " + bounds_cm(obj))
        elif isinstance(obj, unreal.SkeletalMesh):
            notes.append("rigged " + bounds_cm(obj))
    notes.extend(apply_vc(model, glb, imported))
    kinds = ", ".join("%s x%d" % (k, v) for k, v in sorted(counts.items()))
    out("MODEL %s | %s | imported to %s | %s | %s" % (model, why, dest, kinds, "; ".join(notes)))
    manifest[model] = stamp
    return True


def main():
    out("T006 import: start (source " + ASSETS + ")")
    models = find_models()
    out("models with a GLB in the assets folder: %d" % len(models))
    if not models:
        fail("no models found; nothing imported")
    manifest = load_manifest()
    done = 0
    for model, glb in models:
        try:
            if process(model, glb, manifest):
                done += 1
        except Exception as ex:
            fail("unexpected on %s (%s)" % (model, ex))
    save_manifest(manifest)
    out("models handled: %d of %d" % (done, len(models)))
    result = "RESULT: PASS (no failures)" if not FAILS else "RESULT: FAIL (%d failures)" % len(FAILS)
    out(result)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(LINES) + "\n")


main()
