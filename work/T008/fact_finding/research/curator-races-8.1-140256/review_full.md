# reviewers - Please look at the human and dwarf chest close-ups, and the elf coat placket with the dark band to its right

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

(Reshaped by the Producer.)

The Asset Curator asked for someone to look at the Human, the Dwarf and the Elf. The Producer looked at the pictures at 2:03 PM. The Human's and the Dwarf's shirts are whole now. The Elf is not: the dark shirt under the long coat comes through the coat in big patches at the front, the coat's sleeves are open in slits at the elbow, and there are holes in the skin of the hand by the cuff. See `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/assets/races/closeups_8/elf_coat/closeup.png`.

What we have: a MakeHuman body scaled to an elf's shape, with a MakeHuman community coat (`clothes_2.glb`) over a MakeHuman community shirt (`clothes_1.glb`), put together by a Python script that works on glTF files (`/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/assets/races/build_races.py`). There is no Blender step.

The question: when one layer of clothes on a character pokes through the layer over it, and the outer layer has open slits where its copies of the same point have drifted apart, what do people who make game characters do about it? We need:
1. the usual ways to stop an inner layer from showing through an outer one (hiding the covered part, moving a layer in or out along its normals, or leaving the inner layer out), and which of them is simplest and safest in a script without Blender;
2. how MakeHuman itself records which parts of the body or the clothes a garment covers (its delete_verts lists), and whether our files still carry that;
3. how to tell real slits, which belong to the garment's design, from splits made by an export, and how to weld only the second kind;
4. what makes holes in the skin at a cuff when covered skin is hidden, and how far from the edge people leave the skin alone.

It was asked by the asset curator of a small team building Delve Deeper, a first-person dungeon game in Unreal Engine 5.8, when the job curator-races-8 ended at Dec 25, 2:01 PM.

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-curator-races-8.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-8__20261225T180127Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (races)

- Dec 25, 7:51 AM, curator-races: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races__20261225T115152Z.json
- Dec 25, 7:59 AM, curator-races-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-2__20261225T125204Z.json
- Dec 25, 8:37 AM, curator-races-3: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-3__20261225T130031Z.json
- Dec 25, 8:52 AM, style-races: rejected: blocked: the brief names no output report path, so no review was written and no approval can be given.. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-style-races__20261225T135017Z.json
- Dec 25, 8:58 AM, style-races-2: rejected: the four race figures score below the 80 needed to accept (Human, Dwarf and Elf 75, Yeti 58): they read as clean, moulded and modern rather than worn dwarven-mine people, and the Yeti's blue mask face. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-style-races-2__20261225T135301Z.json
- Dec 25, 8:58 AM, inquiry-systems-sendback-2: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sendback-2__20261225T135749Z.json
- Dec 25, 11:01 AM, curator-races-4: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-4__20261225T145429Z.json
- Dec 25, 11:30 AM, curator-races-5: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-5__20261225T160140Z.json
- Dec 25, 12:02 PM, curator-races-6: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-6__20261225T165001Z.json
- Dec 25, 1:00 PM, curator-races-7: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-7__20261225T175003Z.json
- Dec 25, 2:01 PM, curator-races-8: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-curator-races-8__20261225T180127Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/curator-races-8.1-140256/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/curator-races-8.1-140256/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/curator-races-8.1-140256/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/curator-races-8.1-140256/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/curator-races-8.1-140256/n4.md
