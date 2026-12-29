# Report: which seer data names the hobb rumour blanks, and how they are filled

## Answer

No seer data fills `{what}`. The seer fills only `{direction}` and `{distance}`, and `{what}` is not in the seer's list of game-filled blanks. The useful-rumour fill that would need `{what}` does not exist yet: its function is a stub that always returns false. So there is no existing `{what}` fill to reuse. The seer's hint code could supply the subject, but nothing in the repo does this today.

## Findings (checked against the source by me)

- The seer's rules name only `{price}`, `{direction}` and `{distance}` as blanks the game fills from current state. Source: `Plugins/DelveDeeperContent/Content/Data/seer_lines.json`, line 10.
- The seer's hint lines are keyed by kind (ore_lift, chest, hidden, boss, stairs_up, body, monster). The subject is written into each line's text. Only `{direction}` and `{distance}` remain as blanks. Source: same file, lines 30-65.
- `DDSeer::Fill` replaces only `{direction}` and `{distance}`. Source: `Source/DelveDeeperTest/DDSeer.cpp`, lines 344-347.
- The distance words come from a function near `DDSeer.cpp` lines 326-342: `very_near`, `not_far`, `good_walk`, `far`. The note said `DDSeer.cpp:326-341`. I checked 335-342 only.
- Hobb's data says the game fills `{what}`, `{direction}`, `{distance}` from current state, and that useful rumours use the same words as the seer's lines. Source: `Plugins/DelveDeeperContent/Content/Data/hobb_lines.json`, lines 13 and 15.
- Useful Hobb lines using the three blanks: `hobb_lines.json` lines 116, 152-153, 188-190. Confirmed by search.
- `FillUsefulRumour` is a stub that returns false, with a comment saying the blanks can only be filled by the seer's reading. Source: `Source/DelveDeeperTest/DDWatchers.cpp`, lines 1084-1091. Confirmed.
- `watcher_lines.json` line 42 defines `{what}` as "what is known about a place or thing (filled from current game state)". Source: `Plugins/DelveDeeperContent/Content/Data/watcher_lines.json`, line 42. Lines 43-44, which define the other two blanks, were not opened.
- A search of the whole project for `{what}` found hits only in data files and one comment in `DDWatchers.cpp:1084`. No code fills it.

## Where the notes disagreed

- Note n4 said `{what}` "appears in no .cpp or .h file". That is wrong in one place: `DDWatchers.cpp:1084` has a comment containing it. The comment does not fill anything, so the conclusion that no code fills `{what}` still holds.
- Notes n1, n2 and n3 were web-only. They did not look at the repo. Their Unreal findings (`FText::Format` named arguments, the localisation collapse of identical source text, data-table key issues) are general background. None of it is checked against this project, and none decides the question. n3 says the cached docs are headed "5.9", not 5.8. I did not check that.
- Note n2's claim that identical text collapses in UE 5.8 is unverified: it cites 5.2 docs quoted in a forum.

## Not found

- Any file or code that fills `{what}` from game state. I searched the project for `{what}` and found none.
- The full `hints` key list and the `directions` and `distance_words` tables in `seer_lines.json`. I read only lines 1-65.
- Whether the seer's `{price}` is filled in code. I did not look.
- Whether `hobb_lines.json` and `watcher_lines.json` agree on their rules. I did not compare them beyond the lines above.
- All four notes were present. None was missing.

## Unsure (my inference, not stated in any source)

- `{what}` could reuse the seer's `Thing.Kind` name or a per-kind label, so the useful fill would share `MakeHint`. Nothing in the repo says this.
- The distance words in `DDSeer` (very_near, not_far, good_walk, far) may not match the phrases in `watcher_lines.json` ("a short walk, half a day, far"). Check before reuse.
- The seer blurs its answers, so its directions can be off by a step. Nothing says whether Hobb's useful rumours should blur the same way.
- The scope decision on `DDSeer` and `seer_lines.json` depends on whether `{what}` is a new fill or a rename of an existing one. The repo does not settle that.
