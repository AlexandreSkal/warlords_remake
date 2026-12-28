#include "Game/Effects/WarEffects.h"

#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarRuins.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Combat/WarRules.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarStandIn.h"
#include "Game/WarTiming.h"
#include "Game/WarUnit.h"
#include "GameFramework/Character.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInterface.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

static TAutoConsoleVariable<int32> CVarBlood(TEXT("warlords.Blood"), 1, TEXT("How much blood is shown: 0 none, 1 some, 2 much"));

namespace
{
	constexpr int32 MostPuffs = 4096;
	constexpr float JetSpeed = 2600.f;  // cm/s, as `breath` in missile-flight.json: it burns when it is seen to arrive
	constexpr float JetFilm = 800.f;    // cm of a jet that its film shows
	constexpr int32 MostLines = 1024;
	constexpr int32 LineNumbers = 12;  // as M_FxTrail reads them
	constexpr int32 PuffNumbers = 14;  // as M_FxPuff reads them
	constexpr int32 StainNumbers = 10;  // as M_FxStain reads them

	/** FMath and not the dice of the match: effects must not change what the rules throw. */
	FVector Aside(float Radius, float Up = 0.f)
	{
		return FVector(FMath::RandPointInCircle(Radius), Up);
	}

	/** How many of a thing that comes Rate times a second are due now. */
	int32 DueNow(float& Owed, float Rate, float DeltaTime)
	{
		Owed += Rate * FMath::Min(DeltaTime, 0.1f);
		const int32 Count = FMath::FloorToInt32(Owed);
		Owed -= Count;
		return Count;
	}

	bool Breathes(const UWarBody* By)
	{
		const FWarSheet* Sheet = By ? By->Sheet() : nullptr;
		const FWarMissileKind* Kind = Sheet ? FWarArms::Of(*Sheet).Missile : nullptr;
		return Kind && Kind->Id == TEXT("breath");
	}

	bool ByFire(const UWarBody* By)
	{
		const FWarSheet* Sheet = By ? By->Sheet() : nullptr;
		return Sheet && Sheet->DamageType == EWarDamage::Fire;
	}

	/** Of the figure itself: the dead have no collision any more, and an actor without it has no size. */
	const UCapsuleComponent* Shape(const UWarBody& Body)
	{
		const ACharacter* Figure = Cast<ACharacter>(Body.GetOwner());
		return Figure ? Figure->GetCapsuleComponent() : nullptr;
	}

	FVector GroundUnder(const UWarBody& Body)
	{
		const UCapsuleComponent* Room = Shape(Body);
		return Body.Place() - FVector(0.f, 0.f, Room ? Room->GetScaledCapsuleHalfHeight() : 0.f);
	}
}

void UWarEffects::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	Missiles = Collection.InitializeDependency<UWarMissiles>();
	if (!Match || !Missiles)
	{
		return;
	}
	const FString File = FPaths::ProjectDir() / TEXT("../../content/effects/settings.json");
	FString Text;
	TSharedPtr<FJsonObject> Json;
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json)
	{
		UE_LOG(LogWar, Error, TEXT("no effects: cannot read %s"), *File);
		return;
	}
	const TSharedPtr<FJsonObject> Ground = Json->GetObjectField(TEXT("stains")), Dry = Json->GetObjectField(TEXT("bloodless"));
	MostStains = Ground->GetIntegerField(TEXT("most"));
	StainSeconds = Ground->GetNumberField(TEXT("seconds"));
	FadeSeconds = Ground->GetNumberField(TEXT("fade"));
	const auto Names = [&](const TCHAR* Field, TSet<FName>& Into)
	{
		TArray<FString> Found;
		Dry->TryGetStringArrayField(Field, Found);
		for (const FString& Each : Found) { Into.Add(FName(Each)); }
	};
	Names(TEXT("tags"), DryTags);
	Names(TEXT("races"), DryRaces);
	Names(TEXT("units"), DryUnits);
	const TSharedPtr<FJsonObject> Dead = Json->GetObjectField(TEXT("bodies"));
	MostFallen = Dead->GetIntegerField(TEXT("most"));
	LieSeconds = Dead->GetNumberField(TEXT("seconds"));
	const auto Colours = [&](const TCHAR* Name, EWarBlood Colour)
	{
		const TSharedPtr<FJsonObject> Who = Json->GetObjectField(TEXT("blood"))->GetObjectField(Name);
		TArray<FString> Found;
		Who->TryGetStringArrayField(TEXT("races"), Found);
		for (const FString& Each : Found) { BloodOfRace.Add(FName(Each), Colour); }
		Found.Reset();
		Who->TryGetStringArrayField(TEXT("units"), Found);
		for (const FString& Each : Found) { BloodOfUnit.Add(FName(Each), Colour); }
	};
	Colours(TEXT("black"), EWarBlood::Black);
	Colours(TEXT("green"), EWarBlood::Green);
	int32 Chosen = 0;
	if (GConfig->GetInt(TEXT("Warlords"), TEXT("Blood"), Chosen, GGameUserSettingsIni))
	{
		CVarBlood->Set(FMath::Clamp(Chosen, 0, 2), ECVF_SetByGameSetting);
	}
	const TSharedPtr<FJsonObject> Mouth = Json->GetObjectField(TEXT("breath"));
	BreathSeconds = Mouth->GetNumberField(TEXT("seconds"));
	BreathWidth = Mouth->GetNumberField(TEXT("burst"));
	JetWidth = Mouth->GetNumberField(TEXT("jet"));
	BreathLight = Mouth->GetNumberField(TEXT("light"));
	Match->OnHurt.AddUObject(this, &UWarEffects::Hurt);
	Match->OnDeath.AddUObject(this, &UWarEffects::Died);
	Missiles->OnStart.AddUObject(this, &UWarEffects::Started);
	Missiles->OnEnd.AddUObject(this, &UWarEffects::Ended);
}

bool UWarEffects::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarEffects::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarEffects, STATGROUP_Tickables);
}

double UWarEffects::Now() const
{
	return GetWorld()->GetTimeSeconds(); // the clock of the materials, which stands still in a pause
}

UInstancedStaticMeshComponent* UWarEffects::Pool(const TCHAR* Material, const TCHAR* Shape, int32 Most, int32 Numbers)
{
	const FString Path = FString::Printf(TEXT("/Game/Warlords/Effects/%s.%s"), Material, Material);
	UMaterialInterface* Look = LoadObject<UMaterialInterface>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Look)
	{
		UE_LOG(LogWar, Warning, TEXT("no %s: run scripts/ue/make_effects.py"), Material);
	}
	if (!Host)
	{
		Host = GetWorld()->SpawnActor<AActor>();
	}
	UInstancedStaticMeshComponent* Made = NewObject<UInstancedStaticMeshComponent>(Host);
	Made->SetStaticMesh(WarStandIn::Shape(Shape));
	Made->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Made->SetCastShadow(false);
	Made->SetReceivesDecals(false);
	Made->SetNumCustomDataFloats(Numbers);
	Made->SetVisibility(Look != nullptr);
	if (Look)
	{
		Made->SetMaterial(0, Look);
	}
	Made->RegisterComponent();
	TArray<FTransform> None;
	None.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), Most);
	Made->AddInstances(None, false, true);
	return Made;
}

void UWarEffects::Puff(const FWarPuff& New)
{
	if (UWarSight::Hides(GetWorld(), New.At))
	{
		return;
	}
	if (!Puffs)
	{
		Puffs = Pool(TEXT("M_FxPuff"), TEXT("Plane"), MostPuffs, PuffNumbers);
	}
	const int32 Index = NextPuff;
	NextPuff = (NextPuff + 1) % MostPuffs;
	const float Numbers[PuffNumbers] = {
		float(New.At.X), float(New.At.Y), float(New.At.Z), float(Now() - New.Age),
		float(New.Speed.X), float(New.Speed.Y), float(New.Speed.Z), New.Seconds,
		New.Falls, New.Size, New.Grown, float(New.Kind), FMath::FRand(), New.Strength };
	// The material moves it; the mesh only has to be about as large as its way, or it is culled.
	const float Reach = New.Grown * 2.f + New.Speed.Size() * (New.Kind == EWarPuff::Jet ? 2.f : New.Seconds * 0.6f);
	Puffs->SetCustomData(Index, Numbers, false);
	Puffs->UpdateInstanceTransform(Index, FTransform(FQuat::Identity, New.At, FVector(FMath::Max(Reach / 50.f, 1.f))), true, false, true);
}

void UWarEffects::Stain(EWarStain Kind, const FVector& At, float Radius, float Strength, float Spreads, float Seconds, EWarBlood Colour)
{
	if (MostStains <= 0 || UWarSight::Hides(GetWorld(), At))
	{
		return;
	}
	if (!Marks)
	{
		Marks = Pool(TEXT("M_FxStain"), TEXT("Cube"), MostStains, StainNumbers);
		Lying.Init({EWarStain::Blood, 0.0}, MostStains);
	}
	const int32 Index = NextStain;
	NextStain = (NextStain + 1) % MostStains;
	const float Lasts = Seconds > 0.f ? Seconds : StainSeconds;
	Lying[Index] = {Kind, Now() + Lasts};
	const float Numbers[StainNumbers] = {
		float(At.X), float(At.Y), float(At.Z), float(Now()), Lasts, FMath::Min(FadeSeconds, Lasts), Spreads, Radius,
		float(Kind) + FMath::Clamp(Strength, 0.f, 1.f) * 0.9f, float(Colour) + FMath::FRand() * 0.99f };
	Marks->SetCustomData(Index, Numbers, false);
	// A box around the ground it may lie on: the material looks through it.
	Marks->UpdateInstanceTransform(Index, FTransform(FQuat::Identity, At, FVector(Radius / 50.f, Radius / 50.f, Kind == EWarStain::Light ? 3.2f : 0.8f)), true, false, true);
}

int32 UWarEffects::Stains(EWarStain Kind) const
{
	int32 Count = 0;
	for (const FLying& Each : Lying)
	{
		Count += Each.Kind == Kind && Each.Ends > Now();
	}
	return Count;
}

bool UWarEffects::Bleeds(const UWarBody& Body) const
{
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	if (!Unit || CVarBlood.GetValueOnGameThread() <= 0)
	{
		return false;
	}
	const FWarUnitType& Type = Unit->UnitType();
	return !DryUnits.Contains(Type.Id) && !DryRaces.Contains(Type.Race) && Type.Tags.Intersect(DryTags).IsEmpty();
}

void UWarEffects::Bleed(const FVector& At, const FVector& Way, float Strength, EWarBlood Colour)
{
	const bool bMuch = CVarBlood.GetValueOnGameThread() > 1;
	const int32 Drops = FMath::RoundToInt32((bMuch ? 14.f : 6.f) * FMath::Clamp(Strength, 0.4f, 1.f));
	for (int32 Index = 0; Index < Drops; ++Index)
	{
		FWarPuff Drop;
		Drop.Kind = EWarPuff::Blood;
		Drop.At = At + Aside(12.f, FMath::FRandRange(-10.f, 15.f));
		Drop.Speed = Way * FMath::FRandRange(60.f, bMuch ? 330.f : 210.f) + Aside(90.f, FMath::FRandRange(60.f, bMuch ? 330.f : 220.f));
		Drop.Falls = 980.f;
		Drop.Seconds = FMath::FRandRange(0.45f, 0.7f);
		Drop.Size = FMath::FRandRange(5.f, bMuch ? 15.f : 10.f);
		Drop.Grown = Drop.Size * 0.6f;
		Drop.Strength = 1.f + float(Colour);
		Puff(Drop);
	}
}

void UWarEffects::Hurt(UWarBody& Body, float Amount, UWarBody* By)
{
	if (Breathes(By) && Body.IsA<UWarUnit>())
	{
		Burn(Body, 1.6f); // he goes on burning for a moment when the jet has passed
	}
	if (!Bleeds(Body) || ByFire(By))
	{
		return;
	}
	const float Share = FMath::Clamp(Amount / FMath::Max(Body.MaxHits, 1.f) * 5.f, 0.2f, 1.f);
	const FVector Way = By ? (Body.Place() - By->Place()).GetSafeNormal2D() : FVector::ZeroVector;
	Bleed(Body.Place() + FVector(0.f, 0.f, 25.f), Way, Share, BloodOf(Body));
}

void UWarEffects::Died(UWarBody& Body, UWarBody* By)
{
	UWarUnit* Unit = Cast<UWarUnit>(&Body);
	if (const UWarBuilding* Building = Cast<UWarBuilding>(&Body))
	{
		Crumble(Body.Place(), Building->Radius(), AWarRuins::FallSeconds);
	}
	if (!Unit)
	{
		return;
	}
	Lay(*Body.GetOwner());
	const FVector Ground = GroundUnder(Body);
	const UCapsuleComponent* Room = Shape(Body);
	const float Size = Room ? FMath::Clamp(Room->GetScaledCapsuleRadius() / 35.f, 0.8f, 4.f) : 1.f;
	// How he died is how he lies: fire leaves ashes, a blade leaves blood.
	if (ByFire(By) || Fires.ContainsByPredicate([&](const FBurning& Each) { return Each.Body == &Body; }))
	{
		Burn(Body, 3.f);
		Stain(EWarStain::Scorch, Ground, 75.f * Size, 0.75f, 2.f);
		return;
	}
	if (!Bleeds(Body))
	{
		return;
	}
	const bool bMuch = CVarBlood.GetValueOnGameThread() > 1;
	const FVector Way = By ? (Body.Place() - By->Place()).GetSafeNormal2D() : FVector::ZeroVector;
	Bleed(Body.Place() + FVector(0.f, 0.f, 20.f), Way, 1.f, BloodOf(Body));
	Stain(EWarStain::Blood, Ground + Way * 25.f + Aside(15.f), (bMuch ? 130.f : 90.f) * Size * FMath::FRandRange(0.85f, 1.2f), bMuch ? 1.f : 0.75f, 3.f, 0.f, BloodOf(Body));
}

void UWarEffects::Blaze(const FVector& At, float Size)
{
	const auto Many = [&](int32 Count, TFunctionRef<void(FWarPuff&)> Shape) { for (; Count > 0; --Count) { FWarPuff New; New.At = At; Shape(New); Puff(New); } };
	Many(10, [&](FWarPuff& New)
	{
		New.Kind = EWarPuff::Smoke;
		New.At += Aside(70.f * Size, 40.f);
		New.Speed = Aside(90.f * Size, FMath::FRandRange(90.f, 190.f));
		New.Seconds = FMath::FRandRange(1.4f, 2.4f);
		New.Size = 70.f * Size;
		New.Grown = 230.f * Size;
		New.Strength = 0.5f;
	});
	Many(22, [&](FWarPuff& New)
	{
		New.Kind = EWarPuff::Fire;
		const FVector Out = Aside(1.f);
		New.At += Out * 35.f * Size + FVector(0.f, 0.f, 25.f);
		New.Speed = Out * 480.f * Size + FVector(0.f, 0.f, FMath::FRandRange(40.f, 330.f) * Size);
		New.Falls = -80.f;
		New.Seconds = FMath::FRandRange(0.35f, 0.85f);
		New.Size = 60.f * Size;
		New.Grown = FMath::FRandRange(130.f, 210.f) * Size;
	});
	Many(18, [&](FWarPuff& New)
	{
		New.Kind = EWarPuff::Spark;
		New.Speed = Aside(520.f * Size, FMath::FRandRange(200.f, 620.f));
		New.Falls = 700.f;
		New.Seconds = FMath::FRandRange(0.5f, 1.1f);
		New.Size = FMath::FRandRange(5.f, 10.f);
		New.Grown = 2.f;
	});
	Stain(EWarStain::Scorch, At, 150.f * Size, 0.9f, 0.3f);
	Stain(EWarStain::Light, At, 520.f * Size, 1.f, 0.f, 0.8f);
}

void UWarEffects::Thud(const FVector& At, float Size)
{
	for (int32 Index = 0; Index < 16; ++Index)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Dust;
		const float Turn = Index / 16.f * UE_TWO_PI + FMath::FRand() * 0.4f;
		const FVector Out(FMath::Cos(Turn), FMath::Sin(Turn), 0.f);
		New.At = At + Out * 30.f * Size + FVector(0.f, 0.f, 18.f);
		New.Speed = Out * FMath::FRandRange(150.f, 330.f) * Size + FVector(0.f, 0.f, FMath::FRandRange(20.f, 130.f));
		New.Seconds = FMath::FRandRange(0.8f, 1.5f);
		New.Size = 45.f * Size;
		New.Grown = FMath::FRandRange(120.f, 190.f) * Size;
		New.Strength = 1.f;
		Puff(New);
	}
	for (int32 Index = 0; Index < 14; ++Index)
	{
		FWarPuff New; // clods of earth
		New.Kind = EWarPuff::Dust;
		New.At = At + Aside(25.f * Size, 10.f);
		New.Speed = Aside(260.f * Size, FMath::FRandRange(250.f, 560.f));
		New.Falls = 980.f;
		New.Seconds = FMath::FRandRange(0.6f, 1.f);
		New.Size = FMath::FRandRange(9.f, 20.f) * Size;
		New.Grown = New.Size;
		New.Strength = 2.f; // above 1: earth, not dust
		Puff(New);
	}
	Stain(EWarStain::Dent, At, 95.f * Size, 0.85f);
}

void UWarEffects::Crumble(const FVector& At, float Radius, float Seconds)
{
	Crumbles.Add({At, FMath::Max(Radius, 100.f), Now() + Seconds});
	Stain(EWarStain::Dent, At, Radius * 1.5f, 0.7f, Seconds);
}

void UWarEffects::Ended(const FWarShot& Shot, const FVector& At)
{
	const FName Kind = Shot.Kind->Id;
	int32 Line = INDEX_NONE;
	if (Flying.RemoveAndCopyValue(Shot.Id, Line))
	{
		Drawn[Line].Ends = Now();
		WriteTrail(Line);
	}
	if (Kind == TEXT("fire"))
	{
		// One ball for one target; it burns the ground only where it gets down to it.
		FVector Ground = At;
		Ground.Z = Shot.To.Z;
		Blaze(Ground, Shot.Kind->bBursts ? 1.f : 0.6f);
	}
	else if (Kind == TEXT("stone") || Kind == TEXT("rock"))
	{
		FVector Ground = At;
		Ground.Z = Shot.To.Z;
		Thud(Ground, Kind == TEXT("stone") ? 1.f : 0.6f);
	}
}

void UWarEffects::Started(const FWarShot& Shot)
{
	if (Shot.Kind->Id == TEXT("breath"))
	{
		// A quicker Dragon shuts its mouth sooner: it holds still for 19 of the 43 steps of its clip.
		Breathe(Shot.From, Shot.To, Shot.To, FMath::Min(BreathSeconds, WarRules::ClipSeconds(Shot.By.Speed) * 19.f / 43.f), Shot.Shooter.Get());
	}
}

void UWarEffects::Breathe(const FVector& From, const FVector& To, const FVector& End, float Seconds, UWarBody* By)
{
	FBreath New;
	New.From = From;
	New.To = To;
	New.End = End;
	New.By = By;
	New.bOwned = By != nullptr;
	New.Began = Now();
	New.Seconds = FMath::Max(Seconds, 0.1f);
	New.Flight = float((To - From).Size()) / JetSpeed;
	Breaths.Add(New);
}

void UWarEffects::Pour(FBreath& Each, float DeltaTime)
{
	const float Time = float(Now() - Each.Began);
	const FVector From = Each.From;
	const FVector Aim = FMath::Lerp(Each.To, Each.End, FMath::Clamp((Time - Each.Flight) / Each.Seconds, 0.f, 1.f)), Way = Aim - From;
	const float Length = FMath::Max(Way.Size(), 100.f);
	const FVector Along = Way / Length, Side = FVector::CrossProduct(Along, FVector::UpVector).GetSafeNormal(), Up = FVector::CrossProduct(Side, Along);
	const auto Across = [&](float Radius) { const FVector2D Off = FMath::RandPointInCircle(Radius); return Side * Off.X + Up * Off.Y; };
	const auto Jet = [&](float Seconds, float Wide)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Jet;
		New.At = From;
		New.Speed = Way * 1.03f; // into the ground, not up to it
		New.Falls = Seconds;
		New.Seconds = Seconds + Each.Flight + 0.12f;
		New.Size = New.Grown = JetWidth * Wide;
		New.Strength = Length * 1.03f / JetFilm;
		Puff(New);
	};
	if (Each.End.Equals(Each.To))
	{
		// Two films in one place, so that it has a body. They keep pace with each other: one front, one end.
		for (; Each.Jets < 2; ++Each.Jets) { Jet(Each.Seconds, Each.Jets == 0 ? 1.f : 0.75f); }
	}
	else if (Time >= Each.Jets * 0.05f && Time < Each.Seconds)
	{
		Jet(0.06f, 1.f); // it sweeps: short pieces, each its own way
		++Each.Jets;
	}
	const bool bPours = Time < Each.Seconds;
	if (bPours)
	{
		Shine(From + Along * 45.f, FMath::FRandRange(0.10f, 0.16f), 260.f); // the jaws and the breast are lit by it
	}
	for (int32 Count = bPours ? DueNow(Each.Owed, 45.f, DeltaTime) : 0; Count > 0; --Count)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Spark;
		New.At = From + Along * 40.f;
		New.Speed = Along * JetSpeed * FMath::FRandRange(0.35f, 0.8f) + Across(170.f);
		New.Falls = 260.f;
		New.Seconds = FMath::FRandRange(0.35f, 0.7f);
		New.Size = FMath::FRandRange(2.f, 4.5f);
		New.Grown = 1.f;
		Puff(New);
	}
	if (Time < Each.Flight)
	{
		return;
	}
	// Where it strikes it bursts: balls of fire that boil and roll on, away from the mouth and to the sides, low over the ground.
	const float Struck = Time - Each.Flight;
	Shine(Aim + FVector(0.f, 0.f, 90.f), FMath::SmoothStep(0.f, 0.1f, Struck) * FMath::FRandRange(0.8f, 1.1f));
	const FVector Ahead = Way.GetSafeNormal2D(), Beside(-Ahead.Y, Ahead.X, 0.f);
	const float Half = BreathWidth * 0.5f;
	const int32 Balls = FMath::CeilToInt32(FMath::Min(Struck, Each.Seconds) / BreathSeconds * 15.f) + 3;
	for (; Each.Balls < Balls; ++Each.Balls)
	{
		// The golden angle spreads them evenly; the first ones are the heart, those after them roll farther out.
		const float Out = FMath::Sqrt((Each.Balls % 18 + 0.5f) / 18.f), Turn = Each.Balls * 2.4f + FMath::FRandRange(-0.4f, 0.4f);
		const FVector To = Ahead * (FMath::Cos(Turn) * 0.8f + 0.2f) + Beside * FMath::Sin(Turn);
		FWarPuff New;
		New.Kind = EWarPuff::Billow;
		New.Size = Half * FMath::FRandRange(0.7f, 0.95f);
		New.Grown = Half * FMath::FRandRange(1.15f, 1.65f) * (1.15f - 0.35f * Out);
		New.At = Aim + To * Half * Out * 0.2f;
		New.At.Z = Aim.Z + New.Size * 0.12f;
		New.Speed = To * Half * Out * FMath::FRandRange(1.9f, 2.5f) + FVector(0.f, 0.f, FMath::FRandRange(20.f, 90.f)); // the material brakes it: it gets 0.4 of this far
		New.Seconds = FMath::FRandRange(0.6f, 1.05f);
		Puff(New);
	}
	for (int32 Count = DueNow(Each.Smokes, 34.f, DeltaTime); Count > 0; --Count)
	{
		// Pieces of fire thrown ahead over the grass, and the smoke that comes off the top.
		FWarPuff New;
		New.Kind = EWarPuff::Spark;
		New.At = Aim + Aside(Half * 0.4f, 25.f);
		New.Speed = Ahead * FMath::FRandRange(0.f, 420.f) + Aside(420.f, FMath::FRandRange(60.f, 320.f));
		New.Falls = 700.f;
		New.Seconds = FMath::FRandRange(0.4f, 0.8f);
		New.Size = FMath::FRandRange(3.f, 8.f);
		New.Grown = 1.f;
		Puff(New);
		if (FMath::RandBool())
		{
			New.Kind = EWarPuff::Smoke;
			New.At = Aim + Aside(Half * 0.6f, 190.f);
			New.Speed = Aside(90.f, FMath::FRandRange(420.f, 760.f)) - Ahead * 60.f; // the air brakes it: it rises half of this
			New.Falls = 0.f;
			New.Seconds = FMath::FRandRange(1.2f, 2.2f);
			New.Size = 80.f;
			New.Grown = FMath::FRandRange(230.f, 390.f);
			New.Strength = 1.f;
			Puff(New);
		}
	}
	// Small flames stay behind, most of them at the rim.
	for (int32 Count = DueNow(Each.Rolls, 44.f, DeltaTime); Count > 0; --Count)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Lick;
		New.At = Aim + Aside(1.f).GetSafeNormal() * Half * FMath::Sqrt(FMath::FRand()) * 0.85f;
		New.At.Z = Aim.Z;
		New.Age = -FMath::FRandRange(0.f, 0.4f); // the balls roll over them
		New.Seconds = FMath::FRandRange(0.8f, 2.4f);
		New.Size = New.Grown = FMath::Lerp(35.f, 130.f, FMath::Square(FMath::FRand()));
		Puff(New);
	}
	// Behind it the ground stays black, a mark for every metre.
	const float Gone = FVector::Dist(Each.To, Aim);
	if (Gone >= Each.Marked)
	{
		Each.Marked = Gone + 100.f;
		Stain(EWarStain::Scorch, Aim, Half * FMath::FRandRange(0.85f, 1.f), 0.85f, 0.6f, 30.f);
		Stain(EWarStain::Light, Aim, Half * 2.6f, 0.9f, 0.f, 0.9f);
	}
}

void UWarEffects::Burn(UWarBody& Body, float Seconds)
{
	const double Ends = Now() + Seconds;
	if (FBurning* Same = Fires.FindByPredicate([&](const FBurning& Each) { return Each.Body == &Body; }))
	{
		Same->Ends = Ends; // two fires on one body are one
		return;
	}
	Fires.Add({&Body, Ends, 0.f, Body.Place()});
}

void UWarEffects::Shine(const FVector& At, float Strength, float Reach)
{
	constexpr int32 MostLamps = 6; // a flock of Dragons shares them
	if (LampsLit >= MostLamps || !Host)
	{
		return;
	}
	if (!Lamps.IsValidIndex(LampsLit))
	{
		UPointLightComponent* Lamp = NewObject<UPointLightComponent>(Host);
		Lamp->SetMobility(EComponentMobility::Movable);
		Lamp->SetCastShadows(false);
		Lamp->SetIntensityUnits(ELightUnits::Candelas);
		Lamp->SetLightColor(FLinearColor(1.f, 0.36f, 0.08f));
		Lamp->RegisterComponent();
		Lamps.Add(Lamp);
	}
	UPointLightComponent* Lamp = Lamps[LampsLit++];
	Lamp->SetWorldLocation(At);
	Lamp->SetAttenuationRadius(Reach);
	Lamp->SetIntensity(BreathLight * Strength);
	Lamp->SetVisibility(true);
}

void UWarEffects::Tick(float DeltaTime)
{
	WAR_TIME(Effects);
	Super::Tick(DeltaTime);
	if (!Missiles || GetWorld()->IsPaused())
	{
		return;
	}
	const auto Due = [DeltaTime](float& Owed, float Rate) { return DueNow(Owed, Rate, DeltaTime); };
	for (const FWarShot& Shot : Missiles->InTheAir())
	{
		const bool bFire = Shot.Kind->Id == TEXT("fire"), bStone = Shot.Kind->Id == TEXT("stone");
		if (Shot.Wait > 0.f)
		{
			continue;
		}
		if (!bFire && !bStone)
		{
			if ((Shot.Kind->Id == TEXT("arrow") || Shot.Kind->Id == TEXT("bolt")) && !Flying.Contains(Shot.Id))
			{
				Trail(Shot);
			}
			continue;
		}
		// Along the piece of its way since the last frame, so that the tail has no gaps.
		for (float Back = FMath::FRand() * 0.02f; Back < DeltaTime; Back += bFire ? 0.014f : 0.06f)
		{
			FWarPuff New;
			New.At = Shot.At(FMath::Max(Shot.Seen - Back, 0.f)) + Aside(bFire ? 7.f : 12.f, FMath::FRandRange(-6.f, 6.f));
			New.Kind = bFire ? EWarPuff::Fire : EWarPuff::Dust;
			New.Speed = Aside(20.f, 25.f);
			New.Seconds = bFire ? FMath::FRandRange(0.22f, 0.5f) : 0.7f;
			New.Size = bFire ? 62.f : 30.f;
			New.Grown = bFire ? 20.f : 60.f;
			New.Strength = bFire ? 1.f : 0.25f;
			Puff(New);
			if (bFire && FMath::FRand() < 0.3f)
			{
				New.Kind = EWarPuff::Smoke;
				New.Seconds = 1.f;
				New.Size = 25.f;
				New.Grown = 70.f;
				New.Strength = 0.35f;
				Puff(New);
			}
		}
	}
	LampsLit = 0;
	for (int32 Index = Breaths.Num() - 1; Index >= 0; --Index)
	{
		FBreath& Each = Breaths[Index];
		const float Part = float(Now() - Each.Began) / (Each.Seconds + Each.Flight);
		if (Part >= 1.f || (Each.bOwned && !(Each.By.IsValid() && Each.By->IsAlive())))
		{
			Breaths.RemoveAtSwap(Index);
			continue;
		}
		Pour(Each, DeltaTime);
	}
	for (int32 Index = LampsLit; Index < Lamps.Num(); ++Index)
	{
		Lamps[Index]->SetVisibility(false);
	}
	for (int32 Index = Crumbles.Num() - 1; Index >= 0; --Index)
	{
		FCrumbling& Each = Crumbles[Index];
		if (Each.Ends <= Now())
		{
			Crumbles.RemoveAtSwap(Index);
			continue;
		}
		const float Size = FMath::Clamp(Each.Radius / 300.f, 0.6f, 2.f);
		for (int32 Count = Due(Each.Owed, 90.f); Count > 0; --Count)
		{
			const float Turn = FMath::FRand() * UE_TWO_PI;
			const FVector Out(FMath::Cos(Turn), FMath::Sin(Turn), 0.f);
			FWarPuff New;
			New.Kind = EWarPuff::Dust;
			New.At = Each.At + Out * Each.Radius * FMath::FRandRange(0.5f, 1.1f) + FVector(0.f, 0.f, FMath::FRandRange(20.f, 160.f) * Size);
			New.Speed = Out * FMath::FRandRange(60.f, 260.f) * Size + FVector(0.f, 0.f, FMath::FRandRange(30.f, 150.f));
			New.Seconds = FMath::FRandRange(1.4f, 2.8f);
			New.Size = 110.f * Size;
			New.Grown = FMath::FRandRange(260.f, 420.f) * Size;
			New.Strength = 0.8f;
			if (Count % 5 == 0)
			{
				New.Speed = Out * FMath::FRandRange(120.f, 420.f) + FVector(0.f, 0.f, FMath::FRandRange(200.f, 520.f)); // pieces that fly off
				New.Falls = 980.f;
				New.Seconds = FMath::FRandRange(0.7f, 1.2f);
				New.Size = New.Grown = FMath::FRandRange(12.f, 32.f) * Size;
				New.Strength = 2.f;
			}
			Puff(New);
		}
	}
	for (int32 Index = Fires.Num() - 1; Index >= 0; --Index)
	{
		FBurning& Each = Fires[Index];
		const UWarBody* Body = Each.Body.Get();
		if (!Body || Each.Ends <= Now())
		{
			Fires.RemoveAtSwap(Index);
			continue;
		}
		const float Left = FMath::Min(float(Each.Ends - Now()), 1.f); // it dies down
		// Flames that climb from the body and go along with it, some before and some behind it.
		Each.Going = FMath::Lerp(Each.Going, (Body->Place() - Each.Was) / FMath::Max(DeltaTime, 0.001f), 0.25f);
		Each.Was = Body->Place();
		const bool bLies = !Body->IsAlive();
		const FVector Foot = GroundUnder(*Body);
		const float Half = FMath::Clamp(float(Body->Place().Z - Foot.Z), 50.f, 150.f);
		for (int32 Count = Due(Each.Owed, 9.f); Count > 0; --Count)
		{
			FWarPuff New;
			New.Kind = EWarPuff::Lick;
			New.At = Foot + (bLies ? Aside(Half * 0.8f, 0.f) : Aside(Half * 0.38f, Half * FMath::FRandRange(0.1f, 1.f)));
			New.Speed = bLies ? FVector::ZeroVector : Each.Going.GetClampedToMaxSize(600.f);
			New.Seconds = FMath::FRandRange(0.55f, 0.95f);
			New.Size = New.Grown = Half * FMath::Lerp(0.55f, 1.5f, FMath::Square(FMath::FRand())) * (0.45f + 0.55f * Left);
			Puff(New);
			if (Count % 2 == 0 || FMath::FRand() < 0.35f)
			{
				New.Kind = EWarPuff::Smoke;
				New.At = Foot + Aside(15.f, bLies ? 40.f : Half * 2.f);
				New.Speed = Aside(25.f, FMath::FRandRange(130.f, 210.f));
				New.Seconds = 1.6f;
				New.Size = 30.f;
				New.Grown = 120.f;
				New.Strength = 0.35f;
				Puff(New);
				New.Kind = EWarPuff::Spark;
				New.Speed = Aside(60.f, FMath::FRandRange(120.f, 260.f));
				New.Falls = -60.f;
				New.Size = 3.f;
				New.Grown = 1.f;
				Puff(New);
			}
		}
	}
	for (UInstancedStaticMeshComponent* Each : {Puffs.Get(), Marks.Get()})
	{
		if (Each)
		{
			Each->MarkRenderInstancesDirty();
		}
	}
}

void UWarEffects::Lay(AActor& Body)
{
	Body.SetLifeSpan(LieSeconds);
	Fallen.RemoveAll([](const TWeakObjectPtr<AActor>& Each) { return !Each.IsValid(); });
	Fallen.Add(&Body);
	while (Fallen.Num() > FMath::Max(MostFallen, 1))
	{
		Fallen[0]->SetLifeSpan(0.1f); // not now: the rules may still be looking at it
		Fallen.RemoveAt(0);
	}
}

void UWarEffects::Trail(const FWarShot& Shot)
{
	if (UWarSight::Hides(GetWorld(), Shot.From) && UWarSight::Hides(GetWorld(), Shot.To))
	{
		return;
	}
	if (!Lines)
	{
		Lines = Pool(TEXT("M_FxTrail"), TEXT("Plane"), MostLines, LineNumbers);
		Drawn.SetNum(MostLines);
	}
	const int32 Index = NextLine;
	NextLine = (NextLine + 1) % MostLines;
	if (const uint32* Old = Flying.FindKey(Index))
	{
		Flying.Remove(uint32(*Old)); // more arrows in the air than lines
	}
	Flying.Add(Shot.Id, Index);
	FLine& New = Drawn[Index];
	New.From = Shot.From;
	New.To = Shot.To;
	New.Born = Now() - Shot.Seen;
	New.Seconds = FMath::Max(Shot.Seconds, 0.01f);
	New.Ends = New.Born + New.Seconds;
	New.Top = Shot.Kind->Arc * FVector::Dist2D(Shot.From, Shot.To);
	New.Width = Shot.Kind->Id == TEXT("bolt") ? 9.f : 6.f;
	New.Tail = FMath::Clamp(1300.f / FMath::Max(Shot.Kind->Speed, 1.f), 0.16f, 0.25f); // some 13 m of the way
	WriteTrail(Index);
	const FVector Middle = (New.From + New.To) / 2.0;
	Lines->UpdateInstanceTransform(Index, FTransform(FQuat::Identity, Middle, FVector(FVector::Dist2D(New.From, New.To) / 100.f + 1.f)), true, false, true);
}

void UWarEffects::WriteTrail(int32 Index)
{
	const FLine& Line = Drawn[Index];
	const float Numbers[LineNumbers] = {
		float(Line.From.X), float(Line.From.Y), float(Line.From.Z), float(Line.Born),
		float(Line.To.X), float(Line.To.Y), float(Line.To.Z), Line.Seconds,
		Line.Top, float(Line.Ends), Line.Width, Line.Tail };
	Lines->SetCustomData(Index, Numbers, true);
}

int32 UWarEffects::Trails() const
{
	int32 Count = 0;
	for (const FLine& Each : Drawn)
	{
		Count += Each.Seconds > 0.f && Each.Ends + Each.Tail > Now();
	}
	return Count;
}

EWarBlood UWarEffects::BloodOf(const UWarBody& Body) const
{
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	if (!Unit)
	{
		return EWarBlood::Red;
	}
	const EWarBlood* Own = BloodOfUnit.Find(Unit->UnitType().Id);
	const EWarBlood* Kin = BloodOfRace.Find(Unit->UnitType().Race);
	return Own ? *Own : Kin ? *Kin : EWarBlood::Red;
}

int32 UWarEffects::Blood()
{
	return CVarBlood.GetValueOnGameThread();
}

void UWarEffects::SetBlood(int32 Level)
{
	Level = FMath::Clamp(Level, 0, 2);
	CVarBlood->Set(Level, ECVF_SetByConsole);
	GConfig->SetInt(TEXT("Warlords"), TEXT("Blood"), Level, GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
}
