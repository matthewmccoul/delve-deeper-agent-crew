# Report: reading a line-trace hit's component tags from Python (UE 5.8)

**Answer.** The 5.8 Python docs give a route: take `hit.hit_component` (typed PrimitiveComponent), then call `component_has_tag(name)` or read `component_tags` on that component. This is from the docs only. Nothing in our files, and no test I could find, runs it against a real hit. Our probe reads hits a different way (via `to_tuple()`), which the 5.8 docs don't mention. Treat the route as likely, not proven, until the probe runs in the editor.

**Findings (sourced)**
- HitResult lists `hit_actor: Actor`, `hit_component: PrimitiveComponent` and `hit_bone_name` among its fields. Official 5.8 docs: https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/HitResult (fetched this run). The page does not mention tags or `to_tuple`, and does not say whether fields can be read as attributes.
- ActorComponent: `component_tags` is `Array[Name]`, read-write, "Can also be accessed from scripting." `component_has_tag(tag: Name) -> bool`: "See if this component contains the supplied tag." https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/ActorComponent (fetched this run).
- Our probe, `Tests/storeroom_puzzle_test.py` lines 167-182 (`_hit_parts`): reads the hit through `h.to_tuple()`, falling back to `unreal.GameplayStatics.break_hit_result(h)`. It takes the first SceneComponent in the tuple as `comp`. The sight trace (lines 185-205) uses `trace_complex=True`.
- The same `to_tuple` reading is in `Tests/t006_qa_dungeon_test.py` lines 158-166 and in the other t006 scan tests.
- Python reads of `component_tags` in our files: `Tests/t006_door_place_test.py` lines 224-226 (`c.component_tags`). These are on components that script collects, not clearly on a hit.
- Tags are set and checked in C++: `DDSceneLayout.cpp` line 794 (`ComponentTags.Add`), `DDDemoDirector.cpp` line 650 (`ComponentHasTag`).
- Epic forum thread, https://forums.unrealengine.com/t/is-there-any-way-to-access-unreal-hitresult-properties-in-python/1664661 (fetched this run): asked Feb 4, 2024. Error: "HitResult: Property 'Location' ... is protected and cannot be read." A May 2, 2024 reply says `to_tuple()` then indexing works. No engine version stated. No mention of component tags.
- Carving job log, `agent_design/tests/logs/T008-sw-carving__20261226T115308Z.json`, "result" field: the game's sight ray stops on `foreman_office_carving_3`, the solid slab in front of the hidden target. Proposed fix: tag the slab's component and let the gate accept a hit on that one tagged piece. Blocked until the Producer and Software Engineer agree. The job says the probe now finds the door by name (`DDFloorDoor_<n>`) and agrees with the game at both carving spots. I did not check that run log.

**Where the notes disagreed**
- n3 said the `component_tags` type shows as None. The fetched page shows `Array[Name]`. n1 is right.
- n4 said no Python reads of component tags exist in our files. `t006_door_place_test.py` line 226 reads `c.component_tags`. Those reads are on components, not hits, so n4 is right about hits but too broad as stated.
- n2 and n3 both describe the forum thread; n1 did not open it. I confirmed the Feb/May 2024 details. The thread says nothing about component tags.
- n2 cites 2019–2022 Epic forum threads (Blueprint, UE 4.26/4.27) and a 2015 "By Design" thread. I did not open them and do not rely on them.
- n3's Blueprint thread (a component-tag check returning false after a trace hit) is also unopened. Not relied on.

**Missing notes:** none. n1 to n4 are all present.

**Not found**
- Any 5.8 Python example or test that reads a hit component's tags.
- Any 5.8 doc page stating that `to_tuple` exists. The HitResult page does not mention it.
- Engine release notes showing changes to these names (not checked).
- Whether the carving slab is the component the C++ tags (context of `DDSceneLayout.cpp` line 794 not read).

**Unsure (my inference, not stated by any source)**
- `hit.hit_component.component_has_tag(name)` is the likely route in 5.8, since both names appear in the docs. It is untested.
- The probe's `comp` is a SceneComponent from the tuple. A hit component is a PrimitiveComponent, which is a SceneComponent, so `component_has_tag` should exist on it. Untested.
- `hit_component` may be None for some traces. The docs do not say so. Guard it before reading tags.
- For the probe side of the fix: at both carving spots, check `component_has_tag` on the first hit component. If the slab is hit and tagged, the fix's premise holds. If the first hit is something else, the premise fails.
