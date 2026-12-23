#pragma once

#include "CoreMinimal.h"

class AActor;
class UDirectionalLightComponent;

/**
 * A shadowless light that only units receive, from the camera's side, so the
 * face they show the player is readable at any turn and any hour.
 * Units take lighting channel 1 on top of the world's channel 0.
 */
namespace RTSUnitLight
{
	/** Let every mesh of the actor, gear included, receive the unit light. */
	void AddReceiver(AActor& Unit);
	UDirectionalLightComponent* Create(AActor& Owner, float Intensity);
	/** Over the player's left shoulder. */
	FRotator Direction(float CameraYaw);
}
