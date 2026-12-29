version: 1 | task: T008 | author: development-software-engineer (piece: watchers, sw-gods-act) | status: team decisions, PROPOSAL-level magnitudes
inputs read: work/T008/briefs/T008-sw-gods-act.md; temp note lead-team-decides (lead's words, Dec 27 2026); GDD 02 Assessment Consequences, 04 Technical Strategy; DDWatchers.cpp; DDRules.cpp; DDGameStore_Play.cpp; watchers.json
evidence: STATIC (code read; build result in software_report_sw-gods-act.md)

These are decisions by the team, taken under the lead's direction ("decide on directions and act on your decisions"). They are not the lead's words.

D1. Favor shifts drops: built as a gold and item chance shift on every monster drop of the hero (loot_bias_up / loot_bias_down).
    Why: the GDD says favor can modify drop rates, and the per-kind tables already exist. No loot-tag system exists, so the "one loot tag" target in watchers.json is simplified to the drop chance. Mark: PROPOSAL.

D2. Magnitudes: a god may move the chance by up to 10 percentage points (min -10, max +10); the stand-in uses +5 / -5. Mark: PROPOSAL, TBD in balancing (GDD leaves magnitudes open).

D3. Stat bonus or penalty from favor (GDD item 3): BUILT (code and data, STATIC; compile EXECUTED).
    The god's own stat (Brannoc STR, Quill INT, Vauthe DEX) gets +1 or -1 on its modifier, through StatBonusFor in StatModOf, until the next day advance. Kept in the save.
    Why: the GDD says favor can move stat bonuses and penalties. Using the modifier, not the raw stat, keeps the save unchanged and cannot push a stat over the race maximum. Mark: PROPOSAL magnitude (±1).

D4. Place an enemy (GDD item 3, "places an enemy"): DEFERRED in this pass. NOT built.
    Why: a working rule needs (a) a spawn at the daily update at a named node, (b) respawn on load from a saved record, because the level is rebuilt on load, (c) removal on kill and on the next day advance, and (d) the stand-in pick enabled in data. Parts (a) and (b) touch DDDemoDirector.cpp and the layout files, which other lanes are editing now. A rough version would let the stand-in pick an action that does nothing, which breaks "no game rule left out". The node ids are real (mess_hall, collapsed_gallery, slag_passage, ore_lift, smelter_hall, storeroom), and the spawn path SpawnAmbushCreature exists. place_enemy stays enabled: false in watchers.json. This is the one open gap against done-list item 3. Owner: Software Engineer, next pass, after the other lanes release the shared files. Open questions for the Systems team and Systems Analyst are in the report.

D5. Check bonus: BUILT, and the rotation fault is FIXED. One check per night (haggling, negotiation, searching). Each god -1, 0 or +1. The check is chosen by the action's Target (set by the stand-in as (Day / N + god_index) % 3). With no target, it falls back to (Day / 3) % 3. The old rule used the same day number as the action pick, so check_bonus_up always landed on negotiation. Mark: PROPOSAL rule for the rotation (the GDD does not say which check a god touches).

D6. Give item (gift) is kept as built: one gift out per god at a time, spent on the next kill of that creature kind, dropped as its own pile.

D7. Per-kind drop tables: already in place (FDDMonster.Items per monster kind). Item 4 is met by D1 for the favor part.
