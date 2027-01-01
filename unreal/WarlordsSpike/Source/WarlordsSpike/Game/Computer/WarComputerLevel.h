#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarComputerLevel.generated.h"

class AWarSide;

/** What a level gives a computer side (content/mechanics/computer-levels.json). As it is here: the rules of a player. */
struct FWarComputerLevel
{
	FName Id;
	/** Sets its prices; below 0 the skill of its hero does. */
	int32 Merchant = -1;
	/** Before the scale of mechanics/army-limit. */
	int32 Army = 0;
	/** Shares of 1. */
	float Research = 1.f;
	int32 BuildingCombat = 0;
	float ManaSeconds = 0.f;
	float Hero = 1.f;
	float Attack = 1.f;
	float Repairs = 1.f;
	/** What the winner's hero gets for it; below 0 mechanics/hero-experience says. */
	int32 Experience = -1;

	/** From the weakest to the strongest. */
	WARLORDSSPIKE_API static const TArray<FWarComputerLevel>& All();
	/** The level of a side; that of a player for one without, for a player and for null. */
	WARLORDSSPIKE_API static const FWarComputerLevel& Of(const AWarSide* Side);
	/** "Knight". */
	WARLORDSSPIKE_API FString Name() const;
};

/** Asks the player before the match how strong the computer shall be. */
UCLASS()
class WARLORDSSPIKE_API UWarLevelChoice : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** The screen shows the question until Answer; then Then goes on. bRemember keeps the answer for the next match. */
	void Ask(bool bRemember, TFunction<void(FName)> Then);
	bool IsAsking() const { return bool(Go); }
	/** An unknown level is no answer. */
	void Answer(FName Level);
	/** What was chosen the last time on this computer, else Knight. */
	FName Last() const { return Offered; }

private:
	TFunction<void(FName)> Go;
	FName Offered = TEXT("knight");
	bool bKeep = false;
};
