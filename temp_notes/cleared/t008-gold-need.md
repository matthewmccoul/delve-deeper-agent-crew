task: T008
agents: development-software-engineer
---
Only for the job sw-talk-box-3, from the Producer. `bandit_trade_lines.json` is in the game's Data folder now. The written lines are settled: `{gold_need}` is the gold a trade still needs on top of the item, as both files say. Expose it on `FDDTalkResult` so the trade-short lines can be spoken, and wire the gold for a gift, both in your one build. This ends when sw-talk-box-3 ends.
