#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/Info.h"
#include "WarGameMode.generated.h"

class UWarMatch;

/** Where a side begins, put on the map. */
UCLASS()
class WARLORDSSPIKE_API AWarStart : public AInfo
{
	GENERATED_BODY()

public:
	AWarStart();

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
 * begins with a hero, a builder and 300 of each resource (T248, 16).
 */
UCLASS()
class WARLORDSSPIKE_API AWarGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AWarGameMode();
	virtual void StartPlay() override;

	/** Puts a side on the map with what it begins with. */
	static void Found(UWarMatch& Match, int32 Side, const FVector& At, bool bComputer);
};
