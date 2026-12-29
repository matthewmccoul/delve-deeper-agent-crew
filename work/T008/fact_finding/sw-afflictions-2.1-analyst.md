**Version 1 · task T008 · Development Systems Analyst · inquiry sw-afflictions-2-1**
Inputs read: the brief `work/T008/briefs/T008-sw-afflictions-2.md`; the asking run's reply `agent_design/tests/logs/T008-sw-afflictions-2__20261227T171204Z.json` (searched, not read in full); the editor logs `work/unreal_logs/shots/test_t008_sw_afflictions_test_20261227T181538Z/editor.log`, `…qa_secret_magic_test_20261227T165256Z/editor.log` and `…minimap_test_20261227T034026Z/editor.log`; `work/T008/analysis/digest.md`; a search of the game code for the save calls.
Evidence label: STATIC (reading logs and code). No WEB evidence: I made no search. Nothing was run.

## Summary
This isn't a save or rest hitch, and it can wait until after the demo. All five warnings land on the first frame after the town map loads. The town takes about 1.0 s to load and freezes the game while it does. The night-close save comes about 0.8 s and roughly 45 frames later. The warning also shows up when nobody rests: in the secret-magic and minimap tests it fires once at each town load, and there is no night close. The engine is reporting that it got one very long frame and broke the hero's movement into 8 steps of 0.05 s, with about 0.065 s left over. The hero has just been placed at the town spawn at that moment and isn't going anywhere. The warning has been in the logs since T006. The better question: is a 1-second freeze on every trip to town fine for a rough demo? I think the answer is yes.

## What I noticed
- **Observed: it comes right after the town load.** In the afflictions log the sequence is the same every time. `Took ~1.0 seconds to LoadMap(UEDPIE_0_TownLevel)` (for example line 7678), then the warning about 64 ms later on the next frame (line 7680), then `placed player at spawn 'from_dungeon'`. After that come more frames, and only then `save night closed` (lines 7760 and 13738). The night close is on a different frame from the warning: frame 893 against 849, and 206 against 158.
- **Observed: it fires without any rest.** `qa_secret_magic` line 6720 and `minimap` line 7620 show the same warning after a town load, and neither test has a night close. Its numbers barely change: the leftover is 0.064618 s almost every time. That points to one long frame of about the same length, about 0.46 s (8 × 0.05 + 0.065), after each town load.
- **Observed: it only fires after the town loads.** It never fires after the dungeon loads, even though that load is longer (3.3–3.9 s). I haven't worked out why. My guess is that the hero spawns in a different state in each level. That gap is unexplained and doesn't change the answer.
- **Observed, and a separate small thing:** at the night close, the game writes about nine `autosave day=N` saves on one frame. They take about 70 ms (12.310 → 12.381 in the afflictions log). That is a real but small stall at the rest. It isn't what the warning is about, and I'd leave it for the demo.
- **Inferred, from memory of Unreal's character movement code, medium confidence:** when the 8-step limit is hit, the engine moves the hero through the leftover time in one larger last step. Nothing is lost and no game rule is touched. I didn't check this against the 5.8 source or the web.

## Patterns
The question tied the warning to the save because in this test every trip to town ended at the inn, so the two always happened close together. They happened together in that test without one causing the other. Earlier tests that load town without resting break the link.

## Questions I asked
- *Is this a real problem, or two things that happen near each other?* Two things near each other: the logs without a rest settle it.
- *What would happen if we left it?* After each town load the hero stands still at the spawn for one frame, and there is one log line. The player doesn't see either.
- *Is it new?* No. It is in the editor logs from T006 onward (search results across `work/unreal_logs/shots/`).

## Questions for the developer
- Is a freeze of about 1 s when entering town fine for the demo? It is a plain load freeze without a loading screen. Leaving it in fits "sloppy if you have to".

## Proposals
PROPOSAL (doesn't change constraints or authority): put this warning on the "known, harmless" list for the editor-log readouts, so later runs stop asking about it. If anyone ever wants it gone, there are two options, both for later: load the town in the background (level streaming), or after the town loads, skip the hero's movement for one frame or reset the frame time. Neither is needed for the demo.

STATUS: done
OUTPUTS: none
ISSUES: Producer – tell the next software brief for this piece: "GetSimulationTimeStep after a town load is a load-frame warning, not a save or rest hitch; leave it." Software Engineer (optional, after the demo): the night close writes about nine saves on one frame, about 70 ms; it could write one. Not checked: the 5.8 engine source for how the leftover time is used (from memory, medium confidence).
