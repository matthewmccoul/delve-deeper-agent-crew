# Talk lines: negotiate (T008)

version: v2 · task: T008 · piece: negotiate · author: development-narrative-designer · status: PROPOSAL (not approved; user approves)
inputs read: T008-narr-talk-3 brief; talk-rules.md v4 (section 13); talk_rules.json v4; talk_lines.json v2
evidence: STATIC (inspection and python3 -I JSON parse only). NOT RUN: no Unreal run, so no line has been seen in game.

## What is here
- `talk_lines.json` is the full word set (the JSON says it all): the three monster kinds, the bandit faction, and the bandit boss's gate speech.
- At the boss gate there is no walk-away line. He asks for coin, talks, fights, or lets an allied hero pass. Version 4 removed the turn-back route (talk-rules.md section 13.1).

## Rules for these words
- Every price, item, place, amount and name is a `{blank}`, filled from game state. No value is written in the text.
- Beasts speak in sound and posture; golems in a few short words.
- Loot is taken once for each hero and each group (PROPOSAL, talk-rules.md section 13.3). The loot lines state no count.
- Hobb Teague is not in these lines. If he is added later, use Hobb or Hobb Teague, never "beggar".

## Open items (owners)
1. Boss name is not in lore or data; `{boss_name}` stays a blank. Owner: Producer with the user.
2. Boss walk-away has no authored answer. Owner: user or Systems Designer, if they choose to open it.
3. Gift price floor, combat gifts and the loot count are Systems Designer items (see talk_lines.json open_items).
4. Format: the GDD asks for CSV string tables; this is JSON as briefed. Owner: Software Engineer to convert before wiring.
5. Approval: these lines are PROPOSAL until the user approves. Not recorded here.
6. Review: Systems Designer (gates and gift lines) and the Critic (tone, beast and bandit voice) still to look. Owner: Producer.

STATUS: built
OUTPUTS: work/T008/design/talk_lines.json, work/T008/design/talk_lines.md
ISSUES: boss name (Producer with user); boss walk-away (user or Systems Designer); gift price floor, combat gifts, loot count (Systems Designer); CSV conversion (Software Engineer); review by Systems Designer and Critic (Producer).
