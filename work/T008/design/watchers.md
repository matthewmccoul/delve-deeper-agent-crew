version: 0.1 (PROPOSAL)
task: T008
piece: watchers
author role: development-ai-integration-engineer
status: draft for Systems Designer, Narrative Designer, Software Engineer and Producer review; no rule is approved
inputs read: work/T008/briefs/T008-ai-watchers.md; work/T008/design/day_rules.json; work/T008/design/watcher_lines.json; work/T008/design/day-rules.md (section 5); work/T007/parts_in/DDWatchers.h and .cpp; work/T007/design/watchers.md; work/lore.md (Hobb Teague); GDD "Runtime AI: Daily Relationships", "Watchers and Town Characters", "Assessment Consequences", "Boss Encounter", "04 Technical Strategy".
evidence label: STATIC (inspection and reasoning). No compile, no run, no API call, no key used.
data file: work/T008/design/watchers.json (copy to Plugins/DelveDeeperContent/Content/Data/watchers.json when joined)

# Watchers: one judging for all seven (design)

Seven watchers are judged once per day advance (rest attempt, ambushed or not, or one Wait after death). Each gets one report about the active character. The brain behind one function, `DDJudgeAll`, answers each report; it is a stand-in now (no key, no call) and the Anthropic slot waits for the user.

## 1. What each one can see (PROPOSAL)

| Watcher | Group | Alignment | Sees |
|---|---|---|---|
| Hobb Teague | NPC | Good | The town gate and the square: coin given or refused, greetings, walking past |
| The shopkeeper | NPC | Neutral | The shop only: sales, purchases, haggles |
| The Mysterious Figure | NPC | Evil | His own errands at the grate |
| Brannoc, the Hearth-Keeper | God | Good | Help, coin shared, injured left behind, oaths, loot |
| Quill, the Tally-Keeper | God | Neutral | Trades, haggles, debts, what was taken unoffered |
| Vauthe, the Hollow Eye | God | Evil | The dark: dungeon rests, errands, quiet work |
| The bandit crew | Faction | (none) | Attacks and robberies on the crew, gifts, quests, individual bandits' favour |

GDD gap (NC-F3): how each knows things is not explained. Each watcher sees only the deed ids in its entry in `watchers.json`. The rule is PROPOSAL for the Systems Designer to confirm.

## 2. The day's report, as text

One report per watcher per day advance. Example (Hobb, night 14, hero Ysolde):

    entity: hobb
    day: 14
    yesterday: 45 (day 13)
    deeds today: gave:coin x2, greeted:hobb x1
    days since seen: 0
    alignment: Good

Gods also get `linked_npc_band` (for example, Brannoc gets Hobb's band: friendly). The bandit crew gets `boss_standing` if the game supplies it (OPEN; absent = 0).

## 3. The answer, as text (the only accepted shape)

    entity: hobb
    day: 14
    score: 52
    mood: warm
    line_key: hobb.morning_after.up
    action: none
    reason: Shared coin and a word at the gate.

- `score`: integer 0-100. Bands in even 20s: hostile 0-19, threatening 20-39, neutral 40-59, friendly 60-79, allied 80-100.
- `mood`: one of wary, cool, neutral, warm, glad (one per band; PROPOSAL, replaces T007's four-word list).
- `line_key`: one key from the watcher's entry in `watchers.json`. The game fills the authored line. The model never writes game text.
- `action` (gods only): one id from `allowed_actions` (six ids, section 5), or `none`.
- `reason`: one line, 120 characters at most. Logged only; never shown to the player.

Validation: entity and day match the request; score is an integer 0-100; mood, line_key and action are in their lists; action amounts are inside limits. Anything else is a failed call. A failed call keeps yesterday's score (day_rules.json). One accepted update per entity per day.

## 4. How the score moves (the rule all seven share)

1. Each deed: points times the count tonight, the count capped at that deed's `max_per_night`.
2. Standing terms, once a night: absence (-1 per full 3 days unseen, to -3) [never below the starting score: the Producer, December 25, 12:15 PM Eastern, after a play-test turned the bandits hostile to a hero they had never met]; alignment (gods, +1 / 0 / -1); linked NPC (gods, +1 / 0 / -1 from the NPC of their alignment); boss standing (faction, +1 / 0 / -1).
3. Total move clamped to -15..+15.
4. New score = clamp(yesterday + move, 0, 100).

Worked example (Hobb): yesterday 45; gave:coin x2 = +6; greeted:hobb x1 = +1; absence 0. Move +7, score 52. This is the same rule as T007's Hobb stand-in, so both agree.

Each deed's rule is written in plain words beside it in `watchers.json`. Numbers are PROPOSAL. Deeds the store does not write yet are marked "needs store tag".

## 5. The gods' permitted actions (PROPOSAL limits)

A god acts by how it stands toward the hero that night, whether or not the standing has just moved: friendly or allied gives one favour action; threatening or hostile gives one disfavour action; neutral gives none. At most one action a night. The stand-in picks from the band's list by day number, so the same day gives the same result.

| Action id | Kind | Limit | Lasts |
|---|---|---|---|
| loot_bias_up | drop rate of one loot tag up | up to +10 points | until next day advance |
| loot_bias_down | drop rate of one loot tag down | up to -10 points | until next day advance |
| check_bonus_up | +1 on one check (haggle, negotiate, search) | +1 | until next day advance |
| check_bonus_down | -1 on one check | -1 | until next day advance |
| give_item | one authored item to one dungeon creature | one, once | until killed |
| place_enemy | one authored creature at one authored place | one, once; never the boss | until killed or next day advance |

Narrative's `intervention_lines` map to these ids in `watchers.json` `_notes`.

## 6. The player's one-night change (the success test)

A change shows after one night in three ways, each from authored lines the game fills:
- a band move: `line_key` `<watcher>.morning_after.up` or `.down` (Hobb's exist in T007; the rest need Narrative text);
- a god's action: the game applies it (for example a loot tag or an enemy placed) and shows the intervention line;
- a changed greeting: the shopkeeper's `greeting_by_stage`, and Hobb's rumour tier, read from the new band.

Rule for the Systems Designer: a band move should show in at least one of these, or the test is not met.

## 7. Stand-in and the Anthropic slot

- `mind_setting`: `stand_in` (now) or `anthropic`. The Anthropic slot reads `DD_ANTHROPIC_API_KEY` from the environment, never a file, log or save. Model and server come from `watchers.json` `anthropic` (empty now). Timeout 15 s; retry once; five-model ladder (DeepSeek, Qwen, GLM, MiMo, TBD). All seven requests go at once. If all five fail, the named unhandled state applies; the development team decides it (ISSUES).
- The stand-in is for testing only. Its numbers are PROPOSAL and its answers are logged as STAND-IN.

## 8. Open items (owner)

- Boss standing source (Systems Designer / Narrative Designer). Without it, the faction's boss term is 0.
- Gods' identities and action limits need the user's approval.
- Deed points and caps: Systems Designer.
- Store tags: sold:low, bought:high, bought:big, haggle:won/lost, errand events, helped/left injured, debt events, rest:dungeon (Software Engineer).
- Morning-after lines for the six watchers besides Hobb: Narrative Designer.
- Mood word list (five, not four): Narrative Designer and Software Engineer must join one list.
- Whether the first visible change goes in the first piece: Producer.
- Unreal build, join and call site: Software Engineer. Not run here.
