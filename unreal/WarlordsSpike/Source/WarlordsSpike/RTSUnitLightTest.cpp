#include "Components/DirectionalLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Actor.h"
#include "Misc/AutomationTest.h"
#include "RTSUnitLight.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitLightTest, "Warlords.RTSCamera.UnitLight",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitLightTest::RunTest(const FString&)
{
	AActor* Unit = NewObject<AActor>(GetTransientPackage());
	UStaticMeshComponent* Body = NewObject<UStaticMeshComponent>(Unit);
	UStaticMeshComponent* Axe = NewObject<UStaticMeshComponent>(Unit);
	RTSUnitLight::AddReceiver(*Unit);
	for (const UStaticMeshComponent* Mesh : {Body, Axe})
	{
		TestTrue(TEXT("keeps the sun"), Mesh->LightingChannels.bChannel0);
		TestTrue(TEXT("gets the unit light"), Mesh->LightingChannels.bChannel1);
	}

	const UDirectionalLightComponent* Light = RTSUnitLight::Create(*Unit, 3.f);
	if (TestNotNull(TEXT("light"), Light))
	{
		TestFalse(TEXT("does not light the world"), Light->LightingChannels.bChannel0);
		TestTrue(TEXT("lights units"), Light->LightingChannels.bChannel1);
		TestFalse(TEXT("casts no shadow"), Light->CastShadows);
		TestFalse(TEXT("is not the sun"), Light->IsUsedAsAtmosphereSunLight());
	}

	for (const float Yaw : {0.f, 135.f, -90.f})
	{
		const FVector Ray = RTSUnitLight::Direction(Yaw).Vector();
		TestTrue(TEXT("shines away from the camera"), (Ray | FRotator(0.f, Yaw, 0.f).Vector()) > 0.6f);
		TestTrue(TEXT("comes from above"), Ray.Z < -0.2f);
	}
	return true;
}

#endif
