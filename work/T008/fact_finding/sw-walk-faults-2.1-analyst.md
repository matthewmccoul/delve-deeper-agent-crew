The body is already found where the hero fell. Fault 3 is a data fix, not a rule change, so nobody needs to rule on it before it's built. But the fix as briefed has a side effect on dropped items that the next run needs to check.

version 1 · task T008 · author: Development Systems Analyst (inquiry T008-inquiry-systems-sw-walk-faults-2-1) · inputs read: `work/T008/briefs/T008-sw-walk-faults-2.md`, `work/T008/software_report_sw-walk-faults-2.md`, GDD "Death and Persistent World State" and "Loot", and the code named below · evidence: STATIC (I read the code; I built and ran nothing)

## Summary
The spot ID saved at death is only a label. No game rule reads it: the code places the body, the seer hints at it, and Wait and Switch fetch it all from the saved world position and place (town or dungeon), and those are already correct. So writing the real room into it is a data fix. The GDD says the gear stays with the body but never names a spot, and the code already puts the body where the hero fell. The part that needs care is elsewhere. The same field also decides which loose piles are shown in a room, so updating it on every room change could make items the player dropped vanish once they walk out of the room.

## What I noticed
- **Who reads the body's spot ID.** `ApplyDeath` (`DDGameStore_World.cpp:115-133`) copies the hero's place, spot ID and position onto the body. After that:
  - The body is placed from its place and position (`DDBodies.cpp:333-378`).
  - The seer's body hint uses the position (`DDSeer.cpp:594-602`).
  - The Wait delay is `WaitDays(Rng)` and does not use the spot (`DDGameStore_World.cpp:502`).
  - Bringing the body home sets the place only (`:581-583`).
  - The body's spot ID is read only by the death log line (`:133`) and save/load (`DDGameStore.cpp:435, 449`).
  
  So "town hall as the spot" is a wrong label in the log and the save file. The body in the mine is not misplaced. That is observed; it needs no test run.
- **Why the label is wrong.** The engineer already found this, and I confirmed it: the spot is set once at creation to `adventurers_hall` (`DDGameStore_Play.cpp:19, 208`), and every later move passes the old value back in (`DDDemoGameMode.cpp:401`, `DDSceneCarry.cpp:45`). The type's own comment says the field is meant to be "the spawn or spot the character stands at" (`DDGameTypes.h:466`). Keeping it current is what the field was designed for, not a new rule.
- **The side effect: dropped items.** Putting an item down from the pack makes a pile under the hero's current spot ID (`DDGameStore_Play.cpp:816, 831`). The loot code shows a pile when its spot is in this level's set: the monster spots plus the hero's current spot when the hero is in the dungeon (`DDLoot.cpp:4-6`).
  - Today every hero's spot is `adventurers_hall`, so all dropped piles share that one label. They show for any hero who is in the dungeon. That accidentally works.
  - After the fix, a pile dropped in room X is labelled X. Unless a room ID ever matches a monster spot ID, it would only be in the set while the hero's current spot is X. Walking out could hide it, and when piles are placed again it might not come back.
  
  This is inferred from the code. I didn't trace when piles are placed again.
- **Monster loot is safe.** Loot from kills is labelled with the monster's own spot (`DDGameStore_Play.cpp:1013, 1029`), which is always in the set, so the fix doesn't touch it.

## Questions I asked
- **"What purpose does this serve?"** Nothing in the death rules reads the body's spot ID. The field matters for the item-drop path, not for death.
- **"Are there effects downstream we haven't considered?"** Yes, the dropped-pile visibility described above. Nobody had raised it.
- **"Is this a decision that needs a decider?"** No. Stopping fault 3 to wait for a yes/no ruling is the "deciding on decisions" stall the crew is warned about.

## Questions for the developer
- None are needed for fault 3. If you want the body's spot to drive something later, such as the seer naming the room, that would be a design choice.

## Proposals
- **PROPOSAL (no change to constraints or authority):** Treat fault 3 as a data fix and build it next run, without waiting for a ruling. Two ways to build it:
  - **(a)** Write the current room ID (`NodeIdAt` → room, as in `DDAmbush.cpp:183, 254`) through `MoveCharacter` on each room change, and also make dropped-item piles belong to the place rather than the room. For example, pass the dungeon's spot set to `DDLoot`, or label dropped piles with a fixed "dungeon floor" spot.
  - **(b)** Narrower: only at death, work out the room from the hero's position and write it onto the body's spot ID. Leave the hero's spot alone. This fixes the label and doesn't touch dropped items, but the hero's spot stays stale.
  
  Either way, the next run's test should drop an item in one room, walk to another room and back, and check the pile is still there.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer / Software Engineer (next run on whole-game): fault 3 needs no rule decision; the body is already placed by position. Choose (a) or (b) above, and test that a dropped pile is still there after leaving the room, because `DDLoot.cpp` shows piles by spot ID.
- Systems Designer: optional. Only if you want the body's spot to be used later (seer naming rooms); that is design, not this fix.
