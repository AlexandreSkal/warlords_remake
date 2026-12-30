#include "Game/Effects/WarStones.h"

#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Effects/WarShafts.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarMatch.h"
#include "Game/WarTiming.h"
#include "Game/WarUnit.h"
#include "GameFramework/Character.h"
#include "Materials/MaterialInterface.h"

namespace
{
	constexpr int32 MostPieces = 768;
	constexpr int32 PieceNumbers = 14;  // as M_FxStone reads them
	constexpr float RockSize = 78.f;    // cm across, the one he throws
	constexpr float Before = 175.f;     // cm in front of him, past the head of his staff
	constexpr float Hangs = 150.f;      // cm over the ground when he throws it
	constexpr float Longest = 0.85f;    // seconds it rises
	constexpr float Heavy = 1500.f;     // cm/s2: a little quicker than real, or rocks seem to float
	constexpr float Patience = 0.12f;   // seconds after it was due until a rock nobody throws falls

	/** FMath and not the dice of the match: effects must not change what the rules throw. */
	FVector Round(float Turn, float Radius)
	{
		return FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.f) * Radius;
	}
}

bool UWarStones::IsStone(FName MissileKind)
{
	return MissileKind == TEXT("runestone");
}

FVector UWarStones::FPiece::Place(double Time) const
{
	const float Past = float(FMath::Clamp(Time, Born, FMath::Max(Stops, Born)) - Born);
	return At + Way * Past - FVector(0.f, 0.f, 0.5f * Falls * Past * Past);
}

void UWarStones::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Combat = Collection.InitializeDependency<UWarCombat>();
	Missiles = Collection.InitializeDependency<UWarMissiles>();
	Effects = Collection.InitializeDependency<UWarEffects>();
	if (!Combat || !Missiles || !Effects)
	{
		return;
	}
	Pieces.SetNum(MostPieces);
	Combat->OnWindUp.AddUObject(this, &UWarStones::WindUp);
	Combat->OnLift.AddUObject(this, &UWarStones::Lift);
	Combat->OnCast.AddUObject(this, &UWarStones::Cast);
	Collection.InitializeDependency<UWarMatch>()->OnDeath.AddUObject(this, &UWarStones::Petrify);
	Missiles->OnStart.AddUObject(this, &UWarStones::Started);
	Missiles->OnEnd.AddUObject(this, &UWarStones::Ended);
}

void UWarStones::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	if (Pieces.IsEmpty())
	{
		return;
	}
	UStaticMesh* Shape = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Warlords/Effects/SM_FxRock.SM_FxRock"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* Look = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Warlords/Effects/M_FxStone.M_FxStone"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Shape || !Look)
	{
		UE_LOG(LogWar, Warning, TEXT("no SM_FxRock or M_FxStone: run scripts/ue/make_effects.py"));
		return;
	}
	Host = World.SpawnActor<AActor>();
	Rocks = NewObject<UInstancedStaticMeshComponent>(Host);
	Rocks->SetStaticMesh(Shape);
	Rocks->SetMaterial(0, Look);
	Rocks->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Rocks->SetCastShadow(true);
	// As for the arrows (T611): there they are never missed, and cost draws in every frame.
	Rocks->bAffectDistanceFieldLighting = false;
	Rocks->SetAffectDynamicIndirectLighting(false);
	Rocks->SetReceivesDecals(false);
	Rocks->SetNumCustomDataFloats(PieceNumbers);
	Rocks->RegisterComponent();
	TArray<FTransform> None;
	None.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), MostPieces);
	Rocks->AddInstances(None, false, true);
}

bool UWarStones::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarStones::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarStones, STATGROUP_Tickables);
}

double UWarStones::Now() const
{
	return GetWorld()->GetTimeSeconds(); // the clock of the materials
}

int32 UWarStones::Seen() const
{
	int32 Count = 0;
	for (const FPiece& Each : Pieces) { Count += Each.Born <= Now() && Now() < Each.Gone; }
	return Count;
}

FVector UWarStones::Ground(const FVector& At) const
{
	FHitResult Hit;
	const FVector Up(0.f, 0.f, 1500.f);
	// Units are pawns and buildings are WorldDynamic, so only the land answers.
	return GetWorld()->LineTraceSingleByObjectType(Hit, At + Up, At - Up, FCollisionObjectQueryParams(ECC_WorldStatic)) ? Hit.ImpactPoint : At;
}

int32 UWarStones::Add(const FPiece& New)
{
	const int32 Index = Next;
	Next = (Next + 1) % MostPieces;
	Pieces[Index] = New;
	Write(Index);
	return Index;
}

void UWarStones::Write(int32 Index)
{
	if (!Rocks)
	{
		return;
	}
	const FPiece& One = Pieces[Index];
	const float Numbers[PieceNumbers] = {
		float(One.At.X), float(One.At.Y), float(One.At.Z), float(One.Born),
		float(One.Way.X), float(One.Way.Y), float(One.Way.Z), One.Falls,
		float(One.Stops), float(One.Gone), One.Size, One.Turns,
		One.Seed, One.bSinks ? 1.f : 0.f };
	Rocks->SetCustomData(Index, Numbers, false);
	// As large as its way, or it would be culled.
	const FVector End = One.Place(One.Stops), High = One.Falls > 0.f ? FVector(0.f, 0.f, FMath::Square(FMath::Max(One.Way.Z, 0.0)) / (2.f * One.Falls)) : FVector::ZeroVector;
	const float Far = float(FVector::Dist(One.At, End) + High.Z * 2.f) + One.Size * 3.f;
	Rocks->UpdateInstanceTransform(Index, FTransform(FQuat::Identity, (One.At + End) / 2.0, FVector(Far / 100.f)), true, true, true);
}

void UWarStones::Tear(const FVector& At, float Size)
{
	Effects->Thud(At, Size);
	for (int32 Index = 0; Index < 5; ++Index)
	{
		// Crumbs it carries along.
		FPiece New;
		New.At = At + Round(FMath::FRand() * UE_TWO_PI, 30.f * Size);
		New.Way = Round(FMath::FRand() * UE_TWO_PI, FMath::FRandRange(20.f, 130.f)) + FVector(0.f, 0.f, FMath::FRandRange(330.f, 560.f));
		New.Falls = Heavy;
		New.Born = Now();
		New.Stops = Now() + 2.f * New.Way.Z / Heavy;
		New.Gone = New.Stops + FMath::FRandRange(0.8f, 1.6f);
		New.Size = FMath::FRandRange(7.f, 17.f) * Size;
		New.Turns = FMath::FRandRange(-12.f, 12.f);
		New.Seed = 1.f + FMath::FRandRange(0.01f, 1.f);
		New.bSinks = true;
		Add(New);
	}
}

void UWarStones::Clods(const FVector& Ground)
{
	for (int32 Index = 0; Index < 22; ++Index)
	{
		FPiece New;
		New.At = Ground + Round(FMath::FRand() * UE_TWO_PI, FMath::FRandRange(20.f, 55.f));
		New.Way = Round(FMath::FRand() * UE_TWO_PI, FMath::FRandRange(90.f, 300.f)) + FVector(0.f, 0.f, FMath::FRandRange(230.f, 560.f));
		New.Falls = Heavy;
		New.Born = Now();
		New.Stops = Now() + 2.f * New.Way.Z / Heavy;
		New.Gone = New.Stops + FMath::FRandRange(3.f, 6.f);
		New.Size = Index < 6 ? FMath::FRandRange(13.f, 20.f) : FMath::FRandRange(5.f, 12.f);
		New.Turns = FMath::FRandRange(-12.f, 12.f);
		New.Seed = 2.f + FMath::FRandRange(0.01f, 0.99f); // above 2: earth
		New.bSinks = true;
		Add(New);
	}
}

void UWarStones::Break(const FVector& At, const FVector& Way, float Size)
{
	const FVector Floor = Ground(At);
	const float Over = FMath::Max(float(At.Z - Floor.Z), 0.f);
	for (int32 Index = 0; Index < 11; ++Index)
	{
		const bool bLarge = Index < 4;
		FPiece New;
		New.At = At + FMath::VRand() * 14.f * Size;
		New.Way = Way * FMath::FRandRange(-130.f, 260.f) + Round(FMath::FRand() * UE_TWO_PI, FMath::FRandRange(70.f, 300.f)) + FVector(0.f, 0.f, FMath::FRandRange(120.f, 470.f));
		New.Falls = Heavy;
		New.Born = Now();
		New.Stops = Now() + (New.Way.Z + FMath::Sqrt(FMath::Square(New.Way.Z) + 2.f * Heavy * Over)) / Heavy;
		New.Gone = New.Stops + FMath::FRandRange(1.5f, 3.5f);
		New.Size = (bLarge ? FMath::FRandRange(24.f, 40.f) : FMath::FRandRange(9.f, 20.f)) * Size;
		New.Turns = FMath::FRandRange(-14.f, 14.f);
		New.Seed = 1.f + FMath::FRandRange(0.01f, 1.f);
		New.bSinks = true;
		Add(New);
	}
}

bool UWarStones::TurnsToStone(const UWarBody* By, const UWarBody& Fallen)
{
	const FWarSheet* Sheet = By ? By->Sheet() : nullptr;
	return Sheet && Fallen.IsA<UWarUnit>() && By->IsEnemyOf(Fallen) && FWarArms::Of(*Sheet).Stone > 0;
}

void UWarStones::Petrify(UWarBody& Body, UWarBody* By)
{
	const ACharacter* Figure = Cast<ACharacter>(Body.GetOwner());
	if (!Figure || !TurnsToStone(By, Body) || FWarArms::Of(*Body.Sheet()).Death)
	{
		return;
	}
	Body.GetOwner()->SetActorHiddenInGame(true);
	if (UWarSight::Hides(GetWorld(), Body.Place()))
	{
		return;
	}
	const UCapsuleComponent* Room = Figure->GetCapsuleComponent();
	const float Wide = Room->GetScaledCapsuleRadius(), High = Room->GetScaledCapsuleHalfHeight() * 2.f;
	const FVector Foot = Body.Place() - FVector(0.f, 0.f, High / 2.f), Way = (Body.Place() - By->Place()).GetSafeNormal2D();
	const int32 Count = FMath::Clamp(FMath::RoundToInt32(High / 7.f), 16, 48);
	const float Girth = FMath::Min(Wide * 0.75f, High * 0.2f);
	for (int32 Index = 0; Index < Count; ++Index)
	{
		const float Part = (Index + 0.5f) / Count;                                       // from his feet to his head
		const float Broad = Girth * (0.55f + 0.45f * FMath::Sin(UE_PI * FMath::Min(Part * 1.25f, 1.f))); // widest at the breast
		FPiece New;
		New.At = Foot + Round(Index * 2.4f, Broad * FMath::FRandRange(0.25f, 0.8f)) + FVector(0.f, 0.f, High * Part * 0.95f);
		New.Size = Broad * FMath::FRandRange(0.75f, 1.15f);
		New.Seed = 1.f + FMath::FRandRange(0.01f, 1.f);
		New.Born = Now();
		New.Stops = New.Gone = Now() + 0.22f + 0.16f * FMath::FRand() + 0.12f * (1.f - Part); // he stands as stone, then breaks from the top
		Add(New);
		// The same rock, let go.
		New.Born = New.Stops;
		New.Way = Round(Index * 2.4f, FMath::FRandRange(10.f, 60.f)) + Way * FMath::FRandRange(0.f, 45.f);
		New.Falls = Heavy;
		const float Rests = New.Size * 0.3f + FMath::FRand() * Girth * 0.5f; // on those that lie there
		New.Stops = New.Born + FMath::Sqrt(2.f * FMath::Max(float(New.At.Z - Foot.Z) - Rests, 0.f) / Heavy);
		New.Gone = New.Stops + FMath::FRandRange(5.f, 8.f);
		New.Turns = FMath::FRandRange(-4.f, 4.f);
		New.bSinks = true;
		Add(New);
	}
	for (int32 Index = 0; Index < 9; ++Index)
	{
		FWarPuff Dust;
		Dust.Kind = EWarPuff::Dust;
		Dust.At = Foot + Round(FMath::FRand() * UE_TWO_PI, Girth * 0.6f) + FVector(0.f, 0.f, High * FMath::FRandRange(0.05f, 0.7f));
		Dust.Speed = Round(FMath::FRand() * UE_TWO_PI, FMath::FRandRange(20.f, 70.f)) + FVector(0.f, 0.f, 25.f);
		Dust.Seconds = FMath::FRandRange(0.7f, 1.3f);
		Dust.Size = Girth;
		Dust.Grown = Girth * FMath::FRandRange(2.2f, 3.4f);
		Dust.Strength = 0.45f;
		Effects->Puff(Dust);
	}
}

void UWarStones::Raise(const UWarBody& By, const FVector& Foot, float High, float Wait, float Rises, double Due, float Size, bool bSpell)
{
	FPiece New;
	New.Size = RockSize * Size;
	New.At = Foot - FVector(0.f, 0.f, New.Size * 0.55f);
	High += New.Size * 0.55f;
	New.Way = FVector(0.f, 0.f, 2.f * High / Rises); // slower and slower, to stand still at its top
	New.Falls = 2.f * High / FMath::Square(Rises);
	New.Born = Now() + Wait;
	New.Stops = New.Born + Rises;
	New.Gone = Due + 10.0;
	New.Turns = FMath::FRandRange(0.7f, 1.3f);
	New.Seed = FMath::FRand();
	Later.Add({New.Born, Foot, 0.6f * Size, false});
	const int32 Index = Add(New);
	Held.Add({&By, Index, New.Born, Due, bSpell});
}

void UWarStones::WindUp(const UWarBody& By, const UWarBody& Target, float Seconds)
{
	const FWarFighter Self = Combat->Fighter(By);
	if (!By.IsA<UWarUnit>() || Self.Range <= 0 || !Self.Missile || !IsStone(Self.Missile->Id) || UWarSight::Hides(GetWorld(), By.Place()))
	{
		return;
	}
	const FVector Way = (Target.Place() - By.Place()).GetSafeNormal2D(UE_SMALL_NUMBER, FVector::ForwardVector);
	const float Rises = FMath::Clamp(Seconds, 0.1f, Longest), Wait = FMath::Max(Seconds - Rises, 0.f);
	Held.RemoveAll([&](const FHeld& Each) { return Each.By == &By && !Each.bSpell; });
	Raise(By, Ground(By.Place() + Way * Before), Hangs, Wait, Rises, Now() + Wait + Rises, 1.f, false);
}

void UWarStones::Lift(const UWarBody& By, FName Kind, const FVector& Place, const FVector& Goal, float Rises, float Flies)
{
	if (!IsStone(Kind) || UWarSight::Hides(GetWorld(), Place))
	{
		return;
	}
	const FVector Foot = Ground(Place);
	const float Wait = FMath::Max(Rises - 0.5f, 0.f);
	Raise(By, Foot, Place.Z - Foot.Z, Wait, Rises - Wait, Now() + Flies, FMath::FRandRange(0.7f, 0.95f), true);
}

void UWarStones::Started(const FWarShot& Shot)
{
	if (!IsStone(Shot.Kind->Id) || (UWarSight::Hides(GetWorld(), Shot.From) && UWarSight::Hides(GetWorld(), Shot.To)))
	{
		return;
	}
	FPiece New;
	New.At = Shot.From;
	New.Seed = FMath::FRand();
	int32 Index = INDEX_NONE;
	New.Size = RockSize;
	int32 Mine = INDEX_NONE; // of his, the one that hangs where the shot begins
	for (int32 Each = 0; Each < Held.Num(); ++Each)
	{
		const auto Away = [&](int32 One) { return FVector::DistSquared(Pieces[Held[One].Index].Place(Now()), Shot.From); };
		if (Held[Each].By == Shot.Shooter.Get() && (Mine == INDEX_NONE || Away(Each) < Away(Mine))) { Mine = Each; }
	}
	if (Mine != INDEX_NONE)
	{
		if (Pieces[Held[Mine].Index].Born == Held[Mine].Born)
		{
			Index = Held[Mine].Index;
			New.At = Pieces[Index].Place(Now());
			New.Seed = Pieces[Index].Seed;
			New.Size = Pieces[Index].Size;
		}
		Held.RemoveAtSwap(Mine);
	}
	const float Seconds = FMath::Max(Shot.Seconds, 0.05f);
	New.Way = (Shot.To - New.At) / Seconds; // from where it hangs, there as soon as the rules say
	New.Born = Now() + Shot.Wait;
	New.Stops = New.Gone = New.Born + Seconds;
	New.Turns = 9.f;
	if (Index == INDEX_NONE)
	{
		Index = Add(New);
	}
	else
	{
		Pieces[Index] = New;
		Write(Index);
	}
	Flying.Add(Shot.Id, {Index, New.Born});
	const FVector Way = New.Way.GetSafeNormal();
	for (int32 Each = 0; Each < 14; ++Each)
	{
		// The push that sends it off: a ring of dust across its way.
		const FVector Side = FVector::CrossProduct(Way, FMath::VRand()).GetSafeNormal();
		FWarPuff Dust;
		Dust.Kind = EWarPuff::Dust;
		Dust.At = New.At + Side * RockSize * 0.4f;
		Dust.Speed = Side * FMath::FRandRange(130.f, 260.f) - Way * 60.f;
		Dust.Seconds = FMath::FRandRange(0.35f, 0.6f);
		Dust.Size = 22.f;
		Dust.Grown = FMath::FRandRange(60.f, 95.f);
		Dust.Strength = 0.6f;
		Effects->Puff(Dust);
	}
}

void UWarStones::Ended(const FWarShot& Shot, const FVector& At)
{
	FThrown Thrown;
	if (!IsStone(Shot.Kind->Id) || !Flying.RemoveAndCopyValue(Shot.Id, Thrown))
	{
		return;
	}
	FVector Place = At;
	float Size = 1.f;
	const FVector Way = (Shot.To - Shot.From).GetSafeNormal2D();
	if (FPiece& Rock = Pieces[Thrown.Index]; Rock.Born == Thrown.Born)
	{
		Place = Rock.Place(Rock.Born + UWarShafts::SeenToStrike(Shot));
		Size = Rock.Size / RockSize;
		Rock.Gone = Now();
		Write(Thrown.Index);
	}
	if (UWarSight::Hides(GetWorld(), Place))
	{
		return;
	}
	Break(Place, Way, Size);
	Effects->Thud(Ground(Place), 0.55f * Size);
}

void UWarStones::Cast(const UWarBody& By, FName Spell, const FVector& At, float Radius)
{
	if (Spell == TEXT("stonecall") && !UWarSight::Hides(GetWorld(), At))
	{
		constexpr int32 Count = 14;
		constexpr float Together = 0.55f;
		for (int32 Index = 0; Index < Count; ++Index)
		{
			const FVector Foot = Ground(At + Round(UE_TWO_PI * Index / Count, FMath::FRandRange(170.f, 290.f)));
			const FVector Goal = At + Round(FMath::FRand() * UE_TWO_PI, 30.f) + FVector(0.f, 0.f, FMath::FRandRange(40.f, 220.f));
			FPiece New;
			New.At = Foot - FVector(0.f, 0.f, 25.f);
			New.Falls = Heavy;
			New.Way = (Goal - New.At) / Together + FVector(0.f, 0.f, 0.5f * Heavy * Together);
			New.Born = Now() + FMath::FRandRange(0.f, 0.15f);
			New.Stops = New.Gone = New.Born + Together;
			New.Size = FMath::FRandRange(28.f, 62.f);
			New.Turns = FMath::FRandRange(-8.f, 8.f);
			New.Seed = FMath::FRand();
			Add(New);
			if (Index % 2 == 0)
			{
				Later.Add({New.Born, Foot, 0.45f, false});
			}
		}
		Later.Add({Now() + Together, At, 1.f, true});
	}
}

void UWarStones::Tick(float DeltaTime)
{
	WAR_TIME(Stones);
	Super::Tick(DeltaTime);
	if (!Missiles || GetWorld()->IsPaused())
	{
		return;
	}
	for (int32 Index = Held.Num() - 1; Index >= 0; --Index)
	{
		const FHeld One = Held[Index];
		if (Now() < One.Due + Patience)
		{
			continue;
		}
		Held.RemoveAtSwap(Index);
		if (Pieces[One.Index].Born != One.Born)
		{
			continue;
		}
		// He did something else: it falls back.
		FPiece Drops = Pieces[One.Index];
		Drops.At = Drops.Place(Now());
		const FVector Floor = Ground(Drops.At);
		Drops.Way = FVector::ZeroVector;
		Drops.Falls = Heavy;
		Drops.Born = Now();
		Drops.Stops = Drops.Gone = Now() + FMath::Sqrt(2.f * FMath::Max(float(Drops.At.Z - Floor.Z), 1.f) / Heavy);
		Pieces[One.Index] = Drops;
		Write(One.Index);
		Later.Add({Drops.Gone, Floor, 0.6f, true});
	}
	for (int32 Index = Later.Num() - 1; Index >= 0; --Index)
	{
		const FDue One = Later[Index];
		if (One.At > Now())
		{
			continue;
		}
		Later.RemoveAtSwap(Index);
		if (UWarSight::Hides(GetWorld(), One.Place))
		{
			continue;
		}
		if (One.bBreaks)
		{
			Break(One.Place + FVector(0.f, 0.f, 15.f), FVector::ZeroVector, One.Size);
			Effects->Thud(One.Place, One.Size * 0.6f);
		}
		else
		{
			Tear(One.Place, One.Size);
		}
	}
	for (const TPair<uint32, FThrown>& Each : Flying)
	{
		const FPiece& Rock = Pieces[Each.Value.Index];
		if (Rock.Born != Each.Value.Born || Now() < Rock.Born)
		{
			continue;
		}
		// Dust and grit it loses, along the piece of its way since the last frame.
		for (float Back = FMath::FRand() * 0.02f; Back < FMath::Min(DeltaTime, 0.1f); Back += 0.02f)
		{
			FWarPuff New;
			New.Kind = EWarPuff::Dust;
			New.At = Rock.Place(Now() - Back) + FMath::VRand() * RockSize * 0.25f;
			New.Speed = Rock.Way * 0.08f + FMath::VRand() * 25.f;
			New.Seconds = FMath::FRandRange(0.35f, 0.7f);
			New.Size = 26.f;
			New.Grown = 62.f;
			New.Strength = 0.3f;
			if (FMath::FRand() < 0.35f)
			{
				New.Falls = 980.f;
				New.Speed = Rock.Way * 0.35f + FMath::VRand() * 60.f;
				New.Size = New.Grown = FMath::FRandRange(4.f, 9.f);
				New.Strength = 2.f; // above 1: earth, not dust
			}
			Effects->Puff(New);
		}
	}
}
