I've read the research note, the engineer's report, the talker frame code in `DDDemoHUD.cpp` and the test script. Here is my proposal. The brief asked me to write it to `work/T008/fact_finding/sw-outline-next-analyst.md`, but this run has no write tool and the launcher said to write no files. The Producer will need to save the text below there.

---

version: 1 · task: T008 · piece: target-outline · author role: development-systems-analyst
inputs read: `work/T008/fact_finding/sw-outline-5.1-research.md`; `work/T008/software_report_sw-outline-5.md`; `DDDemoHUD.cpp` lines 385–564; `Tests/dd_outline.py` lines 1–166 (grep and read).
evidence label: STATIC (code reading) and SIMULATED (projection arithmetic). Nothing was run.

## Summary
Hobb's frame is wrong because nobody knows what the code computes in the run that takes the picture. The reasoning has been done from numbers taken in an earlier run. I checked the engineer's three explanations against the picture. Under the run's stated geometry (eye at 154 cm, about 120–150 cm away, 90° view, 1280×720 canvas), none of the three boxes puts the frame top at y 207. That height is about z 182–189 cm. The body box tops out near 132 cm and the fallback near 232 cm. A box built from a standing pose, with the head bone near 170 cm, would fit the picture. But that box is about 133 cm tall, so the size check would reject it and draw the fallback instead. So the numbers we reason from are not the numbers in that run. The best question is: what does the draw path actually compute in the picture run?

## What I noticed
- **The size check contradicts its own fallback (STATIC, observed in code).** `DDPersonSized` rejects any side over 120 cm (line 461). A standing person framed from the floor to the head plus 15 cm is about 180–195 cm tall, so it always fails the check. The fallback box `DDPersonBoxAt` is 180 cm tall (line 468) and would fail the same check. The seated measurement passed only because the box came out 80 cm tall. If Hobb's pose differs from run to run, the code path changes with it.
- **The floor is wrong (STATIC, found by the engineer).** Line 447 takes the floor as the actor's origin, 51.6 cm. The figure reaches down to about −32 cm.
- **Whether the bones follow the pose is unknown (WEB, from the research note).** The note found no source on whether bone or bounds values follow the animated pose, or are read before the pose updates in a given frame. A rest pose, with the head near 170 cm, would explain the y 207 top. This is my inference.
- **The camera spot can change between runs (STATIC).** `stands()` in `dd_outline.py` (lines 120–123) picks the spot nearest the hero's current place, so the view is not fixed from run to run. The pitch for the person shot is 0.
- **What works:** the chest, door and no-target frames passed the engineer's own look. The broken part is only the talker path.

## Patterns
This is the fifth outline round to end at the stop limit with a reason that is guessed rather than measured (sw-outline-3 through 5). Each round fixed what the last round's numbers pointed to, and the next picture disagreed. My inference is that measuring and fixing are happening in different runs, so each fix aims at an old state.

## Questions I asked
- *What is the evidence?* The engineer's numbers come from the measure run, and the picture comes from the confirm run. There is no evidence for the confirm run itself.
- *What would change our mind?* One log line in the draw path of the picture run.

## Proposals
**PROPOSAL 1: measure and fix in the same run.** This needs a stop limit of 2 runs, set by the Producer. It changes no constraint or authority.
1. **Run 1, measure only, no fix.** Add one temporary log line in `DDOutlineBounds` for talkers. It should print:
   - which branch was taken (body or fallback);
   - the pelvis and head bone positions, plus the lowest foot bone (`foot_l`, `foot_r` or `ball_*`);
   - the box's minimum and maximum corners;
   - the eye position;
   - the four screen values (MinX/MinY/MaxX/MaxY) from `DDOutlineScreenBox`.
   Log it the same tick the picture is taken. Read it from that run's own editor.log.
2. **Then fix, depending on what the log shows:**
   - Build the box from the pose itself: take the minimum and maximum over the figure's own body bones, with about 10 cm of padding. This follows the pose, seated or standing, and leaves out the props.
   - Take the floor from the lowest foot bone, not the actor's origin.
   - Change the size check to separate limits: width 20–120 cm, height 50–220 cm. That way the fallback can pass its own check.
   - If the log shows fallback with a top that does not match y 207, the frame comes from another box, the engineer's explanation 3. Check that the editor actually loaded the 02:04 build.
3. **Run 2, confirm,** with the log line removed.

**What would prove it:**
- (a) Run 1's log shows the branch, and a box whose projected top matches the picture's frame top within about 10 px. This shows that measuring and drawing agree.
- (b) In run 2's `outline_person.png`, someone other than the engineer (QA) judges that the frame top is no more than about 30 px above Hobb's head, and each side no more than about 40 px outside his body.
- (c) Chest, door and no-target still pass.
- (d) Better still, add a row to `dd_outline.py` that compares the drawn top against the projected head bone plus 15 cm. The script would then judge the fit, and nobody would have to judge it by eye.

**Alternative:** if a person-shaped frame isn't required, frame Hobb with his props using the plain mesh bounds. The engineer has already asked the user this through the Producer. Until the user answers, it stays a question.

## Questions for the developer
- Should Hobb's frame hold him alone, or him with his crate, crutch and sack? (The engineer's question 2, still open.)

---

STATUS: done
OUTPUTS: none (the brief's path `work/T008/fact_finding/sw-outline-next-analyst.md` was not written; this run had no write tool)
ISSUES:
- Producer: save the text above to `work/T008/fact_finding/sw-outline-next-analyst.md`. Set a stop limit of 2 runs for the next engineer (measure, then confirm).
- User, through the Producer: should Hobb's frame hold him alone or include his props? (still open)
- FACT-FINDERS: research team - Does UE 5.8 `USkeletalMeshComponent::GetBoneLocation` return the animated pose or the rest pose when called from `AHUD::DrawHUD` (and can it be a frame behind)? We need to know this to tell whether Hobb's frame is built from his seated pose or from a rest pose about 50 cm taller.
