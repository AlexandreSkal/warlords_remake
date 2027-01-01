#include "Game/Weather/WarWeather.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/SkyLightComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/Sound/WarVolume.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarTiming.h"
#include "Game/WarUnit.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RTSCameraComponent.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundBase.h"

namespace
{
	const FName Rules(TEXT("weather-modifier"));
	constexpr int32 MostDrops = 9000;
	constexpr float FlashSeconds = 0.55f;
	constexpr double TrySeconds = 4.0; // of rain to hear how loud it is
	TAutoConsoleVariable<float> Volume(TEXT("warlords.WeatherVolume"), 1.f, TEXT("Loudness of rain and thunder, on top of content/effects/weather.json; 0: none"));
	enum EColumn { ByDay = 1, ByNight, WhenFine, InRain }; // of the table combat-by-race

	/** The row of a race in the table. */
	FString Row(FName Race)
	{
		static const TMap<FName, FString> Names = {{TEXT("barbarians"), TEXT("Barbarian")}, {TEXT("daemons"), TEXT("Daemon")}, {TEXT("dark-dwarves"), TEXT("Dark Dwarf")},
			{TEXT("dark-elves"), TEXT("Dark Elf")}, {TEXT("dwarves"), TEXT("Dwarf")}, {TEXT("fey"), TEXT("Fey")}, {TEXT("high-elves"), TEXT("High Elf")}, {TEXT("humans"), TEXT("Human")},
			{TEXT("minotaurs"), TEXT("Minotaur")}, {TEXT("orcs"), TEXT("Orc")}, {TEXT("undead"), TEXT("Undead")}, {TEXT("wood-elves"), TEXT("Wood Elf")}};
		return Names.FindRef(Race);
	}

	FLinearColor Colour(const FJsonObject& From, const TCHAR* Field)
	{
		const TArray<TSharedPtr<FJsonValue>>* Parts;
		return From.TryGetArrayField(Field, Parts) && Parts->Num() == 3 ? FLinearColor((*Parts)[0]->AsNumber(), (*Parts)[1]->AsNumber(), (*Parts)[2]->AsNumber()) : FLinearColor::White;
	}

	USoundBase* SoundOf(EWarWeatherSound Whose, const FString& Name)
	{
		const FString Path = FString::Printf(TEXT("/Game/Warlords/Weather/%s/%s.%s"), Whose == EWarWeatherSound::Wbc2 ? TEXT("wbc2") : TEXT("ours"), *Name, *Name);
		USoundBase* Sound = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		static bool bTold = false;
		UE_CLOG(!Sound && !bTold, LogWar, Warning, TEXT("no %s: run scripts/ue/import_weather_sounds.py. Rain and thunder are silent"), *Path);
		bTold |= !Sound;
		return Sound;
	}

	UWarWeather* Of(UWorld* World)
	{
		return World ? World->GetSubsystem<UWarWeather>() : nullptr;
	}

	FAutoConsoleCommandWithWorldAndArgs StrikeNow(TEXT("warlords.Lightning"), TEXT("One flash of lightning now (T537)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			if (UWarWeather* Weather = Of(World)) { Weather->Strike(); }
		}));

	FAutoConsoleCommandWithWorldAndArgs Choose(TEXT("warlords.Weather"), TEXT("cycle, day or night, and then fine, rainy, light or storm (T537)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UWarWeather* Weather = Of(World);
			for (int32 Index = 0; Weather && Index < Args.Num(); ++Index)
			{
				for (int32 Each = 0; Each < int32(EWarTime::Count); ++Each)
				{
					if (Args[Index] == UWarWeather::Name(EWarTime(Each))) { Weather->SetTime(EWarTime(Each)); }
				}
				for (int32 Each = 0; Each < int32(EWarSky::Count); ++Each)
				{
					if (Args[Index] == UWarWeather::Name(EWarSky(Each))) { Weather->SetSky(EWarSky(Each)); }
				}
			}
		}));
}

FWarSkyLook FWarSkyLook::Mix(const FWarSkyLook& A, const FWarSkyLook& B, float Share)
{
	FWarSkyLook Made;
	for (float FWarSkyLook::* Each : {&FWarSkyLook::Sun, &FWarSkyLook::Sky, &FWarSkyLook::UnitLight, &FWarSkyLook::Saturation, &FWarSkyLook::Fog,
		&FWarSkyLook::Wet, &FWarSkyLook::Drops, &FWarSkyLook::Opacity, &FWarSkyLook::Rings, &FWarSkyLook::Speed, &FWarSkyLook::Lean})
	{
		Made.*Each = FMath::Lerp(A.*Each, B.*Each, Share);
	}
	Made.SunColour = FMath::Lerp(A.SunColour, B.SunColour, Share);
	Made.Tint = FMath::Lerp(A.Tint, B.Tint, Share);
	return Made;
}

FWarSkyLook FWarSkyLook::Over(const FWarSkyLook& Under) const
{
	FWarSkyLook Made = *this; // the rain itself is only in the upper one
	for (float FWarSkyLook::* Each : {&FWarSkyLook::Sun, &FWarSkyLook::Sky, &FWarSkyLook::UnitLight, &FWarSkyLook::Saturation, &FWarSkyLook::Fog})
	{
		Made.*Each *= Under.*Each;
	}
	Made.SunColour *= Under.SunColour;
	Made.Tint *= Under.Tint;
	return Made;
}

// The rules

void UWarWeather::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	const FWarCatalog& Catalog = FWarCatalog::Get();
	DaySeconds = Catalog.Number(Rules, TEXT("day-minutes")) * 60.f;
	NightSeconds = Catalog.Number(Rules, TEXT("night-minutes")) * 60.f;
	RollSeconds = FMath::Max(Catalog.Number(Rules, TEXT("rain-change-seconds")), 1.0);
	BeginChance = Catalog.Number(Rules, TEXT("rain-begin-chance")) / 100.f;
	EndChance = Catalog.Number(Rules, TEXT("rain-end-chance")) / 100.f;
	StormChance = Catalog.Number(Rules, TEXT("storm-chance")) / 100.f;
	Dice.Initialize(Match ? Match->Dice.GetInitialSeed() + 537 : 537);
	RollAt = RollSeconds;
	ReadLooks();
	if (Match)
	{
		Match->On(EWarPhase::World).AddWeakLambda(this, [this](float)
		{
			if (ChosenSky == EWarSky::Turns && Match->Seconds() >= RollAt)
			{
				Roll();
			}
		});
	}
}

bool UWarWeather::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarWeather::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	int32 Kept = 0;
	if (!FApp::IsUnattended()) // as the player left it (AWarScreen)
	{
		if (GConfig->GetInt(TEXT("Warlords"), TEXT("Time"), Kept, GGameUserSettingsIni))
		{
			SetTime(EWarTime(FMath::Clamp(Kept, 0, int32(EWarTime::Count) - 1)));
		}
		if (GConfig->GetInt(TEXT("Warlords"), TEXT("Weather"), Kept, GGameUserSettingsIni))
		{
			SetSky(EWarSky(FMath::Clamp(Kept, 0, int32(EWarSky::Count) - 1)));
		}
		if (GConfig->GetInt(TEXT("Warlords"), TEXT("WeatherSound"), Kept, GGameUserSettingsIni))
		{
			SetSound(EWarWeatherSound(FMath::Clamp(Kept, 0, int32(EWarWeatherSound::Count) - 1)));
		}
	}
	FString Asked; // the scripts that check and photograph a match keep it fine
	FParse::Value(FCommandLine::Get(), TEXT("WarSky="), Asked);
	for (int32 Each = 0; Each < int32(EWarSky::Count); ++Each)
	{
		if (Asked == Name(EWarSky(Each))) { SetSky(EWarSky(Each)); }
	}
	Load();
}

const TCHAR* UWarWeather::Name(EWarTime Each)
{
	static const TCHAR* Names[] = {TEXT("cycle"), TEXT("day"), TEXT("night")};
	return Names[int32(Each)];
}

const TCHAR* UWarWeather::Name(EWarSky Each)
{
	static const TCHAR* Names[] = {TEXT("turns"), TEXT("fine"), TEXT("light"), TEXT("storm")};
	return Names[int32(Each)];
}

void UWarWeather::SetTime(EWarTime Wanted)
{
	bPicked |= Wanted != Chosen;
	Chosen = Wanted;
}

void UWarWeather::SetSky(EWarSky Wanted)
{
	bPicked = true;
	ChosenSky = Wanted;
	if (Wanted == EWarSky::Turns) // from the weather there is
	{
		RollAt = (Match ? Match->Seconds() : 0.0) + RollSeconds;
	}
	else
	{
		Falls = Wanted == EWarSky::Light ? EWarRain::Light : Wanted == EWarSky::Storm ? EWarRain::Storm : EWarRain::None;
	}
	StrikeAt = GetWorld()->GetTimeSeconds() + FirstBolt;
}

void UWarWeather::Roll()
{
	RollAt = (Match ? Match->Seconds() : 0.0) + RollSeconds;
	const EWarRain Was = Falls;
	const bool bRains = Was == EWarRain::None ? Dice.FRand() < BeginChance : Dice.FRand() >= EndChance;
	Falls = !bRains ? EWarRain::None : Dice.FRand() < StormChance ? EWarRain::Storm : EWarRain::Light;
	if (Falls != Was)
	{
		UE_LOG(LogWar, Display, TEXT("Weather at %.0f s: %s"), Match ? Match->Seconds() : 0.0, bRains ? Name(Falls == EWarRain::Storm ? EWarSky::Storm : EWarSky::Light) : Name(EWarSky::Fine));
		StrikeAt = GetWorld()->GetTimeSeconds() + FirstBolt;
	}
}

bool UWarWeather::IsNight() const
{
	if (Chosen != EWarTime::Cycle)
	{
		return Chosen == EWarTime::Night;
	}
	const double Whole = DaySeconds + NightSeconds;
	return Match && NightSeconds > 0.f && FMath::Fmod(Match->Seconds() + Shift + 0.001, Whole) >= DaySeconds;
}

bool UWarWeather::CanClear() const
{
	return (IsNight() && Chosen == EWarTime::Cycle) || (Falls != EWarRain::None && ChosenSky == EWarSky::Turns);
}

void UWarWeather::Darken(bool bNight)
{
	if (bNight && !IsNight())
	{
		Turn();
	}
	if (ChosenSky == EWarSky::Turns)
	{
		Falls = EWarRain::Storm;
		RollAt = (Match ? Match->Seconds() : 0.0) + RollSeconds;
		StrikeAt = GetWorld()->GetTimeSeconds() + FirstBolt;
	}
}

void UWarWeather::Clear()
{
	if (IsNight())
	{
		Turn();
	}
	if (ChosenSky == EWarSky::Turns)
	{
		Falls = EWarRain::None;
		RollAt = (Match ? Match->Seconds() : 0.0) + RollSeconds;
	}
}

bool UWarWeather::Turn()
{
	const double Whole = DaySeconds + NightSeconds;
	if (!Match || Chosen != EWarTime::Cycle || NightSeconds <= 0.f || DaySeconds <= 0.f)
	{
		return false;
	}
	const double Goal = IsNight() ? Whole : DaySeconds;
	Shift = FMath::Fmod(Shift + Goal - FMath::Fmod(Match->Seconds() + Shift, Whole) + Whole, Whole);
	return true;
}

int32 UWarWeather::CombatOf(FName Race) const
{
	static const FWarTable* Table = FWarCatalog::Get().Table(Rules, TEXT("combat-by-race"));
	const FString Mine = Row(Race);
	return !Table || Mine.IsEmpty() ? 0 : FMath::RoundToInt32(Table->At(Mine, IsNight() ? ByNight : ByDay) + Table->At(Mine, Falls == EWarRain::None ? WhenFine : InRain));
}

int32 UWarWeather::CombatOf(const UWarBody& Body) const
{
	static const FName TagHero(TEXT("hero"));
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	if (!Unit)
	{
		return 0;
	}
	const AWarSide* Side = Unit->Has(TagHero) && Match ? Match->Side(Body.GetSide()) : nullptr;
	return CombatOf(Side ? Side->Race : Unit->UnitType().Race);
}

// The look

void UWarWeather::ReadLooks()
{
	const FString File = FWarCatalog::ContentFolder() / TEXT("effects/weather.json");
	FString Text;
	TSharedPtr<FJsonObject> Json;
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json)
	{
		UE_LOG(LogWar, Error, TEXT("night and rain do not show: cannot read %s"), *File);
		return;
	}
	const auto Read = [&](const TCHAR* Name)
	{
		const FJsonObject& From = *Json->GetObjectField(Name);
		FWarSkyLook Made;
		const auto Number = [&](const TCHAR* Field, float& To) { double Found; if (From.TryGetNumberField(Field, Found)) { To = Found; } };
		Number(TEXT("sun"), Made.Sun);
		Number(TEXT("sky"), Made.Sky);
		Number(TEXT("unitLight"), Made.UnitLight);
		Number(TEXT("saturation"), Made.Saturation);
		Number(TEXT("fog"), Made.Fog);
		Number(TEXT("strength"), Made.Wet);
		Number(TEXT("drops"), Made.Drops);
		Number(TEXT("opacity"), Made.Opacity);
		Number(TEXT("rings"), Made.Rings);
		Number(TEXT("speed"), Made.Speed);
		Number(TEXT("lean"), Made.Lean);
		Made.SunColour = Colour(From, TEXT("sunColour"));
		Made.Tint = Colour(From, TEXT("tint"));
		return Made;
	};
	NightLook = Read(TEXT("night"));
	LightLook = Read(TEXT("light"));
	StormLook = Read(TEXT("storm"));
	// Rain that begins or ends grows thinner, not slower.
	Shown.Speed = LightLook.Speed;
	Dusk = Colour(*Json->GetObjectField(TEXT("dusk")), TEXT("colour"));
	const FJsonObject& Fade = *Json->GetObjectField(TEXT("fade"));
	TurnSeconds = FMath::Max(Fade.GetNumberField(TEXT("turn")), 0.1);
	PickedSeconds = FMath::Max(Fade.GetNumberField(TEXT("picked")), 0.1);
	const FJsonObject& Lightning = *Json->GetObjectField(TEXT("lightning"));
	FirstBolt = Lightning.GetNumberField(TEXT("first"));
	LeastBolt = Lightning.GetNumberField(TEXT("least"));
	MostBolt = Lightning.GetNumberField(TEXT("most"));
	BoltIntensity = Lightning.GetNumberField(TEXT("intensity"));
	BoltGain = Lightning.GetNumberField(TEXT("gain"));
	BoltColour = Colour(Lightning, TEXT("colour"));
	const FJsonObject& Loud = *Json->GetObjectField(TEXT("sound"));
	LightLoud = Loud.GetNumberField(TEXT("light"));
	StormLoud = Loud.GetNumberField(TEXT("storm"));
	NearLoud = Loud.GetNumberField(TEXT("near"));
	FarLoud = Loud.GetNumberField(TEXT("far"));
	NearShare = Loud.GetNumberField(TEXT("nearShare"));
	const auto Between = [&](const TCHAR* Field, FVector2D& To)
	{
		const TArray<TSharedPtr<FJsonValue>>& Ends = Loud.GetArrayField(Field);
		To = Ends.Num() == 2 ? FVector2D(Ends[0]->AsNumber(), Ends[1]->AsNumber()) : To;
	};
	Between(TEXT("nearDelay"), NearDelay);
	Between(TEXT("farDelay"), FarDelay);
}

void UWarWeather::Strike()
{
	StruckAt = GetWorld()->GetTimeSeconds();
	++Struck;
	const bool bNear = Dice.FRand() < NearShare;
	const FVector2D& Delay = bNear ? NearDelay : FarDelay;
	Claps.Add({StruckAt + Dice.FRandRange(float(Delay.X), float(Delay.Y)), bNear});
}

// What is heard

void UWarWeather::SetSound(EWarWeatherSound Wanted)
{
	if (Wanted != Heard)
	{
		Heard = Wanted;
		for (TObjectPtr<UAudioComponent>& Each : Loops)
		{
			if (Each)
			{
				Each->Stop();
				Each = nullptr; // PlayRain begins with the others
			}
		}
		Load();
	}
}

void UWarWeather::Load()
{
	Loaded.Reset();
	if (Heard == EWarWeatherSound::None || !GetWorld()->GetAudioDeviceRaw())
	{
		return;
	}
	for (const TCHAR* Each : {TEXT("light"), TEXT("storm"), TEXT("near-1"), TEXT("near-2"), TEXT("near-3"), TEXT("near-4"), TEXT("far-1"), TEXT("far-2"), TEXT("far-3"), TEXT("far-4")})
	{
		Loaded.Add(SoundOf(Heard, Each));
	}
}

float UWarWeather::Loudness(EWarRain Kind) const
{
	const float Share = Kind == EWarRain::Light ? FMath::Max(LightShare, TryShare) * LightLoud : Kind == EWarRain::Storm ? StormShare * StormLoud : 0.f;
	return Heard == EWarWeatherSound::None ? 0.f : Share * FMath::Max(Volume.GetValueOnGameThread(), 0.f) * War::Loudness(EWarVolume::Rain);
}

float UWarWeather::ThunderLoudness(bool bNear) const
{
	return Heard == EWarWeatherSound::None ? 0.f : (bNear ? NearLoud : FarLoud) * FMath::Max(Volume.GetValueOnGameThread(), 0.f) * War::Loudness(EWarVolume::Thunder);
}

void UWarWeather::TryRain()
{
	TryUntil = Falls == EWarRain::None ? GetWorld()->GetTimeSeconds() + TrySeconds : -1.0;
}

void UWarWeather::TryThunder()
{
	Thunder(true);
}

void UWarWeather::PlayRain()
{
	for (int32 Index = 0; Index < 2; ++Index)
	{
		const float Loud = Loudness(Index ? EWarRain::Storm : EWarRain::Light);
		TObjectPtr<UAudioComponent>& Loop = Loops[Index];
		if (Loud <= 0.f)
		{
			if (Loop && Loop->IsPlaying())
			{
				Loop->Stop();
			}
			continue;
		}
		if (!Loop && GetWorld()->GetAudioDeviceRaw())
		{
			if (USoundBase* Sound = SoundOf(Heard, Index ? TEXT("storm") : TEXT("light")))
			{
				Loop = UGameplayStatics::CreateSound2D(this, Sound, 1.f, 1.f, 0.f, nullptr, false, false);
				if (Loop)
				{
					Loop->bIsUISound = false; // it rests while the match is paused
				}
			}
		}
		if (Loop)
		{
			Loop->SetVolumeMultiplier(Loud);
			if (!Loop->IsPlaying())
			{
				Loop->Play(Loop->Sound ? FMath::FRand() * Loop->Sound->GetDuration() : 0.f); // each rain from another place in minutes of it
			}
		}
	}
}

void UWarWeather::Thunder(bool bNear)
{
	const float Loud = ThunderLoudness(bNear);
	if (Loud <= 0.f)
	{
		return;
	}
	LastClap = (LastClap + Dice.RandRange(0, 2)) % 4 + 1; // never the same twice
	const FString Name = FString::Printf(TEXT("%s-%d"), bNear ? TEXT("near") : TEXT("far"), LastClap);
	UE_LOG(LogWar, Verbose, TEXT("Thunder: %s"), *Name);
	if (USoundBase* Sound = GetWorld()->GetAudioDeviceRaw() ? SoundOf(Heard, Name) : nullptr)
	{
		if (UAudioComponent* Clap = UGameplayStatics::CreateSound2D(this, Sound, Loud, Dice.FRandRange(0.92f, 1.06f)))
		{
			if (Rolling && Rolling->IsPlaying())
			{
				Rolling->FadeOut(1.2f, 0.f); // two at once were a muddle
			}
			Rolling = Clap;
			Clap->bIsUISound = false;
			Clap->Play();
		}
	}
}

float UWarWeather::Flash() const
{
	const float Age = GetWorld()->GetTimeSeconds() - StruckAt;
	if (Age < 0.f || Age >= FlashSeconds)
	{
		return 0.f;
	}
	// Two beats, as real lightning flickers, and a tail.
	const float First = FMath::Exp(-Age / 0.07f), Second = Age < 0.14f ? 0.f : 0.9f * FMath::Exp(-(Age - 0.14f) / 0.15f);
	return FMath::Clamp(FMath::Max(First, Second) * (1.f - Age / FlashSeconds), 0.f, 1.f);
}

void UWarWeather::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	WAR_TIME(Weather);
	const float DarkGoal = IsNight() ? 1.f : 0.f;
	const float LightGoal = Falls == EWarRain::Light ? 1.f : 0.f, StormGoal = Falls == EWarRain::Storm ? 1.f : 0.f;
	if (bFirst)
	{
		// A match that begins at night or in the rain is so from its first picture on.
		bFirst = false;
		Dark = DarkGoal; LightShare = LightGoal; StormShare = StormGoal;
	}
	const float Pace = DeltaTime / (bPicked ? PickedSeconds : TurnSeconds);
	Dark = FMath::FInterpConstantTo(Dark, DarkGoal, 1.f, Pace);
	LightShare = FMath::FInterpConstantTo(LightShare, LightGoal, 1.f, Pace);
	StormShare = FMath::FInterpConstantTo(StormShare, StormGoal, 1.f, Pace);
	bPicked &= Dark != DarkGoal || LightShare != LightGoal || StormShare != StormGoal;

	const double Now = GetWorld()->GetTimeSeconds();
	if (Falls == EWarRain::Storm && Now >= StrikeAt)
	{
		Strike();
		StrikeAt = Now + Dice.FRandRange(LeastBolt, MostBolt);
	}

	for (int32 Index = Claps.Num() - 1; Index >= 0; --Index)
	{
		if (Now >= Claps[Index].At)
		{
			const bool bNear = Claps[Index].bNear;
			Claps.RemoveAt(Index);
			++Thundered;
			Thunder(bNear);
		}
	}
	TryShare = FMath::FInterpConstantTo(TryShare, Now < TryUntil ? 1.f : 0.f, DeltaTime, 2.f);
	PlayRain();

	const FWarSkyLook Clear;
	const float Rain = LightShare + StormShare;
	FWarSkyLook Kind = FWarSkyLook::Mix(LightLook, StormLook, Rain > 0.f ? StormShare / Rain : 0.f);
	FWarSkyLook None = Clear;
	None.Speed = Kind.Speed;
	None.Lean = Kind.Lean;
	None.Opacity = Kind.Opacity;
	FWarSkyLook Night = FWarSkyLook::Mix(Clear, NightLook, FMath::SmoothStep(0.f, 1.f, Dark));
	Night.SunColour *= FMath::Lerp(FLinearColor::White, Dusk, FMath::Sin(Dark * UE_PI) * (1.f - 0.6f * FMath::Min(Rain, 1.f)));
	Shown = FWarSkyLook::Mix(None, Kind, FMath::SmoothStep(0.f, 1.f, FMath::Min(Rain, 1.f))).Over(Night);

	if (Dark > 0.f || Rain > 0.f || Flash() > 0.f || bTouched)
	{
		if (FindLights())
		{
			ShowLights();
			ShowRain(DeltaTime);
		}
		bTouched = Dark > 0.f || Rain > 0.f || Flash() > 0.f; // once more after the last, to put all back
	}
}

bool UWarWeather::FindLights()
{
	if (bLooked)
	{
		return Sun.IsValid();
	}
	bLooked = true;
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
	{
		Sun = Cast<UDirectionalLightComponent>(It->GetLightComponent());
	}
	if (!Sun.IsValid())
	{
		return false;
	}
	SunWas = Sun->Intensity;
	SunColourWas = Sun->GetLightColor();
	for (TActorIterator<ASkyLight> It(GetWorld()); It; ++It)
	{
		SkyLight = It->GetLightComponent();
		SkyWas = SkyLight->Intensity;
	}
	for (TActorIterator<AExponentialHeightFog> It(GetWorld()); It; ++It)
	{
		Fog = It->GetComponent();
		FogWas = Fog->FogDensity;
	}
	for (TActorIterator<APostProcessVolume> It(GetWorld()); It; ++It)
	{
		if (It->bUnbound)
		{
			SaturationWas = It->Settings.bOverride_ColorSaturation ? It->Settings.ColorSaturation : SaturationWas;
			GainWas = It->Settings.bOverride_ColorGain ? It->Settings.ColorGain : GainWas;
		}
	}
	Host = GetWorld()->SpawnActor<AActor>();
	Bolt = NewObject<UDirectionalLightComponent>(Host);
	Bolt->SetMobility(EComponentMobility::Movable);
	Bolt->SetUsingAbsoluteRotation(true);
	Bolt->SetWorldRotation(FRotator(-55.f, Sun->GetComponentRotation().Yaw + 150.f, 0.f)); // its shadows fall the other way
	Bolt->bAtmosphereSunLight = false;
	Bolt->ForwardShadingPriority = -1; // the sun stays the main light
	Bolt->VolumetricScatteringIntensity = 0.f;
	Bolt->bAffectGlobalIllumination = false; // that comes too late for a flash
	Bolt->DynamicShadowDistanceMovableLight = Sun->DynamicShadowDistanceMovableLight;
	Bolt->SetVisibility(false);
	Bolt->RegisterComponent();
	Grade = NewObject<UPostProcessComponent>(Host);
	Grade->bUnbound = true;
	Grade->Priority = 1.f; // over the look of the map
	Grade->Settings.bOverride_ColorSaturation = true;
	Grade->Settings.bOverride_ColorGain = true;
	Grade->RegisterComponent();
	return true;
}

void UWarWeather::ShowLights()
{
	Sun->SetIntensity(SunWas * Shown.Sun);
	Sun->SetLightColor(SunColourWas * Shown.SunColour);
	Sun->SetShadowAmount(FMath::Lerp(1.f, 0.45f, FMath::Min(Shown.Wet, 1.f))); // clouds make them soft
	if (SkyLight.IsValid())
	{
		SkyLight->SetIntensity(SkyWas * Shown.Sky);
	}
	if (Fog.IsValid())
	{
		Fog->SetFogDensity(FogWas * Shown.Fog);
	}
	const float Lit = Flash();
	Bolt->SetVisibility(Lit > 0.01f);
	Bolt->SetIntensity(BoltIntensity * Lit);
	Bolt->SetLightColor(BoltColour);
	const FLinearColor Tint = FMath::Lerp(Shown.Tint, FLinearColor(1.f, 1.02f, 1.08f) * (1.f + BoltGain), Lit);
	Grade->bEnabled = Dark > 0.f || LightShare > 0.f || StormShare > 0.f || Lit > 0.f;
	const float Pale = Shown.Saturation;
	Grade->Settings.ColorSaturation = FVector4(SaturationWas.X * Pale, SaturationWas.Y * Pale, SaturationWas.Z * Pale, SaturationWas.W);
	Grade->Settings.ColorGain = FVector4(GainWas.X * Tint.R, GainWas.Y * Tint.G, GainWas.Z * Tint.B, GainWas.W);
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	if (URTSCameraComponent* View = Player && Player->GetPawn() ? Player->GetPawn()->FindComponentByClass<URTSCameraComponent>() : nullptr)
	{
		View->UnitLightShare = Shown.UnitLight;
	}
}

void UWarWeather::ShowRain(float DeltaTime)
{
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	const bool bFalls = Shown.Wet > 0.f && Player && Player->PlayerCameraManager;
	if (bFalls && !Drops && !DropLook)
	{
		UMaterialInterface* Falling = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Warlords/Weather/M_Rain.M_Rain"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		UMaterialInterface* Ground = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Warlords/Weather/M_RainGround.M_RainGround"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Falling || !Ground)
		{
			static bool bTold = false;
			UE_CLOG(!bTold, LogWar, Warning, TEXT("no M_Rain: run scripts/ue/make_weather.py. It gets dark, but no drops fall"));
			bTold = true;
			return;
		}
		DropLook = UMaterialInstanceDynamic::Create(Falling, this);
		GroundLook = UMaterialInstanceDynamic::Create(Ground, this);
		Drops = NewObject<UInstancedStaticMeshComponent>(Host);
		Drops->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")));
		Drops->SetMaterial(0, DropLook);
		Drops->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Drops->SetCanEverAffectNavigation(false);
		Drops->SetCastShadow(false);
		Drops->bAffectDynamicIndirectLighting = false;
		Drops->bAffectDistanceFieldLighting = false;
		Drops->SetUsingAbsoluteLocation(true);
		Drops->SetBoundsScale(1000.f); // the material puts them around the view
		Drops->SetNumCustomDataFloats(4);
		Drops->RegisterComponent();
		TArray<FTransform> Places;
		Places.Init(FTransform::Identity, MostDrops);
		Drops->AddInstances(Places, false);
		FRandomStream Chance(537);
		for (int32 Index = 0; Index < MostDrops; ++Index)
		{
			const float Numbers[] = {Chance.FRand(), Chance.FRand(), Chance.FRand(), float(Index) / MostDrops};
			Drops->SetCustomData(Index, Numbers, Index == MostDrops - 1);
		}
	}
	if (!Drops)
	{
		return;
	}
	Drops->SetVisibility(bFalls);
	Grade->Settings.AddBlendable(GroundLook, bFalls ? 1.f : 0.f);
	if (!bFalls)
	{
		return;
	}
	const AWarCameraPawn* Eye = Cast<AWarCameraPawn>(Player->GetPawn());
	const FVector From = Player->PlayerCameraManager->GetCameraLocation(), Ahead = Player->PlayerCameraManager->GetCameraRotation().Vector();
	const float Wide = Eye ? Eye->Width() : 3500.f;
	const float Across = FMath::Pow(1.25f, FMath::CeilToFloat(FMath::LogX(1.25f, Wide * 1.7f))); // in steps, or they would run while the view zooms
	// Around the middle of the view, where it meets the ground.
	const float Far = Wide / (2.f * FMath::Tan(FMath::DegreesToRadians(Player->PlayerCameraManager->GetFOVAngle()) / 2.f));
	const FVector Centre = From + Ahead * Far;
	Drops->SetWorldLocation(Centre);
	const float Bright = FMath::Lerp(1.f, 0.5f, Dark) + 1.2f * Flash();
	DropLook->SetVectorParameterValue(TEXT("Centre"), FLinearColor(Centre.X, Centre.Y, Centre.Z));
	const FVector Fall(Shown.Lean, Shown.Lean * 0.45f, -Shown.Speed);
	Fallen += Fall * DeltaTime;
	DropLook->SetVectorParameterValue(TEXT("Fall"), FLinearColor(Fall));
	DropLook->SetVectorParameterValue(TEXT("Fallen"), FLinearColor(Fallen));
	DropLook->SetScalarParameterValue(TEXT("Across"), Across);
	DropLook->SetScalarParameterValue(TEXT("Wide"), Wide);
	DropLook->SetScalarParameterValue(TEXT("Share"), Shown.Drops / MostDrops);
	DropLook->SetScalarParameterValue(TEXT("Bright"), Bright);
	DropLook->SetScalarParameterValue(TEXT("Strength"), Shown.Opacity);
	GroundLook->SetScalarParameterValue(TEXT("Wet"), Shown.Wet);
	GroundLook->SetScalarParameterValue(TEXT("Rings"), Shown.Rings);
	GroundLook->SetScalarParameterValue(TEXT("Wide"), Wide);
	GroundLook->SetScalarParameterValue(TEXT("Bright"), Bright);
}

TStatId UWarWeather::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarWeather, STATGROUP_Tickables);
}
