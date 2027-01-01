#include "Game/Buildings/WarBuildings.h"

#include "Game/WarTiming.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingLook.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarWalls.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Economy/WarMine.h"
#include "Game/Economy/WarTrade.h"
#include "Game/Magic/WarMagic.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "Game/Weather/WarWeather.h"
#include "GameFramework/Actor.h"
#include "NavigationData.h"
#include "NavMesh/RecastNavMesh.h"
#include "NavigationSystem.h"

namespace
{
	const FName Construction(TEXT("construction"));
	const FName ForBuildings(TEXT("buildings"));
	constexpr float Reach = 100.f;         // cm from a building at which a builder is there
	constexpr float Sky = 5000.f;          // cm above and below a place where its ground is looked for
	constexpr float UnitRadius = 35.f;
	constexpr float RepeatAtOnce = 1.f;    // seconds between units made over and over in a test where all comes at once
	constexpr int32 NoArmyLimit = 9999;
	constexpr float Between = 130.f;       // cm between two units that came out

	double Value(const TCHAR* Parameter)
	{
		return FWarCatalog::Get().Number(Construction, Parameter);
	}

	FVector Turned(const FVector2D& Local, int32 Turns)
	{
		return FVector(War::Turned(Local, Turns), 0.0);
	}

	/** The nav mesh, or null in a world that has none yet, as in a test. */
	const ANavigationData* NavMesh(const UWorld* World, const UNavigationSystemV1*& Nav)
	{
		Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(World);
		const ANavigationData* Mesh = Nav ? Nav->GetDefaultNavDataInstance() : nullptr;
		return Mesh && Mesh->GetBounds().IsValid ? Mesh : nullptr;
	}

	/** Whether a way leads out of the nook between buildings and trees that At may be in. */
	bool LeadsOn(const ANavigationData* Mesh, const FVector& At)
	{
		constexpr double Far = 1200.0;
		const ARecastNavMesh* Recast = Cast<ARecastNavMesh>(Mesh);
		TArray<NavNodeRef> Around;
		if (!Recast || !Recast->GetPolysWithinPathingDistance(At, Far * 1.5, Around))
		{
			return !Recast;
		}
		return Around.ContainsByPredicate([&](NavNodeRef Each)
		{
			TArray<FVector> Corners;
			return Recast->GetPolyVerts(Each, Corners) && Corners.ContainsByPredicate([&](const FVector& Corner) { return FVector::Dist2D(Corner, At) > Far; });
		});
	}

	/** The row of instant-summons: Research, Building, Unit, Most at once, Gold for each, Seconds until the next. */
	const TArray<FString>* CallRow(FName What)
	{
		const FWarTable* Table = FWarCatalog::Get().Table(TEXT("instant-summons"), TEXT("calls"));
		return Table ? Table->Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == What; }) : nullptr;
	}

	/** What a player calls a building or a research. */
	FString NameOf(FName Id)
	{
		if (const FWarBuildingType* Building = FWarCatalog::Get().Building(Id))
		{
			return Building->Name;
		}
		for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
		{
			if (const FWarOffer* Found = FWarBuildingPlan::Of(Each.Key).Research(Id))
			{
				return Found->Name;
			}
		}
		return Id.ToString();
	}

	FString NeedsBase(FName Race, int32 Level)
	{
		return TEXT("Needs a ") + (Level > 1 ? FString::Printf(TEXT("level %d "), Level) : FString()) + UWarBuildings::BaseOf(Race);
	}
}

// ---------------------------------------------------------------- Start

void UWarBuildings::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	Match->On(EWarPhase::Production).AddUObject(this, &UWarBuildings::Step);
	Match->Teach(EWarOrder::Build, [this](UWarUnit& Unit, FWarOrder& Order, float Seconds) { return Build(Unit, Order, Seconds); });
	Match->Teach(EWarOrder::Repair, [this](UWarUnit& Unit, FWarOrder& Order, float) { return Repair(Unit, Order); });
	Match->TeachClick(80, [this](const UWarUnit& Unit, UWarBody* Target, const FVector&, FWarOrder& Out) { return ReadClick(Unit, Target, Out); });

	Match->OnOrderEnded.AddWeakLambda(this, [this](UWarUnit& Unit, const FWarOrder& Order)
	{
		const UWarBuilding* Site = Cast<UWarBuilding>(Unit.Inside());
		if (Order.Kind == EWarOrder::Build && Site)
		{
			StepOut(Unit, *Site);
		}
	});
	Match->OnRemoved.AddWeakLambda(this, [this](UWarBody& Body)
	{
		const UWarBuilding* Site = Cast<UWarBuilding>(&Body);
		if (Site && Site->Builder && Site->Builder->Inside() == Site && !GetWorld()->bIsTearingDown)
		{
			StepOut(*Site->Builder, *Site);
		}
	});
	Match->OnAdded.AddWeakLambda(this, [this](UWarBody& Body)
	{
		if (UWarUnit* Unit = Cast<UWarUnit>(&Body))
		{
			SetPace(*Unit);
		}
	});
	Match->OnSideChanged.AddUObject(this, &UWarBuildings::OnSideChanged);
	Match->OnDeath.AddWeakLambda(this, [this](UWarBody& Body, UWarBody* By)
	{
		if (const UWarBuilding* Razed = Cast<UWarBuilding>(&Body); Razed && By && By->GetSide() != Razed->GetSide())
		{
			Reward(By->GetSide(), *Razed);
		}
	});

	Match->TeachCommand(TEXT("place"), [this](AWarSide& Side, const FWarCommand& Command) { return Place(Side, Command); });
	// The rest is asked of one own building.
	const auto Teach = [this](FName Verb, TFunction<FString(AWarSide&, UWarBuilding&, const FWarCommand&)> Do)
	{
		Match->TeachCommand(Verb, [this, Do](AWarSide& Side, const FWarCommand& Command)
		{
			UWarBuilding* Building = Cast<UWarBuilding>(Command.Subject.Get());
			if (!Building || !Building->IsAlive() || Building->GetSide() != Side.Number)
			{
				return FString(TEXT("Not your building"));
			}
			const FString Why = Do(Side, *Building, Command);
			CountArmy(Side);
			return Why;
		});
	};
	Teach(TEXT("train"), [this](AWarSide& Side, UWarBuilding& Building, const FWarCommand& Command)
	{
		const FWarOffer* Offer = Building.Plan().Training(Command.What);
		if (Command.Number == 1 && Offer && !Offer->Most)
		{
			if (!Building.Repeats.Remove(Command.What))
			{
				Building.Repeats.Add(Command.What);
			}
			return FString();
		}
		const FString Why = WhyNotTrain(Building, Command.What);
		if (Why.IsEmpty())
		{
			Add(Side, Building, Offer->Id, Price(Side.Number, Offer->Cost, Offer->Id), Takes(Side.Number, *Offer));
		}
		return Why;
	});
	Teach(TEXT("research"), [this](AWarSide& Side, UWarBuilding& Building, const FWarCommand& Command)
	{
		const FString Why = WhyNotResearch(Building, Command.What);
		if (Why.IsEmpty())
		{
			const FWarOffer& Offer = *Building.Plan().Research(Command.What);
			Add(Side, Building, Offer.Id, Price(Side.Number, Offer.Cost, Offer.Id), Takes(Side.Number, Offer) * FWarComputerLevel::Of(&Side).Research);
		}
		return Why;
	});
	Teach(TEXT("upgrade"), [this](AWarSide& Side, UWarBuilding& Building, const FWarCommand&)
	{
		const FString Why = WhyNotUpgrade(Building);
		if (Why.IsEmpty())
		{
			const FWarBuildingLevel& Next = Building.Plan().At(Building.Level + 1);
			Add(Side, Building, Building.Type, Price(Side.Number, Next.Cost), Next.Seconds);
		}
		return Why;
	});
	Teach(TEXT("cancel"), [this](AWarSide& Side, UWarBuilding& Building, const FWarCommand& Command) { return Cancel(Side, Building, Command.Number); });
	Teach(TEXT("repair"), [this](AWarSide& Side, UWarBuilding& Building, const FWarCommand& Command) { return StartRepair(Side, Building, Command.Number == 1); });
	Teach(TEXT("power"), [this](AWarSide& Side, UWarBuilding& Building, const FWarCommand& Command) { return Call(Side, Building, Command.What); });
	Match->TeachCommand(TEXT("brew"), [this](AWarSide& Side, const FWarCommand& Command) { return Brew(Side, Command.Units); });
	Teach(TEXT("rally"), [](AWarSide&, UWarBuilding& Building, const FWarCommand& Command)
	{
		Building.bHasRally = true;
		Building.Rally = Command.Place;
		return FString();
	});
	Teach(TEXT("leave"), [](AWarSide&, UWarBuilding& Building, const FWarCommand&)
	{
		if (!Building.Builder)
		{
			return FString(TEXT("Nobody works there"));
		}
		Building.Builder->Stop();
		return FString();
	});
	Match->TeachCommand(TEXT("raze"), [this](AWarSide& Side, const FWarCommand& Command)
	{
		UWarBody* Body = Command.Subject;
		if (!Body || !Body->IsAlive() || Body->GetSide() != Side.Number || !Body->IsA<UWarBuilding>())
		{
			return FString(TEXT("Not your building"));
		}
		Reward(Side.Number, *CastChecked<UWarBuilding>(Body));
		Body->Hurt(Body->Hits, nullptr);
		CountArmy(Side);
		return FString();
	});
}

bool UWarBuildings::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

UWarBuilding* UWarBuildings::SpawnBuilding(FName Type, int32 Side, const FVector& At, int32 Turns, bool bFinished)
{
	const FWarBuildingType* Sheet = FWarCatalog::Get().Building(Type);
	if (!Sheet)
	{
		UE_LOG(LogWar, Error, TEXT("No building %s in content/balance/buildings"), *Type.ToString());
		return nullptr;
	}
	FActorSpawnParameters How;
	How.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AActor* Actor = GetWorld()->SpawnActor<AActor>(WarBuildingLook::ClassOf(Type), FTransform(FRotator(0.f, 45.f * (Turns & 7), 0.f), Snap(Type, At, Turns)), How);
	Actor->SetReplicates(true);
	UWarBuilding* Made = NewObject<UWarBuilding>(Actor);
	Made->Setup(*Sheet, Side);
	Made->Built = bFinished ? 1.f : 0.f;
	Refit(*Made);
	if (!bFinished)
	{
		Made->Hits = 1.f;
	}
	Made->RegisterComponent();
	// Own builders may stand where it comes; nobody is walled in.
	const TArray<TObjectPtr<UWarBody>> Now = Match->Bodies();
	for (UWarBody* Body : Now)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (Unit && Unit->IsAlive() && Unit->IsOnMap() && Made->DistanceTo(Unit->Place()) <= 0.f)
		{
			const FVector Out = Exit(*Made, Unit->Place());
			Unit->GetOwner()->SetActorLocation(FVector(Out.X, Out.Y, Out.Z + Unit->GetOwner()->GetSimpleCollisionHalfHeight()), false, nullptr, ETeleportType::TeleportPhysics);
		}
	}
	return Made;
}

// ---------------------------------------------------------------- Placing

bool UWarBuildings::Ground(const FVector& At, double& Height) const
{
	// Units are pawns and buildings are WorldDynamic, so only the land, rocks and trees answer.
	FHitResult Hit;
	const FVector Up(0.f, 0.f, Sky);
	if (!GetWorld()->LineTraceSingleByObjectType(Hit, At + Up, At - Up, FCollisionObjectQueryParams(ECC_WorldStatic)))
	{
		return false;
	}
	Height = Hit.ImpactPoint.Z;
	return true;
}

FVector UWarBuildings::Snap(FName Type, const FVector& At, int32 Turns) const
{
	const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Type);
	const bool bAslant = Turns & 1;
	const FIntPoint Size = Turns & 2 ? FIntPoint(Plan.Size.Y, Plan.Size.X) : Plan.Size;
	const auto Side = [&](double Where, int32 Cells)
	{
		if (bAslant)
		{
			return FMath::RoundToDouble(Where / War::BuildCell() * 2.0) * War::BuildCell() * 0.5;
		}
		return Cells % 2 ? (FMath::FloorToDouble(Where / War::BuildCell()) + 0.5) * War::BuildCell() : FMath::RoundToDouble(Where / War::BuildCell()) * War::BuildCell();
	};
	FVector Place(Side(At.X, Size.X), Side(At.Y, Size.Y), At.Z);
	if (!Plan.Wall.IsNone() && !bAslant)
	{
		// Between two places of the grid of walls along a gate, on one of them otherwise.
		const auto OnWalls = [&](double Where, bool bBetween) { return bBetween ? (FMath::FloorToDouble(Where / UWarWalls::Step()) + 0.5) * UWarWalls::Step() : FMath::RoundToDouble(Where / UWarWalls::Step()) * UWarWalls::Step(); };
		Place.X = OnWalls(At.X, Plan.bGate && (Turns & 2));
		Place.Y = OnWalls(At.Y, Plan.bGate && !(Turns & 2));
	}
	double Sum = 0.0;
	int32 Found = 0;
	for (const FVector2D& Cell : Plan.Cells)
	{
		double Height = 0.0;
		if (Ground(Place + Turned(Cell, Turns), Height))
		{
			Sum += Height;
			++Found;
		}
	}
	Place.Z = Found ? Sum / Found : At.Z;
	return Place;
}

float UWarBuildings::Takes(int32 Number, const FWarOffer& Offer) const
{
	const UWarUnit* Hero = Match->Hero(Number);
	return Offer.Seconds * (Hero ? float(Hero->Learned().Share(TEXT("train-time"), Offer.Id)) : 1.f);
}

FWarCost UWarBuildings::Price(int32 Number, const FWarCost& Sheet, FName What) const
{
	const AWarSide* Side = Match->Side(Number);
	if (Side && Side->Has(EWarCheat::Free))
	{
		return FWarCost();
	}
	const FName Merchant(TEXT("merchant"));
	const FWarTable* Table = FWarCatalog::Get().Table(Merchant, TEXT("cost"));
	const UWarUnit* Hero = Match->Hero(Number);
	const int32 Fixed = FWarComputerLevel::Of(Side).Merchant;
	const int32 Percent = Table && (Hero || Fixed >= 0) ? Table->At(double(Fixed >= 0 ? Fixed : Hero->UnitType().Skill(EWarSkill::Merchant) + Hero->Learned().Items.Bonus(EWarSkill::Merchant) + GetWorld()->GetSubsystem<UWarCombat>()->Charmed(*Hero, TEXT("merchant")))) : FWarCatalog::Get().Number(Merchant, TEXT("without-hero"));
	const double Share = Hero && !What.IsNone() ? Hero->Learned().Share(TEXT("price"), FWarCatalog::Get().Unit(What) ? What : FName(TEXT("research"))) : 1.0;
	FWarCost Made;
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		const int32 Whole = Sheet[EWarResource(Index)];
		Made[EWarResource(Index)] = Whole > 0 ? FMath::Max(FMath::FloorToInt32(Whole * Percent / 100 * Share + UE_KINDA_SMALL_NUMBER), 1) : 0;
	}
	return Made;
}

FString UWarBuildings::Lacks(const AWarSide& Side, const FWarCost& Price) const
{
	TArray<FString> Parts;
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		const EWarResource Kind = EWarResource(Index);
		if (Side.Stock[Kind] < Price[Kind])
		{
			Parts.Add(FString::Printf(TEXT("%d %s"), Price[Kind] - Side.Stock[Kind], War::Name(Kind)));
		}
	}
	return Parts.IsEmpty() ? FString() : TEXT("Needs ") + FString::Join(Parts, TEXT(", ")) + TEXT(" more");
}

FString UWarBuildings::WhyNotBuild(int32 Number, FName Type, bool bPrice) const
{
	const FWarBuildingType* Sheet = FWarCatalog::Get().Building(Type);
	const AWarSide* Side = Match->Side(Number);
	if (!Sheet || !Side || Sheet->Race != Side->Race)
	{
		return TEXT("Your race does not build this");
	}
	const FWarBuildingLevel& First = FWarBuildingPlan::Of(Type).At(1);
	const bool bUnlocked = Side->Has(EWarCheat::Unlocked);
	if (!bUnlocked && BaseLevel(Number) < First.BaseLevel)
	{
		return NeedsBase(Side->Race, First.BaseLevel);
	}
	for (const FName Id : Sheet->Requires)
	{
		if (!bUnlocked && !Side->Known.Contains(Id) && !HasFinished(Number, Id))
		{
			return (FWarCatalog::Get().Building(Id) ? TEXT("Needs a ") : TEXT("Needs ")) + NameOf(Id);
		}
	}
	return bPrice ? Lacks(*Side, Price(Number, First.Cost)) : FString();
}

FString UWarBuildings::WhyNotPlace(int32 Number, FName Type, const FVector& At, int32 Turns, bool bPrice) const
{
	const FString Why = WhyNotBuild(Number, Type, bPrice);
	if (!Why.IsEmpty())
	{
		return Why;
	}
	const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Type);
	const FVector Place = Snap(Type, At, Turns);
	const FIntPoint Size = Plan.Size;
	if (Plan.bGate && (Turns & 1))
	{
		return TEXT("A gate does not stand aslant");
	}
	const TArray<UWarBuilding*> Replaced = GetWorld()->GetSubsystem<UWarWalls>()->Replaced(Number, Type, At, Turns);
	double Height = 0.0;
	// The cells around it out to the margin of the map must be land.
	const int32 Edge = FMath::RoundToInt32(Value(TEXT("map-edge")));
	for (int32 X = -Edge; X < Size.X + Edge; ++X)
	{
		for (int32 Y = -Edge; Y < Size.Y + Edge; ++Y)
		{
			const bool bInside = X >= 0 && X < Size.X && Y >= 0 && Y < Size.Y;
			if (!bInside && !Ground(Place + Turned(FVector2D(X + 0.5 - Size.X * 0.5, Y + 0.5 - Size.Y * 0.5) * War::BuildCell(), Turns), Height))
			{
				return TEXT("Too near the edge of the map");
			}
		}
	}
	// Between buildings the whole boxes count (T569).
	const FWarPlot Own = Plan.Plot(Place, Turns);
	for (const UWarBody* Body : Match->Bodies())
	{
		const UWarBuilding* Other = Cast<UWarBuilding>(Body);
		if (IsValid(Other) && Other->IsAlive() && !Replaced.Contains(Other) && Own.Overlaps(Other->Plot()))
		{
			return TEXT("Another building is in the way");
		}
	}
	const UNavigationSystemV1* Nav = nullptr;
	const ANavigationData* Mesh = NavMesh(GetWorld(), Nav);
	double Low = MAX_dbl;
	double High = -MAX_dbl;
	for (const FVector2D& Cell : Plan.Cells)
	{
		FVector Middle = Place + Turned(Cell, Turns);
		if (!Ground(Middle, Height))
		{
			return TEXT("Too near the edge of the map");
		}
		Middle.Z = Height;
		Low = FMath::Min(Low, Height);
		High = FMath::Max(High, Height);
		bool bWalls = false; // beside a building the nav mesh ends early
		for (const UWarBody* Body : Match->Bodies())
		{
			if (!IsValid(Body) || !Body->IsAlive() || !Body->IsOnMap())
			{
				continue;
			}
			if (Body->IsA<UWarBuilding>())
			{
				bWalls |= Body->DistanceTo(Middle) < War::BuildCell();
				continue;
			}
			if (const UWarUnit* Up = Cast<UWarUnit>(Body); Up && Up->Upon())
			{
				continue;
			}
			const FVector2D Away = War::Turned(FVector2D(Body->Place() - Middle), -Turns).GetAbs();
			const FVector2D Out(FMath::Max(Away.X - War::BuildCell() * 0.5, 0.0), FMath::Max(Away.Y - War::BuildCell() * 0.5, 0.0));
			if (Out.Size() < Body->Radius() - 1.f)
			{
				const UWarUnit* Unit = Cast<UWarUnit>(Body);
				if (!Unit)
				{
					return TEXT("A mine is in the way");
				}
				if (Unit->GetSide() != Number || !CanBuild(*Unit))
				{
					return TEXT("A unit is in the way");
				}
			}
		}
		FNavLocation Near;
		if (Mesh && !bWalls && !Nav->ProjectPointToNavigation(Middle, Near, FVector(60.f, 60.f, 500.f), Mesh))
		{
			return TEXT("Nobody can stand on this ground");
		}
	}
	return High - Low > Value(TEXT("level-height")) ? FString(TEXT("The ground is not level")) : FString();
}

bool UWarBuildings::CanBuild(const UWarUnit& Unit, FName Type) const
{
	const FWarTable* Skills = FWarCatalog::Get().Table(Construction, TEXT("builder-skill"));
	const bool bBuilder = Skills && Skills->Rows.ContainsByPredicate([&](const TArray<FString>& Row) { return Unit.Has(FName(*Row[0])); });
	return bBuilder && (Type.IsNone() || FWarBuildingPlan::Of(Type).bHeroBuilds || !Unit.Has(TEXT("hero")));
}

float UWarBuildings::BuildSeconds(const UWarUnit& Unit, FName Type) const
{
	double Skill = Value(TEXT("skill-base"));
	if (const FWarTable* Skills = FWarCatalog::Get().Table(Construction, TEXT("builder-skill")))
	{
		const TArray<FString>* Row = Skills->Rows.FindByPredicate([&](const TArray<FString>& Each) { return Unit.Has(FName(*Each[0])); });
		Skill = Row ? FCString::Atod(*(*Row)[1]) : Skill;
	}
	const double Share = FMath::Max(1.0 - (Skill - Value(TEXT("skill-base"))) * Value(TEXT("skill-share")), 0.1);
	return FWarBuildingPlan::Of(Type).At(1).Seconds * Share * GetWorld()->GetSubsystem<UWarMagic>()->BuildTimes(Unit.GetSide()) * (1.0 + Learned(Unit.GetSide(), TEXT("build-time"), nullptr, ForBuildings));
}

FString UWarBuildings::Place(AWarSide& Side, const FWarCommand& Command)
{
	UWarUnit* Best = nullptr;
	for (UWarBody* Body : Command.Units)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (Unit && Unit->IsAlive() && Unit->GetSide() == Side.Number && CanBuild(*Unit, Command.What)
			&& (!Best || FVector::DistSquared2D(Unit->Place(), Command.Place) < FVector::DistSquared2D(Best->Place(), Command.Place)))
		{
			Best = Unit;
		}
	}
	if (!Best)
	{
		return TEXT("Needs a unit that can build this");
	}
	const FString Why = WhyNotPlace(Side.Number, Command.What, Command.Place, Command.Number);
	if (Why.IsEmpty() && Side.Has(EWarCheat::Instant))
	{
		// It stands on the spot; the builder goes on with what he does.
		Side.Pay(Price(Side.Number, FWarBuildingPlan::Of(Command.What).At(1).Cost));
		GetWorld()->GetSubsystem<UWarWalls>()->MakeRoom(Side.Number, Command.What, Command.Place, Command.Number);
		SpawnBuilding(Command.What, Side.Number, Command.Place, Command.Number, true);
		CountArmy(Side);
	}
	else if (Why.IsEmpty())
	{
		FWarOrder Order;
		Order.Kind = EWarOrder::Build;
		Order.What = Command.What;
		Order.Place = Snap(Command.What, Command.Place, Command.Number);
		Order.Number = Command.Number;
		Best->Give(Order, Command.bQueue);
	}
	return Why;
}

// ---------------------------------------------------------------- Builders

EWarStep UWarBuildings::Build(UWarUnit& Unit, FWarOrder& Order, float Seconds)
{
	const auto Refuse = [&](const FString& Why)
	{
		OnTold.Broadcast(Unit.GetSide(), Why);
		return EWarStep::Done;
	};
	UWarBuilding* Site = Cast<UWarBuilding>(Order.Target.Get());
	if (!Site)
	{
		if (!CanBuild(Unit, Order.What))
		{
			return EWarStep::Done;
		}
		const float Near = FWarBuildingPlan::Of(Order.What).Size.GetMax() * War::BuildCell() * 0.5f + Reach;
		const EWarWalk Walked = Unit.Walk(Order.Place, Near);
		if (Walked != EWarWalk::Arrived)
		{
			return Walked == EWarWalk::Walking ? EWarStep::Going : Refuse(TEXT("The builder cannot get there"));
		}
		// Things may have changed on the way; only now is it paid.
		if (Order.bWaits)
		{
			if (GetWorld()->GetSubsystem<UWarWalls>()->Stands(Unit.GetSide(), Order.What, Order.Place))
			{
				return EWarStep::Done; // another built it
			}
			if (const FString Lack = Lacks(*Match->Side(Unit.GetSide()), Price(Unit.GetSide(), FWarBuildingPlan::Of(Order.What).At(1).Cost)); !Lack.IsEmpty())
			{
				if (!Order.bTold)
				{
					Order.bTold = true;
					OnTold.Broadcast(Unit.GetSide(), NameOf(Order.What) + TEXT(": ") + Lack);
				}
				return EWarStep::Going;
			}
		}
		const FString Why = WhyNotPlace(Unit.GetSide(), Order.What, Order.Place, Order.Number);
		if (!Why.IsEmpty() || !Match->Side(Unit.GetSide())->Pay(Price(Unit.GetSide(), FWarBuildingPlan::Of(Order.What).At(1).Cost)))
		{
			return Refuse(Why);
		}
		GetWorld()->GetSubsystem<UWarWalls>()->MakeRoom(Unit.GetSide(), Order.What, Order.Place, Order.Number);
		Site = SpawnBuilding(Order.What, Unit.GetSide(), Order.Place, Order.Number, false);
		Order.Target = Site;
		Site->Builder = &Unit;
		Unit.Enter(*Site);
		return EWarStep::Going;
	}
	if (!Site->IsAlive() || Site->IsFinished() || Site->GetSide() != Unit.GetSide() || !CanBuild(Unit, Site->Type))
	{
		return EWarStep::Done;
	}
	if (Unit.Inside() != Site)
	{
		if (Site->Builder)
		{
			return Refuse(TEXT("Another builder works there"));
		}
		const EWarWalk Walked = Unit.WalkTo(*Site, Reach);
		if (Walked != EWarWalk::Arrived)
		{
			return Walked == EWarWalk::Walking ? EWarStep::Going : Refuse(TEXT("The builder cannot get there"));
		}
		Site->Builder = &Unit;
		Unit.Enter(*Site);
	}
	const float Share = Seconds / FMath::Max(BuildSeconds(Unit, Site->Type), Seconds);
	Site->Built = Site->Built + Share > 1.f - UE_KINDA_SMALL_NUMBER ? 1.f : Site->Built + Share;
	Site->Heal(Site->MaxHits * Share);
	Site->Show();
	return Site->IsFinished() ? EWarStep::Done : EWarStep::Going;
}

void UWarBuildings::StepOut(UWarUnit& Builder, const UWarBuilding& From) const
{
	const_cast<UWarBuilding&>(From).Builder = nullptr;
	// Beside a wall it stays on the side of the base.
	Builder.Leave(Exit(From, From.Plan().Wall.IsNone() ? From.Place() + From.GetOwner()->GetActorForwardVector() * 10000.f : GetWorld()->GetSubsystem<UWarWalls>()->Home(From)));
}

EWarStep UWarBuildings::Repair(UWarUnit& Unit, FWarOrder& Order)
{
	UWarBuilding* Building = Cast<UWarBuilding>(Order.Target.Get());
	if (!Building || !Building->IsAlive() || Building->GetSide() != Unit.GetSide())
	{
		return EWarStep::Done;
	}
	const EWarWalk Walked = Unit.WalkTo(*Building, Reach);
	if (Walked == EWarWalk::Walking)
	{
		return EWarStep::Going;
	}
	const FString Why = Walked == EWarWalk::Arrived ? StartRepair(*Match->Side(Unit.GetSide()), *Building, false) : FString(TEXT("The builder cannot get there"));
	if (!Why.IsEmpty())
	{
		OnTold.Broadcast(Unit.GetSide(), Why);
	}
	return EWarStep::Done;
}

bool UWarBuildings::ReadClick(const UWarUnit& Unit, UWarBody* Target, FWarOrder& Out) const
{
	UWarBuilding* Building = Cast<UWarBuilding>(Target);
	if (!Building || !Building->IsAlive() || Building->GetSide() != Unit.GetSide() || !CanBuild(Unit, Building->Type))
	{
		return false;
	}
	const bool bHelp = !Building->IsFinished() && !Building->Builder;
	const bool bMend = Building->IsFinished() && Building->Hits < Building->MaxHits && Building->RepairLeft <= 0.f && NeverRepairs(Match->Side(Unit.GetSide())->Race).IsEmpty();
	Out.Kind = bHelp ? EWarOrder::Build : EWarOrder::Repair;
	Out.Target = Building;
	return bHelp || bMend;
}

void UWarBuildings::Resize(int32 Percent)
{
	const float Was = War::BuildCell();
	War::SetBuildPercent(Percent);
	const float Times = War::BuildCell() / Was;
	if (FMath::IsNearlyEqual(Times, 1.f))
	{
		return;
	}
	TArray<UWarBody*> Solid;
	for (UWarBody* Body : Match->Bodies())
	{
		if (!IsValid(Body))
		{
			continue;
		}
		if (AWarMineSite* Site = Cast<AWarMineSite>(Body->GetOwner()))
		{
			Site->Resize(Times); // in ruins as well: it comes back
			Solid.Add(Body);
		}
		else if (Body->IsA<UWarBuilding>() && Body->IsAlive())
		{
			AActor* Actor = Body->GetOwner(); // its walls, flags and lamps hang on it
			Actor->SetActorScale3D(Actor->GetActorScale3D() * Times);
			Solid.Add(Body);
		}
	}
	GetWorld()->GetSubsystem<UWarSight>()->Resize(Times);
	for (UWarBody* Body : Match->Bodies())
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (!IsValid(Unit) || !Unit->IsAlive() || !Unit->IsOnMap())
		{
			continue;
		}
		for (const UWarBody* Each : Solid)
		{
			const FVector From = Unit->Place();
			if (Each->DistanceTo(From) >= UnitRadius)
			{
				continue;
			}
			const UWarBuilding* Building = Cast<UWarBuilding>(Each);
			const FVector Away = (From - Each->Place()).GetSafeNormal2D(UE_SMALL_NUMBER, FVector::ForwardVector);
			FVector Out = Building ? Exit(*Building, From) : Each->Place() + Away * (Each->Radius() + 2.f * UnitRadius);
			double Height = Out.Z;
			Ground(Out, Height);
			Out.Z = Height + Unit->GetOwner()->GetSimpleCollisionHalfHeight() + 2.f;
			Unit->GetOwner()->SetActorLocation(Out, false, nullptr, ETeleportType::TeleportPhysics);
			break;
		}
	}
}

FVector UWarBuildings::Exit(const UWarBuilding& Building, const FVector& To) const
{
	const UNavigationSystemV1* Nav = nullptr;
	const ANavigationData* Mesh = NavMesh(GetWorld(), Nav);
	const FVector Place = Building.Place();
	const int32 Turns = Building.Turns();
	const FVector2D Half = FVector2D(Building.Plan().Size) * War::BuildCell() * 0.5;
	const auto Free = [&](FVector& At)
	{
		double Height = 0.0;
		FNavLocation Near;
		if (!Ground(At, Height) || FMath::Abs(Height - Place.Z) > 300.0)
		{
			return false;
		}
		At.Z = Height;
		if (Mesh && !Nav->ProjectPointToNavigation(At, Near, FVector(40.f, 40.f, 300.f), Mesh))
		{
			return false;
		}
		return !Match->Bodies().ContainsByPredicate([&](const UWarBody* Body)
		{
			return IsValid(Body) && Body != &Building && Body->IsAlive() && Body->IsOnMap() && Body->DistanceTo(At) < UnitRadius;
		});
	};
	for (int32 Ring = 0; Ring < 5; ++Ring)
	{
		// Places along the four sides, the nearest to where it wants to go first.
		const FVector2D Out = Half + FVector2D(Value(TEXT("building-exit")) + UnitRadius + Ring * Between);
		TArray<FVector> Places;
		for (int32 Axis = 0; Axis < 2; ++Axis)
		{
			const int32 Steps = FMath::FloorToInt32(Out[1 - Axis] / Between);
			for (int32 Step = -Steps; Step <= Steps; ++Step)
			{
				for (const double Way : {-1.0, 1.0})
				{
					FVector2D Each;
					Each[Axis] = Way * Out[Axis];
					Each[1 - Axis] = Step * Between;
					Places.Add(Place + Turned(Each, Turns));
				}
			}
		}
		Places.Sort([&](const FVector& A, const FVector& B) { return FVector::DistSquared2D(A, To) < FVector::DistSquared2D(B, To); });
		for (FVector& Each : Places)
		{
			if (Free(Each) && (!Mesh || LeadsOn(Mesh, Each)))
			{
				return Each;
			}
		}
	}
	return Place + Turned(FVector2D(Half.X + UnitRadius + Reach, 0.0), Turns); // walled in all round: at least outside
}

// ---------------------------------------------------------------- Work

FString UWarBuildings::WhyNot(const UWarBuilding& Building, const FWarOffer& Offer) const
{
	const AWarSide* Side = Match->Side(Building.GetSide());
	if (!Side || !Building.IsAlive())
	{
		return TEXT("The building belongs to nobody");
	}
	if (Side->Has(EWarCheat::Unlocked))
	{
		return FString();
	}
	if (Building.Level < Offer.Level)
	{
		return FString::Printf(TEXT("Needs a level %d %s"), Offer.Level, *NameOf(Building.Type));
	}
	for (const FName Id : Offer.Requires)
	{
		if (!Side->Known.Contains(Id) && !HasFinished(Side->Number, Id))
		{
			return (FWarCatalog::Get().Building(Id) ? TEXT("Needs a ") : TEXT("Needs ")) + NameOf(Id);
		}
	}
	return BaseLevel(Side->Number) < Offer.BaseLevel ? NeedsBase(Side->Race, Offer.BaseLevel) : FString();
}

FString UWarBuildings::WhyNotTrain(const UWarBuilding& Building, FName What) const
{
	const FWarOffer* Offer = Building.Plan().Training(What);
	if (!Offer)
	{
		return TEXT("This building does not train it");
	}
	const FString Why = WhyNot(Building, *Offer);
	if (!Why.IsEmpty())
	{
		return Why;
	}
	const AWarSide& Side = *Match->Side(Building.GetSide());
	if (Offer->Most && !Side.Has(EWarCheat::Unlocked))
	{
		int32 Had = Given.FindRef({Side.Number, What});
		for (const UWarBody* Body : Match->Bodies())
		{
			const UWarBuilding* Each = Cast<UWarBuilding>(Body);
			Had += Each && Each->GetSide() == Side.Number && Each->Queue.ContainsByPredicate([&](const FWarWork& Work) { return Work.What == What; });
		}
		if (Had >= Offer->Most)
		{
			return TEXT("Only one a match");
		}
	}
	if (Building.Queue.Num() >= Value(TEXT("queue-most")))
	{
		return TEXT("The queue is full");
	}
	const FString Missing = Lacks(Side, Price(Side.Number, Offer->Cost, What));
	if (!Missing.IsEmpty())
	{
		return Missing;
	}
	return Side.ArmyUsed + ArmyPoints(What) > Side.ArmyLimit ? FString(TEXT("No room in the army")) : FString();
}

FString UWarBuildings::WhyNotResearch(const UWarBuilding& Building, FName What) const
{
	const FWarOffer* Offer = Building.Plan().Research(What);
	if (!Offer)
	{
		return TEXT("This building does not research it");
	}
	const AWarSide* Side = Match->Side(Building.GetSide());
	if (Side && Side->Known.Contains(What))
	{
		return TEXT("Known already");
	}
	if (Side && UWarTrade::IsNeedless(Building.Type, Side->Race, What))
	{
		return TEXT("Your people trade here without it");
	}
	for (const UWarBody* Body : Match->Bodies())
	{
		const UWarBuilding* Each = Cast<UWarBuilding>(Body);
		if (Each && Each->GetSide() == Building.GetSide() && Each->Queue.ContainsByPredicate([&](const FWarWork& Work) { return Work.What == What; }))
		{
			return TEXT("In work already");
		}
	}
	const FString Why = WhyNot(Building, *Offer);
	if (!Why.IsEmpty())
	{
		return Why;
	}
	if (!Side->Has(EWarCheat::Unlocked) && Side->Known.Num() >= FWarCatalog::Get().Number(TEXT("research"), TEXT("known-most")))
	{
		return TEXT("Your side knows all it can hold");
	}
	return Building.Queue.Num() >= Value(TEXT("queue-most")) ? FString(TEXT("The queue is full")) : Lacks(*Side, Price(Side->Number, Offer->Cost, What));
}

FString UWarBuildings::WhyNotUpgrade(const UWarBuilding& Building, FName) const
{
	const AWarSide* Side = Match->Side(Building.GetSide());
	if (!Side || !Building.IsAlive() || !Building.IsFinished())
	{
		return TEXT("The building is not finished");
	}
	if (Building.Level >= Building.Plan().Levels.Num())
	{
		return TEXT("It has no higher level");
	}
	if (Building.Queue.ContainsByPredicate([&](const FWarWork& Work) { return Work.What == Building.Type; }))
	{
		return TEXT("In work already");
	}
	const FWarBuildingLevel& Next = Building.Plan().At(Building.Level + 1);
	return !Side->Has(EWarCheat::Unlocked) && BaseLevel(Side->Number) < Next.BaseLevel ? NeedsBase(Side->Race, Next.BaseLevel) : Lacks(*Side, Price(Side->Number, Next.Cost));
}

FWarCost UWarBuildings::RepairPrice(const UWarBuilding& Building, bool bFast) const
{
	const AWarSide* Side = Match->Side(Building.GetSide());
	if (Side && Side->Has(EWarCheat::Free))
	{
		return FWarCost();
	}
	const FWarCatalog& Catalog = FWarCatalog::Get();
	const FName Repairs(TEXT("repair"));
	const FWarCost& Whole = Building.Plan().At(Building.Level).Cost;
	const double Share = (1.0 - Building.Hits / Building.MaxHits) * Catalog.Number(Repairs, TEXT("price-share"))
		* (1.0 + Learned(Building.GetSide(), TEXT("repair-price"), nullptr, ForBuildings));
	FWarCost Price;
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		if (const int32 Full = Whole[EWarResource(Index)])
		{
			const double Slow = FMath::Max(FMath::RoundToDouble(Full * Share), Catalog.Number(Repairs, TEXT("least-price")));
			Price[EWarResource(Index)] = FMath::RoundToInt32(Slow * (bFast ? Catalog.Number(Repairs, TEXT("fast-price")) : 1.0));
		}
	}
	return Price;
}

FString UWarBuildings::WhyNotRepair(const UWarBuilding& Building, bool bFast) const
{
	const AWarSide* Side = Match->Side(Building.GetSide());
	if (!Side || !Building.IsAlive() || !Building.IsFinished())
	{
		return TEXT("The building is not finished");
	}
	if (const FString Never = NeverRepairs(Side->Race); !Never.IsEmpty())
	{
		return Never;
	}
	if (Building.RepairLeft > 0.f)
	{
		return TEXT("In repair already");
	}
	return Building.Hits >= Building.MaxHits ? FString(TEXT("Nothing to repair")) : Lacks(*Side, RepairPrice(Building, bFast));
}

FString UWarBuildings::NeverRepairs(FName Race)
{
	const FWarTable* Table = FWarCatalog::Get().Table(TEXT("repair"), TEXT("never"));
	const TArray<FString>* Row = Table ? Table->Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Race; }) : nullptr;
	return Row ? (*Row)[1] : FString();
}

void UWarBuildings::Reward(int32 Side, const UWarBuilding& Razed) const
{
	AWarSide* Owner = Match->Side(Side);
	const FWarTable* Table = FWarCatalog::Get().Table(TEXT("raze-reward"), TEXT("rewards"));
	if (!Owner || !Table || !Razed.IsFinished() || !Razed.Plan().Wall.IsNone())
	{
		return;
	}
	for (const TArray<FString>& Row : Table->Rows)
	{
		for (int32 Index = 0; Index < War::Resources && FName(*Row[0]) == Owner->Race; ++Index)
		{
			if (War::Name(EWarResource(Index)) == Row[1])
			{
				Owner->Receive(EWarResource(Index), FCString::Atoi(*Row[2]));
			}
		}
	}
}

// ---------------------------------------------------------------- Many units at once

TArray<FName> UWarBuildings::CallsOf(FName Building)
{
	TArray<FName> Found;
	for (const FWarTable* Table : {FWarCatalog::Get().Table(TEXT("instant-summons"), TEXT("calls")), FWarCatalog::Get().Table(TEXT("building-powers"), TEXT("powers"))})
	{
		for (int32 Index = 0; Table && Index < Table->Rows.Num(); ++Index)
		{
			if (FName(*Table->Rows[Index][1]) == Building) { Found.Add(FName(*Table->Rows[Index][0])); }
		}
	}
	return Found;
}

const TArray<FString>* UWarBuildings::PowerRow(FName What)
{
	const FWarTable* Table = FWarCatalog::Get().Table(TEXT("building-powers"), TEXT("powers"));
	return Table ? Table->Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == What; }) : nullptr;
}

FWarCost UWarBuildings::Flat(int32 Number, EWarResource Kind, int32 Amount) const
{
	const AWarSide* Side = Match->Side(Number);
	FWarCost Made;
	Made[Kind] = Side && Side->Has(EWarCheat::Free) ? 0 : Amount;
	return Made;
}

int32 UWarBuildings::CallCount(const UWarBuilding& Building, FName What) const
{
	const TArray<FString>* Row = CallRow(What);
	const AWarSide* Side = Match->Side(Building.GetSide());
	const double Each = Row ? ArmyPoints(FName(*(*Row)[2])) : 0.0;
	return Side && Each > 0.0 ? FMath::Clamp(FMath::FloorToInt32((Side->ArmyLimit - Side->ArmyUsed) / Each), 0, FCString::Atoi(*(*Row)[3])) : 0;
}

FWarCost UWarBuildings::CallPrice(const UWarBuilding& Building, FName What) const
{
	if (const TArray<FString>* Power = PowerRow(What))
	{
		return Flat(Building.GetSide(), EWarResource::Crystal, FCString::Atoi(*(*Power)[3]));
	}
	const TArray<FString>* Row = CallRow(What);
	return Flat(Building.GetSide(), EWarResource::Gold, Row ? FCString::Atoi(*(*Row)[4]) * CallCount(Building, What) : 0);
}

FString UWarBuildings::WhyNotCall(const UWarBuilding& Building, FName What) const
{
	const AWarSide* Side = Match->Side(Building.GetSide());
	if (!Side || !Building.IsAlive() || !Building.IsFinished())
	{
		return TEXT("The building is not finished");
	}
	if (!CallsOf(Building.Type).Contains(What))
	{
		return TEXT("This building cannot do that");
	}
	if (!Side->Known.Contains(What) && !Side->Has(EWarCheat::Unlocked))
	{
		return TEXT("Needs ") + NameOf(What);
	}
	if (const TArray<FString>* Power = PowerRow(What))
	{
		const float Cells = FCString::Atof(*(*Power)[4]);
		if (Cells > 0.f && GetWorld()->GetSubsystem<UWarCombat>()->Evil(Building, Cells * War::Cell).IsEmpty())
		{
			return TEXT("No evil enemy is near");
		}
		if (Cells <= 0.f && !GetWorld()->GetSubsystem<UWarWeather>()->CanClear())
		{
			return TEXT("It is a fine day already, or the settings hold the sky");
		}
		return Lacks(*Side, CallPrice(Building, What));
	}
	if (CallCount(Building, What) <= 0)
	{
		return TEXT("No room in the army");
	}
	return Match->Seconds() < CallAt.FindRef({Side->Number, What}) ? FString(TEXT("Not so soon again")) : Lacks(*Side, CallPrice(Building, What));
}

FString UWarBuildings::Call(AWarSide& Side, UWarBuilding& Building, FName What)
{
	const FString Why = WhyNotCall(Building, What);
	if (!Why.IsEmpty())
	{
		return Why;
	}
	if (const TArray<FString>* Power = PowerRow(What))
	{
		Side.Pay(CallPrice(Building, What));
		const float Cells = FCString::Atof(*(*Power)[4]);
		if (Cells > 0.f)
		{
			GetWorld()->GetSubsystem<UWarCombat>()->Smite(Building, Cells * War::Cell, FCString::Atoi(*(*Power)[5]));
		}
		else
		{
			GetWorld()->GetSubsystem<UWarWeather>()->Clear();
		}
		return FString();
	}
	const TArray<FString>& Row = *CallRow(What);
	const int32 Count = CallCount(Building, What);
	Side.Pay(CallPrice(Building, What));
	CallAt.Add({Side.Number, What}, Match->Seconds() + FCString::Atof(*Row[5]) - 0.001);
	for (int32 Index = 0; Index < Count; ++Index)
	{
		Release(Side, Building, FName(*Row[2]));
	}
	return FString();
}

FWarCost UWarBuildings::BrewPrice(int32 Number, TConstArrayView<TObjectPtr<UWarBody>> Units) const
{
	int32 Drinkers = 0;
	for (const UWarBody* Body : Units)
	{
		const UWarUnit* Unit = Cast<UWarUnit>(Body);
		Drinkers += Unit && Unit->GetSide() == Number && UWarCombat::Drinks(*Unit);
	}
	return Flat(Number, EWarResource::Gold, Drinkers * FMath::RoundToInt32(FWarCatalog::Get().Number(TEXT("dwarven-brew"), TEXT("gold"))));
}

FString UWarBuildings::WhyNotBrew(int32 Number, TConstArrayView<TObjectPtr<UWarBody>> Units) const
{
	const FName What(TEXT("dwarven-brew"));
	const AWarSide* Side = Match->Side(Number);
	const UWarCombat& Combat = *GetWorld()->GetSubsystem<UWarCombat>();
	if (!Side || !Units.ContainsByPredicate([&](const UWarBody* Body) { const UWarUnit* Unit = Cast<UWarUnit>(Body); return Unit && Unit->GetSide() == Number && UWarCombat::Drinks(*Unit); }))
	{
		return TEXT("Nobody here drinks");
	}
	if (!Side->Known.Contains(What) && !Side->Has(EWarCheat::Unlocked))
	{
		return TEXT("Needs ") + NameOf(What);
	}
	if (!Units.ContainsByPredicate([&](const UWarBody* Body) { const UWarUnit* Unit = Cast<UWarUnit>(Body); return Unit && Unit->GetSide() == Number && UWarCombat::Drinks(*Unit) && !Combat.Drunk(*Unit); }))
	{
		return TEXT("All are drunk already");
	}
	return Lacks(*Side, BrewPrice(Number, Units)); // for all of them, though who is drunk does not pay again
}

FString UWarBuildings::Brew(AWarSide& Side, TConstArrayView<TObjectPtr<UWarBody>> Units)
{
	const FString Why = WhyNotBrew(Side.Number, Units);
	UWarCombat& Combat = *GetWorld()->GetSubsystem<UWarCombat>();
	for (UWarBody* Body : Units)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (Why.IsEmpty() && Unit && Unit->GetSide() == Side.Number && Combat.Drink(*Unit))
		{
			Side.Pay(Flat(Side.Number, EWarResource::Gold, FMath::RoundToInt32(FWarCatalog::Get().Number(TEXT("dwarven-brew"), TEXT("gold")))));
		}
	}
	return Why;
}

FString UWarBuildings::StartRepair(AWarSide& Side, UWarBuilding& Building, bool bFast)
{
	const FString Why = WhyNotRepair(Building, bFast);
	if (Why.IsEmpty())
	{
		Side.Pay(RepairPrice(Building, bFast));
		Building.RepairLeft = Building.MaxHits - Building.Hits;
		Building.RepairRate = Building.RepairLeft / FWarCatalog::Get().Number(TEXT("repair"), bFast ? TEXT("seconds-fast") : TEXT("seconds"));
	}
	return Why;
}

void UWarBuildings::Add(AWarSide& Side, UWarBuilding& Building, FName What, const FWarCost& Price, float Seconds)
{
	Side.Pay(Price);
	FWarWork& Work = Building.Queue.AddDefaulted_GetRef();
	Work.What = What;
	Work.Paid = Price;
	Work.Seconds = Side.Has(EWarCheat::Instant) ? War::StepSeconds : Seconds;
}

FString UWarBuildings::Cancel(AWarSide& Side, UWarBuilding& Building, int32 Index)
{
	if (Index != -1 && !Building.Queue.IsValidIndex(Index))
	{
		return TEXT("Nothing is there");
	}
	for (int32 Place = Building.Queue.Num() - 1; Place >= 0; --Place)
	{
		if (Index == -1 || Place == Index)
		{
			Side.Refund(Building.Queue[Place].Paid);
			Building.Queue.RemoveAt(Place);
		}
	}
	if (Index == -1)
	{
		Building.Repeats.Reset();
	}
	Building.Show(); // a level in work goes back
	return FString();
}

// ---------------------------------------------------------------- Each step

void UWarBuildings::Step(float Seconds)
{
	WAR_TIME(Buildings);
	for (AWarSide* Side : Match->Sides())
	{
		CountArmy(*Side);
	}
	const TArray<TObjectPtr<UWarBody>> Now = Match->Bodies(); // new units join it
	for (UWarBody* Body : Now)
	{
		UWarBuilding* Building = Cast<UWarBuilding>(Body);
		AWarSide* Side = Building && Building->IsAlive() ? Match->Side(Building->GetSide()) : nullptr;
		if (Side)
		{
			Work(*Side, *Building, Seconds);
		}
	}
}

void UWarBuildings::Work(AWarSide& Side, UWarBuilding& Building, float Seconds)
{
	if (!Building.IsFinished())
	{
		if (!Building.Builder && Building.Built > 0.f)
		{
			Building.Hurt(Value(TEXT("empty-loss")) * Seconds, nullptr);
		}
		return;
	}
	if (Building.RepairLeft > 0.f)
	{
		const float Mended = FMath::Min(Building.RepairRate * Seconds, Building.RepairLeft);
		Building.RepairLeft -= Mended;
		Building.Heal(Mended);
	}
	// What a lost building or level no longer allows is dropped before it starts.
	while (!Building.Queue.IsEmpty() && Building.Queue[0].Done <= 0.f)
	{
		const FName What = Building.Queue[0].What;
		const FWarOffer* Offer = Building.Plan().Training(What);
		Offer = Offer ? Offer : Building.Plan().Research(What);
		const FString Why = Offer ? WhyNot(Building, *Offer) : FString();
		if (Why.IsEmpty())
		{
			break;
		}
		OnTold.Broadcast(Side.Number, Why);
		Cancel(Side, Building, 0);
	}
	if (Building.Queue.IsEmpty())
	{
		Repeat(Side, Building);
	}
	if (Building.Queue.IsEmpty())
	{
		return;
	}
	FWarWork& First = Building.Queue[0];
	First.Done = FMath::Min(First.Done + Seconds, First.Seconds);
	if (First.Done >= First.Seconds - UE_KINDA_SMALL_NUMBER)
	{
		const FWarWork Done = First;
		if (Complete(Side, Building, Done))
		{
			Building.Queue.RemoveAt(0);
			CountArmy(Side);
			if (Done.What == Building.Type)
			{
				Building.Show();
			}
		}
	}
	else if (First.What == Building.Type)
	{
		Building.Show(); // its next level goes up
	}
}

void UWarBuildings::Repeat(AWarSide& Side, UWarBuilding& Building)
{
	for (int32 Tried = 0; Tried < Building.Repeats.Num(); ++Tried)
	{
		const int32 Index = (Building.NextRepeat + Tried) % Building.Repeats.Num();
		const FWarOffer* Offer = Building.Plan().Training(Building.Repeats[Index]);
		if (!Offer || !WhyNot(Building, *Offer).IsEmpty())
		{
			continue; // what is not allowed is passed over; what is too dear is waited for
		}
		if (WhyNotTrain(Building, Offer->Id).IsEmpty())
		{
			Add(Side, Building, Offer->Id, Price(Side.Number, Offer->Cost, Offer->Id), Takes(Side.Number, *Offer));
			if (Side.Has(EWarCheat::Instant))
			{
				Building.Queue.Last().Seconds = RepeatAtOnce;
			}
			Building.NextRepeat = Index + 1;
			CountArmy(Side);
		}
		return;
	}
}

bool UWarBuildings::Complete(AWarSide& Side, UWarBuilding& Building, const FWarWork& Done)
{
	if (Done.What == Building.Type)
	{
		++Building.Level;
		Refit(Building);
		return true; // shown when its work is out of the queue, or it would be the work for the level after it
	}
	if (Building.Plan().Training(Done.What))
	{
		if (Army(Side.Number, false) + ArmyPoints(Done.What) > Side.ArmyLimit)
		{
			if (!Building.bToldFull)
			{
				Building.bToldFull = true;
				OnTold.Broadcast(Side.Number, TEXT("You have no room for new units"));
			}
			return false;
		}
		Building.bToldFull = false;
		Release(Side, Building, Done.What);
		++Given.FindOrAdd({Side.Number, Done.What});
		return true;
	}
	TArray<FName> Known = Side.Known;
	Known.AddUnique(Done.What);
	SetKnown(Side, Known);
	return true;
}

void UWarBuildings::SetKnown(AWarSide& Side, const TArray<FName>& Known) const
{
	Side.Known = Known;
	++Side.Relearned;
	for (UWarBody* Body : Match->Bodies())
	{
		if (Body->GetSide() != Side.Number || !Body->IsAlive())
		{
			continue;
		}
		if (UWarUnit* Unit = Cast<UWarUnit>(Body))
		{
			SetPace(*Unit);
		}
		else if (UWarBuilding* Own = Cast<UWarBuilding>(Body))
		{
			Refit(*Own);
		}
	}
}

UWarUnit* UWarBuildings::Release(AWarSide& Side, UWarBuilding& Building, FName What)
{
	const FVector To = Building.bHasRally ? Building.Rally : Building.Place() + Building.GetOwner()->GetActorForwardVector() * 10000.f;
	const FVector At = Exit(Building, To);
	UWarUnit* Unit = Match->SpawnUnit(What, Side.Number, At, (At - Building.Place()).Rotation().Yaw);
	if (Building.Stance != EWarStance::Standard)
	{
		Unit->Stance = Building.Stance;
	}
	const UWarExperience& School = *GetWorld()->GetSubsystem<UWarExperience>();
	School.Give(*Unit, School.Start(Side.Number));
	if (Building.bHasRally)
	{
		FWarOrder Move;
		Move.Place = Building.Rally;
		Match->Order(Side.Number, {Unit}, Move, false);
	}
	return Unit;
}

void UWarBuildings::OnSideChanged(UWarBody& Body, int32 Was)
{
	if (UWarUnit* Unit = Cast<UWarUnit>(&Body))
	{
		SetPace(*Unit);
	}
	UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	if (!Building)
	{
		return;
	}
	// Its work stops, and the price goes to whoever took it.
	if (AWarSide* Side = Match->Side(Building->GetSide()))
	{
		Cancel(*Side, *Building, -1);
	}
	Building->Queue.Reset();
	Building->Repeats.Reset();
	Building->bHasRally = false;
	Refit(*Building);
	Building->Show();
}

// ---------------------------------------------------------------- The side

FString UWarBuildings::BaseOf(FName Race)
{
	for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
	{
		if (Each.Value.Race == Race && FWarBuildingPlan::Of(Each.Key).bBase)
		{
			return Each.Value.Name;
		}
	}
	return TEXT("main building");
}

int32 UWarBuildings::BaseLevel(int32 Side) const
{
	int32 Highest = 0;
	for (const UWarBody* Body : Match->Bodies())
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(Body);
		if (Building && Building->GetSide() == Side && Building->IsAlive() && Building->IsFinished() && Building->Plan().bBase)
		{
			Highest = FMath::Max(Highest, Building->Level);
		}
	}
	return Highest;
}

bool UWarBuildings::HasFinished(int32 Side, FName Type) const
{
	return Match->Bodies().ContainsByPredicate([&](const UWarBody* Body)
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(Body);
		return Building && Building->Type == Type && Building->GetSide() == Side && Building->IsAlive() && Building->IsFinished();
	});
}

double UWarBuildings::Learned(int32 Number, FName Stat, const UWarUnit* Unit, FName For) const
{
	return LearnedFor(Number, Stat, Unit ? &Unit->UnitType() : nullptr, For);
}

double UWarBuildings::LearnedFor(int32 Number, FName Stat, const FWarUnitType* Type, FName For) const
{
	const AWarSide* Side = Match->Side(Number);
	const FWarTable* Effects = FWarCatalog::Get().Table(TEXT("research"), TEXT("effects"));
	if (!Side || !Effects || Side->Known.IsEmpty())
	{
		return 0.0;
	}
	// Heroes gain armor and sight by research, nothing of their own fighting (0x51cd20, 0x512a20).
	static const TSet<FName> NotForHeroes = {TEXT("damage"), TEXT("combat"), TEXT("speed"), TEXT("range"), TEXT("mana")};
	if (Type && Type->Tags.Contains(TEXT("hero")) && NotForHeroes.Contains(Stat))
	{
		return 0.0;
	}
	const FWarArms* Arms = Type ? &FWarArms::Of(*Type) : nullptr;
	double Sum = 0.0;
	for (const TArray<FString>& Row : Effects->Rows)
	{
		if (Stat != FName(*Row[1]) || !Side->Known.Contains(FName(*Row[0])))
		{
			continue;
		}
		const FName Whom(*Row[2]);
		const bool bHis = Type ? Whom == Type->Id || Type->Tags.Contains(Whom) || Whom == TEXT("all") || (Whom == TEXT("melee") && !Arms->bShoots && !Arms->bFlies)
			|| (Whom == TEXT("arrows") && Arms->Missile && Arms->Missile->Id == TEXT("arrow") && Type->DamageType == EWarDamage::Piercing) : Whom == For;
		Sum += bHis ? FCString::Atod(*Row[3]) : 0.0;
	}
	return Sum;
}

int32 UWarBuildings::LearnedView(int32 Number, bool bUnits) const
{
	const AWarSide* Side = Match->Side(Number);
	if (!Side || Side->Known.IsEmpty())
	{
		return 0;
	}
	FView& Mine = Views.FindOrAdd(Number);
	if (Mine.Count != Side->KnownStamp())
	{
		const FName View(TEXT("view"));
		Mine = {Side->KnownStamp(), int32(Learned(Number, View, nullptr, TEXT("all"))), int32(Learned(Number, View, nullptr, ForBuildings))};
	}
	return bUnits ? Mine.Units : Mine.Buildings;
}

double UWarBuildings::ArmyPoints(FName Unit)
{
	const FWarUnitType* Sheet = FWarCatalog::Get().Unit(Unit);
	double Points = Sheet ? Sheet->ArmyPoints : 0.0;
	const TSharedPtr<FJsonObject>* Stats = nullptr;
	if (Sheet && Sheet->Raw && Sheet->Raw->TryGetObjectField(TEXT("stats"), Stats))
	{
		(*Stats)->TryGetNumberField(TEXT("armyPoints"), Points); // some take a part of a point
	}
	return !Sheet || Sheet->Tags.Contains(TEXT("hero")) ? 0.0 : Points;
}

int32 UWarBuildings::Army(int32 Side, bool bQueues) const
{
	TMap<FName, int32> Count;
	const FWarCatalog& Catalog = FWarCatalog::Get();
	for (const UWarBody* Body : Match->Bodies())
	{
		if (Body->GetSide() != Side || !Body->IsAlive())
		{
			continue;
		}
		if (const UWarUnit* Unit = Cast<UWarUnit>(Body); Unit && (Unit->bSummoned || Unit->bStarter))
		{
			continue;
		}
		else if (Unit)
		{
			// The worker of a mine is out of the army; the builder in a site is not.
			Count.FindOrAdd(Unit->Type) += Unit->IsOnMap() || Cast<UWarBuilding>(Unit->Inside());
		}
		else if (const UWarBuilding* Building = Cast<UWarBuilding>(Body); Building && bQueues)
		{
			for (const FWarWork& Work : Building->Queue)
			{
				Count.FindOrAdd(Work.What) += Building->Plan().Training(Work.What) != nullptr;
			}
		}
	}
	// Those of less than a point are put together before the rounding: bats with spiders, all animals, but builders by themselves (0x528f80).
	int32 Points = 0;
	TMap<TPair<double, FName>, double> Parts;
	for (const TPair<FName, int32>& Each : Count)
	{
		const double One = ArmyPoints(Each.Key);
		const FWarUnitType* Sheet = Catalog.Unit(Each.Key);
		Parts.FindOrAdd({One, One >= 1.0 || (Sheet && Sheet->Tags.Contains(TEXT("builder"))) ? Each.Key : FName()}) += One * Each.Value;
	}
	for (const TPair<TPair<double, FName>, double>& Each : Parts)
	{
		Points += FMath::CeilToInt32(Each.Value);
	}
	return Points;
}

void UWarBuildings::CountArmy(AWarSide& Side) const
{
	const FWarCatalog& Catalog = FWarCatalog::Get();
	const FName Limits(TEXT("army-limit"));
	const UWarBuilding* Base = nullptr;
	double Points = 0.0;
	double Command = 0.0;
	for (const UWarBody* Body : Match->Bodies())
	{
		if (Body->GetSide() != Side.Number || !Body->IsAlive())
		{
			continue;
		}
		const UWarBuilding* Building = Cast<UWarBuilding>(Body);
		if (Building && Building->IsFinished())
		{
			if (!Building->Plan().bBase)
			{
				Points += Building->Plan().At(Building->Level).Army;
				continue;
			}
			// The highest Citadel counts in full, each other one a little.
			const UWarBuilding* Lower = Base && Base->Level >= Building->Level ? Building : Base;
			Base = Lower == Building ? Base : Building;
			Points += Lower ? Lower->Plan().ArmyOther : 0;
		}
		const UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (Unit && Unit->Has(TEXT("hero")))
		{
			Command = Unit->UnitType().Skill(EWarSkill::Command) + Unit->Learned().Items.Bonus(EWarSkill::Command);
		}
	}
	const double Bend = Catalog.Number(Limits, TEXT("command-bend"));
	Points += (Base ? Base->Plan().At(Base->Level).Army : 0) + FWarComputerLevel::Of(&Side).Army + (Command <= Bend ? Command * 0.5 : Command - Bend * 0.5);
	Side.ArmyLimit = FMath::Min(FMath::FloorToInt32(Points * Catalog.Number(Limits, TEXT("scale"))), FMath::RoundToInt32(Catalog.Number(Limits, TEXT("most"))));
	Side.ArmyLimit = Side.Has(EWarCheat::NoLimit) ? NoArmyLimit : Side.ArmyLimit;
	Side.ArmyUsed = Army(Side.Number, true);
}

void UWarBuildings::Refit(UWarBuilding& Building) const
{
	const float Share = Building.Hits / Building.MaxHits;
	Building.MaxHits = FMath::Max(Building.Plan().At(Building.Level).Hits * (1.0 + Learned(Building.GetSide(), TEXT("hits"), nullptr, ForBuildings)) + Building.MorphedHits, 1.0);
	Building.Hits = Building.MaxHits * Share;
}

void UWarBuildings::SetPace(UWarUnit& Unit) const
{
	Unit.AddSpeed(TEXT("research"), Learned(Unit.GetSide(), TEXT("speed"), &Unit));
}
