# Producer check of review #2's claims, December 27, 2026, 10:57 AM Eastern

Each claim that would mean work was looked up in the game's whole source, not only in the files the squads had. Read in the code; nothing here was run.

## Real gaps in a GDD rule

1. **Finding a secret door pays no XP.** `rules.json` holds `secret_found` (20); no code reads it. (`RollSecretDoor`, DDGameStore_World.cpp:1490-1508.)
2. **Chests ignore the gods' favour.** DDChest.cpp:425 uses the table's fixed `FavorMult` of 1.0. Monsters' drops already use `DDWatchers::LootBiasFor` (DDGameStore_Play.cpp:1129).
3. **A secret door cannot be found by magic.** The GDD says "found by searching or with magic", and the Help page says "M: magic for locks and secrets". `HandleMagicInteract` (DDDemoDirector.cpp:1468) handles the storeroom door only.
4. **Found traps and loot on the ground have no mark on the map.** Chests have one (DDMinimap.cpp:382). GDD: "Visible loot, chest, and trap indicators". A found plate does change its look, and the HUD has a prompt near it.
5. **Help does not name Z (rest in the dungeon) or X (flee).** `ui.help.keys`, words.json:194.
6. **A hero killed by a trap is still paid the XP for setting it off.** DDGameStore_World.cpp:1720-1722. Small.

7. **The game has no afflictions.** GDD: "For gold, a healer instantly heals all afflictions", and fleeing fails "if the adventurer cannot act, for example when paralyzed or stunned". Nothing in the game poisons, stuns or paralyzes (comments at DDGameStore_World.cpp:766 and DDDemoCharacter.cpp:740). The healer restores lost HP only. How large this should be for the demo is open.
8. **The key line at the top of the screen** names no F (search), M, Z or X (seen in the packaged game's picture).

## Already in work or mended

- A spell with too little mana says nothing: `sw-no-mana`. The level-1 mana of Warrior and Thief: mended by the Systems Designer.
- The purse that came back: mended earlier (`IsPurseTaken`).

## Wrong claims: no work

- The boss does attack on sight at hostile (DDSceneCreature.cpp:612-621). An allied hero goes down free: the descent itself asks `BossRoute` (DDDemoDirector.cpp:1245).
- The gods' favour does reach drops, haggling, negotiating and searching.
- All three trap kinds are in traps.json, which the game places from. The map file's `needle_lock` is only an older name there.
- Bandits near a struck bandit turn on the hero at once (`AlertNearby`), and the crew as a whole judges it at night, as the GDD says.
- A kill pays its XP (`ResolveMonsterKill`). Skill points can be spent (DDMenuPack.cpp:263). The death page offers a new character when nobody else is alive (DDMenuShop.cpp:893).
- The chest, spell and combat files say "not built" in their first lines. Those lines are old; the package was built from them and runs.
- A night at the inn heals fully: the lead's own change of December 23.

- Town: Hobb's coin, rumours and god lines, the Figure's rare reward (one in ten) and the way into the dungeon are all wired in.

## For balancing, not for this list

Negotiation XP: the steps to allied pay 10, 20, 30 and 40 for each group, once, against 25 to 90 for a kill. The GDD wants the talking path to pay more and leaves the numbers to balancing.
