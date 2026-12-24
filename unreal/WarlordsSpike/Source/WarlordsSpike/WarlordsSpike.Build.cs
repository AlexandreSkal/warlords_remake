using UnrealBuildTool;

public class WarlordsSpike : ModuleRules
{
	public WarlordsSpike(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicIncludePaths.Add(ModuleDirectory);
		PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "Landscape", "Slate", "SlateCore", "AIModule", "NavigationSystem", "Json", "NetCore" });
	}
}
