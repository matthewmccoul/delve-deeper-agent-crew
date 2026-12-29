# Report: search odds, XP curve, time and rest costs

## Answer

No source I could read gives search odds, XP tables, inn costs or Wait times for Phantasy Star or Shining in the Darkness. The one verified reference data is a Phantasy Star (Master System) XP table per character. For Delve Deeper, the working numbers are in our rules.json. They are marked PROPOSAL and I did not confirm approval.

## Verified (I opened these)

- **Phantasy Star (SMS) XP totals**, RPG Classics shrine, https://shrines.rpgclassics.com/sms/ps1/characters.shtml, fetched by me. Copyright 2006, no update date. Not official. Totals at L10 / L20 / L30: Alis 1050 / 8500 / 63000; Myau 1700 / 9500 / 60000; Odin 1400 / 10500 / 60000; Noah 1100 / 12000 / 50000.
- **Our search formula**: rules.json l.374-387. Base 20, +5 per Wis mod, +4 per Int mod, +2 per level above 1, -5 per difficulty point, clamped 5-95%, 3 s per search. DDRules.cpp:1425-1434 matches. Called at DDGameStore_World.cpp:741 and :825. GDD l.289-290 still says "to be developed", so the GDD is out of date here.
- **Our XP curve**: rules.json l.311-323. Totals for levels 1-11: 0, 150, 500, 1100, 2000, 3200, 4800, 7000, 10000, 14000, 20000. Cap: XP stops at xp_need[level+1] - 1 until a successful rest (rules.json l.326). GDD l.246-250 says the same. Its 150/500 example "illustrates" the rule only.
- **XP events**: rules.json l.328-338 (flee 5, trap triggered 5, trap avoided 10, trap disarmed 15, door picked 15, door broken 10, door magic 10, secret found 20, search found 10).
- **Inn**: rules.json l.409-415. Cost 0 gold, 1 day, full heal, lifts XP cap. Its note says this overrides the GDD "10 + CON" heal, dated 2026-12-23, citing plan.md (not read by me).
- **Wait and death**: rules.json l.416-418 gives 6 + d6 days. DDRules.cpp:1458-1460 has WaitDays = base + roll(1, 6). Revive fee 10 gold (rules.json l.419) is marked PROPOSAL at DDRules.h:97.

## Where the sources disagreed

- **Wait scaling.** GDD l.230 says the Wait delay depends on floor. GDD l.225-226 says the floor example "illustrates" intent, not fixed values. The code has no floor term: it is a flat 6 + d6. DDRules.h:233 says "7 to 12 on floor 1". Only floor 1 exists in the demo, so no number conflicts in play, but later floors are undefined.
- **Inn heal.** GDD l.222 says 10 + CON HP. rules.json says full heal. The file says this is an override; I did not check plan.md.
- **Citation fix.** n4 cites DDGameStore.h:175 for "6 plus a d6". The comment is actually at DDRules.h:233.
- **n2 curve summary.** n2 says "roughly 7-8x per 10 levels". The table gives 4.2x to 10.9x depending on character and band. I rejected n2's summary; the table is correct.

## Claims I did not check (not used)

- Wizardry, Ultima and reader-comment claims (n2, Filfre article, 2012-03-23).
- Carpenter's 2003 Game Developer article and the other design articles (n3).
- Glitchwave and Mogelpower pages (n1, n3). Mogelpower's encounter rate is blank.
- The TAS meseta figure (n1).

## Not found

- Phantasy Star or Shining in the Darkness search odds, XP tables, inn costs, or rest and Wait times. Sources tried: Sega Retro (bot check), TCRF (page ignored: text addressed to AI), StrategyWiki contents, Data Crystal (403), Glitchwave, Mogelpower snippet.
- Notes: n1-n4 are all present. None is missing.
- Not read by me: the T008 brief body, the T008 reply log, and plan.md.

## Unsure (my reasoning, not in any source)

- Whether the rules.json numbers are approved. The T008 reply treats them as TBD.
- Whether Wait should scale by floor later. The GDD says yes, the code does not.
- Whether the per-character Phantasy Star curves can guide one shared table. I suspect not, since the characters differ.
