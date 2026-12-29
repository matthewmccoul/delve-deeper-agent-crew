version: 1
task: T008 (piece: search-and-traps; brief T008-sys-disarm)
author: development-systems-designer
status: review done. Every recommendation is a PROPOSAL; none is approved.
inputs read: work/T008/briefs/T008-sys-disarm.md; work/T008/fact_finding/sw-trap-thief.2-ctp.md; work/T008/software_report-sw-traps.md; our code, read only: DDGameStore_World.cpp lines 1224-1360 (TryDisarmTrap, TryResistTrap, SpringTrap), DDRules.cpp/.h (TrapDisarmChancePct, TrapResistChancePct, Mod), rules.json trap_torch block; the reference project /mnt/c/Users/matth/DelveDeeperTest_bake/ (Source/ and Plugins/DelveDeeperContent, searched for "disarm" and "trap"); GDD "Encounter Choices and Outcomes", "Progression", "Coordination and Human Review".
evidence: STATIC (reading the code and data). The chance table is SIMULATED (a python3 calculation of the formula as read; no game run).

# Failed disarm and pit disarm chance

## What the reference does
- **Nothing.** The reference project has no code for disarming, resisting or springing a trap, and it gives no disarm chance. A search of its Source/ for "disarm" finds nothing. The only "trap" data is in the content plugin: three trap *slots* in floor1_map.json (trap_dart, trap_store, trap_pit), each marked "PROPOSAL kind; effects Systems", plus a check that the count is 3. storeroom_puzzle.json says the trap_store effects are TBD. (The "Resist" hits in DDMordorRun.cpp and MordorPanel.cpp are Mordor stat-tab UI, not trap rules.)
- The GDD says only: "A found trap can be disarmed or avoided. A triggered trap goes off." XP comes from "surviving encounters—including traps".
- So both answers below are PROPOSALS. Changing a game rule needs the lead.

## What the code does now (STATIC)
- Disarm chance = clamp(35 + 7 x DEX mod, 5, 90) - 5 x the trap's disarm difficulty. The pit and the dart have difficulty 3, so the penalty is 15. There is no class term: a Warrior disarms exactly as well as a Thief.
- If the disarm fails, the code calls SpringTrap with **no resist roll**. Stepping on the plate *does* get a resist roll (clamp(20 + 6 x DEX mod, 5, 90)). So deliberately disarming a trap you have found is riskier than walking onto it blind. And because the plate is then sprung, there is no second try.
- Locks work differently: a failed pick can be tried again at no cost.
- I found no record that approves "a failed disarm springs with no resist". The code comment is its only justification. The CTP found the same.

| DEX mod | pit disarm | plate resist | chance of being hurt per disarm try, now | with option B |
|---|---|---|---|---|
| -1 | 13% | 14% | 87% | 75% |
| +0 | 20% | 20% | 80% | 64% |
| +2 | 34% | 32% | 66% | 45% |
| +4 | 48% | 44% | 52% | 29% |

(SIMULATED, from the formula as read. A DEX 14 Thief, mod +2, gets 34%. This matches the "about 34%" in software report open item 5.)

## (1) Should a failed disarm spring the trap?
These are the options, as the CTP lists them:
- **A. A failed disarm leaves the plate armed.** You can try again; each try costs time. This matches locks, but there is no risk unless a fail margin is added.
- **B. A failed disarm springs the trap, but the trap's normal resist roll still applies.** It keeps the risk the GDD's "a triggered trap goes off" implies, and it is never worse than walking onto the plate. It needs one code change and no new data.
- **C. Keep the code as built** and have the lead write it into the rules.

**PROPOSAL: B, with an optional variant B+.** In B+, a fail by a small margin (for example within 10 points of the chance) leaves the plate armed, and a worse fail springs it. Adjustable parameter: `disarm_safe_fail_margin`, 0 to 15, starting at 10; set it to 0 for plain B.
Why: a trap you found and chose to work on should not be more dangerous than one you never saw. The GDD offers "disarmed or avoided" as rewards for finding a trap, and C turns finding a trap into a penalty for anyone who tries to disarm it.

## (2) What chance should a pit disarm have?
- Reference: none. Current code: 20% at DEX mod 0, 34% at mod +2.
- **PROPOSAL:** about 55% for a level-1 Thief with DEX mod +2, about 30% for a non-Thief with the same DEX, plus 7 points per DEX mod, clamped 5 to 90. One way to get there, using parameters that exist or are named here:
  - keep `disarm_base` 35 and `disarm_per_dex_mod` 7, and keep 5 points per difficulty point;
  - add a class disarm bonus (new parameter `class_disarm_bonus`: Thief +20, others 0; range 10 to 30);
  - optionally add +2 per level of the selected class (`disarm_per_level`, 0 to 3).
  Result: Thief, mod +2, pit = 35+14+20-15 = 54%. Warrior, mod +2 = 34%.
- Why: the Thief should be the class that handles traps, and with option B a Thief at about 55% is hurt on roughly 31% of tries (SIMULATED, 0.46 x 0.68), which is a real risk without being a punishment. The GDD says class requirements and values are TBD, so the numbers are starting points for playtests. The pit's difficulty values themselves are PROPOSAL placeholders copied from trap_02, per the CTP.

## Test criteria for QA (for whichever rule the lead picks)
1. The trap log line records the chance, the DEX mod and the class for every disarm and every resist roll.
2. Each game uses its own seed. The CTP found that run 2 reused run 1's seeds, so the 2-pass/5-fail result is really about 4 distinct draws and proves nothing about the rate.
3. The test's expected chance comes from the formula and the character's real DEX, not "35 percent and a bit".
4. Under B, a failed disarm is followed in the log by a resist roll. Under A or B+, the plate stays armed and a second disarm attempt is accepted.
5. Rate check: 200 seeded attempts per case, with the observed rate within ±7 points of the formula.

## What works
The parts are clean and data-driven: the chance comes from rules.json, difficulties come from traps.json, trap XP is limited to once per day, and the dart trap rolls resist per hit. The fix is small whichever option the lead picks.

## Open questions for the lead (via the Producer)
- Q1: Which failed-disarm rule: A, B, B+ or C?
- Q2: Should disarming be a Thief strength (a class bonus), or open to everyone equally as now?
- Q3: What target chance for a level-1 Thief on the pit? (Proposed: about 55%.)

REVIEW: reject - the code springs a trap on every failed disarm with no resist roll, a rule no record approves that makes disarming a found trap riskier than walking onto it, and the pit chance (20-34%, no class term) has no approved target; both need the lead's ruling.
