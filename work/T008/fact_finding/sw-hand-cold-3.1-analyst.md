**Version:** 1 · **Task:** T008 (inquiry T008-inquiry-systems-sw-hand-cold-3-1) · **Author role:** Development Systems Analyst (helper) · **Evidence label:** STATIC for code, log and name-table reads; SIMULATED for the picture reasoning; nothing EXECUTED by me.

**Inputs read:** the brief; `work/T008/briefs/T008-sw-hand-cold-3.md`; `agent_design/tests/logs/T008-sw-hand-cold-3__20261225T185458Z.json`; `DDViewArms.cpp`, `DDAssets.cpp`, `DDBodies.cpp` (Source/DelveDeeperTest); `Saved/Logs/DelveDeeperTest-backup-2026.12.25-20.10.22.log` (LogTemp DDEVENT lines ~2157–2216); the three 3:38 PM pictures in `Saved/Screenshots/T008/`; binary name-table greps of `Content/T007/hand_wpn_knife/.../skin.uasset` and `Content/T007/body_m/body/body/Materials/skin.uasset`.

## Summary

Nothing I can read tells me which material parameter the visible hand skin multiplies. The code writes only `BaseColorFactor`, and the hand's skin material has a `BaseColorTexture` name in its table, so the visible colour may be the texture times the factor, not the factor alone. That would explain why a dark written albedo still renders as light beige-grey. The picture I viewed for the dark hero contradicts the Producer's reading (dark brown), so please confirm which file was read. The next question to answer is what the hand skin graph actually wires into Base Colour, and that needs the editor, not code.

## What I noticed

- **The write path is the same for body and hand (STATIC).** `DDBodies.cpp` 89–91 builds `SkinTint = TintRatio(tone, SkinBase)` and applies it through `DDAssets::Tint`. `DDViewArms.cpp` `TintPart` (306–332) does the same for the hand's `skin` slot, but writes `SkinTint * SkinDim`, where `SkinDim` is 1.0 in town and 0.45 in the mine. `DDAssets.cpp` writes `BaseColorFactor = Base * Colour` (about lines 126–157). The only difference left between a townsperson's skin and the hand's skin is the material asset itself, plus the dim in the mine.
- **Logged values (EXECUTED, log lines ~2157–2216):** `hand_tint DDRightHand mesh=hand_wpn_knife ... skin_write=(1.105 1.214 1.300) skin_dim=1.000 town=1`. `tint_read skin slot 0 base 0.740 0.520 0.380`. The left hand's `hand_shd_plank` reads the same skin base.
- **Arithmetic (SIMULATED, not logged):** for the light tone the written factor is about 0.818 / 0.631 / 0.494. For the dark tone (ratio 0.397 / 0.324 / 0.243) it is about 0.294 / 0.168 / 0.092, which is dark brown if the factor reaches the output unchanged. The engineer's log says the dark hero's write is correct, but the picture shows light beige-grey. So the factor is not the whole story.
- **Name-table evidence (STATIC, binary grep, not conclusive):** the hand `skin.uasset` contains the names `BaseColorFactor`, `BaseColorTexture`, `RoughnessTexture`, `SpecularTexture`, `SpecularColorTexture`, `RoughnessFactor`. The body `skin.uasset` name table lists `Texture2D`, `TextureParameter`, `RoughnessTexture`, `SpecularTexture` and `SpecularColorTexture`, but my grep for `BaseColorFactor` returned nothing, and the grep output was truncated at a binary match, so I cannot conclude the body lacks it. A name in the table does not prove it is wired into the graph.
- **Pictures (by eye, SIMULATED; I measured no pixels):**
  - `beside_shopkeeper_light_hero.png` (Ada, tone 0): both hands read chalk white with a grey/blue cast, paler than the shopkeeper's hand. This matches the Producer's description.
  - `beside_shopkeeper_dark_hero.png` (Dara, tone 4): the hand reads light beige-grey with white highlights. This does **not** match the Producer's "dark brown".
  - `mine_light_hero.png` (Ada, torch-lit mine): warm orange-cream. The mine dim is visible in the colour, but I cannot separate the dim from the torch light.
- **The town dim is gone for the hand's skin (EXECUTED).** `skin_dim=1.000 town=1`. The light hero got paler, which shows the factor affects the light hero at least somewhat. That weakens a theory that the factor is ignored completely.

## Patterns

- The log says the code is right, and the picture says it is not. When an engineer's values are correct and the picture disagrees, the usual cause is a material input the code never sets: a texture, a roughness or specular term, or a graph that ignores the factor. The hand skin's name table points to a base-colour texture, so that is my first candidate (Inferred, SIMULATED).
- The hand's dark-tone write still looks light, and the light-tone write looks chalk. A texture that is near-white and multiplied into the base colour would give both results, and would make the tone change weaker than it should be. (Inference, not measured.)
- The town light is blue-grey in the hero pictures. Whether that is the lighting or the hand's own colour is not separated by any record I read.

## Questions I asked

- *Is this one thing happening or several things that look alike?* Possibly both: the hand may be wrong because of the texture (one cause), and the blue cast may be the town's light (a second cause). I cannot separate them from the pictures.
- *What is the hand doing that the body is not?* The hand is a different mesh with its own material asset and a dim. The code path is shared, so the difference is in the asset, or in the dim.
- *Is the evidence the same as the claim?* The engineer's log proves the write, not the look. Keep those apart when you judge the fix.
- *Which picture is the picture?* The Producer and I are looking at different dark-hero images, or the file changed after 3:38 PM. I cannot check which.

## What I looked into

- Name-table greps (above). A dedicated binary reader would be needed for the actual graph wiring. None is on the allowed list, so I did not try.
- No WebSearch in this run. Not needed to answer the question as asked. A general search on first-person hand materials would add background, not evidence for this build.

## Questions for the developer

- Was the 0.45 dim meant to stop blown highlights on the hand, or to darken the mine? The comment in `DDViewArms.cpp` line 49 says only "T007 round d", with no reason. I found no record of the reason in the files read.
- Is the blue cast on the light hero intended? The GDD has no lighting-colour rule for the hand, and your note says town is in broad daylight like the Claw of the Dragon cover, which argues against a deliberate cast.

## Proposals

- **PROPOSAL (no constraint or authority change):** before any more colour numbers are tried, have the Software Engineer open `hand_wpn_knife/.../skin` (and the body's skin) in the editor and record: the parent material, what feeds Base Colour (a texture or the factor), and the roughness and specular inputs. Compare the body and the hand. That answers the question without a probe run or a guess. The brief's "no probe runs" rule still applies; this is a graph read, not a measurement.
- **PROPOSAL:** if the texture is confirmed, the smallest fix is to change the hand's material input wiring, not the tint numbers. That is for the engineer to decide with the Systems Designer's agreement.
- **PROPOSAL:** the Producer should confirm which dark-hero picture was read, and retake one if the file changed after 3:38 PM.

**Confidence:** high that the code writes only `BaseColorFactor` and that the logged values are as stated; medium that a texture is wired in (name-table evidence only); low on everything about the look (pictures, by eye).

STATUS: done
OUTPUTS: none
ISSUES: (1) Which parameter the visible hand skin multiplies is unknown from records. Owner: Software Engineer, to read the hand and body skin graphs in the editor. (2) The dark-hero picture conflict (I see light beige-grey, the Producer sees dark brown): owner Producer, to confirm which file and whether it predates the 10:10 fix. (3) Purpose of the 0.45 dim and whether the blue cast is intended: owner the developer. (4) Nothing else missing; I used only the allowed tools and wrote no files.
