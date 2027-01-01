#include "Game/Effects/WarSpells.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Effects/WarShafts.h"
#include "Game/Vision/WarSight.h"
#include "Game/Weather/WarWeather.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarTiming.h"
#include "Game/WarUnit.h"
#include "Materials/MaterialInterface.h"

namespace
{
	constexpr int32 MostPieces = 512;
	constexpr int32 PieceNumbers = 17;  // as M_FxIce reads them
	constexpr float ShardSize = 84.f;   // cm long
	constexpr float Patience = 0.15f;   // seconds after it was due until a shard nobody throws melts
	constexpr float Heavy = 1200.f;     // cm/s2, for splinters
	constexpr int32 FloorTurns = 16, FloorRings = 3;
	constexpr float FireGap = 58.f;     // cm between two flames of the ring
	const FName Heal(TEXT("heal-group")), Cure(TEXT("cure")), Ring(TEXT("ring-of-fire")), Resist(TEXT("resist-fire")), Drain(TEXT("drain-mana")), HandOfIce(TEXT("hand-of-ice")),
		Lightning(TEXT("lightning")), Brewed(TEXT("dwarven-brew")), Alight(TEXT("alight")), Berserker(TEXT("berserker")), LightDarkness(TEXT("light-darkness"));
	const FLinearColor Gold(1.f, 0.82f, 0.5f), Warmth(1.f, 0.42f, 0.12f), Violet(0.5f, 0.16f, 1.f), Cold(0.35f, 0.66f, 1.f), Rage(1.f, 0.2f, 0.06f);

	/** FMath and not the dice of the match: effects must not change what the rules throw. */
	FVector Round(float Turn, float Radius, float Up = 0.f)
	{
		return FVector(FMath::Cos(Turn) * Radius, FMath::Sin(Turn) * Radius, Up);
	}
	FVector Aside(float Radius, float Up = 0.f)
	{
		return FVector(FMath::RandPointInCircle(Radius), Up);
	}

	FWarPuff Wisp(EWarMagic Colour, const FVector& At, const FVector& Speed, float Seconds, float Size, float Grown, float Strength, float Wait = 0.f)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Magic;
		New.At = At;
		New.Speed = Speed;
		New.Seconds = Seconds;
		New.Size = Size;
		New.Grown = Grown;
		New.Strength = float(Colour) + FMath::Clamp(Strength, 0.f, 0.95f);
		New.Age = -Wait;
		return New;
	}
	FWarPuff Veil(EWarGlow Colour, const FVector& Foot, float Wide, float High, float Seconds, float Strength, float Wait = 0.f)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Veil;
		New.At = Foot;
		New.Seconds = Seconds;
		New.Size = Wide;
		New.Grown = High;
		New.Strength = float(Colour) + Strength;
		New.Age = -Wait;
		return New;
	}
	FWarPuff Mist(const FVector& At, const FVector& Speed, float Seconds, float Size, float Grown, float Strength)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Frost;
		New.At = At;
		New.Speed = Speed;
		New.Seconds = Seconds;
		New.Size = Size;
		New.Grown = Grown;
		New.Strength = Strength;
		return New;
	}
	FWarPuff Ember(const FVector& At, const FVector& Speed, float Seconds, float Size, float Wait = 0.f)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Spark;
		New.At = At;
		New.Speed = Speed;
		New.Falls = -30.f; // warm air carries it up
		New.Seconds = Seconds;
		New.Size = Size;
		New.Grown = 2.f;
		New.Age = -Wait;
		return New;
	}
}

bool UWarSpells::IsIce(FName MissileKind)
{
	return MissileKind == TEXT("ice");
}

FVector UWarSpells::FPiece::Place(double Time) const
{
	const float Past = float(FMath::Clamp(Time, Born, FMath::Max(Stops, Born)) - Born);
	return At + Way * Past - FVector(0.f, 0.f, 0.5f * Falls * Past * Past);
}

void UWarSpells::Initialize(FSubsystemCollectionBase& Collection)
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
	Combat->OnLift.AddUObject(this, &UWarSpells::Lift);
	Combat->OnCast.AddUObject(this, &UWarSpells::Cast);
	Combat->OnTouch.AddUObject(this, &UWarSpells::Touch);
	Missiles->OnStart.AddUObject(this, &UWarSpells::Started);
	Missiles->OnEnd.AddUObject(this, &UWarSpells::Ended);
}

void UWarSpells::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	if (Pieces.IsEmpty())
	{
		return;
	}
	UStaticMesh* Shape = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Warlords/Effects/SM_FxIce.SM_FxIce"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* Look = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Warlords/Effects/M_FxIce.M_FxIce"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Shape || !Look)
	{
		UE_LOG(LogWar, Warning, TEXT("no SM_FxIce or M_FxIce: run scripts/ue/make_effects.py"));
		return;
	}
	Host = World.SpawnActor<AActor>();
	Ice = NewObject<UInstancedStaticMeshComponent>(Host);
	Ice->SetStaticMesh(Shape);
	Ice->SetMaterial(0, Look);
	Ice->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Ice->SetCastShadow(false);
	Ice->bAffectDistanceFieldLighting = false;
	Ice->SetAffectDynamicIndirectLighting(false);
	Ice->SetReceivesDecals(false);
	Ice->SetNumCustomDataFloats(PieceNumbers);
	Ice->RegisterComponent();
	TArray<FTransform> None;
	None.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), MostPieces);
	Ice->AddInstances(None, false, true);
}

bool UWarSpells::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarSpells::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarSpells, STATGROUP_Tickables);
}

double UWarSpells::Now() const
{
	return GetWorld()->GetTimeSeconds(); // the clock of the materials
}

int32 UWarSpells::Seen() const
{
	int32 Count = 0;
	for (const FPiece& Each : Pieces) { Count += Each.Born <= Now() && Now() < Each.Gone; }
	return Count;
}

FVector UWarSpells::Floor(const FVector& At) const
{
	FHitResult Hit;
	const FVector Up(0.f, 0.f, 1500.f);
	// Units are pawns and buildings are WorldDynamic, so only the land answers.
	return GetWorld()->LineTraceSingleByObjectType(Hit, At + Up, At - Up, FCollisionObjectQueryParams(ECC_WorldStatic)) ? Hit.ImpactPoint : At;
}

FVector UWarSpells::On(const UWarBody& Body, float Part)
{
	FVector At = Body.Place();
	At.Z = FMath::Lerp(UWarCombat::GroundOf(Body), UWarCombat::TopOf(Body), Part);
	return At;
}

float UWarSpells::Wide(const UWarBody& Body)
{
	return FMath::Max(Body.Radius(), 40.f);
}

FVector UWarSpells::Staff(const UWarBody& By)
{
	const UWarUnit* Unit = ::Cast<UWarUnit>(&By);
	return On(By, 0.95f) + (Unit ? Unit->Facing().Vector() * 45.f : FVector::ZeroVector);
}

// Shards

int32 UWarSpells::Add(const FPiece& New)
{
	const int32 Index = Next;
	Next = (Next + 1) % MostPieces;
	Pieces[Index] = New;
	Write(Index);
	return Index;
}

void UWarSpells::Write(int32 Index)
{
	if (!Ice)
	{
		return;
	}
	const FPiece& One = Pieces[Index];
	const FVector Aim = One.Aim.GetSafeNormal(UE_SMALL_NUMBER, FVector::ForwardVector) * FMath::Max(One.Grows, 0.001f);
	const float Numbers[PieceNumbers] = {
		float(One.At.X), float(One.At.Y), float(One.At.Z), float(One.Born),
		float(One.Way.X), float(One.Way.Y), float(One.Way.Z), One.Falls,
		float(One.Stops), float(One.Gone), One.Size, One.Turns,
		float(Aim.X), float(Aim.Y), float(Aim.Z),
		One.Seed, One.bSplinter ? 1.f : 0.f };
	Ice->SetCustomData(Index, Numbers, false);
	// As large as its way, or it would be culled.
	const FVector End = One.Place(One.Stops);
	const float High = One.Falls > 0.f ? FMath::Square(FMath::Max(One.Way.Z, 0.0)) / (2.f * One.Falls) : 0.f;
	const float Far = float(FVector::Dist(One.At, End)) + High * 2.f + One.Size * 3.f;
	Ice->UpdateInstanceTransform(Index, FTransform(FQuat::Identity, (One.At + End) / 2.0, FVector(Far / 100.f)), true, true, true);
}

void UWarSpells::Shatter(const FVector& At, const FVector& Way, int32 Count)
{
	const float Over = FMath::Max(float(At.Z - Floor(At).Z), 0.f);
	for (int32 Index = 0; Index < Count; ++Index)
	{
		FPiece New;
		New.At = At + FMath::VRand() * 10.f;
		New.Way = Way * FMath::FRandRange(-120.f, 220.f) + Round(FMath::FRand() * UE_TWO_PI, FMath::FRandRange(60.f, 260.f), FMath::FRandRange(90.f, 380.f));
		New.Aim = FMath::VRand();
		New.Falls = Heavy;
		New.Born = Now();
		New.Stops = Now() + (New.Way.Z + FMath::Sqrt(FMath::Square(New.Way.Z) + 2.f * Heavy * Over)) / Heavy;
		New.Gone = New.Stops + FMath::FRandRange(0.6f, 1.5f);
		New.Size = FMath::FRandRange(20.f, 46.f);
		New.Turns = FMath::FRandRange(-11.f, 11.f);
		New.Seed = FMath::FRand();
		New.bSplinter = true;
		Add(New);
	}
	for (int32 Index = 0; Index < 5; ++Index)
	{
		Effects->Puff(Mist(At + Aside(18.f, FMath::FRandRange(-20.f, 20.f)), Aside(110.f, FMath::FRandRange(-20.f, 60.f)), FMath::FRandRange(0.6f, 1.2f), 40.f, FMath::FRandRange(100.f, 160.f), 0.6f));
	}
}

void UWarSpells::Lift(const UWarBody& By, FName Kind, const FVector& Place, const FVector& Goal, float Rises, float Flies)
{
	if (!IsIce(Kind) || UWarSight::Hides(GetWorld(), Place))
	{
		return;
	}
	FPiece New;
	New.At = Place;
	New.Aim = Goal - Place;
	New.Born = New.Stops = Now();
	New.Gone = Now() + Flies + 10.0;
	New.Grows = Rises;
	New.Size = ShardSize * FMath::FRandRange(0.9f, 1.1f);
	New.Turns = 0.f;
	New.Seed = FMath::FRand();
	Hanging.Add({&By, Add(New), New.Born, Now() + Flies});
	for (int32 Index = 0; Index < 3; ++Index)
	{
		// The cold air it grows out of runs together there.
		const FVector Out = FMath::VRand() * FMath::FRandRange(35.f, 60.f);
		Effects->Puff(Mist(Place + Out, Out * -3.f, Rises + 0.35f, 55.f, 26.f, 0.55f));
	}
}

void UWarSpells::Started(const FWarShot& Shot)
{
	if (!IsIce(Shot.Kind->Id) || (UWarSight::Hides(GetWorld(), Shot.From) && UWarSight::Hides(GetWorld(), Shot.To)))
	{
		return;
	}
	FPiece New;
	New.At = Shot.From;
	New.Size = ShardSize;
	New.Seed = FMath::FRand();
	int32 Index = INDEX_NONE, Mine = INDEX_NONE; // of his, the one that hangs where the shot begins
	for (int32 Each = 0; Each < Hanging.Num(); ++Each)
	{
		const auto Away = [&](int32 One) { return FVector::DistSquared(Pieces[Hanging[One].Index].At, Shot.From); };
		if (Hanging[Each].By == Shot.Shooter.Get() && (Mine == INDEX_NONE || Away(Each) < Away(Mine))) { Mine = Each; }
	}
	if (Mine != INDEX_NONE)
	{
		if (const FPiece& Was = Pieces[Hanging[Mine].Index]; Was.Born == Hanging[Mine].Born)
		{
			Index = Hanging[Mine].Index;
			New.At = Was.At;
			New.Size = Was.Size;
			New.Seed = Was.Seed;
		}
		Hanging.RemoveAtSwap(Mine);
	}
	const float Seconds = FMath::Max(Shot.Seconds, 0.05f);
	New.Way = (Shot.To - New.At) / Seconds;
	New.Aim = New.Way;
	New.Born = Now() + Shot.Wait;
	New.Stops = New.Gone = New.Born + Seconds;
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
	Effects->Puff(Mist(New.At, New.Way * 0.08f, 0.5f, 40.f, 95.f, 0.6f));
}

void UWarSpells::Ended(const FWarShot& Shot, const FVector& At)
{
	FThrown Thrown;
	if (!IsIce(Shot.Kind->Id) || !Flying.RemoveAndCopyValue(Shot.Id, Thrown))
	{
		return;
	}
	FVector Place = At;
	if (FPiece& Shard = Pieces[Thrown.Index]; Shard.Born == Thrown.Born)
	{
		Place = Shard.Place(Shard.Born + UWarShafts::SeenToStrike(Shot));
		Shard.Gone = Now();
		Write(Thrown.Index);
	}
	if (!UWarSight::Hides(GetWorld(), Place))
	{
		Shatter(Place, (Shot.To - Shot.From).GetSafeNormal2D(), 7);
	}
}

// Spells

void UWarSpells::Cast(const UWarBody& By, FName Spell, const FVector& At, float Radius)
{
	if (UWarSight::Hides(GetWorld(), By.Place()))
	{
		return; // what it does to those the player sees is shown at them
	}
	const FVector Hand = Staff(By);
	if (Spell == Heal || Spell == Cure)
	{
		Effects->Puff(Wisp(EWarMagic::White, Hand, FVector::ZeroVector, 0.5f, 60.f, 170.f, 0.9f));
		for (int32 Index = 0; Index < 14; ++Index)
		{
			Effects->Puff(Wisp(EWarMagic::White, Hand + FMath::VRand() * 12.f, FMath::VRand() * FMath::FRandRange(60.f, 200.f), FMath::FRandRange(0.4f, 0.8f), FMath::FRandRange(10.f, 22.f), 4.f, 0.8f));
		}
		Effects->Flash(Hand, 0.6f, 0.5f, Gold);
	}
	else if (Spell == Drain || Spell == HandOfIce)
	{
		const EWarMagic Colour = Spell == Drain ? EWarMagic::Black : EWarMagic::Blue;
		Effects->Puff(Wisp(Colour, Hand, FVector::ZeroVector, 0.45f, 60.f, 130.f, 0.85f));
		Effects->Flash(Hand, 0.5f, 0.45f, Spell == Drain ? Violet : Cold);
	}
	else if (Spell == Resist)
	{
		for (int32 Index = 0; Index < 16; ++Index)
		{
			Effects->Puff(Ember(Hand + FMath::VRand() * 14.f, FMath::VRand() * FMath::FRandRange(40.f, 190.f), FMath::FRandRange(0.5f, 1.f), FMath::FRandRange(5.f, 9.f)));
		}
		Effects->Flash(Hand, 0.6f, 0.4f, Warmth);
	}
	else if (Spell == Berserker)
	{
		for (int32 Index = 0; Index < 18; ++Index)
		{
			Effects->Puff(Ember(Hand + FMath::VRand() * 14.f, FMath::VRand() * FMath::FRandRange(40.f, 190.f), FMath::FRandRange(0.5f, 1.f), FMath::FRandRange(5.f, 10.f)));
		}
		Effects->Flash(Hand, 0.6f, 0.45f, Rage);
	}
	else if (Spell == Lightning)
	{
		// He calls it: small bolts run up from his staff.
		Effects->Puff(Wisp(EWarMagic::Blue, Hand, FVector::ZeroVector, 0.45f, 60.f, 150.f, 0.9f));
		for (int32 Index = 0; Index < 3; ++Index)
		{
			Effects->Bolt(Hand, Hand + Aside(90.f, FMath::FRandRange(190.f, 380.f)), 55.f, FMath::FRandRange(0.16f, 0.34f));
		}
		Effects->BlueSparks(Hand, 8, 220.f, 300.f, 4.5f);
		Effects->Flash(Hand, 0.45f, 0.7f, Cold);
	}
	else if (Spell == LightDarkness)
	{
		// The sky has turned already: pale gold for the day that comes, violet for the night.
		const UWarWeather* Sky = GetWorld()->GetSubsystem<UWarWeather>();
		const bool bNight = Sky && Sky->IsNight();
		const EWarMagic Colour = bNight ? EWarMagic::Black : EWarMagic::White;
		const FVector Foot = On(By, 0.f);
		const float Beside = Wide(By);
		Effects->Puff(Veil(bNight ? EWarGlow::Violet : EWarGlow::Gold, Foot, Beside * 3.f, 1100.f, 1.7f, 0.9f));
		Effects->Puff(Veil(EWarGlow::White, Foot, Beside * 1.5f, 1300.f, 1.3f, bNight ? 0.3f : 0.6f, 0.1f));
		for (int32 Index = 0; Index < 22; ++Index)
		{
			// They wind up round him into the sky.
			const float Turn = FMath::FRand() * UE_TWO_PI;
			Effects->Puff(Wisp(Colour, Foot + Round(Turn, Beside * FMath::FRandRange(0.7f, 1.6f), FMath::FRandRange(10.f, 120.f)), Round(Turn + UE_HALF_PI, 70.f, FMath::FRandRange(260.f, 620.f)),
				FMath::FRandRange(0.8f, 1.5f), FMath::FRandRange(9.f, 20.f), 3.f, 0.85f, FMath::FRandRange(0.f, 0.5f)));
		}
		Effects->Puff(Wisp(Colour, Hand, FVector::ZeroVector, 0.5f, 60.f, 190.f, 0.9f));
		Effects->Stain(EWarStain::GoldLight, Foot, Beside + 40.f, bNight ? 0.1f : 0.35f, 0.f, 1.7f);
		Effects->Flash(Hand, 1.2f, 0.7f, bNight ? Violet : Gold);
	}
	else if (Spell == Ring)
	{
		FFront New;
		New.At = At;
		New.Reach = Radius;
		New.Speed = FMath::Max(float(FWarCatalog::Get().Number(TEXT("spellcaster"), TEXT("ring-speed"))) * War::Cell, 1.f);
		New.Was = 30.f;
		New.Born = Now();
		for (int32 Index = 0; Index < FloorTurns * FloorRings; ++Index)
		{
			New.Floors.Add(Floor(At + Round(UE_TWO_PI * (Index % FloorTurns) / FloorTurns, Radius * (Index / FloorTurns + 1) / FloorRings)).Z);
		}
		Fronts.Add(New);
		const float Runs = Radius / New.Speed;
		Effects->Stain(EWarStain::Scorch, At, Radius * 0.95f, 0.45f, Runs, 14.f);
		Effects->Stain(EWarStain::Light, At, Radius * 1.25f, 0.9f, 0.f, Runs + 0.7f);
		Effects->Flash(At + FVector(0.f, 0.f, 140.f), Runs + 0.5f, 1.3f, Warmth);
	}
}

void UWarSpells::Touch(const UWarBody* By, FName Spell, UWarBody& Body)
{
	if (UWarSight::Hides(GetWorld(), Body.Place()))
	{
		return;
	}
	if (Spell == Ring)
	{
		Effects->Burn(Body, 1.3f);
		return;
	}
	if (Spell == Lightning)
	{
		Smite(Body);
		return;
	}
	if (Spell == Brewed || Spell == Alight)
	{
		Enrage(Body); // the embers stay as long as it lasts
		return;
	}
	FThread New;
	New.Spell = Spell;
	New.To = &Body;
	New.From = New.Last = By ? Staff(*By) : On(Body, 1.2f);
	const FVector Way = On(Body, 0.6f) - New.From;
	const float Far = float(Way.Size());
	New.Seconds = FMath::Clamp(Far / 2600.f, 0.12f, 0.6f);
	// Each on a bow of its own, up and to one side.
	New.Bend = FVector::CrossProduct(Way, FVector::UpVector).GetSafeNormal() * FMath::FRandRange(-0.22f, 0.22f) * Far + FVector(0.f, 0.f, 20.f + 0.07f * Far);
	New.Born = Now() + FMath::FRandRange(0.f, 0.12f);
	New.Turn = FMath::FRand() * UE_TWO_PI;
	Threads.Add(New);
}

bool UWarSpells::Fly(FThread& Each)
{
	const UWarBody* Body = Each.To.Get();
	if (!Body || !Body->IsOnMap())
	{
		return false;
	}
	const float Part = float(Now() - Each.Born) / Each.Seconds;
	if (Part <= 0.f)
	{
		return true;
	}
	const FVector Goal = On(*Body, 0.6f);
	const auto Along = [&](float T)
	{
		T = FMath::Clamp(Each.bBack ? 1.f - T : T, 0.f, 1.f);
		// It sways a little, as something light does in the air.
		const float Sway = FMath::Sin(T * 9.f + Each.Turn) * 20.f * FMath::Min(4.f * T * (1.f - T), 1.f);
		return FMath::Lerp(Each.From, Goal, T) + Each.Bend * (4.f * T * (1.f - T)) + FVector::CrossProduct(Goal - Each.From, FVector::UpVector).GetSafeNormal() * Sway;
	};
	const FVector At = Along(Part);
	const EWarGlow Colour = Each.bBack ? EWarGlow::Blue : Each.Spell == Drain ? EWarGlow::Violet : Each.Spell == Resist || Each.Spell == Berserker ? EWarGlow::Ember : Each.Spell == Cure ? EWarGlow::White : EWarGlow::Gold;
	const float Fades = Each.bBack ? FMath::Clamp((0.9f - Part) * 2.2f, 0.f, 1.f) : 1.f; // what is taken is lost on the way
	const float Began = FMath::Max(Part - float(GetWorld()->GetDeltaSeconds()) / Each.Seconds, 0.f);
	constexpr int32 Bits = 3; // so that a bow stays round at any frame rate
	for (int32 Index = 0; Index < Bits && Fades > 0.f; ++Index)
	{
		const FVector Goes = Along(FMath::Lerp(Began, Part, (Index + 1.f) / Bits));
		FWarPuff New;
		New.Kind = EWarPuff::Ribbon;
		New.At = Each.Last;
		New.Speed = Goes - Each.Last;
		New.Seconds = 0.32f;
		New.Size = 40.f;
		New.Grown = 14.f;
		New.Strength = float(Colour) + 0.85f * Fades;
		if (New.Speed.SizeSquared() > 1.f)
		{
			Effects->Puff(New);
			Each.Last = Goes;
		}
	}
	if (FMath::FRand() < 0.5f * Fades)
	{
		Effects->Puff(Each.Spell == Resist || Each.Spell == Berserker ? Ember(At, FMath::VRand() * 40.f, 0.6f, 6.f)
			: Wisp(Each.bBack ? EWarMagic::Blue : Each.Spell == Drain ? EWarMagic::Black : EWarMagic::White, At, FMath::VRand() * 40.f, 0.5f, 8.f, 3.f, 0.7f));
	}
	if (Part < 1.f)
	{
		return true;
	}
	if (!Each.bBack)
	{
		Arrive(Each, *Body);
	}
	return false;
}

void UWarSpells::Arrive(const FThread& Each, const UWarBody& Body)
{
	if (Each.Spell == Heal)
	{
		Mend(Body);
	}
	else if (Each.Spell == Cure)
	{
		Clean(Body);
	}
	else if (Each.Spell == Resist)
	{
		Warm(Body);
	}
	else if (Each.Spell == Berserker)
	{
		Enrage(Body);
	}
	else if (Each.Spell == Drain)
	{
		// The shadow takes hold of him, and his light is drawn out toward the mage.
		const FVector Foot = On(Body, 0.f);
		const float High = float(On(Body, 1.f).Z - Foot.Z);
		Effects->Puff(Veil(EWarGlow::Violet, Foot, Wide(Body) * 3.f, High * 1.3f, 0.8f, 0.9f));
		Effects->Puff(Veil(EWarGlow::Blue, Foot, Wide(Body) * 2.4f, High * 1.7f, 0.9f, 0.7f, 0.12f));
		for (int32 Index = 0; Index < 3; ++Index)
		{
			FThread Back = Each;
			Back.bBack = true;
			Back.Turn = Each.Turn + Index * 2.1f;
			Back.Last = On(Body, 0.6f);
			Back.Born = Now() + 0.12 + Index * 0.09;
			Back.Seconds = Each.Seconds * 1.7f + 0.15f;
			Back.Bend = Each.Bend.RotateAngleAxis((Index - 1) * 50.f, (Each.From - Back.Last).GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector)) * 0.8f;
			Coming.Add(Back);
		}
		Effects->Flash(On(Body), 0.6f, 0.45f, Violet);
	}
}

void UWarSpells::Mend(const UWarBody& Body)
{
	const FVector Foot = On(Body, 0.f);
	const float High = float(On(Body, 1.f).Z - Foot.Z), Beside = Wide(Body);
	Effects->Puff(Veil(EWarGlow::Gold, Foot, Beside * 3.4f, High * 1.75f, 1.5f, 0.95f));
	Effects->Puff(Veil(EWarGlow::White, Foot, Beside * 2.2f, High * 1.5f, 1.2f, 0.45f, 0.15f));
	for (int32 Index = 0; Index < 9; ++Index)
	{
		Effects->Puff(Wisp(EWarMagic::White, Foot + Aside(Beside * 1.2f, FMath::FRandRange(0.1f, 0.8f) * High), FVector(0.f, 0.f, FMath::FRandRange(110.f, 260.f)), FMath::FRandRange(0.7f, 1.3f),
			FMath::FRandRange(5.f, 9.f), 2.f, 0.8f, FMath::FRandRange(0.1f, 0.7f)));
	}
	Effects->Stain(EWarStain::GoldLight, Foot, Beside + 80.f, 0.5f, 0.f, 1.5f);
	Effects->Flash(On(Body), 1.f, 0.35f, Gold);
}

void UWarSpells::Clean(const UWarBody& Body)
{
	const FVector Foot = On(Body, 0.f);
	const float High = float(On(Body, 1.f).Z - Foot.Z), Beside = Wide(Body);
	// Rays out of the ground, and the shadow leaves him upwards.
	Effects->Puff(Veil(EWarGlow::White, Foot, Beside * 3.2f, High * 2.3f, 1.2f, 0.95f));
	Effects->Puff(Veil(EWarGlow::White, Foot, Beside * 2.4f, High * 2.7f, 1.1f, 0.6f, 0.2f));
	for (int32 Index = 0; Index < 9; ++Index)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Smoke;
		New.At = Foot + Aside(Beside * 0.7f, High * FMath::FRandRange(0.4f, 0.95f));
		New.Speed = Aside(60.f, FMath::FRandRange(190.f, 380.f));
		New.Seconds = FMath::FRandRange(0.8f, 1.3f);
		New.Size = 30.f;
		New.Grown = FMath::FRandRange(80.f, 130.f);
		New.Strength = 0.75f;
		New.Age = -FMath::FRandRange(0.f, 0.3f);
		Effects->Puff(New);
	}
	Effects->Stain(EWarStain::GoldLight, Foot, Beside + 60.f, 0.35f, 0.f, 1.1f);
	Effects->Flash(On(Body), 0.8f, 0.35f, FLinearColor(1.f, 0.94f, 0.8f));
}

void UWarSpells::Warm(const UWarBody& Body)
{
	const FVector Foot = On(Body, 0.f);
	const float High = float(On(Body, 1.f).Z - Foot.Z), Beside = Wide(Body);
	Effects->Puff(Veil(EWarGlow::Ember, Foot, Beside * 3.2f, High * 1.35f, 1.4f, 0.95f));
	for (int32 Index = 0; Index < 22; ++Index)
	{
		Effects->Puff(Ember(Foot + Round(FMath::FRand() * UE_TWO_PI, Beside * FMath::FRandRange(0.9f, 1.4f), High * FMath::FRandRange(0.f, 0.6f)), Aside(30.f, FMath::FRandRange(60.f, 190.f)),
			FMath::FRandRange(0.6f, 1.3f), FMath::FRandRange(4.f, 8.f), FMath::FRandRange(0.f, 0.6f)));
	}
	Effects->Stain(EWarStain::Light, Foot, Beside + 110.f, 0.7f, 0.f, 1.2f);
	Keep(Body, false);
}

void UWarSpells::Keep(const UWarBody& Body, bool bRage)
{
	if (!Wards.ContainsByPredicate([&](const FWard& Each) { return Each.Body == &Body && Each.bRage == bRage; }))
	{
		Wards.Add({&Body, FMath::FRand(), bRage});
	}
}

void UWarSpells::Enrage(const UWarBody& Body)
{
	// As in WBC2 (EZ30): a column of embers goes up round him, faster than those that keep the fire off.
	const FVector Foot = On(Body, 0.f);
	const float High = float(On(Body, 1.f).Z - Foot.Z), Beside = Wide(Body);
	Effects->Puff(Veil(EWarGlow::Ember, Foot, Beside * 2.6f, High * 1.9f, 1.f, 0.95f));
	for (int32 Index = 0; Index < 26; ++Index)
	{
		Effects->Puff(Ember(Foot + Round(FMath::FRand() * UE_TWO_PI, Beside * FMath::FRandRange(0.5f, 1.2f), High * FMath::FRandRange(0.f, 0.5f)), Aside(45.f, FMath::FRandRange(170.f, 420.f)),
			FMath::FRandRange(0.5f, 1.1f), FMath::FRandRange(4.f, 9.f), FMath::FRandRange(0.f, 0.45f)));
	}
	Effects->Stain(EWarStain::Light, Foot, Beside + 80.f, 0.7f, 0.f, 1.f);
	Effects->Flash(On(Body), 0.7f, 0.5f, Rage);
	Keep(Body, true);
}

void UWarSpells::Smite(const UWarBody& Body)
{
	const FVector Heart = On(Body, 0.55f), Foot = On(Body, 0.f), Cloud = Heart + Aside(260.f, 1500.f);
	// Bent once on its way, with two arms that lead nowhere.
	const FVector Bend = FMath::Lerp(Cloud, Heart, 0.55f) + Aside(110.f, 0.f);
	Effects->Bolt(Cloud, Bend, 120.f, 0.30f, 1.4f);
	Effects->Bolt(Bend, Heart, 120.f, 0.34f, 1.6f);
	for (int32 Index = 0; Index < 2; ++Index)
	{
		Effects->Bolt(Bend, Bend + Aside(300.f, -FMath::FRandRange(120.f, 420.f)), 60.f, FMath::FRandRange(0.14f, 0.24f));
		Effects->Bolt(Heart, Foot + Round(FMath::FRand() * UE_TWO_PI, FMath::FRandRange(90.f, 170.f), 10.f), 50.f, FMath::FRandRange(0.16f, 0.32f));
	}
	FWarPuff New;
	New.Kind = EWarPuff::Glow;
	New.At = Heart;
	New.Seconds = 0.28f;
	New.Size = 120.f;
	New.Grown = 260.f;
	New.Strength = 1.2f;
	Effects->Puff(New);
	Effects->BlueSparks(Heart, 10, 330.f, 420.f, 5.f);
	Effects->Stain(EWarStain::Scorch, Foot, Wide(Body) + 25.f, 0.6f, 0.f, 12.f);
	Effects->Stain(EWarStain::BlueLight, Foot, Wide(Body) + 190.f, 0.9f, 0.f, 0.45f);
	Effects->Flash(Heart, 0.4f, 0.7f, Cold);
}

bool UWarSpells::Roll(FFront& Each)
{
	const float Far = FMath::Min(Each.Speed * float(Now() - Each.Born), Each.Reach);
	const auto Ground = [&](float Turn, float Radius)
	{
		// Between the places that were measured when it began.
		const float Step = FMath::Fmod(Turn / UE_TWO_PI * FloorTurns, float(FloorTurns)), Out = Radius / Each.Reach * FloorRings;
		const int32 A = FMath::FloorToInt32(Step) % FloorTurns, B = (A + 1) % FloorTurns, Upper = FMath::Clamp(FMath::CeilToInt32(Out), 1, FloorRings);
		const auto At = [&](int32 One) { return Upper > 1 ? FMath::Lerp(Each.Floors[(Upper - 2) * FloorTurns + One], Each.Floors[(Upper - 1) * FloorTurns + One], Out - (Upper - 1)) : FMath::Lerp(float(Each.At.Z), Each.Floors[One], Out); };
		return FMath::Lerp(At(A), At(B), Step - FMath::FloorToFloat(Step));
	};
	Each.Owed += UE_PI * (FMath::Square(Far) - FMath::Square(Each.Was)) / FMath::Square(FireGap);
	for (; Each.Owed >= 1.f; Each.Owed -= 1.f)
	{
		const float Turn = FMath::FRand() * UE_TWO_PI, Radius = FMath::Sqrt(FMath::Lerp(FMath::Square(Each.Was), FMath::Square(Far), FMath::FRand()));
		const FVector Out = Round(Turn, 1.f);
		const float Dies = FMath::GetMappedRangeValueClamped(FVector2f(0.f, Each.Reach), FVector2f(1.f, 0.8f), Radius); // it spends itself
		FWarPuff New;
		New.At = Each.At + Out * Radius;
		New.At.Z = Ground(Turn, Radius) + 5.f;
		const float What = FMath::FRand();
		if (What < 0.86f)
		{
			New.Kind = EWarPuff::Lick;
			New.Speed = Out * Each.Speed * FMath::FRandRange(0.08f, 0.22f);
			New.Seconds = FMath::FRandRange(0.4f, 0.75f);
			New.Size = New.Grown = FMath::FRandRange(110.f, 185.f) * Dies;
			New.Strength = FMath::FRandRange(0.8f, 1.f);
		}
		else if (What < 0.93f)
		{
			New.Kind = EWarPuff::Smoke;
			New.At.Z += 40.f;
			New.Speed = Out * 90.f + FVector(0.f, 0.f, FMath::FRandRange(90.f, 170.f));
			New.Seconds = FMath::FRandRange(1.1f, 1.9f);
			New.Size = 60.f;
			New.Grown = 190.f;
			New.Strength = 0.32f;
		}
		else
		{
			New = Ember(New.At + FVector(0.f, 0.f, 40.f), Out * FMath::FRandRange(80.f, 320.f) + FVector(0.f, 0.f, FMath::FRandRange(120.f, 360.f)), FMath::FRandRange(0.6f, 1.2f), FMath::FRandRange(5.f, 10.f));
			New.Falls = 260.f;
		}
		Effects->Puff(New);
	}
	Each.Was = Far;
	return Far < Each.Reach;
}

void UWarSpells::Tick(float DeltaTime)
{
	WAR_TIME(Spells);
	Super::Tick(DeltaTime);
	if (!Missiles || GetWorld()->IsPaused())
	{
		return;
	}
	Threads.RemoveAll([this](FThread& Each) { return !Fly(Each); });
	Threads.Append(MoveTemp(Coming));
	Coming.Reset();
	Fronts.RemoveAll([this](FFront& Each) { return !Roll(Each); });
	Wards.RemoveAll([&](FWard& Each)
	{
		const UWarBody* Body = Each.Body.Get();
		if (!Body || !Body->IsAlive() || !(Each.bRage ? Combat->Berserk(*Body) || Combat->Drunk(*Body) || Combat->Alight(*Body) : Combat->Fireproof(*Body)))
		{
			return true;
		}
		Each.Owed += FMath::Min(DeltaTime, 0.1f) * 3.f;
		for (; Each.Owed >= 1.f; Each.Owed -= 1.f)
		{
			if (Body->IsOnMap())
			{
				Effects->Puff(Ember(On(*Body, FMath::FRandRange(0.05f, 0.7f)) + Round(FMath::FRand() * UE_TWO_PI, Wide(*Body) * 0.95f), Aside(18.f, FMath::FRandRange(25.f, 60.f)), FMath::FRandRange(0.8f, 1.4f), FMath::FRandRange(4.f, 7.f)));
			}
		}
		return false;
	});
	for (int32 Index = Hanging.Num() - 1; Index >= 0; --Index)
	{
		const FHeld One = Hanging[Index];
		if (Now() < One.Due + Patience)
		{
			continue;
		}
		Hanging.RemoveAtSwap(Index);
		if (Pieces[One.Index].Born == One.Born)
		{
			// He fell, or there is nobody left: it breaks where it hangs.
			Pieces[One.Index].Gone = Now();
			Write(One.Index);
			Shatter(Pieces[One.Index].At, FVector::ZeroVector, 3);
		}
	}
	for (TPair<uint32, FThrown>& Each : Flying)
	{
		const FPiece& Shard = Pieces[Each.Value.Index];
		if (Shard.Born != Each.Value.Born || Now() < Shard.Born)
		{
			continue;
		}
		for (Each.Value.Owed += FMath::Min(DeltaTime, 0.1f) * 110.f; Each.Value.Owed >= 1.f; Each.Value.Owed -= 1.f)
		{
			Effects->Puff(Mist(Shard.Place(Now() - FMath::FRand() * DeltaTime) + FMath::VRand() * 6.f, Shard.Way * 0.06f + FMath::VRand() * 14.f, FMath::FRandRange(0.3f, 0.6f), 26.f, 58.f, 0.3f));
		}
	}
}
