# What to think about

A second, fresh review of our game demo against its design document has found a short list of gaps. What should be done about each before the demo is complete, in what order, and how should the work be set up? Question it from every side:
- For each gap: is it a rule of the design document that a player would miss, and what is the smallest honest version of it? Rough is fine. Leaving a rule out is not.
- The largest one is afflictions (gap 7). The document has a healer who cures them and a flight that fails when the hero cannot act, and the game has none. What is the smallest version that makes both rules true, and where would it come from in play?
- Which pieces can be built side by side without two engineers in the same file (DDGameStore_World.cpp and DDDemoDirector.cpp are in several of them), and where can one test run cover several pieces?
- What on the list should not be there, and what did both reviews miss? Name the question nobody has asked yet.

# The lead's words, exactly

"run the same kind of "Demo_Homestretch_review" process again, fresh, to ensure nothing gets missed."
"the primary goal is a demo that plays."
"all dev work here on out is about getting gdd elements in and working, perfection can be waited on"
""Does this door open?" Is a real show of whether something has been added to the game "can we run through each room of the entire dungeon", is not."

# What we know (added by the Producer)

Read 7_producer_check.md first. It says which claims in the reports are true and which are wrong, after a search of the whole source.

# Files to read

/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/homestretch_2/7_producer_check.md
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/homestretch_2/mission1.out
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/homestretch_2/mission2.out
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/homestretch_2/mission3.out
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/homestretch_2/mission4.out
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/homestretch_2/mission5.out
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/homestretch_2/mission6.out
/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/08_Final_GDD_Extracted.txt
