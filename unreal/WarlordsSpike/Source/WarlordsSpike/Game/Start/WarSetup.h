#pragma once

#include "CoreMinimal.h"

class UWarMatch;
class UWarUnit;
struct FRandomStream;
struct FWarArmy;

/** Units bought with set-up points before a match (T729, content/mechanics/setup-points.json). */
namespace WarSetup
{
	WARLORDSSPIKE_API int32 Most();
	/** What a player of this race can buy, the builder first. */
	WARLORDSSPIKE_API TArray<FName> Roster(FName Race);
	WARLORDSSPIKE_API int32 Price(FName Type);
	WARLORDSSPIKE_API int32 Spent(const FWarArmy& Army);
	/** Leaves out what its race cannot buy and, the last first, what the points do not pay. */
	WARLORDSSPIKE_API void Fit(FWarArmy& Army, int32 Points);
	/** What a computer buys. bHalf: the Squire spends half of its points. */
	WARLORDSSPIKE_API TArray<FName> Computer(FName Race, int32 Points, bool bHalf, FRandomStream& Dice);

	/**
	 * Puts units around a place, the first nearest to it: on ground one can walk to from there, clear of all
	 * bodies. Returns one for each type, null where there was no room.
	 */
	WARLORDSSPIKE_API TArray<UWarUnit*> PutAround(UWarMatch& Match, int32 Side, TConstArrayView<FName> Types, const FVector& Around);

	/**
	 * Gives a side that stands on the map what `?Setup=20` says and, for the player, `?SetupRetinue=1.3` (FWarVeteran::Id,
	 * members of the retinue of his hero, paid first) and `?SetupArmy=dwarves_dwarf-infantry.3`.
	 */
	WARLORDSSPIKE_API void Give(UWarMatch& Match, int32 Side, const FString& Options);
}
