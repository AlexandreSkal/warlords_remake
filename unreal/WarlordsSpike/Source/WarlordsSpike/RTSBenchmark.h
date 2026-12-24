#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "RTSBenchmark.generated.h"

/** For scripts/capture_look.sh: Python cannot spawn actors in a -game run. */
UCLASS()
class WARLORDSSPIKE_API URTSBenchmark : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintCallable, Category = "RTS Benchmark", meta = (WorldContext = "Context"))
	static bool SpawnUnit(const UObject* Context, TSubclassOf<APawn> Unit, FVector At, float Yaw);

	/** Presses and lets go of a key ("One") as the player does, to check what the keys do. */
	UFUNCTION(BlueprintCallable, Category = "RTS Benchmark") static void PressKey(APlayerController* Player, FName Key);
};
