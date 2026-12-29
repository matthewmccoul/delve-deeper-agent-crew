# Watcher lines (T008, piece: watchers)

version: 0.1 · task: T008 · author: development-narrative-designer · status: PROPOSAL (not approved; for human review)
inputs read: work/T008/briefs/T008-narr-watchers.md; work/lore.md; 08_Final_GDD_Extracted.txt (Watchers and Town Characters; Assessment Consequences; Encounter Choices and Outcomes; Boss Encounter; Runtime AI; Coordination); work/T007/design/watchers.md; work/T007/design/seer-hobb-lines.md; data hobb_lines.json, watchers.json, npc_dialogue.json, figure_ore_lift_quest.json, words.json (shop lines)
evidence: STATIC (inspection and JSON parse only; no game run, no text seen in Unreal)

## What is here
`work/T008/design/watcher_lines.json` holds:
- **Mysterious Figure**: six errands (three slay, two bring, two report, one of each kind covered; `fig_*` ids). Each has a cold and a warm offer, an accept line, a done line and a not-done-yet line. Plus five "gives nothing" lines (the usual case) and reward lines (none, or a rare item). He never says why.
- **Shopkeeper**: a greeting for each of the five stages, and three lines each for a haggle won and a haggle lost.
- **Hobb Teague** (internal id `beggar`): three rumours per stage, from wrong (hostile) through vague (threatening, neutral) to clear (friendly) and useful (allied). Some name a god or the watchers' feelings. He never promises a rumour is true.
- **Gods** (PROPOSAL): Good = Brannoc, the Hearth-Keeper; Neutral = Quill, the Tally-Keeper; Evil = Vauthe, the Hollow Eye. Each has a one-paragraph nature (fitted to lore.md and the GDD's alignment ideas), values, likes and dislikes in text, a player-seen line for favour and disfavour, and five authored intervention lines (loot, check, placement, for and against).

## Blanks
The game fills every price, item, creature, place, gold amount, day count, god name, check and watcher name. The full list is `meta.blank_list` in the JSON: `{creature} {item} {node_name} {what} {direction} {distance} {price} {gold} {reward_item} {days} {god_name} {check} {npc_name} {hero}`. No value is hard-coded.

## Open items
- **Gods' identities**: TBD in the GDD. Names and natures are PROPOSAL until the user approves. Owner: user (approval), Narrative Designer (revisions).
- **How watchers learn events (GDD NC-F3)**: not settled. The Hobb rumours assume he hears the square's talk; the Figure assumes he sees the grate. Raised, not invented. Owner: Producer, Systems Designer.
- **Hobb band reach**: hostile is reached only by falling and allied only by rising (from T007 seer-hobb-lines). The hostile and allied rumours may rarely show. Owner: Systems Designer (rules), Narrative Designer.
- **Errands**: six are proposed; the quest file (figure_ore_lift_quest.json) has one. Which errands are used, the reward chance and when offers appear are for the Systems Designer. The rare-item chance is TBD, not set here.
- **Intervention lines**: they describe authored options only. The Systems Designer must confirm each option exists; the lines are not mechanics.
- **Shopkeeper stage line**: the greeting line uses {hero} and {item}; the game must fill them or fall back to words.json shop_greeting.
- **CSV string table**: the GDD output for game text is CSV (string_id, speaker, context, text, status). Not written yet; this JSON is the source. Owner: Narrative Designer, after the user approves wording.
- **Hobb id**: the internal id stays `beggar` in data files, per the temporary note (the game text says Hobb Teague).
- **Playtest**: no line has been seen in game. Owner: QA Tester.

## Decided for you (not decided by me)
- Names of the three gods (Brannoc, Quill, Vauthe) are proposals only.
- The six errands and their wording are proposals; the game chooses which apply.
- No line states a price, reward chance, score, stage or coordinates.

STATUS: built
OUTPUTS: work/T008/design/watcher_lines.json, work/T008/design/watcher_lines.md
ISSUES: gods' names and natures need user approval (user); learning of events, NC-F3 (Producer, Systems Designer); errand set and reward chances (Systems Designer); Hobb band reach (Systems Designer); CSV string table not written (Narrative Designer, after approval); no in-game check (QA Tester).
FACT-FINDERS: CTP - question whether watchers can plausibly know the events each line claims (Hobb hears the square; Figure watches the grate), since GDD NC-F3 leaves this open and the lines assume it.

`hostile_no_offer` (three lines): what the Mysterious Figure says to someone he is hostile to, who asks for work. He offers none.
