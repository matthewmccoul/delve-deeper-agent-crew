Run folder: C:/src/Rep-One/fact_finders/reader_squad/runs/2026-12-27_02-37-AM_ET_2
3 readers assigned, 3 reader runs, $0.0460, 113 seconds
Biggest step, in tokens: Manager 27632, reader run 1 29344, reader run 2 31334, reader run 3 21965

## Short answer

- Nothing in DDRules.cpp or DDDemoDirector.cpp calls `TollFor`. Whether anything else in the game calls it is unknown, because no other source file was read.
- The 100-gold barracks purse is placed by code at fixed coordinates, not from a layout slot. The layout file has a matching `barracks_purse` piece, but it has no slot. The value 100 does not appear in any of the three files read.

## 1. Does anything call DDRules `TollFor` (DDRules.cpp 1678-1682)?

**Known**
- The definition is at DDRules.cpp 1678-1682 (checked directly): `int32 FDDRules::TollFor(int32 BaseToll, int32 ChaMod) const`. It sets `Adj` to `T.ChaTollPctPerMod * ChaMod`, clamped to ±`T.ChaTollMaxPct`, and returns `BaseToll × (100 − Adj) / 100`, rounded. A positive charisma modifier lowers the toll.
- The two tuning values come from rules.json keys `toll_pct_per_mod` and `toll_max_pct` (DDRules.cpp 445-446, from the DDRules.cpp read).
- DDRules.cpp, all 1747 lines read: the name `TollFor` appears only at line 1678. There are no calls.
- DDDemoDirector.cpp, all 1731 lines read: no call. Its only DDRules use is `FDDRules::Get().Word(...)` at 1155, 1442, 1485 and 1505. Its boss toll comes from a local table, `TollByBand`, filled from faction_stages.json `toll_gold` (789-834). `TollNow` (104-113) reads that table, and the boss toll is charged at 1327. These lines come from the DDDemoDirector.cpp read and were not re-checked.
- A comment at 937 cites "talk_rules.json boss_toll", but the code reads faction_stages.json, not talk_rules.json.

**Likely**
- The boss toll does not pass through `TollFor`, so it does not get the charisma adjustment. This is inferred from the absence of a call.

**Not found**
- Whether any other file calls `TollFor`. Only three files were read. A search of the rest of Source/DelveDeeperTest is needed.
- The declaration in DDRules.h, and whether other classes can reach it.

## 2. How is the 100-gold barracks purse placed?

**Known**
- Line 441 is not the purse. It is the last line of the control-lever spawn call in the loop at 432-442 (checked directly).
- The purse is spawned at DDDemoDirector.cpp 446-457 (checked directly). Unless the store reports `gold_purse` as taken (449), it calls `SpawnInteractable` with kind Purse, id `gold_purse`, at `At(6400, 3080, 40)`, using the CubePath mesh at scale (0.3, 0.3, 0.25). If the purse is already taken, it sets `bPurseHidePending` (451) and spawns nothing.
- The position is hard-coded in the code. The code does not read it from the layout (checked directly).
- `SpawnInteractable` (653-665, checked directly) hides the plain cube (`HideStandIn` at 662). The press-E spot stays at the spawn location.
- dungeon_layout.json 991-1008 (checked directly): id `barracks_purse`, model `purse`, kind `static`, pos [6400, 3080, 0], size [25, 20, 15], `solid: false`, node `barracks`. There is no `slot` key. The other seven purses in the file each have one. The file contains no gold value.
- Taking the purse (DDDemoDirector.cpp 1285-1307, checked directly): it requires `!bAlt` and that the purse is not already taken. It calls `Store->AddGold(active, PurseGold)`. On success it calls `MarkPurseTaken("gold_purse")`, shows a message, plays snd_coin, destroys `GoldPurse`, and calls `HideLayoutPiece("barracks_purse")` at 1300. With no active character, it shows a message that the purse stays where it is (1304).
- `HideLayoutPiece(tag)` (667-696) hides components that carry the tag. It is called at 1300 and in `Tick` at 1625-1631 when `bPurseHidePending` is set. These lines come from the DDDemoDirector.cpp read and were not re-checked.
- `PurseGold` is used at 1289 and 1292, but nothing in DDDemoDirector.cpp assigns it.

**Likely**
- The player sees the layout piece `barracks_purse`, since it sits at the same x and y as the code's spawn point. The code's interaction spot is at z 40, and the layout piece is at z 0. Comments at 446 and 1299 say the visible purse is the imported piece, but the code spawns a cube, so those comments may be out of date.
- The layout entry has no slot, which matches mission 4's finding. The purse is placed by code, not through the layout slot system.
- `PurseGold` is probably 100, as the brief says. The code does not show this.

**Not found**
- The value of `PurseGold`. It is set outside these three files, in a header or another source file. No value was confirmed.
- Whether a component tagged `barracks_purse` exists in the level. If none does, `HideLayoutPiece` hides nothing and logs "0 component(s) hidden", so the visible model may stay after the purse is taken.
- Whether the earned-gold win checks the gold total. Descent at 1228 sets the win state, but how gold feeds into it was not read.
- The store functions `AddGold`, `IsPurseTaken` and `MarkPurseTaken` (DDGameStore), and DDRules.h, were not read.

Nothing in these files bears on the job-end time in the request (2:34 AM, Dec 27), so that is not answered here.
