#pragma once

#include "CoreMinimal.h"
#include "Game/WarBody.h"
#include "WarMine.generated.h"

/** A source of one resource. It has no sheet; its level gives its numbers. UWarEconomy runs it. */
UCLASS(ClassGroup = Warlords)
class WARLORDSSPIKE_API UWarMine : public UWarBody
{
	GENERATED_BODY()

public:
	/** Before it is registered. */
	void SetupMine(EWarResource InKind, int32 InLevel, int32 InSide = War::Neutral);

	UPROPERTY(Replicated) EWarResource Kind = EWarResource::Gold;
	UPROPERTY(Replicated) int32 Level = 1;
	/** Left to dig; at 0 the mine is dry. */
	UPROPERTY(Replicated) int32 Stock = 0;
	/** Places taken by the workers inside. */
	UPROPERTY(Replicated) int32 Workers = 0;
	/** Seconds until a razed mine stands again; 0 when it stands. */
	UPROPERTY(Replicated) float Ruined = 0.f;
};
