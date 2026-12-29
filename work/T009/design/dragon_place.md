v1 · T009 · piece: dragon · World Designer · status: built (placement data only; nothing in the game project changed) · inputs: brief T009-world-dragon.md, town_layout.json · evidence: STATIC

Placement: `dragon_place.json`, the entry to add to `town_layout.json` `pieces`. Pos [1350, 11400, 0], yaw 200, size 400×400×350.

Reasons: the arch (`mine_entrance`) spans x −900..900, y 11675..12325, and the doorway `mine_door` (x ±140, y 11850) sits on the x=0 road. The dragon's 400×400 footprint (x 1150..1550, y 11200..11600) is 250 cm east of the arch's side and in front of it, so it never covers the doorway, the arch or the `from_dungeon` arrival spot (0, 11350; 1,350 cm away). It stays clear of the nearest props (`crate_9` at 950,10700; `lamp_14` at 1000,9600) and inside the town edge (x 2400). Yaw 200 (same convention as `from_dungeon`'s 270 = facing town): it faces the road, turned a little toward heroes walking up from town, so they see its face and can step up and press E without standing in the arch. Fire goes up into open air, clear of the 450 cm arch top.

`solid: true` differs from the other figures (all `false`): walking through a 4 m dragon would look broken, and it is off the road so it blocks nothing. The Software Engineer may drop it if the figure loader ignores it. No `name` field: naming is the Narrative Designer's.
