#include "Game/Economy/WarMine.h"

#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/CollisionProfile.h"
#include "Game/Buildings/WarBuildingLook.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarStandIn.h"
#include "NavAreas/NavArea_Null.h"
#include "Net/UnrealNetwork.h"

namespace
{
	constexpr float MoundHeight = 130.f; // cm; more than a unit can step up
	constexpr float RuinHeight = 60.f;
	constexpr int32 MostLevels = 3;
	const FLinearColor Stone(0.3f, 0.29f, 0.28f); // where the colour of a side would be

	int32 ByLevel(int32 Level, int32 Column)
	{
		const FWarTable* Table = FWarCatalog::Get().Table(TEXT("mine"), TEXT("by-level"));
		return Table ? FMath::RoundToInt32(Table->At(Level, Column)) : 0;
	}

	/** Colour and shape both tell the resource. */
	struct FLump
	{
		const TCHAR* Shape;
		FLinearColor Colour;
		FVector Size;
	};
	const FLump& LumpOf(EWarResource Kind)
	{
		static const FLump Lumps[War::Resources] = {
			{TEXT("Sphere"), FLinearColor(1.f, 0.6f, 0.03f), FVector(2.f, 2.f, 1.8f)},      // gold
			{TEXT("Cylinder"), FLinearColor(0.25f, 0.08f, 0.03f), FVector(1.9f, 1.9f, 1.6f)}, // metal, rusty ore
			{TEXT("Cone"), FLinearColor(0.25f, 0.1f, 0.9f), FVector(1.4f, 1.4f, 3.2f)},     // crystal
			{TEXT("Cube"), FLinearColor(0.55f, 0.55f, 0.52f), FVector(1.8f, 1.8f, 1.5f)},   // stone
		};
		return Lumps[int32(Kind)];
	}

	TAutoConsoleVariable<bool> PlainMines(TEXT("warlords.PlainMines"), false, TEXT("New mines show the plain shapes, also those that have a model"));

	const TCHAR* ModelName(EWarResource Kind)
	{
		static const TCHAR* Names[War::Resources] = {TEXT("GoldMine"), TEXT("OreMine"), TEXT("CrystalMine"), TEXT("Quarry")};
		return Names[int32(Kind)];
	}

	void Place(UStaticMeshComponent& Part, const FVector& At, const FVector& Size)
	{
		Part.SetRelativeLocation(At);
		Part.SetRelativeScale3D(Size);
	}
}

void UWarMine::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(UWarMine, Kind);
	DOREPLIFETIME(UWarMine, Level);
	DOREPLIFETIME(UWarMine, Stock);
	DOREPLIFETIME(UWarMine, Workers);
	DOREPLIFETIME(UWarMine, Ruined);
}

void UWarMine::SetupMine(EWarResource InKind, int32 InLevel, int32 InSide)
{
	Kind = InKind;
	Level = FMath::Clamp(InLevel, 1, MostLevels);
	Type = FName(*FString::Printf(TEXT("%s-mine"), War::Name(Kind)));
	Hits = MaxHits = ByLevel(Level, 1);
	Stock = ByLevel(Level, 2);
	SetSide(InSide);
	Show();
}

float UWarMine::Radius() const
{
	return ByLevel(Level, 5) * War::BuildCell() * 0.5f;
}

void UWarMine::Show()
{
	AWarMineSite* Site = Cast<AWarMineSite>(GetOwner());
	if (Site && !UWarSight::Freezes(*this))
	{
		Site->Dress(*this);
	}
}

void UWarMine::PostNetReceive()
{
	Super::PostNetReceive();
	Show();
}

AWarMineSite::AWarMineSite()
{
	bReplicates = true;
	const auto Part = [this](const TCHAR* Name)
	{
		UStaticMeshComponent* Made = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		Made->SetupAttachment(GetRootComponent());
		Made->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Made->SetCanEverAffectNavigation(false);
		return Made;
	};
	Mound = Part(TEXT("Mound"));
	Mound->SetCollisionProfileName(UCollisionProfile::BlockAll_ProfileName);
	Mound->SetCanEverAffectNavigation(true);
	for (int32 Index = 0; Index < MostLevels; ++Index)
	{
		Lumps.Add(Part(*FString::Printf(TEXT("Lump%d"), Index)));
	}
	Pole = Part(TEXT("Pole"));
	Flag = Part(TEXT("Flag"));
	Foot = Part(TEXT("Foot"));
	NoWay = CreateDefaultSubobject<UCapsuleComponent>(TEXT("NoWay"));
	NoWay->SetupAttachment(GetRootComponent());
	NoWay->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	NoWay->SetCollisionResponseToAllChannels(ECR_Ignore);
	NoWay->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
	NoWay->SetCanEverAffectNavigation(true);
	NoWay->bDynamicObstacle = true;
	NoWay->SetAreaClassOverride(UNavArea_Null::StaticClass());
	Mine = CreateDefaultSubobject<UWarMine>(TEXT("Mine"));
}

bool AWarMineSite::Model(const UWarMine& From)
{
	if (!Finished && PlainMines.GetValueOnGameThread())
	{
		return false;
	}
	const FString Name = ModelName(From.Kind);
	const UClass* Own = From.Level > 1 ? WarBuildingLook::ModelOf(Name + FString::FromInt(From.Level)) : nullptr;
	const UClass* Class = Own ? Own : WarBuildingLook::ModelOf(Name);
	const ARTSBuilding* Look = Class ? Cast<ARTSBuilding>(Class->GetDefaultObject()) : nullptr;
	if (!Look)
	{
		return false;
	}
	if (Finished != Look->Finished)
	{
		Wear(*Look);
		SetActorScale3D(FVector(Own ? War::ModelScale() : From.Radius() / (ByLevel(1, 5) * War::Cell * 0.5f)));
		UStaticMeshComponent* Body = CastChecked<UStaticMeshComponent>(GetRootComponent());
		Body->SetCollisionProfileName(UCollisionProfile::BlockAllDynamic_ProfileName); // not WorldStatic: that is the ground
	}
	return true;
}

void AWarMineSite::Resize(float Times)
{
	if (Finished)
	{
		SetActorScale3D(GetActorScale3D() * Times); // its round plot hangs on it
		return;
	}
	Shown.Reset(); // the plain shapes are made as large as they are
	Dress(*Mine);
}

void AWarMineSite::Rise()
{
	if (Mine->IsAlive())
	{
		SetProgress(1.f);
		return;
	}
	const float Return = BuildSeconds * (1.f - Ruin);
	SetProgress(FMath::Lerp(1.f, Ruin, FMath::Clamp(Left / FMath::Max(Return, 1.f), 0.f, 1.f)));
}

void AWarMineSite::Tick(float DeltaTime)
{
	if (Finished && (Progress < 1.f || !Mine->IsAlive()) && !UWarSight::Freezes(*Mine))
	{
		Left = FMath::Max(Left - DeltaTime, 0.f);
		if (FMath::Abs(Left - Mine->Ruined) > 0.5f)
		{
			Left = Mine->Ruined;
		}
		Rise();
	}
	Super::Tick(DeltaTime);
}

void AWarMineSite::Dress(const UWarMine& From)
{
	const UWarMatch* Match = GetWorld()->GetSubsystem<UWarMatch>();
	const AWarSide* Side = Match ? Match->Side(From.GetSide()) : nullptr;
	const bool bOwned = From.GetSide() != War::Neutral;
	const bool bStands = From.IsAlive();
	const FLinearColor Colour = Side ? Side->Colour : FLinearColor::Gray;
	const FString Look = FString::Printf(TEXT("%d %d %d %d %d %s"), int32(From.Kind), From.Level, bOwned, bStands, From.IsDry(), *Colour.ToString());
	if (Look == Shown)
	{
		return; // news of the stock comes every few seconds
	}
	Shown = Look;

	if (Model(From))
	{
		// The rules know a round plot: it blocks as before, but does not show.
		const double Scale = GetActorScale3D().X;
		Mound->SetStaticMesh(WarStandIn::Shape(TEXT("Cylinder")));
		Mound->SetRelativeScale3D(FVector(From.Radius() / 50.0, From.Radius() / 50.0, MoundHeight / 100.0) / Scale);
		Mound->SetRelativeLocation(FVector(0.0, 0.0, MoundHeight * 0.5 / Scale));
		NoWay->SetCapsuleSize(From.Radius() / Scale, From.Radius() / Scale);
		TArray<UStaticMeshComponent*> Plain = {Mound, Pole, Flag, Foot};
		Plain.Append(ObjectPtrDecay(Lumps));
		for (UStaticMeshComponent* Each : Plain)
		{
			Each->SetVisibility(false);
		}
		SetBanners(bOwned && bStands ? Colour : Stone);
		SetFire(!From.IsDry());
		Left = From.Ruined;
		Rise();
		return;
	}

	const float Wide = From.Radius() / 50.f; // the shapes are 100 cm wide
	// It blocks at full height as a ruin too: the mine comes back there.
	Mound->SetStaticMesh(WarStandIn::Shape(TEXT("Cylinder")));
	Place(*Mound, FVector(0.f, 0.f, bStands ? MoundHeight * 0.5f : RuinHeight - MoundHeight * 0.5f), FVector(Wide, Wide, MoundHeight / 100.f));
	NoWay->SetCapsuleSize(From.Radius(), From.Radius());
	WarStandIn::Paint(*Mound, bStands ? FLinearColor(0.12f, 0.09f, 0.06f) : FLinearColor(0.03f, 0.03f, 0.03f));

	const FLump& Lump = LumpOf(From.Kind);
	for (int32 Index = 0; Index < Lumps.Num(); ++Index)
	{
		UStaticMeshComponent& Each = *Lumps[Index];
		Each.SetVisibility(bStands && Index < From.Level);
		Each.SetStaticMesh(WarStandIn::Shape(Lump.Shape));
		const FVector Around = FRotator(0.f, 120.f * Index + 30.f, 0.f).RotateVector(FVector(From.Radius() * (From.Level > 1 ? 0.5f : 0.35f), 0.f, 0.f));
		const FVector Size = Lump.Size * War::ModelScale() * (From.IsDry() ? 0.5f : 1.f);
		Place(Each, Around + FVector(0.f, 0.f, MoundHeight + Size.Z * 35.f), Size);
		WarStandIn::Paint(Each, From.IsDry() ? Lump.Colour * 0.25f : Lump.Colour);
	}

	Pole->SetVisibility(bStands && bOwned);
	Flag->SetVisibility(bStands && bOwned);
	Foot->SetVisibility(bStands && bOwned);
	Pole->SetStaticMesh(WarStandIn::Shape(TEXT("Cylinder")));
	Flag->SetStaticMesh(WarStandIn::Shape(TEXT("Cube")));
	Place(*Pole, FVector(0.f, 0.f, MoundHeight + 250.f), FVector(0.2f, 0.2f, 5.f));
	const FRotator Aslant(0.f, 45.f, 0.f); // seen from every side of the map
	Place(*Flag, Aslant.RotateVector(FVector(130.f, 0.f, 0.f)) + FVector(0.f, 0.f, MoundHeight + 410.f), FVector(2.6f, 0.15f, 1.7f));
	Flag->SetRelativeRotation(Aslant);
	WarStandIn::Paint(*Pole, FLinearColor(0.15f, 0.08f, 0.03f));
	WarStandIn::Paint(*Flag, Colour);
	Foot->SetStaticMesh(WarStandIn::Shape(TEXT("Cylinder")));
	Place(*Foot, FVector(0.f, 0.f, 15.f), FVector(Wide + 0.8f, Wide + 0.8f, 0.4f));
	WarStandIn::Paint(*Foot, Colour);
}
