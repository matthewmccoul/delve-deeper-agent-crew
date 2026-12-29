version: 0.1
task: T008
piece: seer
author: development-systems-designer
status: review (first reviewer of the seer's paid reading)
inputs read:
- work/T008/briefs/T008-sys-seer-look.md
- work/T008/seer_play_report.md
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Saved/Screenshots/T008/t008_seer_test_results.txt
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDSeer.cpp and DDSeer.h (STATIC)
- /mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDRules.h (SeerPrice 8, SeerChance 75)
- Plugins/DelveDeeperContent/Content/Data/seer_lines.json
- Plugins/DelveDeeperContent/Content/Data/dungeon_layout.json (ore_lift, boss, descent positions)
- Plugins/DelveDeeperContent/Content/Data/hidden.json (20 hidden spots)
- 08_Final_GDD_Extracted.txt: "Watchers and Town Characters" (Seer), "Systems" (Time, Recovery), "Shop/Haggling" (price context)
- Temp notes t008-reviews, t008-town-daylight, t008-giant-chests (mended 10:10 AM; old pictures not used as evidence of light or colour)
evidence label: EXECUTED for the paid reading in the game (4 runs; final run 9/9 PASS, log line `DDEVENT seer_read c1 ok kind=hidden blur=1 day=1`). STATIC for hint truth, the failed-vision path and the second-read-same-day path (code read only, not played). Not run by me: no build, no game launch.

## What was asked
1. Does the seer follow the GDD?
2. Is a hint true, so it points at something really on the floor?
3. Does a failed vision, and trying again, do what the design says, as far as the code shows?

## 1. Follows the GDD: mostly yes
Matches the GDD:
- Not AI: the seer is authored lines plus code. The lines are fixed text with blanks {price}, {direction}, {distance}, filled by the game. No LLM text. (GDD: "Seer (not AI)").
- For gold: costs 8 gold, Charisma-adjusted via the shop rule (SeerPrice, DDRules.h:69). Played: gold 33 -> 25 (EXECUTED).
- "Approximate information": direction in 8 compass points, distance in words (very near / not far / good walk / far), and one-step blur on 25% of readings. Matches "give or take".
- The reading is about where things are: ore lift, a hidden spot, the boss, and (in code) the hero's own body.

Gaps against the GDD (the GDD says "such as", so these are polish, not failures):
- G1. No standing reading. The GDD names "the adventurer's general standing with a god or a faction" as something she can tell. seer_lines.json has no standing line and DDSeer.cpp has no pool entry for it. Polish item; needs the god and faction data from the AI pipeline, so it waits on that.
- G2. Monsters are not hinted except the boss. The GDD lists "monsters" first. The pool has no ordinary monster spots. Polish.
- G3. Chests are in seer_lines.json (`chest`, 3 lines) but not in the pool. Polish.
- G4. Stairs up: `stairs_up` lines exist, but there is no source for the up-stair in the files and it is not in the pool. Correctly left out. Owner: World Designer to confirm the up-stair exists before it is added.

Rules that the code and lines set, but the GDD does not state (they are PROPOSAL, not approved):
- P1. One reading per in-game day (`seer_read` deed, LastDay check). GDD is silent. The lead's and user's words are silent. PROPOSAL, needs the user's approval.
- P2. Failed vision costs half the price and uses up the day. GDD is silent. PROPOSAL, needs the user's approval. Systems Designer note: a fail that still takes gold is a real choice for the player; keep it, but it must be approved.
- P3. Gold is not taken when she has nothing to say (`nothing_left`) or when the player has too little gold (`no_money`). Played: no charge (EXECUTED). Fine.

## 2. Is a hint true? Yes at STATIC level, with one gap
Checked against dungeon_layout.json and hidden.json:
- ore_lift: pos (6400, 2400). The pool uses this id directly. True. The direction and distance are computed from the real position, so they point at the lift. (STATIC)
- boss: `boss_room_bandit_boss` pos (6400, 4800). Only while he is alive; a dead boss is not in the pool. True. (STATIC)
- hidden: 20 spots in hidden.json, each with a real pos. The pool skips spots the hero has already found. The positions are spread over the floor. Hidden spots tied to doors (hid_17..hid_20) sit near their door pieces (e54, e131, e133, e148). True within the floor's rounding. (STATIC; the floor was not walked to confirm each spot is reachable.)
- own body: uses the hero's body position while Lying or Waiting. The code is right. But see gap B1.
- Blur: one step of error on 25% of readings. A blurred hint can point at a neighbouring cell; that is what "give or take" means. Acceptable. Note: the 25 is hard-coded in Read() (line ~484) and `kBlurPercent` (line 26) is unused. Polish: use the constant.

Gaps found:
- B1. `hints.body` is read by the code (DDSeer.cpp ~398: `Lines("hints.body").Num() > 0`) but is NOT in seer_lines.json (checked: only `hints.ore_lift`, `hints.hidden`, `hints.boss` exist). So a body hint is silently never offered. Not a false hint, but a missing piece: the body pool entry does nothing. Owner: Narrative Designer to write the body lines; the engineer to confirm the key name. Not a reject: the hints that do appear are true.
- B2. Boss spot id: the code notes "spot id to confirm" (ISSUES in the code). The id `boss_room_bandit_boss` matches dungeon_layout.json, so the check passes. Owner: engineer to remove the note.
- B3. "very_far" is in distance_words but unused (the code returns far for 14+). Polish.
- B4. The lines say "far, very far" as two words; the code joins them. Confirm with the Producer. Polish.

## 3. Failed vision and retrying: as the code shows, yes; not played
The code (STATIC, DDSeer.cpp Read(), ~444–503):
- Second read the same day: returns `already_read_today` (line ~458). No charge. Matches P1.
- Too little gold: `no_money`, no charge. Played: 3 gold, nothing taken (EXECUTED).
- Empty pool: `nothing_left`, no charge.
- Success roll: Percent(Rng, SeerChance=75). Failure: AddGold(-(Price/2)) = -4, log `seer_read ... fail`, returns `vision_fail`, and the day is marked used (MarkSeerRead). So a failed vision costs 4 gold and blocks a retry until the next day. The retry is blocked, not charged.
- Pass: AddGold(-8), AddSeerHint, log `ok`.

What is NOT tested: the fail branch and the second-read branch were never run in the game. The STATIC reading is consistent with P1 and P2. Owner: QA to run a fail roll (set the chance to 0 in a test) and a second read the same day. Until then, mark the failed-vision path STATIC.

## Verdict on the three questions
1. Follows the GDD: yes for the core (non-AI, gold, approximate, Charisma price). Standing and monsters missing: polish.
2. Hints true: yes (STATIC). One missing key (B1): body hints never appear. Not false.
3. Failed vision and retry: as the code shows, yes; not run in play. Half-price fail and one-per-day are PROPOSAL and need the user's approval.

## Polish list (rough is fine; these are later)
- G1 standing reading (waits on god/faction pipeline)
- G2 ordinary monster hints
- G3 chest hints
- B1 hints.body lines (Narrative Designer) and key name check (engineer)
- B2 remove "spot id to confirm" note (engineer)
- B3 remove unused very_far or use it
- B4 confirm "far, very far" wording (Producer)
- Use kBlurPercent instead of the hard-coded 25 (engineer)
- Note: "hidden" lines in seer_lines.json use the placeholder text in hidden.json for hid_17..20 ("[placeholder: found line ...]"). Those are the found lines, not the seer's lines; Narrative Designer to write them.

## For the user (decision, not mine)
- P1 (one reading per day) and P2 (half-price, day used, on a failed vision) are PROPOSAL. They need your words before they are rules.

## Requests
FACT-FINDERS: CTP - Ask whether the failed-vision rule (pay half, lose the day) and one-reading-per-day are what the design means by "a chance to tell", since the GDD text does not say. Needed because it changes the player's gold and time choices, and nobody has decided it yet.

REVIEW: approve - The seer reads, charges gold, and her hints point at real things on the floor (STATIC) and match the GDD's approximate, non-AI form; the gaps (standing, monsters, body lines, untested fail path) are rough and listed for polish, not wrong.
