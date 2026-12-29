Run folder: C:/src/Rep-One/fact_finders/reader_squad/runs/2026-12-26_11-07-PM_ET
2 readers assigned, 2 reader runs, $0.0273, 124 seconds
Biggest step, in tokens: Manager 26128, reader run 1 22833, reader run 2 4274

**Answer: not established from these files.** None of the files read shows how the parent material of MID_skin_3 is wired. So nothing here says whether BaseColorFactor is multiplied into Base Color or overridden by a texture or vertex colour. The parent is a binary .uasset, and nobody has read its graph. The analyst says so directly: "Nobody has read whether the parent material multiplies BaseColorFactor into Base Color, or whether a texture parameter or vertex colour overrides it" (sw-hand-7.1-analyst.md, line 48). Whether the pale hand is a material fault or lighting is still open.

**Known, from the text**
- The code writes a parameter named BaseColorFactor onto the skin instance in town. `SetSkinColour` (DDViewArms.cpp, lines 89–104) finds the slot whose material is named "skin", makes a dynamic instance from it, and calls `SetVectorParameterValue("BaseColorFactor", Colour)` (line 100). Its comment says the value is an absolute colour, not imported × colour (line 89). The town path calls it at line 349.
- In the dungeon, the skin goes through `DDAssets::Tint` instead (line 353). Whether that writes BaseColorFactor is unknown, because `DDAssets::Tint` was not read.
- Values written: the town skin is `SkinBase × SkinTint` with no dim (lines 336, 343). The dungeon skin is `SkinTint × HandBrightness` (lines 338, 343). The comment at line 330 calls the dungeon dim 0.45. The value of HandBrightness was not read.
- The run-2 readout shows DDRightHand slot 0 holding MID_skin_3 with BaseColorFactor (0.783, 0.507, 0.341), and no other material in that slot at runtime (software_report_sw-hand-7.md, line 49; analyst line 44). This is the instance's value, not the parent's wiring.
- The hand reads white or pale grey in both pictures, not the warm colour that value would give, and it looks about the same in both (software report, lines 56 and 62). The report says the material "may be overridden, or the mesh texture may dominate. Not proven which" (line 56).
- The analyst reports the same hand read warm, (253, 201, 125), under torchlight in sw-hand-6.1 (analyst line 47). I did not open sw-hand-6.1.

**Likely, not proven**
- The parent of MID_skin_3 is most likely the material named "skin" in that slot, since the code builds the instance from it (line 98). No text names the parent asset.
- The pictures were probably taken in town. They show a shopkeeper, a stall and a SHOP sign (software report, lines 61–63). Line 30 does not say "town" itself.
- Lighting is the analyst's leading cause (analyst lines 6 and 8, as the analyst states them; I did not open those lines).
- The evidence pulls both ways. The warm torchlit reading suggests the factor does reach the screen. The hand did not change between the shade and open-sun pictures (lines 56, 62), which argues against the sun as the cause, but only if the two really differ in light. The shade question is not closed: "a trace cannot show 'no shade'" (software report, line 53). So neither reading settles lighting.

**Could not be found out from these files**
- Whether the parent's Base Color is BaseColorFactor × texture, the texture alone, or overridden by vertex colour. Only the parent .uasset's material graph can show this.
- The parent asset's name and path, and any texture parameter or vertex-colour input on it.
- Whether `DDAssets::Tint` sets BaseColorFactor on the dungeon path (not read).
- Whether the readout values match `SkinBase` and `SkinTint` (in `FDDRules`, not read).
- Whether DDViewArms.cpp lines 523–732 write the skin colour anywhere else. One reader found no mention of BaseColorFactor there. I did not check this myself.

**Next step for the brief:** the multiply-or-override question can only be answered by reading the parent .uasset's material graph, statically or in the editor. Reading `DDAssets::Tint` and `FDDRules` would close the code side.
