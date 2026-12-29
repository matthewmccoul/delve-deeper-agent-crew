# Report: failed trap disarms and thief disarm rates (sys-disarm)

## Answer
No source found says how Mordor: The Depths of Dejenol or Shining in the Darkness handle a failed disarm, whether retries are allowed, or what their thief disarm rates are. Q1 to Q3 for these two games are unresolved. The closest documented analogues (not reference games) all say a failed disarm springs the trap, and some allow retries on easier cases. That supports the current code design as a known pattern, but it is not evidence about the reference games.

## Notes check
- n1 to n4 are all present. No note is missing. The folder also holds .json and .err sidecar files, which are not notes.

## Findings with sources
- Wizardry I-V chest traps (fan wiki, undated, last edited 9 Dec 2024 per page; read by me): a failed disarm gives "You could not disarm it!" (retry possible) or "You set it off!" (trap fires). On easier levels a wrong name usually allows a retry; on deeper levels it usually fires the trap. Agility governs the roll. No percentages. https://wizardry.wiki.gg/wiki/Traps
- Wizardry newer mini-game (same page, game unnamed): three attempts, trap fires after the third failure; each miss costs 1 Fortitude. No rates. Same page.
- RPGClassics chest page (undated; game not named on the page; maintainer says shrine is "under construction"): "If you fail, the trap will go off and hit you with the preset trap." Failed lock picks allow retry. Red chest: trap fires, chest still opens. Black chest: trap fires, chest stays locked. No rates. https://tartarus.rpgclassics.com/wtfl/chests&trapinfo.shtml
- Baldur's Gate 3 (search snippet only, not a reference game): a failed disarm sets off the trap and may break the toolkit. https://bg3.wiki/wiki/Trap_Disarm_Toolkit (snippet from search; page not read)
- Our code, DDGameStore_World.cpp lines 1268-1279 (read by me): chance = TrapDisarmChancePct(Dex mod) minus 5 per point of disarm difficulty, clamped 0-100. On a failed roll the code calls SpringTrap with no resist roll. Only Dex is used; no class term. Confirms n4.
- Our GDD (08_Final_GDD_Extracted.txt:291, per n4): "A found trap can be disarmed or avoided. A triggered trap goes off." No failed-disarm rule, no rate.

## Where the notes disagreed
- Mordor in-game help: n1 reports a help text saying Dexterity governs disarming, from an unopened archive-mirror search result. n3 found no relevant Mordor results. My own search also found no Mordor trap page. I could not confirm the help text; I do not use it.
- Wizardry "Thief/Ninja bonuses" (n1, from a snippet): the page says a Thief or a high-level character can disarm, but gives no bonus numbers. Treat as unconfirmed.
- Wizardry game version: n2 calls it a Wizardry I-V fan wiki; the mini-game section names no game. Only the older system is clearly I-V.
- n2 and n3 agree on the Wizardry mechanics, and the page confirms both.

## Not found
- Disarm failure rules, retry rules, or disarm rates for Mordor: The Depths of Dejenol or Shining in the Darkness. Searched: general web results, the Dejenol manual (per n1, an image-only scan the tool could not OCR), StrategyWiki (403), a Vizzed guide (hidden hole traps, no disarm detail). Sega Retro (segaretro.org/1310) was not opened by any note.
- Unreal Engine 5.8 release notes: unreadable (the page showed 5.9 notes, per n1). Not useful for this question anyway.
- Darkest Dungeon and a Dungeon Depths issue (n2): unverified; not used.
- The 20-34% pit chance and the 15-point penalty (n4): the pit's difficulty is not in the files read; the value is copied from a gust trap. Unsourced.

## Unsure
- Whether any analogue's rules (Wizardry, RPGClassics, BG3) carry over to the reference games. Likely not without a source.
- The "5 of 7" pit test in n4 may rest on about 4 draws (per another team's note); I did not check the logs.
- Next steps for the lead: an OCR'd Dejenol manual, a readable Shining manual or FAQ (GameFAQs, Sega Retro scan), or a ROM disassembly for Shining (needs a legal copy).
