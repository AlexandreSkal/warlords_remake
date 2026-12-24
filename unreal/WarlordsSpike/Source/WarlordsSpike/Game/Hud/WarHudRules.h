#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"

class UWarBody;
class UWarBuilding;
class UWarMatch;

/**
 * What the screen asks of the other systems, all in one place.
 *
 * FOR THE INTEGRATOR: until UWarBuildings (T254) and UWarEconomy (T258) are
 * merged, the .cpp answers from the sheets. Each function names the call that
 * replaces its body; nothing else in Hud/ has to change.
 */
namespace WarHudRules
{
	// UWarBuildings
	/** The highest level of a finished base of the side; 0 without one. */
	int32 BaseLevel(const UWarMatch& Match, int32 Side);
	/** Why the side cannot have this building anywhere, or an empty text. */
	FString WhyNotBuild(const UWarMatch& Match, int32 Side, FName Type);
	FString WhyNotPlace(const UWarMatch& Match, int32 Side, FName Type, const FVector& At, int32 Turns);
	/** Cells of a building along X, from its back to its front, and along Y. */
	FIntPoint Size(FName Type, int32 Turns);
	/** The nearest place on the grid of War::Cell for a building turned by quarter Turns. */
	FVector Snap(const UWarMatch& Match, FName Type, const FVector& At, int32 Turns);
	FString WhyNotTrain(const UWarMatch& Match, const UWarBuilding& At, FName Unit);
	FString WhyNotResearch(const UWarMatch& Match, const UWarBuilding& At, FName Research);
	FString WhyNotUpgrade(const UWarMatch& Match, const UWarBuilding& At);

	// UWarEconomy
	/** A hero, a general or a finished Citadel. */
	bool CanConvert(const UWarMatch& Match, const UWarBody& Body);
	/** How far a body is with converting, 0 to 1; below 0 when it does not. */
	float Converting(const UWarMatch& Match, const UWarBody& Body);
	/** Places for workers in a mine. */
	int32 MinePlaces(const UWarMatch& Match);
}
