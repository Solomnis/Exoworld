// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class ExoWorld : ModuleRules
{
	public ExoWorld(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"EnhancedInput",
			"AIModule",
			"StateTreeModule",
			"GameplayStateTreeModule",
			"UMG",
			"Slate",
			"GameplayAbilities",
			"GameplayTags",
			"GameplayTasks",
			"ExoworldGameplay"
		});

		PrivateDependencyModuleNames.AddRange(new string[] { });

		PublicIncludePaths.AddRange(new string[] {
			"ExoWorld",
			"ExoWorld/Variant_Platforming",
			"ExoWorld/Variant_Platforming/Animation",
			"ExoWorld/Variant_Combat",
			"ExoWorld/Variant_Combat/AI",
			"ExoWorld/Variant_Combat/Animation",
			"ExoWorld/Variant_Combat/Gameplay",
			"ExoWorld/Variant_Combat/Interfaces",
			"ExoWorld/Variant_Combat/UI",
			"ExoWorld/Variant_SideScrolling",
			"ExoWorld/Variant_SideScrolling/AI",
			"ExoWorld/Variant_SideScrolling/Gameplay",
			"ExoWorld/Variant_SideScrolling/Interfaces",
			"ExoWorld/Variant_SideScrolling/UI"
		});

		// Uncomment if you are using Slate UI
		// PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });

		// Uncomment if you are using online features
		// PrivateDependencyModuleNames.Add("OnlineSubsystem");

		// To include OnlineSubsystemSteam, add it to the plugins section in your uproject file with the Enabled attribute set to true
	}
}
