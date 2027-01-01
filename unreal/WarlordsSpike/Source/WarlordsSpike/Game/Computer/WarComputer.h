#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarComputer.generated.h"

class AWarSide;
class UWarBody;
class UWarBuilding;
class UWarMatch;
class UWarMine;
class UWarUnit;
struct FWarOrder;

/**
 * Plays the sides with bComputer. It acts only through UWarMatch::Order and
 * Command, like a player: one action at a time, a few in a second. It knows
 * the map (starts and places of mines) and sees enemies only near its own
 * bodies. Numbers in content/mechanics/computer-player.json.
 */
UCLASS()
class WARLORDSSPIKE_API UWarComputer : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	/** What it remembers of one side it plays. */
	struct FMind
	{
		FVector Home = FVector::ZeroVector;
		FVector Ahead = FVector::ForwardVector; // toward the enemy
		double ThinkAt = 0.0, PlanAt = 0.0, RepairAt = 0.0, MarchAt = 0.0, TellAt = 0.0;
		bool bAwake = false;
		bool bHadBase = false; // its Citadel has stood once: from then on it attacks

		/** When a unit was last sent to a target: what came to nothing is not tried again at once. */
		TMap<TPair<TWeakObjectPtr<UWarUnit>, TWeakObjectPtr<UWarBody>>, double> Sent;

		FVector Rally = FVector::ZeroVector; // where new soldiers wait, clear of the buildings
		/** Around its start where a building may go and the room to leave there, the best first. */
		TArray<TPair<FVector, float>> Places;
		TMap<FName, int32> Tried; // places looked at for each building: the search goes on in the next thoughts
		TMap<FName, double> NoRoom; // until when it does without a building that found no place
		TSet<TWeakObjectPtr<UWarBody>> Told; // buildings that know where new units go

		// The attack under way
		TArray<TWeakObjectPtr<UWarUnit>> Wave;
		int32 WaveSize = 0, Waves = 0;
		double WaveAt = 0.0;  // when the last one set out
		FVector Goal = FVector::ZeroVector;
		TWeakObjectPtr<UWarBody> Prey;
		int32 Tries = 0;
		int32 Tour = 0;       // places searched while no enemy is known
		bool bWantsPost = false; // a Trading Post would pay
		TSet<TWeakObjectPtr<UWarBody>> Seen; // enemy buildings once seen
	};

	/** What is there at the moment of one thought. */
	struct FScene
	{
		AWarSide* Side = nullptr;
		TArray<UWarUnit*> Soldiers, Builders, Converters;
		TArray<UWarBuilding*> Buildings;
		TArray<UWarMine*> Mines;       // all on the map
		TArray<UWarBody*> Enemies;     // that it sees
		FWarCost Free;                 // stock that is not promised yet; below nothing: what a price it saves for still lacks
		FWarCost Later;                // prices that wait for its soldiers: not saved for yet, but not traded away
		FWarCost Unit;                 // the unit it would train now if it could pay
	};

	void Step();
	void Wake(FMind& Mind, const AWarSide& Side) const;
	FScene Look(FMind& Mind, AWarSide& Side) const;
	bool Think(FMind& Mind, FScene& Now);

	// Each does at most one thing and says whether it did.
	bool Defend(FMind& Mind, const FScene& Now);
	bool Convert(FMind& Mind, const FScene& Now);
	bool Build(FMind& Mind, FScene& Now);
	bool Place(FMind& Mind, const FScene& Now, FName Type);
	bool Research(FScene& Now);
	bool Work(FMind& Mind, const FScene& Now);
	FVector RallyFor(const FMind& Mind, const FScene& Now) const;
	bool Train(FMind& Mind, FScene& Now);
	/** Gives what piles up for what it lacks most, or sees that a Trading Post would pay. */
	bool Trade(FMind& Mind, const FScene& Now);
	bool Attack(FMind& Mind, const FScene& Now);
	/** Whether its first Citadel goes up or still can: with somebody to build it, room, and the price or mines that pay it. */
	bool GetsBase(const FMind& Mind, const FScene& Now) const;
	bool Repair(FMind& Mind, const FScene& Now);

	/** Sends the wave on to what is nearest of the enemy, or to search the map. */
	bool March(FMind& Mind, const FScene& Now, const FVector& From);
	/** Sends one unit on an errand, unless it was sent on the same one a moment ago. */
	bool Errand(FMind& Mind, const FScene& Now, UWarUnit& Unit, EWarOrder Kind, const FVector& At, UWarBody* Target) const;
	/** So much in stock that it does not wait for its soldiers to pay this. */
	bool IsRich(const FScene& Now, const FWarCost& Price) const;
	bool MaySend(const FMind& Mind, UWarUnit& Unit, UWarBody* Target) const;
	bool InWave(const FMind& Mind, const UWarUnit& Unit) const;
	/** Strength of the enemies it sees within Radius of At. */
	float Danger(const FScene& Now, const FVector& At, float Radius) const;
	/** Strength of the enemy buildings it knows of that shoot as far as At. */
	float Towers(const FMind& Mind, const FVector& At, float Margin) const;
	/** Whether the Hero may go there alone: no soldiers seen, and no towers seen or to be expected. */
	bool IsSafe(const FMind& Mind, const FScene& Now, const FVector& At) const;
	/** Whether a building may make or research it now, its price aside; false for null. */
	bool Offers(const FScene& Now, const UWarBuilding& Building, const struct FWarOffer* Offer) const;
	int32 OpenPlaces(const FScene& Now, const UWarMine& Mine) const;
	bool Send(const FScene& Now, const TArray<UWarUnit*>& Units, EWarOrder Kind, const FVector& At, UWarBody* Target = nullptr) const;
	bool Ask(const FScene& Now, FName Verb, UWarBody* Subject, FName What = NAME_None, const FVector& At = FVector::ZeroVector) const;

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	TMap<int32, FMind> Minds;
};
