#pragma once

#include "CoreMinimal.h"

class UWarMatch;

/**
 * Big armies on an open field, to see and to time many units and many sides
 * (T279): L_Field?Battle=500?Armies=2. No bases; every soldier goes for the
 * nearest enemy until one army is left. Small even fights to compare units are
 * the arena's (Game/Arena).
 */
namespace WarBigBattle
{
	constexpr int32 MostArmies = 8;
	constexpr int32 MostUnits = 1000; // of one army

	/** Puts Armies armies of Count units each around Middle, face to face, and keeps them at the enemy. Returns how many units stand. */
	WARLORDSSPIKE_API int32 SetUp(UWarMatch& Match, int32 Count, int32 Armies, const FVector& Middle);
	/** Whoever has nothing to do goes for the nearest enemy. Side: only of this one; 0: of all. */
	WARLORDSSPIKE_API void SendIdle(UWarMatch& Match, int32 Side = 0);
}
