#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarBench.generated.h"

class UWarMatch;
class UWarUnit;
enum class EWarFormation : uint8;

/** What a whole side of the bench is told to do. */
enum class EWarBenchOrder : uint8 { Attack, Stop, Back };

/** An army of the bench: a race and how many of each unit. */
struct WARLORDSSPIKE_API FWarArmy
{
	FName Race;
	/** In the order they were added. */
	TArray<TPair<FName, int32>> Troops;

	int32 Count(FName Type) const;
	int32 Size() const;
	/** As it stands in the address of a map: "orcs_ogre.10_goblin.10". */
	FString Text() const;
	/** False when the race cannot be read; units that do not exist are left out. */
	static bool Read(const FString& Text, FWarArmy& Out);
};

namespace WarBench
{
	/** The races of `first-units` in content/mechanics/starting-towers.json. */
	WARLORDSSPIKE_API TArray<FName> Races();
	/** "High Elves". */
	WARLORDSSPIKE_API FString RaceName(FName Race);
	/** All units of a race: its first two, its own and those it shares. By their id. */
	WARLORDSSPIKE_API TArray<FName> Units(FName Race);
}

/**
 * The test bench (T710): two armies put together by hand, face to face on any map,
 * that wait until they are told to fight. `?Bench=1`, with `?Army1=dwarves_dwarf-infantry.10`
 * and `?Army2=orcs_ogre.10_goblin.10` when a script chooses them; `?Shape1=TwoFlanks`
 * gives a side a formation. No bases, no
 * computer and no victory, so that the same fight can be placed again and again.
 * AWarScreen turns keys and buttons into calls, SWarScreen::BenchPanel draws.
 */
UCLASS()
class WARLORDSSPIKE_API UWarBench : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	static constexpr int32 MostUnits = 300; // of one side

	/** Whether these options of a map ask for the bench. */
	static bool Wanted(const FString& Options);

	/** Two sides and their armies. bRemember: with those of the last time, and keeps the changes for the next. */
	void Open(const FString& Options, bool bRemember);
	bool IsOn() const { return bOn; }

	/** Side: 1 or 2, here and below. */
	const FWarArmy& Army(int32 Side) const { return Armies[Side - 1]; }
	/** What the race of a side can choose from; those with a model of their own first. */
	const TArray<FName>& Roster(int32 Side) const { return Rosters[Side - 1]; }
	/** Whether a unit of a roster has a model of its own. */
	bool HasModel(FName Type) const { return Modelled.Contains(Type); }
	/** Another race begins with ten of its cheapest foot soldier. */
	void SetRace(int32 Side, FName Race);
	/** More or fewer of a unit. The armies stand anew a moment later, unless they were already sent. */
	void Change(int32 Side, FName Type, int32 By);
	void Empty(int32 Side);

	/** Metres between the first rows. Below about 25 they see each other and fight at once. */
	int32 Apart() const { return Metres; }
	void NextApart();

	/** Takes all units of both sides away and puts the armies on their places. Returns how many stand. */
	int32 Place();
	/** The same around another place, which is kept. */
	int32 PlaceAt(const FVector& NewMiddle);
	FVector Middle() const { return Centre; }

	/** Side 0: both. An attack goes on until no enemy is left or another order comes. */
	void Order(int32 Side, EWarBenchOrder What);
	bool IsAttacking(int32 Side) const { return bAttacking[Side - 1]; }
	TArray<UWarUnit*> Alive(int32 Side) const;
	/** Whether the armies were changed after the fight began, so they wait for Place. */
	bool IsWaiting() const { return bChanged && bSent; }
	/** What became of the last wish. */
	const FString& News() const { return Told; }

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	struct FStand
	{
		FName Type;
		int32 Side = 1;
		FVector At = FVector::ZeroVector;
	};

	void Step();
	void Touch();
	void Keep() const;
	/** Where everybody would stand around a place, side 1 at the left of the screen. */
	TArray<FStand> Stands(const FVector& Around) const;
	/** Moves a place onto ground that can be walked on; false when there is none. */
	bool ToGround(FVector& At) const;
	/** The share of the armies, 0 to 1, that has room around a place, with a straight way from one to the other. */
	float Room(const FVector& Around) const;
	/** The nearest place to the middle of the map with room for all. */
	FVector FindRoom() const;

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	FWarArmy Armies[2];
	/** As the units of each side stood last, so that they are placed in it again. */
	EWarFormation Shapes[2] = {};
	TArray<FName> Rosters[2];
	TSet<FName> Modelled;
	/** The middle of each block, where Back leads. */
	FVector Homes[2] = {FVector::ZeroVector, FVector::ZeroVector};
	bool bAttacking[2] = {false, false};
	FVector Centre = FVector::ZeroVector;
	/** The player chose the place. */
	bool bChosen = false;
	int32 Metres = 40;
	bool bOn = false;
	bool bKeeps = false;
	bool bChanged = false;
	/** Somebody was given an order since they were placed. */
	bool bSent = false;
	double PlaceAfter = 0.0;
	double LookAfter = 0.0;
	FString Told;
};
