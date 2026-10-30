using UnrealBuildTool;

public class ExoworldEditorTarget : TargetRules
{
	public ExoworldEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Exoworld");
	}
}
