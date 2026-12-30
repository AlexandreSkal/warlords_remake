#include "Game/Combat/WarMissiles.h"

#include "Game/WarTiming.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Effects/WarBoulders.h"
#include "Game/Effects/WarShafts.h"
#include "Game/Effects/WarStones.h"
#include "Game/Effects/WarThrown.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarBody.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarStandIn.h"
#include "Game/WarUnit.h"

namespace
{
	bool IsWalkway(const UWarBody& Body)
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
		return Building && Building->Plan().Walkway > 0.f;
	}
}

FVector FWarShot::At(float Time) const
{
	const float Part = Seconds > 0.f ? FMath::Clamp(Time / Seconds, 0.f, 1.f) : 1.f;
	const float Top = Kind->Arc * FVector::Dist2D(From, To);
	return FMath::Lerp(From, To, Part) + FVector(0.f, 0.f, 4.f * Top * Part * (1.f - Part));
}

void UWarMissiles::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	Combat = Collection.InitializeDependency<UWarCombat>();
	if (!Match || !Combat)
	{
		return;
	}
	const FWarCatalog& Values = FWarCatalog::Get();
	StrayLanding = Values.Number(TEXT("missile-flight"), TEXT("landing-reach"));
	Near = Values.Number(TEXT("splash-damage"), TEXT("radius")) * War::Cell;
	Far = Values.Number(TEXT("splash-damage"), TEXT("far-radius")) * War::Cell;
	NearShare = Values.Number(TEXT("splash-damage"), TEXT("near-share"));
	FarShare = Values.Number(TEXT("splash-damage"), TEXT("far-share"));
	Match->On(EWarPhase::Combat).AddUObject(this, &UWarMissiles::Step);
}

bool UWarMissiles::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarMissiles::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarMissiles, STATGROUP_Tickables);
}

void UWarMissiles::Launch(FWarShot Shot)
{
	Shot.Seconds = FVector::Dist2D(Shot.From, Shot.To) / FMath::Max(Shot.Kind->Speed, 1.f);
	Shot.Id = ++LastId;
	OnStart.Broadcast(Shot);
	Shots.Add(MoveTemp(Shot));
}

bool UWarMissiles::MayHit(const FWarShot& Shot, const UWarBody& Body) const
{
	const bool bEnemy = Body.GetSide() != Shot.Side && Body.GetSide() != War::Neutral && Shot.Side != War::Neutral;
	return Body.IsAlive() && Body.IsOnMap() && (bEnemy || (&Body == Shot.Meant && Body.GetSide() != Shot.Side)) && !Shot.Struck.Contains(&Body)
		&& WarRules::CanStrike(Shot.By, Combat->Fighter(Body));
}

void UWarMissiles::Strike(FWarShot& Shot, UWarBody& Body, float Share)
{
	Shot.Struck.Add(&Body);
	OnStruck.Broadcast(Shot, Body);
	const FWarFighter Against = Combat->Fighter(Body);
	const int32 Damage = Shot.Damage > 0 ? WarRules::Through(Shot.Damage, Against.Armor[int32(Shot.By.DamageType)]) : WarRules::ShotDamage(Shot.By, Against);
	if (Damage > 0)
	{
		Body.Hurt(FMath::Max(FMath::FloorToInt32(Damage * Share + UE_KINDA_SMALL_NUMBER), 1), Shot.Shooter.Get());
		Combat->Follow(Shot.By, Shot.Side, Body);
	}
}

void UWarMissiles::Burst(FWarShot& Shot, const FVector& At)
{
	TArray<UWarBody*> Around;
	const bool bBreath = Shot.Kind->Around > 0;
	Combat->Near(At, bBreath ? Near : Far, [&](UWarBody& Body) { if (MayHit(Shot, Body)) { Around.Add(&Body); } });
	if (bBreath)
	{
		Around.StableSort([&](const UWarBody& A, const UWarBody& B) { return A.DistanceTo(At) < B.DistanceTo(At); });
		Around.SetNum(FMath::Min(Around.Num(), Shot.Kind->Around));
	}
	for (UWarBody* Body : Around)
	{
		Strike(Shot, *Body, Body->DistanceTo(At) <= Near ? NearShare : FarShare);
	}
}

bool UWarMissiles::Fly(FWarShot& Shot, const FVector& Start, const FVector& End)
{
	const FVector Way = End - Start;
	const FVector2D Way2D(Way);
	const double Length = FMath::Max(Way2D.SizeSquared(), 1.0);
	TArray<TPair<double, UWarBody*>> Met;
	// Meant for one on a wall it comes from above, over the edge of that wall.
	const UWarUnit* Up = Cast<UWarUnit>(Shot.Meant.Get());
	const bool bOver = Up && Up->Upon();
	Combat->Near((Start + End) / 2.0, FMath::Sqrt(Length) / 2.0, [&](UWarBody& Body)
	{
		const double Part = FMath::Clamp((FVector2D(Body.Place() - Start) | Way2D) / Length, 0.0, 1.0);
		const FVector Point = Start + Way * Part;
		// Low enough to touch it. A missile that flies through skims the ground all the way.
		if (bOver && Body.GetSide() == Up->GetSide() && IsWalkway(Body))
		{
			return;
		}
		if (Body.DistanceTo(Point) <= 0.f && (Shot.Kind->bPierces || Point.Z <= Combat->TopOf(Body)) && MayHit(Shot, Body))
		{
			Met.Emplace(Part, &Body);
		}
	});
	Met.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
	for (const TPair<double, UWarBody*>& Each : Met)
	{
		Strike(Shot, *Each.Value);
		if (!Shot.Kind->bPierces)
		{
			if (Shot.Kind->bBursts || Shot.Kind->Around > 0)
			{
				Burst(Shot, Start + Way * Each.Key);
			}
			return true;
		}
	}
	return false;
}

void UWarMissiles::Blast(const FWarShot& Shot)
{
	TArray<UWarBody*> Around;
	Combat->Near(Shot.To, Shot.BlastRadius, [&](UWarBody& Body) { Around.Add(&Body); });
	for (UWarBody* Body : Around)
	{
		// Nobody is a killer of his own side.
		UWarBody* By = Shot.Shooter.IsValid() && Shot.Shooter->IsEnemyOf(*Body) ? Shot.Shooter.Get() : nullptr;
		Body->Hurt(WarRules::Through(Shot.BlastDamage, Combat->Fighter(*Body).Armor[int32(Shot.By.DamageType)]), By);
	}
}

void UWarMissiles::Land(FWarShot& Shot)
{
	if (Shot.Kind->bPierces)
	{
		return;
	}
	Shot.bLanded = true;
	UWarBody* Hit = nullptr;
	float Best = StrayLanding;
	Combat->Near(Shot.To, StrayLanding, [&](UWarBody& Body)
	{
		if (Body.DistanceTo(Shot.To) <= Best && MayHit(Shot, Body))
		{
			Best = Body.DistanceTo(Shot.To);
			Hit = &Body;
		}
	});
	if (Hit)
	{
		Strike(Shot, *Hit);
	}
	else if (Shot.By.Arms && Shot.By.Arms->RiderOneIn > 0 && Shot.Side != War::Neutral && Match->Dice.RandRange(1, Shot.By.Arms->RiderOneIn) == 1)
	{
		bool bFree = true;
		Combat->Near(Shot.To, StrayLanding, [&](UWarBody&) { bFree = false; });
		if (bFree)
		{
			Shot.bRiderLives = true;
			Match->SpawnUnit(Shot.By.Arms->Rider, Shot.Side, Shot.To, (Shot.To - Shot.From).Rotation().Yaw);
		}
	}
	if (Shot.Kind->bBursts || Shot.Kind->Around > 0)
	{
		Burst(Shot, Shot.To);
	}
}

void UWarMissiles::Step(float Seconds)
{
	WAR_TIME(Missiles);
	// A death may launch more; those begin in the next step.
	TArray<FWarShot> Now = MoveTemp(Shots);
	Shots.Reset();
	for (int32 Index = 0; Index < Now.Num(); ++Index)
	{
		FWarShot& Shot = Now[Index];
		const float Moves = Seconds - FMath::Min(Shot.Wait, Seconds);
		Shot.Wait = FMath::Max(Shot.Wait - Seconds, 0.f);
		const FVector Start = Shot.At(Shot.Flown);
		Shot.Flown += Moves;
		bool bOver = Shot.Flown >= Shot.Seconds;
		if (Shot.BlastDamage > 0)
		{
			if (bOver)
			{
				Blast(Shot);
			}
		}
		else if (!Shot.bHarmless)
		{
			if (Fly(Shot, Start, Shot.At(Shot.Flown)))
			{
				bOver = true;
			}
			else if (bOver)
			{
				Land(Shot);
			}
		}
		if (bOver)
		{
			OnEnd.Broadcast(Shot, Shot.At(Shot.Flown));
		}
		else
		{
			Shots.Add(MoveTemp(Shot));
		}
	}
}

UInstancedStaticMeshComponent* UWarMissiles::Look(FName Kind)
{
	if (const TObjectPtr<UInstancedStaticMeshComponent>* Made = Looks.Find(Kind))
	{
		return *Made;
	}
	if (!Host)
	{
		Host = GetWorld()->SpawnActor<AActor>();
	}
	UInstancedStaticMeshComponent* Part = NewObject<UInstancedStaticMeshComponent>(Host);
	Part->SetStaticMesh(WarStandIn::Shape(TEXT("Sphere")));
	Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Part->SetCastShadow(false);
	Part->RegisterComponent();
	WarStandIn::Paint(*Part, Kind == TEXT("fire") ? FLinearColor(1.f, 0.25f, 0.02f) : FLinearColor(0.2f, 0.19f, 0.18f));
	return Looks.Add(Kind, Part);
}

void UWarMissiles::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	// The rules jump from step to step; between two of them it is drawn on its way.
	TMap<FName, TArray<FTransform>> Places;
	const UWarBoulders* Boulders = GetWorld()->GetSubsystem<UWarBoulders>();
	const UWarThrown* Thrown = GetWorld()->GetSubsystem<UWarThrown>();
	for (FWarShot& Shot : Shots)
	{
		if (Shot.Wait > 0.f)
		{
			continue;
		}
		Shot.Seen = FMath::Clamp(Shot.Seen + DeltaTime, Shot.Flown, Shot.Flown + War::StepSeconds);
		static const TSet<FName> Drawn = {TEXT("fire"), TEXT("magic"), TEXT("breath"), TEXT("lightning"), TEXT("lightning-ball"), TEXT("ice")};
		if (Drawn.Contains(Shot.Kind->Id) || UWarShafts::IsShaft(Shot.Kind->Id) || UWarStones::IsStone(Shot.Kind->Id) || (Boulders && Boulders->Draws(Shot)) || (Thrown && Thrown->IsThrown(Shot.Kind->Id)))
		{
			continue; // by UWarEffects, as flames, magic and lightning, and by UWarShafts, UWarStones, UWarBoulders, UWarThrown and UWarSpells
		}
		const FVector At = Shot.At(Shot.Seen);
		if (UWarSight::Hides(GetWorld(), At))
		{
			continue;
		}
		const FVector Way = Shot.At(Shot.Seen + 0.01f) - Shot.At(Shot.Seen - 0.01f);
		const FName Kind = Shot.Kind->Id;
		Places.FindOrAdd(Kind).Emplace(Way.Rotation(), At, FVector(Shot.Kind->bBursts ? 0.5f : 0.3f));
	}
	for (const TPair<FName, TArray<FTransform>>& Each : Places)
	{
		Look(Each.Key);
	}
	for (const TPair<FName, TObjectPtr<UInstancedStaticMeshComponent>>& Each : Looks)
	{
		TArray<FTransform> Now = Places.FindRef(Each.Key);
		const int32 Had = Each.Value->GetInstanceCount();
		if (Now.IsEmpty() && Had == 0)
		{
			continue;
		}
		if (Now.IsEmpty())
		{
			Each.Value->ClearInstances();
			continue;
		}
		if (Now.Num() > Had)
		{
			TArray<FTransform> More(Now.GetData() + Had, Now.Num() - Had);
			Each.Value->AddInstances(More, false, true);
		}
		while (Now.Num() < Had)
		{
			Now.Emplace(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector); // kept for the next one
		}
		Each.Value->BatchUpdateInstancesTransforms(0, Now, true, true, true);
	}
}
