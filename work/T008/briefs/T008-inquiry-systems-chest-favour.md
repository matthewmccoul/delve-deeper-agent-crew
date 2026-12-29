piece: whole-game

A question from the Software Engineer (sw-small-gaps.1), in their words: "Please check the chest bias rule for item 2. Positive bias raises gold by bias percent and gives a bias percent chance of one extra draw; negative bias lowers the same way; neutral (0) skips the extra roll, so neutral matches the old code. I chose this myself, and it changes how often a chest gives an extra item, so it should be reviewed."

The code: `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDChest.cpp` 420-450. Monster drops, for comparison: `DDRules.cpp` 1629-1650 and `/home/matth/ELVTR-AI-Dev-Course/crew/a8_freeform/work/T008/design/decisions-gods-act.md` D1. The gods' bias is at most 10 points from each god.

The GDD: "Monsters and chests drop loot from authored drop tables modified by divine favor." The crew decides such numbers itself. Is the rule good enough for the demo as it is? If a number should change, name the line and the new number. Read only what is named here, and answer in ten lines at most. End with `REVIEW: approve` or `REVIEW: reject - <why, in one sentence>`.
