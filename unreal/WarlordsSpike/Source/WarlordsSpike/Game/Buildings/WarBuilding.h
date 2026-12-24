#pragma once

#include "CoreMinimal.h"
#include "Game/WarBody.h"
#include "WarBuilding.generated.h"

struct FWarBuildingType;

/** Something a building is making. */
USTRUCT()
struct FWarWork
{
	GENERATED_BODY()

	/** A unit, a research, or the building's own id for its next level. */
	UPROPERTY() FName What;
	UPROPERTY() FWarCost Paid;
	UPROPERTY() float Seconds = 0.f; // it takes
	UPROPERTY() float Done = 0.f;    // of them
};

/** A building, from the moment its site is placed. UWarBuildings runs it. */
UCLASS(ClassGroup = Warlords)
class WARLORDSSPIKE_API UWarBuilding : public UWarBody
{
	GENERATED_BODY()

public:
	virtual const FWarSheet* Sheet() const override;
	const FWarBuildingType& BuildingType() const;

	/** 0 to 1; at 1 it works. */
	UPROPERTY(Replicated) float Built = 0.f;
	UPROPERTY(Replicated) int32 Level = 1;
	/** The first is in work, the others wait. All are paid. */
	UPROPERTY(Replicated) TArray<FWarWork> Queue;
	UPROPERTY(Replicated) bool bHasRally = false;
	UPROPERTY(Replicated) FVector Rally = FVector::ZeroVector;

	bool IsFinished() const { return Built >= 1.f; }
	/** Finished, and of the kinds that produce or research: no walls and no towers. */
	virtual bool CanBeConverted() const override;
};
