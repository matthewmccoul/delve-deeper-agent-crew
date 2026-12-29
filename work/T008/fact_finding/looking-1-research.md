# How first-person games pick the usable object under the view

**Missing notes:** none. n1.md to n9.md all opened.

## Answer

There is no single standard. The sources agree on a shape, but not on the details:

1. A trace from the camera along the view direction. Epic's examples use one thin line. Some developers use a small sphere or a view-based fallback so small targets are easier to hit.
2. Filters on the candidates: a distance cap, an "interactable" type or interface, and a line-of-sight check so walls block the prompt.
3. If more than one candidate remains, a ranking rule. Sources use nearest to screen centre, smallest angle times distance, largest dot product with the view, or a distance-and-angle score.

I found no shipped game whose exact rule is documented by its developer. Most evidence is from developer devlogs, forum posts, and engine docs.

## Findings (sources I opened unless marked)

- **Epic line trace (official UE docs):** the node "returns the first Actor it hits that responds on the Visibility channel". The example starts at the first-person camera and ends at forward vector × 1500. https://dev.epicgames.com/documentation/en-us/unreal-engine/using-a-single-line-trace-raycast-by-channel-in-unreal-engine
- **Epic Lyra sample (official UE docs):** a looped single line trace fired from the pawn, aligned with the crosshair, stops on the first actor implementing `IInteractableTarget`. Each target's `GatherInteractionOptions` is merged into one list. The page describes no ranking among several targets. https://dev.epicgames.com/documentation/en-us/unreal-engine/lyra-sample-game-interaction-system-in-unreal-engine
- **Ječná Nightshift devlog (indie horror, about 2023, undated on page):** a sphere cast along the view, then a line cast from the camera to each candidate's centre to drop objects behind walls, then the candidate nearest screen centre by Manhattan distance in screen space. The author says this is "like the big boy AAA games often do", with no source. https://gasimo.itch.io/nightshift/devlog/628697/tech-behind-jen-part-1-interaction-system
- **Weighted angle (Game Developer article, developer's blog):** score each candidate as angle to the ray times distance, and take the lowest. Options: squared distance, a minimum angle threshold, and bonuses for size or current highlight. The author says the method ignores occlusion, so raycast first. https://www.gamedeveloper.com/design/selecting-by-weighted-angle
- **Tethered (Game Developer article, 3 Jan 2017):** cast a ray from the view first. If it misses, score each target by distance and angle, snap to the best, and add slight stickiness so the target does not flicker. The reticle expands when the target is usable. https://www.gamedeveloper.com/design/game-design-deep-dive-using-vision-as-cursor-in-i-tethered-i-
- **I Expect You To Die (Game Developer article, 14 Dec 2016):** a trigger volume lists nearby grabbables. A ray from the head to the hand picks the one closest to the head. A head-to-reticle ray checks what lies on the path, because players were aiming at objects behind nearer ones. Hidden objects sit on a separate physics layer. https://www.gamedeveloper.com/programming/engineering-a-super-spy-in-i-expect-you-to-die-
- **Fallout 3 (search summary; UESP page returned 403 and was not opened):** `GetCrosshairRef` returns the object under the crosshair, which is what Activate would use. It includes non-activatable objects within activation distance and ignores objects with no collision. The function comes from the Fallout Script Extender. https://geck.uesp.net/wiki/GetCrosshairRef (via search result)
- **Arx Fatalis (feature request, not official):** single click selects and drags; double click activates world objects and speaks to NPCs; Use key equips or uses; Action plus Stealth puts an item in inventory. The request describes these as existing controls. https://bugs.arx-libertatis.org/arx/issues/1427
- **Fragments of Him devlog (2014, from n9, not opened):** outline colour shows aim and range state. Red means aimed but too far; yellow means in range and aimed at. https://www.moddb.com/news/fragments-of-him-gameplay-interactions

## Disagreements

1. **Trace shape.** Epic and Lyra use one line. Nightshift, Tethered and the forum posts use a sphere or view-based fallback for forgiveness. Notes n5 and n6 draw opposite advice from the same sources.
2. **Epic's own wording conflicts.** The same line-trace page says the node returns "the first Object that the trace hits" and also that the example "returns all Objects that are set to respond". n5 reported only "first actor". The page does not settle which applies.
3. **Ranking rule.** Nightshift uses screen-centre distance. Weighted angle uses angle times distance. A UE forum answer uses the largest dot product above zero (n4). Tethered uses an unspecified distance-and-angle score. The Bugnet vendor blog (n7) says aim, then distance. These are different rules, and no source compares them.
4. **Nightshift's bounding-box corners.** n3 says a newer version also casts to bounding-box corners. The devlog text I fetched mentions only the centre. Unverified.
5. **Lyra selection.** n5 says the player "triggers the chosen option". The Lyra page describes merging options and triggering on focus, but gives no choice rule.

## Not found

- Developer docs, talks or postmortems on targeting in Dishonored, Prey, Deus Ex, BioShock, Half-Life: Alyx, Skyrim or Amnesia.
- Fallout's activation distance. n2 cites a default of 150 from snippets; my search did not give a value.
- Kingdom Come's activation radius.
- Ultima Underworld, Legend of Grimrock II and Might and Magic X control details, beyond the snippets in n1 and n5.
- Any source on what wins when several objects are in range, for shipped games other than Tethered and I Expect You To Die.

## Unsure

- Nightshift's claim about AAA practice is the author's belief, not checked.
- For a dot-crosshair dungeon crawler, a single line trace first, then a nearest-to-centre fallback with a distance cap and line-of-sight check, fits the sources best. This is my inference; no source tests it.
