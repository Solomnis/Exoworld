using System.IO;
using UnrealBuildTool;

// Alleen editor. Bevat een kopie van de PVE-exportcode (Tools/Unreal/vendor_pv_export.py).
public class EWVegetationTools : ModuleRules
{
	public EWVegetationTools(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		CppCompileWarningSettings.UndefinedIdentifierWarningLevel = WarningLevel.Off;

		string PVSource = Path.Combine(EngineDirectory, "Plugins/Experimental/ProceduralVegetationEditor/Source");
		PrivateIncludePaths.Add(PVSource);
		PrivateIncludePaths.Add(Path.Combine(PVSource, "ProceduralVegetation/Private"));

		PrivateDependencyModuleNames.AddRange(new string[]
		{
			"AssetTools", "Chaos", "Core", "CoreUObject", "DynamicWind", "DynamicWindEditor", "EditorFramework",
			"Engine", "GeometryCore", "GeometryFramework", "GeometryScriptingCore", "Json", "JsonUtilities",
			"MeshConversion", "MeshConversionEngineTypes", "ModelingComponents", "PCG", "PlanarCut",
			"ProceduralVegetation", "Projects", "PropertyPath", "RHI", "RenderCore", "SkeletalMeshDescription",
			"StaticMeshDescription", "UnrealEd", "GeometryCollectionEngine", "Analytics"
		});
	}
}
