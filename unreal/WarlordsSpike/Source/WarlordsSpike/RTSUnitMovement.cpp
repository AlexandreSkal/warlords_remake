#include "RTSUnitMovement.h"

#include "Game/WarTiming.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

static TAutoConsoleVariable<bool> CVarLightMovement(TEXT("warlords.LightMovement"), true,
	TEXT("Units follow the nav mesh and keep apart by a light push; 0 uses the engine's character movement."));

namespace
{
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
		Units.RemoveAtSwap(Index);
	}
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
	Units.RemoveAll([](const FUnit& Unit) { return !Unit.Character.IsValid(); });
	const bool bWanted = CVarLightMovement.GetValueOnGameThread();
	if (bWanted != bLight)
	{
		bLight = bWanted;
		for (FUnit& Unit : Units)
		{
			SetLight(Unit, bLight);
		}
	}
	if (!bLight)
	{
		return;
	}
	TArray<ACharacter*> Moving;
	TArray<RTSUnitSpacing::FBody> Bodies;
	Moving.Reserve(Units.Num());
	Bodies.Reserve(Units.Num());
	for (const FUnit& Unit : Units)
	{
		ACharacter& Character = *Unit.Character;
		if (Character.GetCharacterMovement()->MovementMode == MOVE_None)
		{
			continue; // dead: the others step over it
		}
		Moving.Add(&Character);
		Bodies.Add({FVector2D(Character.GetActorLocation()), FVector2D(Character.GetVelocity()), Character.GetCapsuleComponent()->GetScaledCapsuleRadius()});
	}
	const TArray<FVector2D> Steps = RTSUnitSpacing::Steps(Bodies, DeltaTime);
	for (int32 Index = 0; Index < Moving.Num(); ++Index)
	{
		if (Steps[Index].SizeSquared() > FMath::Square(0.05))
		{
			// The next movement puts it back on the nav mesh if this left it.
			Moving[Index]->AddActorWorldOffset(FVector(Steps[Index], 0.0));
		}
	}
}

TStatId URTSUnitMovement::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(URTSUnitMovement, STATGROUP_Tickables);
}
