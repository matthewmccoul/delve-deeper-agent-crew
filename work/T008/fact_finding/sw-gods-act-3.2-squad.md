Run folder: C:/src/Rep-One/fact_finders/reader_squad/runs/2026-12-27_05-32-AM_ET
2 readers assigned, 3 reader runs, $0.0404, 170 seconds
Biggest step, in tokens: Manager 35400, reader run 1 29035, reader run 2 17940, reader run 3 4758

**Placed kill in `ResolveMonsterKill`: what the code shows, for the next brief**

**Premise corrections**
- The deed is not skipped. In `DDGameStore_Play.cpp`, lines 1080 to 1083 grant XP and call `AddDeed(..., "kill:<MonsterId>", 1, Area)` before the placed check at line 1085. A placed kill gets the same deed and XP as any other kill. *(Checked directly.)*
- The placed branch (1085 to 1088) calls only `DDGodsAct::ClearPlacedFor`. It writes no death mark. The other branch calls `MarkMonsterDead` at line 1091. *(Checked directly.)*

**Known, from the code**
- Deed records (`DDGameStore_Play.cpp` 668 to 690): a `kill:` deed adds to `Count` and to `Pending` (677 to 679), or creates a record with `Pending = Count` (688). Records are keyed by deed id and area (675). A placed kill is stored the same way as any other kill. *(Checked directly.)*
- The only death-mark read in the squad's files is in `AddFigure`, `DDSceneLayout.cpp` 392 to 399. It returns no actor when `IsMonsterDead(spot id)` is true. The placed branch writes no mark, so this check never stops a placed creature. *(Checked directly.)*
- A placed creature is kept from respawning by clearing the god's `PlacedNode`. `DDGodsAct.cpp` 183 to 193 clears it, and `DDSceneLayout.cpp` 662 to 664 reads it. *(From reader reports; not checked by me.)*
- In the squad's three files, nothing counts kills or sets encounter rates from death marks. Kill counting goes through deeds, and deeds include placed kills. *(From reader reports.)*
- The gift loop (`DDGameStore_Play.cpp` 1122 to 1142) fires for any kill of that monster kind, placed or not. *(From reader reports.)*
- The file header reads "PROPOSAL, not yet compiled: Unreal missing" (`DDGameStore_Play.cpp` line 1). *(Checked directly.)* Nothing here has been built or run.

**Likely (inferred, not verified)**
- A placed kill does not break the saved deed state. It uses the same `Character.Deeds` path as a normal kill.
- Deed-based rules see a placed kill as a normal kill. Only code that reads death marks can tell them apart. The rules themselves were not read.

**Unknown (nobody found out)**
- Which area a placed kill's deed is recorded under. `AreaOfSpot(SpotId)` was not read. A `placed_` spot id may not map to a real area, so an area-specific deed rule could miss the kill.
- Whether any code that counts kills or eases encounter rates reads death marks. The bodies of `IsMonsterDead` and `GetLastRespawns`, the reader of `Pending` and the day advance, and the encounter-rate code are outside the squad's files. The file header says the rest of the store is in `DDGameStore.cpp` and `DDGameStore_World.cpp`. Neither was read.
- Whether `PlacedNode` is written to the save. If it is not, a reload could bring back a placed creature that was killed, and no death mark would stop it.
- What the deed-based rules are. The brief, the job's reply, and the GDD were not read by the squad or by me.
- When a new placement follows a kill. `PickPlaceNode` is outside the squad's files.

**Coverage:** Squad Reader 1 read `DDGameStore_Play.cpp` 1 to 1242 and `DDGodsAct.cpp` 1 to 253. Part 1 was re-read after its first report gave no detail. Squad Reader 2 read `DDSceneLayout.cpp` 1 to 971. No passwords, keys, or tokens were seen.
