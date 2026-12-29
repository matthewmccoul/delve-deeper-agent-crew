# What to think about

How our game should decide what the hero is looking at (what E acts on). Explore the Systems Analyst's opinion and the two research reports below. Question them from every side.

# The lead's words, exactly

"i was in there, looking around, and every direction said \"open door, e\" making me think our targetting is perhaps too loose"
"is there not a central \"the hero is looking at whatever is hit by a straight line from him, through the on-screen pointer dot\" mechanic?"
"who has asked whether this is a good system to work from? who has asked if it needs elemental changes or stystemic changes? who has asked if theres a conventional way to do this thats simple and effective?"

# What we know (added by the Producer)

Today the game gathers every interactable in reach (280 cm), prefers those within 35 degrees of the facing (flat, pitch ignored), and outside that cone takes the nearest anyway. The centre dot is only drawn. Some things have no collision a line could hit (torch holders, traps, bodies, hidden stand-ins, chest meshes).
The Analyst's opinion: it is not a good base; draw one line from the camera through the dot, use the first thing hit if usable and in reach, with a thin sphere sweep (10 to 15 cm) as a second try, and give the interactable base class a small box on its own trace channel. He earlier advised keeping the cone, and took that back.
The research found no shipped game that publishes its tolerance values, so any sweep width is to be found by play.
The lead's standing direction: game features in and working first, rough is fine, never leave out a game rule.

# Files to read

/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/looking-analyst-1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/looking-1-research.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/looking-2-research.md
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoCharacter.cpp  (lines 614 to 690)
/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDDemoInteractable.cpp
