> **Note from the Producer, December 25, 2026, 5:58 PM Eastern.** The team found no written source, and it said that sampling a pixel would settle it. That was done on `map_big.png` (5:16 PM). The floor is written as (0.78, 0.70, 0.52) and shows as #E5DABF, which is (0.898, 0.855, 0.749), and that is the sRGB curve applied to the numbers. The dark edge, written as 0.078, 0.067, 0.059, shows as #50453F, which fits too. So in our game `DrawRect` takes linear colours. `DrawText` was not measured. The health bar shows as #E76C6C, a pink, so the rest of the HUD may have the same trouble: not checked.

# Report: how AHUD DrawRect and DrawText handle linear vs sRGB colour (UE 5.8)

## Answer
Not confirmed. I found no source, official or otherwise, that says how AHUD::DrawRect or AHUD::DrawText treat linear vs sRGB colour in UE 5.8. The colour conclusion stays SIMULATED. The forum evidence points to a difference between Canvas-style draws and Slate, but it concerns UCanvas::K2_DrawMaterial on UE 4.26, not DrawRect or DrawText.

## Findings with sources
- Our code passes hex/255 values straight into FLinearColor with no conversion. DDMinimap.cpp lines 12-23 (checked by me). Example: #14110F gives 0.078, 0.067, 0.059 (line 16); #C9A24A gives 0.788, 0.635, 0.290 (line 19).
- DrawRect is called with those FLinearColor values at DDMinimap.cpp line 181 (checked), and also at 657, 694, 720-721, 788, 810.
- DrawText is called with FLinearColor at DDDemoHUD.cpp lines 193-208 and 376 (checked by grep; the line numbers match n4).
- DDCombat.cpp lines 153 and 179 use ToFColor(true). This is a different path; I did not check what it does.
- Forum thread https://forums.unrealengine.com/t/color-issues-with-ucanvas-k2-drawmaterial/628085 (opened by me; UE 4.26, Aug 2022, not official). A linear colour in a Slate brush tint looked correct. The same colour through K2_DrawMaterial looked much darker, and sRGB textures darkened too. What worked: a 1/2.2 power on the colour before setting the parameter, or conversion inside the material (shader count 59 to 81). ToFColor(true) and FromSRGBColor made no visible difference. The poster suspects canvas draws skip the gamma step, citing a named engine developer's advice, not an Epic post.
- Official Epic page "Working Color Space in Unreal Engine" (n1 cites it as a UE 5.9 page). Per n1 it covers texture colour-space settings and says nothing about Canvas, HUD or Slate. I did not open it.
- Forum thread https://forums.unrealengine.com/t/ue5-5-texture-encoding-srgb-issue/2571818 (May 2025; n2 and n3 cite it, not opened by me). Per n3, 2D Slate/Canvas output differed from 3D from UE 5.4 on, and Epic was checking whether this was a bug. No later resolution was found.

## Where the notes disagreed
1. Slate tint. n3 says a Slate image with a linear colour was correct. n2 says tinted Slate elements look darker, citing an old UE4 thread it did not open in full. I opened thread 628085, which supports n3 (Slate correct). The "darker" claim is unconfirmed.
2. Epic staffer. n2 says a forum reply quotes an Epic staffer that material processing is linear. In thread 628085 the poster cites a named developer's advice, not an Epic post. Unconfirmed.
3. Version. n1 cites a UE 5.9 page, n4 cites a UE 4.26 FLinearColor/AHUD doc, n2 and n3 cite UE 5.4 and 5.5 threads. None covers 5.8.
4. n4 says the earlier sendback-9 reply cites the 4.26 FLinearColor docs. I grepped that log and "4.26" appears in it, but I did not read the passage. Unverified.
5. n4 says the 4.26 AHUD::DrawRect page returned only a table of contents. So the DrawRect colour behaviour was not read. The claim that it takes an FLinearColor comes from a search snippet and matches our code, but says nothing about conversion.

## Missing notes
None. n1 to n4 are all present. The folder also holds q1.web.md, q2.web.md, q3.web.md, q4.data.md, review.md and review_full.md. These are not in the assigned set, so I did not read them.

## Not found
- Any UE 5.8 source on how AHUD::DrawRect, AHUD::DrawText or UCanvas handle colour conversion.
- Engine source for AHUD or Canvas in our files.
- The official Epic pages for FLinearColor::ToFColor and UCanvas::K2_DrawTexture (per n3, no text returned).
- The forum threads 493452 and 2675052 (listed by n4; not opened).
- Whether the project is on 5.8. n4 cites DelveDeeperTest.uproject line 3; I did not open it.

## Unsure (my own conclusions, not stated by any source)
- The 628085 result is about K2_DrawMaterial. It may not carry over to DrawRect or DrawText.
- If HUD draws skip the sRGB step, the minimap colours would look lighter than their hex labels. This is plausible but untested.
- To raise the conclusion to EXECUTED, either sample a pixel from an editor run (draw a known swatch such as mid-grey with DrawRect and compare the on-screen value), or read the UE 5.8 AHUD source.
