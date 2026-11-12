using UnrealBuildTool;

// Wereld en tijdperken: causaliteit, Data Layers per tijdperk, PCG, era blend.
public class ExoworldWorld : ModuleRules
{
	public ExoworldWorld(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"ExoworldCore",
			"NavigationSystem"      // UEWWaterNavComponent: water onbegaanbaar voor de navmesh
		});

		// tijd/weer stuurt de wind van de PVE-bomen aan (plugin DynamicWind)
		PrivateDependencyModuleNames.AddRange(new string[] { "DynamicWind", "RenderCore", "Niagara", "InputCore" });
	}
}
