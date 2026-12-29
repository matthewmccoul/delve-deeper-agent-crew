# Report: selecting small or flat objects by centre-crosshair look

## Answer

No shipped first-person game publishes a tolerance, cone angle, sticky window or sweep radius for this. Nine notes found none, and I confirmed none in the sources I opened. The established pattern, which comes from developer blogs, engine forums and plugin docs rather than shipped titles, is:

1. Gather candidates with a small sphere cast or overlap volume along the view ray.
2. Rank them by screen-centre distance or by angle to the view direction, and take the nearest.
3. Reject any candidate that a line trace from the camera to its centre or bounds shows is blocked.
4. Commit on release, and highlight the candidate before commit.

The only numbers in the sources are from prototypes, plugins or VR. None is evidence of what a shipped game uses. Size the sweep by playtesting. Do not copy these values.

## Findings

- **Ječná Nightshift (Gasimo devlog, indie, in development, c. 2023):** the raycast "relies on players looking pixel perfect" at small items such as keys, and this is worse on gamepad. The fix is `SphereCastAll` from the camera along forward, then a LineCast from the camera to each object's centre (later also corners), then the object closest to screen centre by Manhattan distance. No radius is given. Checked: https://gasimo.itch.io/nightshift/devlog/628697/tech-behind-jen-part-1-interaction-system
- **Midofey Tools Interactor (third-party Unreal plugin):** check distance 1000 uu, check rate 0.1 s, interaction sphere radius 0. A radius above 0 switches from a line trace to a sphere trace of that size in Unreal units. Checked: https://midofey-tools.gitbook.io/midofey-tools/interaction-system/interactor-component
- **Lyra (Epic, UE 5.9, official):** one line trace from the crosshair, no tolerance or radius. Only the passive scan radius must exceed the interaction range. From notes 2 and 4; https://dev.epicgames.com/documentation/en-us/unreal-engine/lyra-sample-game-interaction-system-in-unreal-engine
- **Meta gaze specs (VR, official, not a shipped FPS):** targeting cone half-angle 2.0° (about 4° full), stated as "a tolerance, not a size." A 0.2 s rolling consensus window must be won before a new target replaces the current one. Checked: https://developers.meta.com/vr/design/gaze_specs/
- **Prototype PR (davetashner/thevesperbell, snippet):** 2.5 m range, 45° cone, scored by distance plus view angle. Not read. https://github.com/davetashner/thevesperbell/pull/100
- **Hobby PR (NaveenTharuka/echo-game, snippet):** camera sphere cast, 2.5 m reach, 0.1 m radius, blocked by walls. Not read. https://github.com/NaveenTharuka/echo-game/pull/4
- **Failure pattern (Epic forum, March 2024):** a sphere trace went through a wall and locked onto a pawn behind it. Fixes: gather with the sphere, then line-trace each candidate and reject blocked ones; a multi-sphere returns every hit, so it needs that check. https://forums.unrealengine.com/t/sphere-trace-for-objects-going-through-walls/1758145
- **Sphere radius bug (Epic forum, 2017):** a trace radius of 43 or more on the default mannequin (capsule radius 42) makes the impact point snap to the sphere origin. Logged as UE-53119. Status unknown: the thread does not say whether it was fixed or closed. Checked: https://forums.unrealengine.com/t/411481
- **Weighted angle (Game Developer blog, 2017, VR laser pointer, not FPS):** colliders enlarged on small objects block far ones. Selecting by angle alone over-favours distant objects, so weight by angle and distance and add a minimum-angle threshold. Not opened; from notes 4 and 7.
- **Meta raycasting best practice (official, Horizon OS):** do not make targets too small or closely packed; use "first/best hover" for nearby candidates; do not select occluded objects. No numbers. From note 3.
- **Accessibility guidelines (GAG, Xbox XAG 107):** no crosshair or gaze values. Touch sizes only, plus advice to activate on release and allow cancel. From note 9.

## Disagreements

- **UE-53119 status:** note 8 says "reportedly marked Won't Fix." I opened the thread and it says only that the bug was logged on 6 Dec 2017, with status unknown. I side with the thread.
- **Meta hysteresis wording:** note 3 quotes "the cost of changing target is higher than the cost of keeping it." The fetched page gives "the gaze form of the hysteresis used by touch and grab." The substance matches, but I could not confirm the quoted sentence.
- **Midofey default:** only one source gives a default sphere radius, and it is 0 (line trace). Notes 2 and 1 do not contradict this.

## Not found

- Any shipped-game tolerance, cone, sticky window, hold timer or sweep radius. Searched: shipped-game postmortems and GDC-style talks (Dishonored, Amnesia, Resident Evil, Dark Souls, Half-Life: Alyx), dev blogs, and Epic, Unity and Meta docs.
- A GDC talk on look-at interaction. The GDC 2013 aim-assist talk (Resistance 3) is behind a login. The GDC 2024 "A Second Shot" notes concern projectiles, not interaction.
- A built-in Unreal focus-hysteresis feature.
- The Medium tutorial's 100–150 unit radius (note 1). The page returned HTTP 403, so this remains unverified.

## Unsure

- A sweep returns the first blocking hit, not the nearest candidate to the crosshair. Rank candidates by angle or screen distance instead.
- A small sphere of a few cm to tens of cm for switches is my inference. No source gives it.
- The 0.1–0.3 s focus hold I might suggest is a guess, not a sourced figure.
- The Meta VR values assume eye-tracking noise. A mouse-look crosshair needs its own tuning.
