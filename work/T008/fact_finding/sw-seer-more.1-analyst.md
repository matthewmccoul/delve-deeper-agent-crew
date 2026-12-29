# Inquiry reply: seer walk origin (D1) and hint-pool weighting (W1)

**Version:** 1
**Task ID:** T008
**Author role:** development-development-systems-analyst (inquiry helper, `T008-inquiry-systems-sw-seer-more-1`)
**Piece:** seer
**Inputs read:** `work/T008/briefs/T008-inquiry-systems-sw-seer-more-1.md`; `work/T008/briefs/T008-sw-seer-more.md`; `agent_design/tests/logs/T008-sw-seer-more__20261225T175003Z.json`; `work/T008/design/seer_hints_more.json`; `DDSeer.cpp` (Entrance, WalkSteps, Pool, Read, and the seer_read deed path); `DDGameStore_Play.cpp` (AddSeerHint, MarkSeerRead); `dungeon_layout.json` (from_town, node positions, mon_ count); `floor1_map_16.json` (grid positions, edges); `hidden.json` (id count only)
**Evidence label:** STATIC (code and data inspection). No editor run was consulted for this reply, and no game behaviour was observed.

## Summary

The walk origin is probably the right choice, but only under the code's own convention. `from_town` at world (5600, 0, 0), facing yaw 90 toward `entry_hall` at (5600, 1400), gives the seer's "east" for the entry hall a consistent basis. Nothing I read shows that the minimap uses the same axes, so whether the compass words match what the player sees on screen is not verified. For the pool, the monsters do dominate, and the code gives every entry equal weight, so standing and body lines are rare by construction. A per-kind weight or cap would fix that, but choosing the weights is a rule decision for the Systems Designer. The question I would most want answered is whether the minimap is drawn in the same orientation as the seer's compass words.

## What I noticed

**D1, the walk origin.** `Entrance()` uses `town_entrance` if it appears among the layout positions, and otherwise falls back to `from_town`. `town_entrance` is a floor-graph node with no layout object, so the fallback is always taken. That means direction words come from `from_town` (5600, 0, 0), and distance words come from a BFS over the floor graph that starts at the `town_entrance` node (`WalkSteps()`). These are two different representations of what is probably one place. (STATIC: `DDSeer.cpp`, `dungeon_layout.json`, `floor1_map_16.json`.)

The layout positions I could confirm (world cm, STATIC from `dungeon_layout.json`):
- `from_town`: (5600, 0, 0), yaw 90
- `entry_hall`: (5600, 1400)
- `sewer_grate`: about (4550, 250)
- `mess_hall`: about (4650–4950, 1750)
- `storeroom`: about (4200, 3200)

Grid positions (STATIC, `floor1_map_16.json`, x right, y down): `town_entrance` (7,0), `sewer_grate` (6,0), `entry_hall` (7,1), `mess_hall` (6,2), `storeroom` (5,4), `ore_lift` (8,3), `boss_room` (8,6), `descent` (8,7).

Using the code's convention, the entry hall lies 1400 cm along +Y from the origin, so "east" for the entry hall is consistent. The storeroom is at dX −1400, dY +3200 in world, which is south-east under the convention. On the grid it lies down and to the left of the entrance. I could not find a single affine transform that maps grid to world cleanly, so the grid and the world may not share one orientation. That is an inference from the numbers, not a finding.

**W1, the pool.** `Pool()` adds monster entries only if `hints.monster` has lines, and it adds standing entries (one random god plus the bandits, up to two). `Read()` picks uniformly with `RandRange` over the options. (STATIC: `DDSeer.cpp`.) A grep for `"model": "mon_` in `dungeon_layout.json` returns 21 monster figures (STATIC; I did not check whether all are alive). A grep for `"id"` in `hidden.json` returns 20 matches, but the `id` key may appear in other fields too, so I cannot yet say how many hidden spots exist. The total pool is therefore roughly 21 monsters, plus about 2 standing entries, plus a few bodies, ore_lift, hidden spots, boss and chests. On a good reading, a standing hint has about a 2-in-25 chance, and a body line about 1-in-25, before any filtering.

**Failure and cost rules (already in code, awaiting user approval).** One reading per hero per day is enforced through the `seer_read` deed with `LastDay` (`MarkSeerRead`, DDSeer.cpp line 655). A failed vision costs `Price / 2` and still uses the day (line 659). `AddSeerHint` keeps the last three hints (DDGameStore_Play.cpp lines 486–491). These match the engineer's P1 and P2 proposals. I did not evaluate them as game rules.

## Patterns

The pattern is that the pool is a flat list, so the share of each kind follows the number of entries of that kind, not what the designer wants the player to hear. Monsters take up most of the list because the layout has many monster figures. The engineer's worry about W1 is therefore a real structural effect, and not a sign that the pool is broken.

The direction-origin question is a pattern of two coordinate systems sharing one place (the town entrance) without a single declared source. That is a handoff risk: each new location added to the floor needs both a grid position and a world position, and nothing in the record ties them together. (INFERENCE from the code and grid numbers.)

## Questions I asked

- *Who decides what the player is told?* The Systems Designer owns the hint mix. The engineer has no basis for picking weights alone.
- *What is the simplest honest version?* A per-kind weight table, or a cap per kind per reading, would do. Either is a design decision with its own consequences, such as a body line being rarer than a boss hint.
- *What would be lost if the origin were wrong?* Every direction word on every reading would point the wrong way with no sign of error, and the blur would only hide small errors. This is the most expensive kind of error for a player to notice, so it is worth one check against the screen.
- *Is this redundant with something already decided?* I found nothing in the GDD on hint weighting. The GDD says only that the seer tells "approximate information, such as where monsters, items, or bodies currently are" (GDD, Watchers and Town Characters). It names no mix.

## What I looked into

- **Web search:** not run. The questions concern this project's own code and data, and no outside source would settle the minimap orientation.
- **Helpers:** not run in this reply.
- **Minimap orientation:** NOT VERIFIED. My grep for compass and minimap north found nothing useful. I did not find the code that draws the minimap, so I cannot say whether it is north-up, or whether the player sees the storeroom as south-east.
- **Mon count alive versus dead:** NOT RUN. The 21 figure is the total in the file, not the number alive at a given time.

## Questions for the developer

1. When the seer says "east" or "south", should the words match the minimap as the player sees it, or the world axes of the layout? The answer decides whether D1 is a bug.
2. Should body and standing lines be part of every good reading, or should the seer sometimes offer only what the player can act on? The GDD does not say.

## Proposals

**PROPOSAL (direction origin, process):** Before the next seer brief, one run should stand the player at the town entrance, take a screenshot of the minimap, and check that the seer's "east" for the entry hall and "south-east" for the storeroom match what is drawn. This is a check of consistency, and it changes no rule. Evidence it would produce: EXECUTED, with a screenshot path. Alternative: state the origin in the layout file so that the grid and world positions share one declared source.

**PROPOSAL (pool weighting, design choice for the Systems Designer):** Weight the pool by kind, or cap each kind per reading, so that standing and body lines appear at a set share. This is a change to the seer's hint mix. It does not change the agreed constraints, but the Systems Designer should set the shares. Alternatives: a cap of one monster line per reading; or leave the flat pool and accept the rarity, which is a legitimate choice if the designer wants monsters to dominate.

**Flag:** Neither proposal changes constraints or authority. The weights are a rule choice for the Systems Designer.

FACT-FINDERS: research - Is there a way to confirm, from the project's own files or the Unreal minimap code, whether the minimap is north-up and how its axes map to the world's X and Y? The seer's compass words depend on it, and I could not find the minimap code.

STATUS: done
OUTPUTS: none
ISSUES:
- Minimap orientation vs. seer compass words: not verified. Owner: Software Engineer (confirm with one screenshot, EXECUTED) or the research team.
- Pool weighting (W1): rule choice. Owner: Systems Designer, with the developer's approval if it changes the hint mix.
- P1 and P2 (one reading per day; failed vision costs half): already in code, awaiting user approval. Owner: developer.
- `hidden.json` id count (20) not confirmed as hidden spots. Owner: Software Engineer, if the count matters for the pool.
- Editor runs for rows 9, 11, 47, 48, 49 remain NOT RUN (per the engineer's report). Owner: QA Tester.
