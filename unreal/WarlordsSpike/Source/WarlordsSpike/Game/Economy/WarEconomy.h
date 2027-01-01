#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarEconomy.generated.h"

class AWarSide;
class UWarBody;
class UWarMatch;
class UWarMine;
class UWarUnit;

/**
 * Mines, their workers, and conversion: who holds the mines and buildings.
 * Numbers in content/mechanics/mine.json, mine-worker.json and conversion.json.
 */
UCLASS()
class WARLORDSSPIKE_API UWarEconomy : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	// Mines
	/** A full mine that belongs to nobody; SetSide gives it away. */
	UWarMine* SpawnMine(EWarResource Kind, int32 Level, const FVector& At);
	/** What it pays its side as it stands now, or would pay one that took it; nothing in ruins. */
	float IncomePerSecond(const UWarMine& Mine) const;
	/** The most a side may store of each resource, by its best Citadel. */
	int32 StockLimit(int32 Side) const;

	// Workers. One that goes in is spent: it leaves the map without a death (OnRemoved, no OnDeath).
	/** Places the unit takes in a mine; 0 when it cannot work. */
	int32 PlacesOf(const UWarUnit& Unit) const;
	int32 Places() const;
	bool CanWork(const UWarUnit& Unit, const UWarMine& Mine) const;

	// Conversion. Its progress is UWarBody::Converting.
	/** A hero, a general or a finished Citadel. */
	bool CanConvert(const UWarBody& Body) const;
	/** From its middle to the nearest edge of a building, in cm. */
	float Reach(const UWarBody& Converter) const;
	float ConvertSeconds(const UWarBody& Converter) const;
	/** What it would take now, the nearest first; when empty there is nothing here to convert. */
	TArray<UWarBody*> InReach(const UWarBody& Converter) const;

	/** Whether Side converts it now, or is on its way to: its own troops leave it alone. */
	bool IsBeingTaken(const UWarBody& Body, int32 Side) const;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	/** What it pays out of itself, each second. */
	float FromMine(const UWarMine& Mine) const;
	/** What the researches of its side add to each payment (T725). */
	float Learned(const UWarMine& Mine) const;
	void Step(float Seconds);
	void Pay();
	void Razed(UWarMine& Mine, const UWarBody* By);
	/** Moves the conversion on; true when it has just ended. */
	bool Advance(UWarBody& Converter, float Seconds);

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	float SincePay = 0.f;
};
