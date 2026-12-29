# Thoughts: are the proposed hint names acceptable, or should the Narrative Designer write them?

version 1 · task T008 · piece: negotiate · author role: development-systems-analyst (one-question helper run)
Inputs read: `work/T008/briefs/T008-inquiry-systems-sw-monster-talk-4.md`, `work/T008/briefs/T008-sw-monster-talk.md`, the end of the sw-monster-talk reply log (grep only), `work/T008/software_report_sw-monster-talk.md`, `work/T008/design/monster_lines.json` lines 1–60 and its three `dungeon_yes` lines, `DDTalk.cpp` 510–559, `DDSeer.cpp` 540–619, `DDTalker.cpp` 487–489.
Evidence: STATIC (I only read the files; nothing was built or run).

## Summary
The names are fine as a stand-in and should go in now. The engineer can write them. The Narrative Designer doesn't need to write them first, but should look them over in the next lines pass. Asking for that pass first would stall a piece that has already been blocked twice on Dec 25 and again today, for words that fill one blank. The real risk is elsewhere. The monster's "Ask about the dungeon" draws from the seer's whole list of things, and that list includes the hero's standing with a god and with the bandits. A standing has no place, so it gives no direction or distance. A monster could then say "*'a standing. . . Stone says.'*", and the GDD only promises "information about the dungeon" here. That list needs a filter more than the names need a writer.

## What I noticed
- **The ask.** The proposed names are hidden → "a hidden spot", boss → "the boss's descent", body → "a body", ore_lift → "the ore lift", chest → "a chest", monster → "a creature", standings → "a standing" / "the bandits" (`software_report_sw-monster-talk.md:48`). Today the raw id is shown: `DDTalker.cpp:489` prints `Did.HintId` straight into "They say: %s is %s, %s." (observed)
- **Where the hints come from.** `DDTalk.cpp:541` uses the seer's own list (`DDSeer::Pool`). That list adds a god standing and a bandit standing for every hero (`DDSeer.cpp:575–590`), and those have no place (`DDSeer.cpp:612–615`). So when a monster picks one, `{direction}` and `{distance}` come back empty (observed). The design says the hint is "one authored hint (room, monster area or secret door)" (`talk-rules.md:58`, `talk_rules.json:113`). Body and chest are not in that list either. Whether they belong is a call for the Systems Designer.
- **How the blank is used.** The three monster lines are:
  - crawler: "drags a feeler through the dust: {hint_thing}, {direction}, {distance}"
  - golem: "'{hint_thing}. {direction}. {distance}. Stone says.'"
  - wraith: "'{hint_thing}... {direction}... {distance}.'"

  (`monster_lines.json:73,121,169`). In the golem line the blank starts a sentence, so "a hidden spot" would show in lower case. Names with no "a" or "the" read well in all three: "Hidden spot. North. Near. Stone says." (observed; which wording is better is my inference)
- **Names that say almost nothing.** "a creature" and "a body" are vaguer than the game can be. The game knows which monster it is (mon_1..3 have names in `monster_lines.json`, e.g. "Cave crawler") and whose body it is (`Body.CharacterId`). (inference: "Ore golem, east, far" is more use to the player than "a creature")
- **What works.** The lines file already defines the blank: "{hint_thing}: what the hint points at (Did.HintId display text)" (`monster_lines.json:35`). It also has a fallback rule: a blank with no value drops its sentence (line 24). So the slot was planned; only the name list is missing.

## Patterns
This piece keeps ending with "the room ran out". The software report says the room ran out before most of the work (`software_report_sw-monster-talk.md:44`), and two Dec 25 runs stopped with no reply. A naming question sent back to another role would add one more pass for a small thing. My inference is that every hand-off on this piece costs a whole run, so small wording questions should go into the build with a label, not into a queue.

## Questions I asked
- *Who is this for?* The player. They need a noun they can read, and only a writer can polish one. The engineer's draft reads clearly, so it is good enough to start with.
- *What would happen if we left it as it is?* Raw ids reach the screen, and standings can produce broken lines. The second problem is worse than the first.
- *Is there a better way?* Yes. Filter the list and drop the articles, and these names can ship.
- I did not read the critical-thinking question file this run, to keep the run small.

## What I looked into
I had no helpers and did no web search; the records were enough for this. A sister inquiry (`inquiry-systems-sw-monster-talk-1`) was still running and I did not read it.

## Proposals
- **PROPOSAL 1 (team decision, no constraint change).** Use the engineer's names now as the in-code stand-in, written without "a" or "the" so every line reads well: Hidden spot, Boss's descent, Ore lift, Chest. For a monster, use the creature's name from `monster_lines.json` `groups[<kind>].name`, not "a creature". For a body, use "<hero name>'s body", falling back to "A body". Mark them as PROPOSAL in the code or the data, and add a `hint_names` block to `monster_lines.json` in the Narrative Designer's next pass, so wording changes later are data edits.
  - Alternative A: send the names to the Narrative Designer first. This costs a run and blocks the build.
  - Alternative B: keep the articles and capitalise the first letter when the blank starts a sentence. This means more code.
- **PROPOSAL 2 (Systems Designer to confirm).** In `TalkDo` AskDungeon (`DDTalk.cpp:541`), keep only things that have a place (`bHasPlace`). That drops god_standing and faction_standing. Then the "standings" names aren't needed for monsters at all. Whether a monster may point at a body or a chest is the Systems Designer's call, since the rules list only a room, a monster area or a secret door.

STATUS: done
OUTPUTS: none
ISSUES:
- Next sw-monster-talk engineer: build with the PROPOSAL 1 names and the PROPOSAL 2 filter.
- Systems Designer: confirm which kinds a monster may point at with "Ask about the dungeon" (`talk-rules.md:58` says room, monster area or secret door; the code also sends chest, body, boss, ore lift and standings).
- Narrative Designer: add a `hint_names` block to `monster_lines.json` in the next lines pass; this does not block the build.
