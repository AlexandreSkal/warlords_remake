#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/Info.h"
#include "WarGameMode.generated.h"

class AWarSide;
class UWarMatch;
struct FWarHero;

/** Where a side begins, put on the map. */
UCLASS()
class WARLORDSSPIKE_API AWarStart : public AInfo
{
	GENERATED_BODY()

public:
	AWarStart();

	UPROPERTY(EditAnywhere, Category = "Match") int32 Side = 1;
	/** Whether the side begins with the towers of its race (content/mechanics/starting-towers.json). */
	UPROPERTY(EditAnywhere, Category = "Match") bool bTowers = true;
};

/** Where a mine stands, put on the map; the match puts the mine there when it starts. */
UCLASS()
class WARLORDSSPIKE_API AWarMineSpot : public AInfo
{
	GENERATED_BODY()

public:
	AWarMineSpot();

	UPROPERTY(EditAnywhere, Category = "Match") EWarResource Kind = EWarResource::Gold;
	UPROPERTY(EditAnywhere, Category = "Match") int32 Level = 1;
};

/**
 * The player is side 1, the computer side 2. The computer plays the Dwarves, the
 * player them or, with ?Race=humans, another race (T607). Each
 * begins with a hero, a builder, 300 of each resource and, unless the map says
 * no, three towers (T248, 16 and 28). `?Setup=20` gives both points for more
 * units (T729, Start/WarSetup).
 */
UCLASS()
class WARLORDSSPIKE_API AWarGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AWarGameMode();
	virtual void StartPlay() override;

	/** Puts a side on the map with what it begins with. The players come first: a computer without a Hero gets one made after theirs. */
	static void Found(UWarMatch& Match, int32 Side, const FVector& At, bool bComputer, const FWarHero* Hero = nullptr, FName Level = NAME_None, FName Race = NAME_None);
	/** Gives the side its finished towers, at random places around At where they fit. */
	static void PlaceTowers(UWarMatch& Match, int32 Side, const FVector& At);

private:
	/** Everybody stands: victory, the record and the clock begin. */
	void Start(const FString& Kind);
	/** The fog of war, before anybody could look at the enemy. */
	void Cover(bool bPlayer);
	/** Puts the computer sides on the map and starts the match. Level: of the computers that the options do not name one for. */
	void Open(FName Level);
	/** Opens the menu; what is chosen there loads its map. */
	void AskWhatToPlay();
	/** Some of every unit of the side's race, in rows ahead of At (T330). Returns their middle. */
	FVector Parade(UWarMatch& Match, int32 Side, const FVector& At, int32 Each) const;
	void FoundAt(const AWarStart& Place, bool bComputer, FName Level);

	/** From this side on the computer plays. */
	int32 FirstComputer = 2;
};
