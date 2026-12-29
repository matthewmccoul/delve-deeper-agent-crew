version: 1 | task: T008 | author: development-software-engineer (piece look, brief T008-sw-look-2) | status: team decision, PROPOSAL values pending the Systems Designer | inputs read: work/T008/fact_finding/sw-look.1-analyst.md, work/T008/design/look-rules.md, GDD 02 Game Mechanics (Consumables: a magic key opens one lock, once) | evidence: STATIC

Decisions taken by the team (not the lead's words):

1. Magic key on the storeroom door e08 uses up one con_key from the active pack (GDD: "A magic key opens one lock, once, so characters who cannot pick locks ... can still make their way through"). The old route (puzzle "magic_key", no item) is kept only as the open path after the key is removed. Basis: the GDD consumable rule; the e08 magic route was a route with no consumable (DDDemoDirector.cpp HandleMagicInteract).
2. Focus tie rule: a tie is measured against the true smallest angle in the pool (not the best so far). Within 0.5 degrees of that smallest angle the nearer thing wins; a non-holder beats a torch holder. Basis: Analyst Issue 1.
3. Keep-band: a current focus stays while inside dd.Look.Keep (starting value 13 degrees); a new focus still needs dd.Look.Angle (starting value 11 degrees). Basis: Analyst Issue 2 (no hysteresis at the gate). Both values are starting values for the Systems Designer to set; they are console variables, not fixed rules.
4. e08 is linked to its floor door as e13 is linked, and its marker sits on the door (+110 cm). Not changed: e09 stays a search-found door (by design, Analyst).

Open (not decided here): whether DDTargetInSight treats a collision-less wall mount as seen (QA D1, torch holders); pitch-0 test stands (QA F1). FACT-FINDERS line in the report.
