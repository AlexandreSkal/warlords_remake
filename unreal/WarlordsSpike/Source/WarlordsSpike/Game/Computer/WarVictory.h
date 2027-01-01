#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarVictory.generated.h"

class AWarSide;
class UWarBody;
class UWarMatch;

DECLARE_MULTICAST_DELEGATE_OneParam(FWarOnLost, AWarSide&);
DECLARE_MULTICAST_DELEGATE_OneParam(FWarOnWon, AWarSide* /*null when nobody is left*/);

/**
 * The standard victory of WBC2: who owns nothing significant has lost, and the
 * match ends with one side left (content/mechanics/standard-victory.json).
 * Nothing is won or lost before Watch, so a world without a match goes on.
 */
UCLASS()
class WARLORDSSPIKE_API UWarVictory : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** The match has begun and this rule decides it. */
	void Watch() { bWatching = true; }
	/** A living unit, or a finished building of the list. */
	bool IsSignificant(const UWarBody& Body) const;
	/** Its units vanish and what it owns belongs to nobody. Also for a player who resigns. */
	void Defeat(AWarSide& Side);

	/** It has lost, and its units still stand. */
	FWarOnLost OnLosing;
	FWarOnLost OnLost;
	FWarOnWon OnWon;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	void Judge();

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	TSet<FName> Buildings;
	bool bWatching = false;
};
