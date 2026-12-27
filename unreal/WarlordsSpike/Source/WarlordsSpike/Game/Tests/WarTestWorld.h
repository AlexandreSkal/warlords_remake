#pragma once

#include "Components/StaticMeshComponent.h"
#include "CoreMinimal.h"
#include "Engine/Engine.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarStandIn.h"
#include "Game/WarUnit.h"
#include "Game/Weather/WarWeather.h"
#include "GameFramework/WorldSettings.h"
#include "Misc/AutomationTest.h"
#include "NavigationSystem.h"

/** An empty world with a floor, no nav mesh, and a running match between sides 1 and 2. */
struct FWarTestWorld
{
	UWorld* World;
	UWarMatch* Match;

	FWarTestWorld()
	{
		World = UWorld::CreateWorld(EWorldType::Game, false);
		GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
		World->InitializeActorsForPlay(FURL());
		FNavigationSystem::AddNavigationSystemToWorld(*World, FNavigationSystemRunMode::GameMode); // straight ways need it too
		World->BeginPlay();
		World->GetWorldSettings()->NotifyBeginPlay(); // a world without a game mode does not start its actors
		AStaticMeshActor* Floor = World->SpawnActor<AStaticMeshActor>(FVector(0.f, 0.f, -50.f), FRotator::ZeroRotator);
		Floor->SetMobility(EComponentMobility::Movable);
		Floor->GetStaticMeshComponent()->SetStaticMesh(WarStandIn::Shape(TEXT("Cube")));
		Floor->SetActorScale3D(FVector(400.f, 400.f, 1.f));
		Match = World->GetSubsystem<UWarMatch>();
		int32 Seed = 7; // -TestSeed=8 plays the matches of the tests with other dice
		FParse::Value(FCommandLine::Get(), TEXT("TestSeed="), Seed);
		Match->Dice.Initialize(Seed);
		World->GetSubsystem<UWarWeather>()->SetSky(EWarSky::Fine); // rain by chance would change the fights
		Match->AddSide(1);
		Match->AddSide(2);
		Match->Begin();
	}

	~FWarTestWorld()
	{
		World->EndPlay(EEndPlayReason::Quit);
		GEngine->DestroyWorldContext(World);
		World->DestroyWorld(false);
	}

	FWarTestWorld(const FWarTestWorld&) = delete;
	FWarTestWorld& operator=(const FWarTestWorld&) = delete;

	void Run(float Seconds)
	{
		for (int32 Left = FMath::RoundToInt32(Seconds / War::StepSeconds); Left > 0; --Left)
		{
			++GFrameCounter; // components tick once per engine frame
			World->Tick(LEVELTICK_All, War::StepSeconds);
		}
	}

	/** Runs until Done, for at most Seconds; returns the seconds it took, or -1. */
	float Until(TFunctionRef<bool()> Done, float Seconds)
	{
		for (float Time = 0.f; Time <= Seconds; Time += War::StepSeconds)
		{
			if (Done())
			{
				return Time;
			}
			Run(War::StepSeconds);
		}
		return -1.f;
	}

	/** A plain figure, so that a test needs none of the art. */
	UWarUnit* Unit(FName Type, int32 Side, float X, float Y) { return Match->SpawnUnit(Type, Side, FVector(X, Y, 0.f)); }
};

#define WAR_TEST(Class, Name) IMPLEMENT_SIMPLE_AUTOMATION_TEST(Class, "Warlords.Game." Name, EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
