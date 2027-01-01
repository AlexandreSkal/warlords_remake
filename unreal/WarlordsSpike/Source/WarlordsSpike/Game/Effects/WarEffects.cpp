#include "Game/Effects/WarEffects.h"
#include "Game/Effects/WarBoulders.h"
#include "Game/Effects/WarShafts.h"
#include "Game/Effects/WarStones.h"

#include "Algo/Count.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarRuins.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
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
#include "RTSUnitClips.h"
#include "RTSUnitRenderer.h"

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
	constexpr int32 MostShocks = 48;
	constexpr int32 ShockNumbers = 8;   // as M_FxShock reads them
	const FName Lightning(TEXT("lightning")), LightningBall(TEXT("lightning-ball"));
	const FLinearColor Blue(0.22f, 0.5f, 1.f);

	/** How wide the card of an Orb is: wider than the ball, by the halo around it (fx_puff_look.ush). */
	float Card(float Radius)
	{
		return Radius * 2.f / 0.72f;
	}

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
		const FWarMissileKind* Kind = Sheet ? FWarArms::Of(*Sheet).Missile : nullptr;
		return Sheet && Sheet->DamageType == EWarDamage::Fire && !(Kind && UWarStones::IsStone(Kind->Id)); // a rock sets nobody alight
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
	const auto Magics = [&](const TCHAR* Name, EWarMagic Colour)
	{
		TArray<FString> Found;
		Json->GetObjectField(TEXT("magic"))->TryGetStringArrayField(Name, Found);
		for (const FString& Each : Found) { MagicOfUnit.Add(FName(Each), Colour); }
	};
	Magics(TEXT("white"), EWarMagic::White);
	Magics(TEXT("black"), EWarMagic::Black);
	for (const auto& [Id, Place] : Json->GetObjectField(TEXT("magic"))->GetObjectField(TEXT("staffs"))->Values)
	{
		Staffs.Add(FName(*FString(Id)), FVector2f(Place->AsArray()[0]->AsNumber(), Place->AsArray()[1]->AsNumber()));
	}
	for (const auto& Each : Json->GetObjectField(TEXT("gaze"))->Values)
	{
		const TSharedPtr<FJsonObject> Gaze = Each.Value->AsObject();
		const TArray<TSharedPtr<FJsonValue>>& HeadBack = Gaze->GetArrayField(TEXT("drawn"));
		Gazers.Add(FName(*FString(Each.Key)), {float(Gaze->GetNumberField(TEXT("size"))), float(Gaze->GetNumberField(TEXT("aside"))) * 100.f,
			FVector2f(HeadBack[0]->AsNumber(), HeadBack[1]->AsNumber()) * 100.f});
	}
	for (const auto& [Id, Size] : Json->GetObjectField(TEXT("blows"))->Values)
	{
		Blows.Add(FName(*FString(Id)), float(Size->AsNumber()));
	}
	for (const auto& [Id, Size] : Json->GetObjectField(TEXT("sweeps"))->Values)
	{
		const TArray<TSharedPtr<FJsonValue>>& End = Json->GetObjectField(TEXT("heads"))->GetArrayField(FString(Id));
		Sweepers.Add(FName(*FString(Id)), {float(Size->AsNumber()), FName(*End[0]->AsString()), FVector(End[1]->AsNumber(), End[2]->AsNumber(), End[3]->AsNumber())});
	}
	for (const auto& [Id, Parts] : Json->GetObjectField(TEXT("falls"))->Values)
	{
		for (const TSharedPtr<FJsonValue>& Each : Parts->AsArray())
		{
			const TArray<TSharedPtr<FJsonValue>>& Part = Each->AsArray();
			FallsOf.FindOrAdd(FName(*FString(Id))).Add({float(Part[0]->AsNumber()), float(Part[1]->AsNumber()), float(Part[2]->AsNumber()), float(Part[3]->AsNumber())});
		}
	}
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
	const TSharedPtr<FJsonObject> Orb = Json->GetObjectField(TEXT("lightning"));
	OrbRadius = Orb->GetNumberField(TEXT("orb"));
	OrbStarts = Orb->GetNumberField(TEXT("starts"));
	OrbBursts = Orb->GetNumberField(TEXT("bursts"));
	BallRadius = Orb->GetNumberField(TEXT("ball"));
	BlueLight = Orb->GetNumberField(TEXT("light"));
	if (UWarExperience* Lessons = Collection.InitializeDependency<UWarExperience>())
	{
		Lessons->OnLevel.AddUObject(this, &UWarEffects::Ascend);
	}
	if (UWarCombat* Combat = Collection.InitializeDependency<UWarCombat>())
	{
		Combat->OnBlow.AddUObject(this, &UWarEffects::Pound);
		Combat->OnWindUp.AddUObject(this, &UWarEffects::WindUp);
	}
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
	const FString Own = FString::Printf(TEXT("/Game/Warlords/Effects/%s.%s"), Shape, Shape);
	Made->SetStaticMesh(FCString::Strncmp(Shape, TEXT("SM_"), 3) == 0 ? LoadObject<UStaticMesh>(nullptr, *Own, nullptr, LOAD_NoWarn | LOAD_Quiet) : WarStandIn::Shape(Shape));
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

bool UWarEffects::Hidden(const FVector& At) const
{
	return !bWitnessed && UWarSight::Hides(GetWorld(), At);
}

int32 UWarEffects::Puff(const FWarPuff& New)
{
	if (Hidden(New.At))
	{
		return INDEX_NONE;
	}
	if (!Puffs)
	{
		Puffs = Pool(TEXT("M_FxPuff"), TEXT("Plane"), MostPuffs, PuffNumbers);
		PuffBorn.Init(0.0, MostPuffs);
	}
	const int32 Index = NextPuff;
	NextPuff = (NextPuff + 1) % MostPuffs;
	PuffBorn[Index] = Now() - New.Age;
	const float Numbers[PuffNumbers] = {
		float(New.At.X), float(New.At.Y), float(New.At.Z), float(Now() - New.Age),
		float(New.Speed.X), float(New.Speed.Y), float(New.Speed.Z), New.Seconds,
		New.Falls, New.Size, New.Grown, float(New.Kind), FMath::FRand(), New.Strength };
	// The material moves it; the mesh only has to be about as large as its way, or it is culled.
	const float Reach = New.Grown * 2.f + New.Speed.Size() * (New.Kind == EWarPuff::Jet || New.Kind == EWarPuff::Bolt || New.Kind == EWarPuff::Beam || New.Kind == EWarPuff::Ribbon ? 2.f : New.Seconds * 0.6f);
	Puffs->SetCustomData(Index, Numbers, false);
	Puffs->UpdateInstanceTransform(Index, FTransform(FQuat::Identity, New.At, FVector(FMath::Max(Reach / 50.f, 1.f))), true, false, true);
	return Index;
}

void UWarEffects::Stain(EWarStain Kind, const FVector& At, float Radius, float Strength, float Spreads, float Seconds, EWarBlood Colour)
{
	if (MostStains <= 0 || Hidden(At))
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
	Marks->UpdateInstanceTransform(Index, FTransform(FQuat::Identity, At, FVector(Radius / 50.f, Radius / 50.f, Kind >= EWarStain::Light ? 3.2f : 0.8f)), true, false, true);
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
	if (FWarArms::Of(Unit->UnitType()).Death)
	{
		// He goes up in lightning, whatever killed him.
		if (Hidden(Body.Place()))
		{
			return;
		}
		FOverload& New = Overloads.AddDefaulted_GetRef();
		New.At = Body.Place();
		New.Ground = Ground;
		New.Born = Now();
		New.Seconds = FWarArms::Of(Unit->UnitType()).Death->Seconds;
		return;
	}
	if (UWarStones::TurnsToStone(By, Body))
	{
		return; // stone does not bleed
	}
	if (const TArray<FPart>* Parts = FallsOf.Find(Unit->Type))
	{
		const FQuat Faces = Unit->GetOwner()->GetActorQuat();
		for (const FPart& Part : *Parts)
		{
			Falling.Add({Ground + Faces.RotateVector(FVector(Part.Ahead, Part.Right, 0.f)), Now() + Part.Seconds, Part.Size});
		}
	}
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

void UWarEffects::Kick(const FVector& At, const FVector& Way)
{
	for (int32 Index = 0; Index < 11; ++Index)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Dust;
		New.At = At + Aside(30.f, 14.f);
		New.Speed = Way * FMath::FRandRange(-190.f, 90.f) + Aside(80.f, FMath::FRandRange(25.f, 95.f));
		New.Seconds = FMath::FRandRange(0.8f, 1.4f);
		New.Age = 0.12f; // to be seen on the first frame
		New.Size = FMath::FRandRange(40.f, 62.f);
		New.Grown = FMath::FRandRange(105.f, 170.f);
		New.Strength = 2.98f; // rags of dust
		Puff(New);
	}
}

void UWarEffects::Plunge(const FVector& Ground)
{
	constexpr int32 Jets = 15;
	for (int32 Index = 0; Index < Jets * 2; ++Index)
	{
		// Two rings of jets round him that lean outwards, so that he is seen between them.
		const bool bTall = Index < Jets;
		const float Turn = (Index + FMath::FRandRange(-0.35f, 0.35f)) * UE_TWO_PI / Jets;
		const FVector Out(FMath::Cos(Turn), FMath::Sin(Turn), 0.f);
		FWarPuff New;
		New.Kind = EWarPuff::Dust;
		New.At = Ground + Out * (bTall ? FMath::FRandRange(48.f, 66.f) : FMath::FRandRange(40.f, 80.f)) - FVector(0.f, 0.f, 6.f);
		New.Speed = (Out * FMath::FRandRange(0.5f, bTall ? 0.9f : 1.6f) + FVector(0.f, 0.f, 1.f)).GetSafeNormal() * 100.f; // only its way
		New.Falls = 170.f;
		New.Seconds = FMath::FRandRange(0.8f, 1.3f);
		New.Size = bTall ? FMath::FRandRange(26.f, 40.f) : FMath::FRandRange(34.f, 52.f);
		New.Grown = bTall ? FMath::FRandRange(95.f, 185.f) : FMath::FRandRange(45.f, 80.f);
		New.Strength = 3.95f; // 3: a jet of earth
		New.Age = 0.03f;
		Puff(New);
	}
	Stain(EWarStain::Dent, Ground, 85.f, 0.35f);
}

void UWarEffects::Pound(const UWarBody& By, const UWarBody& Target)
{
	const float* Size = Blows.Find(By.Type);
	if (!Size)
	{
		return;
	}
	const FVector Way = (By.Place() - Target.Place()).GetSafeNormal2D();
	FVector At = Target.Place() + Way * Target.Radius();
	At.Z = UWarCombat::GroundOf(Target);
	Thud(At, *Size);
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

void UWarEffects::Scrape(const FVector& From, const FVector& To, float Seconds, float Size, float& Owed)
{
	constexpr float EachMetre = 17.f;
	const FVector Went = (To - From) * FVector(1.0, 1.0, 0.0);
	const float Long = Went.Size2D(), Speed = Long / FMath::Max(Seconds, 0.001f);
	const FVector Way = Went.GetSafeNormal2D(), Side(-Way.Y, Way.X, 0.0);
	Owed += Long / 100.f * EachMetre;
	for (; Owed >= 1.f; Owed -= 1.f, ++ScrapedOff)
	{
		const float Back = FMath::FRand(), Push = FMath::FRandRange(0.1f, 0.35f) * FMath::Min(Speed, 2600.f) * Size, Aside = FMath::FRandRange(-1.f, 1.f);
		FWarPuff New;
		New.Kind = EWarPuff::Dust;
		New.At = FMath::Lerp(From, To, Back) + Side * Aside * 22.f * Size;
		if (FMath::FRand() < 0.55f)
		{
			New.At.Z += 14.f;
			New.Speed = Way * Push + Side * Aside * 150.f * Size + FVector(0.f, 0.f, FMath::FRandRange(40.f, 240.f) * Size);
			New.Seconds = FMath::FRandRange(0.7f, 1.3f);
			New.Size = 48.f * Size;
			New.Grown = FMath::FRandRange(120.f, 210.f) * Size;
			New.Strength = 1.f;
			New.Age = (1.f - Back) * Seconds;
		}
		else
		{
			New.Speed = Way * Push * 0.9f + Side * Aside * 160.f * Size + FVector(0.f, 0.f, FMath::FRandRange(260.f, 680.f) * Size);
			New.Falls = 980.f;
			New.Seconds = FMath::FRandRange(0.5f, 0.95f);
			New.Size = New.Grown = FMath::FRandRange(10.f, 26.f) * Size;
			New.Strength = 2.f; // earth
		}
		Puff(New);
	}
}

void UWarEffects::Slump(const FVector& Ground, float Size)
{
	constexpr int32 Round = 20;
	for (int32 Index = 0; Index < Round; ++Index)
	{
		const float Turn = (Index + FMath::FRand() * 0.7f) * UE_TWO_PI / Round;
		const FVector Out(FMath::Cos(Turn), FMath::Sin(Turn), 0.f);
		FWarPuff New;
		New.Kind = EWarPuff::Dust;
		New.At = Ground + Out * FMath::FRandRange(40.f, 90.f) * Size + FVector(0.f, 0.f, 14.f);
		New.Speed = Out * FMath::FRandRange(140.f, 300.f) * Size + FVector(0.f, 0.f, FMath::FRandRange(15.f, 90.f));
		New.Seconds = FMath::FRandRange(0.9f, 1.6f);
		New.Size = 50.f * Size;
		New.Grown = FMath::FRandRange(130.f, 210.f) * Size;
		New.Strength = 0.9f;
		Puff(New);
	}
}

void UWarEffects::WindUp(const UWarBody& By, const UWarBody& Target, float Seconds)
{
	if (!Sweepers.Contains(By.Type))
	{
		return;
	}
	FSweep* Each = Sweeps.FindByPredicate([&](const FSweep& One) { return One.By == &By; });
	FSweep& Mine = Each ? *Each : Sweeps.AddDefaulted_GetRef();
	Mine.By = &By;
	Mine.Ends = Now() + Seconds + 0.45;
}

bool UWarEffects::Swept(const UWarBody& Body, FVector& Ball) const
{
	const FSweeper* Mine = Sweepers.Find(Body.Type);
	const URTSUnitRenderer* Renderer = GetWorld()->GetSubsystem<URTSUnitRenderer>();
	return Mine && Renderer && Body.GetOwner() && Renderer->OnBone(*Body.GetOwner(), Mine->Bone, Mine->Off, Ball);
}

bool UWarEffects::Sweep(FSweep& Each, float DeltaTime)
{
	constexpr float Low = 85.f, Fast = 1000.f; // cm of the middle of the ball over the ground, cm/s: higher or slower it raises nothing
	const UWarUnit* By = Cast<UWarUnit>(Each.By.Get());
	const URTSUnitClips* Clips = By ? By->Clips() : nullptr;
	FVector Ball;
	if (!Clips || Now() > Each.Ends || !Clips->Strikes(Clips->Action) || !Swept(*By, Ball))
	{
		// The clip begins a moment after the wind-up is told.
		Each.bKnown = false;
		return By && Now() <= Each.Ends;
	}
	const FVector Was = Each.Was;
	const bool bKnown = Each.bKnown;
	Each.Was = Ball;
	Each.bKnown = true;
	const float Ground = UWarCombat::GroundOf(*By);
	if (!bKnown || DeltaTime <= 0.f || Ball.Z - Ground > Low || FVector::Dist2D(Ball, Was) / DeltaTime < Fast)
	{
		return true;
	}
	Scrape(FVector(Was.X, Was.Y, Ground), FVector(Ball.X, Ball.Y, Ground), DeltaTime, Sweepers[By->Type].Size, Each.Owed);
	return true;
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
		Drawn[Line].Ends = Drawn[Line].Born + UWarShafts::SeenToStrike(Shot);
		WriteTrail(Line);
	}
	if (Kind == Lightning || Kind == LightningBall)
	{
		TPair<int32, double> Orb;
		if (Balls.RemoveAndCopyValue(Shot.Id, Orb) && PuffBorn[Orb.Key] == Orb.Value)
		{
			Puffs->UpdateInstanceTransform(Orb.Key, FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), true, false, true); // it may strike sooner
		}
		if (Kind == LightningBall)
		{
			const TGuardValue<bool> Seen(bWitnessed, Witnessed.Remove(Shot.Id) > 0);
			Strike(Shot.To, 0.75f, Shot.BlastRadius);
		}
		else
		{
			const UWarUnit* Flier = nullptr;
			const FVector End = BeamEnd(Shot, At, &Flier);
			Beam(Shot.From, End, Flier);
		}
		return;
	}
	if (Kind == TEXT("fire"))
	{
		// One ball for one target; it burns the ground only where it gets down to it.
		FVector Ground = At;
		Ground.Z = Shot.To.Z;
		Blaze(Ground, Shot.Kind->bBursts ? 1.f : 0.6f);
	}
	else if (Kind == TEXT("magic") && !(Shot.By.Sheet && GazerOf(Shot.By.Sheet->Id))) // a gaze has its own: UWarGaze
	{
		Flare(At, Shot.By.Sheet ? MagicOf(Shot.By.Sheet->Id) : EWarMagic::Blue);
	}
	else if (const UWarBoulders* Boulders = GetWorld()->GetSubsystem<UWarBoulders>(); (Kind == TEXT("stone") || Kind == TEXT("rock")) && !(Boulders && Boulders->Draws(Shot)))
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
	if (Shot.Kind->Id == TEXT("magic") && Shot.By.Sheet && Staffs.Contains(Shot.By.Sheet->Id) && !Hidden(Shot.From))
	{
		Flare(SeenAt(Shot, 0.f), MagicOf(Shot.By.Sheet->Id), 0.45f); // the head of the staff lights up
	}
	if (Shot.Kind->Id != LightningBall)
	{
		return;
	}
	if (!Hidden(Shot.From))
	{
		Witnessed.Add(Shot.Id);
	}
	// One orb for the whole way: the card moves it as the rules do, along the same arc.
	const float Seconds = FMath::Max(Shot.Seconds, 0.05f), Top = Shot.Kind->Arc * FVector::Dist2D(Shot.From, Shot.To);
	FWarPuff New;
	New.Kind = EWarPuff::Orb;
	New.At = Shot.From;
	New.Speed = (Shot.To - Shot.From) / Seconds + FVector(0.f, 0.f, 4.f * Top / Seconds);
	New.Falls = 8.f * Top / FMath::Square(Seconds);
	New.Seconds = Seconds + 0.05f;
	New.Size = New.Grown = Card(BallRadius);
	New.Age = -Shot.Wait;
	if (const int32 Index = Puff(New); Index != INDEX_NONE)
	{
		Balls.Add(Shot.Id, {Index, PuffBorn[Index]});
	}
}

FVector UWarEffects::Chest(const UWarUnit& Flier)
{
	FVector Place;
	if (Flier.GetWorld()->GetSubsystem<URTSUnitRenderer>()->Chest(*Flier.GetOwner(), Place))
	{
		return Place;
	}
	// Of its capsule and not GroundOf and TopOf: the blow may have killed it, and the dead are flat to those two.
	const ACharacter* Body = Cast<ACharacter>(Flier.GetOwner());
	return Flier.Place() + FVector(0.f, 0.f, Body ? 0.56f * Body->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 0.f);
}

FVector UWarEffects::BeamEnd(const FWarShot& Shot, const FVector& At, const UWarUnit** Struck)
{
	const auto Flies = [](const TWeakObjectPtr<UWarBody>& Body)
	{
		const UWarUnit* Unit = Cast<UWarUnit>(Body.Get());
		return Unit && Unit->GetWorld()->GetSubsystem<UWarCombat>()->Fighter(*Unit).Arms->bFlies ? Unit : nullptr;
	};
	for (const TWeakObjectPtr<UWarBody>& Each : Shot.Struck)
	{
		if (const UWarUnit* Flier = Flies(Each))
		{
			if (Struck)
			{
				*Struck = Flier;
			}
			return Chest(*Flier);
		}
	}
	if (const UWarUnit* Missed = Shot.Struck.IsEmpty() ? Flies(Shot.Meant) : nullptr)
	{
		// Past it and on into the ground: a flash in the empty air would look like a hit.
		FHitResult Hit;
		if (Missed->GetWorld()->LineTraceSingleByObjectType(Hit, At, Shot.From + (At - Shot.From) * 3.0, FCollisionObjectQueryParams(ECC_WorldStatic)))
		{
			return Hit.ImpactPoint;
		}
	}
	return At;
}

void UWarEffects::Beam(const FVector& From, const FVector& To, const UWarUnit* Flier)
{
	constexpr float Seconds = 0.5f;
	const FVector Way = To - From;
	const float Length = Way.Size();
	if (Length < 1.f)
	{
		return;
	}
	FWarPuff New;
	New.Kind = EWarPuff::Beam;
	New.At = From;
	New.Speed = Way;
	New.Seconds = Seconds;
	New.Size = New.Grown = 150.f;
	New.Strength = 1.f;
	FHeld Held{From, To, Flier};
	Held.Line = Puff(New);
	// Both ends shine: the hammer it leaves and the one it strikes.
	New = FWarPuff();
	New.Kind = EWarPuff::Glow;
	New.Seconds = Seconds * 1.2f;
	for (const bool bEnd : {false, true})
	{
		New.At = bEnd ? To : From;
		New.Size = bEnd ? 190.f : 120.f;
		New.Grown = bEnd ? 260.f : 90.f;
		New.Strength = bEnd ? 1.3f : 1.f;
		Held.Glow = Puff(New);
		Flashes.Add({New.At + FVector(0.f, 0.f, 40.f), Now(), Seconds, bEnd ? 1.3f : 0.7f});
		Flashes.Last().On = bEnd ? Flier : nullptr;
	}
	if (Flier && Held.Line != INDEX_NONE && Held.Glow != INDEX_NONE)
	{
		Held.LineBorn = PuffBorn[Held.Line];
		Held.GlowBorn = PuffBorn[Held.Glow];
		Held.Ends = Now() + New.Seconds;
		Beams.Add(Held);
	}
	// A little of it strays on the way, faint: the eye has to stay on the line.
	for (int32 Index = 0; Index < 5; ++Index)
	{
		const FVector On = From + Way * FMath::FRandRange(0.12f, 0.92f);
		Bolt(On, On + FMath::VRand() * FMath::FRandRange(35.f, 75.f) + Way / Length * 30.f, 28.f, FMath::FRandRange(0.15f, 0.4f), 0.4f);
	}
	for (int32 Index = 0; Index < 5; ++Index)
	{
		Bolt(To, To + FMath::VRand() * FMath::FRandRange(50.f, 110.f), 40.f, FMath::FRandRange(0.12f, Flier ? 0.2f : 0.45f), 0.9f); // a flier is soon somewhere else
	}
	BlueSparks(To, 16, 330.f, 380.f, 4.5f);
	FVector Ground = To;
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByObjectType(Hit, To + FVector(0.f, 0.f, 500.f), To - FVector(0.f, 0.f, 1000.f), FCollisionObjectQueryParams(ECC_WorldStatic)))
	{
		Ground.Z = Hit.ImpactPoint.Z;
	}
	Shock(EWarShock::Creep, Ground, 110.f, Seconds);
	Stain(EWarStain::Scorch, Ground, 55.f, 0.35f, 0.2f); // his blows fall on one place again and again
	Stain(EWarStain::BlueLight, Ground, 330.f, 0.9f, 0.f, Seconds);
}

void UWarEffects::Hold()
{
	Beams.RemoveAll([this](const FHeld& Each) { return Now() >= Each.Ends || !Each.On.IsValid(); });
	for (FHeld& Each : Beams)
	{
		Each.To = Chest(*Each.On);
		const FVector Way = Each.To - Each.From;
		if (PuffBorn[Each.Line] == Each.LineBorn) // else a newer puff has its place
		{
			for (int32 Axis = 0; Axis < 3; ++Axis)
			{
				Puffs->SetCustomDataValue(Each.Line, 4 + Axis, float(Way[Axis]), false);
			}
			Puffs->UpdateInstanceTransform(Each.Line, FTransform(FQuat::Identity, Each.From, FVector((300.0 + Way.Size() * 2.0) / 50.0)), true, false, true);
		}
		if (PuffBorn[Each.Glow] == Each.GlowBorn)
		{
			FTransform At;
			Puffs->GetInstanceTransform(Each.Glow, At, true);
			for (int32 Axis = 0; Axis < 3; ++Axis)
			{
				Puffs->SetCustomDataValue(Each.Glow, Axis, float(Each.To[Axis]), false);
			}
			At.SetLocation(Each.To);
			Puffs->UpdateInstanceTransform(Each.Glow, At, true, false, true);
		}
	}
	for (FFlash& Each : Flashes)
	{
		if (Each.On.IsValid())
		{
			Each.At = Chest(*Each.On) + FVector(0.f, 0.f, 40.f);
		}
	}
}

TArray<FVector> UWarEffects::Held() const
{
	TArray<FVector> Ends;
	for (const FHeld& Each : Beams)
	{
		Ends.Add(Each.To);
	}
	return Ends;
}

void UWarEffects::Bolt(const FVector& From, const FVector& To, float Width, float Seconds, float Strength)
{
	FWarPuff New;
	New.Kind = EWarPuff::Bolt;
	New.At = From;
	New.Speed = To - From;
	New.Size = New.Grown = Width;
	New.Seconds = Seconds;
	New.Strength = Strength;
	Puff(New);
}

void UWarEffects::BlueSparks(const FVector& At, int32 Count, float Speed, float Up, float Size)
{
	for (; Count > 0; --Count)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Spark;
		New.At = At;
		New.Speed = Aside(Speed, FMath::FRandRange(0.2f, 1.f) * Up);
		New.Falls = 700.f;
		New.Seconds = FMath::FRandRange(0.35f, 0.9f);
		New.Size = Size * FMath::FRandRange(0.7f, 1.5f);
		New.Grown = 1.5f;
		New.Strength = 2.f;
		Puff(New);
	}
}

void UWarEffects::Shock(EWarShock Kind, const FVector& At, float Radius, float Seconds)
{
	if (Hidden(At))
	{
		return;
	}
	if (!Shocks)
	{
		Shocks = Pool(TEXT("M_FxShock"), TEXT("Cube"), MostShocks, ShockNumbers);
		RingEnds.Init(0.0, MostShocks);
	}
	const int32 Index = NextShock;
	NextShock = (NextShock + 1) % MostShocks;
	RingEnds[Index] = Kind == EWarShock::Ring ? Now() + Seconds : 0.0;
	const float Numbers[ShockNumbers] = {float(At.X), float(At.Y), float(At.Z), float(Now()), Seconds, Radius, float(Kind), FMath::FRand()};
	Shocks->SetCustomData(Index, Numbers, false);
	// A box over the ground: the material looks through it, so the ring climbs every bump.
	const float Wide = Radius * 1.12f / 50.f;
	Shocks->UpdateInstanceTransform(Index, FTransform(FQuat::Identity, At, FVector(Wide, Wide, 6.f)), true, true, true);
}

int32 UWarEffects::Rings() const
{
	return Algo::CountIf(RingEnds, [this](double Ends) { return Ends > Now(); });
}

void UWarEffects::Strike(const FVector& At, float Size, float Ring)
{
	FVector Ground = At;
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByObjectType(Hit, At + FVector(0.f, 0.f, 500.f), At - FVector(0.f, 0.f, 1000.f), FCollisionObjectQueryParams(ECC_WorldStatic)))
	{
		Ground.Z = Hit.ImpactPoint.Z;
	}
	const FVector Heart = FVector(At.X, At.Y, FMath::Max(At.Z, Ground.Z + 45.f * Size));
	FWarPuff New;
	New.Kind = EWarPuff::Glow;
	New.At = Heart;
	New.Seconds = 0.28f;
	New.Size = 220.f * Size;
	New.Grown = 480.f * Size;
	New.Strength = 1.3f;
	Puff(New);
	New.Kind = EWarPuff::Orb;
	New.Seconds = 0.3f;
	New.Size = 90.f * Size;
	New.Grown = 330.f * Size;
	New.Strength = 2.f;
	Puff(New);
	// Bolts that run out over the ground and some that stand up.
	const int32 Bolts = 9;
	for (int32 Index = 0; Index < Bolts; ++Index)
	{
		const float Turn = (Index + FMath::FRand() * 0.8f) / Bolts * UE_TWO_PI;
		const FVector Out(FMath::Cos(Turn), FMath::Sin(Turn), 0.f);
		const bool bUp = Index % 3 == 0;
		const FVector To = (bUp ? Heart : Ground) + Out * FMath::FRandRange(110.f, 260.f) * Size + FVector(0.f, 0.f, bUp ? FMath::FRandRange(60.f, 190.f) * Size : 12.f);
		Bolt(Heart, To, 75.f * Size, FMath::FRandRange(0.14f, 0.34f));
	}
	BlueSparks(Heart, Ring > 0.f ? 26 : 14, 520.f * Size, 520.f, 5.5f);
	New = FWarPuff();
	for (int32 Index = 0; Index < 3; ++Index)
	{
		New.Kind = EWarPuff::Smoke;
		New.At = Ground + Aside(45.f * Size, 35.f);
		New.Speed = Aside(40.f, FMath::FRandRange(60.f, 130.f));
		New.Seconds = FMath::FRandRange(1.2f, 2.f);
		New.Size = 60.f * Size;
		New.Grown = 180.f * Size;
		New.Strength = 0.3f;
		Puff(New);
	}
	Shock(EWarShock::Creep, Ground, 210.f * Size, 0.7f);
	Stain(EWarStain::Scorch, Ground, 115.f * Size, 0.8f, 0.2f);
	Stain(EWarStain::BlueLight, Ground, 480.f * Size, 1.f, 0.f, 0.5f);
	Flashes.Add({Heart + FVector(0.f, 0.f, 60.f), Now(), 0.4f, 1.2f * Size});
	if (Ring > 0.f)
	{
		// The ball stays where it fell and shrinks while the ring runs from it, as in WBC2 (EZ06).
		New = FWarPuff();
		New.Kind = EWarPuff::Orb;
		New.At = Ground + FVector(0.f, 0.f, BallRadius * 1.5f);
		New.Seconds = 1.f;
		New.Size = Card(BallRadius * 1.5f);
		New.Grown = Card(BallRadius * 0.2f);
		Puff(New);
		Shock(EWarShock::Ring, Ground, Ring, 1.15f);
		// Sparks run with the ring.
		for (int32 Index = 0; Index < 30; ++Index)
		{
			const float Turn = (Index + FMath::FRand()) / 30.f * UE_TWO_PI;
			New = FWarPuff();
			New.Kind = EWarPuff::Spark;
			New.At = Ground + FVector(0.f, 0.f, 15.f);
			New.Speed = FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.f) * Ring * FMath::FRandRange(0.9f, 1.5f) + FVector(0.f, 0.f, FMath::FRandRange(90.f, 260.f));
			New.Falls = 500.f;
			New.Seconds = FMath::FRandRange(0.45f, 0.75f);
			New.Size = FMath::FRandRange(5.f, 9.f);
			New.Grown = 2.f;
			New.Strength = 2.f;
			Puff(New);
		}
	}
}

EWarMagic UWarEffects::MagicOf(FName Type) const
{
	const EWarMagic* Own = MagicOfUnit.Find(Type);
	return Own ? *Own : EWarMagic::Blue;
}

FVector UWarEffects::SeenAt(const FWarShot& Shot, float Time) const
{
	const FVector Flies = Shot.At(Time);
	const FVector2f* Staff = Shot.By.Sheet ? Staffs.Find(Shot.By.Sheet->Id) : nullptr;
	const float Joins = FMath::Min(0.3f, Shot.Seconds * 0.7f); // seconds until it is on its way
	if (!Staff || Time >= Joins)
	{
		return Flies;
	}
	const FVector Way = Shot.To - Shot.From;
	FVector Head = Way.GetSafeNormal2D() * FMath::Min(Staff->X, float(Way.Size2D()) * 0.6f); // never beyond one who stands close
	const UWarBody* By = Shot.Shooter.Get();
	Head.Z = By ? UWarCombat::GroundOf(*By) + Staff->Y - Shot.From.Z : 0.f;
	return Flies + Head * (1.f - FMath::SmoothStep(0.f, Joins, Time));
}

void UWarEffects::Weave(const FWarShot& Shot, float DeltaTime)
{
	const EWarMagic Colour = Shot.By.Sheet ? MagicOf(Shot.By.Sheet->Id) : EWarMagic::Blue;
	const auto Piece = [&](const FVector& At, const FVector& Speed, float Seconds, float Size, float Grown, float Strength)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Magic;
		New.At = At;
		New.Speed = Speed;
		New.Seconds = Seconds;
		New.Size = Size;
		New.Grown = Grown;
		New.Strength = float(Colour) + Strength;
		Puff(New);
	};
	const FVector Way = (SeenAt(Shot, Shot.Seen + 0.01f) - SeenAt(Shot, Shot.Seen - 0.01f)).GetSafeNormal();
	const FVector Across = FVector::CrossProduct(Way, FVector::UpVector).GetSafeNormal(), Up = FVector::CrossProduct(Across, Way);
	const float Gap = 9.f / FMath::Max(Shot.Kind->Speed, 1.f); // close enough to be one tail
	for (float Back = FMath::FRand() * Gap; Back < DeltaTime; Back += Gap)
	{
		const float Time = FMath::Max(Shot.Seen - Back, 0.f);
		const FVector At = SeenAt(Shot, Time);
		Piece(At, FVector::ZeroVector, 0.14f, 58.f, 26.f, 0.9f);
		// Two strands that wind round its way and come apart behind it.
		for (const float Turn : {0.f, UE_PI})
		{
			const FVector Out = Across * FMath::Cos(Time * 26.f + Turn) + Up * FMath::Sin(Time * 26.f + Turn);
			// Uneven, or they read as strings of beads.
			Piece(At + Out * FMath::FRandRange(11.f, 18.f) + Way * FMath::FRandRange(-6.f, 6.f), Out * 34.f + Aside(24.f), FMath::Square(FMath::FRandRange(0.36f, 0.76f)),
				FMath::FRandRange(12.f, 32.f), 5.f, FMath::FRandRange(0.35f, 0.75f));
		}
	}
}

void UWarEffects::Flare(const FVector& At, EWarMagic Colour, float Size)
{
	const auto Many = [&](int32 Count, TFunctionRef<void(FWarPuff&)> Shape)
	{
		for (; Count > 0; --Count)
		{
			FWarPuff New;
			New.Kind = EWarPuff::Magic;
			New.At = At;
			New.Strength = 0.8f;
			Shape(New);
			New.Strength += float(Colour);
			Puff(New);
		}
	};
	Many(1, [&](FWarPuff& New) { New.Seconds = 0.28f; New.Size = 90.f * Size; New.Grown = 230.f * Size; New.Strength = 0.95f; });
	Many(16, [&](FWarPuff& New) // wisps that fly apart and curl up
	{
		const FVector Out = Aside(1.f);
		New.At += Out * 14.f * Size;
		New.Speed = Out * FMath::FRandRange(120.f, 330.f) * Size + FVector(0.f, 0.f, FMath::FRandRange(-30.f, 170.f) * Size);
		New.Falls = -60.f;
		New.Seconds = FMath::FRandRange(0.3f, 0.7f);
		New.Size = 48.f * Size;
		New.Grown = FMath::FRandRange(14.f, 80.f) * Size;
	});
	Many(12, [&](FWarPuff& New) // motes that stay in the air for a moment
	{
		New.At += Aside(45.f * Size, FMath::FRandRange(-40.f, 40.f) * Size);
		New.Speed = Aside(26.f, FMath::FRandRange(30.f, 110.f));
		New.Seconds = FMath::FRandRange(0.7f, 1.3f);
		New.Size = FMath::FRandRange(7.f, 15.f) * Size;
		New.Grown = 3.f;
		New.Strength = 0.95f;
	});
	const FLinearColor Lights[] = {Blue, FLinearColor(1.f, 0.85f, 0.55f), FLinearColor(0.5f, 0.16f, 1.f), FLinearColor(1.f, 0.08f, 0.04f), FLinearColor(1.f, 0.96f, 0.9f)};
	Flashes.Add({At + FVector(0.f, 0.f, 40.f), Now(), 0.4f, 0.55f * Size, Lights[int32(Colour)]});
}

void UWarEffects::Flash(const FVector& At, float Seconds, float Strength, const FLinearColor& Colour)
{
	if (!Hidden(At))
	{
		Flashes.Add({At, Now(), Seconds, Strength, Colour});
	}
}

void UWarEffects::Ascend(const UWarUnit& Unit)
{
	if (!Unit.IsOnMap() || Hidden(Unit.Place()))
	{
		return;
	}
	const float Wide = FMath::Max(Unit.Radius(), 40.f);
	FVector Foot = Unit.Place();
	Foot.Z = UWarCombat::GroundOf(Unit);
	const float High = UWarCombat::TopOf(Unit) - Foot.Z;
	Stain(EWarStain::GoldLight, Foot, Wide * 1.4f + 130.f, 1.f, 0.f, 1.9f);
	for (int32 Index = 0; Index < 42; ++Index)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Magic;
		New.At = Foot + Aside(Wide * FMath::FRandRange(0.8f, 1.6f), 10.f);
		New.Speed = Aside(8.f, High * FMath::FRandRange(0.7f, 1.3f));
		New.Seconds = FMath::FRandRange(0.8f, 1.5f);
		New.Age = -FMath::FRandRange(0.f, 0.8f); // one after the other
		New.Size = FMath::FRandRange(13.f, 24.f);
		New.Grown = 9.f;
		New.Strength = 0.95f + float(EWarMagic::White);
		Puff(New);
	}
	Flashes.Add({Foot + FVector(0.f, 0.f, High * 0.5f), Now(), 0.9f, 0.45f, FLinearColor(1.f, 0.78f, 0.42f)});
}

void UWarEffects::Crackle(const FWarShot& Shot, float DeltaTime)
{
	const FVector At = Shot.At(Shot.Seen);
	const TGuardValue<bool> Seen(bWitnessed, Witnessed.Contains(Shot.Id));
	const float Gap = 14.f / FMath::Max(Shot.Kind->Speed, 1.f); // close enough to be one tail
	for (float Back = FMath::FRand() * Gap; Back < DeltaTime; Back += Gap)
	{
		FWarPuff New;
		New.Kind = EWarPuff::Glow;
		New.At = Shot.At(FMath::Max(Shot.Seen - Back, 0.f));
		New.Seconds = 0.42f;
		New.Size = BallRadius * 2.2f;
		New.Grown = BallRadius * 0.4f;
		New.Strength = 0.22f;
		Puff(New);
	}
	for (float Back = FMath::FRand() * 0.02f; Back < DeltaTime; Back += 0.02f)
	{
		if (FMath::FRand() < 0.6f)
		{
			BlueSparks(Shot.At(FMath::Max(Shot.Seen - Back, 0.f)), 1, 130.f, 90.f, 2.5f);
		}
		if (FMath::FRand() < 0.75f)
		{
			Bolt(At, At + FMath::VRand() * BallRadius * FMath::FRandRange(1.4f, 2.8f), BallRadius * 0.9f, 0.08f);
		}
	}
}

bool UWarEffects::Grow(FOverload& Each, float DeltaTime)
{
	const TGuardValue<bool> Seen(bWitnessed, true); // or it would not have begun
	const float Time = float(Now() - Each.Born);
	const float Draws = FMath::Max(Each.Seconds - 0.1f, OrbStarts + 0.1f); // it draws in just before it bursts
	FWarPuff Ball;
	Ball.Kind = EWarPuff::Orb;
	Ball.At = Each.At;
	if (Each.Stage == 0 && Time >= OrbStarts)
	{
		++Each.Stage;
		Ball.Seconds = Draws - OrbStarts;
		Ball.Size = Card(OrbRadius * 0.14f);
		Ball.Grown = Card(OrbRadius);
		Puff(Ball);
	}
	if (Each.Stage == 1 && Time >= Draws)
	{
		++Each.Stage;
		Ball.Seconds = FMath::Max(Each.Seconds - Draws, 0.02f) + 0.02f;
		Ball.Size = Card(OrbRadius);
		Ball.Grown = Card(OrbRadius * 0.4f);
		Puff(Ball);
	}
	if (Time >= Each.Seconds)
	{
		Ball.Seconds = 0.42f;
		Ball.Size = Card(OrbRadius * 0.6f);
		Ball.Grown = Card(OrbBursts);
		Ball.Strength = 2.f;
		Puff(Ball);
		Ball.Kind = EWarPuff::Glow;
		Ball.Seconds = 0.3f;
		Ball.Size = OrbBursts * 1.7f;
		Ball.Grown = OrbBursts * 2.7f;
		Ball.Strength = 2.2f;
		Puff(Ball);
		for (int32 Index = 0; Index < 13; ++Index)
		{
			const float Turn = (Index + FMath::FRand() * 0.8f) / 13.f * UE_TWO_PI;
			const FVector Out = FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.f) * OrbBursts * FMath::FRandRange(0.7f, 1.15f);
			Bolt(Each.At, Index % 2 ? Each.Ground + Out : Each.At + Out + FVector(0.f, 0.f, FMath::FRandRange(-0.2f, 0.7f) * OrbBursts), 130.f, FMath::FRandRange(0.2f, 0.45f));
		}
		BlueSparks(Each.At, 70, 900.f, 650.f, 6.f);
		Shock(EWarShock::Ring, Each.Ground, OrbBursts * 1.35f, 0.6f);
		Shock(EWarShock::Creep, Each.Ground, OrbBursts, 0.9f);
		Stain(EWarStain::Scorch, Each.Ground, OrbBursts * 0.85f, 0.9f, 0.2f);
		Stain(EWarStain::BlueLight, Each.Ground, OrbBursts * 3.f, 1.f, 0.f, 0.6f);
		Flashes.Add({Each.At, Now(), 0.5f, 3.f});
		for (int32 Index = 0; Index < 7; ++Index)
		{
			FWarPuff New;
			New.Kind = EWarPuff::Smoke;
			New.At = Each.Ground + Aside(120.f, 50.f);
			New.Speed = Aside(60.f, FMath::FRandRange(60.f, 160.f));
			New.Seconds = FMath::FRandRange(1.6f, 2.8f);
			New.Size = 110.f;
			New.Grown = 330.f;
			New.Strength = 0.3f;
			Puff(New);
		}
		return false;
	}
	if (Each.Stage == 0)
	{
		return true;
	}
	const float Part = FMath::Clamp((Time - OrbStarts) / (Draws - OrbStarts), 0.f, 1.f);
	const float Radius = Each.Stage == 1 ? OrbRadius * FMath::Lerp(0.14f, 1.f, 1.f - FMath::Square(1.f - Part)) : OrbRadius * 0.6f;
	Shine(Each.At + FVector(0.f, 0.f, 40.f), (0.4f + Part) * FMath::FRandRange(0.8f, 1.2f), Blue);
	for (int32 Count = DueNow(Each.Owed, 45.f, DeltaTime); Count > 0; --Count)
	{
		// Some crawl on the ball, some leap to the standard and the ground.
		const FVector Out = FMath::VRand(), On = Each.At + Out * Radius;
		const float Seconds = FMath::FRandRange(0.07f, 0.16f);
		if (Count % 3 == 0)
		{
			Bolt(On, Each.Ground + Aside(Radius * 2.1f, 5.f), 70.f, Seconds);
		}
		else if (Count % 3 == 1)
		{
			Bolt(On, Each.At + Aside(70.f, OrbRadius * FMath::FRandRange(1.1f, 1.6f)), 60.f, Seconds);
		}
		else
		{
			Bolt(On, Each.At + (Out + FMath::VRand() * 0.8f).GetSafeNormal() * Radius * 1.08f, 45.f, Seconds);
		}
		BlueSparks(On, 1, 160.f, 160.f, 4.f);
	}
	if (FMath::FRand() < DeltaTime * 5.f)
	{
		Stain(EWarStain::BlueLight, Each.Ground, 420.f * (0.5f + Part * 0.5f), 0.5f, 0.f, 0.3f);
	}
	return true;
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
		Shine(From + Along * 45.f, FMath::FRandRange(0.10f, 0.16f), FLinearColor(1.f, 0.36f, 0.08f), 260.f); // the jaws and the breast are lit by it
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
	const int32 Due = FMath::CeilToInt32(FMath::Min(Struck, Each.Seconds) / BreathSeconds * 15.f) + 3;
	for (; Each.Balls < Due; ++Each.Balls)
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

void UWarEffects::Shine(const FVector& At, float Strength, const FLinearColor& Colour, float Reach)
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
		Lamp->RegisterComponent();
		Lamps.Add(Lamp);
	}
	UPointLightComponent* Lamp = Lamps[LampsLit++];
	Lamp->SetWorldLocation(At);
	Lamp->SetAttenuationRadius(Reach);
	Lamp->SetLightColor(Colour);
	Lamp->SetIntensity((Colour == FLinearColor(1.f, 0.36f, 0.08f) ? BreathLight : BlueLight) * Strength);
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
	Hold();
	Sweeps.RemoveAll([&](FSweep& Each) { return !Sweep(Each, DeltaTime); });
	Falling.RemoveAll([&](const FFall& Each)
	{
		const bool bDown = Now() >= Each.When;
		if (bDown) { Slump(Each.At, Each.Size); }
		return bDown;
	});
	const auto Due = [DeltaTime](float& Owed, float Rate) { return DueNow(Owed, Rate, DeltaTime); };
	for (const FWarShot& Shot : Missiles->InTheAir())
	{
		const bool bFire = Shot.Kind->Id == TEXT("fire"), bStone = Shot.Kind->Id == TEXT("stone");
		if (Shot.Wait > 0.f)
		{
			continue;
		}
		if (Shot.Kind->Id == Lightning)
		{
			continue; // it is there as soon as it leaves: Beam
		}
		if (Shot.Kind->Id == LightningBall)
		{
			Crackle(Shot, DeltaTime);
			continue;
		}
		if (Shot.Kind->Id == TEXT("magic"))
		{
			if (!(Shot.By.Sheet && GazerOf(Shot.By.Sheet->Id))) { Weave(Shot, DeltaTime); }
			continue;
		}
		if (!bFire && !bStone)
		{
			if (UWarShafts::IsShaft(Shot.Kind->Id) && !Flying.Contains(Shot.Id))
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
	for (int32 Index = Overloads.Num() - 1; Index >= 0; --Index)
	{
		if (!Grow(Overloads[Index], DeltaTime))
		{
			Overloads.RemoveAtSwap(Index);
		}
	}
	Flashes.RemoveAll([this](const FFlash& Each) { return Now() - Each.Born >= Each.Seconds; });
	for (int32 Index = Flashes.Num() - 1; Index >= 0; --Index) // the newest first: there are few lamps
	{
		const FFlash& Each = Flashes[Index];
		Shine(Each.At, Each.Strength * FMath::Square(1.f - float(Now() - Each.Born) / Each.Seconds), Each.Colour);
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
	for (UInstancedStaticMeshComponent* Each : {Puffs.Get(), Marks.Get(), Shocks.Get()})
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
		Lines = Pool(TEXT("M_FxTrail"), TEXT("SM_FxBand"), MostLines, LineNumbers);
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
	New.Width = Shot.Kind->Id == TEXT("bolt") ? 20.f : 12.f; // of the air at its end; it is thin behind the feathers
	New.Tail = 0.17f; // the air is calm again after so long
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
