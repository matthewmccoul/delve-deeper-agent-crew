piece: fights

Two loose ends from sw-hold, where fighting meets talking. The rule is `work/T008/design/flee-rules.md`, section 1: the hero can talk and negotiate during a fight, and a talk that calms the group ends it. Today talking is refused while a creature hunts (`DDTalker.cpp`, about 192 and 437), and a creature calmed by talk still counts as hunting, so the hero stays held.

Read the Systems Analyst's answers first: `work/T008/fact_finding/sw-hold.1-*` and `sw-hold.2-*`. Decided (`work/T008/packets/crew-decisions.md`, end): open the gate; a successful peace sends the creature and its group home, a liked gift sends only that creature, both through the existing `SendHome()`; "the first blow" is the hero's own blow on that creature, not `bAlerted` from a neighbour or an ambush; `TakeBlow` clears `bTalkStopped`. Also wire in Hobb's lines from `work/T008/design/hobb_god_lines.json` where `DDWatchers.cpp` uses the seer's. Build, then one run in the editor with one hero and one crawler: the hero is held, talks, calms it, and can walk; swings and sees "hit" and "miss"; flees with X and takes one free attack.

When in doubt, lean on the fact-finders. Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
