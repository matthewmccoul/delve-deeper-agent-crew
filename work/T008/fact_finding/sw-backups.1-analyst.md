# Backups inquiry: one slot, the clunky route, and what happens to the dead after a restore

version: 1 · task: T008 · label: T008-inquiry-systems-sw-backups-1 · author role: Development Systems Analyst
inputs read: the inquiry brief; `work/T008/briefs/T008-sw-backups.md`; the engineer's reply in the run log (`agent_design/tests/logs/T008-sw-backups__20261227T071726Z.json`, the result field); `work/T008/software_report_backups.md`; the GDD (lines 343, 660–661, 801–808); `DDGameStore.cpp` lines 1132–1204; `work/T008/analysis/systems_06.md` lines 843–847; `work_order.md` line 53
evidence: STATIC (I read the records and code), WEB (one search). I ran nothing.

## Summary
The phrase the engineer built the dead-character rule around, "the dead stay as they were in it", is not in the GDD. It first appears in the Producer's brief, `T008-sw-backups.md` line 3, which put it after "GDD:". The engineer and this question both quote it as GDD text. What the GDD does say settles the dead-character question by itself: a restore returns the world to the backup's state. A hero who died *after* the backup comes back alive, and a hero who was dead *in* the backup stays dead, with the body and gear where they were. So restore is both a rescue tool and a reset. The GDD accepts that: players "can use it otherwise". One slot and a menu route behind confirms are sound choices, and the GDD gives the dev team the job of making backups clunky. The best question it raised: how did a paraphrase in a brief come to be read as the design document, and how often does that happen?

## What I noticed
- **What the GDD actually says.** It says three things about backups (observed):
  - Line 343: "Restoring a backup is mainly meant to recover from catastrophic glitches, though players can use it otherwise. The development team will make backing up and restoring deliberately clunky to access, to discourage their use as quick saves."
  - Lines 660–661: "Backups can be created and restored, returning the world to the backup's state."
  - Lines 806–808 (the revision record): QA-F3, "backups reroll assessments", was only partly accepted. Restore returns the world to the backup's state, and backups are mainly for glitches and clunky to reach.

  The lead heard the save-scumming worry and chose friction over a ban. Nothing in the GDD says how many slots, which menu, or anything about the dead.
- **Where the phrase came from.** "The dead stay as they were in it" sits after "GDD:" in the Producer's brief (observed). It is not in `producer_talk.md` or `decisions.md` either, so I can't trace it to the lead. My guess is that it was a summary of "returning the world to the backup's state" (inferred). That guess is harmless in itself. The trouble is that the engineer framed the choice as "rescue tool or only a reset" and wrote "Restore does not revive anyone" (report, line 26). That sentence is only true of someone who was dead in the backup.
- **The code matches the GDD.** `RestoreBackup` swaps in the whole saved game (`Game = Restored;`, line 1190), so deaths, bodies, gear, gold, day and relationships all come back as they were in the backup (STATIC). No test has covered a death yet (report, line 50).
- **Restore also autosaves.** It runs `AutosaveNow()`, and a comment says the pre-restore autosave moves to `autosave_previous` (lines 1200–1201). I did not read `AutosaveNow`. If each autosave shifts the files down one, the next ordinary autosave will push the pre-restore state out. That gives one step of "undo restore", not a lasting one (inferred, not checked).
- **No guard against restoring during a daily update** (observed, report line 67). The gods are stand-ins with no API key (temp note t008-job), and I expect the update finishes before the menu can be used, so it may not matter today (inferred). It will matter once the seven calls run at the same time over the network.
- **This question was sent after it had been called unnecessary.** `systems_06.md` line 847 had already said these calls "are small, reasonable and the team's to record. I wouldn't send a fact-finder for them." A request went out anyway (observed). It cost little, and it found the misquote, so it was not wasted.

## Patterns
- **A summary hardening into the source** (inferred). A summary in a brief gets quoted downstream as though it came from the source. Here the chain was: Producer's summary, then the engineer's "GDD says", then a fact-finding request that quotes the GDD. `t008-hobb` and `lead-team-decides` show the crew already marks the lead's words carefully. GDD quotes in briefs get no such marking.
- **"Built, but the rule's hard case untested."** As with the chest test in note t008-giant-chests, the test proved the easy path (gold came back) and not the rule's hard case (a death). This is in line with the gdd-first note, which postpones extra checks, but the dead question is the rule itself, not polish.

## Questions I asked
- *What is the source of this?* It found the misquote.
- *Who benefits from this?* If restore never brought anyone back, it would protect the Wait/Switch death rules but break "players can use it otherwise". The GDD sides with letting players use it.
- *What would change this?* Real LLM calls. With a stand-in decider, re-running a day may give the same reading. With an LLM it may not, which brings back the "reroll" worry from QA-F3. More slots make rerolling easier.
- *Where are the areas for improvement?* "Clunky" here means one menu away plus two confirms, which is not very clunky.

## What I looked into
- WebSearch, standard mode, 2026-12-27. Roguelike save design is a trade between crash safety and save-scumming. Cogmind keeps crash recovery by overwriting a single rolling save rather than keeping a history. Dungeons of Dredmor deletes the save only on death. RogueBasin calls backup reverts "savescumming", widely considered cheating. Commenters on itch.io note that a single slot is a deterrent, not a lock, because players can copy files by hand. No source names "one backup slot" as the standard. Confidence: medium that one slot fits a crash-recovery purpose; low that any norm exists. Sources: [RogueBasin, Save Files](https://roguebasin.com/index.php/Save_Files), [RogueBasin, Permadeath](https://www.roguebasin.com/index.php/Permadeath), [r/roguelikedev FAQ Friday #20, Saving](https://redlib.ssps.io/r/roguelikedev/comments/3jk3xm/faq_friday_20_saving/cupwkw7/?context=3), [Game Developer, The Game Design Lessons of Permadeath](https://www.gamedeveloper.com/game-platforms/analysis-the-game-design-lessons-of-permadeath), [itch.io post](https://itch.io/post/5081201).
- I sent no helpers. The question was narrow, and the records answered it.

## What I can say for the next brief
- **Known, from the GDD:** restore returns the whole world to the backup's state. The dev team decides how clunky backups are. Using them for something other than glitches is allowed, just discouraged.
- **Known, from the code:** the whole game is swapped. One slot. Two confirms on restore, one on making a backup.
- **Likely:** one slot is right for "mainly for glitches", and it keeps reroll trouble small. A character who died after the backup coming back alive is the intended result of a whole-world restore, not a bug.
- **Nobody knows yet:** whether the lead meant something more by "the dead stay as they were". Whether restore during a daily update breaks anything. How long the `autosave_previous` safety copy lasts.

## Questions for the developer
1. Did you ever say "the dead stay as they were in it"? Or is "returning the world to the backup's state" the whole rule, so that a hero who died after the backup comes back alive?
2. Is a menu row with two confirms clunky enough, or did you picture something harder to reach?

## Proposals
- **PROPOSAL 1, the dead-character rule:** keep the whole-world snapshot as built, and drop the claim that "restore does not revive anyone" from the report and the next brief. Instead write: "a restore brings back each character as they were when the backup was made". Alternative: keep the dead dead even across a restore. The GDD does not support that, and it would make restore more than a snapshot. It changes no constraint, because it follows the GDD's words.
- **PROPOSAL 2, clunkier and safer:** offer restore only from the game-select or load screen, not from inside a running game. That is clunkier, and it also stops a restore from landing mid-update without needing a separate guard. Alternative: keep the menu row and add a check that refuses restore while a daily update is running. Either is the dev team's call, since the GDD gives "clunky" to them. UI/UX should say where the row goes.
- **PROPOSAL 3, process:** in briefs, quote the GDD only in quotation marks with a line number, and label any Producer summary "(Producer's summary)". This is a brief-writing convention, not a change to constraints or authority. The Producer would carry it.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: the brief `T008-sw-backups.md` put "the dead stay as they were in it" under "GDD:", but the GDD does not say it. Correct the next brief for backups, and note it in `software_report_backups.md`'s follow-up.
- Systems Designer: record the team's decision on PROPOSAL 1 (whole-world snapshot, a hero who died after the backup comes back alive) and on one slot, in `work/T008/design/decisions-*.md`.
- Software Engineer (next run on backups): add one test row for the death case: make a backup, die, restore, and check that the hero is alive. Read `AutosaveNow` to see how long `autosave_previous` survives. Decide on restore during a daily update (PROPOSAL 2).
- UI/UX Designer: where the backup row sits.
- Producer, for the lead: Questions for the developer, items 1 and 2.
