piece: races
A new hero can only be a Human. Add the Dwarf, the Elf and the Yeti. The bodies are in `work/T008/assets/dwarf/`, `elf/` and `yeti/` (the Asset Curator's reply lists the parts); the rules are section 9 of `work/T008/design/talk-rules.md`, with the numbers in `work/T008/design/talk_rules.json`.

The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. Start changing files within your first few steps.

The four bodies are ready: the last changes went in at 1:57 PM on December 25 (`curator-races-8`). The three looks to bring in beside the Human are in `work/T008/assets/races/look/` and the race folders. Write the import so that running it again brings in newer ones.

1. An import script in `Tests/`, in the way of `t007_import.py`, that brings the three sets in.
2. The three races in `rules.json`, beside Human: the range of the starting numbers, the most each can reach, which classes they may be, and what each resists.
3. The page for a new hero offers all four. Picking one changes the body in the preview, the range the numbers are rolled in, and the classes offered. One plain line says what each is good at.
4. In the game, the hero's own arms fit the race: skin, or fur for the Yeti, and the height of the eyes.

If your room runs out, stop after 3 and say so. Then make one of each and take one picture of each on the page. It builds, EXIT=0.

**One picture of all four in the dungeon by torchlight**, standing side by side: the Style Guide Agent will judge them from that and not from the viewer.

**Open the buttons.** On the hero screen the Elf, the Dwarf and the Yeti are locked: `DDMenuCreate.cpp`, near line 391, gives them `Never()` and an empty press, with the label "Not finished yet". Without this nobody can choose a race. Let all four be chosen, take the label away, keep the choice with the hero, and check that it survives a save and a load.

Write your report to `work/T008/software_report_sw-races.md`, and to no other name.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
