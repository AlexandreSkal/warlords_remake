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
	/** What the side has learned (T726), in the order of WarBench::Researches. */
	TArray<FName> Known;

	int32 Count(FName Type) const;
	int32 Size() const;
	/** As it stands in the address of a map: "orcs_ogre.10_goblin.10_known.thump". */
	FString Text() const;
	/** False when the race cannot be read; units and researches that do not exist are left out. */
	static bool Read(const FString& Text, FWarArmy& Out);
};

/** An army of the bench kept under a name. */
struct FWarSavedArmy
{
	FString Name;
	/** As FWarArmy::Text writes it; read only when it is taken, so that a unit missing today is not lost from the file. */
	FString Text;
};

namespace WarBench
{
	/** The races of `first-units` in content/mechanics/starting-towers.json. */
	WARLORDSSPIKE_API TArray<FName> Races();
	/** "High Elves". */
	WARLORDSSPIKE_API FString RaceName(FName Race);
	/** All units of a race: its first two, its own and those it shares. By their id. */
	WARLORDSSPIKE_API TArray<FName> Units(FName Race);
	/** All researches the buildings of a race offer; none while it has no buildings. */
	WARLORDSSPIKE_API TArray<FName> Researches(FName Race);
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
	/** What the race of a side can learn. */
	const TArray<FName>& Lore(int32 Side) const { return Lores[Side - 1]; }
	bool Knows(int32 Side, FName Research) const { return Army(Side).Known.Contains(Research); }
	/** One more research with those it asks for, or one less with those that ask for it. It counts at once, also in the middle of a fight. */
	void Learn(int32 Side, FName Research, bool bKnown);
	/** All of them, or none. */
	void LearnAll(int32 Side, bool bKnown);
	/** Takes both armies away at once, from the map too, also in the middle of a fight. */
	void Clear();

	/** Armies kept under a name (T720). Any of them can stand on either side. */
	const TArray<FWarSavedArmy>& Saved() const { return Kept; }
	/** The saved army a side was taken from or saved as last; empty when there is none. */
	const FString& SavedAs(int32 Side) const { return Names[Side - 1]; }
	/** Whether the army is no longer as it was saved. */
	bool DiffersFromSaved(int32 Side) const;
	/** Keeps the army of a side, in place of one of the same name. Without a name it gets one from its units. News says what came of it. */
	bool Save(int32 Side, const FString& Name);
	/** Puts a saved army on a side, on the map at once. */
	bool Take(int32 Side, const FString& Name);
	/** The one after the army this side has now. */
	bool TakeNext(int32 Side);
	/** Drops the saved army this side was taken from; the units stay. */
	bool Forget(int32 Side);
	/** Where saved armies are kept. */
	FString SavedFile;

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
	/** Gives a side the researches of its army, and no others. */
	void Teach(int32 Side);
	void Taught(int32 Side);
	void Keep() const;
	bool ReadSaved();
	bool WriteSaved() const;
	int32 FindSaved(const FString& Name) const;
	/** "Orcs: 10 Ogre, 10 Goblin". */
	FString NameFor(const FWarArmy& Army) const;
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
	TArray<FName> Lores[2];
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
	TArray<FWarSavedArmy> Kept;
	FString Names[2];
	/** The file of saved armies is there but cannot be read: it is not written over. */
	bool bSavedBroken = false;
	double PlaceAfter = 0.0;
	double LookAfter = 0.0;
	FString Told;
};
