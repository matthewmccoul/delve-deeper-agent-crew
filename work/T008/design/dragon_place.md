v1 | T008-world-dragon | World Designer | built (placement data only; game project unchanged) | inputs: work/T008/briefs/T008-world-dragon.md, town_layout.json, DDSceneLayout.cpp (figure spawn) | evidence: STATIC + SIMULATED

# Dragon placement (piece: dragon)

Entry: `work/T008/design/dragon_place.json`. Append it to `pieces` in town_layout.json.

**Why there:** pos (1500, 11550, 0) puts the dragon's 400x400 footprint at x 1300..1700, y 11350..11750. That is east of the arch (`mine_entrance`, x -900..900, y 11675..12325) with a 400 cm gap, so it is beside the entrance but not in front of the arch or `mine_door` (0, 11850). It is 1500 cm sideways from `from_dungeon` (0, 11350), so a hero coming up never lands in it. It is 700 cm inside the east wall of the corridor (`town_edge` x 2400) and well clear of crate_9 (950, 10700) and lamp_14 (1000, 9600). A hero walking up to the mine sees it on the right. yaw 190 turns it towards the doorway lane and the arriving hero, using the layout's yaw convention, where from_dungeon's 270 faces town (-Y). Sky above, so the fire it breathes upward hits nothing. solid true means heroes walk round it rather than through it; `kind` figure spawns it as a skeletal figure (DDSceneLayout.cpp ~l.890).

**Check for the builder (SIMULATED, not run):** if the glb's front is not on Unreal's +X after import, change yaw by that offset. If the arch mesh is wider than its 1800 size field, move x out, up to 1900 at most (the wall is at 2400). Collision needs the dragon's physics asset; with none, the dragon can be walked through, which is harmless. Unreal: NOT RUN.
