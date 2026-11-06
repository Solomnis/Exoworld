using UnrealBuildTool;

// Alleen in de editor: tools, validatie en pipeline-hulp. Nooit in de game-build.
public class ExoworldEditor : ModuleRules
{
	public ExoworldEditor(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"ExoworldCore",
			"ExoworldGameplay",
			"ExoworldWorld"
		});

		PrivateDependencyModuleNames.AddRange(new string[] {
			"UnrealEd",
			"Kismet",
			"BlueprintGraph",
			"Landscape",
			"MetaHumanCharacter",
			"MetaHumanCharacterEditor",
			"MetaHumanSDKRuntime",
			"AnimGraph",
			"AssetTools",
			"EditorScriptingUtilities",
			"IKRig",
			"IKRigDeveloper",
			"Foliage"   // LandscapeEdit.h (FLandscapeEditDataInterface) include InstancedFoliageActor.h
		});
	}
}
