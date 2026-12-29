The seeding problem is real, but the question is aimed a little wrong. The seer's readings already vary from one reading to the next. What they can't do is be repeated: a seed can't bring back a given reading, and a test can't be sure of getting a given kind. So the decision is about repeatable readings, not about getting variety. I've written it up below.

---
version: 1 · task: T008 · piece: seer · author role: development-systems-analyst · inquiry: T008-inquiry-systems-sw-seer-north-1
inputs read: work/T008/briefs/T008-inquiry-systems-sw-seer-north-1.md; work/T008/briefs/T008-sw-seer-north.md; work/T008/software_report_sw-seer-north.md (v2); DDSeer.cpp lines 420–679; DDGameStore.h (Rng, SetSeed, Roll*); DDGameStore.cpp 809–813, 1189–1191; a search of the whole Source folder for every random call; Tests/t008_seer_test.py 62–63 and 321–359. The 000127Z reply JSON is a single line too long to search, so I used the engineer's report instead.
evidence label: STATIC (inspection) unless marked SIMULATED. No helpers sent and no web search, because this was a short question.

## Summary
The seer makes a fresh, unseeded set of dice five times over (`GenerateNewSeed`, DDSeer.cpp 443, 529, 569, 596, 611), so it ignores `set_seed`. Its readings are random, not frozen. The last test run saw five kinds: chest, faction_standing, god_standing, hidden and monster (report line 43). So "the test can't cover different readings" isn't quite true. The real gap is narrower: no reading can be replayed, and no kind is sure to come up in a run. The seer isn't the only one, either. Chests, ambushes, Hobb's lines (DDTalker), the shop's lines, creature behaviour and the Mysterious Figure's reports also use the global `FMath::Rand`. The store's seed covers only the rolls that go through `UDDGameStore::Rng`. The best question this raises is whether "a seed sets the whole game's dice" is a rule we want at all. That is an architecture question for the Software Engineer and the lead. The seer just happens to be where we noticed it.

## What I noticed
- **The seer has six separate sources of dice.** `Read()` makes one, and so do `Offer()`, `Pool()` (which god's standing gets offered) and `MakeHint()` (one for standing lines, one for place lines). If the seer drew from the store's stream, a single seed would decide everything about a reading. Right now a fix inside `Read()` alone would still leave the god choice and the wording random. Observed.
- **The store already owns one stream and three public rolls** (`RollSecretDoor`, `RollNotice`, `RollTrapSearch`, DDGameStore.h 250–258). The store's `Rng` itself is private (h:371) and has no getter. So "a new accessor" means adding one line to a header that every module includes, which means a full rebuild and a chance of clashing with whoever else is editing that file. Observed. Whether a rule says shared files wait for a turn, I could not find. The engineer mentions a "side-by-side note" that I didn't locate.
- **Global, unseeded random calls elsewhere:** DDChest.cpp 316 and 423 (`FRandomStream Rng(FMath::Rand())`); DDAmbush.cpp 173, 174 and 268; DDTalker.cpp 202; DDMenuShop.cpp 524; DDSceneCreature (several); DDDemoDirector 1362 and DDTownFigure 114. Chest loot and ambushes matter to gameplay, so a "seeded" test of those can't be replayed either. Observed.
- **The "seeds 1000 apart" advice is sound for this kind of generator.** As I remember UE's `FRandomStream`, it is a linear generator (seed × 196314165 + 907633515) whose fractions come from the top bits. Seeds 1 apart give first rolls about 4.6% of the range apart, which is strongly correlated. Seeds 1000 apart give about 71%. SIMULATED from memory of the engine source, medium confidence. I didn't check it against the 5.8 headers.
- **What does work:** the engineer didn't touch the shared file, wrote the problem into both the test (lines 333–334) and the report, and still passed on the seed spacing as asked. That is the side-by-side rule working, and the question reached us honestly.

## Patterns
- Inferred: each piece was built in its own job, and each reached for whatever dice were nearest. Nobody owned the rule that a seed sets all the dice, so the store has a seed that only part of the game obeys. This is drift across many jobs, not a mistake in one. Expect the same question to come up next from chests or ambushes.

## Questions I asked
- *What is the real purpose here?* Replaying failures, and making sure each kind gets covered. Variety alone is already there. That changed the answer.
- *Is this redundant?* Yes. Six dice sources in one file, where one would do.
- *What are the effects downstream?* Changing the store header rebuilds everything that includes it, while other engineers are editing in parallel. DDViewArms broke a build during this very job.
- *Who else has this problem?* Chests, ambushes and the talkers do too. See above.

## Questions for the developer
1. Should the store's seed decide **every** gameplay roll (seer, chests, ambush, loot), so that a QA run can be replayed exactly? Or is it fine for it to cover only the rolls that already go through the store?
2. In normal play, should a seer reading come out the same after reloading a backup on the same day? (The GDD wants backups to be clunky and not a quick-save. Readings fixed per day would also stop players rerolling them.)

## Proposals
- **PROPOSAL A (my recommendation, small and touches no shared code now):** inside DDSeer.cpp only, make one stream per reading in `Read()` and pass it down into `Pool()` and `MakeHint()`. `Offer()`'s wording can stay as it is. Seed that stream from `HashCombine(GetTypeHash(CharacterId), Day)` plus a seer-only test override (`DDSeer::SetTestSeed(int32)`, where 0 means off). Then the test can set seeds 1000 apart and actually vary the readings, and a reading can be replayed. It also gives fixed readings per hero per day if the lead wants that (question 2).
- **PROPOSAL B (the full fix, an architecture choice for the Software Engineer):** add `FRandomStream& UDDGameStore::Dice()`, or `int32 NextSeed()`, and move the seer, chests and ambush onto it over time, so that `set_seed` means the whole game. This changes the shared header, so it waits for a moment when nobody else is in DDGameStore. It also needs the lead's ruling on question 1, because it is a project-wide rule.
- **PROPOSAL C (the test only, no code):** change the test to read until every kind that has lines has come up, up to some limit, and mark any missing kind NOT RUN instead of FAIL. This works today with any of the above. A and C together answer the engineer's question without waiting for anyone.

FLAG: B changes architecture across the project, so the lead decides. A and C stay inside the seer piece.

STATUS: done
OUTPUTS: none
ISSUES: Seeding scope across the project (the lead decides via the Producer, question 1). The Software Engineer picks A or B for the seer. Kind weights still with the Systems Designer. I couldn't find the "side-by-side note" on shared files that the engineer cites, so I couldn't confirm the rule. I didn't check the generator's constants against the UE 5.8 source.
