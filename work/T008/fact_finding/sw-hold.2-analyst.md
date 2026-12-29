# Should a calm talk end the fight? (T008, piece: fights)

version: 1 · task: T008-inquiry-systems-sw-hold-2 · author role: development-systems-analyst
inputs read: the inquiry brief; `work/T008/briefs/T008-sw-hold.md`; the closing part of the sw-hold reply (`agent_design/tests/logs/T008-sw-hold__20261227T073844Z.json`, grep only); `work/T008/design/flee-rules.md`; `work/T008/design/talk-rules_v3.md` §1–4; the game code: `DDSceneCreature.h/.cpp`, `DDTalker.cpp` (lines 182–289 and 428–510), `DDDemoCharacter.cpp` (lines 457–523).
evidence: STATIC (I read the code and the design files). I ran nothing in Unreal and started no helpers. This run could not write files, so it has no inquiry briefs.

## Summary
In today's build, the case the engineer describes can't happen yet. A creature that is hunting the hero won't talk at all (`DDTalker.cpp:192` hides the prompt, `:437` refuses the talk). So a liked gift can only be given to a creature that isn't in the fight. The problem shows up as soon as anyone opens talk during a fight, which `flee-rules.md` §1 says must happen. At that point `bTalkStopped` gets set but does nothing, because the creature only reads it in its wandering branch (`DDSceneCreature.cpp:566–655`). The sw-hold reply asks two things: who is right about the talk gate, and what a calm talk should do. They are one question, and the design files already answer both. Talk works in a fight, and a liked gift at hostile should take that one creature out of the fight. The cheapest way is to send it home with the `StartReturn()` call that already exists (it is exposed as `SendHome()`). The best open question is what counts as "the first blow".

## What I noticed
- **The design already says yes (observed).** `flee-rules.md:23`, end rule 1: the fight ends when no creature is in it, including when one is "calmed by talk". `flee-rules.md:19` lists talking as allowed during a fight. `talk-rules_v3.md:42` says "The hero throws it down. A liked gift … stops that creature for this encounter". "Throws it down" describes a creature already coming at the hero, so this rule was written for a hunting creature.
- **The code blocks it twice (observed).** `GetPrompt` returns nothing while the creature `IsHunting()` (`DDTalker.cpp:192`), and `MonsterTalk` answers "It is already coming for you." (`:437`). The comment at `:188` ("Dead or already hunting: nothing to say") is older than the Dec 27 flee rules. The newer team decision should win.
- **The "first blow" rule is already handled separately (observed).** `DDTalker.cpp:446` refuses gifts when `WasStruck()`. So if the blanket `IsHunting` gate is removed, gifts are still refused after a blow, as `talk-rules_v3.md:43` asks.
- **Why `bTalkStopped` does nothing in a fight (observed).** It is read only at `DDSceneCreature.cpp:588` and `:597`, inside `if (bWandering)`. A creature in Notice, Chase, WindUp or Strike goes straight to `TickFight` and never looks at it.
- **What "out of the fight" means here (observed).** `IsHunting()` is true for Notice, Chase, WindUp and Strike (`DDSceneCreature.h:48`). Return is not one of those. So `StartReturn()` ends that creature's part in the fight right away, and `UpdateFight` (`DDDemoCharacter.cpp:477–491`) prints "The fight is over." once no other creature is hunting. When it gets home, Return clears `bAlerted` and calls `StartStand()` (`:752–757`). After that, `bTalkStopped` keeps it peaceful (standing Ready) while the hero is in sight, and the flag clears once the hero leaves its sight (`:571–574`).
- **A small bug next to this (inferred).** `TakeBlow` (`DDSceneCreature.cpp:120–152`) never clears `bTalkStopped`. If the hero strikes a calmed creature, it fights (the `bAlerted` check comes first). But after it walks home it still has `bTalkStopped`, so it stands peacefully in front of the hero who just hit it. Under `talk-rules_v3.md:43` a blow should end the stop.

## Questions I asked
- *Is this one problem or two?* One. The talk gate and the calm state are the same fix. Fixing only the state changes nothing a player can see while the gate stays shut. Opening only the gate gives gifts that "work" but leave the creature attacking.
- *Is there already documentation on this?* Yes: `flee-rules.md` §1 rule 1, its "Open" line at `:59`, and `talk-rules_v3.md:42`. Nobody needs to decide anything new about what should happen. It is a gap between the design and the code.
- *Are we reinventing the wheel?* We don't need to. `SendHome()` / `StartReturn()` is already used by the no-reach fail-safe, and the flee build (sw-flee, running) will use it too.
- I did not open `critical-thinking-questions.md` this run, to keep the reply short. The questions above are the ones I used.

## Questions for the team (decisions are theirs, per the temp note lead-team-decides)
1. **What counts as "the first blow"?** The code treats it as `bAlerted`, which is set by the hero's blow, by a blow landing near the creature (`AlertNearby`, `:215`), or by a rest ambush (`StartAmbush`, `.h:66`). A blow from the creature to the hero doesn't count. That means ambushers can never be calmed with a gift, and neither can bystanders alerted by the hero hitting their neighbour. Is that what the team wants?
2. Does a successful *peace* talk (at threatening or better, during a fight started by the hero's blow) also calm the creature? The rule says only "calmed by talk". `talk-rules_v3.md` defines no calm effect for peace. Today only the liked gift at hostile has one.
3. Does the gift stop only that one creature (as written, "stops that creature") while the rest of its group keeps fighting? The rule says yes. The team should confirm that this is what it wants in play.

## Proposals
**PROPOSAL 1 (inside the team's authority; doesn't change constraints):** in `ADDTalker::MonsterTalk`, remove the `IsHunting()` refusal at `:437`, and in `GetPrompt` remove `IsHunting()` from the test at `:192`. Keep the `IsDead()` checks and the `WasStruck()` gift check at `:446`. Then, where `StopForTalk()` is called (`:482`), also send that creature home. Either make `StopForTalk()` call `StartReturn()` whenever `IsHunting()` is true, or call `Me->SendHome()` right after it.
- Alternative A: set the creature straight into `StartReady()` where it stands, so it lowers its weapon on the spot. This looks better, but it puts a peaceful creature in the Stand state away from home, and nothing in the wander code (`HomeLimitCm`) has been tested from there.
- Alternative B: leave the code as it is and change the rule. That contradicts `flee-rules.md` §1, and a hostile monster could then never be calmed once it has seen the hero, so it isn't advised.

**PROPOSAL 2 (small):** set `bTalkStopped = false` in `TakeBlow`, so a blow ends the stop (`talk-rules_v3.md:43`).

**Test for QA (fits the flee-rules list):** let a hostile crawler notice you by sight without striking it, then give it a liked gift (a potion) while it chases you. Expected: it turns and walks home, and the log says "The fight is over." if it was alone. WASD works again. Then strike it: the fight starts again, and once it gets home it is hostile again, not Ready.

STATUS: done
OUTPUTS: none
ISSUES:
- The calm-talk fix (Proposals 1 and 2) is for the next fights brief. Owners: Producer, then the Software Engineer. It touches `DDTalker.cpp` and `DDSceneCreature.h/.cpp`, and sw-flee may be editing the same creature code right now, so the two builds should go one after the other.
- Owner: the Systems Designer. What counts as "the first blow" (ambush and nearby-alert cases), and whether a peace talk also calms, are team decisions. They should go in a `work/T008/design/decisions-*.md` or in `talk-rules` v4.
- This is a static reading only. It hasn't been run in Unreal, so QA should run the test above after the build.
