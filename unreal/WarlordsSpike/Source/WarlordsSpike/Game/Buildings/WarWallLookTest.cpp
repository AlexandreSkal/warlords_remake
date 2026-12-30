#include "Game/Buildings/WarWallLook.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingLook.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Buildings/WarBuildingsTest.h"
#include "Game/Buildings/WarRuins.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	const FName Stone(TEXT("wall")), Wood(TEXT("rampart"));

	/** How often each piece is seen on it: Post, Steps, ... */
	TMap<FString, int32> Seen(const UWarBuilding& Piece)
	{
		TMap<FString, int32> Made;
		Piece.GetOwner()->ForEachComponent<UStaticMeshComponent>(false, [&](UStaticMeshComponent* Each)
		{
			++Made.FindOrAdd(Each->GetStaticMesh()->GetName().Replace(TEXT("SM_Stone"), TEXT("")).Replace(TEXT("SM_Wood"), TEXT("")).Replace(TEXT("SM_Bone"), TEXT("")));
		});
		return Made;
	}

	/** Where the pieces of that name reach to, from the middle of the building. */
	FBox Reach(const UWarBuilding& Piece, const TCHAR* Name)
	{
		FBox Box(ForceInit);
		Piece.GetOwner()->ForEachComponent<UStaticMeshComponent>(false, [&](UStaticMeshComponent* Each)
		{
			if (Each->GetStaticMesh()->GetName().EndsWith(Name)) { Box += Each->Bounds.GetBox().ShiftBy(-Piece.Place()); }
		});
		return Box;
	}
}

WAR_TEST(FWarWallModelsTest, "Buildings.Walls.Models")
bool FWarWallModelsTest::RunTest(const FString&)
{
	if (!WarWallLook::Mesh(FWarBuildingPlan::Of(Stone), TEXT("Post")))
	{
		AddWarning(TEXT("no models of the walls in Content: run scripts/ue/import_walls.py"));
		return true;
	}
	FWarTestWorld Test;
	UWarBuildings* Buildings = Test.World->GetSubsystem<UWarBuildings>();
	const auto Put = [&](FName Type, double X, double Y, int32 Turns = 0, bool bFinished = true) { return Buildings->SpawnBuilding(Type, 1, FVector(X, Y, 0.0) * UWarWalls::Step(), Turns, bFinished); };
	using FSeen = TMap<FString, int32>;
	const auto Is = [&](const TCHAR* What, const UWarBuilding& Piece, const FSeen& Wanted)
	{
		const FSeen Now = Seen(Piece);
		FString Told;
		for (const auto& Each : Now) { Told += FString::Printf(TEXT(" %s %d"), *Each.Key, Each.Value); }
		TestTrue(FString::Printf(TEXT("%s:%s"), What, *Told), Now.OrderIndependentCompareEqual(Wanted));
	};

	UWarBuilding *First = Put(Stone, 0, 0), *Second = Put(Stone, 1, 0), *Third = Put(Stone, 2, 0);
	Is(TEXT("the end of a wall has steps to its section and merlons to the three other sides"), *First, {{TEXT("Post"), 1}, {TEXT("Steps"), 1}, {TEXT("Merlon"), 3}});
	Is(TEXT("a section"), *Second, {{TEXT("Section"), 1}});
	TestTrue(TEXT("the steps go up from the section"), Reach(*First, TEXT("Steps")).Min.X > 80.0 && Reach(*Third, TEXT("Steps")).Max.X < -80.0);
	const FBox Along = Reach(*Second, TEXT("Section"));
	TestTrue(FString::Printf(TEXT("a section lies along its wall: %s"), *Along.GetSize().ToString()), Along.GetSize().X >= UWarWalls::Step() && Along.GetSize().Y < UWarWalls::Step() * 0.95);

	UWarBuilding *Site = Put(Stone, 3, 0, 0, false);
	Is(TEXT("beside a piece on which they work the old end has no merlon and no steps up from it"), *Third, {{TEXT("Section"), 1}});
	Is(TEXT("a site shows the work"), *Site, {{TEXT("PostSite"), 1}});
	Site->Built = 0.4f;
	Site->Show();
	Site->GetOwner()->ForEachComponent<UStaticMeshComponent>(false, [&](UStaticMeshComponent* Each) { TestEqual(TEXT("as far as it is"), Each->GetCustomPrimitiveData().Data[0], 0.4f); });
	Site->Built = 1.f;
	Site->Show();
	Is(TEXT("and has all when it stands"), *Site, {{TEXT("Post"), 1}, {TEXT("Steps"), 1}, {TEXT("Merlon"), 3}});

	UWarBuilding *Low = Put(Stone, 0, 10), *Middle = Put(Stone, 1, 11), *High = Put(Stone, 2, 12);
	Is(TEXT("a wall aslant begins in the block"), *Low, {{TEXT("Post"), 1}, {TEXT("Stub"), 1}, {TEXT("Merlon"), 4}});
	Is(TEXT("its section is longer"), *Middle, {{TEXT("Aslant"), 1}});
	TestTrue(TEXT("on the way to its neighbour"), Reach(*Low, TEXT("Stub")).GetCenter().X > 50.0 && Reach(*Low, TEXT("Stub")).GetCenter().Y > 50.0
		&& Reach(*High, TEXT("Stub")).GetCenter().X < -50.0 && Reach(*High, TEXT("Stub")).GetCenter().Y < -50.0);

	UWarBuilding *Left = Put(Stone, 0, 20), *Gate = Put(TEXT("wall-gate"), 1.5, 20, 2);
	Is(TEXT("a fire burns beside a gate"), *Left, {{TEXT("Post"), 1}, {TEXT("Merlon"), 3}, {TEXT("Brazier"), 1}, {TEXT("Fire"), 1}});
	Is(TEXT("which has two leaves"), *Gate, {{TEXT("Gate"), 1}, {TEXT("Leaf"), 2}});
	const FBox Open = Reach(*Gate, TEXT("Leaf"));
	Gate->bLocked = true;
	Gate->Show();
	const FBox Shut = Reach(*Gate, TEXT("Leaf"));
	TestTrue(FString::Printf(TEXT("they swing: open %s, shut %s"), *Open.GetSize().ToString(), *Shut.GetSize().ToString()), Open.GetSize().Y > 130.0 && Shut.GetSize().Y < 40.0 && Shut.GetSize().X > 300.0);
	TestTrue(TEXT("shut, they fill the gate"), FMath::Abs(Shut.GetCenter().X) < 5.0);

	Is(TEXT("wood has its own"), *Put(Wood, 20, 0), {{TEXT("Post"), 1}});
	Put(Wood, 21, 0);
	Is(TEXT("a wall aslant to nothing stands for itself"), *Put(Stone, 30.25, 0.25, 1), {{TEXT("Post"), 1}, {TEXT("Merlon"), 4}});

	// The wall of the evil races (T692): its blocks are whole on every side, so there are no merlons, steps or fires.
	const FName Bone(TEXT("orc-wall"));
	if (!WarWallLook::Mesh(FWarBuildingPlan::Of(Bone), TEXT("Post")))
	{
		AddWarning(TEXT("no models of the bone wall in Content: run scripts/ue/import_walls.py Bone"));
	}
	else
	{
		TestTrue(TEXT("the bone wall has models of its own"), WarWallLook::Mesh(FWarBuildingPlan::Of(Bone), TEXT("Post")) != WarWallLook::Mesh(FWarBuildingPlan::Of(Stone), TEXT("Post")));
		UWarBuilding *Skulls = Put(Bone, 40, 0), *Ribs = Put(Bone, 41, 0), *Horns = Put(Bone, 42, 0);
		Is(TEXT("a block of bones"), *Skulls, {{TEXT("Post"), 1}});
		Is(TEXT("a section of bones"), *Ribs, {{TEXT("Section"), 1}});
		TestTrue(TEXT("lies along its wall"), Reach(*Ribs, TEXT("Section")).GetSize().X >= UWarWalls::Step() * 0.99);
		UWarBuilding* Maw = Put(TEXT("orc-wall-gate"), 43.5, 0, 2);
		Is(TEXT("a gate of bones has its two leaves"), *Maw, {{TEXT("Gate"), 1}, {TEXT("Leaf"), 2}});
		Is(TEXT("and no fire beside it"), *Horns, {{TEXT("Post"), 1}});
		Is(TEXT("a site of bones"), *Put(Bone, 40, 5, 0, false), {{TEXT("PostSite"), 1}});
		Is(TEXT("aslant it begins in the block"), *Put(Bone, 40, 10), {{TEXT("Post"), 1}});
		Put(Bone, 41, 11);
		UWarBuilding* Aslant = Put(Bone, 42, 12);
		Is(TEXT("with its stub"), *Aslant, {{TEXT("Post"), 1}, {TEXT("Stub"), 1}});
		TestTrue(TEXT("each leaves its own ruin"), WarWallLook::Rubble(FWarBuildingPlan::Of(Bone)) && WarWallLook::Rubble(FWarBuildingPlan::Of(TEXT("orc-wall-gate"))));
	}

	AActor* Ghost = WarBuildingLook::Ghost(*Second->GetOwner(), Stone, FLinearColor::Gray, 1.f);
	TestTrue(TEXT("in the fog a section stays one"), Cast<AWarPlainBuilding>(Ghost)->Look() == Cast<AWarPlainBuilding>(Second->GetOwner())->Look() && Cast<AWarPlainBuilding>(Ghost)->HasModel());

	Second->Hurt(Second->Hits, nullptr);
	bool bRuins = false;
	for (TActorIterator<AWarRuins> It(Test.World); It; ++It)
	{
		It->ForEachComponent<UStaticMeshComponent>(false, [&](UStaticMeshComponent* Each) { bRuins |= Each->GetStaticMesh() == WarWallLook::Rubble(FWarBuildingPlan::Of(Stone)); });
	}
	TestTrue(TEXT("it leaves its own stones"), bRuins);
	Is(TEXT("and the end beside the gap closes"), *First, {{TEXT("Post"), 1}, {TEXT("Merlon"), 4}});
	return true;
}

#endif
