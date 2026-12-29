Read check: work/T008/design/shop_line_test.json (29 lines); 08_Final_GDD_Extracted.txt (829 lines); work/lore.md (11 lines); /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json (lines 45-89, the shopkeeper entry only, for voice comparison); /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/watcher_lines.json (shopkeeper lines found by search, lines 192-225, for voice comparison). Not read: work/T008/briefs/T008-narr-shop-line.md (the read was refused by permission settings; the critic brief does not require it).

# Critic report

Piece: shop-line-test. One new line, `shopkeeper_talk_06`. Evidence: STATIC (inspection). Nothing in the game project was changed by this review.

## What was checked, item by item

1. **Facts against the GDD.** The line is "Bring me something I've never had on these shelves, and I'll pay you fair for it." (work/T008/design/shop_line_test.json:18). The GDD says the shopkeeper's favour rises when the adventurer "makes big purchases, or sells him new," (08_Final_GDD_Extracted.txt:350) "rare, or valuable items." (08_Final_GDD_Extracted.txt:351). Wanting goods he has never stocked fits "new", and the second sentence, "Rare goods are the only kind that still surprise me." (work/T008/design/shop_line_test.json:18), fits "rare". The shop "buys items." (08_Final_GDD_Extracted.txt:322), so offering to buy is in line with it. No contradiction.
2. **GDD unknowns settled.** Shop prices are open: "Prices are TBD in testing and balancing." (08_Final_GDD_Extracted.txt:322), and haggling: "Rate changes are TBD in testing and balancing." (08_Final_GDD_Extracted.txt:324). "pay you fair" is a merchant's claim with no figure, rate or bonus attached. It does not promise a higher price for rare goods or any change in favour, so it settles nothing. The line gives no number, and the file says the same: "without giving any number away." (work/T008/design/shop_line_test.json:20). Not a finding.
3. **Forbidden reveals.** work/lore.md holds one accepted profile only, Hobb Teague (work/lore.md:5-11). There is no accepted shopkeeper profile, so no profile limit can be broken. The line reveals no scores, stages, standing or dungeon facts.
4. **Names, speakers and stages.** The speaker is "shopkeeper" (work/T008/design/shop_line_test.json:16), which matches the GDD's "Shopkeeper (AI NPC, loosely Neutral)" (08_Final_GDD_Extracted.txt:349) and the shopkeeper id in the game data (npc_dialogue.json, line 50). The line names no stage. Its use, "Idle talk, any standing." (work/T008/design/shop_line_test.json:17), matches the five existing talk lines, which do not change with standing either (npc_dialogue.json, lines 57-61). The GDD wants dialogue tone to follow standing, but that is done by the stage greetings (watcher_lines.json, lines 197-203), so an extra line for any standing breaks nothing.
5. **Tone and voice.** It is short, plain and about coin, like his existing gold-in, goods-out talk line (npc_dialogue.json, line 58; the game file is outside the crew folder, so the quote checker cannot open it and the line is described here, not quoted). It is neither warm nor hostile, which suits "loosely Neutral" (08_Final_GDD_Extracted.txt:349). There is no accepted lore voice for him to break.
6. **Approved or final claims.** None. The file calls itself a proposal: "PROPOSAL - awaiting review; not written into the game" (work/T008/design/shop_line_test.json:6).

## What works
The line points the player toward a real GDD rule (selling him new or rare goods earns favour) without showing the rule's numbers, which is how the GDD wants hidden information handled. It sits as a plain string in the existing pool, so no new code is needed to show it, as the file says (work/T008/design/shop_line_test.json:26).

## Findings
No BLOCKING, MAJOR or MINOR findings.

Verdict: CONSISTENT
