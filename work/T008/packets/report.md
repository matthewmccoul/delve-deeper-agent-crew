# T008, the full demo: final report

December 27, 2026, 1:43 PM Eastern

## What was done

Every row of `demo_done_list.md` is ticked: the first review's list (row 21, winning by hand, was taken off on the lead's word) and the twelve items of Demo_Homestretch_review #2. Each row names the job and what was seen.

The demo is packaged for PC: `C:\src\a8_package\out\Windows\DelveDeeperTest.exe`, a Shipping build made December 27, 2026, about 1:35 PM Eastern.

## What was run in this package

- The file list holds both maps, the town and the dungeon.
- A hero saved outside the mine walked in and stood in the dungeon (1:38 PM).
- A game saved at the descent was loaded, E was pressed, and the win page showed (1:40 PM).
- A new game: hero made on the creation page, start in the town with 20 gold, and the menu pages opened (1:42 PM).

Pictures: `C:\src\a8_package\shots\`, mine_1 to mine_3, win_1 to win_4, play_1 to play_8.

Everything else on the list was tested in the Unreal editor and not again in the package.

## Known limits

- The seven judges (three townspeople, three gods, the bandits) are scored by a simple stand-in. The live AI model is NOT RUN: it needs the lead's key.
- One hero going from a new game to the win in one sitting: NOT RUN. The parts were seen separately.
- Not measured: how much more a chest gives at high favour over many openings.
- Not settled: whether loading a game clears a stun. The longest stun is three seconds.
- After a reload, a hero who rested in the dungeon is saved one metre too high (read in the code).
- The game stands still for about a second when the town loads.
- Left as polish: the pale hands, the large arrow on the map, one location line that runs past its box, a few odd message lines.
- The Debug Notes box is on the screen in the dungeon. It is the lead's, so it was left alone.

## Decisions needed

None of these holds up the demo.

- The key for the live AI judges.
- Placeholders: 73 models and textures are still marked as placeholders. For each: approve a real asset, keep the placeholder, or leave it open. They are: T004-place-drum, T004-torch-wall-r4, T004-torch-wall-r5, T004-flame-r7, T004-torch-fresh, T004-torch-simple, T004-torch-simple-r2, T005-torch-simple-r3, T006-door_plain, T006-descent_stairs, T006-seer, T006-door_locked, T006-door_stuck, T006-ore_lift, T006-furnace, T006-carving, T006-control_lever, T006-purse, T006-storeroom_seal, T006-door_secret, T006-door_town, T006-door_frame, T006-bandit, T006-bandit_boss, T006-mysterious-figure, mon_1, mon_2, mon_3, T006-shopkeeper, T006-healer, T006-innkeeper, hobb, T006-terrain, T006-bld_shop, T006-bld_inn, T006-bld_healer, T006-bld_seer, T006-bld_hall, T006-house_a, T006-house_b, T006-house_c, T006-ore_shed, T006-town_gate, T006-mine_entrance, T006-pine_a, T006-pine_b, T006-rock_a, T006-rock_b, T006-well, T006-sewer_drain, T006-cart, T006-barrel, T006-crate, T006-fence, T006-signpost, T006-lamp_post, T006-market_stall, T006-mine_cart, T006-ore_pile, T006-rubble, T006-support_beam, T006-bunk, T006-table, T006-bench, T006-shelf, T006-desk, mine_entrance_r3, mine_entrance_r2_old, rock_town_texture, mysterious_figure_arms, mysterious_figure_clean_lining, T006-torch_hand, T006-torch_barrel.

## In plain words

The demo is finished by the list we agreed on. You can start it, make a hero, walk around the town, go down into the mine, get past the bandit boss and win. It is rough in places, and most of the models are stand-ins.

Two things to know. The gods and townspeople are judged by simple rules for now, because the live AI needs a key from you. And nobody has yet played one hero from start to finish in one sitting, so that first full play is yours.
