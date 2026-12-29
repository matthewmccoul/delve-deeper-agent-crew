piece: whole-game

The lead's words: "i was in there, looking around, and every direction said \"open door, e\" making me think our targetting is perhaps too loose"
The lead's words: "is there not a central \"the hero is looking at whatever is hit by a straight line from him, through the on-screen pointer dot\" mechanic?"
The lead's words: "who has asked whether this is a good system to work from? who has asked if it needs elemental changes or stystemic changes? who has asked if theres a conventional way to do this thats simple and effective?"

Added by the Producer.
The mechanic as we have it: `DDDemoCharacter.cpp` lines 624 to 689 gather every interactable in reach (280 cm, torch holders 170), with a height gate and a sight check, prefer those within 35 degrees of the facing (flat, pitch ignored), take the smallest angle, and outside the cone fall back to the nearest in reach. `DDDemoInteractable.cpp` lines 18 to 69 trace from the eye to the middle of the target. The centre dot in `DDDemoHUD.cpp` is only drawn. The reference takes the nearest interactable with a prompt. Game: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`.
Its problems: prompts in directions the player is not looking (the fallback); looking up or down changes nothing; the middle-of-target sight test can pick a door over the chest in front; some things have no collision to hit (torch holder, traps, bodies, hidden stand-ins).
Other ways we know: (a) one line from the camera through the dot, first hit, used if usable and in reach; (b) the same with a thick (sphere) sweep for forgiveness; (c) keep the cone and drop the fallback; (d) the reference's nearest-with-a-prompt; (e) your own earlier suggestion in your targeting inquiry.

Do two things, in plain words, and change nothing: give your opinion on whether this is a good system to work from and what should be done; then write ONE question for a research team to look into, the one you think matters most. Put that question last, on a line starting `QUESTION:`, with no file paths or project names in it.
