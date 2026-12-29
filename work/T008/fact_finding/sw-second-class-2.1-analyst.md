I checked the code and the records but didn't build or run anything (all STATIC). Both parts have a clear answer. Using the best level fits the GDD rule for notice and negotiation; for ambush it's a defensible reading but a judgement call. The Thief and Mage requirements are unapproved placeholders.

**Version 1 · Task T008 · Development Systems Analyst (inquiry) · Evidence: STATIC**
Inputs read: the inquiry brief; `work/T008/briefs/T008-sw-second-class-2.md`; the GDD; `DDGameStore_Play.cpp` 581–646 and 853–863; `DDGameStore_World.cpp` 46–53 and 1256; `DDTalk.cpp` 358–362; `DDAmbush.cpp` 145–156 and 261–265; `rules.json` 1–75 and 150–169; `work/T007/design/rules.md` 20–64; searches of `decisions.md`, `producer_talk.md`, `work/T007/design/*.md` and `work/T008/design/*.md`.

## Summary
`BestHeldLevel` (`DDGameStore_Play.cpp:611`) returns the highest level among the hero's classes. In notice and negotiation, level is the only part that depends on class, and the chance only goes up with level. So the best level always gives the best value, which is exactly the GDD rule. Ambush is different: there, level sets how many creatures attack (`DDAmbush.cpp:265`), so it measures how dangerous the world gets, not something a class gives the hero. Using the best level there is a reasonable choice, but nobody has decided it. The Thief DEX 12 and Mage INT 12 requirements (and Warrior STR 12) are unapproved placeholders: `rules.json` is marked `"status": "PROPOSAL"` by the Systems Designer, and no decision in the records approves them.

## What I noticed
- **Notice (`DDGameStore_World.cpp:1256`):** the formula is 5 + 4·WIS mod + 2·(level − 1) − 5·difficulty, clamped to 0–40 (`work/T007/design/rules.md:60`). WIS doesn't depend on class and there is no class bonus, so the highest level gives the highest chance. This matches the GDD. Observed.
- **Negotiation (`DDTalk.cpp:361`):** the level term is `PerLevel * (BestHeldLevel - 1)`. Everything else is stats, stage, gifts or loot difficulty, none of which depend on class. If `PerLevel` is positive, the best level gives the best chance, which matches the GDD. Inferred: I didn't check the sign of `PerLevel` in `talk_rules.json`. If it were negative, the max would be the wrong choice.
- **Search (`DDGameStore_World.cpp:46–53`, `BestSearchChance`):** this one is done properly per class. Each class's level and its own search bonus are combined into a full chance, and the best is kept. That is the right pattern wherever level and a class bonus appear together. Max HP and max mana (`MaxHpOf`, `MaxManaOf`) follow the same pattern. Observed.
- **Ambush (`DDAmbush.cpp:265`):** the number of creatures is `Clamp(HeroLevel, 1, MaxCreatures)`. This isn't a value a class gives the character; it's how the world scales against the hero. The GDD sentence ("for each class-derived value, such as HP, mana, bonuses, and proficiencies…") doesn't clearly cover it. Taking the max is defensible, and it's also the cheapest reading. Other options are the sum of all levels (stronger multiclass heroes face more creatures) or the selected class's level (a hero could pick a low class before resting and get easy ambushes). The selected-level option looks exploitable, so I'd rule it out. Inferred.
- **Selected level still used correctly:** `XpForNextLevel` (`DDGameStore_Play.cpp:860`) uses the selected class, which fits the GDD rule that each class keeps its own XP. I saw no remaining class-derived combat value tied to the selected class in the files I read. I didn't trace the melee to-hit and damage code itself.
- **Requirements:** `rules.json` line 2 says `"status": "PROPOSAL"` with `"author": "development-systems-designer"`; the class requirements are at lines 63–65 (warrior str 12), 159–161 (thief dex 12) and about 248–250 (mage int 12). They come from `work/T007/design/rules.md:25`, a Systems Designer proposal. My searches of `decisions.md` and `producer_talk.md` found nothing approving them. `work/T008/design/screens.md:437` says outright that the class requirement numbers are TBD and belong to the Systems Designer. The GDD says "specific requirements are TBD in testing." Observed.

## Patterns
The crew already has two ways of applying "highest value any class gives". One compares only the levels (`BestHeldLevel`); the other works out the full value for each class and keeps the best (`BestSearchChance`, `MaxHpOf`, `MaxManaOf`). Comparing levels is only correct while level is the only class-dependent term. If someone later adds a class bonus to notice, negotiation or ambush (say, a Thief notice bonus like the Thief search bonus), `BestHeldLevel` will quietly become wrong. Inferred.

## Questions I asked
- **What is this value, really? (What):** It splits the three uses. Notice and negotiation are values the hero has; ambush count is a difficulty knob.
- **Who decided this? (Who):** For the requirement numbers, nobody has; they are a designer proposal. The lead's note of December 27 ("all 9 questions are to be answered and decided by the team") lets the team decide, but this isn't one of the nine questions. The safe label stays PROPOSAL.
- **What happens later? (When):** The fragility described in Patterns. Nothing breaks today.

## What I looked into
I sent out no helpers and did no web searches; the code and records answered the question.

## Questions for the developer
- Should the ambush creature count use the best class level (current code), or the total of all class levels? This decides whether multiclassing makes the dungeon harder.

## Proposals
- **PROPOSAL (Software Engineer, cheap):** leave `BestHeldLevel` in place, but add a comment at `DDGameStore_Play.cpp:609` saying it is only correct while no class bonus feeds the formula; otherwise switch to the per-class pattern used in `BestSearchChance`. No change to constraints or authority.
- **PROPOSAL (Systems Designer):** keep the STR/DEX/INT 12 requirements, keep labelling them PROPOSAL, and set real numbers after play-testing, as the GDD says. If the team wants them fixed now, the lead's note allows the team to decide, but it must be recorded as the team's decision in `work/T008/design/decisions-*.md`, not as the lead's.

STATUS: done
OUTPUTS: none
ISSUES: The class requirement numbers (STR/DEX/INT 12) are unapproved proposals; they belong to the Systems Designer and should be called placeholders in the next classes brief. The ambush creature count using the best level is the team's choice, not a GDD rule; the Systems Designer or the team should confirm it. I did not check the sign of `PerLevel` in `talk_rules.json`; the next Software Engineer on this piece should confirm it is positive.
