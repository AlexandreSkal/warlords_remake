#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"

class AWarSide;
class UWarBody;
class UWarBuilding;
class UWarMine;
class UWarUnit;

/**
 * All that the computer side and the start of a match ask of the systems for
 * mines, buildings and combat, in one place.
 */
namespace WarLinks
{
	// Economy
	void PlaceMine(UWorld& World, EWarResource Kind, int32 Level, const FVector& At);
	bool Converts(const UWarUnit& Unit);
	/** Places Unit would take in the mine; 0 when it cannot work there. */
	int32 PlacesFor(const UWarUnit& Unit, const UWarMine& Mine);
	int32 PlacesOfMine(const UWorld& World);

	/** The building this race trades in without a research; None when there is none. */
	FName PostOf(FName Race);
	bool Trades(const UWarBuilding& Building);
	/** Percent of what is given. */
	int32 TradeRate(const UWorld& World, int32 Side);

	// Buildings
	FVector Snap(const UWorld& World, FName Type, const FVector& At);
	/** Empty when the side may put it there and can pay for it. */
	FString WhyNotPlace(const UWorld& World, const AWarSide& Side, FName Type, const FVector& At);
	int32 BaseLevel(const UWorld& World, int32 Side);
	/** What the side pays for something that costs Sheet. */
	FWarCost Price(const UWorld& World, const AWarSide& Side, const FWarCost& Sheet, FName What = NAME_None);
	/** Empty when the building may research it now and the side can pay. */
	FString WhyNotResearch(const UWarBuilding& Building, FName What);
	/** Whether a way leads the unit to At; true in a world without a nav mesh. */
	bool Reaches(const UWarUnit& Unit, const FVector& At);
	/** False while it is inside a building. */
	bool IsOnMap(const UWarBody& Body);

	// Combat
	/** What one such unit or building is worth in a fight; a Dwarf Infantry is 1. */
	float Strength(FName Type);
	/** How far a building shoots, in cm; 0 when it does not. */
	float Shoots(const UWarBuilding& Building);
}
