# Report: DoesPackageExist for pak assets, and GetAssetByObjectPath after packaged startup (UE 5.8)

## Answer first
- **Not confirmed.** No source I could read shows that `FPackageName::DoesPackageExist` returns false for assets inside cooked .pak files in UE 5.8. The official page I could read is the 5.9 docs, and it says only that the function "checks if the package exists on disk." It says nothing about pak files. The claim that it fails for pak assets comes from our own team's code comment and job reply, and was never tested in a packaged build.
- **Not confirmed.** No source shows whether `IAssetRegistry::GetAssetByObjectPath` is valid right after packaged startup, or whether `WaitForCompletion` is needed. The only related caveat I found is about editor startup, from a search summary, not a packaged build.
- **So the DDAssets fix is not shown to be complete.** The packaged run has not been done (job reply, "result": "The packaged run is NOT RUN").

## Findings and sources
- Official 5.9 docs, `FPackageName::DoesPackageExist`: "Checks if the package exists on disk." The `FPackagePath` overload returns false unless the path is a mounted path. The page does not mention pak files. (https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/CoreUObject/FPackageName/DoesPackageExist — read via WebFetch summary, which also confirmed the page is titled "Unreal Engine 5.9 Documentation.")
- Official 5.9 docs, `IPakFile::PakContains`: reports whether a pak has an entry for a long package name (converted to a filename, case-insensitive). It only reports pak entries, not whether the asset loads. (https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Core/IPakFile/PakContains; from note n2.)
- Our team's claim: the job reply says the old check failed because `DoesPackageExist` "looks on disk" and assets sit in .pak files (agent_design/tests/logs/T008-sw-package-look__20261227T092255Z.json, field "result", "Cause (STATIC)"). This is an inference, not a test.
- DDAssets.cpp, header lines 8–9 and 30–31, says the same. `RegistryHas()` (lines 32–40) calls `GetAssetByObjectPath(...).IsValid()` with no `WaitForCompletion`. Lines 68–71 gate each load with it. (/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/Source/DelveDeeperTest/DDAssets.cpp)
- DDSceneLayout.cpp lines 167–173 already use `GetAssetByObjectPath` with no wait. This is also untested in a packaged build.
- Team software report, section 8 (work/T008/software_report_sw-package-look.md, line 58): `GetAssetByObjectPath` returns invalid until the registry has finished loading. It also says "in a cooked build the registry is ready early." That second statement has no source. `WaitForCompletion()` was not added.
- Build status: DDAssets.cpp compiled (EXECUTED, per the file header and the job reply). Packaged run: NOT RUN.
- Search summary (not opened): the Blueprint `WaitForCompletion` page, per a WebSearch summary, says that if it runs during editor startup before OnPostEngineInit, it can return with some assets not gathered. This concerns editor startup, not packaged builds. (https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/AssetRegistry/WaitforCompletion)

## Where the notes disagreed or were off-target
- Notes n1–n3 say the question had unfilled placeholders ("our file", "ours"). The question as given names the two functions directly, so I used n4 for the team-specific facts and the official pages for the engine facts. n1–n3 are general and mostly from forum threads.
- n1 focuses on `FPakPlatformFile::FileExists`. n3 focuses on `DoesPackageExist`. The question asks about `DoesPackageExist`, so n3 is closer. Neither found a 5.8 source.
- Forum reports (n1, n2) say disk checks return wrong results in packaged builds. These are UE 4 or UE 5.5-era threads, not 5.8, and are not official. I used them only as context.
- n2 notes that IoStore (.utoc/.ucas) assets cannot be found on disk and must be found through `AssetRegistry.bin`. This is from a UE 5.5 forum thread, not 5.8. It supports the general idea that the registry is the right check, but it does not settle the startup timing.

## Process note
- The job's reply lists three denied Bash commands (permission_denials). Two looked at a different project (/mnt/c/src/a8_package) and a Config folder. The brief says not to open the game's Config folder. The job's wc command also touched Config/DefaultGame.ini. Its output may need checking before the team relies on it.

## Not found
- Any official UE 5.8 page for `DoesPackageExist`, `GetAssetByObjectPath`, or `WaitForCompletion`. I only read 5.9 pages, and only through a summary.
- Any statement that `DoesPackageExist` returns false for cooked pak entries, or true for them.
- Any statement on whether the asset registry is populated for pak assets immediately after packaged startup, or whether `WaitForCompletion` is needed there.
- Any packaged-build test result for either function in our files.
- Notes n1–n4 were all present. None was missing.

## Unsure (my inference, no source states it)
- The DDAssets fix probably works for pak assets, because the registry reads cooked assets. That is a reasoned guess, not a finding.
- `WaitForCompletion()` may be needed if the first load runs before the registry finishes. The packaged run is the only way to find out. The existing DDSceneLayout use has no wait either, so one packaged run will test both.
- Test plan: package the build, call `RegistryHas` and `LoadFirst` after startup, and compare with `UnrealPak -List` on the packaged pak.
