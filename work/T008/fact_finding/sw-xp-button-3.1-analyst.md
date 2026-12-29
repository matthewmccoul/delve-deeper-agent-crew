**Development Systems Analyst — inquiry reply, T008, piece: classes**
Question: should the Character page show a miss chance against a fixed reference target, or against the current monster?
Inputs read: `work/T008/briefs/T008-inquiry-systems-sw-xp-button-3-1.md`, `work/T008/briefs/T008-sw-xp-button-3.md`, `work/T008/software_report_sw-xp-button-3.md` §4, `work/T008/analysis/systems_07.md` 15:4x, `work/T007/design/screens.md` §3a, `work/T007/design/rules.md` lines 18 and 38, the GDD, and the code at `DDGameStore_Play.cpp` 920–958 and `DDMenuPack.cpp` 269–286. I did not open the full reply log; the report covers this part.
Evidence: STATIC (reading the files) and SIMULATED (reasoning). No web search; this needed none.

## Summary
My answer is to keep the fixed reference target: no DEX bonus, no armour. Three things in the records point that way, and none points the other way. First, the GDD hides enemy numbers ("Enemy HP and mana remain hidden"), and the revision record turned down explicit displays "because hidden information is the point." A miss chance that changes with the monster would show its DEX and armour. Second, the agreed screen spec lists miss chance as a value of the character, next to HP and mana. Third, the Character page is mostly opened when no monster is targeted, so a "current monster" reading would often have nothing to measure. The best question left is not which target to use but whether the player understands the number, so the page should say what it is measured against.

## What I noticed
- **The code is consistent (observed).** One helper, `BestMeleeHitPct` (`DDGameStore_Play.cpp:924`), now serves both the fight's swing and the page's `MeleeMissPctOf` (line 954). So the page and the fight use the same best-class rule and can't drift apart. The only difference is the target: the page passes DEX mod 0 and armour 0. That was the point of the brief, and it is done well.
- **The number moving on screen is the fix, not a fault (inferred).** The old page used only the chosen class. A warrior/mage whose chosen class is mage would have shown the mage's worse miss chance, even though the fight used the warrior's better one. When the number changes now, the page has stopped understating the hero. Nobody needs to decide anything about the change itself.
- **The spec treats it as a character stat (observed).** `screens.md` §3a line 114 lists `HP 20`, `Mana 10`, `Miss chance 12%` as "a derived value shown to the player." Nothing there links it to a target.
- **The GDD's rule on hidden information (observed).** Player Feedback says "Enemy HP and mana remain hidden." The revision record, row PP-F1, says "explicit displays rejected because hidden information is the point." The formula in `rules.md:38` subtracts `4·mod(target DEX) + 3·target armour`. A player could read a monster's defence off a live miss chance by comparing it with the number on a quiet day. I'm inferring that this goes against the spirit of the GDD; the GDD only names HP and mana, not defence.
- **Not yet seen working (observed).** The report (§4, line 54) says the miss row was never in a picture, so this part is STATIC only.

## Questions I asked
- *What purpose does this number serve?* On a character sheet, it lets the player compare their own builds: a new weapon, a skill point in Str or Dex, a second class. A fixed target does that well. A per-monster reading would mix the character's growth with whichever monster happens to be nearby.
- *Who is it for, and when do they look?* The player, on a page they open between fights. A "current monster" chance would usually have no monster to use. It would need a fallback, and that fallback would be the reference target anyway.
- *What happens downstream if we choose the other way?* It would need a new link from the menu to combat targeting, it would give away hidden defence values, and it would need its own test. That is extra work and risk for something the GDD does not ask for. The lead's note `gdd-first.md` also asks for GDD elements first and polish later.
- *Is there already a decision on this?* I found none in the nine `work/T008/design/decisions-*.md` files (by file name only; I did not read their contents). The T007 packet `unfinished.md:67` calls the page's miss reading "a PROPOSAL reading," so the choice was never formally settled.

## Questions for the developer
None are needed. Under `lead-team-decides.md` the team can settle this, and the Systems Designer can record it as the team's decision.

## Proposals
- **PROPOSAL A (Systems Designer to record, Software Engineer to build):** keep the fixed reference target. Label the row so the player knows what it means, for example `Miss chance 12% (vs. unarmoured foe)`, with a new words key such as `ui.char.miss_ref`. Record one line in `work/T008/design/decisions-rules.md` as the team's decision. Other options:
  - (b) Show the live chance against the current target. I advise against it because it shows hidden monster defence and often has no target.
  - (c) Show both. That is the same objection as (b), with more work.
  - (d) Drop the row. The screen spec and the lead's T007 combat words ("Include a % miss chance based on the stats and/or armor") argue for keeping it.

  No constraint or authority changes.
- **PROPOSAL B (next brief for this piece, small):** take one picture of the Character page with the miss row in frame, for the warrior/mage second hero. Check that the number equals 100 minus the best class's hit chance from `rules.md:38`. This moves the item from STATIC to EXECUTED.

**Process note:** this was a design question sent to the analyst's desk, the second such case in an hour (`systems_07.md` 15:4x). Questions like this one, about a number or about what a page shows, go straight to the Systems Designer or UI/UX Designer, or into a `decisions-*.md` line. That saves a round trip.

STATUS: done
OUTPUTS: none
ISSUES: Systems Designer: record the miss-chance reference-target decision in `work/T008/design/decisions-rules.md` as the team's decision (PROPOSAL A). Software Engineer: add the label words and take one picture of the miss row (PROPOSAL B). Producer: send display and number questions to the Systems Designer or UI/UX Designer, not the analyst.
