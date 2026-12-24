using UnrealBuildTool;

public class WarlordsSpikeTarget : TargetRules
{
	public WarlordsSpikeTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("WarlordsSpike");
	}
}
