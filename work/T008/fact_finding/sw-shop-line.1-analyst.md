I've traced the code and have the answer, so I'm writing the reply now.

version 1 · task T008 · piece shop-line-test · author: Development Systems Analyst · inputs read: the brief `work/T008/briefs/T008-inquiry-systems-sw-shop-line-1.md`, `work/T008/briefs/T008-sw-shop-line.md`, `work/T008/design/shop_line_test.json`, `npc_dialogue.json` lines 28–82, `DDTalker.cpp` lines 60–160 and 348–419, `DDTalker.h` lines 104–105, `DDSceneLayout.cpp` lines 435–468 and the two `AddTalker` call sites, and the sw-shop-line reply (searched only) · evidence: STATIC (I read the code and ran nothing)

## Summary
Yes, the software engineer is right. The "Talk to the shopkeeper" subject has no `order` field, so the game reads it as a fixed sequence and plays its lines in order. The new 6th line would first be heard on the 6th talk. The proposal says the line goes into a "random pool", but that's wrong: there is no random pool for this subject today. Adding `order: "random"` would also change how the five lines already there behave, and the brief allows the new line as the only difference. So the safer choice is to leave `order` out and correct the proposal's wording, unless the team actually wants the shopkeeper's small talk to be random. One more point: the counter starts again at line 1 every time the shopkeeper is spawned. If that happens on each return to town (likely, but I haven't confirmed it), a player who talks to him only once or twice per visit may never hear the new line.

## What I noticed
- **Lines play in order unless `order` says "random" (observed).** `DDTalker.cpp:93-95` reads `order` and sets `bRandom` only when the value is "random". The shopkeeper's talk subject (`npc_dialogue.json:53-64`) has no `order`. Hobb's rumours (`:37`) are the only subject in the lines I read that has it.
- **Each talk moves to the next line and wraps at the end (observed).** `DDTalker.cpp:393-394`: the line is `Cursors[Index] % Lines.Num()`, then the counter moves on by one. With 6 lines, talks 1–6 give lines 1–6, and the 7th talk gives line 1 again.
- **The counter starts at 0 for the shopkeeper (observed).** `Configure` (`DDTalker.cpp:150-157`) sets the start from `StartLine`. `DDSceneLayout.cpp:608` and `:898` pass 0 for everyone except bandits.
- **The counter isn't saved (observed). It probably resets on each return to town (inferred).** `Cursors` is a plain member of the talker (`DDTalker.h:104`) and is reset in `Configure`, `:186` and `:259`. I found no save code that keeps it. I did not check whether the town map reloads, and so respawns the talker, every time the hero comes back from the dungeon.
- **Small bug in the random branch (observed; not part of the question).** `LastRandom` starts at −1 (`:151`). On the first random pick, `RandRange(0, N-2)` is always ≥ −1, so it always gets bumped up by one. The first line of a random subject can therefore never be the first thing said. For Hobb's rumours, "Word is the bandits camp…" is never his first rumour. It's harmless, but it's real.
- **Working as it should (observed).** The chain narrative → critic → style → software caught a mismatch between the design's description and what the code does before anything reached the game. That is the review loop doing its job, at very low cost.

## Patterns
I think the proposal's author described the subject from the wrong neighbour (inferred). Hobb's subject, right above it in the file, is random. The shopkeeper's subject, which the author had read (`inputs_read` lists `npcs[id=shopkeeper]`), isn't. The format note even says "no new code is needed". So the author checked the format of the lines but not the behaviour of the subject. Two approvals passed over the words "random pool", probably because they were judging voice and style, not how the game plays the line.

## Questions I asked
- *What is the evidence?* The code itself, not the proposal's description. This answered the question outright.
- *What would change if we did this?* Adding `order: "random"` changes the behaviour of all six lines, not one. That breaks the brief's rule that the new line is the only difference.
- *Who benefits?* The player only hears the line if they talk to him six times in one stay. That makes the reset question above matter.

## Questions for the developer
- (For the team, under the lead's Dec 27 note.) Should the shopkeeper's small talk play in order, or at random? If random, that is a separate one-word change with its own review, not part of this test line.

## Proposals
- PROPOSAL A (my pick): leave out `order`. Correct `shop_line_test.json` so it says the line is "appended 6th in a fixed sequence, heard on the 6th talk" instead of "random pool". The copy then differs from the game's file by one line only, as the brief asks.
- PROPOSAL B: add `order: "random"`, recorded openly as a second change to behaviour, reviewed by Narrative and noted in the software report.
- PROPOSAL C (separate, small): start `LastRandom` so the first line can be picked on the first talk. That goes to the Software Engineer if anyone cares.
- None of these changes constraints or authority.

STATUS: done
OUTPUTS: none
ISSUES: (1) The wording "random pool" in `work/T008/design/shop_line_test.json` doesn't match the code; owner: Narrative Designer, routed by the Producer. (2) I haven't confirmed whether the talk counter resets each time the town loads; whoever does the next run on this piece should check whether the town map reloads on return from the dungeon. (3) The first-pick bug in the random branch (`DDTalker.cpp:151`, `:383-386`); owner: Software Engineer, low priority.
