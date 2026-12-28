#include "Game/Sound/WarClash.h"

#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Sound/WarVolume.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarPlayerController.h"
#include "Game/WarUnit.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

namespace
{
	const FName Flesh(TEXT("flesh")), Any(TEXT("any"));
	constexpr double LongestSeconds = 1.5; // of a sound that is not there, for the count of a crowd
	constexpr float SideReach = 0.7f;      // how far to the side the edge of the view is heard, 0 to 1

	TAutoConsoleVariable<float> Volume(TEXT("warlords.AttackVolume"), 1.f, TEXT("Loudness of blows, shots and what missiles strike, on top of content/effects/attack-sounds.json; 0: none"));
}

bool UWarClash::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarClash::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	UWarCombat* Combat = Collection.InitializeDependency<UWarCombat>();
	UWarMissiles* InTheAir = Collection.InitializeDependency<UWarMissiles>();
	if (!Match || !Combat || !InTheAir || !Read())
	{
		return;
	}
	Combat->OnBlow.AddWeakLambda(this, [this](const UWarBody& By, const UWarBody& Target)
	{
		Play(StrikeOf(By, &Target), Target.Place(), Strike);
	});
	InTheAir->OnStart.AddWeakLambda(this, [this](const FWarShot& Each)
	{
		const UWarBody* By = Each.Shooter.Get();
		if (By && Each.BlastDamage <= 0) // what a dying titan throws is no shot
		{
			Play(StrikeOf(*By, Each.Meant.Get()), Each.From, Shot);
		}
	});
	InTheAir->OnStruck.AddWeakLambda(this, [this](const FWarShot& Each, const UWarBody& Body)
	{
		Play(ImpactOf(Each.Kind->Id, !Body.IsA<UWarUnit>()), Body.Place(), Impact);
	});
	InTheAir->OnEnd.AddWeakLambda(this, [this](const FWarShot& Each, const FVector& At)
	{
		if (Each.Kind->bBursts && Each.Struck.IsEmpty())
		{
			Play(ImpactOf(Each.Kind->Id, true), At, Impact); // a stone is heard on the ground too
		}
	});
}

bool UWarClash::Read()
{
	const FString File = FWarCatalog::ContentFolder() / TEXT("effects/attack-sounds.json");
	FString Text;
	TSharedPtr<FJsonObject> Json;
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json)
	{
		UE_LOG(LogWar, Error, TEXT("fights are silent: cannot read %s"), *File);
		return false;
	}
	const FJsonObject &Loud = *Json->GetObjectField(TEXT("loudness")), &Crowd = *Json->GetObjectField(TEXT("crowd")), &View = *Json->GetObjectField(TEXT("view"));
	Strike = Loud.GetNumberField(TEXT("strike"));
	Shot = Loud.GetNumberField(TEXT("shot"));
	Impact = Loud.GetNumberField(TEXT("impact"));
	Most = Crowd.GetIntegerField(TEXT("most"));
	Gap = Crowd.GetNumberField(TEXT("gap"));
	Pitch = Crowd.GetNumberField(TEXT("pitch"));
	Near = View.GetNumberField(TEXT("near"));
	Far = FMath::Max(View.GetNumberField(TEXT("far")), Near + 0.01);
	for (const auto& Each : Json->GetObjectField(TEXT("weapons"))->Values)
	{
		FWeapon& Weapon = Weapons.Add(FName(FString(Each.Key)));
		const TSharedPtr<FJsonObject>* ByMade;
		if (Each.Value->TryGetObject(ByMade))
		{
			for (const auto& One : (*ByMade)->Values) { Weapon.Add(FName(FString(One.Key)), FName(One.Value->AsString())); }
		}
		else
		{
			Weapon.Add(Any, FName(Each.Value->AsString()));
		}
	}
	for (const auto& Each : Json->GetObjectField(TEXT("missiles"))->Values)
	{
		const TSharedPtr<FJsonObject> On = Each.Value->AsObject();
		Missiles.Add(FName(FString(Each.Key)), {FName(On->GetStringField(TEXT("unit"))), FName(On->GetStringField(TEXT("building")))});
	}
	for (const auto& Each : Json->GetObjectField(TEXT("units"))->Values)
	{
		const TArray<TSharedPtr<FJsonValue>>& Kit = Each.Value->AsArray();
		if (Kit.Num() == 2) { Units.Add(FName(FString(Each.Key)), {FName(Kit[0]->AsString()), FName(Kit[1]->AsString())}); }
	}
	const FJsonObject& Houses = *Json->GetObjectField(TEXT("buildings"));
	Walls = FName(Houses.GetStringField(TEXT("made")));
	for (const TSharedPtr<FJsonValue>& Each : Houses.GetArrayField(TEXT("wood"))) { Wooden.Add(FName(Each->AsString())); }
	for (const auto& Each : Houses.GetObjectField(TEXT("weapons"))->Values) { Towers.Add(FName(FString(Each.Key)), FName(Each.Value->AsString())); }
	return true;
}

void UWarClash::Load()
{
	if (bLoaded || !GetWorld()->GetAudioDeviceRaw())
	{
		return;
	}
	bLoaded = true;
	TSet<FName> Names;
	for (const auto& Weapon : Weapons) { for (const auto& Each : Weapon.Value) { Names.Add(Each.Value); } }
	for (const auto& Each : Missiles) { Names.Add(Each.Value.Key); Names.Add(Each.Value.Value); }
	int32 Missing = 0;
	for (const FName Name : Names)
	{
		const FString Path = FString::Printf(TEXT("/Game/Warlords/Attack/%s.%s"), *Name.ToString(), *Name.ToString());
		USoundBase* Sound = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		Missing += !Sound;
		if (Sound) { Sounds.Add(Name, Sound); }
	}
	UE_CLOG(Missing > 0, LogWar, Warning, TEXT("%d sounds of a fight are missing: run scripts/make_attack_sounds.py and ue/import_attack_sounds.py"), Missing);
	Sides = NewObject<USoundAttenuation>(this);
	Sides->Attenuation.bAttenuate = false; // Nearness does it: the eye of the view is far away from all
	Sides->Attenuation.bSpatialize = true;
}

void UWarClash::Listen(AWarPlayerController& New)
{
	Player = &New;
	Load();
}

FName UWarClash::MadeOf(const UWarBody* Body) const
{
	if (!Body)
	{
		return Flesh;
	}
	if (!Body->IsA<UWarUnit>())
	{
		static const FName Wood(TEXT("wood"));
		return Wooden.Contains(Body->Type) ? Wood : Walls;
	}
	const FKit* Kit = Units.Find(Body->Type);
	return Kit ? Kit->Made : Flesh;
}

FName UWarClash::Of(FName Weapon, FName Made) const
{
	const FWeapon* Known = Weapons.Find(Weapon);
	const FName* Sound = Known ? Known->Find(Made) : nullptr;
	Sound = Known && !Sound ? Known->Find(Any) : Sound;
	return Sound ? *Sound : FName();
}

FName UWarClash::StrikeOf(const UWarBody& By, const UWarBody* Target) const
{
	if (!By.IsA<UWarUnit>())
	{
		return Of(Towers.FindRef(By.Type), MadeOf(Target));
	}
	if (const FKit* Kit = Units.Find(By.Type))
	{
		return Of(Kit->Weapon, MadeOf(Target));
	}
	// A new unit, or a hero under a name of his own: by the damage it does.
	static const FName Of_[] = {TEXT("spear"), TEXT("blunt"), TEXT("blade"), TEXT("fire"), TEXT("spell")};
	static_assert(UE_ARRAY_COUNT(Of_) == War::DamageTypes);
	const FWarSheet* Sheet = By.Sheet();
	const EWarDamage Kind = Sheet ? Sheet->DamageType : EWarDamage::Crushing;
	const bool bBow = Sheet && Sheet->Range > 0 && Kind != EWarDamage::Fire && Kind != EWarDamage::Magic;
	return Of(bBow ? FName(TEXT("bow")) : Of_[int32(Kind)], MadeOf(Target));
}

FName UWarClash::ImpactOf(FName Missile, bool bBuilding) const
{
	const TPair<FName, FName>* On = Missiles.Find(Missile);
	return !On ? FName() : bBuilding ? On->Value : On->Key;
}

float UWarClash::Nearness(const FVector& At) const
{
	const AWarCameraPawn* Eye = Player.IsValid() ? Cast<AWarCameraPawn>(Player->GetPawn()) : nullptr;
	if (!Eye || UWarSight::Hides(GetWorld(), At))
	{
		return 0.f;
	}
	const float Away = FVector::Dist2D(Eye->GetActorLocation(), At) / FMath::Max(Eye->Width(), 1.f);
	return FMath::Clamp((Far - Away) / (Far - Near), 0.f, 1.f);
}

void UWarClash::Play(FName Name, const FVector& At, float Loud)
{
	const float There = Name.IsNone() ? 0.f : Nearness(At);
	Loud *= There * FMath::Max(Volume.GetValueOnGameThread(), 0.f) * War::Loudness(EWarVolume::Attacks);
	if (Loud <= 0.f)
	{
		return;
	}
	const double Now = GetWorld()->GetRealTimeSeconds();
	Ends.RemoveAllSwap([Now](double End) { return End <= Now; });
	double& Before = Last.FindOrAdd(Name, -1000.0);
	if (Now < Before + Gap || Ends.Num() >= Most)
	{
		return; // in a crowd nobody misses it
	}
	Before = Now;
	USoundBase* Sound = Sounds.FindRef(Name);
	Loud /= FMath::Sqrt(1.f + Ends.Num() / 4.f); // many at once are louder, but not so many times
	Ends.Add(Now + (Sound ? FMath::Min(double(Sound->GetDuration()), LongestSeconds) : LongestSeconds));
	OnHeard.Broadcast(Name, Loud);
	UE_LOG(LogWar, Verbose, TEXT("Attack: %s %.3f"), *Name.ToString(), Loud);
	if (Sound && Sides)
	{
		const FVector Off = At - Player->GetPawn()->GetActorLocation();
		FVector Ear, Front, Right;
		Player->GetAudioListenerPosition(Ear, Front, Right);
		const float Side = FMath::Clamp(FVector::DotProduct(Off, Right) / FMath::Max(CastChecked<AWarCameraPawn>(Player->GetPawn())->Width() / 2.f, 1.f), -1.f, 1.f) * SideReach;
		const FVector From = Ear + (Front * FMath::Sqrt(1.f - Side * Side) + Right * Side) * 1000.f;
		UGameplayStatics::PlaySoundAtLocation(this, Sound, From, FRotator::ZeroRotator, Loud, FMath::FRandRange(1.f - Pitch, 1.f + Pitch), 0.f, Sides);
	}
}

void UWarClash::Try()
{
	if (const APawn* Eye = Player.IsValid() ? Player->GetPawn() : nullptr)
	{
		static const FName Blade(TEXT("blade")), Metal(TEXT("metal"));
		Play(Of(Blade, Metal), Eye->GetActorLocation(), Strike);
	}
}
