piece: whole-game
The QA Tester asked why the world stops answering after a hero dies and a new game starts. The Critical Thinking Pipeline answered: `work/T008/fact_finding/qa-wholegame-2.1-ctp.md`. Read the part headed "The answers together" to the end.

From the Producer: an engineer (sw-after-death) is mending this now, and may not have seen that answer. Its brief is `work/T008/briefs/T008-sw-after-death.md`. Read the code as it stands at this moment in `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/` (`DDBodies.cpp`, `DDDemoGameMode.cpp`, `DDMenu.cpp`, `DDMenuCreate.cpp`) and its new test `Tests/t008_after_death_test.py`. Answer these, with file and line:

1. Does New Game, New character and Load, by the way a real player goes, each clear the held dark, close the death page and put the hero in the place that the store says? Which of the three does not?
2. The answer says that every new game names its first hero `c1`, so a second hero looks like the one who died and nothing is restored. Is that still so in the code now?
3. Does the new test go the way a player goes, or around it?
4. Is anything in the pipeline's answer wrong, as far as you can see?

Give the mend that is still missing, if any, in a few lines that an engineer can use. The names of run files use UTC, which is five hours ahead of Eastern.
