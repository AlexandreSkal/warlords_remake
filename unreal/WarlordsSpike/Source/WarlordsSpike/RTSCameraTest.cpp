#include "Misc/AutomationTest.h"
#include "RTSCameraMath.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSCameraMathTest, "Warlords.RTSCamera.Math",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSCameraMathTest::RunTest(const FString&)
{
	using namespace RTSCamera;
	// Zoom is the width seen at the focus, so it must not change with the FOV.
	TestEqual(TEXT("90 degrees: half the width"), DistanceForWidth(3000.f, 90.f), 1500.f, 0.1f);
	for (const float Fov : {30.f, 54.f, 70.f})
	{
		const float Seen = 2.f * DistanceForWidth(3000.f, Fov) * FMath::Tan(FMath::DegreesToRadians(Fov / 2.f));
		TestEqual(TEXT("width seen"), Seen, 3000.f, 0.1f);
	}

	TestEqual(TEXT("step right"), StepYaw(135.f, 45.f, 1), -180.f, 0.01f);
	TestEqual(TEXT("step left"), StepYaw(135.f, 45.f, -1), 90.f, 0.01f);
	TestEqual(TEXT("off grid goes to the next stop"), StepYaw(100.f, 45.f, 1), 135.f, 0.01f);
	TestEqual(TEXT("off grid, left"), StepYaw(100.f, 45.f, -1), 90.f, 0.01f);
	float Yaw = 135.f;
	for (int32 i = 0; i < 8; ++i) { Yaw = StepYaw(Yaw, 45.f, 1); }
	TestEqual(TEXT("eight steps are a full turn"), Yaw, 135.f, 0.01f);

	const FVector Focus(100.f, 200.f, 300.f);
	for (const float Turn : {0.f, 135.f, -90.f})
	{
		const FVector Camera = LocationFor(Focus, -38.f, Turn, 2000.f);
		TestTrue(TEXT("above the focus"), Camera.Z > Focus.Z);
		TestEqual(TEXT("distance"), static_cast<float>(FVector::Dist(Camera, Focus)), 2000.f, 0.5f);
		const FVector Back = Camera + FRotator(-38.f, Turn, 0.f).Vector() * 2000.f;
		TestTrue(TEXT("looks at the focus"), Back.Equals(Focus, 0.5f));
	}
	return true;
}

#endif
