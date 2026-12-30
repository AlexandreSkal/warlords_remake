#include "Game/Effects/WarShafts.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarTiming.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	constexpr int32 MostFlying = 512;   // of one shape
	constexpr int32 HeldNumbers = 5;    // as M_FxShaft reads them
	constexpr int32 FlyingNumbers = 15; // as M_FxFlight reads them
	constexpr float Steepest = 0.45f;   // how far down one points at least where it sticks: a flat one looks as if dropped
	const FTransform Nowhere(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector);
}

bool UWarShafts::IsShaft(FName MissileKind)
{
	return MissileKind == TEXT("arrow") || MissileKind == TEXT("bolt");
}

void UWarShafts::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	Missiles = Collection.InitializeDependency<UWarMissiles>();
	Effects = Collection.InitializeDependency<UWarEffects>();
	const FString File = FPaths::ProjectDir() / TEXT("../../content/effects/settings.json");
	FString Text;
	TSharedPtr<FJsonObject> Json;
	const TSharedPtr<FJsonObject>* Own = nullptr;
	if (!Match || !Missiles || !Effects || !FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json)
		|| !Json->TryGetObjectField(TEXT("shafts"), Own))
	{
		UE_LOG(LogWar, Error, TEXT("no arrows to see: no shafts in %s"), *File);
		return;
	}
	MostStuck = (*Own)->GetIntegerField(TEXT("most"));
	StuckSeconds = (*Own)->GetNumberField(TEXT("seconds"));
	const auto Looks = [&](const TCHAR* Field, TMap<FName, FLook>& Into)
	{
		for (const auto& Each : (*Own)->GetObjectField(Field)->Values)
		{
			const TSharedPtr<FJsonObject> Look = Each.Value->AsObject();
			Into.Add(FName(*FString(Each.Key)), {FName(*Look->GetStringField(TEXT("mesh"))), float(Look->GetNumberField(TEXT("length")))});
		}
	};
	Looks(TEXT("kinds"), LookOfKind);
	Looks(TEXT("shooters"), LookOfShooter);
	Missiles->OnEnd.AddUObject(this, &UWarShafts::Ended);
	Match->OnDeath.AddUObject(this, &UWarShafts::Died);
}

void UWarShafts::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	for (const TMap<FName, FLook>* Looks : {&LookOfKind, &LookOfShooter})
	{
		for (const TPair<FName, FLook>& Each : *Looks) { Quiver(Each.Value.Mesh); }
	}
}

bool UWarShafts::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarShafts::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarShafts, STATGROUP_Tickables);
}

const UWarShafts::FLook& UWarShafts::LookOf(const FWarShot& Shot) const
{
	static const FLook Plain{TEXT("SM_FxArrow"), 95.f};
	const FLook* Own = Shot.By.Sheet ? LookOfShooter.Find(Shot.By.Sheet->Id) : nullptr;
	const FLook* Usual = Own ? Own : LookOfKind.Find(Shot.Kind->Id);
	return Usual ? *Usual : Plain;
}

float UWarShafts::LengthOf(const FWarShot& Shot) const
{
	return LookOf(Shot).Length;
}

UInstancedStaticMeshComponent* UWarShafts::Pool(FName Mesh, const TCHAR* Material, int32 Most, int32 Numbers)
{
	const FString Folder = TEXT("/Game/Warlords/Effects/");
	const auto Path = [&](const FString& Name) { return Folder + Name + TEXT(".") + Name; };
	UStaticMesh* Shape = LoadObject<UStaticMesh>(nullptr, *Path(Mesh.ToString()), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* Look = LoadObject<UMaterialInterface>(nullptr, *Path(Material), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Shape || !Look)
	{
		UE_LOG(LogWar, Warning, TEXT("no %s or %s: run scripts/ue/make_effects.py"), *Mesh.ToString(), Material);
	}
	if (!Host)
	{
		Host = GetWorld()->SpawnActor<AActor>();
	}
	UInstancedStaticMeshComponent* Made = NewObject<UInstancedStaticMeshComponent>(Host);
	Made->SetStaticMesh(Shape);
	Made->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Made->SetCastShadow(true);
	// Too thin to be missed there, and they cost 280 draws in every frame.
	Made->bAffectDistanceFieldLighting = false;
	Made->SetAffectDynamicIndirectLighting(false);
	Made->SetReceivesDecals(false);
	Made->SetNumCustomDataFloats(Numbers);
	if (Look)
	{
		Made->SetMaterial(0, Look);
	}
	Made->RegisterComponent();
	TArray<FTransform> None;
	None.Init(Nowhere, Most);
	Made->AddInstances(None, false, true);
	return Made;
}

UWarShafts::FQuiver& UWarShafts::Quiver(FName Mesh)
{
	FQuiver& Found = Quivers.FindOrAdd(Mesh);
	if (!Found.Air)
	{
		Found.Air = Pool(Mesh, TEXT("M_FxFlight"), MostFlying, FlyingNumbers);
		Found.Held = Pool(Mesh, TEXT("M_FxShaft"), FMath::Max(MostStuck, 1), HeldNumbers);
		Found.Stuck.SetNum(FMath::Max(MostStuck, 1));
	}
	return Found;
}

FLinearColor UWarShafts::Feathers(const FWarShot& Shot) const
{
	const AWarSide* Owner = Match->Side(Shot.Side);
	return Owner ? Owner->Colour : FLinearColor(0.5f, 0.47f, 0.4f);
}

float UWarShafts::SeenToStrike(const FWarShot& Shot)
{
	const float Over = FMath::Min(Shot.Flown, Shot.Seconds);
	const UWarBody* Body = Shot.Kind->bPierces || Shot.Struck.IsEmpty() ? nullptr : Shot.Struck.CreateConstIterator()->Get();
	if (!Body)
	{
		return Over;
	}
	const float Far = FVector::Dist2D(Shot.From, Body->EdgeFrom(Shot.From));
	return FMath::Clamp(Far / FMath::Max(Shot.Kind->Speed, 1.f), 0.f, Over);
}

void UWarShafts::Fly(const FWarShot& Shot)
{
	const FLook& Look = LookOf(Shot);
	FQuiver& Mine = Quiver(Look.Mesh);
	const int32 Index = Mine.NextAir;
	Mine.NextAir = (Mine.NextAir + 1) % MostFlying;
	for (auto Old = Flying.CreateIterator(); Old; ++Old)
	{
		if (Old->Value.Index == Index && Old->Value.Mesh == Look.Mesh) { Old.RemoveCurrent(); } // more in the air than places
	}
	const double Born = GetWorld()->GetTimeSeconds() - Shot.Seen;
	Flying.Add(Shot.Id, {Look.Mesh, Index, Born});
	const float Far = FVector::Dist2D(Shot.From, Shot.To), Seconds = FMath::Max(Shot.Seconds, 0.01f);
	const FLinearColor Colour = Feathers(Shot);
	const float Numbers[FlyingNumbers] = {
		float(Shot.From.X), float(Shot.From.Y), float(Shot.From.Z), float(Born),
		float(Shot.To.X), float(Shot.To.Y), float(Shot.To.Z), Seconds,
		Shot.Kind->Arc * Far, float(Born + Seconds), Look.Length, float(Shot.Id % 628) / 100.f,
		Colour.R, Colour.G, Colour.B };
	Mine.Air->SetCustomData(Index, Numbers, false);
	Mine.Air->UpdateInstanceTransform(Index, FTransform(FQuat::Identity, (Shot.From + Shot.To) / 2.0, FVector(Far / 100.f + 2.f)), true, true, true); // as wide as its way, or it would be culled
}

void UWarShafts::Tick(float DeltaTime)
{
	WAR_TIME(Shafts);
	Super::Tick(DeltaTime);
	if (!Missiles || GetWorld()->IsPaused())
	{
		return;
	}
	for (const FWarShot& Shot : Missiles->InTheAir())
	{
		if (Shot.Wait <= 0.f && IsShaft(Shot.Kind->Id) && !Flying.Contains(Shot.Id) && !(UWarSight::Hides(GetWorld(), Shot.From) && UWarSight::Hides(GetWorld(), Shot.To)))
		{
			Fly(Shot);
		}
	}
}

void UWarShafts::Ended(const FWarShot& Shot, const FVector& At)
{
	if (!IsShaft(Shot.Kind->Id))
	{
		return;
	}
	double Strikes = GetWorld()->GetTimeSeconds();
	FFlight Flight;
	if (Flying.RemoveAndCopyValue(Shot.Id, Flight))
	{
		Strikes = Flight.Born + SeenToStrike(Shot);
		Quivers[Flight.Mesh].Air->SetCustomDataValue(Flight.Index, 9, Strikes, true);
	}
	if (UWarSight::Hides(GetWorld(), At))
	{
		return;
	}
	FVector Way = (Shot.At(Shot.Flown) - Shot.At(FMath::Min(Shot.Flown, Shot.Seconds) - 0.01f)).GetSafeNormal();
	if (Way.IsZero())
	{
		Way = (Shot.To - Shot.From).GetSafeNormal(UE_SMALL_NUMBER, FVector::DownVector);
	}
	FHitResult Hit;
	if (!Shot.Kind->bPierces && !Shot.Struck.IsEmpty())
	{
		// It is in somebody. A soldier carries it away; in a wall it can be seen.
		UWarBuilding* Building = Cast<UWarBuilding>(Shot.Struck.CreateConstIterator()->Get());
		if (!Building || !Building->IsAlive())
		{
			return;
		}
		TArray<FHitResult> Hits;
		// Its true shape: the plain ones that units walk round are wider, and an arrow in them hangs in the air.
		const FCollisionQueryParams True(SCENE_QUERY_STAT(WarShaft), true);
		GetWorld()->LineTraceMultiByObjectType(Hits, At - Way * 600.f, At + Way * 400.f, FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects), True);
		const FHitResult* Wall = Hits.FindByPredicate([&](const FHitResult& Each) { return Each.GetActor() == Building->GetOwner() && !Each.bStartPenetrating; });
		if (Wall)
		{
			Stick(Shot, Wall->ImpactPoint, Way, Building, Strikes);
		}
		return;
	}
	Way.Z = FMath::Min(Way.Z, -0.2f);
	Way.Normalize();
	// Units are pawns and buildings are WorldDynamic, so only the land answers.
	if (GetWorld()->LineTraceSingleByObjectType(Hit, At - Way * 150.f, At + Way * 700.f, FCollisionObjectQueryParams(ECC_WorldStatic)) && !Hit.bStartPenetrating)
	{
		Way.Z = FMath::Min(Way.Z, -Steepest);
		Stick(Shot, Hit.ImpactPoint, Way.GetSafeNormal(), nullptr, Strikes);
	}
}

void UWarShafts::Stick(const FWarShot& Shot, const FVector& Tip, const FVector& Way, UWarBody* In, double Born)
{
	const FLook& Look = LookOf(Shot);
	if (MostStuck > 0)
	{
		FQuiver& Mine = Quiver(Look.Mesh);
		const int32 Index = Mine.Next;
		Mine.Next = (Mine.Next + 1) % Mine.Stuck.Num();
		const double Now = GetWorld()->GetTimeSeconds();
		FStuck& New = Mine.Stuck[Index];
		New = {In, In != nullptr, Now + StuckSeconds * FMath::FRandRange(0.75f, 1.f)}; // not all at once
		FRotator Turn = Way.Rotation();
		Turn += FRotator(FMath::FRandRange(-7.f, 5.f), FMath::FRandRange(-6.f, 6.f), FMath::FRand() * 360.f);
		const float Deep = Look.Length * FMath::FRandRange(0.12f, 0.24f);
		const FLinearColor Colour = Feathers(Shot);
		const float Numbers[HeldNumbers] = {float(Born), float(New.Ends), Colour.R, Colour.G, Colour.B};
		Mine.Held->SetCustomData(Index, Numbers, false);
		Mine.Held->UpdateInstanceTransform(Index, FTransform(Turn, Tip + Turn.Vector() * Deep, FVector(Look.Length / 100.f)), true, true, true);
	}
	// What it knocks loose: earth, or chips and dust of the wall, back the way it came.
	const float Size = FMath::Sqrt(Look.Length / 95.f);
	const FVector Back = In ? -Way : FVector::UpVector;
	for (int32 Index = 0; Index < 7; ++Index)
	{
		const bool bClod = Index > 2;
		FWarPuff New;
		New.Kind = EWarPuff::Dust;
		New.At = Tip + Back * 5.f;
		New.Speed = Back * FMath::FRandRange(20.f, 60.f) + Way * (In ? 0.f : 40.f) + FMath::VRand() * 25.f;
		New.Seconds = FMath::FRandRange(0.35f, 0.7f);
		New.Size = 12.f * Size;
		New.Grown = FMath::FRandRange(35.f, 60.f) * Size;
		New.Strength = 0.45f;
		if (bClod)
		{
			New.Speed = Back * FMath::FRandRange(110.f, 260.f) + FMath::VRand() * 90.f;
			New.Falls = 980.f;
			New.Seconds = FMath::FRandRange(0.3f, 0.5f);
			New.Size = New.Grown = FMath::FRandRange(3.f, 7.f) * Size;
			New.Strength = 2.f;
		}
		Effects->Puff(New);
	}
}

void UWarShafts::Died(UWarBody& Body, UWarBody*)
{
	if (!Body.IsA<UWarBuilding>())
	{
		return;
	}
	for (TPair<FName, FQuiver>& Each : Quivers)
	{
		for (int32 Index = 0; Index < Each.Value.Stuck.Num(); ++Index)
		{
			FStuck& One = Each.Value.Stuck[Index];
			if (One.bOwned && One.In == &Body)
			{
				One = FStuck();
				Each.Value.Held->UpdateInstanceTransform(Index, Nowhere, true, true, true);
			}
		}
	}
}

int32 UWarShafts::Stuck() const
{
	int32 Count = 0;
	for (const TPair<FName, FQuiver>& Each : Quivers)
	{
		for (const FStuck& One : Each.Value.Stuck) { Count += One.Ends > GetWorld()->GetTimeSeconds(); }
	}
	return Count;
}
