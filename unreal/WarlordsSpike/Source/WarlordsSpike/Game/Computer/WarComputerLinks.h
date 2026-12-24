#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"

// The other systems are built at the same time as this one (T254, T255, T258).
// When the last is in, drop these lines and the stand-ins they switch.
#define WAR_HAS_ECONOMY __has_include("Game/Economy/WarEconomy.h")
#define WAR_HAS_BUILDINGS __has_include("Game/Buildings/WarBuildings.h")
#define WAR_HAS_COMBAT __has_include("Game/Combat/WarCombat.h")

class AWarSide;
class UWarBody;
class UWarBuilding;
class UWarMine;
class UWarUnit;

/**
 * All that the computer side and the start of a match ask of the systems for
 * mines, buildings and combat, in one place. While one of them is not in the
 * project yet, a plain answer stands in for it.
 */
namespace WarLinks
{
	// Economy
	void PlaceMine(UWorld& World, EWarResource Kind, int32 Level, const FVector& At);
	bool Converts(const UWarUnit& Unit);
	/** Places Unit would take in the mine; 0 when it cannot work there. */
	int32 PlacesFor(const UWarUnit& Unit, const UWarMine& Mine);
	int32 PlacesOfMine(const UWorld& World);

	// Buildings
	FVector Snap(const UWorld& World, FName Type, const FVector& At);
	/** Empty when the side may put it there and can pay for it. */
	FString WhyNotPlace(const UWorld& World, const AWarSide& Side, FName Type, const FVector& At);
	int32 BaseLevel(const UWorld& World, int32 Side);
	/** False while it is inside a building. */
	bool IsOnMap(const UWarBody& Body);

	// Combat
	/** What one such unit or building is worth in a fight; a Dwarf Infantry is 1. */
	float Strength(FName Type);
}
