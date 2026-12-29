piece: whole-game

The lead's words: "ask systems analyst about ours and whether its a good fit, or if it would be better in a different form"

Added by the Producer. "Ours" is how the game decides what the hero is looking at. Today: `DDDemoCharacter.cpp` lines 624 to 689 gather every interactable in reach (`FocusReach`, 280 cm, torch holders 170), prefer those within 35 degrees of the facing (flat, pitch ignored), take the nearest to that direction, and fall back to the nearest in reach; `DDDemoInteractable.cpp` lines 18 to 69 then check a line from the eye to the middle of the target. The centre dot in `DDDemoHUD.cpp` is only drawn. The other form the lead raised: one line from the camera through the dot, taking what it hits within reach. The game is in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`. The reference picks the nearest interactable with a prompt (`/mnt/c/Users/matth/DelveDeeperTest_bake/Source/DelveDeeperTest/DDDemoCharacter.cpp` line 341); study only. The lead's standing direction: GDD elements in and working first, polish later.

Answer in your reply, in plain words. Change nothing.
