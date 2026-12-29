Version 0.1 | Task T008 | Author: development-systems-designer (piece: haggle, review) | Status: reviewed (first look, design review only; not seen-working)
Inputs read: work/T008/briefs/T008-sys-haggle-look.md; work/T008/briefs/T008-sw-haggle.md; work/T008/software_report_sw-haggle.md; Saved/Screenshots/T008/t008_haggle_test_results.txt (13 rows); work/T008/design/talk_rules.json (section "haggle"); work/T008/design/screens.md (section 5); work/T008/design/watchers.json (shopkeeper and Quill entries); work/T008/design/watcher_lines.json (shopkeeper haggle_won / haggle_lost); the GDD extract by grep ("haggl", "shopkeeper", "Charisma", "Haggling"); Source/DelveDeeperTest/DDGameStore_Haggle.cpp (read by the Read tool; the shell is limited to python3).
Evidence labels: STATIC (code read and design compared); EXECUTED (the 13-row harness run, rows file read). Not run by me: no editor run, no picture viewed.

## 1. Does it follow the design?

| Design point (source) | What the code does | Verdict |
|---|---|---|
| Once per in-game day (GDD "Loot, Resources, and Town Services"; talk_rules.json haggle.limit) | Refused when HaggleDay == GetDay(); a win and a loss both use the day | Follows. EXECUTED rows 3, 5, 8, 12 |
| Chance = 50 + 5 x CHA mod + 5 x shopkeeper stage, clamp 5..95 (talk_rules.json haggle.roll_pct) | Same formula, CHA only | Follows. STATIC |
| Won: buy 10% cheaper, sell 10% dearer, for the rest of that day (talk_rules.json haggle.success) | HagglePriceFor: buy x0.90, sell x1.10, only while HaggleWonToday() | Follows in code. The price effect itself is not checked in any test row (see 2a) |
| Lost: no change; no second try that day (talk_rules.json haggle.failure) | bHaggleWon=false; HaggleDay saved, so retry refused | Follows. EXECUTED rows 5, 12 |
| Next morning, may try again (brief) | HaggleDay != new day, so allowed | Follows. EXECUTED row 8 |
| Hostile shopkeeper = Haggle unavailable (screens.md 5.2) | CanHaggle false at stage -2; button shows a reason line, not greyed | Partly follows; known and queued |
| Won and lost both recorded as deeds for the night's judging (watchers.json shopkeeper and Quill) | AddDeed "haggle:won" / "haggle:lost" | Follows. Deed points are in watchers.json (see 3) |
| Shopkeeper's latest assessment sets the rate (GDD) | Stage read from watcher band; the shopkeeper watcher has no state yet, so it is always 0 | Not yet joined; known and queued |
| "Using stats, roles, and the shopkeeper's latest AI assessment" (GDD) | Stats: CHA only. Roles: not used | Gap, see 2c |
| Shopkeeper speaks on won / lost (watcher_lines.json shopkeeper.haggle_won, haggle_lost) | Placeholder words in words.json; the real lines are not wired | Gap, see 2d |

Overall: the rule is what the design says. Once a day, the win kept for the day, the loss closing the day, the morning reset, and the deed records all follow the talk_rules.json haggle entry and the GDD. Nothing in the code contradicts the design.

## 2. What I would change or check (no rejection needed for these)

a. Show the price effect in a test. The rows check the haggle flag (won / lost / day), not the price. Add one row per win: the buy price of one item before and after, expected 90% of base (integer floor, min 1), and the sell price 110%. Also check that the price on the shop list is the same number the hero is charged. The engineer says ShopBuy and ShopSell use HagglePriceFor, and the "(haggled)" marker is in DDMenuShop; neither is seen in play. If the list shows the base price while the charge is the discounted one, the hero will feel cheated, so this is the first thing I would test.

b. Picture. The brief asks for one picture of the won state. The one taken shows the town and the prompt, not the shop page, the Haggle button or the won line. Without it the won state is not seen. This is a test gap, not a design fault. The Producer decides whether a short shot run is worth it now; the engineer's report already asks for it.

c. Roles. The GDD says haggling uses "stats, roles, and the shopkeeper's latest AI assessment". The code uses CHA only, and roles are not defined in the GDD or the design files. Recommend: keep CHA only until roles are defined, and log "roles: not defined" as an open item for the Systems Designer. Charisma-only is a PROPOSAL, not an approved rule.

d. Words. The won and lost lines are placeholders. The real lines exist in watcher_lines.json (shopkeeper.haggle_won, haggle_lost, three each). Those lines need a picker that fills {price}, {item} and {hero}. Owner: Software Engineer (picker), Narrative Designer (words are already written).

e. Stale stub. npc_dialogue.json "Haggle" entry says "(Haggling is not finished yet.)" and the line "Ask me again when the scales are straight." This would contradict the working haggle if it shows in talk. Owner: Narrative Designer / AI Integration Engineer. Already flagged by the engineer.

f. Group sales. talk_rules.json says a group's buy price is the higher of the stage factor and "the shop's current sell price incl. any haggle bonus". That path is not in this piece. When the group-sale piece is built, it must use HagglePriceFor, or the two paths will disagree.

g. Numbers. The 50 base, 5 per CHA step, 5 per stage step, the 5..95 clamp, and the 10% change are PROPOSAL values from talk_rules.json (the file calls them "unchanged from version 2"). They are not user-approved. As you asked, I do not reject for them. Easy to change in one place (the constants in DDGameStore_Haggle.cpp and the rules file).

h. Shopkeeper standing from haggling. The haggle:lost deed (-1 a night, watchers.json) is marked PROPOSAL and is not in the GDD. It is a fair-sized loop: a loss lowers the shopkeeper's score, which lowers the next chance by 5 per step. Keep it as PROPOSAL until the user says yes or no.

i. Gods. The GDD and watchers.json let a god give +1 on haggling checks until the next day. Not wired here, and it does not need to be for this piece. Note it for the god pieces.

## 3. Items that go with the rule (not reviewed here)
- watchers.json shopkeeper: haggle:won +1, haggle:lost -1 (PROPOSAL), each once a night. Quill (the ledger watcher) gets haggle:won +2. These are the right deeds; the points are PROPOSAL.
- The save fields (haggle_day, haggle_won) and the load defaults are as the engineer describes.

## 4. Test notes
- 13 of 13 rows PASS; the script finished cleanly. Good evidence that the once-a-day gate, the save and the morning reset work in play.
- The item click always reports True, so it proves nothing on its own (the engineer says the same).
- The test script (Tests/t008_haggle_test.py) and its rows file are outside the brief's named paths; the engineer took the exception for the test run. Producer to record.
- Known false-pass: dd_moves.talk() in the harness (engineer's note). Not this piece's fault, but it means talk rows need a second look.

## 5. Verdict
The design is followed: once a day, the chance formula, the win as a 10% change for the day, the loss closing the day, the morning reset, and the deed records. The gaps (price check, shop picture, roles, real lines, stale stub, shopkeeper stage) are known, small, and sit in named owners' hands. None is a wrong design or a broken rule.

REVIEW: approve
