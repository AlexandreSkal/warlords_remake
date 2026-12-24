using UnrealBuildTool;

public class WarlordsSpikeEditorTarget : TargetRules
{
	public WarlordsSpikeEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("WarlordsSpike");
	}
}
