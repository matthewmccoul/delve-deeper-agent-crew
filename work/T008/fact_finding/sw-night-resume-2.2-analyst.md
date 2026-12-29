**Short answer:** No. Leave the label alone for now. The worry behind the question is fair, but the wrong reader it imagines would be looking in the wrong place. The real door record is somewhere else, and it's already correct. That record has one small gap worth checking, which I explain below. I read the code only; nothing was run.

## Summary
Every route that opens the E08 door through the floor-door system (a pick, a break, a spell or a key) gets the label "pick_lock". That comes from one hard-coded line, `DDDemoDirector.cpp:1180`. But the game doesn't use that label for XP or deeds. Those are already written correctly, with the true method, by `UDDGameStore::AttemptDoor` (`DDGameStore_World.cpp:1076–1213`). It gives XP as `door_picked` / `door_broken` / `door_magic` (a key gives none) and records the deed as `door:<method>` for all four. So the label is a second, older record that belongs to the puzzle. The useful question isn't "which label should the key get?" It's **"which record should a later rule read?"** My answer is the store's, never the puzzle's label.

## What I found
- **Where the label goes.** `Puzzle->OpenOther(route)` sets the puzzle's opened-via field (`puzzle.cpp:233`). It is passed to `HandleDoorOpened` (`DDDemoDirector.cpp:1426`), saved with the puzzle state (`puzzle.cpp:265`), and checked against `other_routes` when a save loads (`puzzle.cpp:317`). Those routes are `["magic_key","pick_lock","break"]` (`storeroom_puzzle.json:16`).
- **Who reads it today.** Only these places:
  - `HandleDoorOpened`, which only checks whether it is anything other than "puzzle" (line 1446).
  - The debug readout, "open (via %s)" (line 1577).
  - Two tests: `smoke_test.py:94` and `doors_checks_test.py:172`.
  
  The engineer's "nothing reads it today" is true for game rules.
- **The hard-coded spot.** `TickDoors` (line 1180) sees that E08 is open and always passes `"pick_lock"`, because by then it can't tell how the door was opened. The direct paths do pass the right label: Q gives pick_lock, E gives break (line 1376), and M gives `"magic_key"` (line 1468). So the magic key already has its own label. It's lost only when the key is used through the floor-door path.
- **No label for a spell.** A door spell has no puzzle label at all. `other_routes` has no "magic". If anyone passed the true method, a spell would need a new route added to the JSON first, or loading the save would fail the check.
- **A gap in the real record (worth checking).** The M-key path (`HandleMagicInteract`, lines 1453–1469) removes `con_key` directly and opens the puzzle. It never calls `AttemptDoor`. So a key used that way gives **no `door:key` deed and no door log line**. `HandleDoorOpened` still marks the door open (line 1444). I don't know whether M is still bound for players, or whether the Q/E storeroom branch (line 1376) can still be reached. Q there also skips the Thief-only check that `StartPick` applies (line 1160). Someone should confirm both.

## Patterns
This is the second time a stand-in from an earlier task (the T003 puzzle routes, CD-122) has lived on beside the newer door system (sw-doors, T007), with two records describing one event. I'm inferring that from the code comments. When two records exist, a later author picks whichever they find first. That's how the label would end up "read wrong".

## Questions I asked
- *Who benefits from changing the label?* No current reader. A future rule writer would, but only if they read the label rather than the deed.
- *What would happen if we did nothing?* Nothing changes for players. The risk is a later rule built on the wrong record. A one-line code comment covers that.
- *Is there a better source already?* Yes: the deed and XP written by `AttemptDoor`.

## Proposals
- **PROPOSAL A (my pick, cheapest, fits the "GDD elements first" note):**
  - Leave the label as it is.
  - Add a comment at line 1180 saying it is only a puzzle-bypass flag, and that XP and deed rules must read the store's `door:<method>` deed.
  - In the next brief, say plainly: "deed and XP rules read `AttemptDoor`, never `GetOpenedVia`."
- **PROPOSAL B (if the label must be true):**
  - Have the store remember each door's last opening method.
  - Map it in `TickDoors`: pick → pick_lock, break → break, key → magic_key, magic → a new "magic" route.
  - Add "magic" to `other_routes` and to `opened_via_values`.
  
  That's more work for no player-visible gain.
- **PROPOSAL C (separate from the label, and more important):**
  - Send the M-key path through `AttemptDoor(..., "key")` so the key's deed is recorded.
  - Or confirm M is no longer bound for players and retire that branch.
  - Do the same check on the Q/E storeroom branch (line 1376).

None of these changes constraints or authority.

## What nobody could find out
Whether the M key and the Q/E storeroom branch can still be reached in the current build: I read the code but didn't trace the input bindings. Whether any planned XP or deed rule names opened_via: none in the code does.

STATUS: done
OUTPUTS: none
ISSUES: (1) Software Engineer: add the comment at `DDDemoDirector.cpp:1180` (Proposal A). (2) Software Engineer / QA: check whether the M-key path (`HandleMagicInteract`) can be reached, and whether it records a key deed. Check the same for the Q/E storeroom branch at line 1376, which skips the Thief-only pick check. (3) Systems Designer: confirm that deed and XP rules read the store's `door:<method>` deed.
