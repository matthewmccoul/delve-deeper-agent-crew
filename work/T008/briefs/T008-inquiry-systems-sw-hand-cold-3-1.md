piece: hands

# Systems Analyst - Dara's hand (skin tone 4) is written correctly but renders light beige-grey in town. We need to know w

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Systems Analyst - Dara's hand (skin tone 4) is written correctly but renders light beige-grey in town. We need to know which material parameter the visible hand skin multiplies (BaseColorFactor, a texture times another parameter, or a specular term), since the .uasset can't be read from code. The next change depends on this.

The same engineer also asked you: "should the hand match town daylight, or is the blue cast intended? Was the 0.45 dim meant to stop blown highlights?"

From the Producer: please look at the three pictures of 3:38 PM yourself before you answer, because they do not look to me the way the reply describes them. The dark hero's hand looks dark brown to me, as it should. The light hero's hand is the one that looks wrong: it is chalk white, much paler than the shopkeeper's hand and face beside it. The hand should look like the townspeople's skin in the same light. That is already decided, and the town's own light stays as it is. So the most useful answer is the smallest change to the hand alone that does it. DDViewArms.cpp line 49 holds the 0.45, and lines 309 to 316 leave it out for the skin in town.

The pictures are in /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/ : beside_shopkeeper_light_hero.png, beside_shopkeeper_dark_hero.png and mine_light_hero.png.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-hand-cold-3 ended at Dec 25, 3:53 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-hand-cold-3.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-cold-3__20261225T185458Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (hands)

- Dec 25, 8:29 AM, sw-hands: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hands__20261225T112724Z.json
- Dec 25, 9:54 AM, style-hands: rejected: the town hand reads as a cold pale glove, the town is dim against the user's daylight direction, and P1 (HARD) is not yet measured; the rough dungeon hands are otherwise recognisable and fine.. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-style-hands__20261225T135841Z.json
- Dec 25, 9:55 AM, inquiry-systems-sendback-hands: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sendback-hands__20261225T145451Z.json
- Dec 25, 10:53 AM, sw-hand-cold: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-cold__20261225T155133Z.json
- Dec 25, 11:50 AM, sw-town-rooms: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-town-rooms__20261225T155326Z.json
- Dec 25, 1:50 PM, sw-hand-cold-2: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-cold-2__20261225T165011Z.json
- Dec 25, 1:52 PM, inquiry-systems-sw-hand-cold-2-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-hand-cold-2-1__20261225T185025Z.json
- Dec 25, 3:53 PM, sw-hand-cold-3: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-hand-cold-3__20261225T185458Z.json
