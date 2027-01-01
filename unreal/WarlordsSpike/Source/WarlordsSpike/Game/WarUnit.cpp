#include "Game/WarUnit.h"

#include "Game/WarTiming.h"

#include "AIController.h"
#include "Engine/World.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Navigation/PathFollowingComponent.h"
#include "NavigationSystem.h"
#include "Net/UnrealNetwork.h"
#include "RTSUnitClips.h"
#include "RTSUnitMovement.h"
#include "TimerManager.h"

namespace
{
	constexpr float AskAgain = 0.25f;    // seconds between two paths of one unit
	constexpr float OffMesh = 40.f;      // cm from the nav mesh from where no path is found
	constexpr float GoalMoved = 50.f;    // cm after which a moving goal needs a new path
	constexpr float LieSeconds = 6.f;    // the dead stay in the match this long; UWarEffects keeps their figures longer
}

void UWarUnit::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(UWarUnit, In);
	DOREPLIFETIME(UWarUnit, On);
	DOREPLIFETIME(UWarUnit, Hero);
	DOREPLIFETIME(UWarUnit, Formation);
	DOREPLIFETIME(UWarUnit, Experience);
	DOREPLIFETIME(UWarUnit, Level);
	DOREPLIFETIME(UWarUnit, OwnName);
	DOREPLIFETIME(UWarUnit, MoreCombat);
	DOREPLIFETIME(UWarUnit, MoreSpeed);
	DOREPLIFETIME(UWarUnit, MoreResistance);
}

void UWarUnit::Setup(const FWarSheet& From, int32 InSide)
{
	Super::Setup(From, InSide);
}

void UWarUnit::SetLearned(const FWarHero& From)
{
	Hero = From;
	OwnSheet = nullptr;
}

const FWarUnitType* UWarUnit::Found() const
{
	// Asked many times in every step; the catalog lives as long as the game.
	if (!OwnSheet || SheetOf != Type)
	{
		OwnSheet = FWarCatalog::Get().Unit(Type);
		SheetOf = Type;
		if (OwnSheet && Hero.Level > 1)
		{
			Grown = MakeShared<FWarUnitType>(Hero.Grown(*OwnSheet));
			OwnSheet = Grown.Get();
		}
	}
	return OwnSheet;
}

const FWarSheet* UWarUnit::Sheet() const
{
	return Found();
}

const FWarUnitType& UWarUnit::UnitType() const
{
	const FWarUnitType* Mine = Found();
	static const FWarUnitType Unknown;
	return Mine ? *Mine : Unknown;
}

bool UWarUnit::Has(FName Tag) const
{
	return UnitType().Tags.Contains(Tag);
}

ACharacter* UWarUnit::Character() const
{
	return Cast<ACharacter>(GetOwner());
}

URTSUnitClips* UWarUnit::Clips() const
{
	if (!ClipsFound.IsValid())
	{
		ClipsFound = GetOwner()->FindComponentByClass<URTSUnitClips>();
	}
	return ClipsFound.Get();
}

void UWarUnit::BeginPlay()
{
	Super::BeginPlay();
	ACharacter* Body = Character();
	if (Body && GetOwner()->HasAuthority() && !Body->GetController())
	{
		Body->SpawnDefaultController();
	}
	SetPace(NAME_None, 1.f);
	const AWarSide* Mine = Match() ? Match()->Side(GetSide()) : nullptr;
	if (Mine && Clips())
	{
		Clips()->SetCloth(Mine->Cloth);
	}
}

void UWarUnit::Give(const FWarOrder& Order, bool bQueue)
{
	if (!IsAlive())
	{
		return;
	}
	if (!bQueue)
	{
		Stop();
	}
	Orders.Add(Order);
	Orders.Last().Seconds = 0.f;
}

void UWarUnit::Stop()
{
	Orders.SetNum(FMath::Min(Orders.Num(), 1)); // those that wait never began
	if (!Orders.IsEmpty())
	{
		Finish();
	}
	Halt();
}

void UWarUnit::Finish()
{
	const FWarOrder Ended = Orders[0];
	Orders.RemoveAt(0);
	bWalking = false;
	AskedAt = -1.0;
	Act(nullptr);
	if (Orders.IsEmpty())
	{
		Halt();
	}
	if (UWarMatch* Here = Match())
	{
		Here->OnOrderEnded.Broadcast(*this, Ended);
	}
}

void UWarUnit::Halt()
{
	bWalking = false;
	if (ACharacter* Body = Character())
	{
		if (URTSUnitMovement* Army = GetWorld()->GetSubsystem<URTSUnitMovement>())
		{
			Army->Stop(*Body);
		}
		if (AController* Controller = Body->GetController())
		{
			Controller->StopMovement();
		}
		Body->GetCharacterMovement()->StopMovementImmediately();
	}
}

bool UWarUnit::ComesDown()
{
	if (!On || !Now() || Doing(EWarOrder::Attack) || !Descend)
	{
		return false; // whoever only shoots, or has nothing to do, stays up
	}
	const TFunction<void()> Do = MoveTemp(Descend);
	Descend = nullptr;
	Do();
	return true;
}

EWarWalk UWarUnit::Walk(const FVector& To, float Within)
{
	if (ComesDown())
	{
		return EWarWalk::Walking;
	}
	if (FVector::Dist2D(Place(), To) <= Within)
	{
		if (bWalking)
		{
			Halt();
		}
		return EWarWalk::Arrived;
	}
	if (On)
	{
		return EWarWalk::Blocked; // a place on a wall is no larger than who stands there
	}
	ACharacter* Body = Character();
	AAIController* Controller = Body ? Cast<AAIController>(Body->GetController()) : nullptr;
	if (!Controller)
	{
		return EWarWalk::Blocked;
	}
	const double Time = GetWorld()->GetTimeSeconds();
	URTSUnitMovement* Army = GetWorld()->GetSubsystem<URTSUnitMovement>();
	FVector Home;
	if (!Now() && Army && Army->IsAside(*Body, Home) && FVector::Dist2D(Home, To) <= Within + Radius())
	{
		return EWarWalk::Walking; // it has left this place to let another pass, and goes back by itself
	}
	// On a nav mesh its steps are taken by URTSUnitMovement: the mesh leaves out what cannot be walked through.
	// Without one the engine walks it, against the walls it meets.
	const bool bStopped = !(Army && Army->IsWalking(*Body)) && Controller->GetMoveStatus() == EPathFollowingStatus::Idle;
	const bool bMayAsk = AskedAt < 0.0 || Time - AskedAt >= AskAgain;
	if (bMayAsk && (!bWalking || bStopped || FVector::Dist2D(Goal, To) > GoalMoved))
	{
		if (bWalking && bStopped && FVector::Dist2D(Goal, To) <= GoalMoved)
		{
			return EWarWalk::Blocked; // it ended as near as it gets
		}
		WAR_TIME(PathAsk);
		// Without a nav mesh around it, as in a test world, a unit walks straight.
		const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
		FNavLocation Near;
		const bool bPaths = Nav && Nav->ProjectPointToNavigation(Place(), Near, FVector(200.f, 200.f, 1000.f));
		const FVector Out = Near.Location + FVector(0.f, 0.f, GetOwner()->GetSimpleCollisionHalfHeight()) - Place();
		if (bPaths && Out.Size2D() > OffMesh)
		{
			// A crowd pushed it into the wall of a building, where no path begins and nothing moves: straight out first.
			Halt();
			AskedAt = -1.0;
			GetOwner()->AddActorWorldOffset(Out.GetClampedToMaxSize(Body->GetCharacterMovement()->GetMaxSpeed() * War::StepSeconds));
			return EWarWalk::Walking;
		}
		Goal = To;
		AskedAt = Time;
		const float Accepted = FMath::Max(Within * 0.5f, 5.f);
		const ERTSWalk Own = Army && bPaths ? Army->Walk(*Body, To, Accepted, true) : ERTSWalk::NotOurs;
		if (Own == ERTSWalk::Walking && !Walked)
		{
			Walked = Army->PlaceOf(*Body); // from now on its place is read there
		}
		bWalking = Own == ERTSWalk::Walking
			|| (Own == ERTSWalk::NotOurs && Controller->MoveToLocation(To, Accepted, false, bPaths, bPaths, true, nullptr, true) != EPathFollowingRequestResult::Failed);
		if (!bWalking)
		{
			return EWarWalk::Blocked;
		}
	}
	return EWarWalk::Walking;
}

EWarWalk UWarUnit::WalkAlong(TConstArrayView<FVector2D> Way, float Within)
{
	const FVector To(Way.Last(), Place().Z);
	if (ComesDown())
	{
		return EWarWalk::Walking;
	}
	ACharacter* Body = Character();
	URTSUnitMovement* Army = GetWorld()->GetSubsystem<URTSUnitMovement>();
	if (On || !Body || !Army || !Army->WalkAlong(*Body, Way, Within))
	{
		return Walk(To, Within);
	}
	if (!Walked)
	{
		Walked = Army->PlaceOf(*Body);
	}
	Goal = To;
	AskedAt = GetWorld()->GetTimeSeconds();
	bWalking = true;
	return EWarWalk::Walking;
}

EWarWalk UWarUnit::WalkTo(const UWarBody& Target, float Within)
{
	if (ComesDown())
	{
		return EWarWalk::Walking;
	}
	if (Target.DistanceTo(Place()) - Radius() <= Within)
	{
		if (bWalking)
		{
			Halt();
		}
		return EWarWalk::Arrived;
	}
	// To the near side: the middle of a building is no place to stand.
	const FVector Away = (Place() - Target.Place()).GetSafeNormal2D();
	const FVector Near = Target.EdgeFrom(Place()) + Away * Radius();
	const EWarWalk Result = Walk(Near, FMath::Max(Within * 0.5f, 10.f));
	return Result == EWarWalk::Arrived ? EWarWalk::Blocked : Result;
}

void UWarUnit::Enter(UWarBody& Building)
{
	Halt();
	In = &Building;
	On = nullptr;
	GetOwner()->SetActorHiddenInGame(true);
	GetOwner()->SetActorEnableCollision(false);
	if (ACharacter* Body = Character())
	{
		Body->GetCharacterMovement()->DisableMovement(); // or it would fall through the ground
	}
}

void UWarUnit::Climb(UWarBody& Wall, const FVector& At, TFunction<void()> ComeDown)
{
	Leave(At);
	On = &Wall;
	Descend = MoveTemp(ComeDown);
	if (ACharacter* Body = Character())
	{
		Body->GetCharacterMovement()->DisableMovement(); // no nav mesh up there, and nobody pushes it
	}
}

void UWarUnit::Leave(const FVector& At)
{
	In = On = nullptr;
	GetOwner()->SetActorHiddenInGame(false);
	GetOwner()->SetActorEnableCollision(true); // first: without it an actor has no height
	GetOwner()->SetActorLocation(At + FVector(0.f, 0.f, GetOwner()->GetSimpleCollisionHalfHeight()), false, nullptr, ETeleportType::TeleportPhysics);
	if (ACharacter* Body = Character())
	{
		Body->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	}
}

void UWarUnit::Face(const FVector& At)
{
	const FVector Way = (At - Place()).GetSafeNormal2D();
	if (!Way.IsNearlyZero())
	{
		GetOwner()->SetActorRotation(Way.Rotation());
	}
}

void UWarUnit::SetPace(FName Reason, float Factor)
{
	if (Factor == 1.f)
	{
		Paces.Remove(Reason);
	}
	else
	{
		Paces.Add(Reason, Factor);
	}
	if (ACharacter* Body = Character())
	{
		Body->GetCharacterMovement()->MaxWalkSpeed = Speed();
	}
}

void UWarUnit::AddSpeed(FName Reason, float More)
{
	Points.Add(Reason, More);
	SetPace(NAME_None, 1.f);
}

float UWarUnit::SpeedPoints() const
{
	float Result = UnitType().Speed;
	const int32 Worn = Hero.Items.Bonus(EWarSkill::Speed);
	if (Result <= 0.f)
	{
		return 0.f; // it does not walk
	}
	for (const TPair<FName, float>& Each : Points)
	{
		Result += Each.Value;
	}
	return FMath::Clamp(Result + Worn, 0.f, 30.f);
}

float UWarUnit::Speed() const
{
	float Result = UnitType().Speed > 0 ? WarPace(SpeedPoints()) : 0.f;
	for (const TPair<FName, float>& Pace : Paces)
	{
		Result *= Pace.Value;
	}
	return Result;
}

void UWarUnit::Act(UAnimSequence* Clip, bool bLoop, float Rate)
{
	if (URTSUnitClips* Mine = Clips())
	{
		Mine->Action = Clip;
		Mine->bActionLoops = bLoop;
		Mine->ActionRate = Rate;
		++Mine->ActionTimes;
	}
}

void UWarUnit::Die(UWarBody* By)
{
	Stop();
	if (URTSUnitClips* Mine = Clips())
	{
		Act(Mine->Death);
	}
	if (ACharacter* Body = Character())
	{
		Body->GetCharacterMovement()->DisableMovement();
		Body->SetActorEnableCollision(false);
	}
	GetOwner()->SetLifeSpan(LieSeconds);
	FTimerHandle Leaves;
	GetWorld()->GetTimerManager().SetTimer(Leaves, FTimerDelegate::CreateWeakLambda(this, [this]
	{
		if (UWarMatch* Now = Match())
		{
			Now->Remove(*this);
		}
	}), LieSeconds, false);
}
