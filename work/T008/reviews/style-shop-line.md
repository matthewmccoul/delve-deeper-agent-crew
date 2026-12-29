Read check:
- work/T008/review_briefs/T008-style-shop-line.md: 8 lines
- work/T008/design/shop_line_test.json: 30 lines (the candidate)
- work/inputs/style_guide.md: 150 lines
- work/inputs/references/information_rules.md: 12 lines (section 7, rules I1 to I7)
- work/inputs/references/old_module_blurbs.md: 125 lines (section 8 reference, tag 6)
- work/inputs/references/earthsea_passages.md: 26 lines (section 8 reference, tag 6)
- GDD: 08_Final_GDD_Extracted.txt, loaded in full as session context (Shopkeeper, Haggling, Assessment Consequences, PP-F1)
- work/inputs_pictures/: all 40 images viewed (dungeon_stills_01 to 06, eq1_gallery_01 to 25, typography_refs_01 to 03, ui_refs_01 to 07)
- work/placeholders.csv: not read. The candidate is a text line, not an asset, so the register does not apply.
- Not read: work/T008/reviews/critic-shop-line.md (the first review; outside my cost rule), mordor_top20_visual_effects.md and dnd35_top20_vivid_spells.md (tag 5/6 spell-effect descriptions; they are about magic being shown, not idle shop talk).

Evidence: STATIC (I read the line). Nothing was run, and nothing in the game project was touched.

# Style report

- Candidate: `shopkeeper_talk_06` in work/T008/design/shop_line_test.json, a proposed 6th line in the shopkeeper's "Talk to the shopkeeper" random pool (status PROPOSAL, not written into the game, as the lead asked).
- Type: dialogue (one NPC line).
- Round: 1.
- The line: "Bring me something I've never had on these shelves, and I'll pay you fair for it. Rare goods are the only kind that still surprise me."

| Rule | Result | Reason |
|---|---|---|
| N1 | partial | N1 asks for terse, concrete and a little wry. The line is terse, and "Rare goods are the only kind that still surprise me" has a dry, jaded wryness, but its nouns are abstract ("something", "rare goods"); "shelves" is the only physical detail, and N1 wants "specific physical detail rather than adjectives". |
| N2 | pass | N2: no modern slang, meta joke or real-world reference; "pay you fair" is old-fashioned trade speech, not modern. |
| N3 | pass | N3: the sentences are 16 and 10 words (under about 20 each), and the whole line is 26 words (under about 30). |
| N4 | pass | N4: no exclamation mark, which is right for a calm idle line from a non-threatening NPC. |
| N5 | not checked (n/a) | N5 covers lines with blanks; this line has none (`"placeholders": []`), and none is needed. |
| N6 | not checked (n/a) | N6: no violence in the line. |
| Shopkeeper voice (section 6 table, no ID, not scored) | mostly fits | "Practical, transactional": yes, it is an offer to buy. "Warmer when the player ... sells rare items": this is that warmth exactly. "Talks in prices and condition of goods": only loosely ("pay you fair"; no price, no condition). "Politely oily": a little straight and honest-sounding rather than oily. |
| I1 (HARD) | not checked (n/a) | I1: no enemy is involved. |
| I2 (HARD) | pass | I2: no number, bar or meter; his regard shows only through what he says, the channel the GDD keeps (PP-F1: "shown through demeanor, dialogue"). |
| I3 (HARD) | pass | I3: it does not state a score or stage, and it does not reveal the mechanic. He states a taste ("Rare goods are the only kind that still surprise me") the way the GDD gives monster groups preferences ("loves gold"); it never says favour rises, by how much, or that haggling changes. |
| I4 | pass | I4: it gives away no trap, secret door or hidden loot. |
| I5 | not checked (n/a) | I5: this is not the seer. |
| I6 | not checked (n/a) | I6: no god is mentioned. |
| I7 | not checked (n/a) | I7: this is not a message-log entry. |

Technical (not scored): the JSON is well formed in its fields (string_id, speaker, context, text, placeholders, placement). The string_id `shopkeeper_talk_06` follows the numbering of the five existing pool lines named in `placement`. It is a plain string, matching the pool's format.

Category scores:
- Dropped: Palette (15), Typography (10), UI shape and layout (15), Materials and environment (15), Animation and effects (10). The candidate is a text string with no rendering, colour, typeface, layout, material or effect, so P1 (HARD) and T1 (HARD) do not apply to it. Kept weights: N 25 + I 10 = 35.
- Narrative tone and voice: rescaled weight 25 x 100 / 35 = 71.43. Rules checked: N1 to N4 = 0.5 + 1 + 1 + 1 = 3.5 of 4. Score 71.43 x 3.5 / 4 = **62.50**. It loses only the half point on N1, for abstract rather than physical detail.
- Information rules: rescaled weight 10 x 100 / 35 = 28.57. Rules checked: I2, I3, I4 = 3 of 3. Score 28.57 x 3 / 3 = **28.57**. It hints at the shopkeeper's taste without exposing any hidden value.

Overall score: 91

What to change (optional polish; none of it is required for this verdict):
1. N1: "Describe things with specific physical detail rather than adjectives." Swap one abstract noun for a thing he could hold or price. For example, give "something" or "rare goods" a concrete example ("a blade with dwarf-marks", "a stone I can't name"), keeping the line under about 30 words (N3).
2. Shopkeeper voice ("talks in prices and condition of goods", "politely oily"): "pay you fair" could lean oilier and more ledger-minded (a word about weight, polish or coin), so that he sounds like a man who will still get the better of the deal.

Reference comparison:
- old_module_blurbs.md: the line shares the blurbs' direct address to the adventurer ("Is it your turn to dare The Haunted Halls?"; "Bring me something...") and their plain hook. It is far quieter than their dread, which is right for an idle shop line in a daylit town. The Undermountain blurb (Khelben's dry warning, "more absurd than kicking a sleeping dragon in the nose for sport") is the closest in wry, worldly tone; Khelben earns his wryness with a concrete image, which is the one thing this line could add (see N1).
- earthsea_passages.md: it matches Le Guin's plain, declarative register and the small late turn. The first sentence is a plain offer, and the second pays it off with a glimpse of the man ("the only kind that still surprise me"). That is a modest version of the "holding back until a late payoff" the reference shows.
- Images: none applies directly to a text line. For setting, the shop sits in the daylit town that the temp note ties to eq1_gallery_23.jpg (Claw of the Dragon: warm timber, open sky). A merchant who has seen everything cross his counter fits that busy frontier mining town.

Verdict: accept
