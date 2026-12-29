Version 1 | T008 | development-software-engineer | built | inputs: brief T008-sw-dungeon-in-package.md, build-copy DefaultGame.ini, DDDemoGameMode.cpp, DDDemoHUD.cpp, DelveDeeperContent.Build.cs, DDMapLibrary.cpp
1. Step 1 (STATIC, edited): build-copy DefaultGame.ini names /Game/Maps/DemoLevel and /Game/Maps/TownLevel in MapsToCook; comment corrected; DirectoriesToAlwaysCook /Game/Maps kept. Package copy /mnt/c/src/a8_package not edited.
2. Step 2 (no code change): travel guard MayWriteRunningGame (DDDemoGameMode.cpp 414-424) kept. OpenLevel returns no status, so a failed travel is not detected and no error line was added.
3. Step 3 (no config change): every /Game reference sits in an always-cook folder. Plugin Content/Data is staged by DelveDeeperContent.Build.cs RuntimeDependencies (STATIC). OPEN: /Engine/BasicShapes Cube and BasicShapeMaterial (DDSceneDoor.cpp:18, DDTorchBarrel.cpp:35, DDTraps.cpp:64,197, DDDemoInteractable.cpp:172) not confirmed cooked; runtime-built paths DDSpell.cpp:81, DDRules.cpp:1394, DDDemoDirector.cpp:668 and DDMenuStyle IconPath not checked.
4. Step 4 (edited, DDDemoHUD.cpp 989-990): speaker tags "Demo", "Log" and "Info" hidden from the message log; text kept, prefix removed.
5. Step 5 EXECUTED: orchestration/unreal_build.sh (DelveDeeperTestEditor), log work/unreal_logs/build_20261227T183225Z.log, "Result: Succeeded", EXIT=0; compiled DDDemoHUD.cpp. Proves the C++ compiles, not that the package holds the dungeon.
NOT RUN: packaged build; Ada's save check (dungeon opens, E at the descent wins); any editor test.
OUTPUTS: work/T008/software_report_sw-dungeon-in-package.md; edited build-copy files Config/DefaultGame.ini, Source/DelveDeeperTest/DDDemoHUD.cpp
ISSUES:
- Producer: the package copy /mnt/c/src/a8_package/DelveDeeperTest/Config/DefaultGame.ini lacks the MapsToCook lines until it is synced from the build copy; sync before packaging.
- FACT-FINDERS: research team - In UE 5.8 packaged builds, is /Engine/BasicShapes (Cube, BasicShapeMaterial) cooked without being listed, and does the DelveDeeperContent.Build.cs RuntimeDependencies wildcard stage Content/Data in a package? Both decide whether a packaged dungeon loads.
STATUS: built
