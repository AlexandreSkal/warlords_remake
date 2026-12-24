#include "RTSCameraMath.h"

namespace RTSCamera
{
	float DistanceForWidth(float Width, float HorizontalFov)
	{
		return Width / (2.f * FMath::Tan(FMath::DegreesToRadians(HorizontalFov / 2.f)));
	}

	float StepYaw(float Yaw, float Step, int32 Direction)
	{
		// The small slack keeps a yaw that is already on a stop from staying there.
		const float Stops = Yaw / Step;
		const float Next = Direction > 0 ? FMath::FloorToFloat(Stops + 0.01f) + 1.f : FMath::CeilToFloat(Stops - 0.01f) - 1.f;
		const float Turned = FRotator::NormalizeAxis(Next * Step);
		return Turned >= 180.f ? Turned - 360.f : Turned;
	}

	FVector LocationFor(const FVector& Focus, float Pitch, float Yaw, float Distance)
	{
		return Focus - FRotator(Pitch, Yaw, 0.f).Vector() * Distance;
	}
}
