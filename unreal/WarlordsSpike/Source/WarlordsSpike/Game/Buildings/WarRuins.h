#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WarRuins.generated.h"

class UStaticMeshComponent;
struct FWarBuildingPlan;

/**
 * A destroyed building (T452). What was seen of it breaks down into the ground behind its own dust, and its broken walls
 * stay for `rubble-seconds` (content/mechanics/construction.json) and sink away at the end. Only for show: nothing touches it.
 */
UCLASS()
class WARLORDSSPIKE_API AWarRuins : public AActor
{
	GENERATED_BODY()

public:
	AWarRuins();
	/** Takes over the look of Building, which has to be seen still. */
	void Begin(const AActor& Building, const FWarBuildingPlan& Plan);
	virtual void Tick(float DeltaTime) override;

	/** The building is still coming down. */
	bool IsFalling() const { return Age < FallSeconds; }
	const UStaticMeshComponent* Walls() const { return Heap; }

	static constexpr float FallSeconds = 1.7f;
	static constexpr float SinkSeconds = 3.f;

private:
	UPROPERTY() TObjectPtr<USceneComponent> Standing;   // what was seen, on its way down
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Heap;
	float Age = 0.f;
	float Lasts = 0.f;
	float High = 0.f;     // cm it has to go down
	float HeapHigh = 0.f;
	FRotator Leans = FRotator::ZeroRotator;
};
