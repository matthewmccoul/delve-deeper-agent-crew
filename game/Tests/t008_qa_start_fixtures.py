"""T008 load-place test fixtures (QA, sw-load-place). Shared by the three start-page scripts.

Makes two save copies in Saved/SaveGames/DD, so the start page lists them as ordinary saves:
  - dungeon: Ada's save (place 1, dungeon) from Saved/WinSave; only its name line is changed,
    to a unique name "swfixdungeon", so the row can be picked with beside:swfixdungeon.
  - town: Pip's save (place 0, town) from Saved/SaveGames/DD/20261227-120650-C122E4; its id and
    name lines are changed to a new id folder and the name "swfixtown".
The source files are only read. The fixture folders are removed and written again on each import.
"""
import json
import os
import shutil

import unreal

PROJECT = unreal.Paths.project_dir()
SAVE_DIR = os.path.join(PROJECT, "Saved", "SaveGames", "DD")
WIN_SRC = os.path.join(PROJECT, "Saved", "WinSave", "DD", "20261227-122410-3DA3BD", "autosave")
TOWN_SRC = os.path.join(PROJECT, "Saved", "SaveGames", "DD", "20261227-120650-C122E4", "autosave")

DUNGEON_ID = "20261227-122410-3DA3BD"
DUNGEON_NAME = "swfixdungeon"
TOWN_ID = "20261227-120650-5A1E0C"
TOWN_NAME = "swfixtown"

# Each edit: (old text, new text, expected count in the source). Reported by the scripts.
# saved_at is raised above every real save, so the start page's newest-first list shows the
# two fixture rows at its top (a row far down the list is clipped and cannot be clicked).
DUNGEON_EDITS = [
    ('"name": "T008 warrior",', '"name": "%s",' % DUNGEON_NAME, 1),
    ('"saved_at": "2026-12-27T12:24:28"', '"saved_at": "2026-12-27T23:59:59"', 1),
]
TOWN_EDITS = [
    ('"id": "20261227-120650-C122E4"', '"id": "%s"' % TOWN_ID, 1),
    ('"name": "Game 476"', '"name": "%s"' % TOWN_NAME, 1),
    ('"saved_at": "2026-12-27T12:07:36"', '"saved_at": "2026-12-27T23:59:58"', 1),
]

EDIT_LOG = []


def _read(path):
    with open(path, "rb") as f:
        raw = f.read()
    return raw, raw.decode("utf-8")


def _make(src, folder_id, edits, label):
    raw, text = _read(src)
    for old, new, want in edits:
        n = text.count(old)
        if n != want:
            raise RuntimeError("%s: expected %d of %r in source, found %d" % (label, want, old, n))
        text = text.replace(old, new)
    dst_dir = os.path.join(SAVE_DIR, folder_id)
    if os.path.isdir(dst_dir):
        shutil.rmtree(dst_dir)  # only this fixture's own fixed folder
    os.makedirs(dst_dir)
    dst = os.path.join(dst_dir, "autosave")
    with open(dst, "wb") as f:
        f.write(text.encode("utf-8"))
    data = json.loads(text)  # the copy must still be valid JSON
    EDIT_LOG.append("%s: %s -> %d bytes (source %d bytes), edits: %s" % (
        label, dst, len(text.encode("utf-8")), len(raw), "; ".join(e[1] for e in edits)))
    return data


def make_fixtures():
    """Write both fixtures. Returns (dungeon_json, town_json)."""
    dungeon = _make(WIN_SRC, DUNGEON_ID, DUNGEON_EDITS, "dungeon fixture")
    town = _make(TOWN_SRC, TOWN_ID, TOWN_EDITS, "town fixture")
    return dungeon, town


def read_save(folder_id):
    """Read a fixture's autosave JSON as the game last wrote it."""
    path = os.path.join(SAVE_DIR, folder_id, "autosave")
    with open(path, "rb") as f:
        return json.loads(f.read().decode("utf-8"))


def newest_user_save(exclude_ids):
    """Id of the newest save folder (by autosave mtime) that is not one of exclude_ids."""
    best, best_t = None, -1.0
    try:
        names = os.listdir(SAVE_DIR)
    except OSError:
        return None
    for name in names:
        if name in exclude_ids:
            continue
        p = os.path.join(SAVE_DIR, name, "autosave")
        if os.path.isfile(p):
            t = os.path.getmtime(p)
            if t > best_t:
                best, best_t = name, t
    return best


def full_since(off, needle):
    """Editor-log lines written after byte offset off that contain needle, whole (not cut)."""
    p = m_log_path()
    try:
        with open(p, "rb") as f:
            f.seek(off)
            data = f.read().decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return []
    return [ln.strip() for ln in data.splitlines() if needle in ln]


def m_log_path():
    base = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
    return os.path.join(base, "Logs", "DelveDeeperTest.log")


def click_took(off):
    """The dd.click lines that say the button was taken (not the script's own rows)."""
    return [ln for ln in full_since(off, "LogDDTestInput: dd.click:") if "took the button" in ln]


def hero_from_save(save, name_or_id):
    """The character dict with the given id, or the first with the given name."""
    for c in save.get("characters", []):
        if c.get("id") == name_or_id or c.get("name") == name_or_id:
            return c
    return None


FIXTURE_IDS = [DUNGEON_ID, TOWN_ID]

# Built on import, before the editor run starts, so the start page lists both rows.
DUNGEON_JSON, TOWN_JSON = make_fixtures()
