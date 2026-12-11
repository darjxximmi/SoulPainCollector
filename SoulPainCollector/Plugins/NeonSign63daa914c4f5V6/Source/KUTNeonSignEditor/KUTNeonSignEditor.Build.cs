// Copyright KATSU 2026 All Rights Reserved.

using UnrealBuildTool;

public class KUTNeonSignEditor : ModuleRules
{
	public KUTNeonSignEditor(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine" });
		PrivateDependencyModuleNames.AddRange(new string[] { "KUTNeonSign", "UnrealEd", "PropertyEditor", "Slate", "SlateCore" });
	}
}
