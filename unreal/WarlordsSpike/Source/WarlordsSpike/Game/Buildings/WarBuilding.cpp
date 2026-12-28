#include "Game/Buildings/WarBuilding.h"

#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Game/Buildings/WarBuildingLook.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarWalls.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarStandIn.h"
#include "Game/WarUnit.h"
#include "GameFramework/Actor.h"
#include "Net/UnrealNetwork.h"
#include "RTSBuilding.h"

void UWarBuilding::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(UWarBuilding, Built);
	DOREPLIFETIME(UWarBuilding, Level);
	DOREPLIFETIME(UWarBuilding, Queue);
	DOREPLIFETIME(UWarBuilding, bHasRally);
	DOREPLIFETIME(UWarBuilding, Rally);
	DOREPLIFETIME(UWarBuilding, bLocked);
	DOREPLIFETIME(UWarBuilding, Repeats);
	DOREPLIFETIME(UWarBuilding, Builder);
	DOREPLIFETIME(UWarBuilding, Crew);
	DOREPLIFETIME(UWarBuilding, RepairLeft);
	DOREPLIFETIME(UWarBuilding, RepairRate);
}

const FWarBuildingType* UWarBuilding::Found() const
{
	if (!OwnSheet || SheetOf != Type)
	{
		OwnSheet = FWarCatalog::Get().Building(Type);
		SheetOf = Type;
	}
	return OwnSheet;
}

const FWarSheet* UWarBuilding::Sheet() const
{
	return Found();
}

const FWarBuildingType& UWarBuilding::BuildingType() const
{
	const FWarBuildingType* Mine = Found();
	static const FWarBuildingType Unknown;
	return Mine ? *Mine : Unknown;
}

const FWarBuildingPlan& UWarBuilding::Plan() const
{
	return FWarBuildingPlan::Of(Type);
}

int32 UWarBuilding::Turns() const
{
	return FMath::RoundToInt32(FRotator::ClampAxis(GetOwner()->GetActorRotation().Yaw) / 45.0) % 8;
}

FWarPlot UWarBuilding::Plot() const
{
	return Plan().Plot(Place(), Turns());
}

FVector4f UWarBuilding::FreeForWorks() const
{
	constexpr float Far = 1.0e6f;
	FVector4f Free(Far, Far, Far, Far);
	FWarPlot Own; // around its middle, where its model stands
	Own.Middle = FVector2D(Place());
	Own.Half = FVector2D(Plan().Size) * War::BuildCell() * 0.5;
	Own.Turns = Turns();
	for (const UWarBody* Body : Match() ? Match()->Bodies() : TArray<TObjectPtr<UWarBody>>())
	{
		if (!IsValid(Body) || Body == this)
		{
			continue;
		}
		const UWarBuilding* House = Cast<UWarBuilding>(Body);
		if (House && House->IsAlive())
		{
			Own.Limit(House->Plot(), Free);
		}
		else if (!House && !Body->IsA<UWarUnit>()) // a mine, in ruins too
		{
			FWarPlot Pit;
			Pit.Middle = FVector2D(Body->Place());
			Pit.Half = FVector2D(Body->Radius());
			Pit.Turns = Own.Turns;
			Own.Limit(Pit, Free);
		}
	}
	for (int32 Side = 0; Side < 4; ++Side)
	{
		Free[Side] = Free[Side] >= Far ? 0.f : Free[Side];
	}
	return Free;
}

FVector UWarBuilding::EdgeFrom(const FVector& From) const
{
	const bool bAslant = UWarWalls::IsAslant(WallShape);
	const FRotator Way(0.0, bAslant ? UWarWalls::YawOf(WallShape) : GetOwner()->GetActorRotation().Yaw, 0.0);
	const FVector2D Here(Way.UnrotateVector(From - Place()));
	if (bAslant)
	{
		const FVector2D Half = UWarWalls::AslantHalf();
		return Place() + Way.RotateVector(FVector(FBox2D(-Half, Half).GetClosestPointTo(Here), 0.0));
	}
	FVector2D Best = FVector2D::ZeroVector;
	double Least = MAX_dbl;
	for (const FBox2D& Each : Plan().Blocks)
	{
		const FVector2D Near = Each.GetClosestPointTo(Here);
		if (const double Far = FVector2D::DistSquared(Near, Here); Far < Least)
		{
			Least = Far;
			Best = Near;
		}
	}
	return Place() + Way.RotateVector(FVector(Best, 0.0));
}

float UWarBuilding::DistanceTo(const FVector& At) const
{
	return FVector::Dist2D(EdgeFrom(At), At);
}

float UWarBuilding::Radius() const
{
	return Plan().Size.GetMin() * War::BuildCell() * 0.5f;
}

void UWarBuilding::Show()
{
	AActor* Actor = GetOwner();
	if (!Actor || Type.IsNone() || bFell)
	{
		return; // on a client the type comes after the component
	}
	const AWarSide* Mine = Match() ? Match()->Side(GetSide()) : nullptr;
	const FLinearColor Colour = Mine ? Mine->Colour : FLinearColor::Gray;
	ARTSBuilding* Model = Cast<ARTSBuilding>(Actor);
	const UWarWalls& Walls = *GetWorld()->GetSubsystem<UWarWalls>();
	if (!bBlocks)
	{
		bBlocks = true;
		if (Model)
		{
			Model->SetActorScale3D(FVector(War::ModelScale())); // before what hangs on it
		}
		WarBuildingLook::Block(*Actor, Plan());
		if (Model)
		{
			Flags.Append(WarBuildingLook::Flags(*Actor, Plan(), Colour));
		}
		Walls.Refresh(*this);
	}
	if (!IsAlive())
	{
		bFell = true;
		WarBuildingLook::Fall(*Actor, Plan());
		Walls.Refresh(*this);
		return;
	}
	if (Plan().bGate)
	{
		WarBuildingLook::Open(*Actor, UWarWalls::IsOpen(*this) ? GetSide() : War::Neutral);
	}
	else if (!Plan().Wall.IsNone())
	{
		const EWarWallShape Now = Walls.ShapeOf(*this);
		const bool bChanged = Now != WallShape || bWallStands != IsFinished();
		WallShape = Now;
		bWallStands = IsFinished();
		WarBuildingLook::Lay(*Actor, Plan(), WallShape);
		if (bChanged)
		{
			Walls.Refresh(*this); // the blocks beside it have steps up from a section
		}
	}
	if (UWarSight::Freezes(*this))
	{
		return; // in the fog of war it stays as it was last seen
	}
	if (Model)
	{
		const ARTSBuilding* Look = Cast<ARTSBuilding>(WarBuildingLook::ClassOf(Type, Level)->GetDefaultObject());
		if (Look && Model->Finished != Look->Finished)
		{
			Model->Wear(*Look); // a level of its own look
		}
		Model->SetBanners(Colour);
		if (Built < 1.f || Model->Raised > 0.f || !Queue.IsEmpty())
		{
			Model->SetFree(FreeForWorks() / War::ModelScale());
		}
		Model->SetProgress(Built);
		const FWarWork* Up = !Queue.IsEmpty() && Queue[0].What == Type && Queue[0].Done > 0.f ? &Queue[0] : nullptr;
		const ARTSBuilding* Next = Up ? Cast<ARTSBuilding>(WarBuildingLook::ClassOf(Type, Level + 1)->GetDefaultObject()) : nullptr;
		if (Next && Next->Finished == Model->Finished)
		{
			Next = nullptr; // the next level has no look of its own
		}
		Model->SetRaising(Next, Up ? Up->Done / Up->Seconds : 0.f, Up ? Up->Seconds : 1.f);
		for (UStaticMeshComponent* Flag : Flags)
		{
			WarStandIn::Paint(*Flag, Colour);
		}
	}
	else if (AWarPlainBuilding* Plain = Cast<AWarPlainBuilding>(Actor))
	{
		Plain->Show(Type, Plan(), Colour, Built, Walls.LookOf(*this));
	}
}

void UWarBuilding::BeginPlay()
{
	Super::BeginPlay();
	Show();
}

void UWarBuilding::Die(UWarBody* By)
{
	Queue.Reset();
	Repeats.Reset();
	RepairLeft = 0.f;
	Show();
	GetOwner()->SetLifeSpan(FWarCatalog::Get().Number(TEXT("construction"), TEXT("rubble-seconds")));
}

bool UWarBuilding::CanBeConverted() const
{
	const TSharedPtr<FJsonObject>& Raw = BuildingType().Raw;
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	const bool bWorks = Raw && ((Raw->TryGetArrayField(TEXT("trains"), List) && !List->IsEmpty()) || (Raw->TryGetArrayField(TEXT("researches"), List) && !List->IsEmpty()));
	return bWorks && IsAlive() && IsFinished();
}
