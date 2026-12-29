Run folder: C:/src/Rep-One/fact_finders/reader_squad/runs/2026-12-27_09-36-PM_ET
3 readers assigned, 5 reader runs, $0.3356, 836 seconds
Biggest step, in tokens: Manager 67035, reader run 1 11079, reader run 2 18607, reader run 3 4329, reader run 4 75182, reader run 5 6949

**Why the 10 s floor walk stopped at y 1348 in entry_hall (runs 015611Z, 020257Z, 022911Z)**

**Premise check.** Only two runs show 648 cm. Run 015611Z travelled 214 cm (results file, line 20; I checked this line myself). Runs 020257Z and 022911Z both show 648 cm at line 20 (reader 1). Run names are UTC; in Eastern time they are 8:56 PM, 9:02 PM and 9:29 PM on Dec 27.

**Short answer.** The test does not stop the walk at 648 cm. Its only stop is a 10 s press counter, and it has no distance cap. In run 022911Z the log shows the pawn's y rising from 700 to 1348.4, then holding at exactly 1348.4 while W was still pressed. No log line names what stopped it. So something physical or in the input blocked the pawn near world (5600, 1348). These files cannot say whether that is a wall fault, a route fault, or a test-setting fault.

**Known, with sources**
- **The test script** (`t008_qa_fixed_walls_test.py`, lines 240–279): the floor walk holds W for a 10.0 s counter in 0.5 s presses. It starts at map (1600, 700), facing 90, and steers toward waypoints (1600, 1700), (1600, 0), and so on (line 252). "Travelled" is the sum of sample-to-sample path length (lines 265–267). The check FAILs at 200 cm or more (line 277). It passes only above 800 cm travelled and in two rooms (line 276). Nothing in the script stops or caps the walk at 648 cm.
- **Results:** runs 020257Z and 022911Z log "W held 10.0 s; 80 samples; travelled 648 cm; rooms ['entry_hall']; z 100 flat". Run 015611Z logs 214 cm.
- **Run 022911Z log** (`Saved/Logs/DelveDeeperTest.log`, read by reader 4 before the file was overwritten): teleport to world x 5600, y 700 (line 7017). The y values then go 700 → 708.5 → 871.8 → 1016.5 → 1153.6 → 1290.8 → 1348.399. The last value is reached by line 7059 (02.30.21 UTC). y stays at 1348.399 through line 7123 while W is held. The FAIL with 648 cm is at line 7220 (02.30.39 UTC). The floor-walk lines in 7017–7220 contain no collision, blocked, nav, wall or timeout message.
- **Aim:** the nearest waypoint is at y 1700, about 352 cm past the stop. The script re-faces the pawn toward the waypoint before each press (line 261).
- **The e02 walk** in the same run (script lines 195–228) is a 3 s W hold with no target. It ended near y 1348 (log about line 6784). So 1348 is not a point the script aims for.
- **The review's claim** (`qa-fixed-walls.md`, line 41) that the stop was "a fault in my script" from stop-start presses has no log line behind it. The stationary pawn across continued presses does not fit that explanation.

**Likely, not proven**
- A physical blocker at about world (5600, 1348) stopped the pawn in run 022911Z. The e02 walk ending at about the same y suggests the same blocker, but that walk ended on its timer, so this is not confirmed.
- Run 020257Z probably stopped at the same place, since it travelled the same 648 cm from the same start. Its position is not logged in anything read.
- Run 015611Z is not a like-for-like comparison. Its map origin was 0,0 (results line 4, checked), so its walk started at world (1600, 700). Runs 020257Z and 022911Z used origin x 4000 (line 4 of those files, reader 1; I did not open them), so they started at world (5600, 700).
- The shared-wall set changed between run 2 (3689 126) and run 3 (3701 134), per line 5 of each results file. If the blocker is one of the shared walls, this matters. It is unknown.

**Unknown**
- What the blocker is: a wall, a prop, a collision volume, a door, or a route boundary. The log names `DDFloorDoor_2` as a sight blocker from line 7063, marked "sight check only". That does not show it blocked movement.
- Whether the pawn was physically blocked or the input stopped reaching it. The log does not say.
- Why run 015611Z travelled only 214 cm.
- Anything in run 022911Z after line 8227. The file was overwritten during reading by a later run (header 21:45:46 ET, now 1638 lines), so that tail was never read. The stop and the seconds around it (lines 7017–7307) were read.
- Whether logs for runs 015611Z and 020257Z still exist. They are not at that path now.
- The packet sheet `floor-walk-log-lines.txt` (lines 1–401) contains no floor-walk lines. It jumps from 02:30:12 to 02:30:40 UTC, across the stop (lines 58–59, reader 2). It cannot be used for the stop.

**Not read.** The brief, the reply JSON, the GDD and the game code folder were in the job's file list but in no reader's assignment, so they were not read. The code is the place to check what sits at world (5600, 1348).

**Checks worth adding to the next brief**
- Inspect collision and geometry at world (5600, ~1348) in entry_hall in the editor.
- Rerun the floor walk with the origin logged and an explicit message when movement is blocked.
- Keep each run's log, since the log file appears to be overwritten by each new run.
