# CTP - Whether the hit float is shown long enough to read, and whether the half-second picture rule is achievable with th

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

CTP - Whether the hit float is shown long enough to read, and whether the half-second picture rule is achievable with the current screenshot path (about 2 s), and what the team should decide about it, because the choice changes either the test method or the game's float timing.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-plaque ended at Dec 27, 6:55 AM.

## From the Producer

I have already settled how the picture is taken: the test slows the game while it takes it. No rule of the game changes for the sake of a picture. What is open is the player's side: a float lives 1.2 seconds and rises. Is that long enough to read "hit 3" or "miss" in a fight where blows fall about once a second, with several creatures at once? The GDD says floating text "communicates immediate results over targets". The code is `DDCombat.cpp` (kFloatSeconds, about line 40) in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/`.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-plaque.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-plaque__20261227T114332Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (hud)

- Dec 27, 6:55 AM, sw-plaque: ended without a status word. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-plaque__20261227T114332Z.json
