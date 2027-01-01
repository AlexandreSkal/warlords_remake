#include "Game/Computer/WarComputer.h"

#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Computer/WarComputerLinks.h"
#include "Game/Economy/WarMine.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "Game/WarGameMode.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"

namespace
{
	const FName File = TEXT("computer-player");
	const FName TradeFile = TEXT("trade");
	constexpr float Room = 3.f * War::Cell;     // left free between two buildings
	constexpr float Lane = 2.f * War::Cell;     // at least, or nobody gets through
	constexpr float Near = 8.f * War::Cell;     // two places this close are the same errand
	constexpr int32 TriesInOne = 6;             // places looked at in one thought
	constexpr int32 PlaceCells = 24;            // how far from its start it builds
	constexpr double LookAgain = 60.0;          // seconds before it looks for room once more
	constexpr double MarchEvery = 3.0;          // seconds between two orders to a wave
	constexpr int32 MostTries = 5;              // orders to one place that did not get there

	float Value(const TCHAR* Name, FName In = File)
	{
		return FWarCatalog::Get().Number(In, Name);
	}

	const TArray<TArray<FString>>& Rows(const TCHAR* Table)
	{
		static const TArray<TArray<FString>> None;
		const FWarTable* Found = FWarCatalog::Get().Table(File, Table);
		return Found ? Found->Rows : None;
	}

	bool Covers(const FWarCost& Stock, const FWarCost& Price)
	{
		for (int32 Index = 0; Index < War::Resources; ++Index)
		{
			// What it saves for may leave less than nothing of a kind this does not cost.
			if (Price[EWarResource(Index)] > FMath::Max(Stock[EWarResource(Index)], 0))
			{
				return false;
			}
		}
		return true;
	}

	void Take(FWarCost& Stock, const FWarCost& Price)
	{
		for (int32 Index = 0; Index < War::Resources; ++Index)
		{
			Stock[EWarResource(Index)] -= Price[EWarResource(Index)];
		}
	}

	void Add(FWarCost& Sum, const FWarCost& Price)
	{
		for (int32 Index = 0; Index < War::Resources; ++Index)
		{
			Sum[EWarResource(Index)] += Price[EWarResource(Index)];
		}
	}

	/** Already on its way to At to fight there. */
	bool FightsAt(const UWarUnit& Unit, const FVector& At)
	{
		return Unit.Doing(EWarOrder::Attack) || (Unit.Doing(EWarOrder::AttackMove) && FVector::Dist2D(Unit.Now()->Place, At) < Near);
	}

	FVector MiddleOf(const TArray<UWarUnit*>& Units)
	{
		FVector Sum = FVector::ZeroVector;
		for (const UWarUnit* Unit : Units)
		{
			Sum += Unit->Place() / Units.Num();
		}
		return Sum;
	}

	float StrengthOf(const TArray<UWarUnit*>& Units)
	{
		float Sum = 0.f;
		for (const UWarUnit* Unit : Units)
		{
			Sum += WarLinks::Strength(Unit->Type) * Unit->Hits / Unit->MaxHits;
		}
		return Sum;
	}
}

bool UWarComputer::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarComputer::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	Collection.InitializeDependency<UWarBuildings>()->OnTold.AddWeakLambda(this, [this](int32 Number, const FString& Text)
	{
		const AWarSide* Side = Match->Side(Number);
		UE_CLOG(Side && Side->bComputer, LogWar, Display, TEXT("Computer %d is told: %s"), Number, *Text);
	});
	Match->On(EWarPhase::World).AddWeakLambda(this, [this](float) { Step(); });
}

void UWarComputer::Step()
{
	for (AWarSide* Side : Match->Sides())
	{
		if (!Side->bComputer || Side->bLost)
		{
			continue;
		}
		FMind& Mind = Minds.FindOrAdd(Side->Number);
		if (Match->Seconds() < Mind.ThinkAt)
		{
			continue;
		}
		Mind.ThinkAt = Match->Seconds() + Value(TEXT("think-seconds"));
		if (!Mind.bAwake)
		{
			Wake(Mind, *Side);
		}
		FScene Now = Look(Mind, *Side);
		if (Match->Seconds() >= Mind.TellAt)
		{
			Mind.TellAt += 60.0;
			const FWarCost& Stock = Side->Stock;
			int32 Workers = 0;
			for (const UWarMine* Mine : Now.Mines)
			{
				Workers += Mine->GetSide() == Side->Number ? Mine->Workers : 0;
			}
			UE_LOG(LogWar, Display, TEXT("Computer %d at %.0f s: gold %d, metal %d, crystal %d, stone %d; army %d of %d, %d soldiers, %d builders, %d buildings, %d mines with %d places worked"),
				Side->Number, Match->Seconds(), Stock.Gold, Stock.Metal, Stock.Crystal, Stock.Stone, Side->ArmyUsed, Side->ArmyLimit, Now.Soldiers.Num(), Now.Builders.Num(), Now.Buildings.Num(),
				Now.Mines.FilterByPredicate([&](const UWarMine* Mine) { return Mine->GetSide() == Side->Number; }).Num(), Workers);
		}
		const FVector Rally = RallyFor(Mind, Now);
		if (Rally != Mind.Rally)
		{
			Mind.Rally = Rally; // a new building may stand where they waited
			Mind.Told.Reset();
		}
		Think(Mind, Now);
	}
}

void UWarComputer::Wake(FMind& Mind, const AWarSide& Side) const
{
	Mind.bAwake = true;
	Mind.PlanAt = Match->Seconds() + Value(TEXT("plan-seconds"));
	Mind.RepairAt = Match->Seconds() + Value(TEXT("repair-seconds"));
	bool bStart = false;
	FVector Enemy = FVector::ZeroVector; // the middle of the map, when no start is known
	for (TActorIterator<AWarStart> It(GetWorld()); It; ++It)
	{
		if (It->Side == Side.Number)
		{
			Mind.Home = It->GetActorLocation();
			bStart = true;
		}
		else
		{
			Enemy = It->GetActorLocation();
		}
	}
	const TObjectPtr<UWarBody>* Own = Match->Bodies().FindByPredicate([&](const UWarBody* Body) { return Body->GetSide() == Side.Number; });
	if (!bStart && Own)
	{
		Mind.Home = (*Own)->Place();
	}
	const FVector Way = (Enemy - Mind.Home).GetSafeNormal2D();
	Mind.Ahead = Way.IsNearlyZero() ? FVector::ForwardVector : Way;
	// Every second cell, the nearest first; toward the enemy counts as nearer, for soldiers then come out ahead of the base.
	for (int32 X = -PlaceCells; X <= PlaceCells; X += 2)
	{
		for (int32 Y = -PlaceCells; Y <= PlaceCells; Y += 2)
		{
			if (X * X + Y * Y <= PlaceCells * PlaceCells)
			{
				for (const float Clear : {Room, Lane})
				{
					Mind.Places.Emplace(Mind.Home + FVector(X, Y, 0.f) * War::Cell, Clear);
				}
			}
		}
	}
	// Towers and mines crowd a start: a narrow place there is as good as a wide one 8 m farther out.
	using FSpot = TPair<FVector, float>;
	const auto Cost = [&](const FSpot& Spot)
	{
		return FVector::Dist2D(Spot.Key, Mind.Home) - 0.25 * FVector::DotProduct(Spot.Key - Mind.Home, Mind.Ahead) + (Spot.Value < Room ? 0.5 * Near : 0.0);
	};
	Mind.Places.StableSort([&](const FSpot& A, const FSpot& B) { return Cost(A) < Cost(B); });
}

UWarComputer::FScene UWarComputer::Look(FMind& Mind, AWarSide& Side) const
{
	FScene Now;
	Now.Side = &Side;
	Now.Free = Side.Stock;
	TArray<const UWarBody*> Eyes;
	for (UWarBody* Body : Match->Bodies())
	{
		if (!IsValid(Body))
		{
			continue;
		}
		if (UWarMine* Mine = Cast<UWarMine>(Body))
		{
			Now.Mines.Add(Mine); // the map shows where they stand
		}
		if (!Body->IsAlive() || Body->GetSide() != Side.Number)
		{
			continue;
		}
		Eyes.Add(Body);
		if (UWarBuilding* Building = Cast<UWarBuilding>(Body))
		{
			Now.Buildings.Add(Building);
			Mind.bHadBase |= Building->IsFinished() && Building->Plan().bBase;
		}
		else if (UWarUnit* Unit = Cast<UWarUnit>(Body))
		{
			// A building is paid when its builder arrives.
			if (Unit->Doing(EWarOrder::Build) && !Unit->Now()->Target)
			{
				Take(Now.Free, WarLinks::Price(*GetWorld(), Side, FWarBuildingPlan::Of(Unit->Now()->What).At(1).Cost));
			}
			(WarLinks::Converts(*Unit) ? Now.Converters : Unit->Has(TEXT("builder")) ? Now.Builders : Now.Soldiers).Add(Unit);
		}
	}
	for (UWarBody* Body : Match->Bodies())
	{
		if (IsValid(Body) && Body->IsAlive() && Body->GetSide() != Side.Number && Body->GetSide() != War::Neutral && WarLinks::IsOnMap(*Body)
			&& Eyes.ContainsByPredicate([&](const UWarBody* Eye) { return Body->DistanceTo(Eye->Place()) <= UWarSight::Of(*Eye); }))
		{
			Now.Enemies.Add(Body);
			if (Body->IsA<UWarBuilding>())
			{
				Mind.Seen.Add(Body);
			}
		}
	}
	return Now;
}

bool UWarComputer::Think(FMind& Mind, FScene& Now)
{
	return Defend(Mind, Now) || Convert(Mind, Now) || Build(Mind, Now) || Research(Now) || Work(Mind, Now) || Train(Mind, Now) || Trade(Mind, Now) || Attack(Mind, Now) || Repair(Mind, Now);
}

bool UWarComputer::Send(const FScene& Now, const TArray<UWarUnit*>& Units, EWarOrder Kind, const FVector& At, UWarBody* Target) const
{
	if (Units.IsEmpty())
	{
		return false;
	}
	FWarOrder Order;
	Order.Kind = Kind;
	Order.Place = At;
	Order.Target = Target;
	Match->Order(Now.Side->Number, Units, Order, false);
	return true;
}

bool UWarComputer::MaySend(const FMind& Mind, UWarUnit& Unit, UWarBody* Target) const
{
	const double* At = Mind.Sent.Find({&Unit, Target});
	return !At || Match->Seconds() - *At >= Value(TEXT("try-again-seconds"));
}

bool UWarComputer::Errand(FMind& Mind, const FScene& Now, UWarUnit& Unit, EWarOrder Kind, const FVector& At, UWarBody* Target) const
{
	if (!MaySend(Mind, Unit, Target))
	{
		return false;
	}
	for (auto It = Mind.Sent.CreateIterator(); It; ++It)
	{
		if (Match->Seconds() - It->Value >= Value(TEXT("try-again-seconds")))
		{
			It.RemoveCurrent();
		}
	}
	Mind.Sent.Add({&Unit, Target}, Match->Seconds());
	return Send(Now, {&Unit}, Kind, At, Target);
}

bool UWarComputer::Ask(const FScene& Now, FName Verb, UWarBody* Subject, FName What, const FVector& At) const
{
	FWarCommand Command;
	Command.Verb = Verb;
	Command.Subject = Subject;
	Command.What = What;
	Command.Place = At;
	const FString Why = Match->Command(Now.Side->Number, Command);
	UE_CLOG(!Why.IsEmpty(), LogWar, Verbose, TEXT("Computer %d may not %s %s: %s"), Now.Side->Number, *Verb.ToString(), *What.ToString(), *Why);
	return Why.IsEmpty();
}

float UWarComputer::Danger(const FScene& Now, const FVector& At, float Radius) const
{
	float Sum = 0.f;
	for (const UWarBody* Enemy : Now.Enemies)
	{
		if (Enemy->DistanceTo(At) <= Radius)
		{
			Sum += WarLinks::Strength(Enemy->Type) * Enemy->Hits / Enemy->MaxHits;
		}
	}
	return Sum;
}

float UWarComputer::Towers(const FMind& Mind, const FVector& At, float Margin) const
{
	float Sum = 0.f;
	for (const TWeakObjectPtr<UWarBody>& Body : Mind.Seen)
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(Body.Get());
		const float Range = Building && Building->IsAlive() && Building->GetSide() != War::Neutral ? WarLinks::Shoots(*Building) : 0.f;
		if (Range > 0.f && Building->DistanceTo(At) < Range + Margin)
		{
			Sum += WarLinks::Strength(Building->Type) * Building->Hits / Building->MaxHits;
		}
	}
	return Sum;
}

bool UWarComputer::IsSafe(const FMind& Mind, const FScene& Now, const FVector& At) const
{
	if (Danger(Now, At, Value(TEXT("danger-cells")) * War::Cell) > 0.f || Towers(Mind, At, Room) > 0.f)
	{
		return false;
	}
	for (TActorIterator<AWarStart> It(GetWorld()); It; ++It)
	{
		const AWarSide* Other = Match->Side(It->Side);
		if (Other && Other != Now.Side && !Other->bLost && FVector::Dist2D(At, It->GetActorLocation()) < Value(TEXT("start-cells")) * War::Cell)
		{
			return false; // every side has towers there
		}
	}
	return true;
}

bool UWarComputer::InWave(const FMind& Mind, const UWarUnit& Unit) const
{
	return Mind.Wave.Contains(&Unit);
}

bool UWarComputer::Defend(FMind& Mind, const FScene& Now)
{
	const float Guard = Value(TEXT("guard-cells")) * War::Cell;
	const UWarBody* Threat = nullptr;
	bool bBase = false; // the base itself, not a mine far out
	for (const UWarBody* Enemy : Now.Enemies)
	{
		const FVector At = Enemy->Place();
		if (!Enemy->IsA<UWarUnit>())
		{
			continue;
		}
		const bool bNear = FVector::Dist2D(At, Mind.Home) < Guard || Now.Buildings.ContainsByPredicate([&](const UWarBuilding* Each) { return Each->DistanceTo(At) < Guard; });
		if ((!Threat || (bNear && !bBase) || (bNear == bBase && Threat->DistanceTo(Mind.Home) > Enemy->DistanceTo(Mind.Home)))
			&& (bNear || Now.Mines.ContainsByPredicate([&](const UWarMine* Each) { return Each->GetSide() == Now.Side->Number && Each->DistanceTo(At) < Guard; })))
		{
			Threat = Enemy;
			bBase = bNear;
		}
	}
	if (!Threat)
	{
		return false;
	}
	const FVector At = Threat->Place();
	TArray<UWarUnit*> Home = Now.Soldiers.FilterByPredicate([&](const UWarUnit* Unit) { return !InWave(Mind, *Unit); });
	float Own = StrengthOf(Home);
	for (const UWarBuilding* Each : Now.Buildings)
	{
		Own += Each->DistanceTo(At) < WarLinks::Shoots(*Each) ? WarLinks::Strength(Each->Type) * Each->Hits / Each->MaxHits : 0.f;
	}
	const bool bWeak = Own < Danger(Now, At, Guard);
	if (bWeak && !bBase)
	{
		return false; // a mine is not worth the few who are at home
	}
	TArray<UWarUnit*> Wave = Now.Soldiers.FilterByPredicate([&](const UWarUnit* Unit) { return InWave(Mind, *Unit); });
	const FVector Middle = MiddleOf(Wave);
	// Nearer to the enemy's than to its own it does more good there.
	if (bWeak && !Wave.IsEmpty() && FVector::Dist2D(Middle, Mind.Home) < FVector::Dist2D(Middle, Mind.Goal))
	{
		UE_LOG(LogWar, Display, TEXT("Computer %d calls its attack back"), Now.Side->Number);
		Mind.Wave.Reset();
		Home = Now.Soldiers;
	}
	else if (bWeak)
	{
		// One after the other they would only fall: they gather until it comes to the walls.
		const float Hold = Value(TEXT("hold-cells")) * War::Cell;
		if (FVector::Dist2D(At, Mind.Home) > Hold && !Now.Buildings.ContainsByPredicate([&](const UWarBuilding* Each) { return Each->DistanceTo(At) < Hold; }))
		{
			return false;
		}
	}
	for (UWarUnit* Hero : Now.Converters)
	{
		if (!Hero->Now() && FVector::Dist2D(Hero->Place(), At) < Guard)
		{
			Home.Add(Hero);
		}
	}
	// Those beside it fight by themselves.
	Home.RemoveAll([&](const UWarUnit* Unit) { return FightsAt(*Unit, At) || FVector::Dist2D(Unit->Place(), At) < Near; });
	return Send(Now, Home, EWarOrder::AttackMove, At);
}

bool UWarComputer::Convert(FMind& Mind, const FScene& Now)
{
	const float Alarm = Value(TEXT("danger-cells")) * War::Cell;
	for (UWarUnit* Hero : Now.Converters)
	{
		if (Hero->Now() || InWave(Mind, *Hero))
		{
			continue;
		}
		UWarMine* Best = nullptr;
		double BestWay = MAX_dbl;
		for (UWarMine* Mine : Now.Mines)
		{
			const FVector At = Mine->Place();
			if (!Mine->IsAlive() || Mine->Stock <= 0 || Mine->GetSide() == Now.Side->Number || !IsSafe(Mind, Now, At))
			{
				continue;
			}
			// A mine of the enemy is only worth it on the own half of the map, or beside the own attack.
			bool bReach = Mine->GetSide() == War::Neutral;
			for (TActorIterator<AWarStart> It(GetWorld()); It && !bReach; ++It)
			{
				bReach = It->Side == Mine->GetSide() && FVector::Dist2D(At, It->GetActorLocation()) > FVector::Dist2D(At, Mind.Home);
			}
			bReach |= Mind.Wave.ContainsByPredicate([&](const TWeakObjectPtr<UWarUnit>& Unit) { return Unit.IsValid() && FVector::Dist2D(Unit->Place(), At) < Alarm; });
			// A richer mine is worth a longer way.
			const double Way = FVector::Dist2D(Hero->Place(), At) - Mine->Level * 5.f * War::Cell;
			const bool bTaken = Now.Converters.ContainsByPredicate([&](const UWarUnit* Other) { return Other->Doing(EWarOrder::Convert) && Other->Now()->Target == Mine; });
			if (bReach && !bTaken && Way < BestWay && MaySend(Mind, *Hero, Mine))
			{
				Best = Mine;
				BestWay = Way;
			}
		}
		if (Best)
		{
			return Errand(Mind, Now, *Hero, EWarOrder::Convert, Best->Place(), Best);
		}
		// Beside a wall or a mine he would close the way to the builders.
		if (FVector::Dist2D(Hero->Place(), Mind.Rally) > Near && Errand(Mind, Now, *Hero, EWarOrder::Move, Mind.Rally, nullptr))
		{
			return true;
		}
	}
	return false;
}

bool UWarComputer::Build(FMind& Mind, FScene& Now)
{
	const auto Works = [&](const UWarBuilding* Site)
	{
		const auto OnIt = [&](const UWarUnit* Unit) { return Unit->Doing(EWarOrder::Build) && Unit->Now()->Target == Site; };
		return Now.Builders.ContainsByPredicate(OnIt) || Now.Converters.ContainsByPredicate(OnIt);
	};
	for (UWarBuilding* Site : Now.Buildings)
	{
		if (!Site->IsFinished() && !Works(Site))
		{
			for (UWarUnit* Builder : Now.Builders)
			{
				if (!Builder->Now() && Errand(Mind, Now, *Builder, EWarOrder::Build, Site->Place(), Site))
				{
					return true;
				}
			}
		}
	}

	TMap<FName, int32> Wanted;
	TArray<TArray<FString>> Order = Rows(TEXT("build-order"));
	if (Mind.bWantsPost)
	{
		const FName Post = WarLinks::PostOf(Now.Side->Race);
		const FWarBuildingType* Sheet = FWarCatalog::Get().Building(Post);
		const auto Comes = [&](const UWarUnit* Each) { return Each->Doing(EWarOrder::Build) && Each->Now()->What == Post; };
		if (Sheet && WarLinks::BaseLevel(*GetWorld(), Now.Side->Number) >= Sheet->BaseLevel && !Now.Builders.ContainsByPredicate(Comes) && !Now.Converters.ContainsByPredicate(Comes)
			&& !Now.Buildings.ContainsByPredicate([&](const UWarBuilding* Each) { return Each->Type == Post; }))
		{
			Order.Insert({Post.ToString(), TEXT("1"), TEXT("0")}, 0); // out of its turn
		}
	}
	for (const TArray<FString>& Row : Order)
	{
		const FName Type(*Row[0]);
		const int32 Level = FCString::Atoi(*Row[1]);
		if (Level == 1)
		{
			int32 Have = Now.Buildings.FilterByPredicate([&](const UWarBuilding* Each) { return Each->Type == Type; }).Num();
			for (const TArray<UWarUnit*>* Group : {&Now.Builders, &Now.Converters})
			{
				Have += Group->FilterByPredicate([&](const UWarUnit* Each) { return Each->Doing(EWarOrder::Build) && !Each->Now()->Target && Each->Now()->What == Type; }).Num();
			}
			if (Have > Wanted.FindOrAdd(Type)++ || Match->Seconds() < Mind.NoRoom.FindRef(Type))
			{
				continue;
			}
		}
		else if (Now.Buildings.ContainsByPredicate([&](const UWarBuilding* Each)
			{ return Each->Type == Type && (Each->Level >= Level || Each->Queue.ContainsByPredicate([&](const FWarWork& Work) { return Work.What == Type; })); }))
		{
			continue;
		}

		const FWarCost Price = WarLinks::Price(*GetWorld(), *Now.Side, FWarBuildingPlan::Of(Type).At(Level).Cost);
		const bool bRich = IsRich(Now, Price);
		if (Now.Soldiers.Num() < FCString::Atoi(*Row[2]) && !bRich)
		{
			Now.Later = Price;
			return false; // the army comes first
		}
		const bool bPays = Covers(Now.Free, Price);
		bool bDone = false;
		if (bPays && Level == 1)
		{
			bDone = Place(Mind, Now, Type);
		}
		else if (bPays)
		{
			for (UWarBuilding* Each : Now.Buildings)
			{
				bDone = bDone || (Each->Type == Type && Each->Level == Level - 1 && Each->IsFinished() && Ask(Now, TEXT("upgrade"), Each));
			}
		}
		if (!bDone)
		{
			Take(Now.Free, Price); // saves for it
		}
		if (bDone || !bRich)
		{
			return bDone;
		}
		// What only waits for a level or a builder does not hold up the rest.
	}
	return false;
}

bool UWarComputer::Place(FMind& Mind, const FScene& Now, FName Type)
{
	const FWarBuildingType* Sheet = FWarCatalog::Get().Building(Type);
	UWarUnit* Builder = nullptr;
	for (UWarUnit* Each : Now.Builders)
	{
		Builder = !Each->Now() && MaySend(Mind, *Each, nullptr) ? Each : Builder; // one that was shut in lets another try
	}
	if (!Builder && Now.Builders.IsEmpty())
	{
		// Without a builder the hero builds himself, when he has nothing else to do.
		UWarUnit* const* Hero = Now.Converters.FindByPredicate([](const UWarUnit* Each) { return Each->Has(TEXT("hero")) && !Each->Now(); });
		Builder = Hero ? *Hero : nullptr;
	}
	if (!Builder || !Sheet || WarLinks::BaseLevel(*GetWorld(), Now.Side->Number) < Sheet->BaseLevel)
	{
		return false;
	}
	int32& Tried = Mind.Tried.FindOrAdd(Type);
	const float Half = Sheet->Footprint.GetMax() * War::BuildCell() * 0.5f;
	int32 Left = TriesInOne;
	for (int32 Seen = 0; Seen < Mind.Places.Num() && Left > 0; ++Seen, ++Tried)
	{
		if (Tried >= Mind.Places.Num())
		{
			Tried = 0;
			Mind.NoRoom.Add(Type, Match->Seconds() + LookAgain); // the rest of the order does not wait for it
			return false;
		}
		const TPair<FVector, float>& Spot = Mind.Places[Tried];
		const FVector At = WarLinks::Snap(*GetWorld(), Type, Spot.Key);
		const float Clear = Half + Spot.Value;
		const auto Tight = [&](const UWarBody* Each) { return Each->DistanceTo(At) < Clear; };
		if (Now.Buildings.ContainsByPredicate(Tight) || Now.Mines.ContainsByPredicate(Tight))
		{
			continue;
		}
		--Left;
		if (!WarLinks::WhyNotPlace(*GetWorld(), *Now.Side, Type, At).IsEmpty()
			|| !WarLinks::Reaches(*Builder, At))
		{
			continue;
		}
		FWarCommand Command;
		Command.Verb = TEXT("place");
		Command.What = Type;
		Command.Place = At;
		Command.Units.Add(Builder);
		++Tried; // not here again when it fails
		if (Match->Command(Now.Side->Number, Command).IsEmpty())
		{
			Mind.Sent.Add({Builder, nullptr}, Match->Seconds());
			UE_LOG(LogWar, Display, TEXT("Computer %d builds: %s at %.0f s"), Now.Side->Number, *Type.ToString(), Match->Seconds());
			return true;
		}
	}
	return false;
}

int32 UWarComputer::OpenPlaces(const FScene& Now, const UWarMine& Mine) const
{
	if (!Mine.IsAlive() || Mine.Stock <= 0 || Mine.GetSide() != Now.Side->Number)
	{
		return 0;
	}
	int32 Open = WarLinks::PlacesOfMine(*GetWorld()) - Mine.Workers;
	for (const UWarUnit* Unit : Now.Builders)
	{
		Open -= Unit->Doing(EWarOrder::Work) && Unit->Now()->Target == &Mine ? WarLinks::PlacesFor(*Unit, Mine) : 0;
	}
	return Open;
}

bool UWarComputer::IsRich(const FScene& Now, const FWarCost& Price) const
{
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		// Many times a high price does not fit in the stock: nearly full is plenty too.
		const EWarResource Kind = EWarResource(Index);
		const float Plenty = FMath::Min(Price[Kind] * Value(TEXT("plenty")), Now.Side->StockLimit * Value(TEXT("full-share")));
		if (Price[Kind] > 0 && Now.Free[Kind] < FMath::Max(Plenty, float(Price[Kind])))
		{
			return false;
		}
	}
	return true;
}

bool UWarComputer::Research(FScene& Now)
{
	for (const TArray<FString>& Row : Rows(TEXT("research")))
	{
		const FName What(*Row[0]);
		const auto Works = [&](const UWarBuilding* Each) { return Each->Queue.ContainsByPredicate([&](const FWarWork& Work) { return Work.What == What; }); };
		if (Now.Side->Known.Contains(What) || Now.Buildings.ContainsByPredicate(Works))
		{
			continue;
		}
		for (UWarBuilding* Building : Now.Buildings)
		{
			const FWarOffer* Offer = Building->Plan().Research(What);
			if (!Offers(Now, *Building, Offer) || !Building->IsFinished() || Building->Queue.Num() > FMath::RoundToInt32(Value(TEXT("queue-most"))))
			{
				continue; // it takes one more than units do, or they would keep it out
			}
			const FWarCost Price = WarLinks::Price(*GetWorld(), *Now.Side, Offer->Cost, What);
			if (Now.Soldiers.Num() < FCString::Atoi(*Row[1]) && !IsRich(Now, Price))
			{
				Add(Now.Later, Price);
				break; // the army comes first
			}
			if (!Covers(Now.Free, Price))
			{
				Take(Now.Free, Price); // saves for it
				return false;
			}
			if (WarLinks::WhyNotResearch(*Building, What).IsEmpty() && Ask(Now, TEXT("research"), Building, What))
			{
				UE_LOG(LogWar, Display, TEXT("Computer %d researches: %s at %.0f s"), Now.Side->Number, *What.ToString(), Match->Seconds());
				return true;
			}
		}
	}
	return false;
}

bool UWarComputer::Work(FMind& Mind, const FScene& Now)
{
	const int32 Out = Now.Builders.FilterByPredicate([](const UWarUnit* Unit) { return !Unit->Doing(EWarOrder::Work); }).Num();
	if (Out <= FMath::RoundToInt32(Value(TEXT("builders-kept"))))
	{
		return false;
	}
	for (UWarUnit* Unit : Now.Builders)
	{
		if (Unit->Now())
		{
			continue;
		}
		UWarMine* Best = nullptr;
		for (UWarMine* Mine : Now.Mines)
		{
			const int32 Takes = WarLinks::PlacesFor(*Unit, *Mine);
			if (Takes > 0 && MaySend(Mind, *Unit, Mine) && OpenPlaces(Now, *Mine) >= Takes && Danger(Now, Mine->Place(), Near) <= 0.f
				&& (!Best || Now.Side->Stock[Mine->Kind] < Now.Side->Stock[Best->Kind])) // where it is poorest
			{
				Best = Mine;
			}
		}
		if (Best)
		{
			return Errand(Mind, Now, *Unit, EWarOrder::Work, Best->Place(), Best);
		}
	}
	return false;
}

bool UWarComputer::Offers(const FScene& Now, const UWarBuilding& Building, const FWarOffer* Offer) const
{
	return Offer && Building.Level >= Offer->Level && WarLinks::BaseLevel(*GetWorld(), Now.Side->Number) >= Offer->BaseLevel
		&& !Offer->Requires.ContainsByPredicate([&](FName Id)
		{
			return !Now.Side->Known.Contains(Id) && !Now.Buildings.ContainsByPredicate([&](const UWarBuilding* Other) { return Other->IsFinished() && Other->Type == Id; });
		});
}

FVector UWarComputer::RallyFor(const FMind& Mind, const FScene& Now) const
{
	// Ahead of the base when it is free there, else to one side: beyond the buildings they stand alone.
	for (const float Out : {1.5f * Near, 1.5f * Near + Room, 1.5f * Near + 2.f * Room})
	{
		for (const float Turn : {0.f, 30.f, -30.f, 60.f, -60.f, 90.f, -90.f})
		{
			const FVector At = Mind.Home + Mind.Ahead.RotateAngleAxis(Turn, FVector::UpVector) * Out;
			const auto Tight = [&](const UWarBody* Each) { return Each->DistanceTo(At) < Room; };
			if (!Now.Buildings.ContainsByPredicate(Tight) && !Now.Mines.ContainsByPredicate(Tight))
			{
				return At;
			}
		}
	}
	return Mind.Home + Mind.Ahead * 1.5f * Near;
}

bool UWarComputer::Train(FMind& Mind, FScene& Now)
{
	const FWarCatalog& Catalog = FWarCatalog::Get();
	TMap<FName, int32> Have; // the queues too
	for (const TArray<UWarUnit*>* Group : {&Now.Soldiers, &Now.Builders})
	{
		for (const UWarUnit* Unit : *Group)
		{
			++Have.FindOrAdd(Unit->Type);
		}
	}
	int32 Open = 0;
	for (const UWarMine* Mine : Now.Mines)
	{
		Open += FMath::Max(OpenPlaces(Now, *Mine), 0);
	}
	int32 Coming = 0;
	int32 Out = Now.Builders.FilterByPredicate([](const UWarUnit* Unit) { return !Unit->Doing(EWarOrder::Work); }).Num();
	for (const UWarBuilding* Building : Now.Buildings)
	{
		for (const FWarWork& Work : Building->Queue)
		{
			++Have.FindOrAdd(Work.What);
			const FWarUnitType* Type = Catalog.Unit(Work.What);
			Coming += Type && Type->Tags.Contains(TEXT("builder"));
		}
	}
	const bool bBuilder = Coming == 0 && Out < FMath::RoundToInt32(Value(TEXT("builders-kept"))) + (Open > 1 ? 1 : 0);

	for (UWarBuilding* Building : Now.Buildings)
	{
		if (!Building->IsFinished() || Building->Queue.Num() >= FMath::RoundToInt32(Value(TEXT("queue-most"))))
		{
			continue;
		}
		// The unit it has the fewest of for its part, or while it cannot pay for that one the next it can.
		TArray<TPair<float, FName>> Choices;
		for (const TArray<FString>& Row : Rows(TEXT("army")))
		{
			const FName Unit(*Row[0]);
			if (Offers(Now, *Building, Building->Plan().Training(Unit)))
			{
				Choices.Emplace((Have.FindRef(Unit) + 1) / FMath::Max(FCString::Atof(*Row[1]), 0.01f), Unit);
			}
		}
		Choices.StableSort([](const TPair<float, FName>& A, const TPair<float, FName>& B) { return A.Key < B.Key; });
		const float Most = Choices.IsEmpty() ? 0.f : Choices[0].Key * Value(TEXT("second-choice"));
		Choices.RemoveAll([&](const TPair<float, FName>& Each) { return Each.Key > Most; });
		for (const TPair<FName, FWarUnitType>& Each : Catalog.Units)
		{
			if (bBuilder && Each.Value.Tags.Contains(TEXT("builder")) && Offers(Now, *Building, Building->Plan().Training(Each.Key)))
			{
				Choices.Insert({0.f, Each.Key}, 0);
			}
		}
		if (Choices.IsEmpty())
		{
			continue;
		}
		if (!Mind.Told.Contains(Building))
		{
			Mind.Told.Add(Building);
			return Ask(Now, TEXT("rally"), Building, NAME_None, Mind.Rally);
		}
		if (Now.Unit == FWarCost() && Now.Side->ArmyUsed < Now.Side->ArmyLimit)
		{
			Now.Unit = WarLinks::Price(*GetWorld(), *Now.Side, Catalog.Unit(Choices[0].Value)->Cost, Choices[0].Value);
		}
		for (const TPair<float, FName>& Each : Choices)
		{
			if (Covers(Now.Free, WarLinks::Price(*GetWorld(), *Now.Side, Catalog.Unit(Each.Value)->Cost, Each.Value)) && Ask(Now, TEXT("train"), Building, Each.Value))
			{
				return true;
			}
		}
	}
	return false;
}

bool UWarComputer::Trade(FMind& Mind, const FScene& Now)
{
	// Lacks: for what it saves for and for the next unit. Spare: what neither of them needs, nor what comes after, nor a reserve.
	FWarCost Lacks, Spare;
	EWarResource From = EWarResource::Gold, For = EWarResource::Gold;
	int32 All = 0;
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		const EWarResource Kind = EWarResource(Index);
		Lacks[Kind] = FMath::Max(Now.Unit[Kind] - Now.Free[Kind], 0);
		Spare[Kind] = FMath::Max(Now.Free[Kind] - Now.Unit[Kind] - Now.Later[Kind] - FMath::RoundToInt32(Value(TEXT("computer-keep"), TradeFile)), 0);
		All += Spare[Kind];
		From = Spare[Kind] > Spare[From] ? Kind : From;
		For = Lacks[Kind] > Lacks[For] ? Kind : For;
	}
	const int32 Rate = WarLinks::TradeRate(*GetWorld(), Now.Side->Number);
	if (Lacks[For] <= 0 || Rate <= 0)
	{
		return false;
	}
	UWarBuilding* const* Post = Now.Buildings.FindByPredicate([](const UWarBuilding* Each) { return WarLinks::Trades(*Each); });
	if (!Post)
	{
		Mind.bWantsPost |= All * Rate / 100 >= Value(TEXT("computer-post-worth"), TradeFile);
		return false;
	}
	const int32 Least = FMath::RoundToInt32(Value(TEXT("computer-least"), TradeFile));
	if (Spare[From] < Least)
	{
		return false; // not each few that come in
	}
	FWarCommand Command;
	Command.Verb = TEXT("trade");
	Command.Subject = *Post;
	Command.What = War::Name(From);
	Command.For = War::Name(For);
	Command.Number = FMath::Clamp(FMath::DivideAndRoundUp(Lacks[For] * 100, Rate), Least, Spare[From]);
	return Match->Command(Now.Side->Number, Command).IsEmpty();
}

bool UWarComputer::March(FMind& Mind, const FScene& Now, const FVector& From)
{
	Mind.Prey = nullptr;
	Mind.Tries = 0;
	double Best = MAX_dbl;
	const auto Try = [&](UWarBody* Body)
	{
		const double Way = FVector::Dist2D(Body->Place(), From);
		if (Way < Best)
		{
			Best = Way;
			Mind.Prey = Body;
			Mind.Goal = Body->Place();
		}
	};
	for (auto It = Mind.Seen.CreateIterator(); It; ++It)
	{
		UWarBody* Body = It->Get();
		if (!Body || !Body->IsAlive() || Body->GetSide() == Now.Side->Number || Body->GetSide() == War::Neutral)
		{
			It.RemoveCurrent();
			continue;
		}
		Try(Body);
	}
	for (UWarBody* Enemy : Now.Enemies)
	{
		Try(Enemy);
	}
	if (Mind.Prey.IsValid())
	{
		return true;
	}
	// Nothing known: the starts of the others first, then from mine to mine.
	TArray<FVector> Places;
	for (TActorIterator<AWarStart> It(GetWorld()); It; ++It)
	{
		const AWarSide* Other = Match->Side(It->Side);
		if (Other && Other != Now.Side && !Other->bLost)
		{
			Places.Add(It->GetActorLocation());
		}
	}
	for (const UWarMine* Mine : Now.Mines)
	{
		Places.Add(Mine->Place());
	}
	if (Places.IsEmpty())
	{
		return false;
	}
	Mind.Goal = Places[Mind.Tour++ % Places.Num()];
	return true;
}

bool UWarComputer::GetsBase(const FMind& Mind, const FScene& Now) const
{
	for (const UWarBuilding* Site : Now.Buildings)
	{
		if (Site->Plan().bBase)
		{
			// Only a builder goes back to a site; the hero finishes the one he is at.
			return !Now.Builders.IsEmpty() || Now.Converters.ContainsByPredicate([&](const UWarUnit* Each) { return Each->Doing(EWarOrder::Build) && Each->Now()->Target == Site; });
		}
	}
	const TArray<FString>* Row = Rows(TEXT("build-order")).FindByPredicate([](const TArray<FString>& Each) { return FWarBuildingPlan::Of(FName(*Each[0])).bBase; });
	if (!Row || (Now.Builders.IsEmpty() && !Now.Converters.ContainsByPredicate([](const UWarUnit* Each) { return Each->Has(TEXT("hero")); })))
	{
		return false;
	}
	const FName Base(*(*Row)[0]);
	if (Match->Seconds() < Mind.NoRoom.FindRef(Base))
	{
		return false;
	}
	const FWarCost Price = WarLinks::Price(*GetWorld(), *Now.Side, FWarBuildingPlan::Of(Base).At(1).Cost);
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		const EWarResource Kind = EWarResource(Index);
		if (Price[Kind] > Now.Side->Stock[Kind] && !Now.Mines.ContainsByPredicate([&](const UWarMine* Mine) { return Mine->IsAlive() && Mine->GetSide() == Now.Side->Number && Mine->Kind == Kind; }))
		{
			return false;
		}
	}
	return true;
}

bool UWarComputer::Attack(FMind& Mind, const FScene& Now)
{
	const double Time = Match->Seconds();
	TArray<UWarUnit*> Wave;
	for (const TWeakObjectPtr<UWarUnit>& Unit : Mind.Wave)
	{
		if (Unit.IsValid() && Unit->IsAlive())
		{
			Wave.Add(Unit.Get());
		}
	}
	if (Time >= Mind.PlanAt && (Time < Value(TEXT("first-attack-seconds")) || (!Mind.bHadBase && GetsBase(Mind, Now))))
	{
		Mind.PlanAt = Time + Value(TEXT("plan-seconds")); // what it has at the start guards the site
	}
	else if (Time >= Mind.PlanAt)
	{
		// Those of an attack that still goes on are not counted: enough new ones follow them.
		Mind.PlanAt = Time + Value(TEXT("plan-seconds"));
		const int32 Home = Now.Soldiers.Num() - Wave.Num();
		// It gathers more after each attack, and gives up one of them for each minute that takes.
		const float Share = FWarComputerLevel::Of(Now.Side).Attack;
		const float First = Value(TEXT("wave-first")) * Share;
		const float More = FMath::Min(First + Mind.Waves * Value(TEXT("wave-more")) * Share, Value(TEXT("wave-most")) * Share);
		const float Enough = FMath::Max(First, More - (Time - Mind.WaveAt) / 60.0);
		const bool bFull = Now.Side->ArmyLimit > 0 && Now.Side->ArmyUsed >= Now.Side->ArmyLimit - 1 && Home >= First;
		if ((Home >= Enough || bFull) && March(Mind, Now, Mind.Home) && (bFull || StrengthOf(Now.Soldiers) >= Towers(Mind, Mind.Goal, Room) * Value(TEXT("tower-share"))))
		{
			Mind.Wave.Reset();
			for (UWarUnit* Unit : Now.Soldiers)
			{
				Mind.Wave.Add(Unit);
			}
			Mind.WaveSize = Now.Soldiers.Num();
			++Mind.Waves;
			Mind.WaveAt = Time;
			Mind.MarchAt = Time + MarchEvery;
			UE_LOG(LogWar, Display, TEXT("Computer %d attacks with %d soldiers at %.0f s"), Now.Side->Number, Mind.WaveSize, Time);
			return Send(Now, Now.Soldiers, EWarOrder::AttackMove, Mind.Goal);
		}
	}
	if (Wave.IsEmpty())
	{
		Mind.Wave.Reset();
		return false;
	}

	if (Time < Mind.MarchAt)
	{
		return false;
	}
	Mind.MarchAt = Time + MarchEvery;
	const FVector Middle = MiddleOf(Wave);
	if (Wave.Num() < Mind.WaveSize * Value(TEXT("retreat-share")) && StrengthOf(Wave) < Danger(Now, Middle, Value(TEXT("danger-cells")) * War::Cell))
	{
		UE_LOG(LogWar, Display, TEXT("Computer %d goes home with %d of %d soldiers"), Now.Side->Number, Wave.Num(), Mind.WaveSize);
		Mind.Wave.Reset();
		Mind.PlanAt = Time + Value(TEXT("plan-seconds"));
		return Send(Now, Wave, EWarOrder::Move, Mind.Rally);
	}
	TArray<UWarUnit*> Idle = Wave.FilterByPredicate([](const UWarUnit* Unit) { return !Unit->Now(); });
	if (Idle.IsEmpty())
	{
		return false;
	}
	UWarBody* Prey = Mind.Prey.Get();
	const bool bPrey = Prey && Prey->IsAlive() && Prey->GetSide() != Now.Side->Number && Prey->GetSide() != War::Neutral;
	if (bPrey && Now.Enemies.Contains(Prey))
	{
		return Send(Now, Idle, EWarOrder::Attack, Prey->Place(), Prey);
	}
	// On to the next place when this one is done with, or cannot be reached.
	const bool bThere = Idle.ContainsByPredicate([&](const UWarUnit* Unit) { return FVector::Dist2D(Unit->Place(), Mind.Goal) < 2.f * Near; });
	const bool bPreyGone = !Mind.Prey.IsExplicitlyNull() && !bPrey;
	if ((bPreyGone || bThere || ++Mind.Tries > MostTries) && !March(Mind, Now, Middle))
	{
		return false;
	}
	return Send(Now, Idle, EWarOrder::AttackMove, Mind.Goal);
}

bool UWarComputer::Repair(FMind& Mind, const FScene& Now)
{
	if (Match->Seconds() < Mind.RepairAt)
	{
		return false;
	}
	Mind.RepairAt = Match->Seconds() + Value(TEXT("repair-seconds"));
	const float Chance = FWarComputerLevel::Of(Now.Side).Repairs;
	if (Chance < 1.f && Match->Dice.FRand() >= Chance)
	{
		return false; // the weaker levels often do not notice
	}
	for (UWarBuilding* Building : Now.Buildings)
	{
		if (Building->IsFinished() && Building->Hits < Building->MaxHits * Value(TEXT("repair-share")) && Ask(Now, TEXT("repair"), Building))
		{
			return true;
		}
	}
	return false;
}
