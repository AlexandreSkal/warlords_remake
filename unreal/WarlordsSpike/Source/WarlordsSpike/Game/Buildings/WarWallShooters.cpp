#include "Game/Buildings/WarWallShooters.h"

#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Buildings/WarGarrison.h"
#include "Game/Buildings/WarWalls.h"
#include "Game/Combat/WarCombat.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"

namespace
{
	constexpr float Door = 100.f; // cm from a block at which a unit goes in

	bool HasWalkway(const UWarBuilding& Piece) { return Piece.Plan().Walkway > 0.f && Piece.IsAlive() && Piece.IsFinished(); }

	/** The nearest to At, or null. */
	UWarBuilding* Nearest(TConstArrayView<UWarBuilding*> Of, const FVector& At)
	{
		UWarBuilding* Best = nullptr;
		for (UWarBuilding* Each : Of)
		{
			Best = !Best || FVector::DistSquared2D(Each->Place(), At) < FVector::DistSquared2D(Best->Place(), At) ? Each : Best;
		}
		return Best;
	}
}

UWarBuilding* UWarWallShooters::FPost::From() const
{
	if (!bUp)
	{
		return Door.Get();
	}
	for (const TWeakObjectPtr<UWarBuilding>& Each : Pieces)
	{
		if (Each.IsValid()) { return Each.Get(); }
	}
	return nullptr;
}

bool UWarWallShooters::FPost::Stands() const
{
	FVector Middle = FVector::ZeroVector;
	for (const TWeakObjectPtr<UWarBuilding>& Each : Pieces)
	{
		if (!Each.IsValid() || !Each->IsAlive() || Each->GetSide() != Unit->GetSide()) { return false; }
		Middle += Each->Place() / Pieces.Num();
	}
	return FVector::Dist2D(Middle, At) < 10.0; // buildings of another size stand elsewhere
}

bool UWarWallShooters::IsShooter(const UWarUnit& Unit)
{
	const FWarArms& Arms = FWarArms::Of(Unit.UnitType());
	return !UWarGarrison::KindOf(Unit).IsNone() && Arms.Missile && !Arms.bFlies;
}

bool UWarWallShooters::MayClimb(const UWarUnit& Unit, const UWarBuilding& Piece)
{
	return HasWalkway(Piece) && Piece.GetSide() == Unit.GetSide() && IsShooter(Unit);
}

TArray<FWarWallPlace> UWarWallShooters::Places(const UWarBuilding& Piece) const
{
	TArray<FWarWallPlace> Made;
	if (Piece.Plan().Walkway <= 0.f)
	{
		return Made;
	}
	const UWarWalls& Walls = *GetWorld()->GetSubsystem<UWarWalls>();
	const TArray<UWarBuilding*> All = Walls.Joined(Piece);
	const auto Top = [](TConstArrayView<UWarBuilding*> Pieces)
	{
		FVector At = FVector::ZeroVector;
		for (const UWarBuilding* Each : Pieces) { At += (Each->Place() + FVector(0.f, 0.f, Each->Plan().Walkway)) / Pieces.Num(); }
		return At;
	};
	TSet<const UWarBuilding*> Taken;
	for (const FPost& Post : Posts)
	{
		if (!Post.Unit.IsValid() || !Post.Pieces.ContainsByPredicate([&](const TWeakObjectPtr<UWarBuilding>& Each) { return Each.IsValid() && All.Contains(Each.Get()); }))
		{
			continue;
		}
		FWarWallPlace& Place = Made.AddDefaulted_GetRef();
		for (const TWeakObjectPtr<UWarBuilding>& Each : Post.Pieces)
		{
			if (Each.IsValid()) { Place.Pieces.Add(Each.Get()); Taken.Add(Each.Get()); }
		}
		Place.At = Post.At;
		Place.bAlongX = Place.Pieces.Num() < 2 || FMath::Abs(Place.Pieces[0]->Place().X - Place.Pieces[1]->Place().X) > 1.0;
		Place.Unit = Post.Unit.Get();
	}
	// Those who stand keep their sections; the rest of each run is shared out from its beginning.
	const int32 Each = FMath::Max(int32(FWarCatalog::Get().Number(TEXT("wall-shooters"), TEXT("sections"))), 1);
	for (const TArray<UWarBuilding*>& Run : Walls.Runs(All))
	{
		TArray<UWarBuilding*> Free;
		for (UWarBuilding* Section : Run)
		{
			if (Taken.Contains(Section))
			{
				Free.Reset();
				continue;
			}
			Free.Add(Section);
			if (Free.Num() == Each)
			{
				Made.Add({Free, Top(Free), Walls.ShapeOf(*Section) == EWarWallShape::AlongX, nullptr});
				Free.Reset();
			}
		}
	}
	return Made;
}

void UWarWallShooters::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	if (!Match)
	{
		return;
	}
	Match->Teach(EWarOrder::Climb, [this](UWarUnit& Unit, FWarOrder& Order, float) { return Climb(Unit, Order); });
	Match->TeachClick(74, [this](const UWarUnit& Unit, UWarBody* Target, const FVector& Place, FWarOrder& Out)
	{
		const UWarBuilding* Piece = Cast<UWarBuilding>(Target);
		Out.Kind = EWarOrder::Climb;
		Out.Target = Target;
		Out.Place = Place;
		return Piece && MayClimb(Unit, *Piece) && !Places(*Piece).IsEmpty();
	});
	Match->TeachCommand(TEXT("unload"), [](const FWarCommand& Command)
	{
		const UWarBuilding* Piece = Cast<UWarBuilding>(Command.Subject.Get());
		return IsValid(Piece) && Piece->Plan().Walkway > 0.f;
	}, [this](AWarSide& Side, const FWarCommand& Command)
	{
		const UWarBuilding& Piece = *Cast<UWarBuilding>(Command.Subject.Get());
		if (!Piece.IsAlive() || Piece.GetSide() != Side.Number)
		{
			return FString(TEXT("Not your building"));
		}
		const UWarBody* Only = Command.Units.IsEmpty() ? nullptr : Command.Units[0].Get();
		bool bAny = false;
		for (const FWarWallPlace& Each : Places(Piece))
		{
			if (Each.Unit && (Command.Units.IsEmpty() || Each.Unit == Only))
			{
				bAny = true;
				Each.Unit->Stop();
				Down(*Each.Unit);
			}
		}
		return bAny ? FString() : FString(TEXT("Nobody is on the wall"));
	});
	Match->OnOrderEnded.AddWeakLambda(this, [this](UWarUnit& Unit, const FWarOrder& Ended)
	{
		const FPost* Post = Ended.Kind == EWarOrder::Climb ? Find(Unit) : nullptr;
		if (Post && !Post->bUp && Unit.IsAlive())
		{
			Down(Unit); // called back while inside
		}
	});
	const auto Falls = [this](UWarBody& Body, float Loses)
	{
		if (const UWarBuilding* Piece = Cast<UWarBuilding>(&Body); Piece && !Posts.IsEmpty() && !GetWorld()->bIsTearingDown)
		{
			Fall(*Piece, Loses);
		}
	};
	Match->OnDeath.AddWeakLambda(this, [Falls](UWarBody& Body, UWarBody*) { Falls(Body, FWarCatalog::Get().Number(TEXT("garrison"), TEXT("fall-damage"))); });
	Match->OnRemoved.AddWeakLambda(this, [Falls](UWarBody& Body) { Falls(Body, 0.f); });
	Match->OnSideChanged.AddWeakLambda(this, [Falls](UWarBody& Body, int32) { Falls(Body, 0.f); });
	Match->On(EWarPhase::Production).AddWeakLambda(this, [this](float) { Check(); });
}

bool UWarWallShooters::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

EWarStep UWarWallShooters::Climb(UWarUnit& Unit, FWarOrder& Order)
{
	if (FPost* Post = Find(Unit); Post && !Post->bUp && Unit.Inside())
	{
		if (Match->Seconds() < Post->UpAt)
		{
			return EWarStep::Going;
		}
		GoUp(*Post);
		return EWarStep::Done;
	}
	const auto Refuse = [&](const TCHAR* Why)
	{
		Unit.Halt();
		GetWorld()->GetSubsystem<UWarBuildings>()->OnTold.Broadcast(Unit.GetSide(), Why);
		return EWarStep::Done;
	};
	UWarBuilding* Piece = Cast<UWarBuilding>(Order.Target.Get());
	if (!Piece || !MayClimb(Unit, *Piece))
	{
		Unit.Halt();
		return EWarStep::Done;
	}
	const TCHAR* const Full = TEXT("The wall is full");
	if (Order.Seconds <= War::StepSeconds * 1.5f)
	{
		const UWarWalls& Walls = *GetWorld()->GetSubsystem<UWarWalls>();
		const TArray<UWarBuilding*> All = Walls.Joined(*Piece);
		if (UWarBuilding* Under = Cast<UWarBuilding>(Unit.Upon()); Under && All.Contains(Under))
		{
			return GoIn(Unit, *Under, Order.Place) ? EWarStep::Going : Refuse(Full);
		}
		if (!Places(*Piece).ContainsByPredicate([](const FWarWallPlace& Each) { return !Each.Unit; }))
		{
			return Refuse(Full);
		}
		// He goes in at a square block; from now on that is what he walks to.
		Piece = Nearest(All.FilterByPredicate([&](const UWarBuilding* Each) { return HasWalkway(*Each) && Walls.ShapeOf(*Each) == EWarWallShape::Post; }), Unit.Place());
		if (!Piece)
		{
			return Refuse(TEXT("The wall has no way up yet"));
		}
		Order.Target = Piece;
	}
	const EWarWalk Walked = Unit.WalkTo(*Piece, Door);
	if (Walked == EWarWalk::Arrived)
	{
		return GoIn(Unit, *Piece, Order.Place) ? EWarStep::Going : Refuse(Full);
	}
	return Walked == EWarWalk::Walking ? EWarStep::Going : Refuse(TEXT("The unit cannot get to the wall"));
}

bool UWarWallShooters::GoIn(UWarUnit& Unit, UWarBuilding& In, const FVector& Near)
{
	const FWarWallPlace* Best = nullptr;
	const TArray<FWarWallPlace> All = Places(In);
	for (const FWarWallPlace& Each : All)
	{
		if ((!Each.Unit || Each.Unit == &Unit) && (!Best || FVector::DistSquared2D(Each.At, Near) < FVector::DistSquared2D(Best->At, Near)))
		{
			Best = &Each;
		}
	}
	if (!Best)
	{
		return false;
	}
	Posts.RemoveAll([&](const FPost& Each) { return Each.Unit == &Unit; });
	FPost& Post = Posts.AddDefaulted_GetRef();
	Post.Unit = &Unit;
	for (UWarBuilding* Each : Best->Pieces) { Post.Pieces.Add(Each); }
	Post.At = Best->At;
	Post.Door = &In;
	Post.UpAt = Match->Seconds() + FVector::Dist2D(In.Place(), Best->At) / FMath::Max(Unit.Speed(), 1.f);
	Unit.Enter(In);
	return true;
}

void UWarWallShooters::GoUp(FPost& Post)
{
	Post.bUp = true;
	UWarUnit& Unit = *Post.Unit;
	UWarBuilding& Under = *Post.Pieces[0];
	Unit.Climb(Under, Post.At, [this, Who = TWeakObjectPtr<UWarUnit>(&Unit)] { if (Who.IsValid()) { Down(*Who); } });
	Unit.Face(Post.At * 2.0 - GetWorld()->GetSubsystem<UWarWalls>()->Home(Under)); // away from the base
	GetWorld()->GetSubsystem<UWarCombat>()->SetStance(Unit, Unit.Stance); // his post is here now
}

void UWarWallShooters::Down(UWarUnit& Unit, float Loses)
{
	const FPost* Found = Find(Unit);
	if (!Found)
	{
		return;
	}
	const FPost Post = *Found;
	Posts.RemoveAll([&](const FPost& Each) { return Each.Unit == &Unit; });
	if (!Unit.IsAlive())
	{
		return;
	}
	if (const UWarBuilding* From = Post.From())
	{
		Unit.Leave(GetWorld()->GetSubsystem<UWarBuildings>()->Exit(*From, GetWorld()->GetSubsystem<UWarWalls>()->Home(*From)));
	}
	else
	{
		Unit.Leave(Unit.Upon() ? Post.At - FVector(0.f, 0.f, 100.f) : Unit.Place());
	}
	GetWorld()->GetSubsystem<UWarCombat>()->SetStance(Unit, Unit.Stance);
	Unit.Hurt(Loses, nullptr);
}

void UWarWallShooters::Fall(const UWarBuilding& Piece, float Loses)
{
	TArray<UWarUnit*> Falling;
	for (const FPost& Post : Posts)
	{
		if (Post.Unit.IsValid() && (Post.bUp ? Post.Pieces.Contains(&Piece) : Post.Door == &Piece))
		{
			Falling.Add(Post.Unit.Get());
		}
	}
	for (UWarUnit* Unit : Falling)
	{
		const bool bGoingUp = !Unit->Upon();
		Down(*Unit, Loses);
		if (bGoingUp) { Unit->Stop(); }
	}
}

void UWarWallShooters::Check()
{
	TArray<UWarUnit*> Lost;
	Posts.RemoveAll([&](const FPost& Post)
	{
		const UWarUnit* Unit = Post.Unit.Get();
		return !Unit || !Unit->IsAlive() || (Post.bUp ? !Unit->Upon() : !Unit->Inside());
	});
	for (const FPost& Post : Posts)
	{
		if (!Post.Stands()) { Lost.Add(Post.Unit.Get()); }
	}
	for (UWarUnit* Unit : Lost)
	{
		if (!Unit->Upon()) { Unit->Stop(); }
		Down(*Unit);
	}
}
