#include "Components/DirectionalLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "RTSLook.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSLookFileTest, "Warlords.RTSLook.File",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSLookFileTest::RunTest(const FString&)
{
	FString Json, Error;
	TArray<FRTSLook> Looks;
	TestTrue(TEXT("looks.json is there"), FFileHelper::LoadFileToString(Json, *RTSLook::File()));
	TestTrue(TEXT("looks.json is right: ") + Error, RTSLook::Parse(Json, Looks, Error));
	if (TestTrue(TEXT("has looks"), Looks.Num() > 0))
	{
		TestTrue(TEXT("a grade value is used"), Looks[0].Grade.bOverride_ColorSaturation);
		TestTrue(TEXT("and read"), Looks[0].Grade.ColorSaturation.X < 1.0);
		TestFalse(TEXT("what is not named stays off"), Looks[0].Grade.bOverride_BloomIntensity);
		TestTrue(TEXT("sun shines down"), Looks[0].Sun.Pitch < 0.0);
	}

	const FString Bad = Json.Replace(TEXT("ColorSaturation"), TEXT("ColourSaturation"));
	TestFalse(TEXT("a misspelt setting is refused"), RTSLook::Parse(Bad, Looks, Error));
	TestTrue(TEXT("and named"), Error.Contains(TEXT("ColourSaturation")));
	TestFalse(TEXT("no JSON"), RTSLook::Parse(TEXT("looks"), Looks, Error));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSLookSwitchTest, "Warlords.RTSLook.Switch",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSLookSwitchTest::RunTest(const FString&)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	const FRotator Before(-40.0, -113.0, 0.0);
	ADirectionalLight* Sun = World->SpawnActor<ADirectionalLight>();
	Sun->GetLightComponent()->SetMobility(EComponentMobility::Movable);
	Sun->SetActorRotation(Before);
	Sun->GetLightComponent()->SetIntensity(7.5f);

	URTSLookSwitch* Switch = World->GetSubsystem<URTSLookSwitch>();
	if (TestNotNull(TEXT("switch"), Switch))
	{
		Switch->Next();
		TestEqual(TEXT("first look"), Switch->GetCurrent(), 1);
		TestFalse(TEXT("the sun moved"), Sun->GetActorRotation().Equals(Before, 1.0));
		TActorIterator<APostProcessVolume> Volume(World);
		TestTrue(TEXT("graded"), Volume && Volume->bEnabled);

		Switch->Show(999);
		TestEqual(TEXT("past the last is the level"), Switch->GetCurrent(), 0);
		TestTrue(TEXT("sun back"), Sun->GetActorRotation().Equals(Before, 0.01));
		TestEqual(TEXT("as bright as before"), Sun->GetLightComponent()->Intensity, 7.5f);
		TestFalse(TEXT("no grade"), Volume && Volume->bEnabled);
	}
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

#endif
