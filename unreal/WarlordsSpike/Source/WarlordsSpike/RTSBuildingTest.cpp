#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/AutomationTest.h"
#include "RTSBuilding.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSBuildingTest, "Warlords.RTSBuilding.Work",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSBuildingTest::RunTest(const FString&)
{
	ARTSBuilding* House = NewObject<ARTSBuilding>(GetTransientPackage());
	House->Finished = NewObject<UStaticMesh>(House);
	House->Site = NewObject<UStaticMesh>(House);
	House->BuildSeconds = 10.f;
	const UStaticMeshComponent* Body = House->FindComponentByClass<UStaticMeshComponent>();

	House->SetProgress(1.f);
	TestTrue(TEXT("finished: shows the house"), Body->GetStaticMesh() == House->Finished);
	House->Work(1.f);
	TestEqual(TEXT("nothing happens without work"), House->Progress, 1.f);

	House->ToggleBuilding();
	TestEqual(TEXT("a finished house starts again from the ground"), House->Progress, 0.f);
	TestTrue(TEXT("shows the site"), Body->GetStaticMesh() == House->Site);
	House->Work(3.f);
	TestEqual(TEXT("3 of 10 seconds"), House->Progress, 0.3f, 0.001f);
	TestEqual(TEXT("the material knows"), Body->GetCustomPrimitiveData().Data[0], 0.3f, 0.001f);

	House->ToggleBuilding();
	House->Work(3.f);
	TestEqual(TEXT("the work can stop"), House->Progress, 0.3f, 0.001f);
	House->ToggleBuilding();
	House->Work(20.f);
	TestEqual(TEXT("it ends at 1"), House->Progress, 1.f);
	TestFalse(TEXT("and the builders are free"), House->bBuilding);
	TestTrue(TEXT("shows the house again"), Body->GetStaticMesh() == House->Finished);
	House->SetProgress(-1.f);
	TestEqual(TEXT("never below the ground"), House->Progress, 0.f);
	return true;
}

#endif
