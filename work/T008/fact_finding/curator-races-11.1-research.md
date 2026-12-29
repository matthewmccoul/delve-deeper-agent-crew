# Report: where the Elf's hip flaps and hand hole come from (curator-races-11)

## Answer
The flaps and hand hole most likely come from the shared step `remove_covered_body` in build_races.py, through its lower-body rule. Hand points whose strongest joint is not in HIDDEN_KEEP_JOINTS are deleted when they sit below the trouser line. The code confirms this mechanism. I could not count the affected hand points, so the link to the hand hole is inferred, not measured.

## The Producer's question
The Producer is right. No skin shows through the trousers at the hip. In elf_11.png (I viewed it) the hip close-up shows trousers with no skin through them. The jagged pale pieces are on the forearm/wrist skin beside the trousers, below the shirt cuff. So "flaps remain" is true, but they are wrist skin, not hip skin through cloth. The hand close-up shows a hole on the back of the hand, with a dark interior and loose fragments.

## Findings and sources
- HIDDEN_KEEP_JOINTS = {5,6,9,10,13,14}. The comment names 13 and 14 as hand_l/r; joints 15 and 18 are not kept. build_races.py:839.
- A vertex is a candidate when its dominant joint is outside that set: build_races.py:882-883.
- Every candidate below TROUSER_TOP*S[1]+0.08 is hidden with no distance test: build_races.py:895-897. The rule runs for human, dwarf and elf: :892.
- A triangle is deleted when all three vertices are hidden: :898-900.
- The comment at :837 says hands are never removed. The code protects only hand points whose dominant joint is 13 or 14. This is a mismatch between comment and code.
- Elf-only wrist keep, per n4: build_races_with_elf_coat.py lines 915-920, joints [8,9,10,12,13,14] per the analyst note. The file exists (I confirmed by Glob). I did not read those lines.
- Elf-specific averaging of split vertex copies, the run-9 fix: build_races.py:820-830. Its comment says open edges went from 42 to 259 in the arm when copies were pulled apart.

## Brief's three questions
1. Hand points by joint: not found. I could not run a script (no shell tool here) and did not open body.glb. TROUSER_TOP was not read, so whether hands fall under the line is unchecked.
2. Human and Dwarf: they go through the same branch (:872, :892), so the same rule applies. I did not open look/human_look.glb or dwarf_look.glb, and found no Human or Dwarf hand render. Whether they show the hole is unknown.
3. Usual fix: only a second-hand citation, via the analyst note (curator-races-9.1-analyst.md line 38, citing curator-races-8.1-research.md): delete covered groups, and only delete a vertex when every face touching it is covered. Neither file was opened.

## Where the notes disagreed
- Open edges: build_races.py:822 gives 259 for the arm before the run-9 fix. n4 reports the analyst note calling 259 wrong and saying probe 9e found 56 open edges, all on thigh joints 15 and 18. Not resolved: I did not see the 9e output.
- The brief treats the shared step as the whole cause. n4 says the Elf also has a separate wrist keep in build_races_with_elf_coat.py. If that file builds the Elf, the Human and Elf paths are not identical in code. Not resolved.
- Web notes n1 to n3 do not bear on this question. They found no source describing this artifact. n1 cites Epic chunk and bone-influence docs with no link to these holes. n2 cites forum threads on unrelated causes. n3 asked for the goal and gave 2017 forum advice on cutting parts. I set these aside.

## Missing notes
None. n1, n2, n3 and n4 are all present.

## Process
n4 reports 13 tool calls, one over the 12-call limit.

## Not found
- Hand-point counts by joint on work/T007/assets/body_m/body.glb (path per n4).
- Names of joints 15 and 18 (the brief calls them thigh joints; no file I read names them).
- Whether Human or Dwarf show the hole.
- The TROUSER_TOP value, so the hand heights are unchecked.
- Any source for the usual fix that I opened.

## Unsure (my inference, no source states it)
- The hand hole is most likely the lower-body rule at :895-897 deleting hand triangles weighted to thigh joints. This is plausible from the code, not measured.
- If the hand points are weighted to thigh joints, they would follow the thigh, not the arm, in game. I did not open the rig or skinning, so this is not checked.
- Restoring the Elf wrist keep may matter. Not verified.

---
**Added by the Producer, December 25, 5:08 PM Eastern.** The likely cause above was measured and is not the one. No hand triangle was deleted and no hand point is tied to the thigh. The thumb's points are moved by `shirt_clearance` (line 791 of `build_races.py`). See `work/T008/briefs/T008-curator-races-12.md`.
