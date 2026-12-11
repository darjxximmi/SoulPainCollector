// Copyright KATSU 2026 All Rights Reserved.

using UnrealBuildTool;

public class KUTNeonSign : ModuleRules
{
	public KUTNeonSign(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "ProceduralMeshComponent" });
	}
}
