#pragma once

#include "CoreMinimal.h"

/** Pure camera maths, kept apart from the component so tests need no world. */
namespace RTSCamera
{
	/** Distance at which a camera with this horizontal FOV sees Width across its centre. */
	WARLORDSSPIKE_API float DistanceForWidth(float Width, float HorizontalFov);
	/** The next multiple of Step from Yaw in Direction (+1 or -1), in [-180, 180). */
	WARLORDSSPIKE_API float StepYaw(float Yaw, float Step, int32 Direction);
	/** Camera position that keeps Focus at the centre of the picture. */
	WARLORDSSPIKE_API FVector LocationFor(const FVector& Focus, float Pitch, float Yaw, float Distance);
}
