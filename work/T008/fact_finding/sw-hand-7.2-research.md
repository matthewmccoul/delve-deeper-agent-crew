# Report: town building collision and ore_shed pivot (sw-hand-7.2)

## Answer
Not settled. Our files do not say whether town building meshes have simple collision, and they do not state the ore_shed pivot. The layout and log give the shed's placement and bounds. The sw-hand-7 wall control failed, so the shade reading cannot be trusted yet.

## Findings (with sources)
- ore_shed layout entry: pos [1000, 8000, 0], yaw 90, size [900, 700, 500], solid true. Source: Plugins/DelveDeeperContent/Content/Data/town_layout.json:22. (Verified.)
- ore_shed mesh bounds in building axes, cm: X -400 to 400, Y -340 to 340, Z 0 to 440. Source: Saved/Logs/DelveDeeperTest.log:2019, stamped 2026.12.27 03:40:49 UTC (Dec 26, 10:40 PM Eastern). (Verified.) The mesh is 800 x 680 x 440, not the layout's 900 x 700 x 500.
- Pivot: not stated by any file. The bounds (Z from 0, X and Y symmetric) suggest a base-centre origin. This is my inference.
- ore_shed.uasset (Content/T006/ore_shed/ore_shed/StaticMeshes/ore_shed.uasset) contains the strings "CollisionTraceFlag", "UseComplexAsSimple" and "BodySetup". The file is binary, so I could not read the values. The enum name "CTF_UseComplexAsSimple" would also match, so these strings do not prove the setting is on.
- Shed wall control, sw-hand-7 editor run: clear with complex collision off and on, where it must be blocked. FAIL. Source: work/T008/software_report_sw-hand-7.md:36. Roof control from inside: blocked, PASS. Same file, line 37.
- Layout size (900 x 700 x 500) versus mesh size: if the script uses the layout size, that could explain part of a wall miss. Not checked which size the script uses.
- Epic docs (labelled UE 5.9, not 5.8): Trace Complex hits complex collision only where the mesh has it enabled. "Use Complex Collision As Simple" makes simple queries hit the trimesh. Source: dev.epicgames.com "Simple versus Complex Collision" and "Traces in Unreal Engine - Overview". The docs do not cover the Visibility channel's default response.
- Community forum threads (not official, not verified for UE 5.8): a visibility flag does not stop traces (forum 2033790). A traces-miss regression reported on UE 5.6.1 and 5.7 Preview for meshes using Complex as Simple (forum 2664614). Relevant only if town meshes use that setting.

## Where the notes disagreed
- n2 says one forum thread reports complex collision traced without Trace Complex checked. The Epic overview says it is not. I did not resolve this. Rely on the Epic text plus an editor test in 5.8.
- n3 and n4 agree that the building generator was not found in Source/. n3's claim that Tests/ and Source/ have no bld_ collision settings is not verified by me.

## Thrown out (no source carries it)
- n2's "pawns often ignore Visibility by default" rests on forum answers only. Not used as fact.
- n2's note that Complex-as-Simple uses only the LOD 0 mesh (third-party guide, unverified). Dropped.
- n2's search-snippet claim about BlockAll meshes passing traces. Not opened. Dropped.

## Not found
- Whether bld_* building meshes have simple collision. Not found in Source/ or Plugins/. I did not open the bld_* assets.
- The town building generator in Source/ or Content/. The log line "T006 building ..." (DelveDeeperTest.log:2006-2019) comes from code not located. The software report names Tests/dd_moves.py as the generator convention; I did not read it.
- ore_shed pivot and collision values in the uasset (binary, not readable here).
- Epic's default Visibility response for static meshes, and any UE 5.8-specific docs.
- Log line 7586 (the 03:42 UTC run) and the layout entries for other buildings (lines 9-21) were not checked by me.

## Unsure (my conclusions)
- The wall FAIL is more likely a missing trace collision on the shed or a placement mismatch than a bad test. Both are open.
- The pivot is probably at the base centre. Unconfirmed.

## Missing notes
None. n1 to n4 are all present. The folder also holds q1-q4 and review files, which are not in my list. I did not read them.

## Next steps for the crew
- In the 5.8 editor, open ore_shed and check Collision Complexity, Trace Complex, and the Visibility response.
- Print the hit tuple and the shed's actor bounds in one run, to separate a collision miss from a placement miss.
