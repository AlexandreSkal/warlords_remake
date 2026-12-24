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
};
