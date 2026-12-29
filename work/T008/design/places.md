# T008 places: traps, locks, secrets and the Storeroom puzzle
version 0.1 | task T008-world-floor | author: development-world-designer | status: PROPOSAL (nothing here is approved) | inputs read: work/T008/briefs/T008-world-floor.md, floor1_map_16.json, dungeon_layout.json, hidden.json, traps.json, chests.json, storeroom_puzzle.json, rules.json (doors, search), work/T007/design/places.md | evidence: STATIC (placements read from data) + EXECUTED for the route checks (work/T008/tests/floor_check.log; script work/T008/tests/floor_check.py; result PASS)

Units: cm, pos [x,y,z]. Grid rule: cell (col,row) centre = (col*800, row*800). Full floor data and every lock: work/T008/design/floor.json.

## 1. Routes, town to descent (EXECUTED route check)
- **Spine (no lock, no secret, no roll, no key):** town_entrance [5600,0] → entry_hall (e02) → collapsed_gallery (e04) → ore_lift (e10) → barracks (e11) → toll_hall (e12) → boss_room (e14) → descent (e15). Every class can walk it with and without a key. The boss toll is the only gate on it (GDD rule; amount TBD).
- **Off-spine:** storeroom (e08 locked, opened by the puzzle or a key or break), new_room (e09 secret), hidden_cache (e13 stuck), and the north-east, west and south corridors. None of these is on the spine. Check results: Warrior, Thief and Mage each reach the descent with no key and with a magic key (PASS). No lock is needed on any route.

## 2. The two new traps (kinds other than the existing gust trap)
Existing: trap_02 gust at [8775,4025,0] (traps.json). Map slots already reserved: trap_pit (collapsed_gallery) and trap_dart (slag_passage). These two are the new placements. trap_store (needle_lock, storeroom) stays a map placeholder: it is a trapped chest in the storeroom, effects TBD, not placed here.

### trap_pit (second trap) — collapsed_gallery, on the spine
Room footprint at grid (8,2): x 6050-6750, y 1250-1950. Rubble piece at [6600,1600]; figures at [6150,1850] and [6200,1600] (enc_gallery_1).
```json
{"id": "trap_pit_01", "type": "pit", "pos": [6500, 1400, 0], "yaw": 0,
 "plate_cm": [90, 90],
 "way_round_cells": [[6500, 1300, 0], [6500, 1500, 0]],
 "difficulty": {"notice": 3, "notice_r2": 0, "disarm": 3, "resist": 2},
 "status": "PROPOSAL (kind PROPOSAL; effects TBD by Systems Designer; numbers copied from trap_02 as placeholders)"}
```
- Way round: the spine walk from the entry door (e04 at [6000,1345]) to the south door (e10 at [6345,2000]) passes the pit on the west side at x 6050-6450. A player who walks that line never touches the plate.
- Found: by search (notice). Disarmed: disarm check. Triggered: the pit goes off. Avoiding it needs no roll.

### trap_dart (third trap) — slag_passage, off the spine
Corridor cell at grid (6,3), centre [4800,2400]. Ore pile at [5000,2400] (slag_passage_ore_pile_1).
```json
{"id": "trap_dart_01", "type": "dart_volley", "pos": [4650, 2400, 0], "yaw": 0,
 "plate_cm": [90, 90],
 "way_round_cells": [[4650, 2250, 0], [4650, 2550, 0]],
 "difficulty": {"notice": 3, "notice_r2": 0, "disarm": 3, "resist": 2},
 "status": "PROPOSAL (kind PROPOSAL; effects TBD by Systems Designer; numbers placeholders)"}
```
- Way round: the plate sits in the west half of the corridor; the player steps north or south of it. The ore pile at x 5000 is east of the plate and is not on the path.
- ASSUMPTION: the corridor footprint is 700 cm (x 4450-5150, y 2050-2750). World Designer to check in Unreal; STATIC.

Neither trap blocks any route. Both can be avoided by walking round them.

## 3. Locks and stuck doors
The floor already has 6 locked doors and 5 stuck doors, so none is added.

| Edge | Type | Joins | No-lockpick ways through | Note |
|---|---|---|---|---|
| e08 | locked | smelter_hall → storeroom | puzzle_storeroom (below), magic key, break | the only lock with a puzzle |
| e13 | stuck | hidden_cache → toll_hall | break | break only; never a key |
| e45 | locked | c_10_5 → c_10_6 | magic key, break (Mage spell_unlock as magic) | off spine |
| e48 | stuck | c_8_0 → c_9_0 | break | off spine |
| e74 | locked | c_8_8 → c_9_8 | magic key, break | off spine |
| e80 | stuck | c_1_9 → c_0_9 | break | off spine |
| e88 | locked | c_1_5 → c_1_6 | magic key, break | off spine |
| e135 | locked | c_10_0 → c_11_0 | magic key, break | off spine |
| e137 | locked | c_1_10 → c_0_10 | magic key, break | off spine |
| e144 | stuck | c_7_13 → c_7_12 | break | off spine |
| e177 | stuck | c_1_10 → c_1_9 | break | off spine |

Pick lock is Thief-only in this check (ASSUMPTION, see ISSUES). Break and magic are rolls in rules.json. The only magic key placed on the floor is hid_14 at [10375,5625,0] (search d5); the shop's stock is not checked here. Any character can therefore reach every lock with a key or a break, so no route depends on picking.

## 4. Secret doors: what is behind them
Search finds a secret door (rules.json: base 20, per Wisdom mod 5, per Int mod 4, per level above 1: 2, min 5, max 95). A magic option also finds it. Once found, it opens as its type says.

| Edge | Joins | What it hides | Proposed content |
|---|---|---|---|
| e09 | smelter_hall → new_room (bandit camp) | the camp; 3 camp bandits per dungeon_layout | hid_04 floor_gap [4775,3925,0] gold 4 (d3) is already inside new_room. CONFLICT: floor1 says new_room has no encounters. Systems/World to choose. |
| e57 | c_6_11 → room_7_11 | chest_05 rich, lock 2, [5300,9965,0] | loot_new_04 purse [5750,8650,0]. Good reward for a secret. |
| e54 | c_3_1 → c_2_1 | nothing yet | PROPOSAL: loose stone at [1600,800,120] (cell centre of c_2_1), gold 3, d2 (new hidden place, id to be assigned) |
| e131 | c_12_11 → c_12_12 | nothing yet | PROPOSAL: rubble heap at [9600,9600,0] (c_12_12 centre), con_potion, d3 |
| e133 | c_4_10 → c_4_11 | nothing yet | PROPOSAL: floor gap at [3200,8800,0] (c_4_11 centre), gold 5, d3 |
| e148 | c_12_5 → c_11_5 | nothing yet | PROPOSAL: loose stone at [8800,4000,120] (c_11_5 centre), wpn_knife, d2 |

The four "nothing yet" secrets need content, or they are dead ends. The proposed items use GDD item types and existing item ids. Numbers are placeholders for Systems Designer. Hidden places are data rows in hidden.json, so the Software Engineer adds them with stable ids.

## 5. Storeroom puzzle (PROPOSAL, on paper; puzzle design belongs to the development team)
Data: storeroom_puzzle.json (puzzle_storeroom). Only "Use" on the three controls is user-approved; everything else below is PROPOSAL.

**What the player sees**
- A carving in Foreman's office, visible without searching, at [3760,1262,0] (obj_carving, readable, repeatable). Its text is the hint (below).
- In Smelter hall, three controls: "Pick rack", "Ore cart", "Furnace".
- The storeroom door e08, locked, at [4400,3145,0] (yaw 90), at the west wall of Smelter hall.

**Placement (PROPOSAL):** ctl_pick = control_lever at [4550,2950,0]; ctl_cart = control_lever at [4600,3200,0]; ctl_furnace = control_lever at [4800,3200,0], the one nearest the furnace at [5000,3450,0]. The layout has three levers and no named controls, so this mapping is a proposal for the World Designer and Software Engineer.

**What the player does:** read the carving, then Use the Pick rack, then the Ore cart, then the Furnace.
- Step 1 (Pick rack): "The pick rack rattles. Something in the wall clicks once."
- Step 2 (Ore cart): "The cart rolls a short way and stops. A second click."
- Solved (Furnace): "The furnace flares. A bolt slides back in the storeroom door and it swings loose." Door e08 opens; the controls go inert.
- Wrong order at any step: "A grinding noise. The clicks fall back and the controls go quiet. Nothing is harmed." Progress resets; no penalty, no lockout; unlimited retry.

**What opens:** e08, the storeroom door. Inside: loot_store_1 (healing potion, PROPOSAL), loot_store_2 (mana crystal, PROPOSAL), and trap_store (needle_lock, placeholder).

**The hint:** the carving itself. "Three tools keep the mine alive. First the pick bites the stone. Then the cart bears it away. Last the fire makes it fit to keep. Do the work in its order and the store will open."

**Without lockpicking:** the puzzle is open to every class, so Warrior, Thief and Mage can all solve it. A magic key, a pick (Thief), or a break also open e08 and make the puzzle inert. XP for a solve or a bypass is not specified here (TBD; Systems Designer).

## 6. Open items
- Trap effects, notice and disarm numbers: Systems Designer.
- Boss toll amount and the talk-past rule: Systems Designer (GDD: TBD).
- Search formula: TBD in GDD (rules.json has a placeholder).
- Pick is Thief-only in the check; rules.json has no cannot-pick flag: Systems Designer.
- Are rolls repeatable? The check assumes yes: Systems Designer.
- new_room conflict (camp bandits vs no encounters): World Designer and Systems Designer.
- Four secrets with no content (section 4): World Designer.
- Unreal map building: NOT RUN. Unreal access method is undecided; see ISSUES.

STATUS: built
OUTPUTS: work/T008/design/places.md, work/T008/design/floor.json, work/T008/tests/floor_check.py, work/T008/tests/floor_check.log
ISSUES: see the list in the reply
