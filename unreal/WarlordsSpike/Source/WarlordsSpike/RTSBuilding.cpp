#include "RTSBuilding.h"

#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/WarPlayerController.h"
#include "GameFramework/PlayerController.h"

namespace
{
	constexpr int32 ProgressSlot = 0;      // custom primitive data read by M_BuildingSite
	constexpr int32 BannerSlot = 1;        // and the two after it: the colour of the banners
	constexpr int32 FireSlot = 4;          // 1: what glows in it burns
	constexpr int32 FreeSlot = 5;          // and the three after it: how far the works may reach
	constexpr float SmokeFrom = 0.93f;     // the forge is lit near the end of the work
	constexpr float BackPace = 2.f;        // a cancelled level is taken down so many times as fast, as in the approved films
	constexpr float LampReach = 550.f;     // cm
}

ARTSBuilding::ARTSBuilding()
{
	PrimaryActorTick.bCanEverTick = true;
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	SetRootComponent(Body);
	Body->SetCanEverAffectNavigation(true);
	Smoke = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Smoke"));
	Smoke->SetupAttachment(Body);
	Smoke->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Smoke->SetCastShadow(false);
}

void ARTSBuilding::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	HangLamps();
	Show();
}

void ARTSBuilding::HangLamps()
{
	Smoke->SetStaticMesh(SmokePuffs);
	for (UPointLightComponent* Lamp : Lamps)
	{
		if (Lamp)
		{
			Lamp->DestroyComponent();
		}
	}
	Lamps.Reset();
	for (const FRTSBuildingLight& Light : Lights)
	{
		UPointLightComponent* Lamp = NewObject<UPointLightComponent>(this, NAME_None, RF_Transient);
		Lamp->CreationMethod = EComponentCreationMethod::UserConstructionScript;
		Lamp->SetMobility(EComponentMobility::Movable);
		Lamp->SetupAttachment(Body);
		Lamp->SetRelativeLocation(Light.Place);
		Lamp->SetLightColor(FLinearColor(1.f, 0.5f, 0.17f));
		Lamp->SetIntensityUnits(ELightUnits::Candelas);
		Lamp->SetAttenuationRadius(LampReach);
		Lamp->SetCastShadows(false); // a village has many of them
		Lamp->RegisterComponent();
		Lamps.Add(Lamp);
	}
}

void ARTSBuilding::Wear(const ARTSBuilding& Other)
{
	Finished = Other.Finished;
	Site = Other.Site;
	Rubble = Other.Rubble;
	SmokePuffs = Other.SmokePuffs;
	Lights = Other.Lights;
	BuildSeconds = Other.BuildSeconds;
	Ruin = Other.Ruin;
	Raising = Other.Raising;
	Raised = RaisedTo = Other.Raised;
	Free = Other.Free.X + Other.Free.Y + Other.Free.Z + Other.Free.W > 0.f ? Other.Free : Free; // a look of the catalog knows no neighbours
	HangLamps();
	Show();
}

void ARTSBuilding::SetRaising(const ARTSBuilding* Next, float Done, float Seconds)
{
	RaisedTo = 0.f;
	if (Next && Next->FromBelow)
	{
		if (Raising != Next->FromBelow)
		{
			Raising = Next->FromBelow;
			Raised = 0.f;
		}
		RaisedTo = FMath::Clamp(Done, 0.f, 1.f);
		RaiseSeconds = FMath::Max(Seconds, 1.f);
		Raised = FMath::Max(Raised, RaisedTo);
	}
	Show();
}

void ARTSBuilding::SetFire(bool bBurns)
{
	bFire = bBurns;
	Show();
}

void ARTSBuilding::SetProgress(float NewProgress)
{
	Progress = FMath::Clamp(NewProgress, 0.f, 1.f);
	Show();
}

void ARTSBuilding::SetBanners(const FLinearColor& Colour)
{
	Banners = Colour;
	Show();
}

void ARTSBuilding::ToggleBuilding()
{
	if (Progress >= 1.f)
	{
		SetProgress(0.f);
		bBuilding = true;
	}
	else
	{
		bBuilding = !bBuilding;
	}
}

void ARTSBuilding::Work(float DeltaTime)
{
	if (bBuilding)
	{
		SetProgress(Progress + DeltaTime / FMath::Max(BuildSeconds, 1.f));
		bBuilding = Progress < 1.f;
	}
}

void ARTSBuilding::Show()
{
	const bool bRaising = Progress >= 1.f && Raised > 0.f && Raising;
	UStaticMesh* Wanted = bRaising ? Raising : Progress < 1.f && Site ? Site : Finished;
	if (Body->GetStaticMesh() != Wanted)
	{
		Body->SetStaticMesh(Wanted);
	}
	Body->SetCustomPrimitiveDataFloat(ProgressSlot, bRaising ? Raised : Progress);
	Body->SetCustomPrimitiveDataVector3(BannerSlot, FVector(Banners.R, Banners.G, Banners.B));
	Body->SetCustomPrimitiveDataFloat(FireSlot, bFire ? 1.f : 0.f);
	Body->SetCustomPrimitiveDataVector4(FreeSlot, FVector4(Free));
	Smoke->SetCustomPrimitiveDataFloat(ProgressSlot, Progress);
	Smoke->SetVisibility(bFire && Progress >= SmokeFrom);
	const float Worn = GetActorScale3D().X; // a smaller house has smaller fires, or its walls would glare
	const float Time = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f;
	for (int32 Index = 0; Index < Lamps.Num() && Index < Lights.Num(); ++Index)
	{
		if (Lamps[Index])
		{
			// Fire is never still: two uneven waves, each lamp on its own beat.
			const float Beat = Time * 7.f + Index * 2.4f;
			const float Flicker = 1.f + 0.10f * FMath::Sin(Beat) + 0.07f * FMath::Sin(Beat * 2.3f + 1.f);
			Lamps[Index]->SetVisibility(bFire && Progress >= Lights[Index].LitFrom);
			Lamps[Index]->SetIntensity(Lights[Index].Candelas * Flicker * Worn * Worn);
			if (!FMath::IsNearlyEqual(Lamps[Index]->AttenuationRadius, LampReach * Worn))
			{
				Lamps[Index]->SetAttenuationRadius(LampReach * Worn);
			}
		}
	}
}

void ARTSBuilding::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	if (Player && Player->IsA<AWarPlayerController>())
	{
		Player = nullptr; // a match has no test keys
	}
	if (Player && Player->WasInputKeyJustPressed(EKeys::Three))
	{
		ToggleBuilding();
	}
	Work(DeltaTime);
	if (Raised > RaisedTo)
	{
		Raised = FMath::Max(Raised - DeltaTime * BackPace / RaiseSeconds, RaisedTo);
	}
	Show();
}
