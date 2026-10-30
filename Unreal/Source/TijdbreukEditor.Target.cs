using UnrealBuildTool;

public class TijdbreukEditorTarget : TargetRules
{
	public TijdbreukEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Tijdbreuk");
	}
}
