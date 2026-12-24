#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarArena.generated.h"

class UWarBody;
class UWarMatch;

/** Some of one kind on one side of a battle. */
struct FWarBattleLine
{
	int32 Side = 1;
	FName Type;
	int32 Count = 1;
	float Out = 0.f;     // cm from the middle
	bool bGoes = true;   // walks to the enemy when the fight begins
};

/** A battle to test the balance (content/mechanics/test-battles.json). */
struct FWarBattle
{
	FName Id;
	FString Name;
	float Seconds = 0.f; // then it is over without a winner
	TArray<FWarBattleLine> Lines;
	TArray<TPair<int32, FName>> Known;
};

/** How a side stands: now, and when it was set up. */
struct FWarStanding
{
	int32 Left = 0, Had = 0;
	/** Price of what is left, by its hits; all resources count alike. */
	float Worth = 0.f, Cost = 0.f;
	float Share() const { return Cost > 0.f ? Worth / Cost : 0.f; }
};

/** Sets up the test battles in the running match and says who wins. It never works by itself. */
UCLASS()
class WARLORDSSPIKE_API UWarArena : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	static const TArray<FWarBattle>& Battles();
	static int32 Find(FName Id);

	/** Takes everything off the map and puts up a battle; it waits for Fight. */
	void SetUp(int32 Index);
	/** Sends those who go to the enemy; of one side, or 0 for both. The clock starts. */
	void Fight(int32 Side = 0);
	/** The battle that stands there; INDEX_NONE before the first. */
	int32 Now() const { return Battle; }
	bool IsFighting() const { return bFighting; }
	bool IsOver() const { return bOver; }
	/** 1 or 2; 0 when time ran out, both fell, or it goes on. */
	int32 Winner() const { return Won; }
	/** Seconds it took, or has taken until now. */
	float Took() const;
	FWarStanding Standing(int32 Side) const;
	/** Fights of a battle that ended so since the map was opened: 0 without a winner, or the side. */
	int32 Count(int32 Index, int32 Winner) const;

	/** From side 1 to side 2: to the right of the screen. */
	static FVector Right();

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	void Judge();

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	TArray<TWeakObjectPtr<UWarBody>> Fighters[2];
	TArray<TWeakObjectPtr<UWarBody>> Goers;
	float Costs[2] = {};
	TMap<TPair<int32, int32>, int32> Counts;
	int32 Battle = INDEX_NONE;
	int32 Won = 0;
	double Began = 0.0, Ended = 0.0;
	bool bFighting = false, bOver = false;
};
