I answered both of the engineer's questions from the code, but I found a larger problem: **the Resume fix will probably stop the Shipping package from linking.** I didn't build or run anything. Everything below comes from reading the code only.

## The engineer's two questions

**Does `ADDCreatePreview::Ensure` return the same actor on a rebuild? Yes, from the code.** `Ensure` looks through the world for a preview actor and returns the first one it finds (`DDCreatePreview.cpp` 170–173). It only spawns a new one when none exists (line 177). The actor is destroyed in just two places: `ADDCreatePreview::Remove` in `CloseCreation` (`DDMenuCreate.cpp` 695), and the two Back paths (880, 893). Opening Settings, or pressing Resume, calls neither. So the creation page that comes back finds the actor already there and reuses it. That matches the picture showing one figure.

There is a catch: `Ensure` would also hide a duplicate. If a second actor existed, it would still quietly return the first one. A one-line log of how many actors there are after Resume would settle this for good. Nobody has logged that count.

**Is calling `ShowLooks` on reuse harmless? Very likely, from the code.**
- `ShowLooks` (`DDMenuCreate.cpp` 224) only calls `SetLooks`.
- `SetLooks` (`DDCreatePreview.cpp` 215–239) sets the same meshes and tints again. It then starts a redraw run, which first stops any run already going (356). So redraw runs can't pile up.
- `PressResume` builds the page twice: `Open(Back)` and then `Rebuild()` (`DDMenu.cpp` 599–601). Each build calls `Ensure` and `ShowLooks` once. That costs a second redraw run (3 to 30 seconds of captures), not a second actor.
- Each tint is probably a fresh material instance, but I didn't open `DDAssets::Tint` to check. If it is, the old instances are left for garbage collection. That's harmless at menu speed.
- The model's turn angle is kept, because the actor is kept.

## The bigger problem: the Shipping build

`DDMenuPages::ParkCreation()` and `DDMenuPages::DropParkedCreation()` are defined at `DDMenuCreate.cpp` 967–975. Both sit inside the `#if !UE_BUILD_SHIPPING` block that runs from 962 to the `#endif` at 1006. That block belongs to the test-only `dd.skin` command, and the comment for `dd.skin` above them was split by the insertion.

`DDMenu.cpp` calls both functions with no guard, at 366, 370, 379 and 424. The variables they use, `GLiveForm` and `GParkedForm`, are declared outside any guard (67–68), so this was clearly not meant to be test-only.

- **Known:** `orchestration/unreal_package.sh` packages with `-clientconfig=Shipping` (line 25). `unreal_build.sh` builds the editor in Development. That's why the engineer's editor test passed.
- **Likely:** the Shipping package fails to link, with unresolved external symbols for those two functions. That would be the Producer's packaged-build checks (VSync, quality kept after a restart), not a game bug. Nobody has run the Shipping link since this change, as far as the records show.
- **Fix (a proposal):** move those two functions out above line 962, or close the `#if` before them and open it again after them. Two lines moved, inside `DDMenu*`, which the brief allows.

## Smaller things, from the code

- If the menu closes while the creation form is parked, `Close()` drops the form (424) but doesn't remove the preview actor. It stays far below the level. Its redraw run stops by itself within 30 seconds, so this is minor and likely older than this round.
- Back and Escape go through `PressResume` (555–557), and the after-death flag is saved and put back (597–600). So creation opened after a death also returns with its flag kept.

## Pattern

The build that gets tested (editor, Development) isn't the build that gets shipped (Shipping). Here that gap hid code accidentally placed inside a test-only block. This kind of fault can only show up at packaging time.

STATUS: done
OUTPUTS: none
ISSUES: Software Engineer (settings-menu, next brief): move `ParkCreation`/`DropParkedCreation` out of the `#if !UE_BUILD_SHIPPING` block in `DDMenuCreate.cpp` before the Producer's Shipping package run, and optionally log the preview actor count after Resume. Producer: expect a Shipping link failure until this is fixed. Treat a link error on these two functions as this cause, not a new fault.
