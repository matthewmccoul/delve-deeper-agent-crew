version: 1
task ID: T008
author role: development-development-systems-analyst (helper run, T008-inquiry-systems-curator-races-9-1)
inputs read: work/T008/briefs/T008-inquiry-systems-curator-races-9-1.md; work/T008/briefs/T008-curator-races-9.md; agent_design/tests/logs/T008-curator-races-9__20261225T205025Z.json; work/T008/fact_finding/curator-races-8.1-research.md; work/T008/fact_finding/sw-races.1-research.md (not relevant to the question); work/T008/assets/races/build_races.py (shirt_clearance, remove_covered_body, cover_parts, seam_plan, trim_shirt_under_coat, build_part, RACES); work/T008/assets/races/probe_elf_9e.py (its described result). I also opened work/T008/analysis/systems_01.md by mistake; it is another analyst's report on the task's process and I did not use it for this answer.
evidence label: STATIC (code and log reads). SIMULATED (reasoning about what the code would produce). Nothing was run. My tools do not include Bash or Python, so no open-edge count, no glb read and no render was checked by me.

## Summary

The records do not settle where the Elf gaps come from. What they do show is that the curator's first attempt treated the front waist and elbow gaps as a shirt problem, and the cuff holes as a skin problem. The cuff-hole explanation was wrong: the "259 arm/hand open edges" figure included thigh joints, and the probe that corrected it (9e) found 56 merged open edges, all on thigh joints 15 and 18. So nothing in the records explains the cuff holes. The Human-style fallback would test one cause cleanly: if the Elf's coat-specific deletion steps are the source of the gaps, restoring every skin and shirt triangle with no coat should close them, and if the holes remain under the fallback, the cause sits in the source meshes or in the export. That is a test to run, not a result I can give.

## What I noticed

1. **The build deletes skin using geometry it does not ship (STATIC).** `remove_covered_body` takes its cover from the raw source `clothes_2` (the coat) and `clothes_1` (the shirt). The coat's seam closing and elbow closing happen only in the coat build (`build_part`, clothes_2 branch). So the deletion decisions were made against open, unclosed coat edges, while the coat that is shipped has been changed. Deleted skin near the coat's elbow and front edges is therefore chosen against a different surface from the one the player sees. This could leave holes wherever the closed coat no longer covers what the source did, but I have not measured it. Likely (SIMULATED), not confirmed.

2. **The wrist exemption does not match the header (STATIC).** `HIDDEN_KEEP_JOINTS = {5,6,9,10,13,14}` is documented as neck, head, lower arms and hands. The Elf wrist rule in `remove_covered_body` uses a different joint list, [8,9,10,12,13,14], and a band in final units (|x| > 0.10, final y 0.70 to 0.95). Skin above y 0.95 (the coat cuff area) is outside that exemption and is still deletable if it is beyond the 4 cm edge margin. That is a candidate for the cuff holes, but it is a code reading, not a demonstrated cause. The probe did not test this band for the cuff region above 0.95.

3. **The arm open-edge evidence does not point at the cuffs (STATIC from the curator's log, with its correction).** The curator's probe 9e found 56 merged open edges in the wrist band, all on thigh joints. The earlier 259 figure was an error. Its own run 9 note says that pulling shirt-clearance copies apart raised arm open edges from 42 to 259, and that grouping copies left open-edge counts unchanged. So the open-edge count is not a measure the curator can use to find the cuff holes.

4. **The shirt has many open edges in the source, and the build did not add them (STATIC, from my earlier research note).** The T007 source shirt has 2,598 exact open edges. The Elf shirt is 2,598 after welding, so welding did not change it. The Elf coat is 3,624 after welding; I found no pre-weld figure for it. Open edges are not the same as holes, since the Human shirt, which the user declared whole, probably shares the same source and open-edge count. This is inference (SIMULATED).

5. **The export has not been separated from the source (STATIC; no test).** Nothing in the records compares the in-memory build with the written glb, or the glb with T007. The export question therefore remains open. The curator's probe reads the built file, not the source against the build.

6. **The fallback's scope is larger than the curator's brief (STATIC).** The Elf-specific steps are: the coat seam and elbow closing (clothes_2), the coat-cover deletion in `remove_covered_body`, `trim_shirt_under_coat`, the `group_copies` path in `shirt_clearance`, and the Elf wrist rule. The Human path also uses `shirt_clearance` and `cut_shirt_hem` (Human and Dwarf only). The Elf has no trousers or boots in its current build; the fallback would need the Human's trousers and boots, scaled to Elf proportions, and the hem cut would need to reach the Elf waist. I did not check the Human trousers or boots files.

## Patterns

- Each fix so far has tried a geometric rule against one visible gap, and each rule has been checked by open-edge counts, which do not measure visible holes. SIMULATED; the three runs' results support it.
- The gaps cluster in places the build touches more than once: the coat's edges are closed in one place, and the skin and shirt are deleted against the coat's pre-closed edges in another. Two stages each make geometry the other does not see. SIMULATED.

## Questions I asked

- **Where, and does the gap stay where the cut is?** The cuff holes and the elbow slits lie at places where the build changes the surface. Found: the cuff holes are not explained by the probe; the elbow slits are where the coat's seam closing moved only 5.6 mm at most.
- **What is the cheapest test that separates the three causes?** The fallback. Found: it is the only option in the brief that removes the Elf-specific steps in one change. It is clean for the build question, not for the export question.
- **Is the number a symptom or a cause?** The open-edge counts. Found: they did not change when the curator's fixes were applied, so they are not what the eye sees.

## What I looked into

Nothing searched on the web for this question. The earlier research (work/T008/fact_finding/curator-races-8.1-research.md) found that MakeHuman guidance says to delete garment-covered groups so no skin intersects tight clothes; that a vertex may be deleted only when every face touching it is covered; and that offsetting along normals is a forum-level workaround (weak evidence, UE 4.26 forum, January 2022). None of these settles the cuff holes.

## Answer to the brief

**Known (STATIC):**
- The cuff-hole cause is not established. The 259 figure was wrong; probe 9e found 56 merged open edges, all on thigh joints 15 and 18.
- The Elf wrist rule uses a joint list and band that differ from the header's keep-joint comment, and it does not cover skin above y 0.95.
- `remove_covered_body` uses the raw, unclosed coat as its cover, so its deletion decisions do not match the shipped coat.
- Open-edge counts did not change under the curator's fixes, so they cannot show whether the holes are closed.

**Likely (SIMULATED):**
- Most of the front-waist and elbow gaps come from deletion or closing steps in the Elf branch, not from the source shirt.
- The fallback, if it removes the coat and restores every skin and shirt triangle, would close the front-waist and elbow gaps. It would close the cuff holes only if their cause is deletion.

**Unknown (nobody could find out from these records):**
- Whether the cuff holes come from the source T007 meshes, the glTF export, or the deletion rule above y 0.95.
- Whether the export changes geometry (no in-memory vs written comparison exists).
- Whether the Human trousers and boots, scaled to the Elf, fit the Elf body.

**To undo for the fallback (STATIC, from the code; the Human path's exact flags need checking):**
- In `build_part`, skip the Elf clothes_2 (coat) build, and its closing steps.
- Disable `remove_covered_body` for the Elf, or give it an empty cover.
- Disable `trim_shirt_under_coat` for the Elf.
- Use the Human shirt path (no `group_copies`) for the Elf shirt, and add the hem cut at Elf waist height.
- Remove the Elf wrist rule.
- Add the Human trousers and boots, scaled to the Elf.

**What this changes in authority:** the curator's brief asks for an Elf coat and close-ups. The fallback removes the coat from the Elf look. That changes the look, so it needs the lead's or Producer's decision; I cannot approve it.

## Questions for the developer

1. Is the Elf without a coat an acceptable look for the demo, if the fallback is the way to close the gaps?
2. Should the Elf wear the Human trousers and boots, scaled to Elf proportions?

## Proposals

- PROPOSAL: Before the next build change, run one STATIC comparison of open edges and triangle counts at three points: T007 source, build input (after `remove_covered_body`, before writing) and the written glb. This separates the source from the build and the export, and it needs Python, which I do not have. Changes no constraint.
- PROPOSAL: Run the fallback as a test build, not a replacement, and read the renders of the front waist, elbows and cuffs. If the cuff holes persist, the cause is in the source or the export, and the next step is the export comparison above. Changes the look for the test only; the lead decides whether the fallback becomes the Elf look.
- PROPOSAL: Ask the curator to stop tuning the coat until the three-point comparison is done, since the open-edge counts have not moved the renders.

FACT-FINDERS: systems - a STATIC comparison is needed of open-edge and triangle counts for work/T008/assets/elf/clothes_2.glb and body.glb against the T007 source (work/T007/assets/body_m/body.glb) and the build input, to show whether the cuff holes and elbow slits come from the source, the build or the export. This matters because the curator has made three fixes that did not change what the renders show.

Sources: none (no web searches in this answer).

STATUS: done
OUTPUTS: none
ISSUES: (1) Cuff-hole cause is not established; owner: Asset Curator (Elf), and Systems Analyst for the comparison. (2) The three-point open-edge comparison needs Python, which this role cannot run; owner: Producer to route to a role that can run it. (3) The fallback changes the Elf's look and needs the lead's decision; owner: Producer and lead. (4) The Human trousers and boots and Human shirt flags were not checked; owner: Asset Curator. (5) I opened one unrelated analysis file by mistake; it was not used.
