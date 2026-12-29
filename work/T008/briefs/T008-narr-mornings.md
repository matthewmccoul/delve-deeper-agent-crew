piece: watchers

Every night seven watchers judge the hero, and in the morning the player must feel it in how people speak. Hobb has his lines for the morning after. The other six do not: the shopkeeper, the Mysterious Figure, the three gods and the bandit crew.

Read `work/T008/design/watcher_lines.json` (yours) and sections 3, 5 and 6 of `work/T008/design/watchers.md`. Add to your JSON, for each of the six, `morning_after.up` and `morning_after.down`: three lines each. The GDD rejects any open display of what someone thinks of the hero, so no line gives a score or says "he likes you more". A line shows it, and names in passing the kind of thing the hero did, with a `{deed}` blank the game fills from a short list of phrases you also write (one phrase for each deed id in `work/T008/design/watchers.json`, such as "the coin you gave").

The mood words are five, one for each stage from hostile to allied: wary, cool, neutral, warm, glad. Use those.

Write only that JSON file. Say which lines you doubt.

**You asked, and here is the receipt.** The research team's answer is in `work/T008/fact_finding/ui-screens.1-research.md` ("Findings"). In short: the games that do this well save the deed as a named fact and then pick a line that names it, and small callbacks are cheap and work. A watcher names only a deed they could have seen, which is the list each one has in `watchers.json`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
