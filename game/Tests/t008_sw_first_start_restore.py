"""t008_sw_first_start_restore.py: puts back every saved game that run 1 moved aside. Restore only; no game code.
Rows: Saved/Screenshots/T008/t008_sw_first_start_restore_results.txt
"""
import os
import sys

import unreal
sys.path.insert(0, os.path.join(unreal.Paths.project_dir(), "Tests"))
import dd_moves as m
import dd_t008_saves as saves


def main_steps():
    yield 2.0
    ok, note = saves.restore()
    m.say("restore saved games", "PASS" if ok else "FAIL", note)


m.run(main_steps, limit=120.0, level="/Game/Maps/TownLevel", results="t008_sw_first_start_restore_results.txt")
