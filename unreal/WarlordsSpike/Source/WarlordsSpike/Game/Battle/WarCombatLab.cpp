#include "Engine/World.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/WarMatch.h"
#include "Game/WarUnit.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "RTSUnitMovement.h"

#if !UE_BUILD_SHIPPING
namespace WarLab
{
	// Metres along the default camera's horizontal and ground-forward axes.
	FVector Pos(double Right, double Up)
	{
		return FVector(-Right - Up, Up - Right, 0.) * 70.71067811865;
	}

	void Run(const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() != 1) { return; }
		UWarMatch& Match = *World->GetSubsystem<UWarMatch>();
		const FString& Name = Args[0];
		if (!Match.Side(1) || !Match.Side(2)) { return; }
		if (Name == TEXT("withdraw"))
		{
			int32 Index = 0;
			for (UWarBody* Body : Match.Bodies())
			{
				UWarUnit* Unit = Cast<UWarUnit>(Body);
				if (!Unit || !Unit->IsAlive() || Unit->GetSide() != 1) { continue; }
				FWarOrder Go;
				Go.Kind = EWarOrder::Move;
				Go.Place = Pos(-18 - 2 * (Index / 8), (Index % 8 - 3.5) * 2);
				Unit->Give(Go);
				++Index;
			}
			return;
		}
		auto Rank = [&](int32 Side, int32 Count, int32 Wide, double Start, FName Type, bool Riders = false)
		{
			const double Sign = Side == 1 ? 1. : -1.;
			for (int32 I = 0; I < Count; ++I)
			{
				const double Y = Riders ? (I < 3 ? 1 : -1) * (12 + 3 * (I % 3)) : (I % Wide - (Wide - 1) * .5) * 2;
				UWarUnit* Unit = Match.SpawnUnit(Type, Side, Pos(-Sign * (Start + 2 * (I / Wide)), Y), Side == 1 ? 225.f : 45.f);
				if (!Unit) { continue; }
				FWarOrder Go;
				if (Riders)
				{
					Go.Kind = EWarOrder::Move;
					Go.Place = Pos(6, Y);
					Unit->Give(Go);
				}
				Go.Kind = EWarOrder::AttackMove;
				Go.Place = Pos(Riders ? 0 : Sign * 12, Riders ? 0 : Y);
				Unit->Give(Go, Riders);
			}
		};
		const FName Axe(TEXT("dwarf-infantry")), Orc(TEXT("orc"));
		if (Name == TEXT("line")) { Rank(1,20,10,25,Axe); Rank(2,20,10,25,Orc); }
		else if (Name == TEXT("ranks")) { Rank(1,50,10,10,Axe); Rank(2,50,5,10,Orc); }
		else if (Name == TEXT("giant")) { Rank(1,12,6,9,Axe); Rank(2,1,1,6,TEXT("giant")); }
		else if (Name == TEXT("felled")) { Rank(1,3,3,6,TEXT("giant")); Rank(2,1,1,6,TEXT("giant")); } // he goes down (T727)
		else if (Name == TEXT("flank"))
		{
			Rank(1,12,6,10,Axe);
			Rank(2,14,7,10,Orc);
			Rank(1,6,6,15,TEXT("knight"),true);
		}
		else if (Name == TEXT("siege"))
		{
			UWarBuildings& Base = *World->GetSubsystem<UWarBuildings>();
			Base.SpawnBuilding(TEXT("citadel"), 2, Pos(23,0), 0, true);
			for (int32 Sign : {-1, 1}) { Base.SpawnBuilding(TEXT("tower"), 2, Pos(13, Sign * 11), 0, true); }
			Rank(1,30,10,16,Axe);
			Rank(2,12,6,8,Orc);
		}
		else if (Name == TEXT("retreat")) { Rank(1,16,8,6,Axe); Rank(2,16,8,6,Orc); }
	}

	void Sample(UWorld& World, const FString& File)
	{
		APlayerController* Camera = World.GetFirstPlayerController();
		if (!Camera) { return; }
		auto Screen = [&](FVector At)
		{
			FVector2D Pixel = FVector2D::ZeroVector;
			At.Z = 0;
			Camera->ProjectWorldLocationToScreen(At, Pixel);
			return Pixel;
		};
		UWarCombat& Combat = *World.GetSubsystem<UWarCombat>();
		URTSUnitMovement& Army = *World.GetSubsystem<URTSUnitMovement>();
		const int32 Frame = FCString::Atoi(*FPaths::GetBaseFilename(File).Right(4));
		for (UWarBody* Body : World.GetSubsystem<UWarMatch>()->Bodies())
		{
			UWarUnit* Unit = Cast<UWarUnit>(Body);
			if (!Unit || !Unit->IsAlive() || !Unit->IsOnMap() || !Unit->Character()) { continue; }
			const FVector At = Unit->Place();
			const FVector2D Pixel = Screen(At);
			const double Radius = (Screen(At + Pos(Unit->Radius() / 100., 0)) - Pixel).Size();
			UWarBody* Target = Combat.Victim(*Unit);
			const FVector2D Aim = Target ? Screen(Target->Place()) : Pixel;
			TArray<FVector> Points;
			Army.Way(*Unit->Character(), Points);
			FString Path;
			for (const FVector& Point : Points)
			{
				const FVector2D P = Screen(Point);
				Path += FString::Printf(TEXT(" %.1f %.1f"), P.X, P.Y);
			}
			UE_LOG(LogTemp, Display, TEXT("LABFRAME %d %u %d %.1f %.1f %.1f %.1f %.1f %d %d %.1f %.1f %d%s"),
				Frame, Unit->GetUniqueID(), Unit->GetSide(), At.X, At.Y, Pixel.X, Pixel.Y, Radius,
				int32(Target && Combat.InReach(*Unit, *Target)), int32(Target != nullptr), Aim.X, Aim.Y, Points.Num(), *Path);
		}
	}
	FAutoConsoleCommandWithWorldAndArgs Command(TEXT("War.Lab"), TEXT("line, ranks, giant, felled, flank, siege, retreat or withdraw"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&Run));
}
#endif
