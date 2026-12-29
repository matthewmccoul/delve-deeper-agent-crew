Read check: work/T009/design/dragon_jokes.json (12 lines); work/T009/design/dragon_place.json (1 line); work/T009/design/dragon_place.md (7 lines); work/lore.md (11 lines); 08_Final_GDD_Extracted.txt (829 lines, loaded in full through CLAUDE.md); work/T009/review_briefs/T009-critic-dragon.md (13 lines); /mnt/c/src/a7_submission/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/town_layout.json (lines 6-8 only, the live project's entrance entries).

# Critic report

piece: dragon. Evidence: STATIC (inspection only; nothing run except the quote check).

## What was checked, and how

1. **Against the lead's order** (brief lines 7-8). The lead asks for a new dragon placed "next to the dungeon entrance, out of the way of the arch" (work/T009/review_briefs/T009-critic-dragon.md:7), and a five-line exchange that starts with "knock knock" from the dragon and ends on "[punchline!]", from the dragon (work/T009/review_briefs/T009-critic-dragon.md:8). The jokes file supplies the two pieces the dragon needs: a setup and a punchline for each of 10 jokes (dragon_jokes.json:2-11). The fixed lines ("knock knock", "who's there?", "[setup], who") are left to the code, which fits the lead's pattern. Result: matches.
2. **Placement against the live layout.** The game project is C:\src\a7_submission (orchestration/unreal_project.conf). Its arch is `"pos": [0, 12000, 0], "yaw": 180, "size": [1800, 650, 450]` (town_layout.json:7), so it covers x from -900 to 900 and y from 11675 to 12325. The doorway is at `[0, 11850, 0]` (town_layout.json:8). The arrival spot is at `[0, 11350, 0]` (town_layout.json:6). The dragon's position is `"pos": [1350, 11400, 0]` with size `[400, 400, 350]` (dragon_place.json:1), so it covers x from 1150 to 1550 and y from 11200 to 11600. That leaves 250 cm between the dragon and the side of the arch, and 1150 cm or more between the dragon and the doorway and arrival spot. The figures in dragon_place.md:5 agree with the live file. Result: it is next to the entrance and out of the arch's way, as ordered.
3. **Contradicting the GDD.** The town's listed services are "a shop, rest, healing, a seer, and character creation" (08_Final_GDD_Extracted.txt:51). A dragon in town is not in the GDD, but the lead ordered it, and the brief says its presence "is not a fault" (work/T009/review_briefs/T009-critic-dragon.md:11). None of the jokes states a rule, number, stage, score, price or mechanic. The mine is "an enormous ancient dwarven mine" (08_Final_GDD_Extracted.txt:36), and the jokes' mentions of the mine and the dungeon (dragon_jokes.json:4, 6) are consistent with that. Result: no contradiction.
4. **Settling GDD unknowns.** I checked every joke against the TBD items: the gods' identities, the puzzle, formulas, prices, the faction's behaviour, and the dwarves' fate (08_Final_GDD_Extracted.txt:77-78 for the full-game story). No joke touches any of them. The line "Nope, you can't have any!" (work/T009/design/dragon_jokes.json:10) is a joke about a dragon's own pile of gold. It says nothing about the shop, haggling or loot rules. Result: none settled.
5. **Contradicting the lore or revealing forbidden information.** The only accepted lore is Hobb Teague (work/lore.md:5-11). The jokes never mention him, and his limits, such as "reveals nothing about the dwarves' fate" (work/lore.md:11), apply to his own lines only. Hobb sits "by the town gate on the mine road (placement unsettled; a proposal for the World Designer)" (work/lore.md:8). The dragon's spot beside the arch does not take his place and does not settle where he goes. Result: no conflict.
6. **Names, speakers and claims of approval.** The jokes have no speaker names. As dragon_place.md:7 notes, naming the dragon is left to the Narrative Designer. Neither file claims to be "approved" or "final". Result: clean.
7. **Tone.** No voice profile exists for the dragon. The tone is light and silly, which is what knock-knock jokes are. The lead asked for this, so it is not a fault.

## Findings

None at BLOCKING or MAJOR level.

1. MINOR, noted only, no change asked. The joke "Interrupting dragon" (work/T009/design/dragon_jokes.json:11) is built on interrupting the other speaker. The lead's fixed order makes the player finish "[setup], who" before the punchline, so the interruption can't actually happen. It still reads fine. This is a question of how good the joke is, not of consistency.

## What works
The placement is careful: it is checked against the live layout, it is off the road, the fire has open air above it, and the reasons are written down. The jokes are on theme (scales, embers, hoard, wyrm, claws, gold), they fit the lead's setup/punchline pattern exactly, and they invent no game facts.

Verdict: CONSISTENT
