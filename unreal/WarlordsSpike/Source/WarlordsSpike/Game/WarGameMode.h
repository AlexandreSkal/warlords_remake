#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/Info.h"
#include "WarGameMode.generated.h"

class AWarSide;
class UWarBody;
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

/**
 * A unit or a finished building that a side has from the beginning, put on the
 * map. A map with these and no AWarStart shows them and no more: nobody to beat.
 */
UCLASS()
class WARLORDSSPIKE_API AWarPlaced : public AInfo
{
	GENERATED_BODY()

public:
	AWarPlaced();

	/** Its id in content/balance/units or buildings. */
	UPROPERTY(EditAnywhere, Category = "Match") FName Type;
	UPROPERTY(EditAnywhere, Category = "Match") int32 Side = 1;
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
 * Dwarves against Dwarves: the player is side 1, the computer side 2. Each
 * begins with a hero, a builder, 300 of each resource and, unless the map says
 * no, three towers (T248, 16 and 28).
 */
UCLASS()
class WARLORDSSPIKE_API AWarGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AWarGameMode();
	virtual void StartPlay() override;

	/** Puts a side on the map with what it begins with. The players come first: a computer without a Hero gets one made after theirs. */
	static void Found(UWarMatch& Match, int32 Side, const FVector& At, bool bComputer, const FWarHero* Hero = nullptr);
	/** Puts one unit or finished building there; the side comes with the first. */
	static UWarBody* Place(UWarMatch& Match, FName Type, int32 Side, const FVector& At, float Yaw);
	/** Gives the side its finished towers, at random places around At where they fit. */
	static void PlaceTowers(UWarMatch& Match, int32 Side, const FVector& At);
};
