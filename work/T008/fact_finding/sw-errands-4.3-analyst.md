# Analyst reply: is it safe for every character to share the "hero" quest record? (T008, piece: watchers)

Version 1 · task T008 · author: Development Systems Analyst (inquiry run, read-only, no files written) · evidence: STATIC (I read the code; nothing was run)

Inputs read: the inquiry brief; `work/T008/design/decisions-errands.md`; `DDGameStore_Errand.cpp`; `DDTownFigure.cpp` lines 55–189; `DDDemoDirector.cpp` (the lines that call the quest); the plugin's `DDQuestComponent.h`; `DDSceneCarry.cpp`; the quest-text and character-id code in `DDGameStore.cpp` and `DDGameStore_Play.cpp`; the GDD sections "Death and Persistent World State" and "Watchers and Town Characters". I did not read the full reply of sw-errands-4.

## Summary
It isn't safe, and the fix is small. The quest record is saved once per world, so a second character shares the first character's Mysterious Figure ore-lift task, and every later round of it. That breaks the GDD rule that each character has its own relationship with the Figure, and it can make a Switch character skip the ore lift entirely. The cheapest fix: the world's first character keeps the key `hero`, and every other character uses its own id. Old saves then need no conversion. The open question is whether to do it now or log it, because the demo's main path uses one character.

## What I noticed
- **The quest record is per world, not per character (observed).** The core has a single save text for all quest records (`Quest->SaveStateText()`). It is stored once per world as `Game.QuestText` (`DDGameTypes.h:626`, `DDGameStore.cpp:756/813`) and moved between town and dungeon in `DDSceneCarry.cpp:66,132`. The record is looked up by a text key, and the key for round 0 is the fixed word `hero` (`DDGameStore_Errand.cpp:54,189-198`). It does not change with the character.
- **The core was built to hold one record per character (observed).** Every call in `DDQuestComponent.h` takes `const FString& Character` as the key. The `hero#r1` keys already work, which shows the core takes any text key. Changing the key means no change to the core or the plugin.
- **What a second character sees (inferred by reading the code, not run).** A new character starts on the ore-lift step (`Errand.Kind == 2`, decision 2).
  - **Character A finished the ore lift.** Then `GetRecord("hero")` says `completed`, and the migration at `DDTownFigure.cpp:149-152` runs. Character B skips its own ore lift and goes straight to the slay errand, a day early (`ReadyDay = Day-1`). Decision 8 says this too.
  - **A's ore lift is still running (`active` or `observed…`).** B is offered "Report what you saw" (`DDTownFigure.cpp:132-135`) and can turn in A's observation. When B walks onto the node in the dungeon, it moves A's record forward (`DDDemoDirector.cpp:1731`).
  - **A is in round 1 or later.** The `hero#r<k>` records are shared in the same way, so the problem doesn't end after round 0.
  - **Nothing crashes and no data is lost.** The harm is wrong state and the wrong errand order for B. The deeds still go to the right character, because errand state is kept per character on `FDDCharacter::Errand`.
- **The GDD is clear on this (observed).** "Relationships with gods, NPCs, the faction, and monster groups are held separately for each character in a world." Only map discovery and encounter rates are shared. The Figure's tasks are part of his relationship with a character, so sharing them goes against the GDD.
- **Character ids are short and stable (observed).** They are `c1`, `c2`, … (`DDGameStore_Play.cpp:184`, `NextCharacterNumber`), so they work as quest keys.
- **The errand layer itself is sound (observed).** Its state is already per character. Only the key into the core is shared. That makes the fault narrow: one helper and one constant.

## Patterns
This is one record kept by two systems that keep data in different ways. The errand layer stores per character, the core stores per world, and the key is the only thing joining them. Decision 8 calls it "pre-existing, not changed here", so the problem was handed on to the next piece instead of fixed. That was reasonable for one job's scope. It does mean the next piece must name the fix or it will drift. (Inferred.)

## Questions I asked
- **Who is harmed?** Only a player who uses Switch, or creates a second character, in a world where the Figure's task has already started. The GDD makes Switch part of how death recovery works, so this will come up in a demo that plays as the GDD describes.
- **What is the cheapest fix that keeps old saves working?** See the proposal below.
- **Is there documentation for this already?** Yes: the GDD rule above, and the core's own parameter name, `Character`.

## What I looked into
I used no helpers and no web searches. The code answered the question.

## Questions for the developer
- No decision from you is needed. This sits inside "Relationships … held separately for each character", which the GDD has already approved.

## Proposals
**PROPOSAL (the team's choice, no change to constraints or authority): key the ore lift by character, with the first character keeping `hero`.**
- In `UDDGameStore::ErrandOreLiftKey(Id)`, set `Base = (Id == Game.Characters[0].Id) ? "hero" : Id`. Return `Base` for round 0 and `Base#r<round>` after that.
- The first character keeps every record already in old saves, so nothing has to be converted. Character `c2` and later start clean, `not_offered`, and the migration rule (decision 5) then only fires for the right character.
- The changes are one function, plus a check that `DDTownFigure.cpp:506` and `DDDemoDirector.cpp:39` both still go through the helper. They do today.
- The debug line at `DDDemoDirector.cpp:1580` still reads the plain `Hero` constant. It is a debug note, so it doesn't count, but it will show the first character's state.

Alternatives:
- (a) Use the character id for every character and convert the `hero` record to `c1` on load. This is cleaner, but it means editing the core's save text, which carries more risk.
- (b) Keep the record shared for the demo and write down that Switch characters skip or inherit the Figure's task. This is the cheapest, but it goes against the GDD rule and makes the Switch path feel wrong.

I recommend the first-character proposal: it is one function, it keeps old saves and it follows the GDD.

A test worth running, because a single-character test won't show this:
1. Character A finishes the ore lift.
2. Create character B.
3. Check that the Figure offers B the ore lift, and that A is still on its slay errand.

STATUS: done
OUTPUTS: none
ISSUES: Software engineer, next errands brief: apply the key change above, or record alternative (b) as a known gap in `decisions-errands.md` item 8. Producer: put this answer into that brief. Nothing here needs the user's approval.
