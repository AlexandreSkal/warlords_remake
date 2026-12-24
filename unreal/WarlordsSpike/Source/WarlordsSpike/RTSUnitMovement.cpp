#include "RTSUnitMovement.h"

#include "AIController.h"
#include "Game/WarTiming.h"
#include "Navigation/PathFollowingComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

static TAutoConsoleVariable<bool> CVarLightMovement(TEXT("warlords.LightMovement"), true,
	TEXT("Units follow the nav mesh and keep apart by a light push; 0 uses the engine's character movement."));

static TAutoConsoleVariable<bool> CVarSleepingUnits(TEXT("warlords.SleepingUnits"), true,
	TEXT("The engine does not tick a unit that stands still; 0 ticks all of them in every frame."));

CSV_DEFINE_CATEGORY_MODULE(WARLORDSSPIKE_API, WarUnits, true);

namespace
{
	constexpr float SleepAfter = 0.5f;   // seconds at rest
	constexpr float PartRate = 8.f;      // of the overlap, per second
	constexpr float MostStep = 150.f;    // cm/s, so nobody is thrown
	constexpr float LookAhead = 200.f;   // cm between two bodies about to meet
	constexpr float SideShare = 0.6f;    // of the speed at which they close in
}

TArray<FVector2D> RTSUnitSpacing::Steps(TConstArrayView<FBody> Bodies, float DeltaTime)
{
	TArray<FVector2D> Push; // cm/s
	Push.SetNumZeroed(Bodies.Num());

	// In order of X, a body only meets the few that follow it closely.
	TArray<int32> Order;
	float Widest = 0.f;
	for (int32 Index = 0; Index < Bodies.Num(); ++Index)
	{
		Order.Add(Index);
		Widest = FMath::Max(Widest, Bodies[Index].Radius);
	}
	Order.Sort([&](int32 A, int32 B) { return Bodies[A].At.X < Bodies[B].At.X; });

	for (int32 First = 0; First < Order.Num(); ++First)
	{
		const FBody& A = Bodies[Order[First]];
		for (int32 Second = First + 1; Second < Order.Num(); ++Second)
		{
			const FBody& B = Bodies[Order[Second]];
			const FVector2D Between = B.At - A.At;
			if (Between.X > A.Radius + Widest + LookAhead)
			{
				break;
			}
			const double Touch = A.Radius + B.Radius;
			const double Distance = Between.Size();
			if (Distance >= Touch + LookAhead)
			{
				continue;
			}
			// Two on the same spot part along X.
			const FVector2D Toward = Distance > UE_KINDA_SMALL_NUMBER ? Between / Distance : FVector2D(1, 0);
			FVector2D Step = FVector2D::ZeroVector; // of B; A takes the opposite one
			if (Distance < Touch)
			{
				Step += Toward * ((Touch - Distance) * PartRate / 2);
			}
			const FVector2D Closing = A.Velocity - B.Velocity;
			const double Speed = Closing.Size();
			if (Speed > 1.0 && (Closing | Toward) > 0.0)
			{
				// How far to the side of A's way B will be when they meet.
				const FVector2D Way = Closing / Speed;
				const FVector2D Side(-Way.Y, Way.X);
				const double Miss = Between | Side;
				if (FMath::Abs(Miss) < Touch)
				{
					const double Near = 1.0 - FMath::Max(Distance - Touch, 0.0) / LookAhead;
					const double Need = 1.0 - FMath::Abs(Miss) / Touch;
					Step += Side * ((Miss < 0.0 ? -1.0 : 1.0) * Speed * SideShare * Near * Need / 2);
				}
			}
			Push[Order[Second]] += Step;
			Push[Order[First]] -= Step;
		}
	}
	for (FVector2D& Step : Push)
	{
		Step = Step.GetClampedToMaxSize(MostStep) * DeltaTime;
	}
	return Push;
}

/** The engine sets this one only from Blueprint defaults. */
static void FollowGround(UCharacterMovementComponent& Movement, bool bOn)
{
	static const FBoolProperty* Property = FindFProperty<FBoolProperty>(UCharacterMovementComponent::StaticClass(), TEXT("bProjectNavMeshWalking"));
	if (ensure(Property))
	{
		Property->SetPropertyValue_InContainer(&Movement, bOn);
	}
}

void URTSUnitMovement::Add(ACharacter& Character)
{
	FUnit& Unit = Units.AddDefaulted_GetRef();
	Unit.Character = &Character;
	if (bLight)
	{
		SetLight(Unit, true);
	}
}

void URTSUnitMovement::Remove(ACharacter& Character)
{
	const int32 Index = Units.IndexOfByPredicate([&](const FUnit& Unit) { return Unit.Character == &Character; });
	if (Index != INDEX_NONE)
	{
		SetAsleep(Units[Index], false);
		Units.RemoveAtSwap(Index);
	}
}

bool URTSUnitMovement::IsAsleep(const ACharacter& Character) const
{
	const FUnit* Unit = Units.FindByPredicate([&](const FUnit& Each) { return Each.Character == &Character; });
	return Unit && Unit->bAsleep;
}

static UPathFollowingComponent* FollowerOf(AController* Mind)
{
	const AAIController* Own = Cast<AAIController>(Mind);
	return Own ? Own->GetPathFollowingComponent() : nullptr;
}

void URTSUnitMovement::SetAsleep(FUnit& Unit, bool bOn)
{
	if (Unit.bAsleep == bOn)
	{
		return;
	}
	Unit.bAsleep = bOn;
	Unit.Stood = 0.f;
	Sleeping += bOn ? 1 : -1;
	ACharacter* Character = Unit.Character.Get();
	if (!Character)
	{
		return;
	}
	UCharacterMovementComponent* Movement = Character->GetCharacterMovement();
	if (bOn)
	{
		Unit.Lay = Character->GetActorLocation();
		Unit.Mode = Movement->MovementMode;
		Unit.Mind = Character->GetController();
	}
	AController* Mind = Unit.Mind.Get();
	UPathFollowingComponent* Follower = FollowerOf(Mind);
	if (bOn)
	{
		// As each was, so that waking gives back no tick it did not have.
		Unit.bTicked[0] = Character->IsActorTickEnabled();
		Unit.bTicked[1] = Movement->IsComponentTickEnabled();
		Unit.bTicked[2] = Mind && Mind->IsActorTickEnabled();
		Unit.bTicked[3] = Follower && Follower->IsComponentTickEnabled();
		Movement->StopMovementImmediately();
	}
	const auto Ticks = [&](int32 Part) { return !bOn && Unit.bTicked[Part]; };
	if (Unit.bTicked[0]) { Character->SetActorTickEnabled(Ticks(0)); }
	if (Unit.bTicked[1]) { Movement->SetComponentTickEnabled(Ticks(1)); }
	if (Mind && Unit.bTicked[2]) { Mind->SetActorTickEnabled(Ticks(2)); }
	if (Follower && Unit.bTicked[3]) { Follower->SetComponentTickEnabled(Ticks(3)); }
}

bool URTSUnitMovement::IsAtRest(const ACharacter& Character)
{
	const UCharacterMovementComponent& Movement = *Character.GetCharacterMovement();
	const AController* Mind = Character.GetController();
	const AAIController* Own = Cast<AAIController>(Mind);
	// A player's own pawn listens to the keys in every frame; one in the air has to land.
	return (!Mind || Own) && Movement.IsMovingOnGround() && Movement.Velocity.SizeSquared() < 1.0 && Movement.GetCurrentAcceleration().IsNearlyZero()
		&& (!Own || Own->GetMoveStatus() == EPathFollowingStatus::Idle);
}

bool URTSUnitMovement::IsCalled(const FUnit& Unit)
{
	const ACharacter& Character = *Unit.Character;
	const UCharacterMovementComponent& Movement = *Character.GetCharacterMovement();
	const AAIController* Own = Cast<AAIController>(Unit.Mind.Get());
	return (Own && Own->GetMoveStatus() != EPathFollowingStatus::Idle)       // asked to walk
		|| Character.GetController() != Unit.Mind.Get()                       // another mind
		|| Movement.MovementMode != Unit.Mode                                 // dead, into a building, thrown
		|| !Movement.Velocity.IsNearlyZero() || !Movement.GetCurrentAcceleration().IsNearlyZero()
		|| !Character.GetActorLocation().Equals(Unit.Lay, 0.01);              // moved from outside
}

void URTSUnitMovement::SetLight(FUnit& Unit, bool bOn)
{
	UCharacterMovementComponent& Movement = *Unit.Character->GetCharacterMovement();
	const EMovementMode Mode = bOn ? MOVE_NavWalking : MOVE_Walking;
	Movement.bSweepWhileNavWalking = !bOn;
	FollowGround(Movement, bOn);
	Movement.DefaultLandMovementMode = Mode;
	Movement.SetGroundMovementMode(Mode); // now, or on landing
	if (bOn)
	{
		// Nothing listens to them, and each costs a query at every step.
		Unit.Character->ForEachComponent<UPrimitiveComponent>(false, [&](UPrimitiveComponent* Part)
		{
			if (Part->GetGenerateOverlapEvents())
			{
				Part->SetGenerateOverlapEvents(false);
				Unit.Overlapping.Add(Part);
			}
		});
		return;
	}
	for (const TWeakObjectPtr<UPrimitiveComponent>& Part : Unit.Overlapping)
	{
		if (Part.IsValid())
		{
			Part->SetGenerateOverlapEvents(true);
		}
	}
	Unit.Overlapping.Reset();
}

void URTSUnitMovement::Tick(float DeltaTime)
{
	WAR_TIME(Spacing);
	Super::Tick(DeltaTime);
	Units.RemoveAll([&](const FUnit& Unit)
	{
		Sleeping -= !Unit.Character.IsValid() && Unit.bAsleep;
		return !Unit.Character.IsValid();
	});
	const bool bWanted = CVarLightMovement.GetValueOnGameThread();
	if (bWanted != bLight)
	{
		bLight = bWanted;
		for (FUnit& Unit : Units)
		{
			SetLight(Unit, bLight);
		}
	}
	const bool bSleep = CVarSleepingUnits.GetValueOnGameThread();
	for (FUnit& Unit : Units)
	{
		if (Unit.bAsleep && (!bSleep || IsCalled(Unit)))
		{
			SetAsleep(Unit, false);
		}
	}
	TArray<FUnit*> Moving;
	TArray<RTSUnitSpacing::FBody> Bodies;
	Moving.Reserve(Units.Num());
	Bodies.Reserve(Units.Num());
	for (FUnit& Unit : Units)
	{
		ACharacter& Character = *Unit.Character;
		if (Character.GetCharacterMovement()->MovementMode == MOVE_None)
		{
			// Dead, or inside a building: the others step over it, and the engine need not visit it.
			Unit.Stood += Unit.bAsleep ? 0.f : DeltaTime;
			if (bSleep && Unit.Stood >= SleepAfter)
			{
				SetAsleep(Unit, true);
			}
			continue;
		}
		Moving.Add(&Unit);
		Bodies.Add({FVector2D(Character.GetActorLocation()), FVector2D(Character.GetVelocity()), Character.GetCapsuleComponent()->GetScaledCapsuleRadius()});
	}
	const TArray<FVector2D> Steps = bLight ? RTSUnitSpacing::Steps(Bodies, DeltaTime) : TArray<FVector2D>();
	for (int32 Index = 0; Index < Moving.Num(); ++Index)
	{
		FUnit& Unit = *Moving[Index];
		ACharacter& Character = *Unit.Character;
		if (bLight && Steps[Index].SizeSquared() > FMath::Square(0.05))
		{
			// Awake, so that the next movement puts it back on the nav mesh if this left it.
			SetAsleep(Unit, false);
			Character.AddActorWorldOffset(FVector(Steps[Index], 0.0));
			continue;
		}
		if (Unit.bAsleep)
		{
			continue;
		}
		Unit.Stood = IsAtRest(Character) ? Unit.Stood + DeltaTime : 0.f;
		if (bSleep && Unit.Stood >= SleepAfter)
		{
			SetAsleep(Unit, true);
		}
	}
	CSV_CUSTOM_STAT(WarUnits, Asleep, Sleeping, ECsvCustomStatOp::Set);
	CSV_CUSTOM_STAT(WarUnits, All, Units.Num(), ECsvCustomStatOp::Set);
}

TStatId URTSUnitMovement::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(URTSUnitMovement, STATGROUP_Tickables);
}
