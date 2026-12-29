I've checked the disputed claims in the source and read the producer check, the CTP's report and mission 2. Seven things are left to finish the demo, and three of them are new work.

## 1. What still has to be done

Leaving out what sw-small-gaps, sw-no-mana and sys-afflictions already cover:

- **Secret doors found by magic.** GDD: "found by searching or with magic". The smallest fix is a SecretDoor branch in `HandleMagicInteract`, plus an "M" prompt in `PromptFor` (DDDemoDirector.cpp:1468, 926). It should reuse the magic door check the store already has, and on success call `FindSecretDoor("magic")`. What the player sees: standing at e09's wall, they press M and the door appears.
- **Marks on the map for found traps and loot on the ground.** GDD: "Visible loot, chest, and trap indicators". The fix is two more mark kinds in DDMinimap.cpp, next to the chest mark at :382. It only reads whether a trap has been noticed and whether a loot pile exists. What the player sees: they notice a plate, open the map, and a trap mark is there.
- **Afflictions, once the Systems Designer has written the rules.** The smallest honest version is one timed "cannot act" status, set by one source. It blocks flee through `CanAct` (DDDemoCharacter.cpp:742-745), `HealAtHealer` clears it for gold, and it is written to the save. That one status makes both GDD rules true. The files are DDGameStore_World.cpp, DDDemoCharacter.cpp and the save code. What the player sees: the darts stun them, X says "cannot flee", and after paying the healer it is gone.
- **The way from the stairs to the descent, walked in the package.** This is the lead's own test: "Is there a clear path to the end room?" What the player sees: they go down the stairs, reach the boss, pay the toll and win.

## 2. Order and lanes

1. **Lane A, DDGameStore_World.cpp:** sw-small-gaps finishes first. Afflictions come after it, in the same lane and never side by side with it.
2. **Lane B, DDDemoDirector.cpp:** magic on the secret door. It can start now. It must not edit World.cpp: it calls the store, and it gets the secret-door XP only if the found-door path pays it. Check that once sw-small-gaps lands.
3. **Lane C, DDMinimap.cpp:** the map marks. They can start now.
4. **Last:** one build and one walk of the package. This walk is the path check, not a tour of every room.

## 3. What to leave off

- **e09 locked or stuck.** The GDD says secret doors "can be" plain, locked or stuck, so a plain one meets the rule.
- **The "gust trap unplaced" claim (mission 5).** It is wrong: traps.json:9-15 gives trap_02 a position. The game places traps by position, and the "no room" note only means the trap has no room id.
- **The "avoid still springs" bug.** It is not a broken rule. A resisted pit does no harm (DDGameStore_World.cpp:1715-1719), and stepping around the noticed plate is a real way to avoid it. The only leftover is a double XP award (trap_avoided plus trap_triggered). That is polish.
- **Polish:** the stale "not built" headers, the doc mismatch in DDChest.h, the old `needle_lock` name, and how many afflictions there are beyond one.

## 4. What is wrong or missing in the Producer's check

- **Item 6 is already fixed in the source.** DDGameStore_World.cpp:1724-1729 is marked sw-small-gaps, so it can come off the list.
- **Negotiation XP is filed as balancing, but part of it is a rule.** The GDD says the talking path is "meant to yield more XP than combat". If a group starting at threatening earns 20+30+40 = 90 on the way to allied, that is only level with the best kill (90) and never above it. This is my arithmetic from the producer's numbers. The fix is a change in rules.json, which is the Systems Designer's call under the team-decides note. Leaving it out keeps a GDD rule false.
- **Saving.** Nothing on the check asks whether new state survives a reload. The affliction flag has to be saved.
- **Every verdict is from reading the code.** That includes the boss at allied, the purse and AlertNearby. One walk of the package settles most of them.
- **The lead's door sentence is quoted backwards by half the CTP.** As written: "Does this door open?" is a real test, a run through every room is not, and "a clear path to the end room" is. The CTP's seven-row run through everything goes against what the lead said. The final test should be the path check.

**The question nobody has asked:** when the hero goes down the descent in the packaged game, what does the player see? Does the demo actually end, with a win screen or message, or does the map just load? The demo's whole win condition depends on that one moment, and none of the seven missions or the producer's check says it has been seen.

I read the source files cited above and nothing else. Nothing was run.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: does the win on the descent show in the package? Check it on the stairs-to-descent walk.
- Systems Designer (team decision): negotiation XP direction against kill XP in rules.json.
- Lane B owner: confirm that `FindSecretDoor("magic")` pays secret_found once sw-small-gaps lands.
- Afflictions builder: add the flag to save and load.