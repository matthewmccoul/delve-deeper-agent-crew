# The 8 speed tests (the Producer, December 27, 2026, 8:21 to 8:37 PM Eastern)

The lead's order: every combination of frame limit or none, Epic or Medium, old or fixed walls, with the processor and the graphics card recorded. EXECUTED, two runs each, the second pass in reverse order. Room: bandit barracks, yaw 270, 2 torches. Window 1536 x 960, which is full screen on the lead's laptop (1920 x 1200 at 125% scale). 20 seconds measured per run, from a cooled card. Every run had Basepass above 0 and a picture. Files: `C:\src\a8_package\perf8\20261227-202138` and `20261227-202908`.

| # | Limit | Quality | Walls | fps | Game thread ms | Graphics card ms | Card busy % | Hottest C | Cores busy | Draw requests |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | none | Epic | old | 123, 121 | 8.1, 8.2 | 3.0 | 45, 44 | 60, 61 | 5.4, 5.2 | 937 |
| 2 | none | Epic | fixed | 137, 134 | 7.3, 7.4 | 3.0 | 48, 47 | 62, 61 | 5.6, 5.8 | 554 |
| 3 | none | Medium | old | 124, 124 | 8.0, 8.1 | 2.3 | 39, 39 | 54, 52 | 5.2, 5.2 | 910 |
| 4 | none | Medium | fixed | 138, 141 | 7.3, 7.1 | 2.1, 2.0 | 40, 37 | 53, 53 | 5.5, 5.7 | 541 |
| 5 | 60 | Epic | old | 60 | 8.3, 8.1 | 5.6 | 39, 40 | 52, 51 | 2.8, 2.8 | 937 |
| 6 | 60 | Epic | fixed | 60 | 7.6, 7.5 | 5.6 | 39, 37 | 51, 50 | 2.6, 2.8 | 554 |
| 7 | 60 | Medium | old | 60 | 8.2, 8.2 | 3.7, 3.5 | 29, 34 | 49, 49 | 2.7, 2.8 | 910 |
| 8 | 60 | Medium | fixed | 60 | 7.5, 7.5 | 3.6 | 29, 30 | 48, 49 | 2.6, 2.7 | 541 |

What it says: the frame limit takes off the most heat and halves the processor's work. Fixed walls add 10 to 13% frame rate with no limit, and next to nothing with the limit on. Medium takes about a quarter to a third off the graphics card's time and does not move the frame rate, because the game thread is the slower part in this room.

NOT measured: long play, the processor's temperature, the character creation page, the town, and a fight. The graphics card's time per frame looks longer at 60 fps, probably because the card lowers its clock when it has time to spare (not checked).
