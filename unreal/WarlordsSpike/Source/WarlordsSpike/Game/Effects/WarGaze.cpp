#include "Game/Effects/WarGaze.h"

#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Effects/WarShafts.h"
#include "Game/Effects/WarStones.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "Game/WarTiming.h"
#include "Game/WarUnit.h"
#include "GameFramework/Character.h"

namespace
{
	constexpr float Flares = 0.5f;    // seconds the eyes shine before the shot
	constexpr float Thrusts = 0.13f;  // seconds the head needs from drawn back to thrown forward
	constexpr float Beats = 30.f;     // times a second the streak is drawn anew; each lives for some of them
	constexpr float Lingers = 0.14f;  // seconds it stands after it struck

	const FWarGazer* Gazer(const UWarEffects& Effects, const FWarShot& Shot)
	{
		return Shot.By.Sheet && Shot.Kind->Id == TEXT("magic") ? Effects.GazerOf(Shot.By.Sheet->Id) : nullptr;
	}
}

void UWarGaze::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Combat = Collection.InitializeDependency<UWarCombat>();
	Missiles = Collection.InitializeDependency<UWarMissiles>();
	Effects = Collection.InitializeDependency<UWarEffects>();
	Stones = Collection.InitializeDependency<UWarStones>();
	if (!Combat || !Missiles || !Effects || !Stones)
	{
		return;
	}
	Combat->OnWindUp.AddUObject(this, &UWarGaze::WindUp);
	Missiles->OnStart.AddUObject(this, &UWarGaze::Started);
	Missiles->OnEnd.AddUObject(this, &UWarGaze::Ended);
}

bool UWarGaze::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarGaze::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarGaze, STATGROUP_Tickables);
}

double UWarGaze::Now() const
{
	return GetWorld()->GetTimeSeconds(); // the clock of the materials
}

void UWarGaze::WindUp(const UWarBody& By, const UWarBody& Target, float Seconds)
{
	const FWarFighter Self = Combat->Fighter(By);
	if (Self.Range <= 0 || !Self.Arms || !Self.Sheet || !Effects->GazerOf(Self.Sheet->Id))
	{
		return;
	}
	Eyes.RemoveAll([&](const FEyes& Each) { return Each.By == &By; });
	const FVector2f Thrown = Self.Arms->Leaves;
	Eyes.Add({&By, Now() + Seconds, Thrown.IsZero() ? Effects->GazerOf(Self.Sheet->Id)->Drawn : Thrown});
}

void UWarGaze::Flare(const FVector& Middle, const FVector& Way, float Aside, float Strength, float Size)
{
	const FVector Side = FVector::CrossProduct(FVector::UpVector, Way).GetSafeNormal() * Aside;
	for (const float Turn : {-1.f, 1.f})
	{
		FWarPuff New;
		New.Kind = EWarPuff::Magic;
		New.At = Middle + Side * Turn;
		New.Seconds = 0.16f;
		New.Size = 62.f * Size;
		New.Grown = 74.f * Size;
		New.Strength = float(EWarMagic::Red) + FMath::Clamp(Strength, 0.02f, 0.97f);
		Effects->Puff(New);
	}
}

void UWarGaze::Started(const FWarShot& Shot)
{
	const FWarGazer* Look = Gazer(*Effects, Shot);
	if (!Look)
	{
		return;
	}
	Eyes.RemoveAll([&](const FEyes& Each) { return Each.By == Shot.Shooter.Get(); });
	if (UWarSight::Hides(GetWorld(), Shot.From) && UWarSight::Hides(GetWorld(), Shot.To))
	{
		return;
	}
	Looks.Add({Shot.Id, Shot.From, Shot.From, 0.0, Look->Size, Look->Aside});
	Effects->Flash(Shot.From + FVector(0.f, 0.f, 30.f), 0.35f, 0.35f * Look->Size, FLinearColor(1.f, 0.08f, 0.04f));
}

void UWarGaze::Ended(const FWarShot& Shot, const FVector& At)
{
	const FWarGazer* Look = Gazer(*Effects, Shot);
	if (!Look)
	{
		return;
	}
	if (FLook* Mine = Looks.FindByPredicate([&](const FLook& Each) { return Each.Shot == Shot.Id; }))
	{
		Mine->Front = At;
		Mine->Ends = Now() + Lingers;
	}
	if (UWarSight::Hides(GetWorld(), At))
	{
		return;
	}
	const FVector Way = (Shot.To - Shot.From).GetSafeNormal();
	Effects->Flare(At - Way * 12.f, EWarMagic::Pale, 0.62f * Look->Size);
	Stones->Chip(At - Way * 10.f, -Way * 0.5f, 0.38f * Look->Size);
	for (int32 Index = 0; Index < 7; ++Index)
	{
		FWarPuff Dust;
		Dust.Kind = EWarPuff::Dust;
		Dust.At = At + FMath::VRand() * 18.f;
		Dust.Speed = FMath::VRand() * FMath::FRandRange(40.f, 150.f) * Look->Size;
		Dust.Seconds = FMath::FRandRange(0.4f, 0.9f);
		Dust.Size = 26.f * Look->Size;
		Dust.Grown = FMath::FRandRange(60.f, 105.f) * Look->Size;
		Dust.Strength = 0.5f;
		Effects->Puff(Dust);
	}
}

void UWarGaze::Tick(float DeltaTime)
{
	WAR_TIME(Effects);
	Super::Tick(DeltaTime);
	if (!Effects || GetWorld()->IsPaused())
	{
		return;
	}
	const auto Due = [&](float& Owed) { Owed += Beats * FMath::Min(DeltaTime, 0.1f); const int32 Count = FMath::FloorToInt32(Owed); Owed -= Count; return FMath::Min(Count, 1); };
	for (int32 Index = Eyes.Num() - 1; Index >= 0; --Index)
	{
		FEyes& Each = Eyes[Index];
		const UWarBody* By = Each.By.Get();
		const FWarGazer* Look = By && By->IsAlive() && By->Sheet() ? Effects->GazerOf(By->Sheet()->Id) : nullptr;
		const float Left = float(Each.Due - Now());
		if (!Look || Left < -0.2f)
		{
			Eyes.RemoveAtSwap(Index); // it was called away
			continue;
		}
		if (Left > Flares || Due(Each.Owed) == 0 || UWarSight::Hides(GetWorld(), By->Place()))
		{
			continue;
		}
		const ACharacter* Figure = Cast<ACharacter>(By->GetOwner());
		const float Under = Figure ? Figure->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 0.f;
		const FVector2f Head = FMath::Lerp(Each.Thrown, Look->Drawn, FMath::Clamp(Left / Thrusts, 0.f, 1.f));
		const FVector Way = By->GetOwner()->GetActorForwardVector();
		Flare(By->Place() + Way * Head.X + FVector(0.f, 0.f, Head.Y - Under), Way, Look->Aside, 1.f - 0.75f * FMath::Clamp(Left / Flares, 0.f, 1.f), Look->Size);
	}
	for (const FWarShot& Shot : Missiles->InTheAir())
	{
		if (FLook* Mine = Shot.Wait > 0.f ? nullptr : Looks.FindByPredicate([&](const FLook& Each) { return Each.Shot == Shot.Id; }))
		{
			Mine->Front = Shot.At(Shot.Seen);
			Mine->Ends = Now() + Lingers;
		}
	}
	for (int32 Index = Looks.Num() - 1; Index >= 0; --Index)
	{
		FLook& Each = Looks[Index];
		if (Each.Ends > 0.0 && Now() >= Each.Ends)
		{
			Looks.RemoveAtSwap(Index);
			continue;
		}
		const FVector Way = Each.Front - Each.From;
		const float Length = Way.Size();
		if (Length < 20.f || Due(Each.Owed) == 0)
		{
			continue;
		}
		const FVector Ahead = Way / Length, Side = FVector::CrossProduct(FVector::UpVector, Ahead).GetSafeNormal() * Each.Aside;
		const auto Thread = [&](const FVector& From, const FVector& To, float Wide, EWarGlow Colour, float Strength)
		{
			FWarPuff New;
			New.Kind = EWarPuff::Ribbon;
			New.At = From;
			New.Speed = To - From;
			New.Seconds = 0.12f;
			New.Size = Wide;
			New.Grown = Wide * 0.8f;
			New.Strength = float(Colour) + Strength;
			Effects->Puff(New);
		};
		// From both eyes into one: a bright core in a wider, faint light.
		const FVector Meets = Each.From + Ahead * FMath::Min(Length, 230.f * Each.Size);
		for (const float Turn : {-1.f, 1.f})
		{
			const FVector Eye = Each.From + Side * Turn;
			Thread(Eye, Meets, 26.f * Each.Size, EWarGlow::White, 0.7f);
			Thread(Eye, Eye + (Meets - Eye) * 0.45f, 34.f * Each.Size, EWarGlow::Red, 0.9f);
		}
		Thread(Meets, Each.Front, 44.f * Each.Size, EWarGlow::White, 0.95f);
		Thread(Meets, Each.Front, 100.f * Each.Size, EWarGlow::White, 0.35f);
		Flare(Each.From, Ahead, Each.Aside, 0.95f, Each.Size);
		for (int32 Count = FMath::CeilToInt32(Length / 170.f); Count > 0; --Count)
		{
			// Stone dust that drifts out of it, and grains that shine in its light.
			FWarPuff New;
			const bool bGrain = Count % 2 == 0;
			New.Kind = bGrain ? EWarPuff::Magic : EWarPuff::Dust;
			New.At = Each.From + Way * FMath::FRandRange(0.12f, 1.f) + FMath::VRand() * 14.f * Each.Size;
			New.Speed = FMath::VRand() * FMath::FRandRange(20.f, 70.f) + Ahead * 90.f;
			New.Falls = bGrain ? 120.f : 0.f;
			New.Seconds = FMath::FRandRange(0.3f, 0.7f);
			New.Size = bGrain ? 9.f : 16.f * Each.Size;
			New.Grown = bGrain ? 4.f : 52.f * Each.Size;
			New.Strength = bGrain ? float(EWarMagic::Pale) + 0.8f : 0.3f;
			Effects->Puff(New);
		}
	}
}
