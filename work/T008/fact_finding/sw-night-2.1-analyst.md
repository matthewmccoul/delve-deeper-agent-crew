The same-bandit-once check doesn't need a separate live run before QA. Its premise is also wrong: the score does show the difference, and so does the page. The band-gate question can go to the user, but folded into a question that is already open in `screens.md` 2.7, not as a new one.

---
version: 1 · task: T008 · author role: Development Systems Analyst · label: T008-inquiry-systems-sw-night-2-1
inputs read: the inquiry brief; `work/T008/briefs/T008-sw-night-2.md`; `work/T008/software_report_sw-night-2.md` (the engineer's full report); `DDSceneCreature.cpp` lines 106–134; `DDWatchers.cpp` lines 430–469 (`NoteMorning`); the plugin `watchers.json` (the bandits' entry, lines 519–533, and the score rules at lines 15–24); `work/T008/design/screens.md` lines 125–149, 413 and 432; `work/T008/fact_finding/sw-night.1-analyst.md` (its options); a search of `decisions.md`, `producer_talk.md` and `work_order.md`.
evidence label: STATIC (I inspected these files). The run results I quote are the engineer's EXECUTED run 022107Z. I did not re-run anything.
Not read: the raw run log `T008-sw-night-2__…json`. Python through Bash was refused ("requires approval"), so I worked from the engineer's report file instead.

## Summary
The engineer says the same-bandit-once rule can't be seen in the score while `max_per_night` is 2. The numbers in `watchers.json` say otherwise. The bandits start at 30, each attack is −6, the cap is 2 and the nightly move limit is 15. So two blows on one bandit give 30→24 if the guard works (one count, still threatening, fallback page) and 30→18 if it doesn't (two counts, hostile, the hostile line shows). The two cases differ in the score, in the log line (`attacked:bandit x1` vs `x2`) and on the page. That makes it a cheap test row for QA rather than a job that must run first. On the band gate, the thing worth asking is something nobody has named yet. After one blow the page says "Nothing you did was noticed." That isn't true: the bandits noticed, and their score moved 30→24.

## What I noticed
- **The guard is real, and it is per creature (observed).** In `DDSceneCreature.cpp:114-118` the first blow on a creature whose id starts with `bandit` sets `bAttackNoted` and records one `attacked:bandit` deed. Later blows on the same creature record nothing. As the engineer says, it resets if the actor is created again. I couldn't find out whether bandits are re-created when the hero leaves and comes back. If they are, someone who walks out and back in mid-fight gets counted twice. Inferred, not checked.
- **The cap doesn't hide the guard (observed, plus arithmetic).** The cap only hides a broken guard when the uncapped count would be over 2 anyway, for example two bandits struck twice each. For one bandit struck twice: 1×−6 = −6 with the guard, 2×−6 = −12 without it. The nightly limit of 15 doesn't touch −12. Run 022107Z already printed `attacked:bandit x2 -12` for two bandits, so the log format the check needs is proven.
- **Fallback after one blow (observed).** The text comes from `DDMenuShop.cpp:595`. `screens.md:140` defines `day.none` only for "No deeds **and** no change". The spec has no case for a deed with no band crossed, and the code shows `day.none` there. That gap, not the gate itself, is where what the player sees goes wrong.
- **What works (observed).** In 022107Z all 43 rows passed, including Enter, Escape and E. The test-side `keep_alive` fixed the real cause of earlier failures, the hero dying in the dungeon, without touching game code. The engineer kept it clearly labelled as TEST SETUP. That is good practice.

## Patterns
This piece has been through several rounds: sw-watchers blocked, sw-night needs-revision, sw-night-2 built. Each round found that the test, not the watchers, was the problem: a gift too small to change anyone, then a hero who died before resting. Inferred: the night page is sensitive to test setup, so each new rule check should state up front the score it expects and the page it expects. That way a quiet page means something definite.

## Questions I asked
- **"What evidence would tell the two outcomes apart?"** This turned up the 24-vs-18 difference, which is the whole of the first answer.
- **"Who is affected, and how?"** The player who strikes one bandit and rests is told nothing was noticed, while the boss's toll band can already be closer to hostile. That runs against the GDD line "Even in the dark, someone is always watching."
- **"Has this already been decided somewhere?"** `screens.md:149` (2.7) and `:432` already hold an open question for the user: list the deeds on the night page, or hide them, which bears on PP-F1. I found no ruling in `decisions.md`.
- **"Is the cost worth it?"** One more step in a test that already exists is cheap. A separate engineering run only for this is not worth it.

## Questions for the developer
- When the hero has done something a watcher cares about but no stage has changed, what should the night page say? Choices: the present "Nothing you did was noticed."; a hint that names no one (for example "Word of your deeds is going round."); or the deed list from `screens.md` 2.4, which is already open as question 2.7.

## Proposals
- **PROPOSAL (testing; changes no rule or authority).** Don't hold QA for this. Add one test row: on a new day, strike one bandit twice, rest, and expect `attacked:bandit x1 -6` in the log. Starting from 30 that means 24 and the fallback page. Starting from the 18 left by the current test, it means 12 with no band crossed. If the row reads `x2`, the guard is broken. Owner: QA Tester, or the engineer if the next brief touches this test anyway. If the Producer wants to know first, also check whether a bandit is re-created when the hero leaves the floor and comes back.
- **PROPOSAL (UI/design; FLAG: the user decides, because it touches screens 2.7 and PP-F1).** The band-gate choice can go to the user now, but as one question, not a separate gate question. Merge it into 2.7: "What does the page show when a deed was done but no stage changed?" The choices:
  - (a) keep the gate and only rewrite `day.none` for this case so it isn't false. This is the smallest change and Narrative/UI could draft it.
  - (b) a line on any score move.
  - (c) a balance change.
  - (d) the deed list from 2.4.

  Option (a) is already working, so nothing waits on this. My lean is to at least stop the page saying something untrue. The user decides.

STATUS: done
OUTPUTS: none
ISSUES: Same-bandit-once has no live check yet, and none needs to run before QA (QA Tester: add the one-bandit-twice row, expect `x1`). Whether bandits are re-created after leaving and coming back is unknown (Software Engineer to check). `day.none` reads false when a deed was done but no band changed, a case `screens.md` 2.5 doesn't cover (UI/UX Designer and Narrative to draft wording, Producer to fold it into question 2.7 for the user). I could not read the raw run log because Bash/python3 was refused, so I worked from the engineer's report (launcher allowlist, Producer to note).
