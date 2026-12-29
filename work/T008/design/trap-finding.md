# Finding traps: what changed, and why (December 25, 2026, 11:40 AM Eastern)

Written by the Producer. PROPOSAL, and easy to change.

The GDD says a search reveals traps, by a formula from Intelligence, Wisdom, level and class. The game rolled the weaker "walking past" formula for traps even in a search: 5 + 4 x Wisdom - 5 x difficulty. Every trap has difficulty 3, so a new hero had 0% for ever.

1. A search (F) near a trap now uses the search formula, as hidden places and secret doors do: `RollTrapSearch` in `DDGameStore_World.cpp`, called from `DDTraps.cpp`.
2. Walking past starts from 15 and not 5 (`notice_base` in `rules.json`).
3. The pit has notice difficulty 1, the darts 2, the gust still 3 (`traps.json`).

To go back: `notice_base` 5, all three at 3, and `RollNotice` in place of `RollTrapSearch`.

Seen on the way and not changed: when a hero first walks past a hidden place, the game rolls to notice it and then does nothing with the answer (`UDDSearchSubsystem::NoticeTick` in `DDSearch.cpp`). For the Systems Designer: what should a hero see or hear then?
