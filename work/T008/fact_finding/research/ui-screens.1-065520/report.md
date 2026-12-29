# Report: how day-end consequences and NPC tone link to deeds (ui-screens)

## Answer

Nobody on the team found a source that explains how Shining in the Darkness, Mordor: The Depths of Dejenol, or Phantasy Star show day-end consequences or NPC tone. The only game-specific source is one 2017 player retrospective on Shining. For Delve Deeper, our own files show a design with hidden score bands and a morning-after line per watcher. They do not yet show how a watcher learns of a deed, so the night's-change page cannot yet name deeds.

## Notes checked

- n1.md, n2.md, n3.md, n4.md are all present. No note is missing. The .err and .json files beside them are run logs, not notes.

## Findings, with sources

- **Shining in the Darkness:** town NPC dialogue changes after major events, and NPCs comment on your feats. Baron Vyrun's attitude moves from grudging to respect as his soldiers fail while you clear trials. Source: Kotaku, Peter Tieryas, 30 Dec 2017, https://kotaku.com/the-trials-and-tribulations-of-shining-in-the-darkness-1820587230. I opened this page and the article says both points. It is a player's memory, not an official source.
- **Roadwarden (designer postmortem):** relationship points are hidden; the change shows through greetings and grayed-in options. Burnt bridges and floodgates tie choices to deeds, and callbacks to small earlier choices are called cheap and effective. Source: https://www.gamedeveloper.com/design/deep-dive-roadwarden (from n2, not opened by me).
- **Moon Hunters:** the game deliberately hides which conversation choice gives which stat boost. Source: https://www.gamedeveloper.com/design/the-importance-of-conversation-and-player-stories-in-i-moon-hunters- (from n2, not opened by me).
- **Persistent flags, Nemesis System:** a saved deed flag can pick the NPC's next line. Shadow of Mordor's Nemesis System lets orcs recall past meetings, but its designers called the early version overcomplicated. Sources: Cornell CS3152 slides (snippet only) and GamesRadar (from n3, not verified in full).
- **Unreal Engine 5.8:** USaveGame can hold any variables, and the 5.8 announcement names no narrative or tone features. Sources: https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine (page header says 5.9) and https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274 (from n1).
- **Our GDD:** seven watchers (three NPCs, three gods, one bandit faction) return a short assessment and a 0–100 score. Bands are hostile 0–19, threatening 20–39, neutral 40–59, friendly 60–79, allied 80–100. Daily change is "communicated through demeanor and dialogue," and the HUD shows demeanor, not numbers. Source: 08_Final_GDD_Extracted.txt lines 219–233, 346–348, 372–373, 396–397, 607–612, 621 (from n4; only lines 770–789 opened by me).
- **Gap in our GDD:** NC-F3 "who sees what" is marked Partial: "how each one knows things is not explained." Source: 08_Final_GDD_Extracted.txt lines 779–780 (confirmed by me).
- **Our code:** a morning-after line is set when a watcher's score moves into a new band, and the next talk says it (DDWatchers.cpp lines 530–535, 750; not opened by me). Rumour tier follows the band: hostile and threatening hear nothing, neutral hears vague talk, friendly and allied hear useful talk (DDWatchers.cpp lines 771–781, confirmed by me). Watchers keep a per-character deed-count snapshot (DDWatchers.h lines 107, 143; not opened by me).
- **Our earlier reply:** the design spec lists deeds on the night's-change page as a proposal the user must decide (agent_design/tests/logs/T008-ui-screens__20261225T115229Z.json; work/T008/design/screens.md lines 134–151, 432; not opened by me).

## Where the notes disagreed

- **Shining sources:** n2 cites the Kotaku article. n3 says no source exists on how these games show consequences. I opened Kotaku and it supports n2. n3's "no source" is correct for Mordor and Phantasy Star only.
- **Mordor platform:** n3 "corrects" Mordor to a 1995 Windows game and says it is not Mega Drive. n2 never called Mordor a Mega Drive game; it listed only Shining as Mega Drive. So the correction answers nothing in n2. I did not verify the 1995 Windows claim.
- **Scope:** n1 searched official sources; n4 deliberately did not search the web. These are different scopes, not contradictions.

## Not found

- Any source on Mordor: The Depths of Dejenol or Phantasy Star consequences or NPC tone. Searched once (n2, n3); Phantasy Star was not searched.
- Any Epic documentation on dialogue, narrative, reputation, or day-end logic (n1). The 5.8 release notes page came back empty.
- Mood words and the score-to-word mapping, which neither the GDD nor the code gives (n4).
- Whether the code works. The earlier reply is static only and the editor was not run (n4).
- The DiGRA branching-dialogue paper; its PDF did not extract (n3).

## Unsure (our conclusions, not stated by any source)

- The night's-change page can name a deed only after NC-F3 is settled, because a watcher must have seen the deed first.
- The per-character deed snapshot may already allow naming changes by count, but I did not check the delta logic.
- Roadwarden's "callbacks" and our morning-after line both point to the same pattern: store the deed as a named fact, then pick a line that names it. This is inference, not something any source says.
