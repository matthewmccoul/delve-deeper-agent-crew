Run folder: C:/src/Rep-One/fact_finders/reader_squad/runs/2026-12-27_12-44-AM_ET
1 readers assigned, 1 reader runs, $0.0237, 143 seconds
Biggest step, in tokens: Manager 16839, reader run 1 22713

# Stored hero Position and SpotId: where the code trusts them as the current location

## Scope

- One squad reader (1 of 1) read all of DDLoot.cpp 1–237, DDMenuPack.cpp 1–725, and DDServiceTown.cpp 1–171. Coverage is complete.
- I re-opened DDLoot.cpp 1–10 and 192–213, DDMenuPack.cpp 550–571, and DDServiceTown.cpp 108–147. They match the report. Other ranges below are from the reader's report only, and the table marks which is which.
- Not covered: the brief, the job's reply log and the GDD were listed with the job but not assigned to any reader, so this map does not use them. The job's end time (Dec 27, 12:44 AM ET) was not examined.

## Trust map

| # | Where (file, lines, function) | Stored value | Trusted as | Staleness guard in these lines | Source |
|---|---|---|---|---|---|
| 1 | DDLoot.cpp 194–196, `Redraw` | All piles from `GroundAll()`, no SpotId test | Membership of "this place" | None. The header (4–6) says a pile belongs only if its SpotId is in the place set. | Checked |
| 2 | DDLoot.cpp 204–205, 211–212, `Redraw` | `Ground.Position` | Where the pile lies on the floor | `FindFloorSpot` (34–70) searches near the stored point against live geometry. It starts from the stored point. | Checked (204–212); `FindFloorSpot` reader only |
| 3 | DDLoot.cpp 205–212, `Redraw` | Raw `Ground.Position` | Spawn point when no free floor is found | None. The header (7–8) says such a pile is not shown; the code (207–209) shows it on its stored spot and logs a warning. | Checked |
| 4 | DDLoot.cpp 117–125, `Interact` | `GroundId`; live active character id | The hero is at this pile | No location check here. `PickUpGround` (125) is outside these files. | Reader only |
| 5 | DDMenuPack.cpp 554–570, `Pack` | `Ch.SpotId`, a snapshot taken when the page is built | The hero stands on a floor, so Drop is allowed | Only an `IsNone` test. The drop lambda (562–569) captures CharId, Index and Count, not a location. | Checked |
| 6 | DDServiceTown.cpp 112–126, `HealBodies` | `Body.State == Home`; `Body.CharacterId` | The body is at the healer | The list is read once before the loop. No state re-check before `ReviveCharacter` (126). | Checked |
| 7 | DDServiceTown.cpp 84–89, `RestAtInn` | The store's town/dungeon state | The hero is in town | The check lives in `Store->InnRest`, outside these files. | Reader only |
| 8 | DDServiceTown.cpp 43, 64, 157, 167 (`BuyItem`, `SellItem`, `OpenShop`, `OpenHall`) | Nothing read | The hero is at the shop or hall | None here. | Reader only |

## Known (confirmed in the lines read)

- No hero Position is read in any of the three files. The only stored Position read is a pile's `Ground.Position` (DDLoot 204–205, 211–212).
- The only place a stored SpotId is read is DDMenuPack 554.
- A body's place is a State value, `EDDBodyState::Home`, read at DDServiceTown 114 and 136. No body Position is read.
- None of the three files writes Position or SpotId.
- The "this place" set is not built in these files. The DDLoot header (4–6) describes monster spot ids plus the active character's spot in the dungeon, with a SpotId test. The code (194–196) draws every pile in the store, and its comment says "in town and in the dungeon." The code is what runs. The header may be out of date, and these files do not settle which is intended.
- The DDLoot header (7–8) says blocked piles are not shown. The code (203–209) shows them on their stored spot and logs a warning.
- The HealBodies re-check (132–141) matches only on CharacterId and Home state (136).

## Likely (not seen as a fault)

- **Drop (row 5):** the Pack page's SpotId can be stale if hero movement does not trigger `OnChanged`, because the page rebuilds only on that broadcast (reader, header 7–8). This depends on code outside these files.
- **Piles (rows 2–3):** a pile is placed where its stored position says. The comment at 203 says "where it was left." `Redraw` rebuilds from the store on load and on each change (reader: 163, 166–169, 179–186). So a wrong stored position stays wrong on screen.
- **HealBodies (row 6):** a body that changes state between the list being read and its turn would still be revived, because the loop has no check. Nothing in these lines shows that happening. It is a risk, not a seen fault.

## Could not be found out from these files

- Whether `Store->GroundAll()` (195) filters by SpotId.
- Where the monster spot ids come from (ADDSceneCreature, outside these files), and who calls `ShowPiles` (226–235, reader only). `ShowPiles` takes no spot argument.
- How `FDDGroundItem.Position` is written: from the hero's stored or live position at drop time.
- Whether `PickUpGround` (125) checks that the hero is at the pile's spot, or nearby.
- Whether `DropItem` (566) reads the live location, and what it does with an empty or stale SpotId.
- Whether the store broadcasts `OnChanged` when the hero moves.
- What `ReviveCharacter` does with a body that is not Home, and whether Home means "at the healer" or "in town."
- Whether one character can have more than one body entry.
- How `InnRest` decides "in the dungeon": live state or stored SpotId.
- Whether the shop and hall rely on any location check.
