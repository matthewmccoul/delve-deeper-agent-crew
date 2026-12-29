## Summary

I read the search code from start to finish and found no fault that would stop hid_01 from ever being found. Your arithmetic is right. Hidden() is filled at runtime, because the same list drives both the reach loop and the spot lookup. 55 to 61 real searches with no find is unlucky, about 2 in 100, and it is not a sign of a bug. I did find two smaller faults next to it. The walk-by notice roll is thrown away, so it can never find anything. And the gods' "searching" bonus counts for traps but not for hidden places. On the design question, my view is that 6% every 3 seconds is too thin for an ordinary warrior. The Systems Designer decides that.

## What I noticed

- **The 6% is confirmed** (STATIC). `DDRules.cpp` 210: Mod(9) = floor(-1/2) = -1. `rules.json` 401–414 gives base 20, -5 for each WIS mod point, -4 for each INT mod point, and -5 for each point of difficulty, with a 5% floor. `hidden.json` gives hid_01 difficulty 1. The warrior's `search_bonus` is 0 (`rules.json` 133, in the warrior block). That makes 20 - 5 - 4 - 5 = 6%.
- **The search chain holds together** (STATIC). The order is: `DDSearch.cpp` 271–300 BeginSearch, then 303–337 FinishSearch, which runs one roll for each unfound spot within 400 cm of SearchOrigin, then `DDGameStore_World.cpp` 1306–1343 SearchHidden. HiddenSpotOf (111–121) looks in the same `FDDRules::Get().Hidden()` list that FinishSearch loops over. If FinishSearch reaches a spot, the lookup finds it. So "is Hidden() populated" is answered yes by the structure of the code. The roll is `RandRange(1,100) <= Pct` (`DDRules.cpp` 229–240), which is correct.
- **The random seed is not stuck** (STATIC). `DDGameStore.cpp` 895 picks a new seed at Initialize. Nothing in the run's reply calls SetSeed (I searched for it). So the three runs were independent draws.
- **The engineer's count needs correcting** (observed). "122 F presses" is a count of presses, not searches. A press during a running search only ORs in trap and door finds and returns (`DDSearch.cpp` 273–277). The Producer's figure of about 55–61 real searches is the one to use.
- **Fault 1: the notice roll does nothing** (STATIC, observed in code). NoticeTick (`DDSearch.cpp` 374–375) calls `Store->RollNotice(...)` and ignores what it returns. `RollNotice` (`DDGameStore_World.cpp` 1453–1463) only returns a bool. When the quiet walk-by roll succeeds, nothing is marked, no stone appears and no line is said. For this hero it would be 15 - 4 - 5 = 6% anyway, but it is a path that can never pay off.
- **Fault 2: the gods' bonus is uneven** (STATIC). `RollTrapSearch` (1474–1475) adds `5 * CheckBonusFor(..., "searching")`. `SearchHidden` (1321) does not. The GDD ("Assessment Consequences") says a god's favour modifies success on "searching". I did not check whether `RollSecretDoor` (around 1428) adds the bonus. Someone should look.

## Patterns

This is the second time a search chance near the floor has made a test look broken. The comment at `DDGameStore_World.cpp` 1465 says the notice formula "gave a new hero 0 percent" on traps, and the crew built a separate trap roll because of it. My inference is that `rules.json`'s search block has never been tried with an ordinary starting hero. Every test with a WIS 9 / INT 9 warrior will run into the 5–6% floor. Each time, an engineer spends a run on what looks like a fault.

## Questions I asked

- **"What is the evidence?"** The engineer's evidence was "the reach check passes and each press runs the search". That does not show a roll happened against hid_01 in particular. Nothing logs a miss for each spot. That gap is why nobody could tell bad luck from a bug.
- **"Who benefits?"** A miss line for each spot (`DDEVENT search hidden=<id> chance=<n> roll=<r>`) would help QA and any future engineer. It changes no balance. It goes in the same place as the existing T007 test-aid line (`DDSearch.cpp` 343).

## Questions for the developer

None of these need you. The search rate belongs to the Systems Designer. The team was given that kind of decision on Dec 27.

## Proposals

- **PROPOSAL (Software Engineer, diagnostic only):** in SearchHidden, log one DDEVENT for each roll, giving the spot, the chance and the roll. This answers "fault or luck" from a single run in future.
- **PROPOSAL (Software Engineer):** give NoticeTick's successful roll the same effect as a find, or remove the roll. Add the "searching" god bonus to SearchHidden so it matches RollTrapSearch. Both are rule mending, not rebalancing.
- **PROPOSAL (Systems Designer decides), my view:** 6% every 3 seconds works out to about 50 seconds of standing still for an even chance at 2 gold. The GDD ties search to INT, WIS, level and class, so a warrior should be weaker at it than a thief. But the "found" path should not be one an ordinary hero almost never sees. One option is to raise `search.base` or the `min_pct` floor to something like 15–20%. Another is to make a miss on a difficulty-1 spot raise the next roll there. A third is to leave the rule as it is and accept that warriors rely on magic or the thief. QA's high-WIS thief test (about 40%) will show only that the find path works. It will not show whether the rate is right.

STATUS: done
OUTPUTS: none
ISSUES: Software Engineer: the NoticeTick result is thrown away (`DDSearch.cpp` 375), and SearchHidden lacks the "searching" god bonus (`DDGameStore_World.cpp` 1321). Software Engineer: optional DDEVENT log line for each spot roll, diagnostic only. Systems Designer: decide whether 6% (5% floor) every 3 seconds is the rule for an ordinary warrior. Unchecked: whether `RollSecretDoor` adds the god bonus.
