#include "RTSUnitMovement.h"

#include "AIController.h"
#include "Game/WarTiming.h"
#include "Navigation/PathFollowingComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "NavigationSystem.h"

static TAutoConsoleVariable<bool> CVarLightMovement(TEXT("warlords.LightMovement"), true,
	TEXT("Units follow the nav mesh and keep apart by a light push; 0 uses the engine's character movement."));

static TAutoConsoleVariable<bool> CVarSleepingUnits(TEXT("warlords.SleepingUnits"), true,
	TEXT("The engine does not tick a unit that stands still; 0 ticks all of them in every frame."));

static TAutoConsoleVariable<float> CVarActorEvery(TEXT("warlords.ActorEvery"), 0.25f,
	TEXT("Seconds between two moves of the actor of a unit that walks in URTSUnitMovement; 0 moves it in every frame."));

static TAutoConsoleVariable<bool> CVarOwnWalking(TEXT("warlords.OwnWalking"), true,
	TEXT("A unit sent somewhere takes its steps in URTSUnitMovement while the engine sleeps for it; 0 walks it with the engine's controller and character movement."));

CSV_DEFINE_CATEGORY_MODULE(WARLORDSSPIKE_API, WarUnits, true);

namespace
{
	constexpr float SleepAfter = 0.5f;   // seconds at rest
	constexpr float PartRate = 8.f;      // of the overlap, per second
	constexpr float MostStep = 150.f;    // cm/s, so nobody is thrown
	constexpr float LookAhead = 200.f;   // cm between two bodies about to meet
	constexpr float SideShare = 0.6f;    // of the speed at which they close in

	// Walking here
	constexpr float Speeding = 2048.f;   // cm/s2, as the engine's character
	constexpr float GotOn = 10.f;        // cm that count as getting on
	constexpr float GiveUp = 5.f;        // seconds without getting on
	constexpr float PointNear = 10.f;    // cm from a point of the way that is passed
	constexpr float GroundEvery = 0.15f; // seconds between two looks at the ground
	constexpr float GroundRate = 12.f;   // how fast its height follows the ground
	const FVector GroundReach(60.f, 60.f, 250.f); // around its feet, where the nav mesh is looked for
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

static UPathFollowingComponent* FollowerOf(AController* Mind)
{
	const AAIController* Own = Cast<AAIController>(Mind);
	return Own ? Own->GetPathFollowingComponent() : nullptr;
}

URTSUnitMovement::FUnit* URTSUnitMovement::Find(const ACharacter& Character)
{
	const int32* Slot = Slots.Find(&Character);
	return Slot ? &Units[*Slot] : nullptr;
}

const URTSUnitMovement::FUnit* URTSUnitMovement::Find(const ACharacter& Character) const
{
	const int32* Slot = Slots.Find(&Character);
	return Slot ? &Units[*Slot] : nullptr;
}

void URTSUnitMovement::Add(ACharacter& Character)
{
	Slots.Add(&Character, Units.Num());
	FUnit& Unit = Units.AddDefaulted_GetRef();
	Unit.Character = &Character;
	if (bLight)
	{
		SetLight(Unit, true);
	}
}

void URTSUnitMovement::Remove(ACharacter& Character)
{
	int32 Index = INDEX_NONE;
	Themselves.Remove(&Character);
	if (Slots.RemoveAndCopyValue(&Character, Index))
	{
		EndWalk(Units[Index]);
		SetAsleep(Units[Index], false);
		Units.RemoveAtSwap(Index);
		if (Units.IsValidIndex(Index))
		{
			Slots.Add(Units[Index].Character.Get(), Index);
		}
	}
}

bool URTSUnitMovement::IsAsleep(const ACharacter& Character) const
{
	const FUnit* Unit = Find(Character);
	return Unit && Unit->bAsleep;
}

bool URTSUnitMovement::IsWalking(const ACharacter& Character) const
{
	const FUnit* Unit = Find(Character);
	return Unit && Unit->bWalks;
}

bool URTSUnitMovement::Way(const ACharacter& Character, TArray<FVector>& Points) const
{
	Points.Reset();
	const FUnit* Unit = Find(Character);
	if (!Unit || !Unit->bWalks)
	{
		return false;
	}
	for (int32 Index = Unit->Next; Index < Unit->Path.Num(); ++Index)
	{
		Points.Add(Unit->Path[Index]);
	}
	return true;
}

static const URTSUnitMovement* ArmyOf(const AActor& Actor)
{
	const UWorld* World = Actor.GetWorld();
	return World ? World->GetSubsystem<URTSUnitMovement>() : nullptr;
}

FVector URTSUnitMovement::Where(const AActor& Actor)
{
	const URTSUnitMovement* Army = ArmyOf(Actor);
	// Only looked up, never read as a character.
	const FUnit* Unit = Army ? Army->Find(static_cast<const ACharacter&>(Actor)) : nullptr;
	return Unit ? Unit->Place->Of(Actor) : Actor.GetActorLocation();
}

FRotator URTSUnitMovement::Facing(const AActor& Actor)
{
	const URTSUnitMovement* Army = ArmyOf(Actor);
	const FUnit* Unit = Army ? Army->Find(static_cast<const ACharacter&>(Actor)) : nullptr;
	return Unit ? Unit->Place->FacingOf(Actor) : Actor.GetActorRotation();
}

TSharedPtr<const FRTSUnitPlace> URTSUnitMovement::PlaceOf(const ACharacter& Character) const
{
	const FUnit* Unit = Find(Character);
	return Unit ? Unit->Place.ToSharedPtr() : nullptr;
}

bool URTSUnitMovement::Ahead(const AActor& Actor, FTransform& Truly) const
{
	const FUnit* Unit = Find(static_cast<const ACharacter&>(Actor));
	if (!Unit || !Unit->Place->bOurs)
	{
		return false;
	}
	const FRTSUnitPlace& Place = *Unit->Place;
	const FVector At = Place.Of(Actor);
	const FQuat Turn = Place.FacingOf(Actor).Quaternion();
	if (At == Actor.GetActorLocation() && Turn.Equals(Actor.GetActorQuat(), 1.e-6f))
	{
		return false;
	}
	Truly = Actor.GetActorTransform();
	Truly.SetLocation(At);
	Truly.SetRotation(Turn);
	return true;
}

void URTSUnitMovement::ShowsItself(const ACharacter& Character, bool bOn)
{
	if (bOn)
	{
		Themselves.Add(&Character);
	}
	else
	{
		Themselves.Remove(&Character);
	}
}

void URTSUnitMovement::Adopt(FUnit& Unit)
{
	FRTSUnitPlace& Place = *Unit.Place;
	const ACharacter& Character = *Unit.Character;
	if (const FVector Seen = Character.GetActorLocation(); Seen != Place.Put)
	{
		Place.At = Place.Put = Seen;
	}
	if (const FQuat Seen = Character.GetActorQuat(); Seen != Place.PutTurn)
	{
		Place.PutTurn = Seen;
		Place.Yaw = Seen.Rotator().Yaw;
	}
}

void URTSUnitMovement::Settle(FUnit& Unit)
{
	FRTSUnitPlace& Place = *Unit.Place;
	ACharacter& Character = *Unit.Character;
	Adopt(Unit);
	const FQuat Turn = FRotator(0.f, Place.Yaw, 0.f).Quaternion();
	if (Place.At != Place.Put || !Turn.Equals(Place.PutTurn, 1.e-6f))
	{
		Character.SetActorLocationAndRotation(Place.At, Turn, false, nullptr, ETeleportType::None);
		// As the actor keeps them, to tell a move from outside by.
		Place.Put = Character.GetActorLocation();
		Place.PutTurn = Character.GetActorQuat();
	}
}

ERTSWalk URTSUnitMovement::Walk(ACharacter& Character, const FVector& To, float Within, bool bPaths)
{
	FUnit* Unit = Find(Character);
	UCharacterMovementComponent* Movement = Character.GetCharacterMovement();
	AController* Mind = Character.GetController();
	// One in the air has to land first, and a player's own pawn listens to the keys.
	if (!Unit || !bOwnWalking || !Movement->IsMovingOnGround() || (Mind && !Mind->IsA<AAIController>()))
	{
		return ERTSWalk::NotOurs;
	}
	const float HalfHeight = Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	const FVector From = Unit->Place->Of(Character) - FVector(0.f, 0.f, HalfHeight);
	TArray<FVector> Path;
	if (bPaths)
	{
		WAR_TIME(PathFind);
		UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
		const ANavigationData* Data = Nav ? Nav->GetNavDataForProps(Character.GetNavAgentPropertiesRef(), From) : nullptr;
		FNavLocation End;
		if (!Data || !Nav->ProjectPointToNavigation(To, End, INVALID_NAVEXTENT, Data))
		{
			return ERTSWalk::NoWay;
		}
		FPathFindingQuery Query(&Character, *Data, From, End.Location);
		Query.SetAllowPartialPaths(true);
		const FPathFindingResult Found = Nav->FindPathSync(Query);
		if (!Found.IsSuccessful() || !Found.Path.IsValid())
		{
			return ERTSWalk::NoWay;
		}
		for (const FNavPathPoint& Point : Found.Path->GetPathPoints())
		{
			Path.Add(Point.Location);
		}
	}
	else
	{
		Path = {From, FVector(To.X, To.Y, From.Z)};
	}
	if (Path.Num() < 2)
	{
		Path.Insert(From, 0);
	}
	// The engine's own way ends here, and it sleeps from now on.
	if (UPathFollowingComponent* Follower = FollowerOf(Mind); Follower && Follower->GetStatus() != EPathFollowingStatus::Idle)
	{
		Mind->StopMovement();
	}
	const FVector Speed = Movement->Velocity;
	SetAsleep(*Unit, true);
	Movement->Velocity = FVector(Speed.X, Speed.Y, 0.0); // it does not stop to turn
	if (FRTSUnitPlace& Place = *Unit->Place; !Place.bOurs)
	{
		Place.At = Place.Put = Character.GetActorLocation();
		Place.PutTurn = Character.GetActorQuat();
		Place.Yaw = Character.GetActorRotation().Yaw;
		Place.bOurs = true;
		Unit->Follow = FMath::FRand() * CVarActorEvery.GetValueOnGameThread(); // not all in one frame
	}
	Unit->bWalks = true;
	Unit->Path = MoveTemp(Path);
	Unit->Next = 1;
	Unit->Within = Within;
	Unit->Mark = From;
	Unit->Held = 0.f;
	Unit->bNavMesh = bPaths;
	Unit->Feet = From.Z;
	Unit->Ground = FMath::FRand() * GroundEvery; // not all in one frame
	return ERTSWalk::Walking;
}

void URTSUnitMovement::Stop(ACharacter& Character)
{
	if (FUnit* Unit = Find(Character))
	{
		EndWalk(*Unit);
	}
}

void URTSUnitMovement::EndWalk(FUnit& Unit)
{
	if (!Unit.bWalks)
	{
		return;
	}
	Unit.bWalks = false;
	Unit.Path.Reset();
	if (ACharacter* Character = Unit.Character.Get())
	{
		Settle(Unit);
		Unit.Place->bOurs = false;
		Character->GetCharacterMovement()->Velocity = FVector::ZeroVector;
		Unit.Lay = Character->GetActorLocation(); // it sleeps on from here
	}
}

bool URTSUnitMovement::StepAside(FUnit& Unit, const FVector2D& Step)
{
	ACharacter& Character = *Unit.Character;
	const float HalfHeight = Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	FVector At = Character.GetActorLocation() + FVector(Step, 0.0);
	Unit.bNavMesh = true;
	Unit.Feet = At.Z - HalfHeight;
	if (!LookAtGround(Unit, At))
	{
		return false;
	}
	SetAsleep(Unit, true);
	At.Z = Unit.Feet + HalfHeight;
	Character.SetActorLocation(At, false, nullptr, ETeleportType::None);
	Unit.Lay = At;
	return true;
}

bool URTSUnitMovement::LookAtGround(FUnit& Unit, FVector& At)
{
	ACharacter& Character = *Unit.Character;
	const float HalfHeight = Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	FVector Floor(At.X, At.Y, Unit.Feet);
	if (Unit.bNavMesh)
	{
		const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
		FNavLocation On;
		if (!Nav || !Nav->ProjectPointToNavigation(Floor, On, GroundReach))
		{
			return false; // pushed off it: the next point of its way brings it back
		}
		Floor = On.Location;
		Unit.Feet = Floor.Z;
		if (FVector::DistSquared2D(Floor, At) > 1.0)
		{
			// At the edge of what can be walked on: no further out.
			At = FVector(Floor.X, Floor.Y, At.Z);
		}
	}
	// The nav mesh is coarser than the ground it lies on; without one only the ground says how high it is.
	// Solid things only: the others of the army are no ground.
	FHitResult Hit;
	const FCollisionQueryParams Query(SCENE_QUERY_STAT(RTSUnitGround), false, &Character);
	FCollisionObjectQueryParams Solid(ECC_WorldStatic);
	Solid.AddObjectTypesToQuery(ECC_WorldDynamic);
	if (GetWorld()->LineTraceSingleByObjectType(Hit, Floor + FVector(0.f, 0.f, HalfHeight), Floor - FVector(0.f, 0.f, HalfHeight), Solid, Query) && !Hit.bStartPenetrating)
	{
		Unit.Feet = Hit.ImpactPoint.Z;
	}
	return true;
}

void URTSUnitMovement::Step(FUnit& Unit, float DeltaTime)
{
	ACharacter& Character = *Unit.Character;
	UCharacterMovementComponent& Movement = *Character.GetCharacterMovement();
	const float HalfHeight = Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	FVector At = Unit.Place->At;
	const FVector Last = Unit.Path.Last();
	if (FVector::Dist2D(At, Last) <= Unit.Within)
	{
		EndWalk(Unit);
		return;
	}
	// Getting on, or held by a crowd or a wall.
	if (FVector::DistSquared2D(At, Unit.Mark) > FMath::Square(GotOn))
	{
		Unit.Mark = At;
		Unit.Held = 0.f;
	}
	else if ((Unit.Held += DeltaTime) > GiveUp)
	{
		EndWalk(Unit);
		return;
	}
	// Points it has reached, or was pushed past, are done with.
	while (Unit.Next < Unit.Path.Num() - 1)
	{
		const FVector Point = Unit.Path[Unit.Next];
		const FVector Onward = Unit.Path[Unit.Next + 1] - Point;
		if (FVector::DistSquared2D(At, Point) > FMath::Square(PointNear) && ((At - Point) | FVector(Onward.X, Onward.Y, 0.0)) <= 0.0)
		{
			break;
		}
		++Unit.Next;
	}
	const FVector To = Unit.Path[Unit.Next];
	const double Left = FVector::Dist2D(At, To);
	const FVector Way = Left > UE_KINDA_SMALL_NUMBER ? FVector(To.X - At.X, To.Y - At.Y, 0.0) / Left : FVector::ZeroVector;
	const float Most = Movement.GetMaxSpeed();
	FVector Speed = FMath::VInterpConstantTo(FVector(Movement.Velocity.X, Movement.Velocity.Y, 0.0), Way * Most, DeltaTime, Speeding);
	// Not past the end of its way; past a corner it turns in the next frame.
	const bool bEnd = Unit.Next == Unit.Path.Num() - 1;
	FVector Move = Speed * DeltaTime;
	if (bEnd && Move.SizeSquared2D() > FMath::Square(Left))
	{
		Move = Way * Left;
	}
	At += Move;
	if ((Unit.Ground -= DeltaTime) <= 0.f)
	{
		Unit.Ground = GroundEvery;
		LookAtGround(Unit, At);
	}
	At.Z = FMath::FInterpTo(At.Z, Unit.Feet + HalfHeight, DeltaTime, GroundRate);
	Movement.Velocity = Speed;
	// Kept after the push of the others; its actor follows when it is due.
	Unit.bStepped = true;
	Unit.To = At;
	Unit.Yaw = Unit.Place->Yaw;
	if (!Way.IsNearlyZero())
	{
		// Without a rate of its own it faces its way at once, as with the engine's controller.
		const float Rate = Movement.bOrientRotationToMovement ? Movement.RotationRate.Yaw : 0.f;
		const float Wanted = Way.Rotation().Yaw;
		Unit.Yaw = Rate > 0.f ? FMath::FixedTurn(Unit.Yaw, Wanted, Rate * DeltaTime) : Wanted;
	}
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
	const bool bTaken = (Own && Own->GetMoveStatus() != EPathFollowingStatus::Idle) // asked to walk
		|| Character.GetController() != Unit.Mind.Get()                       // another mind
		|| Movement.MovementMode != Unit.Mode;                                // dead, into a building, thrown
	// One that walks here has a speed and changes place by our own steps.
	return bTaken || Unit.bWalks ? bTaken : !Movement.Velocity.IsNearlyZero() || !Movement.GetCurrentAcceleration().IsNearlyZero()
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
	const int32 Had = Units.Num();
	Units.RemoveAll([&](const FUnit& Unit)
	{
		Sleeping -= !Unit.Character.IsValid() && Unit.bAsleep;
		return !Unit.Character.IsValid();
	});
	if (Units.Num() != Had)
	{
		Slots.Reset();
		for (int32 Index = 0; Index < Units.Num(); ++Index)
		{
			Slots.Add(Units[Index].Character.Get(), Index);
		}
		for (auto It = Themselves.CreateIterator(); It; ++It)
		{
			if (!Slots.Contains(*It))
			{
				It.RemoveCurrent();
			}
		}
	}
	bOwnWalking = CVarOwnWalking.GetValueOnGameThread();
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
	const float Every = CVarActorEvery.GetValueOnGameThread();
	for (FUnit& Unit : Units)
	{
		if (Unit.Place->bOurs)
		{
			Adopt(Unit);
		}
		if (Unit.bAsleep && (IsCalled(Unit) || !(bSleep || Unit.bWalks)))
		{
			EndWalk(Unit);
			SetAsleep(Unit, false);
		}
		if (Unit.bWalks && !bOwnWalking)
		{
			EndWalk(Unit);
		}
	}
	{
		WAR_TIME(Walking);
		for (FUnit& Unit : Units)
		{
			Unit.bStepped = false;
			if (Unit.bWalks)
			{
				Step(Unit, DeltaTime);
			}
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
		Bodies.Add({FVector2D(Unit.bStepped ? Unit.To : Unit.Place->Of(Character)), FVector2D(Character.GetVelocity()), Character.GetCapsuleComponent()->GetScaledCapsuleRadius()});
	}
	TArray<FVector2D> Steps;
	if (bLight)
	{
		WAR_TIME(Apart);
		Steps = RTSUnitSpacing::Steps(Bodies, DeltaTime);
	}
	WAR_TIME(Moves); // writing the new places to the actors, to the end of the frame's work here
	for (int32 Index = 0; Index < Moving.Num(); ++Index)
	{
		FUnit& Unit = *Moving[Index];
		ACharacter& Character = *Unit.Character;
		if (Unit.bStepped)
		{
			// Aside, and on from there: its way goes to a point, not along a line.
			Unit.bStepped = false;
			const FVector Aside = bLight ? FVector(Steps[Index], 0.0) : FVector::ZeroVector;
			Unit.Place->At = Unit.To + Aside;
			Unit.Place->Yaw = Unit.Yaw;
			// Moving an actor is the costly part: a few times a second, unless it is what the eye sees.
			if ((Unit.Follow -= DeltaTime) <= 0.f || (!Themselves.IsEmpty() && Themselves.Contains(&Character)))
			{
				Unit.Follow = Every;
				Settle(Unit);
			}
			continue;
		}
		if (bLight && Steps[Index].SizeSquared() > FMath::Square(0.05))
		{
			if (bSleep && bOwnWalking && (Unit.bAsleep || IsAtRest(Character)) && StepAside(Unit, Steps[Index]))
			{
				continue;
			}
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
