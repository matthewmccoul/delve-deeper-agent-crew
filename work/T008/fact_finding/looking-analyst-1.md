# Systems Analyst thoughts: is our targeting a good base to build on?

Version 1 · task T008 (inquiry T008-inquiry-systems-looking-1) · author: Development Systems Analyst · inputs read: the inquiry brief; `DDDemoCharacter.cpp` lines 614–690 in the game folder; my own earlier answer on targeting (the result line of `work/T008/live/T008-inquiry-systems-targeting__…jsonl`) · evidence: STATIC (I read the code), WEB (one search). Nothing was built or run, and I changed nothing.

## Summary
No. The lead's "open door, E" in every direction is what this design does by its nature. It isn't a one-off bug. When nothing is inside the 35° cone, the picker gives up on the facing and takes the nearest thing in reach. It also ignores looking up or down. So in a corridor near a door, the door wins wherever you look. The usual approach in first-person games is simple: draw one line from the camera through the dot and use the first thing it hits, if it can be used and is in reach. That is the right base. Our sword already aims this way. And to the lead's question, "who has asked?": I was asked this morning, and I said keep the cone and trim it. **I now think that was the wrong call, and I'm taking it back.**

## What I noticed
- **Why "every direction" (STATIC, the cause is inferred from the code).** Line 628 keeps only the compass direction of the view. Lines 662–672 rank anything in the cone first. Outside the cone, the nearest wins, whatever your facing (`bBetter = … (D < BestDist)`). A door is measured from its centre and has a 280 cm reach. In a narrow corridor it is often the only thing in reach, so it stays the focus while you turn all the way round. Nothing on the screen tells the player why. The dot suggests one rule and the code follows another.
- **Where I went wrong this morning.** I advised keeping the cone and adding only "pitch in, fallback out", because about seven kinds of object have no collision a line could hit (torch holders, traps, bodies, hidden stand-ins, the chest's visible parts, door markers). I treated that collision work as polish. It isn't. It is the foundation. Each patch made on top of the cone (the torch-holder rule, the sight check, turning the test hero to face its target) has been a fix for a picker that has no idea where the player is aiming. Foundations come before what is built on them.
- **The collision work is smaller than I said (STATIC, inferred).** Every interactable comes from one base class, `ADDDemoInteractable`. Give that class one small box that does not block movement and responds only to a new "Interact" trace channel. Size the box per kind (a flat one for a trap plate, a small one for a torch holder). Then everything becomes hittable without touching how anything else collides. Door markers carry their own box and keep their `LinkedDoor`. That is one base-class change plus sizes in each subclass, not a rewrite in many files.
- **What still holds from today's code.** Reach, the "has a prompt" filter, and "dead hero has no focus" all carry over unchanged. The sight check becomes free, because a line from the camera that hits a wall first simply hits the wall.

## Patterns
The crew has been fixing the edges of a system no one stepped back to question. Three runs (sw-outline 1–3) worked around the picker's surprises, and their fix was to aim the test hero precisely. The tests then passed while the rule stayed (STATIC, from my earlier reading of those reports). This is the "decide, patch, re-decide" loop, not building a tangible element. The question the lead asked, "is this the right shape?", is one no brief asked until today (inferred: no brief I read framed it that way).

## Questions I asked
- *Is there a conventional way?* Yes: a line through the screen centre on an interaction channel. It is Epic's own documented pattern and the one most first-person games use.
- *What purpose does the fallback serve?* It was meant to make E forgiving. In practice it makes E pick things the player isn't looking at, which is the opposite of forgiving.
- *Who is affected?* The player, through wrong prompts, and the testers, who learned to aim around it.

## What I looked into
WEB, 2026-12-27, medium confidence. Epic's how-to starts the trace at the first-person camera and runs it along the camera's forward vector, taking the first hit. Forum posts note that a camera-centre trace lines up with a centred crosshair, and that relying on the Visibility channel misses objects set to ignore it. That last point backs a dedicated interaction channel; the channel advice is my inference, not stated as such. Sources: [Epic: Single line trace by channel](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-a-single-line-trace-raycast-by-channel-in-unreal-engine), [UE4.26 doc](https://docs.unrealengine.com/4.26/en-US/InteractiveExperiences/Tracing/HowTo/SingleLineTraceByChannel), [Line tracing in first-person mode](https://forums.unrealengine.com/t/line-tracing-in-first-person-mode/331116), [Line trace from camera inaccurate](https://forums.unrealengine.com/t/line-trace-from-camera-inaccurate/310386), [First person interaction with performance in mind](https://forums.unrealengine.com/t/first-person-interaction-system-with-performance-in-mind/1954807/3). I did not find an authoritative source on how much "sticky" tolerance a small target should get.

## Questions for the developer
1. When the dot is on nothing usable, should there be no prompt at all? My advice is yes.
2. Should small things (a floor plate, a torch holder) get a slightly fat line, a thin sphere sweep, so the player doesn't have to aim to the pixel?

## Proposals
- **PROPOSAL A (recommended): replace the cone with the dot.** This is the lead's option (a), with option (b) as a forgiving second try:
  1. Add an "Interact" trace channel and give `ADDDemoInteractable` a box on it that blocks nothing else, sized per kind.
  2. Each frame, draw one line from the camera through the dot out to the longest reach. If the first thing hit is an interactable (or belongs to one), it has a prompt, and it is within its own reach, that is the focus.
  3. If the line hits nothing usable, try one thin sphere sweep, about 10–15 cm wide, along the same line.
  4. Otherwise there is no focus.
  5. Delete the cone, the fallback and the torch-holder rule.

  This makes E agree with the sword and with what the dot promises. It doesn't change any constraint or anyone's authority; it is a code choice inside an approved task.
- **Alternative B (smaller, what I said this morning):** keep the cone, add pitch, remove the fallback. It fixes "every direction", but it keeps two meanings for the dot and the patching will go on. I no longer recommend it.
- **Alternative C:** the reference's nearest-with-a-prompt. This is the cause of the problem, not the cure.

QUESTION: In first-person games where the player interacts with objects by looking at them through a centre crosshair, what is the established way to make small or flat objects (floor switches, wall fixtures, items on the ground) easy to select without picking things the player isn't looking at, and how wide a tolerance, sticky window or sweep radius do shipped games use?

STATUS: done
OUTPUTS: none
ISSUES: This answer replaces my advice in T008-inquiry-systems-targeting (PROPOSAL A there); the Producer should tell the lead. The choice between A and B is the lead's (owner: Producer, to relay). If A is chosen, it goes to the Software Engineer in a brief, and `Tests/dd_outline.py` will need its stands checked again afterwards (owner: Producer). FACT-FINDERS: research team - in first-person games that pick objects by a centre crosshair, how do they make small or flat objects easy to select without picking ones the player isn't looking at, and what tolerance do shipped games use? This sets the sweep radius if the crew moves targeting to a line from the camera through the dot.
