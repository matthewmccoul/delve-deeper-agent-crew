The way through the floor is open. The stairs down connect to the ore golem's room, the boss room and the descent, and every door on that route is a plain one. e26 and e29 have no door piece because they are open passages, as the builder intends, so nothing needs editing. On (a), the code agrees with the Producer.

---

**Version** 1 · **Task** T008-inquiry-systems-sw-fight-view-6-1 · **Author** Development Systems Analyst · **Evidence** STATIC (code and data read; no editor run, no helpers, no web search)
**Inputs read:** the inquiry brief; `dungeon_layout.json` and `floor1_map_16.json`; `DDFloorMapActor.cpp` (lines 400–530 and 670–800); `DDSceneLayout.cpp` (lines 818–838); `DDDemoCharacter.cpp` (look settings at lines 40–49, focus code 863–948, fight code 460–532); the "Build Floor" lines in the editor logs under `work/unreal_logs/`; the fight-view-6 brief (by search).

## Summary
(a) **The code agrees with the Producer.** Focus comes only from where the camera points: within 11°, kept until 13° (`DDDemoCharacter.cpp` lines 40–49). When a fight starts, the camera only tilts up or down, and only if the creature is in front (lines 487–521). Nothing turns the hero toward it. So a teleported hero who is not facing a golem that is only wandering has no focus.

(b) **On foot from the stairs, every room I traced can be reached.** The main route uses only plain doors: town entrance → entry hall → collapsed gallery → ore lift (golem) → barracks → toll hall → boss room → descent. e26 and e29 are passages from one corridor square to another. For a plain door between two corridors, the builder makes an opening and no door model, so the missing layout piece is intended. No edit is needed.

The question it raised: twice now, a missing piece in `dungeon_layout.json` looked like a fault. But that file doesn't make the dungeon's doors or walls. The builder makes them from `floor1_map_16.json`.

## What I noticed
- **The floor comes from the map, not the layout (observed).** `DDSceneLayout.cpp` line 837 skips every layout piece of kind "door"; its comment says the floor builder places dungeon doors. `DDFloorMapActor.cpp` builds a passage and wall openings for every edge in `floor1_map_16.json` (lines 416–506, 721–790). Whether a layout piece exists has no effect on whether a way is open.
- **The rule for e26 and e29 (observed).** Lines 455–458: a plain join between two corridors gets no door, only a tag. A join between a corridor and a room gets a door model at the room end, plain doors included. Each join gets two short pieces of floor that cut an opening in each end's wall (lines 721–731).
  - e26 joins c_3_0 to c_3_1, both corridors, plain door.
  - e29 joins slag_passage to c_5_3. slag_passage is `"type": "corridor"` at (6,3), so this is also two corridors and a plain door.
  - A player walks straight through both and meets no door.
- **c_5_3 and c_3_0 are ordinary corridor squares (observed).** Each is 300 by 300 with walls and a ceiling, and an opening for each of its edges (lines 687–702). They need no layout piece.
- **The layout's door list follows the rule exactly (observed).**
  - It has a piece for e24, e25 and e30, which each join a room to a corridor.
  - It has none for e23, e26, e27 and e29, which each join two corridors with a plain door.
  - The other gaps in the layout's door list are probably the same case. I did not check each one.
- **The routes on foot (observed from the edge list; edge ids by from→to).**
  - Boss and descent: town_entrance → entry_hall → collapsed_gallery → ore_lift → barracks → toll_hall → boss_room → descent. All plain doors. The layout's doors e14 at (6345,4400) and e15 at (6345,5200) sit on the last two joins. The start fits too: town_entrance is at grid (7,0), and the from_town spawn is at (5600,0), which is 7 × 800.
  - Golem in room_4_0: mess_hall → slag_passage → **e29** → c_5_3 → room_4_3 → c_3_3 → room_3_2 → c_3_1 → **e26** → c_3_0 → room_4_0. All plain doors. So e26 and e29 are both on this route. If either were a wall, this way to that golem would be cut.
  - Golems in room_4_8 and room_1_7: room_4_7 → room_4_8, and room_4_7 → c_3_7 → c_2_7 → room_1_7. All plain doors.
  - Rooms behind a door that is not plain, as intended: storeroom (locked); new_room (secret); hidden_cache (through new_room, or a stuck door from toll_hall).
- **No dropped edges in the logs (observed, with one caveat).**
  - The builder can skip an edge and leave a solid wall. It reports this as EDGE_NOT_ORTHOGONAL, EDGE_TOO_SHORT, SHELL_HALL, GAP_OUTSIDE_FACE or GAP_UNMATCHED.
  - Searching every editor log under `work/unreal_logs/shots/` found **0** of these codes. Every recent run logs the same "Build Floor: 161 places, 182 doors, 4001 pieces" line.
  - Caveat: that is only good evidence if those codes are written to the editor log. I did not check that `ReportProblem` writes them there.

## Patterns
This is a mistake of reading, not of building (inferred). `dungeon_layout.json` looks like a complete picture of the floor, so anything missing from it reads as a fault. It is really a list of objects placed on top of a floor that the map builds. The same thing happened with the connectors, which only carry optional decoration. Anyone checking "is there a clear path?" should read `floor1_map_16.json`, or the walls the builder actually made, not the layout.

## Questions I asked
I did not open the critical-thinking question list this run. Its path is in my role file, but this run was limited to answering the brief. Two questions came up anyway:
- "Where does this thing actually come from?" This found that the layout's doors are skipped.
- "What would show this is wrong?" This led to the log search for dropped-edge codes.

## What I looked into
No helpers and no web search; this run had only Read, Glob, Grep and WebSearch, and the question was about the code. One `python3` call on the map was refused before the summary, so I read the JSON with Grep instead.

## Questions for the developer
None that the records cannot answer.

## Proposals
- **PROPOSAL (no change to constraints):** no edit to e26, e29, c_5_3 or c_3_0. If a check on paths is wanted, it should read the edges in `floor1_map_16.json` and treat a plain join between two corridors as open. It should never treat a missing door piece in the layout as a wall. This is for the Producer to route to whoever writes path checks.
- **Not checked, for the next agent:** I traced the nodes that appear in edges. I did not compare the full node list with the edges, so a node with no edge at all would be cut off and I would not have seen it. One run of a small script would settle it.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: (a) the code backs your view of focus. (b) There is a clear path to the boss room and descent, and e26 and e29 are open passages by design; no edit is needed.
- Not checked: whether `ReportProblem` writes its codes to the editor log (this decides how strong the "0 dropped edges" evidence is), and whether any node in `floor1_map_16.json` has no edge. Owner: Software Engineer or the next analyst run.
