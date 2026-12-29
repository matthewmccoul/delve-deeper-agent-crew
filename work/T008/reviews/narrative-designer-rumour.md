version: 1
task: T008 (piece: hobb-rumour, job T008-narr-rumour)
author: development-narrative-designer
status: review + PROPOSAL wording (nothing here is approved; no code or data changed)
inputs read: work/T008/briefs/T008-narr-rumour.md; work/T008/software_report_sw-hobb-rumor-2.md; work/T008/fact_finding/sw-hobb-rumor-2.2-ctp.md; game data watcher_lines.json (hobb_teague, lines 330-515), seer_lines.json (distance_words, what_nouns, lines 111-143), hobb_lines.json (notes, voice); watchers.json Hobb profile; temp notes t008-hobb, t008-job; GDD parts named in my role file.
evidence label: STATIC (read the data) and SIMULATED (filled every proposed template with every noun and distance in python3 and read the results; printed to the console only, no log file). Not seen in game.

## What is wrong with the wording now

1. **"Word is {what} lies..." trips the reader.** "Word is the ore lift lies to the south" first parses as "the word is 'the ore lift'". The verb "lies" also fits a chest or a body, not "a monster" or "the bandit boss", which move.
2. **The seer's distance words don't follow a comma.** They were written for the seer's own sentences. Tacked on after a comma they make "...to the south, far." and "...to the south, a good walk." Only "very near" and "not far" read well.
3. **Some useful lines state the place as fact.** Hobb's voice rule (hobb_lines.json notes; watcher_lines.json sight_rule) says rumours are hearsay, "'they say' or 'word is', never promised as true". Friendly "Keep this to yourself. {what} lies..." and allied "Take this one as a gift. {what} sits..." break it. This matters more now that friendly lines can be blurred (wrong 1 time in 4).
4. **The nouns are flat.** "a hidden thing" and "a monster" sound like a game readout, not like Hobb. "a chest" is fine but has no colour.
5. **The neutral useful line is never said.** The software report (line 36) says neutral is not in `AllowedTiers`. I give it a wording anyway, in case the Systems Designer opens neutral up.

## PROPOSAL: wording

One sentence shape for every line: **`{what} is to the {direction}, {distance}`**. "is" fits every noun, whether it moves or not, and every line has a hearsay frame. The game's capitalising at sentence start is kept, and the blanks are filled as they are now.

### PROPOSAL: rumour nouns (new key, e.g. `hobb_rumour_nouns`, or replace `what_nouns` in seer_lines.json)
| kind | now | PROPOSAL |
|---|---|---|
| ore_lift | the ore lift | the old ore lift |
| chest | a chest | a chest someone left behind |
| hidden | a hidden thing | something hidden |
| boss | the bandit boss | the bandit boss |
| body | a body | someone's body |
| monster | a monster | something with teeth |

All are singular, so "is"/"was" always agree. None claims more than hearsay could know.

### PROPOSAL: rumour distance words (new key, e.g. `hobb_rumour_distance`; the seer keeps its own)
| step key | seer now | PROPOSAL for rumours |
|---|---|---|
| very_near | very near | close by |
| not_far | not far | not far off |
| good_walk | a good walk | a fair walk off |
| far | far | a long way off |

### PROPOSAL: lines (watcher_lines.json, hobb_teague.rumor, tier useful)
| stage | now | PROPOSAL |
|---|---|---|
| neutral (not reached) | Word is {what} lies to the {direction}, {distance}. Don't tell the bandits I said so. | They say {what} is to the {direction}, {distance}. Don't tell the bandits I said so. |
| friendly 1 | I'll tell you what I've heard: {what} is to the {direction}, {distance}. | I'll tell you what I've heard. {what} is to the {direction}, {distance}. Or near enough. |
| friendly 2 | Keep this to yourself. {what} lies to the {direction}, {distance}. | Keep this to yourself. They say {what} is to the {direction}, {distance}. |
| allied 1 | Here's one I heard. {what} lies to the {direction}, {distance}. | Here's one I heard from someone who'd know. {what} is to the {direction}, {distance}. |
| allied 2 | Listen close: {what} is to the {direction}, {distance}. You didn't hear it from me. | Listen close. They say {what} is to the {direction}, {distance}. You didn't hear it from me. |
| allied 3 | Take this one as a gift. {what} sits to the {direction}, {distance}. | Take this one as a gift. The fellow who told me swore {what} was to the {direction}, {distance}. |

Friendly lines hedge more ("Or near enough") because they may be blurred. Allied lines sound more sure ("someone who'd know", "swore") but are still hearsay. That matches the GDD: rumours become "more accurate and more helpful the more the beggar likes the adventurer".

Samples (SIMULATED fill):
- "I'll tell you what I've heard. Something with teeth is to the north-east, a long way off. Or near enough."
- "Listen close. They say the bandit boss is to the north-east, a fair walk off. You didn't hear it from me."
- "Take this one as a gift. The fellow who told me swore someone's body was to the north-east, close by."
All 36 combinations (6 lines × 6 nouns, mixed distances) read as correct English.

## Notes for others (not mine to decide)
- Software Engineer: if adopted, the rumour fill should read the rumour noun and distance keys, not the seer's `distance_words`, so the seer's own lines don't change. The test row `rumour useful filled` matches against the templates, so it needs the new text. The game capitalises "{what}" after ". ", which all the new lines rely on.
- Systems Designer: whether neutral gets useful rumours; the blur split; whether rumours cost coin; whether asks are capped. The CTP (sw-hobb-rumor-2.2) found no cap, so a friendly player can ask until the blur misses.
- "someone's body": this names the player's own dead characters. If a kinder or more exact noun is wanted ("a fallen adventurer"), it is a one-word swap.
- The hobb_teague `rumours_by_stage` block (watcher_lines.json lines 232-320) uses `{what} lies {direction}` too (line 287, with no "to the"). The game reads the `rumor` lists, so I left that block alone. Whoever owns it should say whether it is still live.

REVIEW: reject - the current useful-rumour sentence misparses ("Word is the ore lift lies"), uses seer distance words that break after a comma ("south, far."), and two lines state places as fact against Hobb's hearsay rule; PROPOSAL wording above.
