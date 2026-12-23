#pragma once

#include "CoreMinimal.h"

class AActor;

/**
 * Posing the bones is what limits how many units fit in a frame (T146:
 * 17 of 30 ms with 300 idle units). Units are small on an RTS screen, so
 * they take a new pose every third frame. No blending in between: it cost
 * nearly as much as posing them every time.
 */
namespace RTSUnitAnimation
{
	inline constexpr int32 PoseEveryFrames = 3;
	void MakeCheap(AActor& Unit);
}
