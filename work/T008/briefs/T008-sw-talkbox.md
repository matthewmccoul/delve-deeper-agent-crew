piece: negotiate
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`, data in `Plugins/DelveDeeperContent/Content/Data/`. This is a short job, made to fit your room. Start changing files within your first few steps. Read only what is named here.

`DDTalk` can already judge a talk with a creature (the job before this one; its reply says how to call it). Give it a face. The box is section 1 of `work/T008/design/screens.md`; the words are in `work/T008/design/talk_lines.json`: copy that file into the project's data folder.

Looking at a creature that could be talked to shows one line with the key. E opens the box: who it is, its mood in one word and never a number, what it says, and the choices with keys 1 to 4 and a last one for leaving. A choice that isn't possible is grey and says why. While the box is open, that group holds still; walking away or being struck closes it. Buying shows the thing and its price. Giving a gift lists what is in the pack.

Then play it once: win peace with one creature, fail with another, give one a gift. One picture of the box, and one of the mood after the gift. If `Tests/dd_moves.py` is there, use its moves.

Write your report to `work/T008/software_report_sw-talkbox.md`, and to no other name.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
