"""dd_t008_saves.py: moves the saved games aside for a T008 first-start test and puts every one back (brief T008-sw-first-start).

The saved games are the folders in Saved/SaveGames/DD. Nothing is deleted. Moves are made one entry at a time,
because Windows will not rename a folder onto one that already exists. set_aside() moves every entry of DD into
ASIDE and writes the manifest of names. restore() moves every entry of ASIDE back into DD and checks the names
against that manifest. Any entry that is in DD but not in the manifest is left where it is and reported.
"""
import json
import os

import unreal

PROJECT = unreal.Paths.project_dir()
SAVES = os.path.join(PROJECT, "Saved", "SaveGames")
DD = os.path.join(SAVES, "DD")
ASIDE = os.path.join(SAVES, "DD_T008_sw_first_start_aside")
ROWS_DIR = os.path.join(PROJECT, "Saved", "Screenshots", "T008")
MANIFEST = os.path.join(ROWS_DIR, "t008_sw_first_start_manifest.json")


def _names(folder):
    return sorted(os.listdir(folder)) if os.path.isdir(folder) else []


def set_aside():
    """Move every saved game out of DD into ASIDE. Returns (ok, note)."""
    os.makedirs(DD, exist_ok=True)
    os.makedirs(ASIDE, exist_ok=True)
    if _names(ASIDE):
        return False, "ABORT: the aside folder already holds saves; restore them first. Nothing moved."
    names = _names(DD)
    for n in names:
        os.rename(os.path.join(DD, n), os.path.join(ASIDE, n))
    os.makedirs(ROWS_DIR, exist_ok=True)
    with open(MANIFEST, "w") as f:
        json.dump({"aside": ASIDE, "names": names}, f, indent=1)
    return True, "moved %d saved-game entries aside; manifest written" % len(names)


def restore():
    """Move every saved game in ASIDE back into DD and check the names. Returns (ok, note)."""
    with open(MANIFEST) as f:
        want = json.load(f)["names"]
    aside_names = _names(ASIDE)
    os.makedirs(DD, exist_ok=True)
    clash = [n for n in aside_names if os.path.exists(os.path.join(DD, n))]
    if clash:
        return False, "ABORT: %d names are already in DD, e.g. %s. Nothing moved." % (len(clash), clash[:3])
    for n in aside_names:
        os.rename(os.path.join(ASIDE, n), os.path.join(DD, n))
    have = _names(DD)
    missing = [n for n in want if n not in have]
    extra = [n for n in have if n not in want]
    ok = not missing
    return ok, ("moved %d entries back into DD; manifest has %d; missing from DD: %d %s; "
                "in DD but not from the test (left in place): %s"
                % (len(aside_names), len(want), len(missing), missing[:5], extra))
