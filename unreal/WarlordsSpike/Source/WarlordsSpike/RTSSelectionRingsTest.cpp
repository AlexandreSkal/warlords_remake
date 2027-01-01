#include "Misc/AutomationTest.h"
#include "Game/WarSide.h"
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
	TArray<FColor> Marks;
	Marks.Init(FColor::White, Cells * Cells);
	const auto At = [&](float X, float Y)
	{
		return int32(Field[(Cells / 2 + FMath::RoundToInt(Y / 5.f)) * Cells + Cells / 2 + FMath::RoundToInt(X / 5.f)]);
	};

	Stamp(Field, Heights, Marks, Centre, Width, {{Centre, 70.f}});
	TestNearlyEqual(TEXT("outline to the right"), float(At(70, 0)), 128.f, 12.f);
	TestNearlyEqual(TEXT("outline below"), float(At(0, 70)), 128.f, 12.f);
	TestTrue(TEXT("inside"), At(0, 0) > 200);
	TestEqual(TEXT("far away"), At(300, 0), 0);

	// A neighbour 100 cm away: its outline inside the first ring is gone.
	Stamp(Field, Heights, Marks, Centre, Width, {{Centre, 70.f}, {Centre + FVector(100, 0, 200), 70.f}});
	TestTrue(TEXT("no line across the neighbour"), At(70, 0) > 160 && At(30, 0) > 160);
	TestNearlyEqual(TEXT("outer outline stays"), float(At(170, 0)), 128.f, 12.f);

	// Each outline knows the height of the feet it belongs to.
	const auto HeightAt = [&](float X) { return (Heights[(Cells / 2) * Cells + Cells / 2 + FMath::RoundToInt(X / 5.f)] - 32768) / HeightSteps; };
	TestNearlyEqual(TEXT("level with the first unit"), HeightAt(-70), 0.f, 0.5f);
	TestNearlyEqual(TEXT("two metres higher under the second"), HeightAt(170), 200.f, 0.5f);

	// Units at and beyond the edge of the field.
	Stamp(Field, Heights, Marks, Centre, Width, {{Centre + FVector(Width / 2, Width / 2, 0), 70.f}, {Centre + FVector(1e6, 0, 0), 70.f}});
	TestEqual(TEXT("cleared"), At(0, 0), 0);
	Stamp(Field, Heights, Marks, Centre, Width, {});
	TestEqual(TEXT("nothing selected"), int32(Field[Cells * Cells - 1]), 0);

	// Two that are not selected: each has the colour of its side on its own half, and no ring (T722).
	Stamp(Field, Heights, Marks, Centre, Width, {{Centre, 70.f, FColor::Blue, false}, {Centre + FVector(100, 0, 0), 70.f, FColor::Red, false}, {Centre + FVector(0, 600, 0), 70.f}});
	const auto MarkAt = [&](float X, float Y = 0.f) { return Marks[(Cells / 2 + FMath::RoundToInt(Y / 5.f)) * Cells + Cells / 2 + FMath::RoundToInt(X / 5.f)]; };
	TestEqual(TEXT("no ring"), At(70, 0), 0);
	TestTrue(TEXT("its own colour"), MarkAt(0).B == 255 && MarkAt(0).R == 0 && MarkAt(0).A > 200);
	TestTrue(TEXT("the other's beside it"), MarkAt(100).R == 255 && MarkAt(100).B == 0);
	TestNearlyEqual(TEXT("with the outline in its alpha"), float(MarkAt(-70).A), 128.f, 12.f);
	TestTrue(TEXT("nobody, no mark"), MarkAt(500).A == 0 && MarkAt(0, 600).A == 0);
	TestTrue(TEXT("a ring without a colour"), At(0, 600) > 200);

	for (int32 Number = 1; Number <= 8; ++Number)
	{
		AWarSide* Side = NewObject<AWarSide>();
		Side->Number = Number;
		Side->Dress();
		TestTrue(FString::Printf(TEXT("the line of side %d is not dark"), Number), Bright(Side->Colour).GetLuminance() > 0.49f);
	}
	const FLinearColor Blue = Bright(FLinearColor(0.05f, 0.15f, 0.8f));
	TestTrue(TEXT("blue stays blue"), Blue.B > 1.5f * Blue.R && Blue.B > Blue.G);

	TestEqual(TEXT("a man's ring follows his height"), RingOf(42.f, 88.f), 66.f);
	TestTrue(TEXT("a machine's ring shows around it"), RingOf(95.f, 95.f) > 100.f);
	return true;
}

#endif
