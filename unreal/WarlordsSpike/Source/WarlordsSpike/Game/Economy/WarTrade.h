#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarTrade.generated.h"

class AWarSide;
class UWarBuilding;
class UWarMatch;
class UWarUnit;

/** What a trade takes and brings. */
struct FWarDeal
{
	EWarResource From = EWarResource::Gold;
	EWarResource For = EWarResource::Gold;
	int32 Gives = 0;
	int32 Gets = 0;
	/** Empty when it can be done. */
	FString Why;

	/** "100 crystal for 50 gold" */
	FString Text() const;
};

DECLARE_MULTICAST_DELEGATE_TwoParams(FWarOnTraded, int32 /*Side*/, const FWarDeal&);

/**
 * Changes one resource into another in a trading building: the command `trade`.
 * Numbers in content/mechanics/trade.json. The questions are answered on clients too.
 */
UCLASS()
class WARLORDSSPIKE_API UWarTrade : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Whether this kind of building trades at all. */
	static bool IsPost(FName Building);
	/** The trading building a side of this race needs no research for; None without one. */
	static FName PostOf(FName Race);
	/** Whether Research only opens the trade in this building, and the race trades there without it. */
	static bool IsNeedless(FName Building, FName Race, FName Research);
	/** Why its side cannot trade in this building; empty when it can. */
	FString WhyNot(const UWarBuilding& Building) const;

	/** Percent of what is given. */
	int32 Rate(int32 Side) const;
	/**
	 * What becomes of up to Amount: no more than the side has, nor than what
	 * comes out finds room for under the stock limit. Nothing is ever lost.
	 */
	FWarDeal Deal(const AWarSide& Side, EWarResource From, EWarResource For, int32 Amount) const;

	/** Whether a hero has the Trading ability. Hero abilities do not exist yet: who makes them sets this. */
	TFunction<bool(const UWarUnit&)> HasAbility;
	/** A trade is done. Server only. */
	FWarOnTraded OnTraded;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
};
