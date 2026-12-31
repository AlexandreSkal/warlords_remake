#include "Game/WarMatch.h"

#include "Game/WarTiming.h"
#include "Engine/World.h"
#include "Game/Combat/WarCombat.h"
#include "Game/WarCatalog.h"
#include "Game/WarSide.h"
#include "Game/WarStandIn.h"
#include "Game/WarUnit.h"
#include "GameFramework/Character.h"
#include "RTSUnitMovement.h"
#include "RTSUnitOrders.h"

namespace
{
	TAutoConsoleVariable<bool> CVarSpreadRules(TEXT("warlords.SpreadRules"), true,
		TEXT("Work of a step of the rules for every unit is spread over the frames of the step; 0 plays it in one."));
	constexpr int32 MostSteps = 5;       // in one frame; after a long stall the match goes on from there
	constexpr float Spacing = 130.f;     // cm between units sent to one place
	constexpr float MusterLead = 400.f;  // cm ahead of their middle where they form up, so that few have to turn back
	constexpr float MusterOut = 120.f;   // cm; who stands no farther than this from his place is in formation already
	constexpr float MusterFew = 0.1f;    // share of them nobody waits for
	constexpr float ArrivedNear = 1500.f; // cm from where a group was sent: who stands idle there belongs to it still
	constexpr float LongMove = 5.f * War::Cell; // from here on a group turns to face its way

	const FName TagFlier(TEXT("flier"));

	/** A value of content/mechanics/formation.json. */
	float Forming(const TCHAR* Name) { return float(FWarCatalog::Get().Number(TEXT("formation"), Name)); }
}

void UWarMatch::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Dice.Initialize(SeedFrom(FCommandLine::Get()));
	UE_LOG(LogWar, Display, TEXT("The dice of this match start from -WarSeed=%d"), Dice.GetInitialSeed());
	if (URTSUnitMovement* Army = Collection.InitializeDependency<URTSUnitMovement>())
	{
		TeachWay(*Army);
	}
	Teach(EWarOrder::Move, [](UWarUnit& Unit, FWarOrder& Order, float)
	{
		return Unit.Walk(Order.Place) == EWarWalk::Walking ? EWarStep::Going : EWarStep::Done;
	});
	TeachClick(0, [](const UWarUnit&, UWarBody*, const FVector& Place, FWarOrder& Out)
	{
		Out.Kind = EWarOrder::Move;
		Out.Place = Place;
		return true;
	});
	TeachCommand(TEXT("formation"), [this](AWarSide& Asking, const FWarCommand& Wanted) { return SetFormation(Asking, Wanted); });
	TeachCommand(TEXT("stop"), [](AWarSide& Asking, const FWarCommand& Wanted)
	{
		for (UWarBody* Body : Wanted.Units)
		{
			UWarUnit* Unit = Cast<UWarUnit>(Body);
			if (IsValid(Unit) && Unit->IsAlive() && Unit->GetSide() == Asking.Number)
			{
				Unit->Stop();
			}
		}
		return FString();
	});
}

void UWarMatch::TeachWay(URTSUnitMovement& Army) const
{
	const auto Value = [](const TCHAR* Name) { return float(FWarCatalog::Get().Number(TEXT("step-aside"), Name)); };
	const FRTSStepAside Rule = {Value(TEXT("look-cells")) * War::Cell, Value(TEXT("reach-cells")) * War::Cell, Value(TEXT("gap-cells")) * War::Cell,
		Value(TEXT("wait-seconds")), Value(TEXT("look-seconds"))};
	Army.MakeWay(Rule, [](const ACharacter& Character) -> FRTSStanding
	{
		const UWarUnit* Unit = Character.FindComponentByClass<UWarUnit>();
		if (!Unit)
		{
			return {};
		}
		const UWarCombat* Combat = Character.GetWorld()->GetSubsystem<UWarCombat>();
		// An order of any kind, a fight or the order to stand its ground keeps it where it is.
		return {Unit->GetSide(), !Unit->Now() && !Unit->Upon() && Unit->Stance != EWarStance::StandGround && !(Combat && Combat->Victim(*Unit)), Unit->Has(TagFlier)};
	});
}

int32 UWarMatch::SeedFrom(const TCHAR* CommandLine)
{
	int32 Seed = 0;
	return FParse::Value(CommandLine, TEXT("WarSeed="), Seed) ? Seed : int32(FPlatformTime::Cycles64() & 0x7fffffff);
}

bool UWarMatch::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarMatch::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarMatch, STATGROUP_Tickables);
}

AWarSide* UWarMatch::AddSide(int32 Number)
{
	if (AWarSide* Already = Side(Number))
	{
		return Already;
	}
	AWarSide* Made = GetWorld()->SpawnActor<AWarSide>();
	Made->Number = Number;
	Made->Dress();
	Join(*Made);
	return Made;
}

void UWarMatch::Join(AWarSide& Side)
{
	AllSides.AddUnique(&Side);
}

AWarSide* UWarMatch::Side(int32 Number) const
{
	const TObjectPtr<AWarSide>* Found = AllSides.FindByPredicate([&](const AWarSide* Each) { return Each->Number == Number; });
	return Found ? Found->Get() : nullptr;
}

const UWarUnit* UWarMatch::Hero(int32 Number) const
{
	static const FName Tag(TEXT("hero"));
	for (const UWarBody* Body : AllBodies)
	{
		const UWarUnit* Unit = Body->GetSide() == Number && Body->IsAlive() ? Cast<UWarUnit>(Body) : nullptr;
		if (Unit && Unit->Has(Tag))
		{
			return Unit;
		}
	}
	return nullptr;
}

UWarUnit* UWarMatch::SpawnUnit(FName Type, int32 Side, const FVector& At, float Yaw, const FWarHero* Hero)
{
	const FWarUnitType* Sheet = FWarCatalog::Get().Unit(Type);
	if (!Sheet)
	{
		UE_LOG(LogWar, Error, TEXT("No unit %s in content/balance/units"), *Type.ToString());
		return nullptr;
	}
	FActorSpawnParameters How;
	How.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
	const AWarSide* Owner = this->Side(Side);
	const FName Body = Hero && Owner && !Hero->Body.IsNone() ? WarStandIn::HeroBody(Owner->Race, Hero->Body) : NAME_None;
	UClass* Class = Body.IsNone() ? nullptr : WarStandIn::UnitClass(Body);
	if (!Class || Class == AWarStandInUnit::StaticClass())
	{
		Class = WarStandIn::UnitClass(Type);
	}
	const float Half = Class->GetDefaultObject<AActor>()->GetSimpleCollisionHalfHeight();
	AActor* Actor = GetWorld()->SpawnActor<AActor>(Class, FTransform(FRotator(0.f, Yaw, 0.f), At + FVector(0.f, 0.f, Half)), How);
	if (AWarStandInUnit* Plain = Cast<AWarStandInUnit>(Actor))
	{
		Plain->Dress(*Sheet, Owner ? Owner->Colour : FLinearColor::Gray);
	}
	UWarUnit* Unit = NewObject<UWarUnit>(Actor);
	if (Hero)
	{
		Unit->SetLearned(*Hero);
		Unit->Setup(Hero->Grown(*Sheet), Side);
	}
	else
	{
		Unit->Setup(*Sheet, Side);
	}
	Unit->RegisterComponent();
	return Unit;
}

void UWarMatch::Add(UWarBody& Body)
{
	AllBodies.AddUnique(&Body);
	OnAdded.Broadcast(Body);
}

void UWarMatch::Remove(UWarBody& Body)
{
	if (AllBodies.Remove(&Body))
	{
		OnRemoved.Broadcast(Body);
	}
}

void UWarMatch::TeachClick(int32 Priority, FChooseOrder Choose)
{
	Clicks.Emplace(Priority, MoveTemp(Choose));
	Clicks.StableSort([](const auto& A, const auto& B) { return A.Key > B.Key; });
}

void UWarMatch::Order(int32 Number, TConstArrayView<UWarUnit*> Units, const FWarOrder& Order, bool bQueue)
{
	TArray<UWarUnit*> Group;
	FVector Middle = FVector::ZeroVector;
	float Slowest = MAX_flt;
	for (UWarUnit* Unit : Units)
	{
		// Who sits in a tower hears nothing; a builder in his site has an order in hand.
		if (IsValid(Unit) && Unit->IsAlive() && Unit->GetSide() == Number && (Unit->IsOnMap() || Unit->Now()))
		{
			Group.AddUnique(Unit);
			Middle += Unit->Place();
			Slowest = FMath::Min(Slowest, WarPace(Unit->SpeedPoints()));
		}
	}
	if (Group.IsEmpty())
	{
		return;
	}
	OnGiven.Broadcast(Number, Group, Order);
	Middle /= Group.Num();
	const bool bPlace = !Order.Target && Group.Num() > 1;
	TArray<FVector> Places, Forms;
	int32 Muster = 0;
	if (bPlace)
	{
		// The shape turns to face a long move; after a short one it faces as it did.
		TArray<WarFormation::FMember> Members;
		FVector Faced = FVector::ZeroVector;
		for (const UWarUnit* Unit : Group)
		{
			const FWarUnitType& Type = Unit->UnitType();
			Members.Add({Unit->Place(), WarFormation::RankOf(Type), Type.Combat, Unit->Radius()});
			Faced += Unit->Facing().Vector();
		}
		const EWarFormation Formation = FormationOf(Group);
		const FVector Facing = WarFormation::Facing(Middle, Order.Place, Faced, LongMove);
		Places = WarFormation::Shape(Formation, Members, Facing, Order.Place, Spacing);

		// To an attack from afar they march in formation: they take it first, unless they stand in it, an enemy is near or they are
		// too far from each other. Computer players do the same.
		if (Order.Kind == EWarOrder::AttackMove && !bQueue && Group.Num() >= Forming(TEXT("units")) && FVector::Dist2D(Middle, Order.Place) > Forming(TEXT("way-cells")) * War::Cell)
		{
			const FVector Way = (Order.Place - Middle).GetSafeNormal2D(), Front = Middle + Way * MusterLead;
			const float Spread = Forming(TEXT("spread-cells")) * War::Cell, Back = Forming(TEXT("back-cells")) * War::Cell, Quiet = Forming(TEXT("quiet-cells")) * War::Cell;
			Forms = WarFormation::Shape(Formation, Members, Facing, Front, Spacing);
			// The middle of a shape is not that of its units, with engines or fliers behind: those who stand in it already would move.
			FVector Off = Front;
			for (const FVector& Form : Forms) { Off -= Form / Forms.Num(); }
			for (FVector& Form : Forms) { Form += FVector(Off.X, Off.Y, 0.0); }
			bool bFit = true, bStand = true;
			for (int32 Index = 0; Index < Group.Num(); ++Index)
			{
				const FVector At = Group[Index]->Place();
				bFit &= FVector::Dist2D(At, Middle) < Spread && ((Forms[Index] - At) | Way) > -Back;
				bStand &= FVector::Dist2D(At, Forms[Index] - Way * MusterLead) < MusterOut;
			}
			if (bFit && !bStand)
			{
				GetWorld()->GetSubsystem<UWarCombat>()->Near(Middle, Quiet + Spread, [&](UWarBody& Body)
				{
					if (bFit && Body.IsA<UWarUnit>() && Group[0]->IsEnemyOf(Body))
					{
						bFit = !Group.ContainsByPredicate([&](const UWarUnit* Unit) { return Body.DistanceTo(Unit->Place()) < Quiet; });
					}
				});
			}
			const URTSUnitMovement* Army = GetWorld()->GetSubsystem<URTSUnitMovement>();
			if (bFit && !bStand && Army && Group[0]->Character() && Army->IsOpen(*Group[0]->Character(), Middle, Front))
			{
				for (auto It = Musters.CreateIterator(); It; ++It) // of groups that fell or were sent elsewhere
				{
					if (It->Value.Until < Seconds()) { It.RemoveCurrent(); }
				}
				Muster = ++LastMuster;
				FMuster& New = Musters.Add(Muster);
				for (UWarUnit* Unit : Group) { New.Missing.Add(Unit); }
				New.All = Group.Num();
				New.Until = Seconds() + Forming(TEXT("most-seconds"));
			}
		}
	}
	for (int32 Index = 0; Index < Group.Num(); ++Index)
	{
		UWarUnit* Unit = Group[Index];
		FWarOrder Own = Order;
		if (bPlace)
		{
			Own.Place = Places[Index];
			Own.Aim = Order.Place;
			Own.MostSpeed = Slowest;
			if (Muster)
			{
				Own.Muster = Muster;
				Own.Form = URTSUnitOrders::WalkableGoal(Unit->GetOwner(), Forms[Index]);
			}
		}
		if (!Own.Target)
		{
			Own.Place = URTSUnitOrders::WalkableGoal(Unit->GetOwner(), Own.Place);
		}
		Unit->Give(Own, bQueue);
	}
}

bool UWarMatch::FormsUp(UWarUnit& Unit, FWarOrder& Order)
{
	FMuster* Mine = Order.Muster ? Musters.Find(Order.Muster) : nullptr;
	if (!Mine)
	{
		Order.Muster = 0;
		return false;
	}
	if (Unit.Walk(Order.Form) != EWarWalk::Walking || FVector::Dist2D(Unit.Place(), Order.Form) < MusterOut)
	{
		Mine->Missing.Remove(&Unit);
	}
	// Who fell or was sent elsewhere is not waited for.
	for (auto It = Mine->Missing.CreateIterator(); It; ++It)
	{
		const UWarUnit* Each = It->Get();
		if (!Each || !Each->IsAlive() || !Each->Now() || Each->Now()->Muster != Order.Muster) { It.RemoveCurrent(); }
	}
	if (Mine->Missing.Num() > MusterFew * Mine->All && Seconds() < Mine->Until)
	{
		return true;
	}
	SetOut(Order);
	return false;
}

void UWarMatch::SetOut(FWarOrder& Order)
{
	Musters.Remove(Order.Muster);
	Order.Muster = 0;
}

EWarFormation UWarMatch::FormationOf(TConstArrayView<UWarUnit*> Units)
{
	int32 Counts[int32(EWarFormation::TwoFlanks) + 1] = {};
	EWarFormation Most = EWarFormation::Block;
	for (const UWarUnit* Unit : Units)
	{
		if (++Counts[int32(Unit->Formation)] > Counts[int32(Most)]) { Most = Unit->Formation; }
	}
	return Most;
}

FString UWarMatch::SetFormation(AWarSide& Asking, const FWarCommand& Wanted)
{
	const int64 Formation = StaticEnum<EWarFormation>()->GetValueByNameString(Wanted.What.ToString());
	if (Formation == INDEX_NONE || Formation > int64(EWarFormation::TwoFlanks))
	{
		return FString::Printf(TEXT("There is no formation %s"), *Wanted.What.ToString());
	}
	TArray<UWarUnit*> Group;
	for (UWarBody* Body : Wanted.Units)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (IsValid(Unit) && Unit->IsAlive() && Unit->GetSide() == Asking.Number)
		{
			Unit->Formation = EWarFormation(Formation);
			Group.Add(Unit);
		}
	}
	// They take it at once where they stand, or on the way they are all going; not in the middle of a fight or of other work.
	if (Group.Num() < 2)
	{
		return FString();
	}
	const UWarCombat* Combat = GetWorld()->GetSubsystem<UWarCombat>();
	FWarOrder Again;
	Again.Kind = EWarOrder::Move;
	const FWarOrder* First = nullptr; // of those on their way; others may have arrived
	for (const UWarUnit* Unit : Group) { First = First ? First : Unit->Now(); }
	for (const UWarUnit* Unit : Group)
	{
		const FWarOrder* Now = Unit->Now();
		const bool bMarch = Now && (Now->Kind == EWarOrder::Move || Now->Kind == EWarOrder::AttackMove) && Now->Kind == First->Kind && !Now->Aim.IsZero() && Now->Aim.Equals(First->Aim, 1.0);
		const bool bRests = !Now && (!First || FVector::Dist2D(Unit->Place(), First->Aim) < ArrivedNear);
		if (!Unit->IsOnMap() || Unit->Upon() || Combat->Victim(*Unit) || Unit->Queue().Num() > 1 || !(bMarch || bRests))
		{
			return FString();
		}
		Again.Place += Unit->Place() / Group.Num();
	}
	if (First)
	{
		Again.Kind = First->Kind;
		Again.Place = First->Aim;
	}
	Order(Asking.Number, Group, Again, false);
	return FString();
}

bool UWarMatch::Reads(const UWarUnit& Unit, UWarBody* Target, const FVector& Place, FWarOrder& Out) const
{
	for (const TPair<int32, FChooseOrder>& Each : Clicks)
	{
		FWarOrder Meant;
		if (Each.Value(Unit, Target, Place, Meant))
		{
			Out = Meant;
			return true;
		}
	}
	return false;
}

void UWarMatch::Click(int32 Number, TConstArrayView<UWarUnit*> Units, UWarBody* Target, const FVector& Place, bool bQueue)
{
	// Units that read the same order go as one group.
	TArray<TPair<FWarOrder, TArray<UWarUnit*>>> Groups;
	for (UWarUnit* Unit : Units)
	{
		if (!IsValid(Unit) || !Unit->IsAlive() || Unit->GetSide() != Number)
		{
			continue;
		}
		FWarOrder Meant;
		if (Reads(*Unit, Target, Place, Meant))
		{
			auto* Same = Groups.FindByPredicate([&](const auto& Group) { return Group.Key.Kind == Meant.Kind && Group.Key.Target == Meant.Target; });
			(Same ? *Same : Groups.Emplace_GetRef(Meant, TArray<UWarUnit*>())).Value.Add(Unit);
		}
	}
	for (const auto& Group : Groups)
	{
		Order(Number, Group.Value, Group.Key, bQueue);
	}
}

FString UWarMatch::Command(int32 Number, const FWarCommand& Wanted)
{
	AWarSide* Asking = Side(Number);
	const FSomeCommand* Some = SomeCommands.FindByPredicate([&](const FSomeCommand& Each) { return Each.Verb == Wanted.Verb && Each.Takes(Wanted); });
	const FDoCommand* Do = Some ? &Some->Do : Commands.Find(Wanted.Verb);
	if (!Asking || Asking->bLost || !Do)
	{
		const FString Why = Do ? TEXT("This side takes no part") : FString::Printf(TEXT("Nobody knows how to %s"), *Wanted.Verb.ToString());
		OnCommand.Broadcast(Number, Wanted, Why);
		return Why;
	}
	const FString Why = (*Do)(*Asking, Wanted);
	OnCommand.Broadcast(Number, Wanted, Why);
	return Why;
}

void UWarMatch::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (!bRunning || GetWorld()->GetNetMode() == NM_Client)
	{
		return;
	}
	Left = FMath::Min(Left + DeltaTime, War::StepSeconds * MostSteps);
	// Left counts from the beginning of the step whose parts are being played.
	const bool bAtOnce = !CVarSpreadRules.GetValueOnGameThread() || DeltaTime >= War::StepSeconds - UE_KINDA_SMALL_NUMBER;
	while (bRunning)
	{
		if (Turn == 0)
		{
			if (Left < War::StepSeconds - UE_KINDA_SMALL_NUMBER)
			{
				break;
			}
			Left -= War::StepSeconds;
			Step();
		}
		else
		{
			if (!bAtOnce && Left < Turn * War::StepSeconds / Parts - UE_KINDA_SMALL_NUMBER)
			{
				break;
			}
			WAR_TIME(Step);
			Rest.Broadcast(Turn, War::StepSeconds);
		}
		Turn = (Turn + 1) % Parts;
	}
}

void UWarMatch::Step()
{
	WAR_TIME(Step);
	Played += War::StepSeconds;
	const TArray<TObjectPtr<UWarBody>> Now = AllBodies; // orders may add and remove bodies
	for (UWarBody* Body : Now)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (!IsValid(Unit) || !Unit->IsAlive() || !Unit->Now())
		{
			continue;
		}
		const FOrderStep* Do = Steps.Find(Unit->Now()->Kind);
		if (!Do)
		{
			UE_LOG(LogWar, Warning, TEXT("Nobody carries out order %s"), *UEnum::GetValueAsString(Unit->Now()->Kind));
			Unit->Finish();
			continue;
		}
		// The order works on a copy: what it does may change the queue.
		FWarOrder Current = *Unit->Now();
		Current.Seconds += War::StepSeconds;
		const int32 Queued = Unit->Orders.Num();
		const EWarStep Result = (*Do)(*Unit, Current, War::StepSeconds);
		if (Unit->IsAlive() && Unit->Orders.Num() == Queued && Unit->Doing(Current.Kind))
		{
			*Unit->Now() = Current;
			if (Result == EWarStep::Done)
			{
				OnOrderDone.Broadcast(*Unit, Current);
				Unit->Finish();
			}
		}
	}
	for (FWarOnStep& Phase : Phases)
	{
		Phase.Broadcast(War::StepSeconds);
	}
}
