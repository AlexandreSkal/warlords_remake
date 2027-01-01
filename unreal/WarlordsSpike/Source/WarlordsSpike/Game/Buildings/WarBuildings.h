#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarBuildings.generated.h"

class AWarSide;
class UWarBody;
class UWarBuilding;
class UWarMatch;
class UWarUnit;
enum class EWarStep : uint8;
struct FWarBuildingPlan;
struct FWarOffer;
struct FWarUnitType;
struct FWarWork;

DECLARE_MULTICAST_DELEGATE_TwoParams(FWarOnTold, int32 /*Side*/, const FString&);

/**
 * Building, training, research, repair and the army limit. The questions
 * (WhyNot..., Snap, BaseLevel, Learned) are answered on clients too; an empty
 * text means it can be done.
 */
UCLASS()
class WARLORDSSPIKE_API UWarBuildings : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** The building's own model, or a plain stand-in. A site stands empty until a builder comes. */
	UWarBuilding* SpawnBuilding(FName Type, int32 Side, const FVector& At, int32 Turns, bool bFinished);

	// Placing. Turns are of 45 degrees; at 0 the front looks to +X.
	/** The nearest place on the grid, on the ground. Walls have every second cell (UWarWalls); aslant they go by half cells. */
	FVector Snap(FName Type, const FVector& At, int32 Turns) const;
	/** Whether the side may build it at all: for the menu of a builder. bPrice: and pay for it now. */
	FString WhyNotBuild(int32 Side, FName Type, bool bPrice = true) const;
	/** The above, and the place. The side's own builders do not stand in the way. */
	FString WhyNotPlace(int32 Side, FName Type, const FVector& At, int32 Turns, bool bPrice = true) const;
	/** Whether this unit can build it; None asks for any building. */
	bool CanBuild(const UWarUnit& Unit, FName Type = NAME_None) const;
	/** Seconds this unit needs for the whole building. */
	float BuildSeconds(const UWarUnit& Unit, FName Type) const;

	// Work of a building
	FString WhyNotTrain(const UWarBuilding& Building, FName What) const;
	FString WhyNotResearch(const UWarBuilding& Building, FName What) const;
	FString WhyNotUpgrade(const UWarBuilding& Building, FName What = NAME_None) const;
	FString WhyNotRepair(const UWarBuilding& Building, bool bFast) const;
	FWarCost RepairPrice(const UWarBuilding& Building, bool bFast) const;
	/** Why this race never repairs; empty for all but the Orcs. */
	static FString NeverRepairs(FName Race);
	/** The researches that give a building of this type something to do itself: units at once (content/mechanics/instant-summons.json), or a power of the Cathedral (building-powers.json). */
	static TArray<FName> CallsOf(FName Building);
	/** The row of a power: Research, Building, Key, Crystal, Cells, Damage; null for what calls units. */
	static const TArray<FString>* PowerRow(FName What);
	FString WhyNotCall(const UWarBuilding& Building, FName What) const;
	/** How many would come now, for how much. */
	int32 CallCount(const UWarBuilding& Building, FName What) const;
	FWarCost CallPrice(const UWarBuilding& Building, FName What) const;

	/** Dwarven Brew: the gold all who can drink want, drunk or not, and why they may not; no price when nobody can. */
	FWarCost BrewPrice(int32 Side, TConstArrayView<TObjectPtr<UWarBody>> Units) const;
	FString WhyNotBrew(int32 Side, TConstArrayView<TObjectPtr<UWarBody>> Units) const;

	// The side
	/** What the side pays for something with this price on its sheet: its hero's Merchant skill counts, and for What, a unit or a research, his abilities. */
	FWarCost Price(int32 Side, const FWarCost& Sheet, FName What = NAME_None) const;
	/** Seconds the side needs to train or research it, before what the level of a computer changes. */
	float Takes(int32 Side, const FWarOffer& Offer) const;
	/** Level of the highest finished Citadel; 0 without one. */
	int32 BaseLevel(int32 Side) const;
	/** What a race calls its main building: "Citadel", "Palace". */
	static FString BaseOf(FName Race);
	bool HasFinished(int32 Side, FName Type) const;
	/**
	 * What the researches of a side add to Stat ("damage", "armor", "range",
	 * "speed", "income", "morale", ...; content/mechanics/research.json) for a
	 * unit, or for "buildings", "mines" or "side" when Unit is null.
	 */
	double Learned(int32 Side, FName Stat, const UWarUnit* Unit, FName For = NAME_None) const;
	/** The same for a type, also when none of it stands. */
	double LearnedFor(int32 Side, FName Stat, const FWarUnitType* Type, FName For = NAME_None) const;
	/** Gives a side these researches and no others; whoever it has gains or loses at once. A finished research comes here too. */
	void SetKnown(AWarSide& Side, const TArray<FName>& Known) const;
	/** What its researches add to the View number of all its units, or of its buildings; kept, for it is asked for every body. */
	int32 LearnedView(int32 Side, bool bUnits) const;
	/** Army points one unit takes; heroes take none. */
	static double ArmyPoints(FName Unit);

	/** All buildings and mines, also those that stand, in this percentage of their size (T530). What it closes in on steps out. */
	void Resize(int32 Percent);

	/** Free ground beside a building, toward To. */
	FVector Exit(const UWarBuilding& Building, const FVector& To) const;

	/** Things a player should hear that no command answered: a spot was taken, no room for a new unit. Server only. */
	FWarOnTold OnTold;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	// Orders
	EWarStep Build(UWarUnit& Unit, FWarOrder& Order, float Seconds);
	EWarStep Repair(UWarUnit& Unit, FWarOrder& Order);
	bool ReadClick(const UWarUnit& Unit, UWarBody* Target, FWarOrder& Out) const;
	void StepOut(UWarUnit& Builder, const UWarBuilding& From) const;

	// Commands
	FString Place(AWarSide& Side, const FWarCommand& Command);
	FString Cancel(AWarSide& Side, UWarBuilding& Building, int32 Index);
	FString StartRepair(AWarSide& Side, UWarBuilding& Building, bool bFast);
	/** Many units at once, for nothing but gold. */
	FString Call(AWarSide& Side, UWarBuilding& Building, FName What);
	FString Brew(AWarSide& Side, TConstArrayView<TObjectPtr<UWarBody>> Units);
	/** Some things cost a side just this, whatever its hero knows of trade. */
	FWarCost Flat(int32 Side, EWarResource Kind, int32 Amount) const;
	/** A new unit comes out and goes where the building sends it. */
	UWarUnit* Release(AWarSide& Side, UWarBuilding& Building, FName What);
	/** What some races get for a building brought down (content/mechanics/raze-reward.json). */
	void Reward(int32 Side, const UWarBuilding& Razed) const;
	void Add(AWarSide& Side, UWarBuilding& Building, FName What, const FWarCost& Price, float Seconds);

	// Each step
	void Step(float Seconds);
	void Work(AWarSide& Side, UWarBuilding& Building, float Seconds);
	void Repeat(AWarSide& Side, UWarBuilding& Building);
	/** False when a unit has no room yet. */
	bool Complete(AWarSide& Side, UWarBuilding& Building, const FWarWork& Done);
	void CountArmy(AWarSide& Side) const;
	void OnSideChanged(UWarBody& Body, int32 Was);

	/** Army points on the map, and in the queues too when asked. */
	int32 Army(int32 Side, bool bQueues) const;
	FString WhyNot(const UWarBuilding& Building, const FWarOffer& Offer) const;
	FString Lacks(const AWarSide& Side, const FWarCost& Price) const;
	/** Sets its full hits again and keeps the share it has of them. */
	void Refit(UWarBuilding& Building) const;
	void SetPace(UWarUnit& Unit) const;
	bool Ground(const FVector& At, double& Height) const;
	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	/** What each side got of things that have a Most. */
	TMap<TPair<int32, FName>, int32> Given;
	/** When a side may call again. */
	TMap<TPair<int32, FName>, double> CallAt;
	struct FView { int32 Count = 0, Units = 0, Buildings = 0; };
	mutable TMap<int32, FView> Views;
};
