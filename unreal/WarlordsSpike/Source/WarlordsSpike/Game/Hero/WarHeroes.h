#pragma once

#include "CoreMinimal.h"
#include "Game/Hero/WarHero.h"
#include "GameFramework/SaveGame.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarHeroes.generated.h"

class AWarSide;
class UWarBody;
class UWarMatch;

/** The heroes of the player on this computer, by unit type. */
UCLASS()
class WARLORDSSPIKE_API UWarHeroSave : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY() TMap<FName, FWarHero> Heroes;
};

/** What the end of a match gave the hero. */
struct FWarReward
{
	int32 Experience = 0;
	int32 LevelBefore = 1;
	bool bWon = false;
	bool bFell = false;
};

/**
 * The hero the player keeps from match to match. He learns at the end of one,
 * by what his side did in it (content/mechanics/hero-experience.json), and is
 * saved. Those of the computer are made anew (WarComputerHero).
 */
UCLASS()
class WARLORDSSPIKE_API UWarHeroes : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Takes up the hero of a type for a side. He is read from Slot and saved there; without a name he is new and not saved. */
	void Open(int32 Side, FName Type, const FString& Slot);
	/** Reads the saved hero of a type without taking him up; false when there is none. */
	static bool Load(const FString& Slot, FName Type, FWarHero& Into);
	/** Where the hero of a race is saved: a race that borrows the hero of another keeps its own in a file of its own. */
	static FString SlotOf(const FString& Slot, FName Race);
	/** Changes what he keeps, and saves it. */
	void Change(TFunctionRef<void(FWarHero&)> How);
	int32 Side() const { return Number; }
	/** Null before Open. */
	const FWarHero* Own() const { return Type.IsNone() ? nullptr : &Hero; }
	const FWarUnitType& Base() const;
	FName Race() const;
	/** Null until his match has ended. */
	const FWarReward* Reward() const { return bRewarded ? &Given : nullptr; }

	/** The body he has in this match (FWarHero::Body). After Open. */
	void Wear(FName Body) { Hero.Body = Body; }
	bool Choose(FName What);
	bool Buy(EWarAttribute What);
	/** A spell or a point of skill of a sphere (WarMagic::Lessons says what he may have). */
	bool Study(FName What);
	bool Buy(EWarSkill What);
	bool BuyAbility(FName What);
	/** What the hero of a side has now (T731): kept when he is that of the player, and saved with him after the match. */
	void Keep(int32 Side, const FWarHeroItems& Items);
	/** Outside a match, for trying things out. */
	void Learn(int32 Experience);
	void Forget();

	/** Experience for a match that ends now, with Training and his fall. */
	int32 Worth(const AWarSide& Side, bool bWon) const;

	/** Cells from edge to edge of the map. */
	float Across = 0.f;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	struct FDeeds
	{
		int32 Kills = 0;     // units killed by the side
		int32 HeroKills = 0; // of these, by its hero
		int32 Heroes = 0;    // enemy heroes killed by the side
		bool bFell = false;
	};
	void Count(UWarBody& Killed, UWarBody* By);
	void End(const AWarSide& Side, bool bWon);
	void Save() const;

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	TMap<int32, FDeeds> Deeds;
	FWarHero Hero;
	FWarReward Given;
	FString Slot;
	FName Type;
	int32 Number = 0;
	bool bRewarded = false;
};
