version: 0.1 (draft, first build)
task: T008
piece: screens
author role: development-ui-ux-designer (T008-ui-screens)
status: draft for review; PROPOSAL where marked; nothing approved
inputs read: work/T008/briefs/T008-ui-screens.md; work/T007/design/screens.md; work/T008/design/day-rules.md; work/T008/design/watcher_lines.md; temp notes (debug readout, Hobb, run command, town daylight, walls, small jobs, write once, reviews); project source by grep only: DDTalker.h, DDMinimap.h, DDDemoHUD.cpp (HealthWord, target panel), DDMenu.cpp (nav keys), DDGameTypes.h (EDDMood)
evidence label: STATIC (inspection only). NOT RUN - Unreal editor (no screenshot taken in this run).

# T008 screens: talk, night's change, rests, class, haggling, map, HUD ranking

## 0. How to read this

- Each section gives: what is on the screen, the key that opens it, the string IDs (for `words.json`, Narrative writes the words), and what happens when the thing is not possible.
- String IDs marked **(exists)** are already in code or in the T007 design. IDs marked **(new)** are proposed here. The Narrative Designer writes every word. Nothing below is dialogue.
- Hidden information stays hidden. Creature HP and mana are never shown. Watcher scores are never shown as numbers or as stage names. Relationships are shown only by demeanor and dialogue (GDD Player Feedback; PP-F1 ruling).
- Conventions: as T007 section 0 (1920x1080 percent canvas, IM Fell English SC headings 28 px min, Alegreya Sans body 22 px min, the T007 palette, no pure white or black, no gloss, panels at 4 px corners or less). Town is in daylight with real colours (temp note, town daylight). Dungeon keeps the dim-torch and cold-stone rules.
- Walls are drawn at full reference height for every rule here (temp note, walls). Sightlines stop at walls.
- Values in this file are PROPOSAL unless the source is named. Mechanics and numbers stay TBD with the Systems Designer.

## 1. Talk box (speaking to a creature or person)

### 1.1 What it is

Today: `DDTalker` (T006) stands a person on a figure and says one line of the subject picked from `npc_dialogue.json`. Its subjects can carry a town action (`shop_open`, `inn_rest`, `healer_revive`, `hall_create`). That covers the town people. A creature talk (negotiation with a monster group, GDD Encounter Choices) is not in the UI yet. This section specifies one box that serves both, so the creature side can be added without a new screen.

### 1.2 Wireframe (dungeon creature, and town person)

```
+------------------------------------------------------------+
|  [portrait or figure]  NAME                       MOOD     |  name: heading font
|                                                            |  mood: one word, see 1.4
|  "The line the creature or person says."                   |  body font, wraps
|                                                            |  (max 3 lines, then the box grows to 5)
|                                                            |
|  > 1  Talk about the  ____                                  |  choices, numbered
|  > 2  Offer something (gold or item)                        |
|  > 3  Ask for news                                          |  only if the subject offers it
|  > 4  Leave                                                 |  always last; key E or Esc
|                                                            |
|  [reason line: why a choice is greyed out, or empty]       |  see 1.6
+------------------------------------------------------------+
```

- Box position: lower third of the canvas, centred, width 70%. Over the dungeon view the 3D view stays visible above it.
- Portrait or figure: the speaker's model or icon (asset curator). Creatures with no portrait show the name only.
- Only the speaker's name and the mood word are shown. Never HP, never a score.

### 1.3 Keys

| Key | Action | Feedback |
|---|---|---|
| E (InteractAction) | opens talk on the focused person or creature (focus prompt, 3.x T007) | box opens; the speaker's line plays |
| 1 to 4, or the number keys | choose a numbered line | the line changes; a log line is written for actions that have a result |
| Up / Down, Enter | move and choose (mouse also works) | focus shown in Torch amber (focus only) |
| Esc or 4 (Leave) | closes the box | speaker's farewell line, if any: `talk.leave` (new) |
| Q (AltAction) | "Something else" (T006: a person's R line reads "Something else") | cycles the subject |

Note: the T006 talk key is listed as R in older notes. Code now uses R for cycle action, so talk uses E. Confirm in ISSUES.

### 1.4 Mood words (demeanor), never numbers

- Town people and watchers: the mood word comes from the watcher's current stage, mapped to a word per person by Narrative. Five stages (hostile, threatening, neutral, friendly, allied; GDD Assessment Consequences). The player never sees the stage name. The word sits in the box and in the first line.
- Creatures: the mood word comes from the monster group's data `mood` (EDDMood in DDGameTypes.h; monster mood per group). Five words per group, from the same set, so a hostile group reads hostile in the box. (STATIC: the field exists; the word list is Narrative's.)
- String IDs:
  - `talk.mood.hostile`, `talk.mood.threatening`, `talk.mood.neutral`, `talk.mood.friendly`, `talk.mood.allied` (new). Narrative writes one word for each person or group where needed; the default set is used otherwise.
  - Mood words must not name a stage, a number or a percent.
- PROPOSAL: the mood word may change between two talks on the same day only if the player did something in the box (a gift, a threat). Daily changes come at the rest (section 2).

### 1.5 Choices and their strings

| Choice | When shown | IDs (new unless marked) |
|---|---|---|
| Talk about the subject | always, for the subject the talker has | `talk.choice.subject` (new, the subject's title comes from npc_dialogue.json) |
| Offer something | shown when the player has gold or an item the speaker takes | `talk.choice.offer` (new) |
| Ask for news (rumours, seer hints) | Hobb Teague and the seer only | `talk.choice.news` (new) |
| Negotiate (creature) | creature groups only (GDD Negotiate) | `talk.choice.negotiate` (new) |
| Attack / Flee | creature groups; combat is in the world, not in the box | `talk.choice.fight`, `talk.choice.flee` (new) |
| Something else | a person with more than one subject | `talk.choice.else` (exists in T006: person's R line) |
| Leave | always last | `talk.choice.leave` (new) |

### 1.6 When a choice is not possible

- Show the choice greyed out (Stone border, Dungeon stone text), with the reason line under the box. A choice is never silently removed, so the player learns the rule.
- Reason line IDs (new): `talk.no.gold` (no gold for an offer), `talk.no.item` (no item the speaker takes), `talk.no.hostile` (hostile group will not talk), `talk.no.done` (subject already finished today), `talk.no.later` (come back after the next rest).
- A hostile creature group that attacks on sight has no talk box. The box closes and the log says `talk.log.attacks` (new).
- The T006 rule stays: a finished subject shows its note (`talk.note.done`, exists in T006 as "note"). Narrative writes it.

### 1.7 Log and float

- Each choice with a result writes one log line: `talk.log.result` (new), with the outcome in words: "They took the gold." / "They would not talk." Narrative writes the words.
- Floating text over the speaker: none for talk, to keep the box the focus (PROPOSAL). Hit and miss float only in combat.

### 1.8 Edge states

- Speaker moves away (more than 3 steps, or a wall between): the box closes with `talk.log.away` (new).
- Speaker dies or is gone: the box closes at once; no line.
- Empty subject (no line in the data): show `talk.none` (new): "Nothing to say today." Narrative writes it.
- The AI stand-in: gods and watchers do not talk in this box. Their words come through the stand-in (lead's words: stand-in code, no API key). Their lines are read from the data files until the API is integrated.

## 2. How a night's change is shown

### 2.1 The problem

GDD: daily changes are communicated through demeanor and dialogue, and the GDD rejected explicit relationship displays (PP-F1). The player must still connect a change to what they did (Player Feedback: "understand discoveries and consequences"). The two rules pull against each other. This section gives the PROPOSAL and marks the one open question.

### 2.2 When it shows

- At the moment the day advances: after a successful rest, after an ambushed rest, or at the end of a Wait (day-rules section 0 order). It shows once per advance, before the player is back in control.
- It is a short page, not a pop-up in the dungeon.

### 2.3 Wireframe: "The town talks" page (PROPOSAL, name for Narrative to confirm)

```
+------------------------------------------------------------+
|  Day 14  -  The town talks                                  |  heading; date from ui.day
|                                                            |
|  What you did since last night                              |  list of deeds, see 2.4
|    - You slew three of the crew at the old lift.           |
|    - You gave Hobb Teague a silver piece.                  |
|                                                            |
|  What came of it                                            |  one line per watcher who changed
|    Hobb Teague: "You're a bit warmer than you were."       |  a dialogue line, no number
|    The bandits: the boss's men are less keen to see you.   |
|                                                            |
|  [ Continue ]   (Enter or Esc)                              |
+------------------------------------------------------------+
```

- Show only watchers whose demeanor changed. If nobody changed, the page says so (2.5).
- Watcher lines come from `work/T008/design/watcher_lines.json` (Narrative). Each watcher has a line per stage band; the line shown is the one for the new band.

### 2.4 Deeds list: what is recorded

- Each deed line is written from the recorded action counter (day-rules, action counters), in plain words, with the creature or item named. Example IDs: `day.deed.kill` (new), `day.deed.gift` (new), `day.deed.search` (new), `day.deed.negotiate` (new), `day.deed.rob` (new), `day.deed.bought` (new), `day.deed.sold` (new).
- Only deeds the active character did. The deed list is capped at 6 lines; a 7th is `day.deed.more` (new, "and more").
- Deeds are facts the player can already see in the log; the page repeats them so the link is clear. This is the PROPOSAL that needs ruling (2.7).

### 2.5 Edge states

- No deeds and no change: `day.none` (new): "Nothing you did was noticed."
- Wait after death: the header says `day.wait.title` (new) with the number of days, e.g. "While you were gone: 8 days". The watchers' lines use a long-absence variant if watcher_lines.md has one; Narrative to confirm (not checked in this run).
- Ambushed rest: the page appears after the ambush page (section 3.4), with the same layout.
- Stand-in: the watchers' changes come from the stand-in rule (watchers.json, PROPOSAL). The page says nothing about the stand-in; the player sees the same layout.

### 2.6 Log

- The log gets one line: `day.log.advanced` (new): "Day 14 begins." Plus one line per changed watcher, with the same words as the page.

### 2.7 Open question (to the Producer, for the Systems Designer and the user)

- Does the page list the player's deeds (2.4), or only the watcher's reaction? Listing deeds explains the link but reads as an explicit relationship display, which the GDD rejected. Hiding the deeds keeps the mystery but may leave the player unable to connect a change. PROPOSAL: list deeds, one short line each, not tied to any watcher. The user decides.

## 3. Rests: the one that went well, and the one that was broken

### 3.1 Rule basis (day-rules.md; PROPOSAL except the user's override)

- Town rest: free, one day, always succeeds, full heal (user override, 2026-12-23), applies pending levels, lifts XP cap, skill point per level.
- Dungeon rest: may be ambushed (PROPOSAL 25%). A good dungeon rest heals 10 + CON (stat vs modifier is an open question, day-rules section 7). An ambushed rest gives no heal and no level.
- Wait after death: 6 + d6 days (floor 1: 7 to 12, PROPOSAL).

### 3.2 Rest prompt (before the rest)

```
+------------------------------------------------------------+
|  Rest here?                                                 |  heading: ui.rest.ask (exists as ui.inn.ask for town)
|                                                            |
|  Town:  Rest until morning. Your wounds close.             |  ui.rest.ask.town (new)
|  Dungeon: The night is not safe here. Rest may be broken.  |  ui.rest.ask.dungeon (new)
|                                                            |
|  Pending: Level 4 is ready. Pick a class to earn XP.       |  only if pending; ui.rest.pending (new)
|                                                            |
|  [ Rest ]  [ Not yet ]                                      |
+------------------------------------------------------------+
```

- Keys: E or Enter on Rest; Esc or Not yet cancels. No time passes on cancel.

### 3.3 The rest that went well (wireframe, after the fade)

```
  fade to black, then:
  +--------------------------------------------------------+
  |  Day 14                                                |  ui.inn.day (exists as "Day N")
  |  You wake well. Your strength is back.                 |  ui.rest.good (new)
  |  HP 24 / 24   Mana 10 / 10   Fatigue cleared           |  values shown; fatigue TBD
  |  Level 4 reached on Thief.   Skill point to spend.     |  ui.inn.level (exists), only if levelled
  |  [ Continue ]                                          |
  +--------------------------------------------------------+
```

- Log: `ui.log.rest` (exists) "You rested." then `ui.log.rest.good` (new).
- If the rest was in the inn, it uses `ui.inn.wake` (exists) and the inn's full restore (T007, user's word). The dungeon rest uses `ui.rest.good` and the 10 + CON heal shown as the HP change.

### 3.4 The rest that was broken (ambush)

```
  flash, then:
  +--------------------------------------------------------+
  |  Day 14                                                |
  |  Something found you in your sleep.                    |  ui.rest.ambush.title (new)
  |  You woke with nothing mended.                         |  ui.rest.ambush (new); no heal, no level
  |  [ Fight ]  or  [ Run ]                                 |  ui.rest.ambush.fight / .run (new)
  +--------------------------------------------------------+
```

- Ambushed rest is still a day: the night's change page (section 2) follows once the fight or run ends.
- The ambush names the creature group if the data gives it, `ui.rest.ambush.who` (new), else "Something".
- Log: `ui.log.rest.ambushed` (new): "Your rest was broken." Marked in red-ember (danger colour), not a pop-up.
- Edge: no creature can be placed (empty floor): the rest is free and says `ui.rest.ambush.none` (new) "The dark stayed quiet." This is a rule for the Systems Designer to confirm (day-rules section 2 ambush group TBD).

### 3.5 What is not possible

- Rest in combat: greyed out with `ui.rest.no_combat` (new).
- Rest with a full pack: rest still works; no pack message is needed.
- Rest in the dungeon with a hostile group in view: the prompt says `ui.rest.no_visible` (new) and does not offer Rest.
- Wait with no body found: see the Death page (T007 6a, `ui.death.none` exists).

### 3.6 Keys summary

| Key | Action |
|---|---|
| E or Enter | Rest (on the prompt) |
| Esc | Not yet / back |
| Enter or Esc | Continue on result pages |

## 4. Class page and taking a second class

### 4.1 Basis

- GDD Character Creation: a class has minimum stats, an eligible race, and an eligible alignment; requirement numbers are TBD in testing. Additional classes can be taken once met. Each class keeps its own XP and level. The character shows a combined XP total. Only one class is selected to earn XP on rest.
- Code (STATIC): the store already keeps a list of class progress per character with a selected class (DDMenu.cpp, class progress and `SelectedClass`). No class information page exists yet. The creation page (T007 section 4) shows the class radio with a needs line.

### 4.2 Wireframe: Class page (pause menu, tab "Classes")

```
+---------------------------------------------------------------+
|  CLASSES                                   XP total: 1,240    |  ui.class.title; ui.class.xp_total (new)
|                                                               |
|  > Thief        Level 4   XP 320   [earning XP]  Max Lv 10    |  one row per class held
|    Mage         Level 1   XP 0                                |
|                                                               |
|  Can take:                                                    |  ui.class.can_take (new)
|    Warrior      needs STR 12, Elf or Human, Good or Neutral   |  shows the requirement that is NOT met, in words
|    Mage         (held)                                        |
|                                                               |
|  [ Earn XP in this class ]   [ Take a new class ]   [ Back ]  |
+---------------------------------------------------------------+
```

- Keys: Up/Down to move the list; E or Enter to choose; Esc to Back (pause menu).
- Row detail: the selected row shows the class description (Narrative), the HP and mana its level gives, and the XP cap note (below).
- XP cap line for the selected row: `ui.class.cap` (new), e.g. "XP stops at 499 until you rest." Numbers come from the level table; the XP cap rule is GDD Progression (one point below the second level above the current one). The example number is the GDD's, not a value.
- Earn XP: choosing the row sets the class that earns XP at the next successful rest. Only one class at a time. Feedback `ui.class.set` (new): "Thief will earn XP at your next rest."

### 4.3 Taking a second class

- Entry: "Take a new class" opens a list of classes. Eligible classes are listed; ineligible ones are shown greyed with their unmet requirement (4.4).
- Confirm question: `ui.class.take.ask` (new): "Take Mage? You keep the class you have." Keys: E or Enter to confirm; Esc to cancel.
- Result: the new class starts at level 1 with 0 XP; its selection does not change the one earning XP. Log `ui.log.class.taken` (new).
- Pending level: if the character has a pending level, the take is allowed; the level applies at rest (GDD).

### 4.4 What is not possible

| Case | Show | ID (new) |
|---|---|---|
| Stat too low | greyed row, reason line names the stat | `ui.class.no.stat` |
| Wrong race | greyed row | `ui.class.no.race` |
| Wrong alignment | greyed row | `ui.class.no.align` |
| Already held | "(held)" marker, no take | `ui.class.held` |
| Class not in demo (Warrior, Thief, Mage are the three; more later) | not listed | none |
| Creation class of a new character | always held | `ui.class.creation` |

- Reason text is a words-only statement of the requirement. It never shows the TBD numbers as final. PROPOSAL: show the stat name and the minimum once the Systems Designer sets it; until then the line reads `ui.class.no.stat.tbd` "Not yet: needs more strength."

### 4.5 Edge states

- The class page is the only place that shows the combined XP total. Other pages show the selected class's XP.
- A character with one class has no "Take" choice beyond the eligible list; if none is eligible the list reads `ui.class.none` (new).

## 5. Haggling on the shop page

### 5.1 Status

- GDD: haggling is once per in-game day. It uses stats, roles and the shopkeeper's latest assessment. Rate changes are TBD.
- Code (STATIC): grep for "haggl" in the Unreal source returns no matches. Haggling is NOT built. The T007 shop page (section 5) lists it as unfinished. This section is the UI for when it is built.

### 5.2 Shop page addition (on T007 shop layout)

The T007 shop has the For sale list (3,12,44,42), your pack (53,12,44,42), item detail (3,58,94,22), and buttons Buy (3,84,14,7), Sell (19,84,14,7), Leave (80,84,17,7). Add:

```
  Buy (3,84)   Sell (19,84)   Haggle (35,84, 14x7)   Leave (80,84)
  reason line (3,92,94,4):  "Haggling used today. Ask again tomorrow."
```

- Haggle button: key H (PROPOSAL; H is unbound in code, STATIC). Also clickable.
- Haggle button text: `ui.shop.haggle` (new) "Haggle". Shows "Haggled today" (`ui.shop.haggle.used`, new) and is greyed when used.

### 5.3 Haggle flow (PROPOSAL)

1. Press Haggle: a question box, `ui.shop.haggle.ask` (new): "Try to get a better price on this? Once a day." Keys: E or Enter to try; Esc to cancel.
2. Result line from the shopkeeper: the shopkeeper's line for won or lost (watcher_lines.md shopkeeper: three won, three lost lines). Log `ui.log.haggle` (new).
3. The price on the item detail changes at once: a price shown with its change marked "(haggled)" (`ui.shop.price.haggled`, new). No rate or percentage is shown.
4. Whether the haggle worked is not shown as a number. The win and loss are shown only through the shopkeeper's line and the price.

### 5.4 Not possible

| Case | Show |
|---|---|
| Already haggled today | greyed button, reason line `ui.shop.haggle.used` |
| Shopkeeper is hostile (stage from the assessment) | button greyed; reason `ui.shop.haggle.hostile` (new) |
| No item selected | button greyed; reason `ui.shop.haggle.pick` (new) "Pick an item first." |
| Not enough gold even after a win | Buy stays greyed with `ui.shop.no_gold` (exists) |

### 5.5 Keys

| Key | Action |
|---|---|
| H (PROPOSAL) or click Haggle | open the haggle question |
| E or Enter | confirm the try |
| Esc | cancel |

## 6. The bigger map (expandable minimap with fog of war)

### 6.1 Status (STATIC)

- `DDMinimap` exists. The small map sits upper right of the HUD, centred on the hero, north up, with the facing arrow (ArrowDeg). Fog: a cell is uncovered when the hero stands in it or sees it within 3 steps through open passages; walls and shut doors stop sight; a secret door is a wall until found. Chest cells show on the map once the cell is known. A large map exists on a panel about two-thirds of the screen with a list of marks and a place name beside it; Escape closes it.
- Key: the header comment in `DDMinimap.h` says the large map opens on M. Code maps M to MagicAction (DDDemoCharacter.cpp, line 146) and does not bind a map key (STATIC). Needs a key decision (6.6).

### 6.2 Small map (always on, HUD)

- Position: upper right, the existing HUD place. Drawn in Deep umber panel, Bone lines, Torch amber for the hero's facing arrow only.
- Shows: walls (known), known floor, the hero, the facing arrow, chest cells (known only), doors that are known (plain, locked, stuck; secret only once found), the node name of the cell in the place label.
- Fog: unknown cells are blank Pit black; they are not drawn as a grid (no fog text).

### 6.3 Large map (expand key)

```
+---------------------------------------------------------------+
|  MAP  -  Floor 1                                  [ Close ]    |  ui.map.title (new), Esc closes
|                                                               |
|  +-------------------------------------------+  Marks         |
|  |                                           |  Up: the lift  |  map.mark.up / map.mark.down (new)
|  |   known floor, walls, doors, hero arrow   |  Down: the     |
|  |   chests known only                        |  descent (locked until boss) |
|  |                                           |                |
|  +-------------------------------------------+  You are in:   |  map.here (new) + node name
|                                                               |
|  Legend: wall  door  secret door (found)  chest  stairs       |  map.legend (new), one line
|  Unknown ground is blank; walk to see it.                     |  map.fog.hint (new)
+---------------------------------------------------------------+
```

- Size: about two-thirds of the screen, centred. The map is drawn at the same scale as the small map, with no zoom in the demo (PROPOSAL; zoom is a later addition).
- Marks list: lists up and down marks by node name. The descent mark reads "descent" only after it is known (the boss area is named in the data).
- Scroll: none in the demo (the floor fits the panel per DDMinimap). If it does not fit, the map is scaled to fit and this is logged as a note for the World Designer.
- Keys: map key (6.6) opens; the same key or Esc closes. Arrow keys and the mouse are not used for the map in the demo (PROPOSAL).

### 6.4 Fog and sightlines (rule for the map only)

- The map shows only the fog as the game sets it (DDMinimap rule). The UI does not add knowledge the player does not have.
- A closed secret door reads as a wall until found by search, which hides the passage (GDD Doors).
- Fog comes from the save (`LoadFog`, one entry per floor). The start state of a new floor is not checked in this spec; the Software Engineer to confirm.

### 6.5 Not possible

| Case | Show |
|---|---|
| Opened in combat | the map key does nothing; log `ui.map.combat` (new) "Not while fighting." |
| Floor has no known cells yet | `ui.map.empty` (new) "Nothing charted yet." |
| Opened in town | shows the town plan, if the town plan exists; else `ui.map.town.none` (new) |

### 6.6 Open: the map key

- The GDD does not name a key. Code uses M for magic and Tab for the pack. PROPOSAL: N for the map (unbound, STATIC). The user or Producer decides. Listed in ISSUES.

## 7. Message log and HUD: what is missing or hard to read, in the order it hurts most

Evidence: STATIC (DDDemoHUD.cpp grep, T007 screens section 2). NOT RUN - Unreal editor; nothing has been looked at on screen in this run.

1. **Nothing says what the creature is feeling (demeanor).** The target panel shows only the condition word (Unhurt, Bruised, Bloodied, Nearly dead; DDDemoHUD HealthWord). That is the enemy's health, not its mood. Talk boxes have no mood word yet. Hurts: the GDD's whole approach to hidden information depends on demeanor. Fix: section 1.4.
2. **No night's-change page.** A day advances silently; the player cannot connect a change to a deed. Hurts most of the Player Feedback requirements. Fix: section 2 (decision in 2.7).
3. **Rest outcomes are not separate.** A good rest and an ambush both write to one log line `ui.log.rest`. Ambush must be red and loud, and a good rest must say what came back. Fix: section 3.
4. **Target panel colour is hardcoded red-pink** (FLinearColor 1, 0.6, 0.5) and the log uses grey 0.75 by default. These are outside the T007 palette (Bone, Ember, Old gold). Hard to read on the dim dungeon. Fix: palette rule.
5. **The log is a plain feed with no type marks**: the message list has speaker colours but no grouping for combat, talk, rests and shop. Hard to scan when a rest and a fight happen together. Fix: T007 section 2 colour-by-type; add a type tag per line.
6. **The HUD status line lists keys in plain text** ("WASD move Mouse look Space jump E interact Q alternate R other ways T torch"). It lacks Tab, Esc, M and 1 to 6. New players will not learn them. Fix: the Help menu (T007 3e) and a shorter key hint.
7. **Name line shows HP, Mana and XP in plain white text** (FLinearColor::White, which the palette forbids). The XP row is shown with a number, which is fine for the player's own character. The white is the fault. Fix: Bone palette.
8. **No haggle, class or map entry on the HUD.** Players cannot discover these; the help menu has no tabs for them yet. Fix: sections 4 to 6 and T007 3e.
9. **Floating text is not yet tied to the outcome words.** Hit, miss and blocked exist (`ui.float.*`), but critical or fled texts are not specified. Hard to read when two float at once. Fix: T007 section 2 rules (rise 40 px, fade under 1 s); one float per target per 0.5 s (PROPOSAL).
10. **The debug readout box** (Storeroom puzzle, Quest (Mysterious Figure)) sits in the upper right. Per the user's note these are test notes and are not judged or removed. It overlaps where the day and gold panel and the small map sit, which hides the map's place label. Note only; not a fault to fix here.

Ranking: 1 and 2 are the design gaps the GDD asks for; 3 and 5 are the log's reading problems; 4 and 7 are palette faults; 6 and 8 are discovery; 9 is float; 10 is noted.

## 8. Keys added or proposed in this file

| Key | Use | Status |
|---|---|---|
| E | talk, confirm, take a class | exists (InteractAction) |
| Q | "Something else" in talk | exists (AltAction) |
| 1 to 4 | talk choices | PROPOSAL |
| H | haggle | PROPOSAL (unbound) |
| N | map | PROPOSAL (unbound); M is magic in code |
| Esc | close, back, leave | exists |
| Enter | confirm on pages | exists (MenuStyle, E or Enter) |

## 9. Words needed (string IDs only; Narrative writes the words)

Reused from code or T007: `ui.inn.ask`, `ui.inn.wake`, `ui.inn.level`, `ui.inn.day`, `ui.log.rest`, `ui.shop.no_gold`, `ui.shop.pack_full`, `ui.shop.no_stock`, `ui.float.hit`, `ui.float.miss`, `ui.float.blocked`, `ui.death.none`, `ui.char.xp_cap`, `ui.char.no_points`.

New, grouped (the full list goes to the Narrative Designer as a CSV in the next step, not written here):

- talk: `talk.mood.*` (5), `talk.choice.*` (7), `talk.no.*` (5), `talk.log.*` (3), `talk.none`, `talk.note.done`
- day: `day.log.advanced`, `day.none`, `day.wait.title`, `day.deed.*` (7 including `day.deed.more`)
- rest: `ui.rest.ask.town`, `ui.rest.ask.dungeon`, `ui.rest.pending`, `ui.rest.good`, `ui.rest.ambush`, `ui.rest.ambush.title`, `ui.rest.ambush.fight`, `ui.rest.ambush.run`, `ui.rest.ambush.who`, `ui.rest.ambush.none`, `ui.rest.no_combat`, `ui.rest.no_visible`, `ui.log.rest.good`, `ui.log.rest.ambushed`
- class: `ui.class.title`, `ui.class.xp_total`, `ui.class.can_take`, `ui.class.cap`, `ui.class.set`, `ui.class.take.ask`, `ui.log.class.taken`, `ui.class.no.stat`, `ui.class.no.stat.tbd`, `ui.class.no.race`, `ui.class.no.align`, `ui.class.held`, `ui.class.creation`, `ui.class.none`
- haggle: `ui.shop.haggle`, `ui.shop.haggle.used`, `ui.shop.haggle.hostile`, `ui.shop.haggle.pick`, `ui.shop.haggle.ask`, `ui.log.haggle`, `ui.shop.price.haggled`
- map: `ui.map.title`, `ui.map.combat`, `ui.map.empty`, `ui.map.town.none`, `map.mark.up`, `map.mark.down`, `map.here`, `map.legend`, `map.fog.hint`

Who writes the words: Narrative Designer. Hobb is "Hobb" or "Hobb Teague" in all player text, never "beggar" (temp note).

## 10. Testable criteria (for QA, STATIC until run)

- Talk box: opens on E at a person; mood word present; no digit or percent in the box; a greyed choice shows its reason line.
- Night's change: a page appears on each day advance (rest, ambush, Wait); a watcher whose band did not change is not listed; no stage name or number appears.
- Good rest: HP reaches 10 + CON or max; log has `ui.log.rest` and `ui.log.rest.good`. Ambush: no heal, no level, log red.
- Class page: lists held classes with XP per class and the combined total; an ineligible class is greyed with its reason; a confirm question appears before a take.
- Haggle: greyed after one use per day; the price change is marked; no percent shown.
- Map: M is not used for the map (6.6); the chosen key opens the large map; Esc closes; fog matches DDMinimap rule.

## 11. ISSUES

- **Owner: Producer (to the user).** Deeds on the night's-change page: list deeds or hide them? (2.7). This bears on the GDD rule against explicit relationship displays (PP-F1).
- **Owner: Producer (to the user).** Map key: PROPOSAL N. Code uses M for magic (6.6).
- **Owner: Producer.** Talk key: code has E for interact and R for cycle action; the T006 notes mention R for "Something else". Confirm E talk, Q "Something else" (1.3).
- **Owner: Producer (to the user).** Haggle key H is PROPOSAL and unbound (5.2).
- **Owner: Systems Designer.** Stat vs modifier for the 10 + CON heal; ambush group and chance; fatigue (day-rules section 7). Also: whether a creature group can ambush a rest with no group placed (3.4).
- **Owner: Systems Designer.** Class requirement numbers (4.4) are TBD; the page shows words only until set.
- **Owner: Systems Designer.** Haggle rate and once-per-day rule (5.3) is TBD; the page shows only the result words.
- **Owner: Narrative Designer.** All string IDs in section 9 need words; mood word sets per person and group (1.4); deed line wording (2.4); "The town talks" page name (2.3).
- **Owner: Software Engineer.** Build from this spec: talk box (creature side is not built), night's-change page, rest pages, class page, haggle button, map key and fog (exists). Palette fixes in section 7 (items 4 and 7).
- **Owner: FACT-FINDERS.** How watchers learn of events (GDD NC-F3 is open). This decides what the night's-change page can say without guessing.
- **Owner: QA.** All criteria in section 10 are STATIC. NOT RUN - Unreal editor. QA must run them on the editor before any is called working.
- **Owner: Producer.** Lead's stand-in rule (no API key) holds for watchers and gods: their lines come from the data files; nothing here assumes an LLM.

FACT-FINDERS: research team - how do other first-person dungeon crawlers (Shining in the Darkness, Mordor: The Depths of Dejenol, Phantasy Star) show day-end consequences without numbers, and how do they connect an NPC's change in tone to a player's earlier act? It matters because section 2 of this spec must connect a change to a deed while the GDD hides the numbers.

STATUS: built (draft; STATIC only)
OUTPUTS: work/T008/design/screens.md
ISSUES: see section 11 above (Producer: deeds list, map key, talk key, haggle key; Systems Designer: heal stat, ambush, class and haggle numbers; Narrative: words in section 9; Software Engineer: build list; FACT-FINDERS: watcher knowledge; QA: editor run pending)
