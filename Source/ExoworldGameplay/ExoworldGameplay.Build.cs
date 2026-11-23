using UnrealBuildTool;

// Speler, vaardigheden (GAS), gevecht, NPC-gedrag.
public class ExoworldGameplay : ModuleRules
{
	public ExoworldGameplay(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"EnhancedInput",
			"GameplayAbilities",
			"GameplayTags",
			"GameplayTasks",
			"ExoworldCore",
			"ExoworldWorld",
			"UMG",
			"Slate",
			"SlateCore",
			"AnimGraphRuntime",
			"AnimationCore",
			"MotionWarping",
			"AIModule",
			"NavigationSystem",
			"HairStrandsCore",
			"Niagara",
			"Json",
			"InputCore"
		});
	}
}
