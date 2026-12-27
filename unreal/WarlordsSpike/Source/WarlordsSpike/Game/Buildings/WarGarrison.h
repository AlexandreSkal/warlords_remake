#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarGarrison.generated.h"

class UWarBuilding;
class UWarMatch;
class UWarUnit;
struct FWarFighter;

/**
 * Units inside a tower (T475): who may go in, what they give it, and how they
 * come out. Values: content/mechanics/garrison.json. The tower keeps them in
 * UWarBuilding::Crew, in the order they came.
 */
UCLASS()
class WARLORDSSPIKE_API UWarGarrison : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** What a unit counts as inside: a kind of the table of bonuses; None when it may not go in. */
	static FName KindOf(const UWarUnit& Unit);
	/** Whether it could go in now: the unit, the side and the room. */
	static bool MayEnter(const UWarUnit& Unit, const UWarBuilding& Building);
	/** Adds what those inside give to the tower's own values. */
	static void Strengthen(const UWarBuilding& Building, FWarFighter& Values);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	/** Lets one out, or all for null. Each loses so many hits. */
	void LetOut(UWarBuilding& Building, UWarUnit* Only = nullptr, float Loses = 0.f) const;

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
};
