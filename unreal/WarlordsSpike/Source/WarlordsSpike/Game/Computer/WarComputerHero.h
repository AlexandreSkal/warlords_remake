#pragma once

#include "CoreMinimal.h"
#include "Game/Hero/WarHero.h"

/** The hero of a computer side, new in each match (content/mechanics/computer-hero.json). */
namespace WarComputerHero
{
	/** His level against players whose best hero has this one, 0 without players; Share: the part of it that the level of the computer gives. */
	WARLORDSSPIKE_API int32 Level(int32 Players, float Share, FRandomStream& Dice);
	/** Base is his sheet at level 1. */
	WARLORDSSPIKE_API FWarHero Make(const FWarUnitType& Base, FName Race, int32 Level, FRandomStream& Dice);
}
