#include "Game/Buildings/WarRuins.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarWallLook.h"
#include "Game/WarCatalog.h"
#include "RTSBuilding.h"

AWarRuins::AWarRuins()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Foot")));
	Standing = CreateDefaultSubobject<USceneComponent>(TEXT("Standing"));
	Standing->SetupAttachment(GetRootComponent());
	Heap = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Heap"));
	Heap->SetupAttachment(GetRootComponent());
	Heap->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Heap->SetCanEverAffectNavigation(false);
}

void AWarRuins::Begin(const AActor& Building, const FWarBuildingPlan& Plan)
{
	Lasts = FWarCatalog::Get().Number(TEXT("construction"), TEXT("rubble-seconds"));
	SetLifeSpan(Lasts);
	TArray<float> First;
	Building.ForEachComponent<UStaticMeshComponent>(false, [&](const UStaticMeshComponent* Each)
	{
		if (!Each->IsVisible() || !Each->GetStaticMesh() || !Each->CastShadow) // its smoke casts none
		{
			return;
		}
		UStaticMeshComponent* Copy = NewObject<UStaticMeshComponent>(this);
		Copy->SetMobility(EComponentMobility::Movable);
		Copy->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Copy->SetCanEverAffectNavigation(false); // both before the mesh, or that puts the walls in the way of units for good
		Copy->SetStaticMesh(Each->GetStaticMesh());
		Copy->SetupAttachment(Standing);
		Copy->SetRelativeTransform(Each->GetComponentTransform().GetRelativeTransform(Standing->GetComponentTransform()));
		for (int32 Slot = 0; Slot < Each->GetNumMaterials(); ++Slot)
		{
			Copy->SetMaterial(Slot, Each->GetMaterial(Slot));
		}
		const TArray<float>& Data = Each->GetCustomPrimitiveData().Data; // its progress and the colour of its side
		First = First.IsEmpty() ? Data : First;
		for (int32 Index = 0; Index < Data.Num(); ++Index)
		{
			Copy->SetCustomPrimitiveDataFloat(Index, Data[Index]);
		}
		Copy->RegisterComponent();
		High = FMath::Max(High, float(Copy->Bounds.GetBox().Max.Z - GetActorLocation().Z));
	});
	const ARTSBuilding* Model = Cast<ARTSBuilding>(&Building);
	UStaticMesh* Walls = Model ? Model->Rubble.Get() : WarWallLook::Rubble(Plan);
	FVector Size(1.0, 1.0, 0.7); // lower than the pieces fell: a heap, not another tower
	if (Walls && !Model)
	{
		Size *= War::ModelScale(); // a wall is not scaled as a whole
	}
	if (!Walls)
	{
		// A stand-in, or a model without its own: the broken walls of the Armory, as wide as its footprint.
		Walls = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Warlords/Armory/SM_ArmoryRubble.SM_ArmoryRubble"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (Walls)
		{
			const FVector Wide = Walls->GetBoundingBox().GetSize() * GetActorScale3D().X;
			Size = FVector(Plan.Size.X * War::BuildCell() / Wide.X, Plan.Size.Y * War::BuildCell() / Wide.Y, 0.0);
			Size.Z = FMath::Min(Size.X, Size.Y);
		}
	}
	if (Walls)
	{
		Heap->SetStaticMesh(Walls);
		Heap->SetRelativeScale3D(Size);
		if (Model)
		{
			const FLinearColor& Banners = Model->GetBanners();
			Heap->SetCustomPrimitiveDataVector3(1, FVector(Banners.R, Banners.G, Banners.B)); // as RTSBuilding.cpp gives it
		}
		else if (const TArray<float>& Data = First; Data.Num() > 3)
		{
			Heap->SetCustomPrimitiveDataVector3(1, FVector(Data[1], Data[2], Data[3])); // a wall
		}
		HeapHigh = Walls->GetBoundingBox().Max.Z * Size.Z;
	}
	Leans = FRotator(FMath::FRandRange(-5.f, 5.f), 0.f, FMath::FRandRange(-5.f, 5.f));
}

void AWarRuins::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const bool bFell = IsFalling();
	Age += DeltaTime;
	if (IsFalling())
	{
		// Slowly at first, then faster, and it shakes on the way.
		const float Part = Age / FallSeconds, Shakes = 4.f * FMath::Sin(Age * 55.f) * (1.f - Part);
		Standing->SetRelativeLocationAndRotation(FVector(Shakes, Shakes * 0.6f, -High * Part * Part / FMath::Max(GetActorScale3D().Z, 0.01)), Leans * Part);
	}
	else if (bFell)
	{
		Standing->SetVisibility(false, true);
	}
	if (const float Left = Lasts - Age; Left < SinkSeconds)
	{
		Heap->SetRelativeLocation(FVector(0.f, 0.f, -HeapHigh * FMath::Clamp(1.f - Left / SinkSeconds, 0.f, 1.f)));
	}
}
