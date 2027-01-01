#include "Game/Economy/WarEconomy.h"

#include "Game/WarTiming.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Economy/WarMine.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "RTSCameraComponent.h"
#include "RTSUnitClips.h"

namespace
{
	constexpr float Door = 60.f;        // cm from the edge of a mine where a builder goes in
	const FName MineFile = TEXT("mine");
	const FName WorkerFile = TEXT("mine-worker");
	const FName ConvertFile = TEXT("conversion");
	const FName Begun = TEXT("begun");  // FWarOrder::What of a conversion under way

	double Number(FName File, const TCHAR* Parameter)
	{
		return FWarCatalog::Get().Number(File, Parameter);
	}

	double Table(FName File, const TCHAR* Id, double Key, int32 Column = 1)
	{
		const FWarTable* Found = FWarCatalog::Get().Table(File, Id);
		return Found ? Found->At(Key, Column) : 0.0;
	}
}

bool UWarEconomy::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarEconomy::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	Match->On(EWarPhase::Economy).AddUObject(this, &UWarEconomy::Step);
	Match->OnDeath.AddWeakLambda(this, [this](UWarBody& Body, UWarBody* By)
	{
		if (UWarMine* Mine = Cast<UWarMine>(&Body))
		{
			Razed(*Mine, By);
		}
	});
	Match->OnHurt.AddWeakLambda(this, [](UWarBody& Body, float, UWarBody*) { Body.Converting = -1.f; });
	Match->OnOrderEnded.AddWeakLambda(this, [](UWarUnit& Unit, const FWarOrder& Order)
	{
		if (Order.Kind == EWarOrder::Convert)
		{
			Unit.Converting = -1.f;
		}
	});
	Match->OnSideChanged.AddWeakLambda(this, [](UWarBody& Body, int32)
	{
		Body.Converting = -1.f;
		if (UWarMine* Mine = Cast<UWarMine>(&Body))
		{
			Mine->Workers = 0; // they die with the old owner's hold
			Mine->Owed = 0.f;
			Mine->Show();
		}
	});

	Match->Teach(EWarOrder::Work, [this](UWarUnit& Unit, FWarOrder& Order, float)
	{
		UWarMine* Mine = Cast<UWarMine>(Order.Target);
		if (!IsValid(Mine) || !CanWork(Unit, *Mine))
		{
			return EWarStep::Done;
		}
		const EWarWalk Way = Unit.WalkTo(*Mine, Door);
		if (Way != EWarWalk::Arrived)
		{
			return Way == EWarWalk::Walking ? EWarStep::Going : EWarStep::Done;
		}
		Mine->Workers += PlacesOf(Unit);
		Unit.Stop();
		Unit.GetOwner()->Destroy();
		return EWarStep::Going; // nobody is left to end the order
	});
	Match->Teach(EWarOrder::Convert, [this](UWarUnit& Unit, FWarOrder& Order, float Seconds)
	{
		if (Order.What == Begun)
		{
			// Damage has put its progress away; it does not begin again by itself.
			return !Unit.IsConverting() || Advance(Unit, Seconds) ? EWarStep::Done : EWarStep::Going;
		}
		if (!CanConvert(Unit))
		{
			return EWarStep::Done;
		}
		if (const UWarBody* Target = Order.Target)
		{
			if (!IsValid(Target) || !Target->CanBeConverted() || Target->GetSide() == Unit.GetSide())
			{
				return EWarStep::Done;
			}
			if (Target->DistanceTo(Unit.Place()) > Reach(Unit))
			{
				return Unit.WalkTo(*Target, Reach(Unit) - Unit.Radius()) == EWarWalk::Blocked ? EWarStep::Done : EWarStep::Going;
			}
		}
		if (InReach(Unit).IsEmpty())
		{
			return EWarStep::Done;
		}
		Unit.Halt();
		Unit.Converting = 0.f;
		const URTSUnitClips* Clips = Unit.Clips();
		if (Clips && Clips->Convert)
		{
			// To the player, who sees the wave from the front: WBC2 draws it in this one direction.
			Unit.Face(Unit.Place() - FRotator(0.f, GetDefault<URTSCameraComponent>()->HomeYaw, 0.f).Vector() * War::Cell);
			Unit.Act(Clips->Convert, true); // UWarUnit::Finish ends it with the order
		}
		Order.What = Begun;
		return EWarStep::Going;
	});
	Match->TeachClick(70, [this](const UWarUnit& Unit, UWarBody* Target, const FVector&, FWarOrder& Out)
	{
		Out.Kind = EWarOrder::Convert;
		Out.Target = Target;
		return Target && CanConvert(Unit) && Target->CanBeConverted() && Target->GetSide() != Unit.GetSide();
	});
	Match->TeachCommand(TEXT("convert"), [this](AWarSide& Side, const FWarCommand& Command) -> FString
	{
		UWarBuilding* Building = Cast<UWarBuilding>(Command.Subject);
		if (!Building || Building->GetSide() != Side.Number || !CanConvert(*Building))
		{
			return TEXT("Only your finished ") + UWarBuildings::BaseOf(Side.Race) + TEXT(" converts");
		}
		if (!Building->Queue.IsEmpty() || Building->IsConverting())
		{
			return TEXT("It is busy");
		}
		if (InReach(*Building).IsEmpty())
		{
			return TEXT("There is nothing here to convert");
		}
		Building->Converting = 0.f;
		return FString();
	});
	Match->TeachCommand(TEXT("stop-converting"), [](AWarSide& Side, const FWarCommand& Command) -> FString
	{
		if (!Command.Subject || Command.Subject->GetSide() != Side.Number || !Command.Subject->IsA<UWarBuilding>())
		{
			return TEXT("Not your building");
		}
		Command.Subject->Converting = -1.f;
		return FString();
	});
	for (const TCHAR* Verb : {TEXT("train"), TEXT("research"), TEXT("upgrade")})
	{
		Match->TeachCommand(Verb, [](const FWarCommand& Command) { return Command.Subject && Command.Subject->IsConverting(); },
			[](AWarSide&, const FWarCommand&) { return FString(TEXT("It does nothing else while it converts")); });
	}
	Match->TeachClick(90, [this](const UWarUnit& Unit, UWarBody* Target, const FVector&, FWarOrder& Out)
	{
		const UWarMine* Mine = Cast<UWarMine>(Target);
		Out.Kind = EWarOrder::Work;
		Out.Target = Target;
		return Mine && CanWork(Unit, *Mine);
	});
	Match->TeachCommand(TEXT("raze"), [](const FWarCommand& Command) { return Command.Subject && Command.Subject->IsA<UWarMine>(); },
		[](AWarSide& Side, const FWarCommand& Command) -> FString
	{
		UWarBody& Mine = *Command.Subject;
		if (Mine.GetSide() != Side.Number || !Mine.IsAlive())
		{
			return TEXT("Not your mine");
		}
		Mine.Hurt(Mine.Hits, &Mine); // by its own side, which is paid
		return FString();
	});
}

UWarMine* UWarEconomy::SpawnMine(EWarResource Kind, int32 Level, const FVector& At)
{
	const FTransform Where(At);
	AWarMineSite* Site = GetWorld()->SpawnActorDeferred<AWarMineSite>(AWarMineSite::StaticClass(), Where, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	Site->Mine->SetupMine(Kind, Level);
	Site->FinishSpawning(Where);
	return Site->Mine;
}

float UWarEconomy::IncomePerSecond(const UWarMine& Mine) const
{
	return Mine.IsAlive() ? FromMine(Mine) + Learned(Mine) / Number(MineFile, TEXT("pay-every")) : 0.f;
}

float UWarEconomy::Learned(const UWarMine& Mine) const
{
	return GetWorld()->GetSubsystem<UWarBuildings>()->Learned(Mine.GetSide(), TEXT("income"), nullptr, TEXT("mines"));
}

float UWarEconomy::FromMine(const UWarMine& Mine) const
{
	const double Pays = Table(MineFile, TEXT("by-level"), Mine.Level, 3);
	const double Payment = Mine.IsDry() ? Pays * Number(MineFile, TEXT("dry-share")) : Pays + Mine.Workers * Number(MineFile, TEXT("worker-pay"));
	return Payment / Number(MineFile, TEXT("pay-every"));
}

int32 UWarEconomy::StockLimit(int32 Side) const
{
	int32 Best = 0;
	for (const UWarBody* Body : Match->Bodies())
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(Body);
		if (Building && Building->Plan().bBase && Building->GetSide() == Side && Building->IsAlive() && Building->IsFinished())
		{
			Best = FMath::Max(Best, Building->Level);
		}
	}
	return FMath::RoundToInt32(Table(MineFile, TEXT("stock-limit"), Best));
}

void UWarEconomy::Step(float Seconds)
{
	WAR_TIME(Economy);
	const TArray<TObjectPtr<UWarBody>> Now = Match->Bodies(); // the emptied ones go
	for (UWarBody* Body : Now)
	{
		if (Body->IsConverting() && Body->IsA<UWarBuilding>())
		{
			if (!Body->IsAlive() || Advance(*Body, Seconds))
			{
				Body->Converting = -1.f;
			}
		}
		UWarMine* Mine = Cast<UWarMine>(Body);
		if (!Mine || Mine->IsAlive())
		{
			continue;
		}
		Mine->Ruined = FMath::Max(Mine->Ruined - Seconds, 0.f);
		if (Mine->IsDry())
		{
			Mine->GetOwner()->Destroy();
		}
		else if (Mine->Ruined <= 0.f)
		{
			Mine->Hits = Mine->MaxHits;
			Mine->Show();
		}
	}
	SincePay += Seconds;
	const float Every = Number(MineFile, TEXT("pay-every"));
	if (SincePay >= Every - UE_KINDA_SMALL_NUMBER)
	{
		SincePay -= Every;
		Pay();
	}
}

void UWarEconomy::Pay()
{
	const float Every = Number(MineFile, TEXT("pay-every"));
	for (AWarSide* Side : Match->Sides())
	{
		Side->StockLimit = StockLimit(Side->Number);
	}
	for (UWarBody* Body : Match->Bodies())
	{
		UWarMine* Mine = Cast<UWarMine>(Body);
		AWarSide* Side = Mine ? Match->Side(Mine->GetSide()) : nullptr;
		if (!Side || !Mine->IsAlive() || Side->Stock[Mine->Kind] >= Side->StockLimit)
		{
			continue; // at the limit the mine keeps what it has
		}
		Mine->Owed += FromMine(*Mine) * Every;
		int32 Whole = FMath::FloorToInt32(Mine->Owed + UE_KINDA_SMALL_NUMBER);
		Mine->Owed -= Whole;
		if (!Mine->IsDry())
		{
			Whole = FMath::Min(Whole, Mine->Stock);
			Mine->Stock -= Whole;
			Mine->Show();
		}
		Side->Receive(Mine->Kind, Whole + FMath::RoundToInt32(Learned(*Mine))); // what a research adds is not taken out of the mine
	}
	for (AWarSide* Side : Match->Sides())
	{
		const UWarUnit* Hero = Match->Hero(Side->Number);
		for (int32 Index = 0; Hero && Index < War::Resources; ++Index)
		{
			const FWarHero& He = Hero->Learned();
			Side->Receive(EWarResource(Index), He.Gift(TEXT("income"), War::Name(EWarResource(Index))) + He.Gift(TEXT("income"), TEXT("all")));
		}
	}
}

void UWarEconomy::Razed(UWarMine& Mine, const UWarBody* By)
{
	const int32 Reward = FMath::Min(FMath::RoundToInt32(Table(MineFile, TEXT("by-level"), Mine.Level, 4)), Mine.Stock);
	if (AWarSide* Side = By ? Match->Side(By->GetSide()) : nullptr)
	{
		Side->Receive(Mine.Kind, Reward);
	}
	Mine.Stock = FMath::Max(Mine.Stock - FMath::RoundToInt32(Reward * Number(MineFile, TEXT("raze-loss"))), 0);
	Mine.Ruined = Number(MineFile, TEXT("rebuild-seconds"));
	Mine.Workers = 0;
	Mine.SetSide(War::Neutral);
	Mine.Show();
}

int32 UWarEconomy::PlacesOf(const UWarUnit& Unit) const
{
	if (!Unit.Has(TEXT("builder")))
	{
		return 0;
	}
	const FWarTable* Others = FWarCatalog::Get().Table(WorkerFile, TEXT("places-by-unit"));
	const FString Name = Unit.Type.ToString();
	const bool bOther = Others && Others->Rows.ContainsByPredicate([&](const TArray<FString>& Row) { return Row[0] == Name; });
	return FMath::RoundToInt32(bOther ? Others->At(Name) : Number(WorkerFile, TEXT("places")));
}

int32 UWarEconomy::Places() const
{
	return FMath::RoundToInt32(Number(MineFile, TEXT("places")));
}

bool UWarEconomy::CanWork(const UWarUnit& Unit, const UWarMine& Mine) const
{
	const int32 Takes = PlacesOf(Unit);
	// A dry mine gains nothing from workers, so none are spent on it.
	return Takes > 0 && Unit.GetSide() == Mine.GetSide() && Unit.IsAlive() && Mine.IsAlive() && !Mine.IsDry() && Mine.Workers + Takes <= Places();
}

bool UWarEconomy::CanConvert(const UWarBody& Body) const
{
	if (const UWarUnit* Unit = Cast<UWarUnit>(&Body))
	{
		return Unit->IsAlive() && (Unit->Has(TEXT("hero")) || Unit->Has(TEXT("general")));
	}
	const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	return Building && Building->Plan().bBase && Building->IsAlive() && Building->IsFinished();
}

float UWarEconomy::Reach(const UWarBody& Converter) const
{
	const UWarUnit* Unit = Cast<UWarUnit>(&Converter);
	const double Cells = !Unit ? Number(ConvertFile, TEXT("citadel-radius"))
		: Unit->Has(TEXT("hero")) ? FMath::Min(double(Unit->UnitType().Skill(EWarSkill::Command) + Unit->Learned().Items.Bonus(EWarSkill::Command)), Number(ConvertFile, TEXT("most-command")))
		: Number(ConvertFile, TEXT("general-radius"));
	return Cells * War::Cell;
}

float UWarEconomy::ConvertSeconds(const UWarBody& Converter) const
{
	const UWarUnit* Unit = Cast<UWarUnit>(&Converter);
	if (!Unit)
	{
		return Number(ConvertFile, TEXT("palace-time"));
	}
	// Holy Relic; in WBC2 a building that converts does not ask for it (0x51a250).
	const double Share = 1.0 + GetWorld()->GetSubsystem<UWarBuildings>()->Learned(Converter.GetSide(), TEXT("conversion-time"), nullptr, TEXT("side"));
	const auto Blessed = [Share](double Plain) { return Share < 1.0 ? float(FMath::Max(FMath::FloorToDouble(Plain * Share), 1.0)) : float(Plain); };
	if (Unit->Has(TEXT("hero")))
	{
		return Blessed(FMath::Min(Table(ConvertFile, TEXT("time-to-convert"), Unit->UnitType().Skill(EWarSkill::Conversion) + Unit->Learned().Items.Bonus(EWarSkill::Conversion)), Number(ConvertFile, TEXT("longest-time"))));
	}
	double Above = 0.0;
	for (const UWarBody* Body : Match->Bodies())
	{
		const UWarUnit* Hero = Cast<UWarUnit>(Body);
		if (Hero && Hero->GetSide() == Converter.GetSide() && Hero->IsAlive() && Hero->Has(TEXT("hero")))
		{
			Above = FMath::Max(Above, Hero->UnitType().Skill(EWarSkill::Conversion) + Hero->Learned().Items.Bonus(EWarSkill::Conversion) - Number(ConvertFile, TEXT("general-skill-from")));
		}
	}
	return Blessed(FMath::Max(Number(ConvertFile, TEXT("general-time")) - Above, Number(ConvertFile, TEXT("general-shortest"))));
}

TArray<UWarBody*> UWarEconomy::InReach(const UWarBody& Converter) const
{
	const FVector From = Converter.Place();
	const float Far = Reach(Converter);
	TArray<TPair<float, UWarBody*>> Found;
	for (UWarBody* Body : Match->Bodies())
	{
		if (Body->GetSide() != Converter.GetSide() && Body->CanBeConverted())
		{
			const float Distance = Body->DistanceTo(From);
			if (Distance <= Far)
			{
				Found.Emplace(Distance, Body);
			}
		}
	}
	Found.StableSort([](const auto& A, const auto& B) { return A.Key < B.Key; });
	TArray<UWarBody*> Nearest;
	const int32 Most = FMath::RoundToInt32(Number(ConvertFile, TEXT("most-buildings")));
	for (int32 Index = 0; Index < FMath::Min(Found.Num(), Most); ++Index)
	{
		Nearest.Add(Found[Index].Value);
	}
	return Nearest;
}

bool UWarEconomy::IsBeingTaken(const UWarBody& Body, int32 Side) const
{
	if (Body.GetSide() == Side || !Body.CanBeConverted())
	{
		return false;
	}
	for (const UWarBody* Each : Match->Bodies())
	{
		if (!IsValid(Each) || Each->GetSide() != Side || !Each->IsAlive())
		{
			continue;
		}
		const UWarUnit* Unit = Cast<UWarUnit>(Each);
		if ((Unit && Unit->Doing(EWarOrder::Convert) && Unit->Now()->Target == &Body) || (Each->IsConverting() && InReach(*Each).Contains(&Body)))
		{
			return true;
		}
	}
	return false;
}

bool UWarEconomy::Advance(UWarBody& Converter, float Seconds)
{
	Converter.Converting += Seconds / FMath::Max(ConvertSeconds(Converter), 1.f);
	if (Converter.Converting < 1.f - UE_KINDA_SMALL_NUMBER)
	{
		return false;
	}
	Converter.Converting = 1.f;
	// Looks again: also what a rival has just taken, so the last to finish holds it.
	for (UWarBody* Taken : InReach(Converter))
	{
		Taken->SetSide(Converter.GetSide()); // UWarBuildings pays its queue back to the new owner
	}
	return true;
}
