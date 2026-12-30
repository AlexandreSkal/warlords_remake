#include "Game/Effects/WarThrown.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Effects/WarShafts.h"
#include "Game/Effects/WarStones.h"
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
	constexpr int32 ThrownNumbers = 19; // as M_FxThrown reads them
	constexpr float Onward = 60.f;      // cm he goes on from where he strikes nobody
	constexpr float Back = 90.f;        // cm he drops back from whom or what he strikes, or he would go through it
	constexpr float Beside = 55.f;      // and to one side of him, one after the other left and right
	constexpr float FallSeconds = 0.24f; // until he is on the ground: Falls of fx_thrown_place.ush
	constexpr int32 MostWisps = 9;      // of the dust he carries off: only as he leaves, or a long battle has room for nothing else
	constexpr float WispSeconds = 0.09f;
}

void UWarThrown::Initialize(FSubsystemCollectionBase& Collection)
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
		|| !Json->TryGetObjectField(TEXT("thrown"), Own))
	{
		UE_LOG(LogWar, Error, TEXT("nobody thrown to see: no thrown in %s"), *File);
		return;
	}
	Most = FMath::Max((*Own)->GetIntegerField(TEXT("most")), 1);
	Seconds = (*Own)->GetNumberField(TEXT("seconds"));
	for (const auto& Each : (*Own)->GetObjectField(TEXT("kinds"))->Values)
	{
		const TSharedPtr<FJsonObject> Look = Each.Value->AsObject();
		FLook& New = Looks.Add(FName(*FString(Each.Key)));
		New.Mesh = FName(*Look->GetStringField(TEXT("mesh")));
		New.Turns = Look->GetNumberField(TEXT("turns"));
		const TArray<TSharedPtr<FJsonValue>>& At = Look->GetArrayField(TEXT("wheels"));
		New.Wheels = FVector2f(At[0]->AsNumber(), At[1]->AsNumber());
		New.Gone.Init(0.0, Most);
	}
	Missiles->OnEnd.AddUObject(this, &UWarThrown::Ended);
}

void UWarThrown::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	for (TPair<FName, FLook>& Each : Looks)
	{
		const FString Folder = TEXT("/Game/Warlords/Effects/"), Name = Each.Value.Mesh.ToString();
		UStaticMesh* Shape = LoadObject<UStaticMesh>(nullptr, *(Folder + Name + TEXT(".") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		UMaterialInterface* Look = LoadObject<UMaterialInterface>(nullptr, *(Folder + TEXT("M_FxThrown.M_FxThrown")), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Shape || !Look)
		{
			UE_LOG(LogWar, Warning, TEXT("no %s or M_FxThrown: run scripts/ue/make_effects.py"), *Name);
			continue;
		}
		if (!Host)
		{
			Host = World.SpawnActor<AActor>();
		}
		Each.Value.Flat = -Shape->GetBoundingBox().Min.Z;
		UInstancedStaticMeshComponent* Pool = NewObject<UInstancedStaticMeshComponent>(Host);
		Pool->SetStaticMesh(Shape);
		Pool->SetMaterial(0, Look);
		Pool->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Pool->SetCastShadow(true);
		// As for the arrows (T611): there they are never missed, and cost draws in every frame.
		Pool->bAffectDistanceFieldLighting = false;
		Pool->SetAffectDynamicIndirectLighting(false);
		Pool->SetReceivesDecals(false);
		Pool->SetNumCustomDataFloats(ThrownNumbers);
		Pool->RegisterComponent();
		TArray<FTransform> None;
		None.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), Most);
		Pool->AddInstances(None, false, true);
		Each.Value.Pool = Pool;
	}
}

bool UWarThrown::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarThrown::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarThrown, STATGROUP_Tickables);
}

int32 UWarThrown::Lying() const
{
	int32 Count = 0;
	for (const TPair<FName, FLook>& Each : Looks)
	{
		for (const double Gone : Each.Value.Gone) { Count += Gone > GetWorld()->GetTimeSeconds(); }
	}
	return Count;
}

void UWarThrown::Write(FLook& Look, int32 Index, const FWarShot& Shot, double Born, double Ends, double Gone, const FVector& Rest)
{
	if (!Look.Pool)
	{
		return;
	}
	const AWarSide* Owner = Match->Side(Shot.Side);
	const FLinearColor Colour = Owner ? Owner->Cloth : FLinearColor(0.5f, 0.47f, 0.4f); // as the units wear it
	const float Far = FVector::Dist2D(Shot.From, Shot.To), Lasts = FMath::Max(Shot.Seconds, 0.01f), Top = Shot.Kind->Arc * Far;
	const FVector Way = Shot.To - Shot.From;
	const float Numbers[ThrownNumbers] = {
		float(Shot.From.X), float(Shot.From.Y), float(Shot.From.Z), float(Born),
		float(Shot.To.X), float(Shot.To.Y), float(Shot.To.Z), Lasts,
		Top, float(Ends), float(Gone), float(FMath::Max(FMath::RoundToInt32(Lasts * Look.Turns), 1)), // whole turns: he comes down on his belly
		float(Rest.X), float(Rest.Y), float(Rest.Z), float(FMath::Atan2(Way.Y, Way.X)),
		Colour.R, Colour.G, Colour.B };
	Look.Pool->SetCustomData(Index, Numbers, false);
	// As wide as his way and what he slides, or he would be culled.
	Look.Pool->UpdateInstanceTransform(Index, FTransform(FQuat::Identity, (Shot.From + Shot.To) / 2.0, FVector((FMath::Max(Far, 2.f * Top) + 600.f) / 100.f)), true, true, true);
}

void UWarThrown::Fly(const FWarShot& Shot)
{
	FLook& Look = Looks[Shot.Kind->Id];
	const int32 Index = Look.Next;
	Look.Next = (Look.Next + 1) % Most;
	for (auto Old = InAir.CreateIterator(); Old; ++Old)
	{
		if (Old->Value.Index == Index && Old->Value.Kind == Shot.Kind->Id) { Old.RemoveCurrent(); } // more in the air than places
	}
	const double Born = GetWorld()->GetTimeSeconds() - Shot.Seen;
	Look.Gone[Index] = 0.0;
	InAir.Add(Shot.Id, {Shot.Kind->Id, Index, Born});
	if (Shot.By.Arms) // the front of the machine jumps as it shoots
	{
		const FVector Way = (Shot.To - Shot.From).GetSafeNormal2D(), Aside(-Way.Y, Way.X, 0.f);
		for (const float Side : {-Look.Wheels.Y, Look.Wheels.Y})
		{
			Effects->Kick(FVector(Shot.From.X, Shot.From.Y, Shot.From.Z - Shot.By.Arms->Leaves.Y) + Way * Look.Wheels.X + Aside * Side, Way);
		}
	}
	Write(Look, Index, Shot, Born, Born + Shot.Seconds, Born + Shot.Seconds + 5.0, Shot.To + FVector(0.f, 0.f, Look.Flat));
}

void UWarThrown::Tick(float DeltaTime)
{
	WAR_TIME(Thrown);
	Super::Tick(DeltaTime);
	if (!Missiles || GetWorld()->IsPaused())
	{
		return;
	}
	for (auto Strike = Strikes.CreateIterator(); Strike; ++Strike)
	{
		if (Strike->Key <= GetWorld()->GetTimeSeconds())
		{
			Effects->Plunge(Strike->Value);
			if (UWarStones* Stones = GetWorld()->GetSubsystem<UWarStones>()) { Stones->Clods(Strike->Value); }
			Strike.RemoveCurrent();
		}
	}
	for (const FWarShot& Shot : Missiles->InTheAir())
	{
		if (Shot.Wait <= 0.f && IsThrown(Shot.Kind->Id) && !InAir.Contains(Shot.Id) && !(UWarSight::Hides(GetWorld(), Shot.From) && UWarSight::Hides(GetWorld(), Shot.To)))
		{
			Fly(Shot);
		}
		FFlight* Flight = InAir.Find(Shot.Id);
		if (Flight && Flight->Wisps < MostWisps && Shot.Seen > Flight->Wisps * WispSeconds)
		{
			FWarPuff Wisp;
			Wisp.Kind = EWarPuff::Dust;
			Wisp.At = Shot.At(Shot.Seen);
			Wisp.Speed = FVector(0.f, 0.f, -15.f);
			Wisp.Seconds = 0.7f;
			Wisp.Size = 26.f;
			Wisp.Grown = 60.f;
			Wisp.Strength = 0.8f * (1.f - float(Flight->Wisps) / MostWisps);
			Effects->Puff(Wisp);
			++Flight->Wisps;
		}
	}
}

void UWarThrown::Ended(const FWarShot& Shot, const FVector& At)
{
	FFlight Flight;
	if (!IsThrown(Shot.Kind->Id) || !InAir.RemoveAndCopyValue(Shot.Id, Flight))
	{
		return;
	}
	FLook& Look = Looks[Flight.Kind];
	const FVector Way = (Shot.To - Shot.From).GetSafeNormal2D();
	const float Struck = Shot.bLanded ? Shot.Seconds : UWarShafts::SeenToStrike(Shot);
	const FVector Place = Shot.At(Struck);
	FVector Rest = Place + (Shot.bRiderLives ? FVector::ZeroVector : Shot.bLanded || Shot.Struck.IsEmpty() ? Way * Onward : Way * -Back + FVector(-Way.Y, Way.X, 0.f) * (Shot.Id % 2 ? -Beside : Beside));
	FHitResult Hit;
	const FVector Up(0.f, 0.f, 1500.f);
	// Units are pawns and buildings are WorldDynamic, so only the land answers.
	Rest.Z = GetWorld()->LineTraceSingleByObjectType(Hit, Rest + Up, Rest - Up, FCollisionObjectQueryParams(ECC_WorldStatic)) ? Hit.ImpactPoint.Z : Shot.To.Z;
	const FVector Ground = Rest;
	Rest.Z += Look.Flat;
	const double Ends = Flight.Born + Struck, Gone = Shot.bRiderLives ? 0.0 : GetWorld()->GetTimeSeconds() + Seconds; // who lives stands up as a unit
	Look.Gone[Flight.Index] = Gone;
	Write(Look, Flight.Index, Shot, Flight.Born, Ends, Gone, Rest);
	if (!UWarSight::Hides(GetWorld(), Place))
	{
		Strikes.Add({Shot.bRiderLives ? 0.0 : Ends + FallSeconds, Ground}); // the earth flies up under him, when he is there; who lives stands there now
	}
}
