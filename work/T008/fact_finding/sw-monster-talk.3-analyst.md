## For a gold gift, should the amount be GiftBar[stage] or should the hero choose it?

version: v1 · task: T008 · piece: negotiate · author role: development-systems-analyst (inquiry helper, one question)
inputs read: `work/T008/briefs/T008-sw-monster-talk.md`; `work/T008/software_report_sw-monster-talk.md`; game `DDTalk.cpp` (lines 20–176 by search, and 440–600), `DDTalker.cpp` (440–490); game `Data/talk_rules.json` (the groups, gift_rule, gift bar and worked examples); `work/T008/design/negotiate-rules.md` (the gift lines); `work/T008/design/monster_lines.json` (the gift lines); GDD "Encounter Choices and Outcomes".
evidence label: STATIC (I read the code and files) and SIMULATED (my reasoning about them). Nothing was built or run.

## Summary
Use GiftBar[stage] and don't let the hero choose the amount. Under the team's own rules, any amount other than the bar is a waste. Below the bar the gold is lost as a trifle that does nothing. Above the bar the extra coin buys nothing, because the score change is a flat +15 / +5 / −5 whatever the size. A number box would only add ways to lose gold, and it is harder UI to build. The bigger finding is a fault in the "golem-gold fix" that was written but never compiled. In that code a liked gold gift counts no matter how small it is. One coin would give the golem or the bandits +15, which breaks the rule "Gold must reach the bar". The best question it raises: does the gift choice show the amount (which tells the player the creature's stage), or hide it?

## What I noticed
- **The amount is already fixed by the rules (observed).** `talk_rules.json` gift_rule says: below the bar is "a trifle … does nothing to the score or the roll"; at or above the bar the change depends only on whether they like it. Nothing pays more for a bigger gift. The worked examples always give exactly the bar ("Gift 15 gold (threatening bar 15…)", "Gift 30 gold (neutral bar 30…)", "Gift 45 gold"). So the designer already assumed gift = bar.
- **The GDD doesn't set an amount (observed).** It lists "gifts" as a term in the negotiation formula, gives "loves gold" as an example preference, and says improving favor "often requires gold". Any of the options here fits it.
- **The uncompiled fix breaks the bar for liked gold (observed, DDTalk.cpp:514).** The line is `bCounts = bLiked || (Gift ? Gift->Price : GiftGold) >= N.GiftBar[Stage]`. `CategoryOf(nullptr)` returns `"gold"` (line 168), and the golem and the bandits both like gold. So `bLiked` is true for any gold gift and the bar is never checked. The comment on line 513 and `talk_rules.json` both say "Gold must still reach the bar." A fix that keeps the written rule: `bCounts = (Gift && bLiked) || (Gift ? Gift->Price : GiftGold) >= N.GiftBar[Stage];`. Liked *items* still always count, and gold must reach the bar.
- **The golem's real problem was the UI, not the rule (observed).** `DDTalker.cpp:458–471` always calls `TalkDo(..., FirstPackItem(Who), 0)`, so gold was never offered. Before this edit, the rule would already have counted bar-sized gold as liked. Changing `bCounts` wasn't needed for the golem. The pick list is the fix.
- **Not having enough gold already fails cleanly (observed, DDTalk.cpp:477).** With GiftGold = bar and a purse below it, `AddGold(-GiftGold)` fails and the result is `nothing_to_give`. Nothing is lost, but the creature says "nothing to give" when the truth is "not enough gold".

## Patterns
This is the second time on this piece that a rule fix went in at the store level to cover a gap in the talk box (the gift was hard-wired to `FirstPackItem`). Inferred: the store rules are being tuned to make up for what the UI can't do yet. When that happens, the rule drifts away from `talk_rules.json`, which still says the right thing. When a UI gap appears, wire the choice in and leave the rule alone.

## Questions I asked
- *What purpose does a free amount serve?* None under the current rules. Every amount except the bar is a pure loss.
- *What are the effects downstream?* Showing "Gold (15)" tells the player the creature's stage, because each stage has its own bar. The GDD's revision record keeps hidden information on purpose (PP-F1: "hidden information is the point"). But the talk box's detail line already shows standing, and creature demeanor is meant to be visible, so this probably gives little away. That is an inference.
- *Are we reinventing the wheel?* The shop already has fixed prices. A fixed-price gift entry is the same pattern, and it needs no number-entry widget.

## Questions for the developer
- Should a bigger gold gift ever do more, say a larger score change for 2× the bar? Nothing in the GDD or the team's rules asks for it today. If yes, the amount becomes a real choice and needs a number box. (The lead's note hands decisions to the team, so the team can settle this itself. I list it only so the choice is made on purpose.)

## Proposals
- **PROPOSAL 1 (recommended):** Make the gift pick list the pack items plus one entry, "Gold (N)", with N = GiftBar[current stage], calling `TalkDo(..., NAME_None, N)`. If the purse holds less than N, still show the entry and answer with a "not enough gold" line rather than `nothing_to_give` (or leave the entry out). This keeps the team's worked examples true and needs no new rule.
  *Alternatives:* (a) the hero types any amount: more UI work and only ways to lose gold, so not advised; (b) fixed choices such as 5/15/30/45/60: slightly more UI, and it lets the player test the bar, which gives away the stage the slow way. It doesn't change any constraint or authority.
- **PROPOSAL 2 (needed before the build):** Fix DDTalk.cpp:514 to `(Gift && bLiked) || value >= bar`, so that liked gold still has to reach the bar, as `talk_rules.json` and the code's own comment say. Otherwise a 1-coin gift buys +15 from the golem and the bandits, and the bandits' score is what lets the hero past the boss. That would mean the boss can be passed for pocket change.

STATUS: done
OUTPUTS: none
ISSUES:
- Owner: next sw-monster-talk agent. DDTalk.cpp:514, never compiled, lets a liked gold gift of any size count (1 gold = +15 with the golem and the bandits), which breaks talk_rules.json "Gold must reach the bar". Change it to `bCounts = (Gift && bLiked) || (Gift ? Gift->Price : GiftGold) >= N.GiftBar[Stage]`.
- Owner: next sw-monster-talk agent. Gold gift amount: use GiftBar[stage] as one fixed "Gold (N)" entry in the gift pick list, and give a "not enough gold" answer when the purse is short. No amount entry.
- Owner: Narrative Designer (optional). monster_lines.json has no refusal line for "not enough gold for a gift". `nothing_to_give` reads wrong for that case.
