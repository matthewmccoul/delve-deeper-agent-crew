# Systems Analyst thoughts: how should the game decide what the hero is looking at? (second look)

Version 2 · task T008 (inquiry T008-inquiry-systems-looking-2) · author: Development Systems Analyst · inputs read: the brief; `work/T008/fact_finding/looking-analyst-1.md`, `looking-1-research.md`, `looking-2-research.md`, `looking-ctp-report.md`. I also read the live game code at `C:\src\a8_freeform_unreal\DelveDeeperTest`: `DDDemoCharacter.cpp` 614–690, `DDCombat.cpp` 36 and 400–469, `DDSpell.cpp` 230–278, a search of `DDDemoInteractable.cpp` for collision, and a search of `Config/` for custom trace channels. · evidence: STATIC (I read the code and the reports). Nothing was built or run, and I changed nothing.

## Summary
All three reports agree on the cause of "open door, E" in every direction. The picker ignores looking up and down. It ranks anything inside a 35° cone first. When the cone is empty, it gives the focus to whatever is nearest. They also agree that aiming from the camera through the dot is the right starting point. The CTP found the real hole in my Proposal A. "The first thing the line hits" can be the wrong thing in at least six ways, and today's code guards each of those with a small exemption that my plan deleted and never replaced. I checked one claim nobody had read, and it changes the picture. **The sword does not aim with a thin line.** It sweeps a 40 cm ball from the camera along the view and takes the first *living creature* it meets (`DDCombat.cpp` 36, 426–444). That is "aim through the dot, be forgiving, and skip what doesn't count." So my recommendation is now a hybrid, not "one line": aim from the camera, include looking up and down, gather nearby things, rank them by how close they are to the dot, keep the sight check, drop the nearest-wins fallback, and show no prompt when nothing is near the dot.

## What I noticed
- **Everyone agrees on the cause, and the code shows it (STATIC, observed).** Line 628 keeps only the compass direction of the view. Line 672 picks the nearest thing whenever the cone is empty. The CTP checked the same lines and found the same.
- **I made a factual mistake about the sword (STATIC, observed).** I wrote "our sword already aims this way", meaning one line. It doesn't. `DoBlow` runs `SweepMultiByChannel` on the Pawn channel with `kSweepRadiusCm = 40.f`, from the camera along its forward direction, out to the weapon's reach, and picks the first hit that is a living creature. Spells do something similar. They check each creature's distance from the bolt's path, then find the nearest wall with a multi-trace that skips creatures (`DDSpell.cpp` 230–265). So the sword and the spells already use "gather along the view, filter by kind, let walls block." That is close to the pattern the research found (Nightshift; the Epic forum fix in `looking-2-research.md`). It is not Epic's bare line trace.
- **No "Interact" channel exists yet (STATIC, observed).** A search of `Config/` found no `GameTraceChannel` entries. My "the sight check becomes free" depended on walls blocking a new channel. That isn't true until someone sets it up, and the CTP was right that this claim needed defending.
- **The CTP's sharpest catch (inferred, and I agree).** Under a strict first-hit rule, anything without a prompt that sits in front of a usable thing blocks it. Examples are a body or a disarmed trap in front of a door, a sight slab in front of a carving, or a door's surface in front of its marker. Today the prompt filter, the `DDSightPiece` exception, `DDSightTargetOf` and the torch-holder rule each handle one of these cases. My plan removed them and put nothing in their place.
- **Something that works.** The sight check (`DDTargetInSight`, eye to the target's aim point on Visibility) and the reach, height and prompt filters on line 642 work and can stay as they are. In a ranked hybrid they still apply to each candidate, which is why the hybrid keeps them without any new channel.

## Patterns
This is the second time today I proposed a design from part of the code and stated it with more confidence than my reading supported. In the morning I said keep the cone. Tonight I said "one line, like the sword." Both times the missing piece was a file I hadn't opened. The CTP's "shared gap: nobody read the files that decide it" applies to me first (inferred, from my own record). The lesson for the process is that a recommendation on targeting should come with the trace code for every system that already aims, not only the one being changed.

The research and the CTP also show a second pattern. The difference between today's code and the right design is smaller than I said. Gathering candidates, filtering them and checking sight are already there. What is wrong is the ranking: a flat compass angle, then nearest-wins. That is a contained change, not a rebuild.

## Questions I asked
- *What would be a counter-argument?* The CTP's "What 1": the fallback is at fault, not the cone. I now accept most of it. A cone that includes looking up and down, has no fallback and ranks by angle to the dot is very close to what I recommend below.
- *Is there already documentation on this?* Yes, but none from shipped games. Both research reports found no tolerance a shipped game publishes. The pattern is gather, rank by closeness to the dot, check sight, and stop flicker. Numbers have to come from play.
- *Who decides?* The CTP pointed out that I contradicted myself. I said "no authority change" but sent the A/B choice to the lead. Removing the torch-holder rule and the exemptions changes behaviour the lead has seen. Because the lead said "never leave out a game rule," the lead should approve any deletion. That is a code rule, not a GDD rule, but I would rather ask.
- *Where are the bottlenecks?* A decision, not code. The CTP said so, and the code backs it.

## What I looked into
- **Research 1 (WEB, opened sources, medium confidence).** There is no single standard. The common shape is a trace from the camera, filters (reach, an interactable type, line of sight), and a ranking rule. Sources disagree on the ranking: screen-centre distance, angle × distance, or dot product. Epic's own page says both "first Object" and "all Objects."
- **Research 2 (WEB, medium confidence).** No shipped tolerance anywhere. The only figures come from VR or plugins: Meta's gaze cone of 2° half-angle with a 0.2 s hold before switching, and a plugin default radius of 0. "Size the sweep by playtesting. Do not copy these values." It also notes that a sweep returns the first blocker, not the candidate nearest the dot, so you have to rank.
- **CTP (18 answers, synthesis checked against code).** It accepts the diagnosis and the camera-based direction. It found the missing blocker rule, the missing height gate, and no protection against flicker. It warns that a pure line shrinks the aim window from about 70° to about 4–6°, which overcorrects the lead's complaint. It advises gates: build the new picker next to the old one behind a switch, and delete the old one last.
- **My own code check (STATIC, high confidence on what the code says).** The sword uses a 40 cm sphere on Pawn with a type filter. Spells use path distance plus a wall multi-trace. There are no custom trace channels. The 43 cm radius bug from Research 2 is just above the sword's 40 cm. That is irrelevant to a small interaction sweep, but worth knowing if anyone raises the sword's radius.

## What changed from my earlier view
- I **keep** the diagnosis, the camera through the dot as the reference, pitch included, no fallback, and no prompt when nothing is near the dot.
- I **drop** "the first thing a line hits is the focus" as the rule, and "delete the exemptions." I also drop the claim that the sword works that way. It was wrong.
- I **drop** the new Interact channel and per-kind boxes as step one. They are not needed for the ranked hybrid. They become a later option only if ranking by the actor's centre proves poor for flat or long things such as floor plates or wide doors.
- I **add** two things: a rule for ranking candidates by angle to the dot, and a short hold before the focus switches.

## Questions for the developer
1. When the dot is on nothing usable, should there be no prompt at all? (Still my advice: yes.)
2. How forgiving should aiming feel? The current 35° is clearly too loose. A pure line is about 5°. Somewhere between, tuned by play, is my guess, but the feel is your call.
3. Will you approve retiring the torch-holder rule and the nearest-wins fallback once the new picker is shown to reach every kind of object?
4. Does E act at once, or is there a confirm step? Nobody has checked, and it decides how costly a wrong pick is. I couldn't find `HandleInteract` by name in a quick search.

## Proposals
- **PROPOSAL A2 (recommended, replaces my Proposal A): rank by the dot, not by distance.** Keep the current loop, the reach, height and prompt filters, and `DDTargetInSight`. Change only how candidates are scored:
  1. Use the camera's full forward direction, including looking up and down, from the camera position. Measure the 3D angle from the view to each candidate's aim point. That aim point is already 25 cm above the root, at `DDDemoInteractable.cpp` 53.
  2. Keep only candidates within a small tunable angle, starting around 10–12°. That number is my guess, to be set by play.
  3. Pick the smallest angle. Break ties by distance.
  4. If none qualifies, there is no focus. Delete the nearest-wins branch (line 672).
  5. Add a short hold of about 0.15–0.2 s before the focus moves to a new candidate. The number is a guess, loosely after Meta's 0.2 s.
  6. Keep the torch-holder rule for now. Retire it only after a test shows a torch holder no longer steals focus.

  This is a change of about 20 lines in one function. It fixes "every direction" and also addresses the CTP's blocker cases, because a candidate behind a body still wins if it is nearest the dot and visible. It does not change any GDD constraint. Retiring existing exemptions is flagged for the lead (question 3).
- **Alternative A (my earlier plan): line plus Interact channel plus boxes.** It is still a valid later step for odd shapes. As a first step it needs a new channel, a blocker rule and a box for each kind, and nobody has read the subclasses to price that.
- **Alternative B: cone with pitch and no fallback.** This is close to A2. A2 is B with a narrower, tunable window and the hold added.

**What nobody knows:** the right angle and hold values (no shipped source), how flat floor plates and wide doors rank by their centre point, whether `Tests/dd_outline.py` assumes the old rule (nobody has read it), and whether E has a confirm step.

STATUS: done
OUTPUTS: none
ISSUES: (1) This answer replaces Proposal A in `looking-analyst-1.md` with Proposal A2. My earlier claim that "the sword already aims this way" (one line) was wrong: the sword uses a 40 cm sphere sweep with a creature filter (`DDCombat.cpp` 36, 426–444). Owner: Producer, to tell the lead. (2) Questions 2–4 above are for the lead. Owner: Producer. (3) If A2 is chosen, the Software Engineer's brief should include `Tests/dd_outline.py`, so the test's positions can be checked against the new rule. Owner: Producer. FACT-FINDERS: reader squad - read `Tests/dd_outline.py`, the `ADDDemoInteractable` subclasses (torch holder, traps, bodies, chest, door marker) and the E-key handler in `DDDemoCharacter.cpp`, and report where each subclass's aim point sits, whether E acts at once, and which test positions assume the cone or the nearest-wins fallback. This decides whether ranking by angle to the dot (Proposal A2) reaches every kind of object without per-kind collision boxes.
