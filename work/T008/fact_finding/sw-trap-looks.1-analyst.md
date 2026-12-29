I have what I need from the code and the earlier test results. Next I write up the answer.

# Was it the trap-finding formula behind the 45 failed searches on the dart trap?

## Summary
Almost certainly not. The trap had already gone off before the thief started searching, and the code never rolls a search on a trap that has gone off. So all 45 presses had no chance at all. In the Dec 25 results file, `trap_dart_01 sprung=True` already shows on the thief's first check (`diag-thief-start`, line 12) and again just before the search (line 18). In `DDTraps.cpp:455-460`, `RollNoticeFromSearch` stops right away when `!IsArmed()`, and `IsArmed` (`DDTraps.cpp:311-315`) is false once the store lists the trap as sprung. The formula itself would almost never miss 45 times in a row. The re-run is only a real test if the dart trap is still armed when searching starts. The next brief should require a check that shows `sprung=False` just before the search.

## What I noticed
- **Known (STATIC, from the code and data).** Searching near a trap uses `UDDGameStore::RollTrapSearch` (`DDGameStore_World.cpp:1209-1222`). It calls `SearchChancePct` (`DDRules.cpp:1526-1535`) and adds 5 for each point of the gods' "searching" bonus. It does not use the walking-past formula: `notice_base 15` belongs to `NoticeChancePct`, which only runs while walking (`TickNotice`). The question's "notice_base 15" is the wrong set of numbers for a search press.
- **The search numbers (rules.json lines 401-408, and line 229 inside the thief block, which starts at line 157):** base 20, +5 per Wisdom modifier point, +4 per Intelligence modifier point, +2 per level above 1, +10 thief search bonus, −5 per point of difficulty. The dart trap's notice difficulty is 2 (`traps.json:61`). A level-1 thief with no stat modifiers gets 20 + 10 − 10 = **20%** per press, kept between 5% and 95%. Pip's Wisdom and Intelligence are not in the results file, so the exact figure is unknown.
- **What that means (SIMULATED, arithmetic).** At 20% per press, 45 misses in a row has odds of 0.8^45 ≈ 0.00004. Even at the 5% floor it is 0.95^45 ≈ 10%. The pit trap, at difficulty 1, was found on the first press (line 14), which fits a working formula.
- **Why the dart trap had already gone off (inferred, not proven).** The warrior part of the test ended by setting off `trap_dart_01` (line 7). The thief part then started a new game (new id, line 10) without going back down through the doorway. My guess is that the hero was still standing on the dart plate, so the new game's fresh trap set it off at once. The other possibility is that the test's checks read leftover state. That would be odd, because the pit trap did reset to `sprung=False`. Either way, the search was aimed at a trap the game no longer treats as armed.
- **A second, smaller point.** `disarm-trap_pit_01` failed (line 16), and the pit then shows `sprung=True` (line 18). Disarm chance is 25–40% here (`TrapDisarmChancePct`, against disarm difficulty 3), so a failed disarm that sets the trap off is an ordinary result, not a fault.

## Patterns
This looks like the chest problem in the `t008-giant-chests` note: the test reported a result without checking that it was testing what it meant to. Here a FAIL was blamed on luck or the formula when the setup made success impossible. The test already prints the information (`diag-before-find`), but nothing acts on it. That is inferred, from this one file.

## Questions I asked
- *What would have to be true for this result?* Either a near-impossible losing streak, or a 0% chance. The code shows how a 0% chance happens, so that is the explanation.
- *Is this the formula we think it is?* No. A search press uses the search numbers (base 20), not `notice_base 15`.

## What I looked into
Code and data only (STATIC). I sent no helpers and ran no web searches; none were needed. I could not pull the closing part of the 7:17 PM reply out of its log, which is one long JSON line, so I don't know what that run changed or concluded.

## Proposals
- PROPOSAL (for the next search-and-traps brief): before any find step, the test script should require `IsTrapSprung=False` and `IsTrapDisarmed=False` for the target. If either is true, the row should say NOT RUN with the reason, not FAIL. Each class's part of the test should also start in a fresh place: move the hero off every plate, or go back down through the doorway, before starting the new game. Another option is to give each class part its own editor session. No constraints or authority change.
- Optional: the test could print the computed chance (`SearchChancePct`) along with the hero's Wisdom and Intelligence on each find row. Then the next 45-miss result can be judged straight away.

STATUS: done
OUTPUTS: none
ISSUES: Software Engineer (search-and-traps): the 45-press FAIL is a test-setup problem (the dart trap had already gone off, so it can't be found by searching), not a formula fault. The re-run must check the trap is armed before searching. Not checked: Pip's Wisdom and Intelligence, and what the 7:17 PM run concluded (its reply could not be read out of the log). Systems Designer: none; the formula numbers look sound for difficulty 2.
