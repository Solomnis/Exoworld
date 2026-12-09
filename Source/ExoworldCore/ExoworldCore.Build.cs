using UnrealBuildTool;

// Basis voor alle Exoworld-modules: logging, instellingen, renderingprofielen.
// Mag niet afhangen van de andere Exoworld-modules.
public class ExoworldCore : ModuleRules
{
	public ExoworldCore(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"DeveloperSettings"
		});
		PrivateDependencyModuleNames.AddRange(new string[] { "InputCore", "ApplicationCore" });   // ew.Key (2026-12-09)
	}
}
