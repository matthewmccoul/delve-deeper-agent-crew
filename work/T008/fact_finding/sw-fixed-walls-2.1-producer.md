# Do the shared wall shapes batch, and what does the CSV record? (Producer, December 27, 2026, 8:10 PM Eastern)

Measured, one run each, Epic, no frame limit, drawn at 1280 x 800 (corrected at 8:20 PM: 1080p was asked for, but the game used its own saved size), `-game` in the editor's binary, same spot (room c_11_5, no torches in view). Files: `C:\src\a8_package\perf8\20261227-200428`.

| | Walls 0 (old) | Walls 1 (Static, 3,689 surfaces on 126 shapes) |
|---|---|---|
| RHI/DrawCalls | 1,580 | 760 |
| DrawCall/BeginOcclusionTests | 1,347 | 540 |
| DrawCall/Basepass | 49 | 52 |
| DrawCall/Prepass | 34 | 38 |
| GameThreadTime ms | 8.29 | 7.58 |
| RenderThreadTime ms | 4.98 | 4.93 |
| GPUTime ms | 2.59 | 2.33 |
| Frames per second | 121 | 132 |

- The visible surfaces did not merge in this view: Basepass and Prepass did not fall. All of the fall is in the occlusion tests. Why is not proven.
- Round 1 (Static, no shared shapes) measured 131 frames per second at 7:02 PM, so sharing the shapes shows no extra speed here. One run each; the spread is not known.
- The default CSV does record draw calls: `RHI/DrawCalls` and one `DrawCall/<pass>` column per pass. A pass that never drew in the whole run has no column, or reads 0. Treat a CSV with `DrawCall/Basepass` at 0 as not valid: the scene was not drawn.
- Not tested: a room with torches, where shadows are drawn, and the packaged game.
- Because of the small picture, the graphics card had less than half the pixels of the full 1920 x 1200 screen to draw. These numbers say nothing about whether the processor or the graphics card is the limit at full size.
