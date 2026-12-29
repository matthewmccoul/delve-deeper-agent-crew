# Decisions: two sets of words (T008-nar-decide)

- version: 1
- task ID: T008-nar-decide (piece: decisions)
- author role: development-narrative-designer
- status: crew decisions, made because the lead told the crew to make them. They are not the lead's words and not lead approvals. The god names (Brannoc, Quill, Vauthe) are still PROPOSAL.
- inputs read: brief `work/T008/briefs/T008-nar-decide.md`; the GDD parts my role file names; T008 temp notes; `work/T008/design/decisions-rules.md`; `work/T008/design/watcher_lines.json` (gods, morning_after); `work/T008/briefs/T008-sw-night.md`; code: `DDMenuShop.cpp` (AddTownTalks, lines 592-607), `DDWatchers.cpp` (NoteMorning, PickMorningLine, PlaceGift, MorningLines), `DDGameStore_Play.cpp` (gift drop, lines 1059-1076), `DDGameStore.cpp` (LogEvent); data: `watchers.json` (gift lists), `monsters.json` (names).
- evidence: STATIC (I read the code and data). I ran nothing. I searched the reference bake (`/mnt/c/Users/matth/DelveDeeperTest_bake`) for a morning page or god gift and found neither, so it settles nothing here.

## 1. What a player notices when a god leaves a gift

**Decision.** The player notices a gift twice, and the god's standing is never shown either time:
1. **On the morning after the gift is placed**, the morning page shows one veiled line in that god's voice. It names the kind of creature that carries the gift, so the player can choose to hunt it, but it does not name the item. It goes first on the page, ahead of any band-move lines, and it still counts toward the page's limit of three lines.
2. **When that creature is killed**, the item drops in its own pile (the game already does this), and the message log shows one plain line that names the item and the creature but not the god.

The game never shows a "gift from X" banner, an icon, a favour meter or a god's name on the item.

**Words to show.** `{monsters}` is the creature's name in lower case with an "s" added: "cave crawlers", "ore golems", "mine wraiths". I use the plural so no line needs "a" or "an". `{monster}` is the singular name in lower case. `{item}` is the item's display name.

Morning page, gift placed (one line, from the god who gave it):
- god_good (Brannoc): `A lamp in the square is left burning past dawn, as if for someone still out. One of the {monsters} below is carrying something meant for you.`
- god_neutral (Quill): `A sum is entered on the credit side of an unseen ledger. One of the {monsters} below is holding what is owed to you.`
- god_evil (Vauthe): `The grate hums low this morning, pleased with itself. One of the {monsters} below has been given something for you, and will not part with it alive.`

Message log, gift found (all gods use this line):
- `The {monster} drops something it had no business carrying: {item}.`

These replace `intervention_lines.loot_for` for Brannoc and Vauthe in `watcher_lines.json`, which name the item and which no code reads. Quill's `loot_for` describes the loot-bias action, not this gift, so it stays as it is.

**Why.** The GDD says daily changes are "communicated through demeanor and dialogue", and its revision record rejects "explicit displays" because "hidden information is the point". A line in the god's voice is dialogue, like the morning lines the page already shows. The GDD says gods "put specific items in the possession of specific creatures". That only means something to the player if they can tell which creatures to look for, so the line names the kind and keeps the item a surprise. The voices match each god's existing lines: Brannoc's lamp, Quill's ledger, Vauthe's grate. A careful player connects the omen with the odd drop and learns that a god is fond of them. That is the GDD's idea of perceptible but hidden.

**What the game does today.** `PlaceGift` (DDWatchers.cpp:789-820) places the gift and writes only a developer log line. The kill drops the item as its own pile (DDGameStore_Play.cpp:1059-1076). The only line written there is `LogEvent`, which goes to the developer log, not to the player. To the player, the gift looks like a random extra drop, and nothing ever hints that it exists.

**To build (small, Software Engineer).**
- In `PlaceGift`, add a record to `GMorning` with the god's gift line, `{monsters}` filled in. Give it the highest magnitude so `MorningLines()` puts it first.
- In the gift drop loop, add one player message (through `Say` / `OnMessage`, the same way other loot messages reach the log) with the found line.
- Put the four lines in `watcher_lines.json`, as `gods.<id>.gift_placed` and a shared `gift_found`, or hard-code them for now. Either is fine for the demo.

## 2. What the morning page says when nobody's standing changed

**Decision.** Replace "Nothing you did was noticed." with a quiet line that admits nothing and denies nothing. The page shows one of three lines, chosen by day number modulo 3, which is how the other morning lines are already chosen. If rotating them is any trouble, showing only the first is acceptable.

**Words to show** (under the existing title "Day N - The town talks"):
1. `The town goes about its morning. If anyone marked what you did, they are keeping it to themselves.`
2. `Smoke from the chimneys, carts at the mine mouth. Nobody has a word for you this morning. That is not the same as nobody watching.`
3. `A quiet morning. The shop unbolts its door, Hobb counts his coins, and the drain says nothing. Whatever was seen is being kept.`

**Why.** "Nothing you did was noticed" is false and gives too much away. All seven watchers assess every night. A score can move inside its band, and the page only speaks when a band changes. The GDD's tagline is "Even in the dark, someone is always watching". The old line tells the player that the watchers saw nothing, which breaks the tagline and reveals hidden state. The new lines are true in every case: no deeds, small moves inside a band, or a band move that has no line of its own (the open "lands on neutral" gap in `watcher_lines.json`). Earlier, the checker flagged the old line for failing the "fitting words" done-means in sw-night. The Producer, not the lead, chose that wording in `T008-sw-night.md`, so the crew may change it.

**What the game does today.** `AddTownTalks` (DDMenuShop.cpp:598-601) shows "Nothing you did was noticed." when `MorningLines()` is empty.

**To build (tiny, Software Engineer).** Change that one string in DDMenuShop.cpp:600 to the three lines above, chosen by `Day % 3`. They can live in `watcher_lines.json` as `town.morning_quiet`, or in the code for now.

## Test criteria for QA
1. Make a god friendly, then pass nights until a gift is placed. The next morning page shows that god's gift line first, with a real creature name in the plural and no `{` left. It names no item.
2. Kill that creature. Its item lies in its own pile, and the message log shows "The <creature> drops something it had no business carrying: <item>." with no god's name.
3. After a night on which no band moved, the morning page shows one of the three quiet lines. "Nothing you did was noticed." no longer appears anywhere.

STATUS: built
OUTPUTS: work/T008/design/decisions-words.md
ISSUES: see the reply.
