piece: target-outline

# Systems Analyst - Why does DrawHUD see two canvas sizes (933×742 and 1280×720) in one editor session, and does that expl

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Systems Analyst - Why does DrawHUD see two canvas sizes (933×742 and 1280×720) in one editor session, and does that explain the door frame drawn too large and clipped? Also, is a stand of about 220–260 cm (not 150 cm) for a floor-level chest at pitch 0 a sound test rule, given the Producer's "about 150 cm"? It matters because the outline must sit on the right thing in the picture before the next test.

It was asked by the software engineer of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job sw-outline-3 ended at Dec 25, 5:37 PM.

## What the Producer adds

The Producer looked at the four pictures of 4:58 PM. In the chest's picture the hero looks level at the far wall, and the chest is below the picture, so no line can show; the prompt is right. A stand of 220 to 260 cm for the test is fine with the Producer. An earlier test at 4:18 PM looked down at a chest in town and the line sat round it, shut and open. In the door's picture the line goes round the door and the wall piece it hangs in, so its size may come from what counts as the door's model, and not from the canvas. Hobb had no line; a mend for that is built, and the Producer is running the test once more now. The new pictures will be `outline_person.png` and the others in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/`.

Give one small mend for the door, if one is needed, with file and line in `DDDemoHUD.cpp`.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-outline-3.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-3__20261225T185943Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (target-outline)

- Dec 25, 12:55 PM, sw-outline: blocked. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline__20261225T175044Z.json
- Dec 25, 1:56 PM, sw-outline-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-2__20261225T175723Z.json
- Dec 25, 1:59 PM, inquiry-systems-sw-outline-2-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-outline-2-1__20261225T185635Z.json
- Dec 25, 5:37 PM, sw-outline-3: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-outline-3__20261225T185943Z.json
