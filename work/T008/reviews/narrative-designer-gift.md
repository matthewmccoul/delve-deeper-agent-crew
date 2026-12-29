# Review: god gift item and creature lists, and a player-facing hint

- Version: 1
- Task: T008, piece: watchers (brief `work/T008/briefs/T008-narr-gift.md`)
- Author role: development-narrative-designer
- Status: review findings; every line below is PROPOSAL, nothing here is approved
- Inputs read: `watchers.json` lines 283-451 (Plugins/DelveDeeperContent/Content/Data); `watcher_lines.json` gods block (lines 518-611); `monsters.json`; `items.json` rows for the ten gift items; `DDWatchers.cpp` PlaceGift and JudgeOne (lines 785-909); `DDGameStore_Play.cpp` lines 1017-1032; the engineer's reply in `agent_design/tests/logs/T008-sw-god-gift__20261227T001725Z.json`; GDD parts named in my role file
- Evidence: STATIC (I read the files). Nothing was run in Unreal.

## 1. The item lists fit the gods, with one change suggested

| God | Items now | Fits the voice? | Suggestion (PROPOSAL) |
|---|---|---|---|
| Brannoc, Hearth-Keeper (Good) | con_potion, shd_round, arm_leather, hlm_iron | Yes. Healing and protection match "care for the vulnerable". | Keep. |
| Quill, Tally-Keeper (Neutral) | con_key, torch_dark, con_crystal | Yes. Plain, useful things. A god of fair dealing hands out tools, not treasure. | Keep. |
| Vauthe, Hollow Eye (Evil) | wpn_sword, wpn_hatchet, wpn_knife | Mostly. The knife fits "the sly, the ones who go down quietly". A steel sword is the "open show" Vauthe dislikes (`dislikes_text`). | Swap wpn_sword for con_key: a key that opens what is shut fits "secrets kept". Or keep the sword if the Systems Designer wants Vauthe's gifts to be worth more. That is a balance call, not mine. |

I check meaning only. Value and balance (a 14-gold sword or a 3-gold knife) belong to the Systems Designer.

## 2. The creature lists: all three kinds are fine

Every god may pick any of mon_1 Cave crawler, mon_2 Ore golem and mon_3 Mine wraith. There is no story reason to limit them. Leaving out the bandits and the boss is right: the boss belongs to the faction, and a god's gift on him would mix two watchers.

Watch for this: all ten gift items are already on an ordinary drop table (for example wpn_knife on mon_1, hlm_iron on mon_2). A gift that drops with no words looks just like normal loot, so the player cannot tell that a god acted. That is the main reason for section 3.

## 3. Should a gift carry a player-facing hint? Yes, in words only

The GDD says: "Daily changes are communicated through demeanor and dialogue." The Revision Record (PP-F1) also rejects explicit displays: "hidden information is the point." Gods already "have presence" through lines and NPC talk (NC-F4).

My recommendation (PROPOSAL):
- **No** HUD marker, map pin or glow on the creature. That would be an explicit display.
- **Yes** to one line in the god's voice on the morning after the gift is placed. It names the item and the creature kind, never the place. Finding the place is the Seer's job (GDD: the Seer tells "where monsters, items ... currently are, give or take").
- **Yes** to one line in the god's voice when the gift drops. It goes in the message log, which the GDD says records rewards.
- Later, if wanted: Hobb could hint at a gift at his higher rumor tiers. That is not proposed for now.

### What the code does today (STATIC)
- On a gift night no player text is shown. The code never reads `intervention_lines`. `ActionId` is only saved and written to the editor log (`DDWatchers.cpp` 894-906).
- When the gift drops, `LogEvent` writes raw ids: "mon_1 found by X: con_potion dropped on the ground (from god_good)" (`DDGameStore_Play.cpp` 1030). If that line reaches the player's message log, it shows ids, not words.
- The existing `intervention_lines.loot_for` lines do not fit this feature:
  - Brannoc's "A gift rides on a stranger on the road" places the gift on the road, not in the mine.
  - Quill's line is about coin turning up (loot bias). It names no item.
  - Vauthe's line uses `{node_name}`, but a gift is tied to a creature kind, not a node, so that blank has nothing to fill it.
  So `loot_for` mixes two actions (`loot_bias_up` and `give_item`). I suggest new keys rather than reusing it.

### Suggested lines (PROPOSAL, not yet written into any game file)
Blanks: `{item}` is the item's display name and `{creature}` is the monster's display name. The game fills both from the gift state. Proposed keys sit under `gods.<good|neutral|evil>.intervention_lines` in `watcher_lines.json`.

```csv
string_id,speaker,context,text,status
god_good.gift_placed,god_good,"morning after Brannoc places a gift","Brannoc has given something away again: a {item}, left in the keeping of a {creature} in the mine. The hand that ends it will find the gift.",PROPOSAL
god_good.gift_found,god_good,"message log; Brannoc's gift drops","Among the {creature}'s leavings lies a {item}, warm as a hearthstone. Brannoc meant it for you.",PROPOSAL
god_neutral.gift_placed,god_neutral,"morning after Quill places a gift","Quill has made an entry in your favour: one {item}, held in trust by a {creature} in the mine. Collect it when you settle that account.",PROPOSAL
god_neutral.gift_found,god_neutral,"message log; Quill's gift drops","The {creature}'s account is closed. A {item} drops free, and Quill marks the sum paid.",PROPOSAL
god_evil.gift_placed,god_evil,"morning after Vauthe places a gift","Something under the grate has lent a {item} to a {creature} in the dark. It will give it up when it is dead, and not before.",PROPOSAL
god_evil.gift_found,god_evil,"message log; Vauthe's gift drops","The {creature} falls, and a {item} slides from it. Vauthe's loan comes home to you.",PROPOSAL
```

These lines tell the player what happened. They set no chance, value or rule. They reveal nothing about the full-game story.

## 4. Open questions (not mine to settle)
1. **Systems Designer:** the gift drops only on a kill. When talk gets a group to give up or trade its loot, does the gift come too? As built, a god's gift pulls the player toward fighting. The GDD wants negotiation to be the richer path. The engineer's note "even when talk gave the loot up" seems to mean a later kill. I could not confirm that from the code I read.
2. **Software Engineer:** the gift placement needs a morning hook that shows `gift_placed` (through the same path as the morning_after lines), and the drop should show `gift_found` instead of the raw id line, if that line is player-facing. I did not check which log the player sees.
3. **User (through the Producer):** do you want the gift shown at all? My proposal above is the narrow form: words only, no marker. The god names, and these lines, stay PROPOSAL until you approve them.
4. **Systems Designer:** sword or key for Vauthe (section 1).

STATUS: built
OUTPUTS: work/T008/reviews/narrative-designer-gift.md
ISSUES: (1) Gift on talk-given loot: Systems Designer. (2) No player text on placing or finding a gift; the raw-id log line; the `loot_for` key covers two actions: Software Engineer and AI Integration Engineer. (3) Lines and lists need the user's approval: Producer. Nothing was run in Unreal: NOT RUN, because only the Producer, Software Engineer and QA Tester can run it.

REVIEW: approve
