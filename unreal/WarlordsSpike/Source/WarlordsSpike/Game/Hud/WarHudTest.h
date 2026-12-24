#pragma once

#include "Game/Buildings/WarBuilding.h"
#include "Game/Economy/WarMine.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"

/** A test world with plain buildings and mines in it. */
struct FWarHudWorld : FWarTestWorld
{
	AStaticMeshActor* Block(float X, float Y)
	{
		AStaticMeshActor* Actor = World->SpawnActor<AStaticMeshActor>(FVector(X, Y, 50.f), FRotator::ZeroRotator);
		Actor->SetMobility(EComponentMobility::Movable);
		Actor->GetStaticMeshComponent()->SetStaticMesh(WarStandIn::Shape(TEXT("Cube")));
		return Actor;
	}

	UWarBuilding* Building(FName Type, int32 Side, float X, float Y, float Built = 1.f)
	{
		UWarBuilding* Made = NewObject<UWarBuilding>(Block(X, Y));
		Made->Setup(*FWarCatalog::Get().Building(Type), Side);
		Made->Built = Built;
		Made->RegisterComponent();
		return Made;
	}

	UWarMine* Mine(EWarResource Kind, int32 Level, int32 Side, float X, float Y)
	{
		UWarMine* Made = NewObject<UWarMine>(Block(X, Y));
		Made->SetupMine(Kind, Level, Side);
		Made->RegisterComponent();
		return Made;
	}
};
