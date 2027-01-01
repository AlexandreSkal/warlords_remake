#pragma once

#include "CoreMinimal.h"
#include "Game/WarBody.h"
#include "WarBuilding.generated.h"

class UStaticMeshComponent;
class UWarUnit;
struct FWarBuildingPlan;
struct FWarBuildingType;
struct FWarPlot;
enum class EWarWallShape : uint8;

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
	const FWarBuildingPlan& Plan() const;
	virtual float DistanceTo(const FVector& At) const override;
	virtual FVector EdgeFrom(const FVector& From) const override;
	virtual float Radius() const override;
	/** Turns of 45 degrees it was placed with, 0 to 7. */
	int32 Turns() const;
	FWarPlot Plot() const;
	/** How far its works may reach before they stand in a neighbour (FWarPlot::Limit); 0 is without end. */
	FVector4f FreeForWorks() const;

	/** 0 to 1; at 1 it works. */
	UPROPERTY(Replicated) float Built = 0.f;
	/** What the spell Morph Tower added to its most hits, or took, for good. */
	float MorphedHits = 0.f;
	UPROPERTY(Replicated) int32 Level = 1;
	/** The first is in work, the others wait. All are paid. */
	UPROPERTY(Replicated) TArray<FWarWork> Queue;
	UPROPERTY(Replicated) bool bHasRally = false;
	UPROPERTY(Replicated) FVector Rally = FVector::ZeroVector;

	/** A gate shut by its owner: nobody passes. */
	UPROPERTY(Replicated) bool bLocked = false;
	/** Of a piece of a wall, as Show() last found it; it reaches as far as it is seen (EdgeFrom). */
	EWarWallShape WallShape{};
	bool bWallStands = false; // as its neighbours last saw it

	/** Units it makes over and over when its queue is empty, in turn. */
	UPROPERTY(Replicated) TArray<FName> Repeats;
	/** The one who works inside the site, or null. */
	UPROPERTY(Replicated) TObjectPtr<UWarUnit> Builder;
	/** Those inside a tower, who came first in front; UWarGarrison moves them. */
	UPROPERTY(Replicated) TArray<TObjectPtr<UWarUnit>> Crew;
	/** Hits a paid repair still brings back, and how many each second. */
	UPROPERTY(Replicated) float RepairLeft = 0.f;
	UPROPERTY(Replicated) float RepairRate = 0.f;

	bool IsFinished() const { return Built >= 1.f; }
	/** Finished, and of the kinds that produce or research: no walls and no towers. */
	virtual bool CanBeConverted() const override;
	/** Makes the actor look and block like what it is now. */
	void Show();

	virtual void BeginPlay() override;
	virtual void PostRepNotifies() override { Show(); }

protected:
	virtual void Die(UWarBody* By) override;

private:
	friend class UWarBuildings;
	const FWarBuildingType* Found() const;
	mutable const FWarBuildingType* OwnSheet = nullptr; // of SheetOf, from the catalog
	mutable FName SheetOf;
	int32 NextRepeat = 0;
	bool bToldFull = false;
	bool bBlocks = false;
	bool bFell = false;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Flags;
};
