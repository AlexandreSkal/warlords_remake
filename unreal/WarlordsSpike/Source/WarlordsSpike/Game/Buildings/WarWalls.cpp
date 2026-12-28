#include "Game/Buildings/WarWalls.h"

#include "Algo/Reverse.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Buildings/WarWallLook.h"
#include "Game/Buildings/WarGateAreas.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "GameFramework/Actor.h"
#include "NavigationData.h"
#include "RTSUnitMovement.h"

namespace
{
	constexpr double OffGrid = 1.0; // cm
	constexpr int32 MostSteps = 60; // of a line along each axis: 120 m
	const FIntPoint Around[] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}, {-1, -1}, {1, 1}, {-1, 1}, {1, -1}}; // each beside its opposite

	FIntPoint PlaceOf(const FVector& At)
	{
		return FIntPoint(FMath::RoundToInt32(At.X / UWarWalls::Step()), FMath::RoundToInt32(At.Y / UWarWalls::Step()));
	}

	/** Those a piece takes; none when it is off the grid. */
	TArray<FIntPoint, TInlineAllocator<2>> PlacesOf(const UWarBuilding& Piece)
	{
		TArray<FIntPoint, TInlineAllocator<2>> Made;
		const auto Add = [&](const FVector& At)
		{
			if (UWarWalls::IsOnGrid(At))
			{
				Made.Add(PlaceOf(At));
			}
		};
		if (Piece.Turns() & 1)
		{
			return Made;
		}
		if (Piece.Plan().bGate)
		{
			const FVector Half(War::Turned(FVector2D(0.0, UWarWalls::Step() * 0.5), Piece.Turns()), 0.0);
			Add(Piece.Place() - Half);
			Add(Piece.Place() + Half);
		}
		else
		{
			Add(Piece.Place());
		}
		return Made;
	}
}

float UWarWalls::Step()
{
	return 2.f * War::BuildCell();
}

bool UWarWalls::IsOnGrid(const FVector& At)
{
	const FIntPoint Place = PlaceOf(At);
	return FVector2D(At).Equals(FVector2D(Place) * Step(), OffGrid);
}

void UWarWalls::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	if (!Match)
	{
		return;
	}
	Match->TeachCommand(TEXT("wall"), [this](AWarSide& Side, const FWarCommand& Command) { return Build(Side, Command); });
	Match->TeachCommand(TEXT("lock"), [](AWarSide& Side, const FWarCommand& Command)
	{
		UWarBuilding* Gate = Cast<UWarBuilding>(Command.Subject.Get());
		if (!Gate || !Gate->IsAlive() || !Gate->IsFinished() || !Gate->Plan().bGate || Gate->GetSide() != Side.Number)
		{
			return FString(TEXT("Not your gate"));
		}
		Gate->bLocked = !Gate->bLocked;
		Gate->Show();
		return FString();
	});
	if (URTSUnitMovement* Army = Collection.InitializeDependency<URTSUnitMovement>())
	{
		Army->SetWays([this](const ANavigationData& Mesh, int32 Side) { return WaysOf(Mesh, Side); });
	}
	const auto Forget = [this](UWarBody& Body) { bKnown &= !Body.IsA<UWarBuilding>(); };
	Match->OnAdded.AddWeakLambda(this, Forget);
	Match->OnRemoved.AddWeakLambda(this, [this, Forget](UWarBody& Body)
	{
		Forget(Body);
		const UWarBuilding* Piece = Cast<UWarBuilding>(&Body);
		if (Piece && !GetWorld()->bIsTearingDown)
		{
			Refresh(*Piece);
		}
	});
	Match->OnSideChanged.AddWeakLambda(this, [this, Forget](UWarBody& Body, int32) { Forget(Body); });
}

bool UWarWalls::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

const TMap<FIntPoint, TWeakObjectPtr<UWarBuilding>>& UWarWalls::Pieces() const
{
	if (!bKnown)
	{
		bKnown = true;
		bGates = false;
		Known.Reset();
		for (UWarBody* Body : Match->Bodies())
		{
			UWarBuilding* Piece = Cast<UWarBuilding>(Body);
			if (!IsValid(Piece) || !Piece->IsAlive() || Piece->Plan().Wall.IsNone())
			{
				continue;
			}
			bGates |= Piece->Plan().bGate;
			for (const FIntPoint& Place : PlacesOf(*Piece))
			{
				Known.Add(Place, Piece);
			}
		}
	}
	return Known;
}

UWarBuilding* UWarWalls::Beside(const UWarBuilding& Piece, const FIntPoint& Place, const FIntPoint& Way) const
{
	const auto Own = [&](const FIntPoint& By)
	{
		UWarBuilding* Other = Pieces().FindRef(Place + By).Get();
		return Other && Other != &Piece && Other->IsAlive() && Other->GetSide() == Piece.GetSide() && Other->Plan().Wall == Piece.Plan().Wall ? Other : nullptr;
	};
	UWarBuilding* Other = Own(Way);
	const bool bAslant = Way.X && Way.Y;
	return Other && bAslant && (Piece.Plan().bGate || Other->Plan().bGate || Own(FIntPoint(Way.X, 0)) || Own(FIntPoint(0, Way.Y))) ? nullptr : Other;
}

EWarWallShape UWarWalls::Between(const FVector& One, const FVector& Other)
{
	const FIntPoint Way = PlaceOf(Other) - PlaceOf(One);
	return !Way.Y ? EWarWallShape::AlongX : !Way.X ? EWarWallShape::AlongY : (Way.X > 0) == (Way.Y > 0) ? EWarWallShape::Up : EWarWallShape::Down;
}

float UWarWalls::YawOf(EWarWallShape Shape)
{
	return Shape == EWarWallShape::AlongX ? 90.f : Shape == EWarWallShape::Up ? -45.f : Shape == EWarWallShape::Down ? 45.f : 0.f;
}

float UWarWalls::LengthOf(EWarWallShape Shape)
{
	return IsAslant(Shape) ? Step() * UE_SQRT_2 : Step();
}

FVector2D UWarWalls::AslantHalf()
{
	return FVector2D(0.8, UE_SQRT_2) * Step() * 0.5;
}

EWarWallShape UWarWalls::ShapeOf(const UWarBuilding& Piece) const
{
	const auto Places = PlacesOf(Piece);
	if (Places.IsEmpty() || Piece.Plan().Wall.IsNone() || Piece.Plan().bGate)
	{
		return EWarWallShape::Post;
	}
	TArray<int32, TInlineAllocator<8>> Found; // where it has a neighbour
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(Around); ++Index)
	{
		if (const UWarBuilding* Other = Beside(Piece, Places[0], Around[Index]))
		{
			if (Other->Plan().bGate) { return EWarWallShape::Post; }
			Found.Add(Index);
		}
	}
	const bool bStraight = Found.Num() == 2 && Found[0] / 2 == Found[1] / 2;
	return bStraight ? Between(FVector::ZeroVector, FVector(Around[Found[1]].X, Around[Found[1]].Y, 0.0) * Step()) : EWarWallShape::Post;
}

FWarWallLook UWarWalls::LookOf(const UWarBuilding& Piece) const
{
	FWarWallLook Look;
	Look.Shape = ShapeOf(Piece);
	Look.bShut = Piece.bLocked;
	const auto Places = PlacesOf(Piece);
	if (Piece.Plan().Wall.IsNone() || Piece.Plan().bGate || Places.IsEmpty())
	{
		return Look;
	}
	Look.bOnGrid = true;
	for (const FIntPoint& Way : Around)
	{
		if (const UWarBuilding* Other = Beside(Piece, Places[0], Way))
		{
			const uint8 Bit = 1 << (FMath::RoundToInt(FMath::RadiansToDegrees(FMath::Atan2(double(Way.Y), double(Way.X))) / 45.0) & 7);
			Look.Beside |= Bit;
			Look.Gates |= Other->Plan().bGate ? Bit : 0;
			Look.Sections |= Other->IsFinished() && ShapeOf(*Other) == Between(FVector::ZeroVector, FVector(Way.X, Way.Y, 0.0) * Step()) ? Bit : 0;
		}
	}
	return Look;
}

bool UWarWalls::IsOpen(const UWarBuilding& Gate)
{
	return Gate.Plan().bGate && Gate.IsAlive() && Gate.IsFinished() && !Gate.bLocked;
}

int32 UWarWalls::GateTurns(int32 Side, FName Type, const FVector& At, int32 Turns) const
{
	const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Type);
	const UWarBuilding* Under = Plan.bGate ? Pieces().FindRef(PlaceOf(At)).Get() : nullptr;
	if (!Under || Under->Plan().bGate || !Stands(Side, Type, At))
	{
		return Turns;
	}
	const auto Look = [&](int32 X, int32 Y) { return Beside(*Under, PlaceOf(At), FIntPoint(X, Y)) != nullptr; };
	const bool bAlongX = Look(-1, 0) || Look(1, 0), bAlongY = Look(0, -1) || Look(0, 1);
	return bAlongX == bAlongY ? Turns : bAlongX ? 2 : 0;
}

TArray<UWarBuilding*> UWarWalls::Replaced(int32 Side, FName Type, const FVector& At, int32 Turns) const
{
	TArray<UWarBuilding*> Made;
	const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Type);
	if (!Plan.bGate || (Turns & 1))
	{
		return Made;
	}
	const FVector Middle = GetWorld()->GetSubsystem<UWarBuildings>()->Snap(Type, At, Turns);
	const FVector Half(War::Turned(FVector2D(0.0, Step() * 0.5), Turns), 0.0);
	const FIntPoint Across = Turns & 2 ? FIntPoint(0, 1) : FIntPoint(1, 0);
	for (const FVector& Each : {Middle - Half, Middle + Half})
	{
		UWarBuilding* Piece = Stands(Side, Type, Each) ? Pieces().FindRef(PlaceOf(Each)).Get() : nullptr;
		const auto Free = [&](const FIntPoint& Way) { return !Beside(*Piece, PlaceOf(Each), Way); };
		if (Piece && !Piece->Plan().bGate && Piece->IsFinished() && Free(Across) && Free(FIntPoint(-Across.X, -Across.Y))
			&& Free(FIntPoint(1, 1)) && Free(FIntPoint(-1, -1)) && Free(FIntPoint(1, -1)) && Free(FIntPoint(-1, 1)))
		{
			Made.Add(Piece);
		}
	}
	return Made;
}

void UWarWalls::MakeRoom(int32 Side, FName Type, const FVector& At, int32 Turns) const
{
	for (UWarBuilding* Each : Replaced(Side, Type, At, Turns))
	{
		Each->GetOwner()->Destroy();
	}
}

FSharedConstNavQueryFilter UWarWalls::WaysOf(const ANavigationData& Mesh, int32 Side) const
{
	Pieces();
	if (!bGates)
	{
		return nullptr;
	}
	if (WaysOn.Get() != &Mesh)
	{
		WaysOn = &Mesh;
		Ways.Reset();
	}
	FSharedConstNavQueryFilter& Mine = Ways.FindOrAdd(Side);
	if (!Mine)
	{
		FSharedNavQueryFilter Made = Mesh.GetDefaultQueryFilter()->GetCopy();
		for (int32 Other = 1; Other <= WarGate::Sides; ++Other)
		{
			if (const int32 Area = Other == Side ? INDEX_NONE : Mesh.GetAreaID(WarGate::AreaOf(Other)); Area != INDEX_NONE)
			{
				Made->SetExcludedArea(uint8(Area));
			}
		}
		Mine = Made;
	}
	return Mine;
}

TArray<UWarBuilding*> UWarWalls::Joined(const UWarBuilding& Piece) const
{
	TArray<UWarBuilding*> Made = {const_cast<UWarBuilding*>(&Piece)};
	for (int32 Index = 0; Index < Made.Num(); ++Index)
	{
		for (const FIntPoint& Place : PlacesOf(*Made[Index]))
		{
			for (const FIntPoint& Way : Around)
			{
				if (UWarBuilding* Other = Beside(*Made[Index], Place, Way))
				{
					Made.AddUnique(Other);
				}
			}
		}
	}
	return Made;
}

TArray<TArray<UWarBuilding*>> UWarWalls::Runs(TConstArrayView<UWarBuilding*> Among) const
{
	struct FSection { UWarBuilding* Piece; EWarWallShape Shape; int32 Row, At; };
	TArray<FSection> Sections;
	for (UWarBuilding* Each : Among)
	{
		const EWarWallShape Shape = Each->IsFinished() ? ShapeOf(*Each) : EWarWallShape::Post;
		if (Shape != EWarWallShape::Post)
		{
			const FIntPoint Place = PlaceOf(Each->Place());
			const int32 Row = Shape == EWarWallShape::AlongX ? Place.Y : Shape == EWarWallShape::AlongY ? Place.X : Shape == EWarWallShape::Up ? Place.X - Place.Y : Place.X + Place.Y;
			Sections.Add({Each, Shape, Row, Shape == EWarWallShape::AlongY ? Place.Y : Place.X});
		}
	}
	Sections.Sort([](const FSection& A, const FSection& B) { return MakeTuple(A.Shape, A.Row, A.At) < MakeTuple(B.Shape, B.Row, B.At); });
	TArray<TArray<UWarBuilding*>> Made;
	for (int32 Index = 0; Index < Sections.Num(); ++Index)
	{
		const FSection& Now = Sections[Index];
		if (Index == 0 || Sections[Index - 1].Shape != Now.Shape || Sections[Index - 1].Row != Now.Row || Sections[Index - 1].At != Now.At - 1)
		{
			Made.AddDefaulted();
		}
		Made.Last().Add(Now.Piece);
	}
	return Made;
}

FVector UWarWalls::Home(const UWarBuilding& Piece) const
{
	const UWarBuilding* Best = nullptr;
	for (const UWarBody* Body : Match->Bodies())
	{
		const UWarBuilding* Each = Cast<UWarBuilding>(Body);
		if (IsValid(Each) && Each->IsAlive() && Each->GetSide() == Piece.GetSide() && Each->Plan().Wall.IsNone()
			&& (!Best || FVector::DistSquared2D(Each->Place(), Piece.Place()) < FVector::DistSquared2D(Best->Place(), Piece.Place())))
		{
			Best = Each;
		}
	}
	return Best ? Best->Place() : Piece.Place() + Piece.GetOwner()->GetActorForwardVector() * 10000.f;
}

void UWarWalls::Refresh(const UWarBuilding& Changed) const
{
	if (Changed.Plan().Wall.IsNone())
	{
		return;
	}
	bKnown = false;
	for (const FIntPoint& Place : PlacesOf(Changed))
	{
		for (const FIntPoint& Way : Around)
		{
			if (UWarBuilding* Other = Beside(Changed, Place, Way))
			{
				Other->Show();
			}
		}
	}
}

TArray<FVector> UWarWalls::Line(const FVector& From, const FVector& To, int32 Bend)
{
	const FIntPoint First = PlaceOf(From);
	FIntPoint Way = PlaceOf(To) - First;
	Way = FIntPoint(FMath::Clamp(Way.X, -MostSteps, MostSteps), FMath::Clamp(Way.Y, -MostSteps, MostSteps));
	TArray<FVector> Made;
	const auto Add = [&](const FIntPoint& Place) { Made.Add(FVector(Place.X * Step(), Place.Y * Step(), From.Z)); };
	const int32 Long = FMath::Abs(Way.X) >= FMath::Abs(Way.Y) ? 0 : 1;
	const int32 Most = FMath::Abs(Way[Long]), Least = FMath::Abs(Way[1 - Long]);
	FIntPoint Go[2] = {FIntPoint::ZeroValue, FIntPoint::ZeroValue}; // a step along each axis
	Go[0].X = FMath::Sign(Way.X);
	Go[1].Y = FMath::Sign(Way.Y);
	FIntPoint Now = First;
	Add(Now);
	const auto Walk = [&](const FIntPoint& Step, int32 Count) { for (; Count > 0; --Count) { Add(Now += Step); } };
	switch (Bend)
	{
	case 1: Walk(Go[1 - Long], Least); Walk(Go[Long], Most); break;
	case 2: Walk(Go[0] + Go[1], Least); Walk(Go[Long], Most - Least); break;
	case 3: Walk(Go[Long], Most - Least); Walk(Go[0] + Go[1], Least); break;
	default: Walk(Go[Long], Most); Walk(Go[1 - Long], Least); break;
	}
	return Made;
}

bool UWarWalls::Stands(int32 Side, FName Type, const FVector& At) const
{
	const UWarBuilding* There = Pieces().FindRef(PlaceOf(At)).Get();
	return There && There->IsAlive() && There->GetSide() == Side && There->Plan().Wall == FWarBuildingPlan::Of(Type).Wall;
}

FString UWarWalls::WhyNotPiece(int32 Side, FName Type, const FVector& At) const
{
	return Stands(Side, Type, At) ? FString() : GetWorld()->GetSubsystem<UWarBuildings>()->WhyNotPlace(Side, Type, At, 0, false);
}

FString UWarWalls::Build(AWarSide& Side, const FWarCommand& Command) const
{
	const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Command.What);
	if (Plan.Wall.IsNone() || Plan.bGate)
	{
		return TEXT("Only a wall is drawn as a line");
	}
	UWarBuildings& Rules = *GetWorld()->GetSubsystem<UWarBuildings>();
	TArray<UWarUnit*> Builders;
	for (UWarBody* Body : Command.Units)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (IsValid(Unit) && Unit->IsAlive() && Unit->GetSide() == Side.Number && Rules.CanBuild(*Unit, Command.What))
		{
			Builders.AddUnique(Unit);
		}
	}
	if (Builders.IsEmpty())
	{
		return TEXT("Needs a unit that can build this");
	}
	if (const FString Why = Rules.WhyNotBuild(Side.Number, Command.What); !Why.IsEmpty())
	{
		return Why;
	}
	FString Last = TEXT("The wall stands there already");
	TArray<FVector> Places;
	for (const FVector& Each : Line(Command.Place, Command.To, Command.Number))
	{
		if (Stands(Side.Number, Command.What, Each))
		{
			continue;
		}
		const FString Why = WhyNotPiece(Side.Number, Command.What, Each);
		Why.IsEmpty() ? (void)Places.Add(Rules.Snap(Command.What, Each, 0)) : (void)(Last = Why);
	}
	if (Places.IsEmpty())
	{
		return Last;
	}
	if (Side.Has(EWarCheat::Instant))
	{
		for (const FVector& Each : Places)
		{
			if (!Side.Pay(Rules.Price(Side.Number, Plan.At(1).Cost)))
			{
				break;
			}
			Rules.SpawnBuilding(Command.What, Side.Number, Each, 0, true);
		}
		return FString();
	}
	// Who stands nearer to its beginning takes the first part; each begins at the end of his part that is nearer to him.
	const auto Nearest = [&](const UWarUnit* Unit)
	{
		int32 Best = 0;
		for (int32 Index = 1; Index < Places.Num(); ++Index)
		{
			Best = FVector::DistSquared2D(Places[Index], Unit->Place()) < FVector::DistSquared2D(Places[Best], Unit->Place()) ? Index : Best;
		}
		return Best;
	};
	Builders.StableSort([&](const UWarUnit& A, const UWarUnit& B) { return Nearest(&A) < Nearest(&B); });
	const int32 Parts = FMath::Min(Builders.Num(), Places.Num());
	for (int32 Part = 0; Part < Parts; ++Part)
	{
		const int32 From = Places.Num() * Part / Parts, End = Places.Num() * (Part + 1) / Parts;
		TArray<FVector> Own(Places.GetData() + From, End - From);
		UWarUnit& Unit = *Builders[Part];
		if (FVector::DistSquared2D(Own.Last(), Unit.Place()) < FVector::DistSquared2D(Own[0], Unit.Place()))
		{
			Algo::Reverse(Own);
		}
		for (int32 Index = 0; Index < Own.Num(); ++Index)
		{
			FWarOrder Order;
			Order.Kind = EWarOrder::Build;
			Order.What = Command.What;
			Order.Place = Own[Index];
			Order.bWaits = true;
			Unit.Give(Order, Command.bQueue || Index > 0);
		}
	}
	return FString();
}
