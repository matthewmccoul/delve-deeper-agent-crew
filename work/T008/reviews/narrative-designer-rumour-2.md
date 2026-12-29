version: 1
task: T008 (piece: hobb-rumour, job T008-narr-rumour-2)
author: development-narrative-designer
status: review; any wording here is PROPOSAL (nothing approved, no game files changed)
inputs read: work/T008/briefs/T008-narr-rumour-2.md; work/T008/software_report_sw-hobb-rumour-words.md; work/T008/reviews/narrative-designer-rumour.md (my earlier review); work/T008/fact_finding/hobb-rumour-sendback-analyst.md; game data under Plugins/DelveDeeperContent/Content/Data/: watcher_lines.json (hobb_bands, lines 328-515), seer_lines.json (lines 111-130), npc_dialogue.json (lines 33-46), hobb_lines.json (notes and rumor lines); DDSeer.cpp lines 593-600 (where body rumours come from); temp notes for T008.
evidence label: STATIC (read the files). The filled sentence the test logged ("I'll tell you what I've heard. A chest someone left behind is to the south-west, close by. Or near enough.") is the engineer's EXECUTED result, not mine. I did not see it in game.

## 1. Applied wording
All six useful lines in `hobb_bands`, the six nouns in `hobb_rumour_nouns` and the four words in `hobb_rumour_distance` match my proposal word for word. Every line now has a hearsay frame, uses the shape "{what} is/was to the {direction}, {distance}", and the seer's own `distance_words` are unchanged. The logged sentence reads well, with the capital letter correct. Good to go.

## 2. "someone's body"
Where it comes from: DDSeer.cpp 593-600 adds a "body" thing for any dead hero of this world whose body is lying, waiting or being fetched. So every body Hobb talks about is one of the player's own characters.

"someone's body" is correct English and works as hearsay: Hobb doesn't say whose it is. But it is cold for a man who is "loosely Good" and tied to Brannoc, the god who turns away from people who "walk on" past a fallen neighbour. It also sounds like it could be any stranger, when the player knows it is their own hero.

PROPOSAL: change `hobb_rumour_nouns.body` to **"a fallen adventurer"**. It is exact (every body in the game is an adventurer), kinder, and still doesn't say whose. It fits every line:
- "They say a fallen adventurer is to the north, not far off. Don't tell the bandits I said so."
- "Take this one as a gift. The fellow who told me swore a fallen adventurer was to the east, a long way off."
- At the start of a sentence: "A fallen adventurer is to the west, close by. Or near enough."

Naming the hero (a `{body_name}` blank) is not proposed. It would need a new blank and a ruling on whether the town would know who died (sight rule). Also still open, and not mine to decide: whether Hobb should name bodies at all, or leave that to the seer's paid service. That question is waiting on the lead (analyst file, "Questions for the developer"). If the lead says no, the noun goes away and this swap doesn't matter.

This is a small improvement, not a fault. It doesn't hold up approval.

## 3. npc_dialogue.json `hobb_rumour` (lines 38-44)
No need to copy the new wording over. These are fixed lines with no blanks. They already speak as hearsay ("word is", "they say") and they name no exact place. One line has the same trip-up I flagged before:
- Line 39: "Word is the bandits camp behind a wall..." can first be read as "the bandits' camp". PROPOSAL: "Word is the bandits have made camp behind a wall of the smelter hall. Their boss sits at the stair and wants a toll."
The other four lines read well. I have not checked whether the game still plays this list now that `hobb_bands` exists (the software report says nothing either way). Producer or Software Engineer: confirm it is live before anyone spends time on it.

## 4. hobb_lines.json
The game doesn't read this file (software report line 25). Its rumour lines are the old wording, and its `blanks` note ("Useful rumours use the same words as the seer's lines") is now wrong. The game text doesn't need it changed. To keep the record from misleading the next writer, PROPOSAL, for the Producer to pick one: (a) mark the file superseded by `watcher_lines.json` `hobb_bands`, or (b) copy the six new lines over and change the note to point to `hobb_rumour_nouns` and `hobb_rumour_distance`. I lean towards (a), because one live copy is safer than two.

## Other notes
- `watcher_lines.json` line 329 `_status` still says "except the three rumour lines". It is out of date (also flagged by the Software Engineer). Producer.
- Still open with the Systems Designer: the neutral useful line is never reached, the blur split, whether rumours cost coin, and the cap on asks.

STATUS: built
OUTPUTS: work/T008/reviews/narrative-designer-rumour-2.md
ISSUES: Producer: put to the lead whether Hobb names bodies at all, and if he does, the "a fallen adventurer" swap (PROPOSAL); confirm whether npc_dialogue.json hobb_rumour is still played, and if so the line-39 fix; choose (a) or (b) for hobb_lines.json; fix the _status note at watcher_lines.json:329. Systems Designer: neutral tier, blur, coin, ask cap.

REVIEW: approve
