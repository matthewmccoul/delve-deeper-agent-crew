The design already answers this, and it says **leave the starting score at 10 and let a gift open the box at hostile**. The gate in `DDTalker.cpp` comes from an older screen-spec line that was never updated after gifts were allowed at hostile. I checked this by reading the files only (STATIC); I built and ran nothing.

## Summary
The engineer found a real deadlock, but it sits in the talk box, not in the rules. The talk rules (`work/T008/design/talk-rules.md` v4, PROPOSAL, not approved by the user) start monsters at hostile 10 and say a gift works at hostile, before the first blow. The game's own rules code already allows that: `TalkCan` lets a gift through at stage 0. Only the talk box, in `DDTalker::GetPrompt`, line 193, shuts the door at stage 0. It follows `screens.md` line 85: "A hostile creature group that attacks on sight has no talk box." That line was written before gifts at hostile and never updated. The best question it raises is how two design files came to disagree, with the engineer left to notice.

## What I noticed
- **What the design says (seen in the file).** `talk-rules.md` lines 11–12: "Start: monsters hostile 10 … Hostile: attacks on sight. Only gifts (before the first blow) work." Line 57: "Give a gift … Available from hostile." Line 43: at hostile the hero throws the gift down, and a liked gift at or above the bar stops that creature for this encounter.
- **What the rules code does (seen).** `DDTalk.cpp` line 320 sets the stage each choice needs: gift 0, peace and buy 1, dungeon 2, loot 3. So at stage 0 a gift is already allowed.
- **What blocks it (seen).** `DDTalker.cpp` line 193 shows no box below stage 1. Its comment cites screens.md 1.1, so the engineer followed the screen spec as written.
- **The way up works once a gift lands.** I worked these numbers from the code by hand and did not run them:
  - A liked gift gives +15, so 10 becomes 25, which is threatening. The day cap at hostile is 39, so that rise is allowed (`OpenDay`, line 167).
  - At threatening the creature stops attacking on sight (`DDSceneCreature.cpp` line 592), and peace and buy open.
  - A neutral gift gives +5, so it takes two days (two rests) to climb from 10 to 20.
- **"Before the first blow" is already handled roughly.** `GetPrompt` returns nothing once the creature is hunting, and `MonsterTalk` says "It is already coming for you." (line 426). That is close enough for now.

## The snag the next engineer will hit (seen)
The gift is the **first item in the pack** (`DDTalker.cpp` line 443, "sloppy stand-in"). At hostile that will usually be the wrong thing:
- A torch or other low-value item is a trifle and does nothing.
- A weapon is disliked by the crawlers and the bandits, so it costs 5 points.
- Gold is never offered: `GiftGold` is passed as 0. That matters most for the golem, whose only liked gift is gold.

With the gate opened and nothing else changed, gifts at hostile will often fail. A rough fix that keeps the rules intact: pick the first pack item the group *likes* (the likes are on line 42 of talk-rules and in `N.Likes`). If there is none, give gold equal to the stage's bar (5 at hostile) when the hero has it.

## Patterns
This is the same split as the earlier `t008-giant-chests` note (that is my inference). A piece passes on its own terms, but two documents describing one moment, the talk rules and the screen spec, were never compared against each other. The engineer caught it this time by asking instead of guessing. That part worked.

## Questions I asked
- *What would happen if we changed the starting score instead?* Starting at 20 would give up the GDD's "hostile (−2, attacks on sight)" for monsters, the stage gifts and peace are meant to climb from. The bandits already start at threatening, 30. Changing the gate keeps both.
- *Who else does this affect?* The screen spec's `talk.no.hostile` reason line, and the Narrative lines for a gift thrown down at hostile. Nobody is named as writing those.

## What I looked into
Code and design files only, no web search; the question is internal. I did not read the engineer's whole reply log, only searched it, so I may have missed reasoning in it.

## Questions for the developer
- The talk rules are still PROPOSAL. Do you accept "monsters start hostile 10, and a gift works at hostile before the first blow"? If you do, the screen spec's line 85 should say a hostile creature that hasn't noticed the hero shows a box with only "Give a gift".

## Proposals
- **PROPOSAL A (recommended):** keep 10 and change the gate. At stage 0, if the creature isn't hunting, show the box with only "Give a gift". At stage 1 and above, show all five choices as now. This is a small change in `GetPrompt` and `GetActions`, plus the gift picker described in the snag section. No constraint or authority changes; it carries out a rule that is already written.
- **Alternative B:** start monsters at 20 (threatening). It's simpler, but it drops the hostile start the design and GDD describe, and the creatures would no longer attack on sight. That is a rule change, so it needs the user's approval.
- **Alternative C:** leave it as it is. No monster could be talked to in a fresh game, which breaks the GDD's Negotiate option. Not recommended.

STATUS: done
OUTPUTS: none
ISSUES:
- Software Engineer (next sw-talk-in brief): open the gate for gift-only at stage 0 when the creature isn't hunting, and replace "first pack item" with a liked item, or gold equal to the bar (5 at hostile) as the fallback. Owner: Producer, to route.
- UI/UX Designer: `screens.md` line 85 contradicts `talk-rules.md` v4 lines 12, 43 and 57 about gifts at hostile. Update it to a gift-only box. Owner: Producer, to route.
- User decision: `talk-rules.md` v4 is still PROPOSAL, including "start hostile 10, gift at hostile". Owner: Producer, to ask the lead.
