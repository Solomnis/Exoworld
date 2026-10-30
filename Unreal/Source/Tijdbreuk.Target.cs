using UnrealBuildTool;

public class TijdbreukTarget : TargetRules
{
	public TijdbreukTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Tijdbreuk");
	}
}
