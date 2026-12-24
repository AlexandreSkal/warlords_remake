using UnrealBuildTool;

public class WarlordsSpike : ModuleRules
{
	public WarlordsSpike(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "Json", "JsonUtilities", "Landscape", "Slate", "SlateCore" });
	}
}
