#include "RTSUnitMovement.h"

#include "AIController.h"
#include "Algo/BinarySearch.h"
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

static TAutoConsoleVariable<bool> CVarStepAside(TEXT("warlords.StepAside"), true,
	TEXT("An idle unit makes way for its own side and goes back; 0: it is only pushed."));

static TAutoConsoleVariable<bool> CVarSolidUnits(TEXT("warlords.SolidUnits"), true,
	TEXT("Nobody walks through or pushes a standing unit that has something to do or is of another side; 0: all squeeze past each other."));

static TAutoConsoleVariable<bool> CVarWayRound(TEXT("warlords.WayRound"), true,
	TEXT("Who walks finds a way round solid units that stand on his; 0: he is only pushed past them."));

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
	constexpr float GroundFrom = 88.f;   // cm over its feet from where the ground is looked for, at most: the middle of a man
	constexpr float GroundRate = 12.f;   // how fast its height follows the ground

	// Making way
	constexpr float SampleEvery = 60.f;  // cm between two places looked at along a way
	constexpr float OnMesh = 10.f;       // cm from the nav mesh that still count as on it
	constexpr float HomeNear = 10.f;     // cm from its place at which a unit is back
	constexpr int32 MostWays = 4;        // asked for one unit in one look

	// Round others
	constexpr double RoundFar = 1100.0;  // cm around it in which it looks for a way round others
	constexpr double RoundGap = 4.0;     // cm left between it and them
	constexpr double RoundStep = 40.0;   // cm between two places of its way it may come back to
	constexpr int32 RoundsAFrame = 8;    // units that may look for one in a frame; the others in the next
	constexpr float RoundAgain = 0.5f;   // seconds before it looks again when there was none
	const FVector GroundReach(60.f, 60.f, 250.f); // around its feet, where the nav mesh is looked for
}

bool RTSUnitSpacing::IsSolid(const FBody& Stands, const FBody& Walks)
{
	return Stands.bStands && !Walks.bStands && Stands.Side >= 0 && Walks.Side >= 0 && (Stands.Side != Walks.Side || !Stands.bIdle);
}

TArray<FVector2D> RTSUnitSpacing::Steps(TConstArrayView<FBody> Bodies, float DeltaTime, TBitArray<>* Stopped)
{
	TArray<FVector2D> Push; // cm/s
	Push.SetNumZeroed(Bodies.Num());
	TArray<FVector2D> Back; // cm: what a step went into a solid body
	Back.SetNumZeroed(Bodies.Num());
	if (Stopped)
	{
		Stopped->Init(false, Bodies.Num());
	}

	// In order of X, a body only meets the few that follow it closely.
	TArray<int32> Order;
	float Widest = 0.f;
	for (int32 Index = 0; Index < Bodies.Num(); ++Index)
	{
		Order.Add(Index);
		Widest = FMath::Max(Widest, Bodies[Index].Radius + Bodies[Index].Swing);
	}
	Order.Sort([&](int32 A, int32 B) { return Bodies[A].At.X < Bodies[B].At.X; });

	for (int32 First = 0; First < Order.Num(); ++First)
	{
		const FBody& A = Bodies[Order[First]];
		for (int32 Second = First + 1; Second < Order.Num(); ++Second)
		{
			const FBody& B = Bodies[Order[Second]];
			if (A.bAir != B.bAir)
			{
				continue;
			}
			const FVector2D Between = B.At - A.At;
			if (Between.X > A.Radius + A.Swing + Widest + LookAhead)
			{
				break;
			}
			const bool bFirstStays = IsSolid(A, B), bSecondStays = IsSolid(B, A);
			// Two who strike leave each other room for it. Past one of them only his body counts, or no lane would be wide enough.
			const double Touch = A.Radius + B.Radius + (bFirstStays || bSecondStays ? 0.f : 2.f * FMath::Min(A.Swing, B.Swing));
			const double Distance = Between.Size();
			if (Distance >= Touch + LookAhead)
			{
				continue;
			}
			// Two on the same spot part along X.
			const FVector2D Toward = Distance > UE_KINDA_SMALL_NUMBER ? Between / Distance : FVector2D(1, 0);
			FVector2D Step = FVector2D::ZeroVector; // of B; A takes the opposite one
			if (Distance < Touch && !bFirstStays && !bSecondStays)
			{
				Step += Toward * ((Touch - Distance) * PartRate / 2);
			}
			const FVector2D Closing = A.Velocity - B.Velocity;
			const double Speed = Closing.Size();
			if (!A.bAir && Speed > 1.0 && (Closing | Toward) > 0.0) // two in the air pass over and under each other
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
			if (!bFirstStays && !bSecondStays)
			{
				Push[Order[Second]] += Step;
				Push[Order[First]] -= Step;
				continue;
			}
			const int32 Walks = Order[bFirstStays ? Second : First];
			const FVector2D Out = bFirstStays ? Toward : -Toward;
			Push[Walks] += Step * (bFirstStays ? 2.0 : -2.0); // the part of both
			if (Distance < Touch)
			{
				if (Stopped)
				{
					(*Stopped)[Walks] = true;
				}
				// The walker already took its step. Undo penetration once, even if
				// a wall cancels the sideways move. Deep overlaps recover gradually.
				const double Depth = Touch - Distance;
				const double Limit = FMath::Max(double(MostStep), 2.0 * Bodies[Walks].Velocity.Size()) * DeltaTime;
				Back[Walks] += Out * FMath::Min(Depth, Limit);
			}
		}
	}
	for (int32 Index = 0; Index < Push.Num(); ++Index)
	{
		Push[Index] = Push[Index].GetClampedToMaxSize(MostStep) * DeltaTime + Back[Index];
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
	const FVector From = Unit->Place->Of(Character) - FVector(0.f, 0.f, Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
	TArray<FVector> Path;
	if (!bPaths)
	{
		Path = {From, FVector(To.X, To.Y, From.Z)};
	}
	else if (!FindWay(Character, To, Path))
	{
		return ERTSWalk::NoWay;
	}
	if (Who)
	{
		Unit->Is = Who(Character);
	}
	Unit->Aside = EAside::No; // it has somewhere to go: its old place is no longer its own
	SetOut(*Unit, MoveTemp(Path), Within, bPaths);
	return ERTSWalk::Walking;
}

bool URTSUnitMovement::WalkAlong(ACharacter& Character, TConstArrayView<FVector2D> Points, float Within)
{
	FUnit* Unit = Find(Character);
	const AController* Mind = Character.GetController();
	if (!Unit || !bOwnWalking || Points.Num() < 2 || !Character.GetCharacterMovement()->IsMovingOnGround() || (Mind && !Mind->IsA<AAIController>()))
	{
		return false;
	}
	const double Feet = Unit->Place->Of(Character).Z - Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	TArray<FVector> Path;
	for (const FVector2D& Point : Points)
	{
		Path.Add(FVector(Point, Feet));
	}
	if (Who)
	{
		Unit->Is = Who(Character);
	}
	Unit->Aside = EAside::No;
	FVector Floor;
	SetOut(*Unit, MoveTemp(Path), Within, Project(*Unit, FVector(Points[0], Feet), GroundReach, Floor));
	return true;
}

bool URTSUnitMovement::IsOpen(const ACharacter& Character, const FVector& From, const FVector& To) const
{
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	const ANavigationData* Data = Nav ? Nav->GetDefaultNavDataInstance() : nullptr;
	const FSharedConstNavQueryFilter Mine = Data && Open && Who ? Open(*Data, Who(Character).Side) : nullptr;
	FNavLocation Begins;
	FVector Hit;
	return !Data || !Nav->ProjectPointToNavigation(From, Begins, GroundReach, Data, Mine) || !Data->Raycast(Begins.Location, FVector(To.X, To.Y, Begins.Location.Z), Hit, Mine);
}

RTSUnitWay::EFound URTSUnitMovement::FindRound(const ACharacter& Character, RTSUnitWay::FAsk& Ask, TArray<FVector2D>& Points, int32& End)
{
	if (RoundsLeft <= 0)
	{
		return RTSUnitWay::EFound::Later;
	}
	--RoundsLeft;
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	const ANavigationData* Data = Nav ? Nav->GetDefaultNavDataInstance() : nullptr;
	FNavLocation On;
	const FVector At = Where(Character);
	const double Feet = At.Z - Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	const FSharedConstNavQueryFilter Mine = Data && Open && Who ? Open(*Data, Who(Character).Side) : nullptr;
	if (Data && Nav->ProjectPointToNavigation(FVector(Ask.From, Feet), On, GroundReach, Data, Mine))
	{
		// Each from the height of the ground found before it, near enough for the slopes of the maps.
		Ask.Ground = [this, Nav, Data, Mine, Feet](const FVector2D& From, const FVector2D& To)
		{
			FNavLocation Begins;
			FVector Hit;
			return Nav->ProjectPointToNavigation(FVector(From, Feet), Begins, FVector(OnMesh, OnMesh, 400.0), Data, Mine)
				&& !Data->Raycast(Begins.Location, FVector(To, Begins.Location.Z), Hit, Mine);
		};
	}
	return RTSUnitWay::Find(Ask, Points, End);
}

bool URTSUnitMovement::IsShut(const ACharacter& Unit, const FVector& To) const
{
	TArray<FVector> Path;
	bool bWhole = false;
	return FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld()) && FindWay(Unit, To, Path, &bWhole) && !bWhole;
}

bool URTSUnitMovement::FindWay(const ACharacter& Character, const FVector& To, TArray<FVector>& Path, bool* bWhole) const
{
	WAR_TIME(PathFind);
	const FVector From = Where(Character) - FVector(0.f, 0.f, Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
	UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	const ANavigationData* Data = Nav ? Nav->GetNavDataForProps(Character.GetNavAgentPropertiesRef(), From) : nullptr;
	FNavLocation End;
	const FSharedConstNavQueryFilter Mine = Data && Open && Who ? Open(*Data, Who(Character).Side) : nullptr;
	if (!Data || !Nav->ProjectPointToNavigation(To, End, INVALID_NAVEXTENT, Data, Mine))
	{
		return false;
	}
	FPathFindingQuery Query(&Character, *Data, From, End.Location, Mine);
	Query.SetAllowPartialPaths(true);
	const FPathFindingResult Found = Nav->FindPathSync(Query);
	if (!Found.IsSuccessful() || !Found.Path.IsValid())
	{
		return false;
	}
	if (bWhole)
	{
		*bWhole = !Found.IsPartial();
	}
	Path.Reset();
	for (const FNavPathPoint& Point : Found.Path->GetPathPoints())
	{
		Path.Add(Point.Location);
	}
	if (Path.Num() < 2)
	{
		Path.Insert(From, 0);
	}
	return true;
}

bool URTSUnitMovement::Project(const FUnit& Unit, const FVector& At, const FVector& Within, FVector& On) const
{
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	const ANavigationData* Data = Nav ? Nav->GetDefaultNavDataInstance() : nullptr;
	FNavLocation Found;
	if (!Data || !Nav->ProjectPointToNavigation(At, Found, Within, Data, Open ? Open(*Data, Unit.Is.Side) : nullptr))
	{
		return false;
	}
	On = Found.Location;
	return true;
}

void URTSUnitMovement::SetOut(FUnit& Unit, TArray<FVector>&& Path, float Within, bool bNavMesh)
{
	ACharacter& Character = *Unit.Character;
	UCharacterMovementComponent* Movement = Character.GetCharacterMovement();
	AController* Mind = Character.GetController();
	const FVector From = Unit.Place->Of(Character) - FVector(0.f, 0.f, Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
	// The engine's own way ends here, and it sleeps from now on.
	if (UPathFollowingComponent* Follower = FollowerOf(Mind); Follower && Follower->GetStatus() != EPathFollowingStatus::Idle)
	{
		Mind->StopMovement();
	}
	const FVector Speed = Movement->Velocity;
	SetAsleep(Unit, true);
	Movement->Velocity = FVector(Speed.X, Speed.Y, 0.0); // it does not stop to turn
	if (FRTSUnitPlace& Place = *Unit.Place; !Place.bOurs)
	{
		Place.At = Place.Put = Character.GetActorLocation();
		Place.PutTurn = Character.GetActorQuat();
		Place.Yaw = Character.GetActorRotation().Yaw;
		Place.bOurs = true;
		Unit.Follow = FMath::FRand() * CVarActorEvery.GetValueOnGameThread(); // not all in one frame
	}
	Unit.bWalks = true;
	Unit.Path = MoveTemp(Path);
	Unit.Next = 1;
	Unit.Within = Within;
	Unit.Mark = From;
	Unit.Held = 0.f;
	Unit.bNavMesh = bNavMesh;
	Unit.Feet = From.Z;
	Unit.Ground = FMath::FRand() * GroundEvery; // not all in one frame
}

void URTSUnitMovement::SetSwingRoom(const ACharacter& Character, float Extra)
{
	if (FUnit* Unit = Find(Character))
	{
		Unit->SwingRoom = Extra;
	}
}

void URTSUnitMovement::Stop(ACharacter& Character)
{
	if (FUnit* Unit = Find(Character))
	{
		Unit->Aside = EAside::No;
		EndWalk(*Unit);
	}
}

void URTSUnitMovement::MakeWay(const FRTSStepAside& Rule, TFunction<FRTSStanding(const ACharacter&)> Asked)
{
	Making = Rule;
	Who = MoveTemp(Asked);
}

bool URTSUnitMovement::IsAside(const ACharacter& Character, FVector& Home) const
{
	const FUnit* Unit = Find(Character);
	if (!Unit || Unit->Aside == EAside::No)
	{
		return false;
	}
	Home = Unit->Home;
	return true;
}

namespace
{
	/** The first Length cm of the way still ahead of one that stands at At, seen from above. */
	TArray<FVector2D> WayAhead(const FVector& At, TConstArrayView<FVector> Path, int32 Next, double Length)
	{
		TArray<FVector2D> Points = {FVector2D(At)};
		for (int32 Index = Next; Index < Path.Num() && Length > 0.0; ++Index)
		{
			const FVector2D Last = Points.Last(), To(Path[Index]);
			const double Part = FVector2D::Distance(Last, To);
			Points.Add(Part > Length ? FMath::Lerp(Last, To, Length / Part) : To);
			Length -= Part;
		}
		return Points;
	}

	double DistanceTo(TConstArrayView<FVector2D> Way, const FVector2D& At)
	{
		double Least = FVector2D::DistSquared(Way[0], At);
		for (int32 Index = 1; Index < Way.Num(); ++Index)
		{
			Least = FMath::Min(Least, FVector2D::DistSquared(FMath::ClosestPointOnSegment2D(At, Way[Index - 1], Way[Index]), At));
		}
		return FMath::Sqrt(Least);
	}
}

static double RadiusOf(const ACharacter& Character)
{
	return Character.GetCapsuleComponent()->GetScaledCapsuleRadius();
}

bool URTSUnitMovement::Stands(const FUnit& Unit)
{
	return !Unit.bWalks && (Unit.bAsleep || IsAtRest(*Unit.Character));
}

bool URTSUnitMovement::FindRoom(const FUnit& Unit, const FUnit& Walker, TConstArrayView<const FUnit*> Near, TArray<FVector>& Path) const
{
	const ACharacter& Character = *Unit.Character;
	const FVector At = Unit.Place->Of(Character);
	const float Feet = At.Z - Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	const double Own = RadiusOf(Character), Touch = Own + RadiusOf(*Walker.Character), Out = Touch + Making.Gap;
	const FVector Comes = Walker.Place->Of(*Walker.Character);
	const TArray<FVector2D> Way = WayAhead(Comes, Walker.Path, Walker.Next, FVector::Dist2D(Comes, At) + Making.Reach + 2.0 * Out);

	const auto IsGround = [&](const FVector2D& Spot, FVector& Floor)
	{
		return Project(Unit, FVector(Spot, Feet), FVector(OnMesh, OnMesh, GroundReach.Z), Floor);
	};
	const auto IsFree = [&](const FVector2D& Spot)
	{
		return DistanceTo(Way, Spot) >= Out - 1.0 && !Near.ContainsByPredicate([&](const FUnit* Other)
		{
			if (Other == &Unit || Other == &Walker || InAir(*Other))
			{
				return false;
			}
			// One that makes way itself is counted where it goes.
			const FVector Place = Other->bWalks ? Other->Path.Last() : Other->Place->Of(*Other->Character);
			return FVector2D::Distance(FVector2D(Place), Spot) < Own + RadiusOf(*Other->Character);
		});
	};
	int32 Ways = 0;
	const auto Take = [&](const FVector2D& Spot)
	{
		FVector Floor;
		if (Ways >= MostWays || !IsFree(Spot) || !IsGround(Spot, Floor))
		{
			return false;
		}
		++Ways;
		if (!FindWay(Character, Floor, Path) || FVector::Dist2D(Path.Last(), Floor) > OnMesh)
		{
			return false;
		}
		double Long = 0.0;
		for (int32 Index = 1; Index < Path.Num(); ++Index)
		{
			Long += FVector::Dist2D(Path[Index - 1], Path[Index]);
		}
		return Long <= Making.Reach;
	};

	// Along the way of the walker, from where it meets this one and on past its end: to the side this one stands on, then to the other.
	const FVector2D Here(At);
	int32 Part = 1;
	FVector2D Meet = Way[0];
	for (int32 Index = 1; Index < Way.Num(); ++Index)
	{
		const FVector2D Closest = FMath::ClosestPointOnSegment2D(Here, Way[Index - 1], Way[Index]);
		if (FVector2D::DistSquared(Closest, Here) < FVector2D::DistSquared(Meet, Here))
		{
			Meet = Closest;
			Part = Index;
		}
	}
	FVector2D Along = (Way[Part] - Way[Part - 1]).GetSafeNormal();
	const FVector2D First(-Along.Y, Along.X);
	const double Hand = ((Here - Meet) | First) < 0.0 ? -1.0 : 1.0;
	for (const double Side : {Hand, -Hand})
	{
		if (Take(Meet + First * (Side * Out)))
		{
			return true;
		}
	}
	// Where the walker has room to go round it, as in the open, it does not run off for him.
	for (const double Side : {Hand, -Hand})
	{
		FVector Floor;
		if (IsGround(Here + First * (Side * Touch), Floor) && FMath::Abs(Floor.Z - Feet) < Touch) // not the top of a wall
		{
			return false;
		}
	}
	double Gone = 0.0;
	FVector2D Point = Meet;
	while ((Gone += SampleEvery) <= Making.Reach)
	{
		double Step = SampleEvery;
		while (Part < Way.Num() && Step >= FVector2D::Distance(Point, Way[Part]))
		{
			Step -= FVector2D::Distance(Point, Way[Part]);
			Point = Way[Part++];
		}
		Along = Part < Way.Num() ? (Way[Part] - Point).GetSafeNormal() : Along;
		Point += Along * Step;
		const FVector2D Across(-Along.Y, Along.X);
		if (Take(Point + Across * (Hand * Out)) || Take(Point - Across * (Hand * Out)) || (Part >= Way.Num() && Take(Point)))
		{
			return true;
		}
	}
	return false;
}

void URTSUnitMovement::GoRound(FUnit& Walker, TConstArrayView<FUnit*> Standing)
{
	const FVector At = Walker.Place->Of(*Walker.Character);
	const FVector2D Here(At), Goal(Walker.Path.Last());
	const double Own = RadiusOf(*Walker.Character), See = Making.Look + Own;
	const auto Solid = [&](const FUnit& Other)
	{
		return Other.Aside == EAside::No && !InAir(Other) && Other.Is.Side >= 0 && (Other.Is.Side != Walker.Is.Side || !Other.Is.bIdle);
	};
	const TArray<FVector2D> Near = WayAhead(At, Walker.Path, Walker.Next, See);
	const bool bShut = Standing.ContainsByPredicate([&](const FUnit* Other)
	{
		const FVector2D Place(Other->Place->Of(*Other->Character));
		const double Touch = Own + RadiusOf(*Other->Character);
		return Other != &Walker && Solid(*Other) && DistanceTo(Near, Place) < Touch - 1.0 && FVector2D::Distance(Goal, Place) > Touch + 1.0
			&& ((Place - Here) | (Near.Last() - Here)) > 0.0;
	});
	if (!bShut)
	{
		return;
	}
	RTSUnitWay::FAsk Ask;
	Ask.From = Here;
	Ask.Far = RoundFar;
	Ask.Cell = FMath::Clamp(Own * 0.6, 20.0, 45.0);
	for (FUnit* Other : Standing)
	{
		if (Other != &Walker)
		{
			Other->Is = Who(*Other->Character);
			if (Solid(*Other)) { Ask.Closed.Add({FVector2D(Other->Place->Of(*Other->Character)), Own + RadiusOf(*Other->Character) + RoundGap}); }
		}
	}
	// Any free place of its way behind the first one that closes it.
	const TArray<FVector2D> Way = WayAhead(At, Walker.Path, Walker.Next, RoundFar);
	TArray<int32> Parts; // of Way, where each end lies
	bool bMet = false;
	for (int32 Part = 1; Part < Way.Num(); ++Part)
	{
		const double Long = FVector2D::Distance(Way[Part - 1], Way[Part]);
		for (double Gone = 0.0; Gone < Long + RoundStep; Gone += RoundStep)
		{
			const FVector2D Spot = FMath::Lerp(Way[Part - 1], Way[Part], FMath::Min(Gone / FMath::Max(Long, 1.0), 1.0));
			const bool bFree = RTSUnitWay::IsClear(Ask.Closed, Spot, Spot, RoundGap);
			bMet |= !bFree;
			if (bMet && bFree)
			{
				Ask.Ends.Add({Spot, 0.0, Ask.Cell});
				Parts.Add(Part);
			}
		}
	}
	TArray<FVector2D> Points;
	int32 End = INDEX_NONE;
	const RTSUnitWay::EFound Found = Ask.Ends.IsEmpty() ? RTSUnitWay::EFound::Nothing : FindRound(*Walker.Character, Ask, Points, End);
	if (Found != RTSUnitWay::EFound::Way)
	{
		Walker.Shut = Found == RTSUnitWay::EFound::Later ? 0.f : RoundAgain;
		return;
	}
	TArray<FVector> Path;
	for (const FVector2D& Point : Points)
	{
		Path.Add(FVector(Point, Walker.Feet));
	}
	// Way begins where it stands, so its first part leads to the next point of the path.
	for (int32 Index = Walker.Next + Parts[End] - 1; Index < Walker.Path.Num(); ++Index)
	{
		Path.Add(Walker.Path[Index]);
	}
	Walker.Path = MoveTemp(Path);
	Walker.Next = 1;
	Walker.Shut = RoundAgain;
}

void URTSUnitMovement::LookForWalkers()
{
	// An army at rest costs no more than this.
	if (!Units.ContainsByPredicate([](const FUnit& Unit) { return Unit.bWalks || Unit.Aside != EAside::No; }))
	{
		return;
	}
	TArray<FUnit*> Walkers, Others; // Others by X
	double Widest = 0.0;
	for (FUnit& Unit : Units)
	{
		if (Unit.Character->GetCharacterMovement()->MovementMode == MOVE_None)
		{
			continue;
		}
		const bool bGoesBack = Unit.Aside == EAside::Returning;
		if (Unit.bWalks && Unit.bNavMesh && !bGoesBack && !InAir(Unit)) // who flies goes over all of them
		{
			Walkers.Add(&Unit);
		}
		if (Unit.Aside != EAside::No || Stands(Unit))
		{
			Others.Add(&Unit);
			Widest = FMath::Max(Widest, RadiusOf(*Unit.Character));
		}
	}
	const auto X = [](const FUnit* Unit) { return Unit->Place->Of(*Unit->Character).X; };
	Others.Sort([&](const FUnit& A, const FUnit& B) { return X(&A) < X(&B); });
	const auto Around = [&](const FVector& At, double Far, TArray<FUnit*>& Found)
	{
		Found.Reset();
		for (int32 Index = Algo::LowerBoundBy(Others, At.X - Far, X); Index < Others.Num() && X(Others[Index]) <= At.X + Far; ++Index)
		{
			if (FMath::Abs(Others[Index]->Place->Of(*Others[Index]->Character).Y - At.Y) <= Far)
			{
				Found.Add(Others[Index]);
			}
		}
	};
	const bool bRound = CVarWayRound.GetValueOnGameThread();
	TArray<FUnit*> Near, Crowd;
	for (FUnit* Walker : Walkers)
	{
		const FVector At = Walker->Place->Of(*Walker->Character);
		const double Own = RadiusOf(*Walker->Character), See = Making.Look + Own + Widest;
		Around(At, See, Near);
		if (Near.IsEmpty())
		{
			continue;
		}
		Walker->Is = Who(*Walker->Character);
		const TArray<FVector2D> Way = WayAhead(At, Walker->Path, Walker->Next, See);
		const FVector2D End(Walker->Path.Last());
		for (FUnit* Unit : Near)
		{
			if (Unit == Walker)
			{
				continue;
			}
			Unit->Is = Who(*Unit->Character);
			if (InAir(*Unit))
			{
				continue;
			}
			const FVector2D Place(Unit->Place->Of(*Unit->Character));
			const double Touch = Own + RadiusOf(*Unit->Character);
			// One whose way ends here does not want to pass: they settle side by side.
			if (!bMakeWay || !Unit->Is.bIdle || Unit->Is.Side != Walker->Is.Side || Unit->Aside == EAside::Leaving || Unit->Rest > 0.f
				|| DistanceTo(Way, Place) >= Touch || FVector2D::Distance(End, Place) < Touch
				|| ((Place - FVector2D(At)) | (Way.Last() - FVector2D(At))) <= 0.0)
			{
				continue;
			}
			Around(Unit->Place->Of(*Unit->Character), Making.Reach + 2.0 * Widest, Crowd);
			TArray<FVector> Path;
			if (!FindRoom(*Unit, *Walker, TConstArrayView<const FUnit*>(Crowd.GetData(), Crowd.Num()), Path))
			{
				Unit->Rest = Unit->Aside == EAside::No ? Making.Wait : 0.f;
				continue;
			}
			if (Unit->Aside == EAside::No)
			{
				Unit->Home = Unit->Place->Of(*Unit->Character);
				Unit->HomeYaw = Facing(*Unit->Character).Yaw;
			}
			Unit->Aside = EAside::Leaving;
			SetOut(*Unit, MoveTemp(Path), HomeNear, true);
		}
		if (bRound && Walker->Shut <= 0.f && Near.ContainsByPredicate([&](const FUnit* Unit) { return Unit != Walker && !InAir(*Unit) && (Unit->Is.Side != Walker->Is.Side || !Unit->Is.bIdle); }))
		{
			Around(At, RoundFar + Own + Widest, Crowd);
			GoRound(*Walker, Crowd);
		}
	}
	for (FUnit* Unit : Others)
	{
		if (Unit->Aside == EAside::No)
		{
			continue;
		}
		ACharacter& Character = *Unit->Character;
		Unit->Is = Who(Character);
		if (!Unit->Is.bIdle)
		{
			// It has found something to do where it is.
			Unit->Aside = EAside::No;
			EndWalk(*Unit);
			continue;
		}
		if (Unit->Aside != EAside::Waiting)
		{
			continue;
		}
		// Not while somebody comes who would meet it at home, or on the way there.
		const FVector2D Home(Unit->Home);
		const double Back = FVector::Dist2D(Unit->Place->Of(Character), Unit->Home);
		const bool bComes = Walkers.ContainsByPredicate([&](const FUnit* Walker)
		{
			const FVector At = Walker->Place->Of(*Walker->Character);
			const double Touch = RadiusOf(Character) + RadiusOf(*Walker->Character), See = Making.Look + Touch + Back;
			return FVector2D::DistSquared(FVector2D(At), Home) < FMath::Square(See + Touch) && DistanceTo(WayAhead(At, Walker->Path, Walker->Next, See), Home) < Touch;
		});
		if (bComes)
		{
			Unit->Rest = Making.Wait;
		}
		if (Unit->Rest > 0.f)
		{
			continue;
		}
		const bool bTaken = Others.ContainsByPredicate([&](const FUnit* Other)
		{
			return Other != Unit && Stands(*Other) && Other->Aside == EAside::No && !InAir(*Other)
				&& FVector2D::Distance(FVector2D(Other->Place->Of(*Other->Character)), Home) < 0.8 * (RadiusOf(Character) + RadiusOf(*Other->Character));
		});
		TArray<FVector> Path;
		if (bTaken || !FindWay(Character, Unit->Home, Path))
		{
			Unit->Aside = EAside::No; // somebody stands there now: it stays
			continue;
		}
		Unit->Aside = EAside::Returning;
		SetOut(*Unit, MoveTemp(Path), HomeNear, true);
	}
}

void URTSUnitMovement::GoOnAside(FUnit& Unit, float DeltaTime)
{
	Unit.Rest = FMath::Max(Unit.Rest - DeltaTime, 0.f);
	if (Unit.Aside == EAside::Leaving && !Unit.bWalks)
	{
		Unit.Aside = EAside::Waiting;
		Unit.Rest = Making.Wait;
	}
	else if (Unit.Aside == EAside::Returning && !Unit.bWalks)
	{
		// Home, or as near as it gets.
		Unit.Aside = EAside::Turning;
	}
	else if (Unit.Aside == EAside::Turning)
	{
		// It faces the way it did.
		ACharacter& Character = *Unit.Character;
		const float Rate = Character.GetCharacterMovement()->RotationRate.Yaw, Now = Character.GetActorRotation().Yaw;
		const float Yaw = Rate > 0.f ? FMath::FixedTurn(Now, Unit.HomeYaw, Rate * DeltaTime) : Unit.HomeYaw;
		Character.SetActorRotation(FRotator(0.f, Yaw, 0.f));
		if (FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw, Unit.HomeYaw)) < 1.f)
		{
			Unit.Aside = EAside::No;
		}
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
	// A tall body, as of a flier, would find the heads of those below it.
	const float From = FMath::Min(Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight(), GroundFrom);
	FVector Floor(At.X, At.Y, Unit.Feet);
	if (Unit.bNavMesh)
	{
		if (!Project(Unit, FVector(Floor), GroundReach, Floor))
		{
			return false; // pushed off it: the next point of its way brings it back
		}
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
	if (GetWorld()->LineTraceSingleByObjectType(Hit, Floor + FVector(0.f, 0.f, From), Floor - FVector(0.f, 0.f, From), Solid, Query) && !Hit.bStartPenetrating)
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
		Speed = Move / DeltaTime; // the animation and nearby walkers see the shortened stride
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
	RoundsLeft = RoundsAFrame;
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
	const bool bKnown = Who && Making.Look > 0.f && bLight && bOwnWalking;
	const bool bSolid = bKnown && CVarSolidUnits.GetValueOnGameThread();
	bMakeWay = bKnown && CVarStepAside.GetValueOnGameThread();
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
			Unit.Aside = EAside::No;
			EndWalk(Unit);
			SetAsleep(Unit, false);
		}
		Unit.Shut = FMath::Max(Unit.Shut - DeltaTime, 0.f);
		if (Unit.bWalks && !bOwnWalking)
		{
			EndWalk(Unit);
		}
		if (!bMakeWay)
		{
			Unit.Aside = EAside::No;
		}
		else if (Unit.Aside != EAside::No || Unit.Rest > 0.f)
		{
			GoOnAside(Unit, DeltaTime);
		}
	}
	if ((bMakeWay || bSolid) && (LookIn -= DeltaTime) <= 0.f)
	{
		WAR_TIME(StepAside);
		LookIn = Making.Every;
		LookForWalkers();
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
		if (bKnown && !Unit.bKnown)
		{
			Unit.bKnown = true;
			Unit.Is.bFlies = Who(Character).bFlies; // before its first order too
		}
		const bool bAir = InAir(Unit);
		Moving.Add(&Unit);
		Bodies.Add({FVector2D(Unit.bStepped ? Unit.To : Unit.Place->Of(Character)), FVector2D(Character.GetVelocity()), Character.GetCapsuleComponent()->GetScaledCapsuleRadius() * (bAir ? RTSUnitSpacing::AirShare : 1.f), bAir ? 0.f : Unit.SwingRoom,
			bSolid && !bAir ? Unit.Is.Side : -1, !Unit.bWalks && Unit.Aside == EAside::No, Unit.Is.bIdle, bAir});
	}
	TArray<FVector2D> Steps;
	TBitArray<> Stopped;
	if (bLight)
	{
		WAR_TIME(Apart);
		Steps = RTSUnitSpacing::Steps(Bodies, DeltaTime, &Stopped);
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
			FVector To = Unit.To + Aside;
			if (bLight && Stopped[Index] && Unit.bNavMesh && !LookAtGround(Unit, To))
			{
				To = Unit.Place->Of(Character); // a wall is no way round a solid one
			}
			Unit.Place->At = To;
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
