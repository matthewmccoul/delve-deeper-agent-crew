# Report: does Hobb give a rumour to a hostile hero, and which god-standing lines fit Hobb?

## Answer

Neither the GDD nor the team's decisions settle the hostile case. Decision 2 says every hero gets one rumour a day, which read literally includes hostile heroes. The GDD's beggar clause sets no limit and never mentions hostility for rumours. The built code gives hostile heroes no standing rumour. That is a code choice, not a stated rule, so it is a live conflict for Narrative and Systems to decide.

For god-standing lines, the code's filter leaves hostile, threatening, neutral and friendly lines that do not mention "the cards". Allied has no line that passes the filter.

## Findings (verified by me unless marked)

- Decision 2 says each hero gets one new rumour from Hobb per in-game day, and a repeat ask the same day gives the same rumour. It says nothing about hostile heroes. Source: work/T008/design/decisions-rules.md, lines 20-28.
- GDD, Beggar: can be asked for rumours "chosen at random", including "the adventurer's standing with the gods". More accurate the more he likes the adventurer. No hostile clause. Source: 08_Final_GDD_Extracted.txt, lines 352-354.
- GDD, standing scale: hostile is defined only as "attacks on sight" (line 264). It is never linked to rumours. Grep for hobb, rumour and hostile in the GDD found no other rumour clause.
- Code: for the hostile band the allowed rumour tier is only "none" (DDWatchers.cpp, lines 1269-1273). God-standing lines are added only for threatening and up (lines 1301-1305). A code comment at line 1185 says hostile gets none.
- Code: god-standing lines are read from seer_lines.json, hints.god_standing (DDWatchers.cpp, lines 1186-1208). A line is skipped if it contains "cards" (line 1203).
- Design copy of the lines: work/T008/design/seer_hints_more.json, lines 32-53.
  - Hostile: lines 34-35, no "cards". Pass.
  - Threatening: lines 38-39, no "cards". Pass.
  - Neutral: line 42 passes. Line 43 ("The cards shrug") is skipped.
  - Friendly: line 46 passes. Line 47 ("The cards like your luck") is skipped.
  - Allied: lines 50 and 51 both say "cards", so none passes.
- The built report (sw-hobb-rumor reply, Dec 27, 7:36 UTC run file, which is 2:36 AM Eastern) lists the same open items: hostile conflict, Narrative to write Hobb-specific god lines, and a QA test that hostile gets nothing. Source: agent_design/tests/logs/T008-sw-hobb-rumor__20261227T073622Z.json (single-line JSON; found by search, not read in full).
- Team note n4 cites watcher_lines.json lines 352-354 as the "none" tier lines and says they read as refusals ("I've got nothing for you today."). I did not open that file, so this is unverified.

## Where the notes disagreed

- n1 and n3 say nothing about the team's files, because they were web-only. They do not conflict with n4. They are not evidence for this game.
- n2 is web-only and cites precedents (Outer Worlds, Fallout forum, Necromancer's Tale). Its suggestion of a visible refusal plus a backup route is its own inference and is not sourced for this game.
- n3 cites Crimson Desert from a search snippet only (its page returned HTTP 429). Not verified.
- No note contradicts another on the team's facts. n4 is the only note that reads the team's files, and I confirmed its key claims in the code, decisions and GDD.

## Not found

- Any GDD or decision text on hostile heroes and rumours. Searched the GDD and decisions-rules.md.
- Any engine or Epic documentation on rumours or god standing. The web gives no answer here (n1).
- Any tested wording for a hostile refusal. No source gives one (n2).
- Whether seer_lines.json (the file the code reads) matches seer_hints_more.json (the design copy). I read only the design copy. I did not check the live file.
- Whether the "none" tier lines in watcher_lines.json are rumour lines or refusals. Not opened.

## Notes present

All four notes are present: n1.md, n2.md, n3.md and n4.md. None is missing.

## Unsure

- Hostile getting no rumour is a code decision, not a stated rule. Decision 2 literally covers every hero, so the code may conflict with it. Narrative and Systems owners should decide.
- The "cards" filter is the code's way of keeping the seer's voice out of Hobb's lines. It also drops the allied band entirely. Narrative will likely need to write allied lines.
- My own inference, not sourced: a hostile refusal that says why, plus a route back, would fit the design better than silence. No source confirms this.
