# Report: Unreal packaging questions (four)

Source: team notes at n1.md. I did not re-open the web sources myself. Most answers below rest on forum posts seen only as search snippets. Only one official page was read.

**Bottom line:** No answer is confirmed by an official source. Only Q2 has partial official backing, and it is partial.

## 1. /Engine/BasicShapes (Cube, BasicShapeMaterial): are they always cooked?
- **Answer:** Not established.
- **Source:** None official. A forum thread titled about pak use in 5.1 is cited for "Can't compile Cube with cooked content" (cited URL: forums.unrealengine.com/t/material-issue-of-using-pak-in-5-1-from-one-proj-to-another/1234524). The thread title and the quoted phrase do not obviously match, so treat this as a weak lead. Also a staff reply on dynamic loading of non-cooked content in packaged games (forums.unrealengine.com/t/why-cant-i-dynamically-load-an-animation-bp-in-a-packaged-game/326615). Search snippet only.
- **Not found:** Any page on BasicShapes cooking. What LoadObject returns for an uncooked asset.
- **Confidence:** Low.

## 2. DirectoriesToAlwaysCook and .umap files: does a listed folder bring in maps?
- **Answer:** Cannot confirm. Safest course: list maps in MapsToCook or pass them with -map.
- **Source:** Official UE 5.9 docs for UProjectPackagingSettings (dev.epicgames.com/documentation/en-us/unreal-engine/API/Developer/DeveloperToolSettings/UProjectPackagingSettings). The setting is described as covering directories of ".uasset files that should always be cooked." It does not mention .umap. MapsToCook is "the list of maps to include when no other map list is specified on commandline."
- **Forum, unverified:** A user reports that an empty map list makes the cook scan the whole Content folder (forums.unrealengine.com/t/cooking-will-cook-maps-not-requested-to-be-cooked/2609154). Epic bug UE-318681 is cited from a snippet only.
- **Confidence:** Medium that maps need MapsToCook or -map. Low on DirectoriesToAlwaysCook behavior for maps.

## 3. OpenLevel for a missing level in a packaged build
- **Answer:** Probably fails to load, but not confirmed. Check the packaged log.
- **Source:** Forum post saying OpenLevel by name fails for a map missing from the packaging list (forums.unrealengine.com/t/open-level-by-name-works-in-editor-but-not-after-packaging/527579). Epic bug UE-247805 is cited from a snippet only.
- **Possible fallback:** UE 4.26 docs name UEngine::HandleBrowseToDefaultMapFailure. This hints the engine may fall back to the default map. Not read, so unconfirmed.
- **Not found:** Any official page on this behavior.
- **Confidence:** Low.

## 4. RuntimeDependencies with "..." in Build.cs
- **Answer:** Not confirmed. The wildcard and UFS/NonUFS behavior is unverified.
- **Source:** Official FRuntimeDependency page (UE 5.9, dev.epicgames.com/documentation/unreal-engine/API/Developer/DesktopPlatform/FRuntimeDependency). It defines Path as the file to stage and Type as how to stage it. It says nothing on wildcards or on UFS versus NonUFS.
- **Forum, unverified:** A "/..." suffix copies a whole folder, with StagedFileType.UFS or NonUFS. Some reports say RunUAT plugin builds did not stage dependencies, and folder structure was lost on some platforms.
- **My understanding, not stated by any source:** UFS files go into the pak; NonUFS files sit loose beside the executable.
- **Not found:** The Epic third-party libraries page, which returned no text.
- **Confidence:** Low on wildcard and pak behavior.

## Not found, across all four
- Any official statement on cooking BasicShapes assets.
- Any official statement on whether a folder entry pulls in .umap files.
- Any official page on OpenLevel failure in packaged builds.
- Any official page on "..." wildcards or UFS/NonUFS staging.
- Engine source was not checked.

## Unsure
- All bug IDs (UE-318681, UE-247805) come from snippets and have not been checked.
- Forum threads were not opened; the thread cited for Q1 may not match its quoted phrase.
- Several answers depend on the UE version. Official docs read were 5.9 and 4.26, and the project's version is not stated in the notes.

Note written.
