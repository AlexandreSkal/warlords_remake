#include "Misc/AutomationTest.h"
#include "RTSSelectionRings.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSSelectionRingsTest, "Warlords.RTSSelection.Rings",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSSelectionRingsTest::RunTest(const FString&)
{
	using namespace RTSSelection;
	const FVector Centre(500, -300, 1000);
	const float Width = Cells * 5.f; // 5 cm per cell
	TArray<uint8> Field;
	Field.Init(77, Cells * Cells); // left over from the last frame
	TArray<uint16> Heights;
	Heights.Init(0, Cells * Cells);
	const auto At = [&](float X, float Y)
	{
		return int32(Field[(Cells / 2 + FMath::RoundToInt(Y / 5.f)) * Cells + Cells / 2 + FMath::RoundToInt(X / 5.f)]);
	};

	Stamp(Field, Heights, Centre, Width, {{Centre, 70.f}});
	TestNearlyEqual(TEXT("outline to the right"), float(At(70, 0)), 128.f, 12.f);
	TestNearlyEqual(TEXT("outline below"), float(At(0, 70)), 128.f, 12.f);
	TestTrue(TEXT("inside"), At(0, 0) > 200);
	TestEqual(TEXT("far away"), At(300, 0), 0);

	// A neighbour 100 cm away: its outline inside the first ring is gone.
	Stamp(Field, Heights, Centre, Width, {{Centre, 70.f}, {Centre + FVector(100, 0, 200), 70.f}});
	TestTrue(TEXT("no line across the neighbour"), At(70, 0) > 160 && At(30, 0) > 160);
	TestNearlyEqual(TEXT("outer outline stays"), float(At(170, 0)), 128.f, 12.f);

	// Each outline knows the height of the feet it belongs to.
	const auto HeightAt = [&](float X) { return (Heights[(Cells / 2) * Cells + Cells / 2 + FMath::RoundToInt(X / 5.f)] - 32768) / HeightSteps; };
	TestNearlyEqual(TEXT("level with the first unit"), HeightAt(-70), 0.f, 0.5f);
	TestNearlyEqual(TEXT("two metres higher under the second"), HeightAt(170), 200.f, 0.5f);

	// Units at and beyond the edge of the field.
	Stamp(Field, Heights, Centre, Width, {{Centre + FVector(Width / 2, Width / 2, 0), 70.f}, {Centre + FVector(1e6, 0, 0), 70.f}});
	TestEqual(TEXT("cleared"), At(0, 0), 0);
	Stamp(Field, Heights, Centre, Width, {});
	TestEqual(TEXT("nothing selected"), int32(Field[Cells * Cells - 1]), 0);

	TestEqual(TEXT("a man's ring follows his height"), RingOf(42.f, 88.f), 66.f);
	TestTrue(TEXT("a machine's ring shows around it"), RingOf(95.f, 95.f) > 100.f);
	return true;
}

#endif
