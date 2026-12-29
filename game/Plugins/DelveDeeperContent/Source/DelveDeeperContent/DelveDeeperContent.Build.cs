// Hand-written. PROPOSAL, NOT RUN - Unreal missing (never compiled).
using System.IO;
using UnrealBuildTool;

public class DelveDeeperContent : ModuleRules
{
    public DelveDeeperContent(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

        // The generated core copies are plain standard C++: no exceptions, no RTTI.
        // LOCAL TEST FIX (CD-19): UE 5.8 rejects Cpp17; set the engine's own C++20 setting.
        CppStandard = CppStandardVersion.Cpp20;
        bEnableExceptions = false;
        bUseRTTI = false;

        // The core .cpp files keep file-local helper names; unity blobs could make them collide.
        bUseUnity = false;

        // Core headers are included project-rooted as "dd/<name>.h".
        PublicIncludePaths.Add(Path.Combine(ModuleDirectory, "Public", "Core"));

        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine" });
        PrivateDependencyModuleNames.AddRange(new string[] { "Projects", "ProceduralMeshComponent" });  // T004 round 2: torch brackets and glow are procedural meshes (ddfloor_torches.cpp)

        // PACKAGING (T008 sw-package-data-2): the rule and text files are read by name at run time from
        // FPaths::ProjectPluginsDir() (DDRules.cpp, DDChest.cpp). Files that are not assets are not staged by default.
        // RuntimeDependencies takes files or wildcards, not a folder (a folder path failed at staging with "doesn't exist").
        // Every file in Content/Data is staged loose (NonUFS, the default), so the disk loaders find them.
        RuntimeDependencies.Add("$(PluginDir)/Content/Data/*");

        // LOCAL TEST FIX: editor notifications and viewport framing for Build Floor (editor builds only).
        if (Target.bBuildEditor)
        {
            PrivateDependencyModuleNames.AddRange(new string[] { "UnrealEd", "Slate", "SlateCore" });
        }
    }
}
