"""T008 sound importer (brief T008-sw-sound), in the way of t007_import.py.
Imports the 17 WAVs from work/T008/assets/sounds into /Game/T008/Sounds. The three *_loop files are set to loop.
Run: orchestration/unreal_test.sh t008_import_sounds.py. Re-running replaces the imported sounds (same names).
Writes t008_import_sounds_result.txt beside this script and prints each line with the tag [T008SND]."""
import glob
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = r"\\wsl.localhost\Ubuntu\home\matth\ELVTR-AI-Dev-Course\crew\a8_freeform\work\T008\assets\sounds"
DEST = "/Game/T008/Sounds"
TAG = "[T008SND]"
OUT = os.path.join(HERE, "t008_import_sounds_result.txt")
LOOPS = ("snd_dungeon_loop", "snd_town_loop", "snd_torch_crackle_loop")
lines = []


def out(text):
    lines.append(text)
    unreal.log("%s %s" % (TAG, text))


def import_wav(wav, name):
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = wav, DEST, name
    task.automated = task.replace_existing = task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return [str(p) for p in task.imported_object_paths]


def main():
    files = sorted(glob.glob(os.path.join(ASSETS, "snd_*.wav")))
    out("found %d WAV files in %s" % (len(files), ASSETS))
    ok = 0
    for wav in files:
        name = os.path.splitext(os.path.basename(wav))[0]
        try:
            paths = import_wav(wav, name)
            path = DEST + "/" + name
            if not unreal.EditorAssetLibrary.does_asset_exist(path):
                out("FAIL %s: not in the project after import (%s)" % (name, paths))
                continue
            snd = unreal.EditorAssetLibrary.load_asset(path)
            if name in LOOPS:
                try:
                    snd.set_editor_property("looping", True)
                    loop = "looping on"
                except Exception as err:  # property name differs in this build
                    loop = "LOOP NOT SET (%s)" % err
            else:
                loop = "one shot"
            unreal.EditorAssetLibrary.save_loaded_asset(snd)
            ok += 1
            out("SOUND %s | %s | %s" % (path, loop, "imported"))
        except Exception as err:
            out("FAIL %s: %s" % (name, err))
    out("done: %d of %d imported" % (ok, len(files)))
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


main()
