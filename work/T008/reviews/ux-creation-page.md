version: 1
task: T008 (job T008-ux-creation-look, piece: whole-game)
author: development-ui-ux-designer
status: review done
inputs read: work/T008/briefs/T008-ux-creation-look.md; work/T008/software_report_sw-back-after-death-2.md; Saved/Screenshots/T008/creation_filled.png (the picture the brief names); Saved/Screenshots/T008/creation_from_death.png (same run, looked at once only to check whether the black preview happens in both frames). Both are in /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/.
evidence: STATIC (I judged pictures taken in an EXECUTED run, run 2 of sw-back-after-death-2, at 1536x912 editor window size). I ran nothing, built nothing and changed no code.

# Creation page review

## Verdict in short
The structure is fine for the demo: three columns, a scroll area, and Back/Begin pinned at the bottom. The pinned Buttons row works. Begin shows its reason when it can't be pressed ("You cannot begin yet: Give your character a name"), which is good.
Four small readability faults are left. Two of them stop a new player from telling what they have picked, so I reject until those are fixed. None of the four needs a layout redesign.

## Findings

| # | What the picture shows | Why it matters | Fix (PROPOSAL, a layout detail and not a rule) | Must fix for demo? |
|---|---|---|---|---|
| 1 | **A picked option looks switched off.** Human, Male, Neutral and (in the filled frame) Warrior are drawn as dim brown text on an amber fill. The disabled `<` steppers and the `-` buttons at their minimum look the same. The options you have NOT picked (Elf, Female, Thief...) are the bright ones. | The player can't tell "picked" from "can't pick". It looks backwards: picking Warrior seems to grey it out. | Draw the picked option as **bright text** (near-white or gold) on the amber fill, maybe with a 2 px border. Keep the dim look for disabled options only. | YES |
| 2 | **Labels are cut off.** Race buttons read "Hum" and "Dwa". The race line reads "No special gift. Warrior, Thief o". The class lines read "Needs: DEX 12  Not open to th" and "Needs: INT 12  Not open to thi". | Race is a main creation choice, and "Not open to this…" is the only reason given when a class is refused. If those words are cut off, the player isn't told why. | Use full race names on two rows of buttons (2x2), or shorter type in the buttons. Turn on auto-wrap for the race description and the class "Needs" lines so they wrap instead of clipping. | YES |
| 3 | **The HUD shows through the title.** The faint line under "Create a character" is the hidden hero's HUD name, "Brann Lv 1 Warrior". The report calls it "Drafts", but it is the HUD. "Day 1  20 gold" at top right also seems to be the HUD. When creation is opened from the death page, the name and gold belong to the **dead** hero. | It looks messy, and the gold is misleading: the dead hero's gold stays with the body (GDD, Death), so it is not the new character's money. | Hide the HUD's name/level line, and probably the gold, while the creation page is open. Day can stay. | No (cosmetic), but cheap |
| 4 | **The preview picture is black** in both frames (with no name, and filled in). Face, Hair, Beard, Clothes and the colour choices show no visible result. "Drag the picture to turn it." points at an empty box. | If the preview never draws, the look choices do nothing that the player can see. That may be a preview bug, or the screenshot may not capture the preview's render target. I can't tell which from two frames. | Software Engineer or QA: check in one run whether the preview draws on screen. If it does not, it is a defect. | Confirm first |

## Smaller notes (no action needed for the demo)
- Faint text is cut off at the bottom edge of the left and right columns, just above Back/Begin (something like "Lorahan…"). The scroll area clips it, so it is probably content that scrolls. Fine.
- The Hair colour swatches are cut off by the scroll area. That is expected with a scroll box. A small "more below" cue (a fade or a scrollbar that is always visible) would help, but it is optional.
- In the filled frame, Begin works with 19 points still unspent. Whether creation should warn about unspent points is a question for the Systems Designer, not a layout issue.
- I judged only the viewport from the run (the game area is about 930 px wide inside a 1536x912 editor). The clipping in finding 2 will look worse in a smaller window and better full screen. The fix (wrapping, 2x2 race buttons) works at any size.

## Testable criteria for the fix (for QA)
1. In `creation_filled.png` style pictures, the picked race, gender, alignment and class have brighter text than the options not picked, and the disabled steppers look different from the picked options.
2. All four race names show in full ("Human", "Elf", "Dwarf", "Yeti").
3. The race description and every class "Needs…/Not open to…" line show to the end of the sentence (wrapped is fine).
4. No HUD name or level text shows behind the creation title.
5. The preview shows the model, or a ticket explains why it is black.

STATUS: built
OUTPUTS: work/T008/reviews/ux-creation-page.md
ISSUES:
- Software Engineer (via Producer): findings 1–3 are small Slate style/layout changes in DDMenuCreate.cpp / DDMenuStyle.cpp and the HUD. Finding 4 needs one look on screen.
- Producer: the report's "Drafts" line is actually the HUD showing through (finding 3). Please correct this in the record if it is carried forward.
- Systems Designer (via Producer): should Begin warn about unspent stat points? It is a question, not a rule.

REVIEW: reject - the layout structure and pinned Buttons are fine, but picked options look disabled and race/class labels are cut off, so a new player cannot tell what they chose or why a class is closed.
