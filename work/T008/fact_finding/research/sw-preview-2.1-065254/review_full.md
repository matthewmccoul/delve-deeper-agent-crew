# research - How does UE 5.8 Slate draw a UTextureRenderTarget2D set as an FSlateBrush resource, and why would the page sh

Every time here is US Eastern. The names of run files use UTC, which is five hours ahead of Eastern.

## What the crew needs to know, in its own words

Two questions about Unreal Engine 5.8, C++.

1. A SceneCaptureComponent2D (SCS_FinalColorLDR, post-processing off, only a few skeletal meshes shown) draws into a UTextureRenderTarget2D made with InitAutoFormat. An SImage shows that target through an FSlateBrush (SetResourceObject) in the editor's play window. Read back from the target, a point on the figure has green in it (about 0.557 0.530 0.553). On the screen, green is exactly 0 at every pixel of the picture, and red and blue are the same as each other almost everywhere: a grey figure with its green taken away. An 8-bit sRGB target gave the same. How does Slate draw a render target set as a brush resource? What can take one channel away: the target's format, the brush's tint or draw type, premultiplied alpha, the alpha left by the capture, a show flag or a view mode of the capture, a debug material? What do people usually do to show a captured character in a Slate or UMG menu with true colours: a UI material that samples the target, or a copy into a UTexture2D?

2. The same capture gives a pure black backdrop and ignores the target's ClearColor. What is the usual way to get a plain, lighter backdrop behind a captured character?

## What it is for

The answer goes into the next brief for this piece of the game. Say what is known and from where, what is only likely, and what nobody could find out.

## Files to read

- The brief of the job that asked: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/briefs/T008-sw-preview-2.md
- Its whole reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview-2__20261227T103156Z.json
- The game design document: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
- The game's code: /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/

## What has been tried on this piece (whole-game)

- Dec 27, 12:55 AM, sw-body-position: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-body-position__20261227T054744Z.json
- Dec 27, 12:57 AM, inquiry-systems-sw-purse-taken-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-sw-purse-taken-1__20261227T055526Z.json
- Dec 27, 12:59 AM, inquiry-systems-looking-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-looking-1__20261227T055828Z.json
- Dec 27, 1:10 AM, inquiry-systems-looking-2: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-looking-2__20261227T060816Z.json
- Dec 27, 1:40 AM, inquiry-systems-homestretch-1: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-homestretch-1__20261227T063749Z.json
- Dec 27, 2:34 AM, inquiry-systems-homestretch-2: done. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-inquiry-systems-homestretch-2__20261227T073022Z.json
- Dec 27, 2:47 AM, sw-package-data: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-package-data__20261227T073825Z.json
- Dec 27, 2:48 AM, sw-ship-code: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-ship-code__20261227T074137Z.json
- Dec 27, 3:38 AM, sw-package-data-2: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-package-data-2__20261227T083116Z.json
- Dec 27, 4:33 AM, sw-package-look: built. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-package-look__20261227T092255Z.json
- Dec 27, 5:31 AM, sw-preview: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview__20261227T095551Z.json
- Dec 27, 6:51 AM, sw-preview-2: needs-revision. Its reply: /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/agent_design/tests/logs/T008-sw-preview-2__20261227T103156Z.json


Read every note in /home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-preview-2.1-065254/ (n1.md to n4.md), and name any that is missing. Open the source yourself where two notes disagree or where a finding decides the answer. Throw out what no source carries. Write the report, at most 700 words: the answer first, then the findings with their sources, where the notes disagreed, and what nobody could find. This replaces the 350-word limit in your own note.


Your team's notes, and no other team's:
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-preview-2.1-065254/n1.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-preview-2.1-065254/n2.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-preview-2.1-065254/n3.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/fact_finding/research/sw-preview-2.1-065254/n4.md
