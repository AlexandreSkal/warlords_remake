#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "RTSUnitOrders.generated.h"

/** What BP_StrategyPlayerController asks before it sends units (put there by scripts/ue/orders_to_edge.py). */
UCLASS()
class WARLORDSSPIKE_API URTSUnitOrders : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/**
	 * Where a unit sent to Goal can really go: Goal itself on open ground, or
	 * the nearest place it can reach when Goal is inside a closed wood or a lake.
	 */
	UFUNCTION(BlueprintCallable, Category = "RTS")
	static FVector WalkableGoal(const AActor* Unit, FVector Goal);
};
