#include "Game/Buildings/WarWallLook.h"

#include "Engine/StaticMesh.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/WarCatalog.h"
#include "UObject/StrongObjectPtr.h"

namespace
{
	constexpr float Swing = 82.f; // degrees of an open leaf
	constexpr float HingeAhead = 35.f; // cm of the art, before the middle of the gate
	const FName WoodenWall(TEXT("wood"));
}

UStaticMesh* WarWallLook::Mesh(const FWarBuildingPlan& Plan, const TCHAR* Piece)
{
	static TMap<FString, TStrongObjectPtr<UStaticMesh>> Known; // also those that are not there: looking for them is slow
	const FString Wall = Plan.Wall.ToString(); // stone, wood or bone
	const FString Name = FString::Printf(TEXT("SM_%s%s%s"), *Wall.Left(1).ToUpper(), *Wall.Mid(1), Piece);
	if (const TStrongObjectPtr<UStaticMesh>* Found = Known.Find(Name))
	{
		return Found->Get();
	}
	UStaticMesh* Made = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Warlords/Walls/%s.%s"), *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	Known.Add(Name, TStrongObjectPtr<UStaticMesh>(Made));
	return Made;
}

UStaticMesh* WarWallLook::Rubble(const FWarBuildingPlan& Plan)
{
	return Plan.Wall.IsNone() ? nullptr : Mesh(Plan, Plan.bGate ? TEXT("GateRubble") : TEXT("PostRubble"));
}

TArray<WarWallLook::FPart> WarWallLook::PartsOf(const FWarBuildingPlan& Plan, const FWarWallLook& Look, bool bFinished)
{
	TArray<FPart> Made;
	const auto Add = [&](const TCHAR* Piece, float Yaw = 0.f, const FVector& At = FVector::ZeroVector)
	{
		if (UStaticMesh* Found = Mesh(Plan, Piece))
		{
			Made.Add({Found, At * War::ModelScale(), Yaw});
		}
	};
	if (Plan.Wall.IsNone())
	{
		return Made;
	}
	if (Plan.bGate)
	{
		Add(bFinished ? TEXT("Gate") : TEXT("GateSite"));
		if (bFinished)
		{
			const float Hinge = Plan.Wall == WoodenWall ? 372.f : 340.f, Turned = Look.bShut ? 0.f : Swing;
			Add(TEXT("Leaf"), -Turned, FVector(-HingeAhead, Hinge, 0.f));
			Add(TEXT("Leaf"), 180.f + Turned, FVector(-HingeAhead, -Hinge, 0.f));
		}
		return Made;
	}
	if (Look.Shape != EWarWallShape::Post)
	{
		const bool bAslant = UWarWalls::IsAslant(Look.Shape);
		Add(bAslant ? (bFinished ? TEXT("Aslant") : TEXT("AslantSite")) : bFinished ? TEXT("Section") : TEXT("SectionSite"), UWarWalls::YawOf(Look.Shape));
		return Made;
	}
	// The doors of a block are at its front and back: they look along the way that has fewer neighbours.
	const auto Taken = [&](int32 Way) { return Look.Has(Look.Beside, Way) ? 1 : 0; };
	Add(bFinished ? TEXT("Post") : TEXT("PostSite"), Taken(0) + Taken(4) > Taken(2) + Taken(6) ? 90.f : 0.f);
	if (!bFinished)
	{
		return Made;
	}
	for (int32 Way = 0; Way < 8; ++Way)
	{
		const bool bStraight = Way % 2 == 0;
		if (Look.Has(Look.Sections, Way))
		{
			Add(bStraight ? TEXT("Steps") : TEXT("Stub"), Way * 45.f + 90.f); // made to go from the middle along -Y
		}
		if (bStraight && !Taken(Way))
		{
			Add(TEXT("Merlon"), Way * 45.f); // made to stand at the front
		}
	}
	if (Look.Gates)
	{
		Add(TEXT("Brazier"));
		Add(TEXT("Fire"));
	}
	return Made;
}
