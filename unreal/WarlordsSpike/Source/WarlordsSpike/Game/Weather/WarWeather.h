#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarWeather.generated.h"

class ADirectionalLight;
class UAudioComponent;
class USoundBase;
class UDirectionalLightComponent;
class UExponentialHeightFogComponent;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UPostProcessComponent;
class USkyLightComponent;
class UWarBody;
class UWarMatch;

/** What the player chose: day and night by turns, or one of them for good. */
enum class EWarTime : uint8 { Cycle, Day, Night, Count };

/** Turns: rain, light or a storm, comes and goes by chance; or one weather for good. */
enum class EWarSky : uint8 { Turns, Fine, Light, Storm, Count };

/** Whose rain and thunder are heard (T547): made for Warlords, those of WBC2 to compare, or none. */
enum class EWarWeatherSound : uint8 { Ours, Wbc2, None, Count };

/** What falls now. */
enum class EWarRain : uint8 { None, Light, Storm };

/** How the world looks at one moment; what content/effects/weather.json says of night, light rain and storm, mixed. */
struct FWarSkyLook
{
	float Sun = 1.f, Sky = 1.f, UnitLight = 1.f, Saturation = 1.f, Fog = 1.f, Wet = 0.f, Drops = 0.f, Opacity = 0.f, Rings = 0.f, Speed = 1200.f, Lean = 0.f;
	FLinearColor SunColour = FLinearColor::White, Tint = FLinearColor::White;

	static FWarSkyLook Mix(const FWarSkyLook& A, const FWarSkyLook& B, float Share);
	/** One on top of the other, as rain at night. */
	FWarSkyLook Over(const FWarSkyLook& Under) const;
};

/**
 * Day, night and rain (T537). The match clock turns day into night and back
 * (content/mechanics/weather-modifier.json); units gain or lose Combat with it
 * by race. The rest is only for show: it dims the lights of the map, lets rain
 * fall around the view and throws lightning in a storm. By day in fine weather
 * it leaves the map as it was made. Its dice are not those of the match, but
 * -WarSeed brings the same weather again; -WarSky=fine keeps it fine.
 */
UCLASS()
class WARLORDSSPIKE_API UWarWeather : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	EWarTime Time() const { return Chosen; }
	EWarSky Sky() const { return ChosenSky; }
	void SetTime(EWarTime Wanted);
	void SetSky(EWarSky Wanted);
	static const TCHAR* Name(EWarTime Each);
	static const TCHAR* Name(EWarSky Each);

	EWarWeatherSound Sound() const { return Heard; }
	void SetSound(EWarWeatherSound Wanted);
	/** How loud that rain is now, 0 to 1; it follows what is seen. */
	float Loudness(EWarRain Kind) const;
	float ThunderLoudness(bool bNear) const;
	/** To hear how loud it is: a few seconds of rain, unless it rains already, or one thunder. Nothing is seen of it. */
	void TryRain();
	void TryThunder();
	/** Claps of thunder so far: one after each flash, sooner or later. */
	int32 Thunders() const { return Thundered; }

	bool IsNight() const;
	/** A whole new night begins by day, a day by night (Light/Darkness). False when the player fixed the time. */
	bool Turn();
	/** A whole new day begins if it is night, and rain ends (Rites of Dawn); not what the player fixed. */
	void Clear();
	bool CanClear() const;
	/** A storm begins, by night with Darkstorm; not what the player fixed. */
	void Darken(bool bNight);
	EWarRain Rain() const { return Falls; }
	/** What a race gains or loses now. */
	int32 CombatOf(FName Race) const;
	/** The same for a unit; a hero is of the race of his side. */
	int32 CombatOf(const UWarBody& Body) const;

	/** One flash now; a storm throws its own. */
	void Strike();
	int32 Strikes() const { return Struck; }
	/** 0 to 1: how bright the flash is at this moment. */
	float Flash() const;
	const FWarSkyLook& Look() const { return Shown; }

	/** Chance of the next rain, for tests. */
	FRandomStream Dice;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	/** Rain may begin, change or end. */
	void Roll();
	void ReadLooks();
	/** The lights as the map has them; false for a map without a sun. */
	bool FindLights();
	void ShowLights();
	void ShowRain(float DeltaTime);
	void PlayRain();
	void Thunder(bool bNear);
	/** Brings all sounds of the choice into memory, so that no thunder is read from the disk at its flash. */
	void Load();

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TObjectPtr<AActor> Host;
	UPROPERTY(Transient) TObjectPtr<UDirectionalLightComponent> Bolt;
	UPROPERTY(Transient) TObjectPtr<UPostProcessComponent> Grade;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Drops;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> DropLook;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> GroundLook;
	/** Light rain and storm, on and on. */
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Loops[2];
	UPROPERTY(Transient) TArray<TObjectPtr<USoundBase>> Loaded;
	/** The last thunder: it dies away when the next one comes. */
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Rolling;
	/** Thunder on its way here. */
	struct FClap { double At = 0.0; bool bNear = false; };
	TArray<FClap> Claps;
	EWarWeatherSound Heard = EWarWeatherSound::Ours;
	int32 Thundered = 0, LastClap = 0;
	float LightLoud = 0.5f, StormLoud = 0.6f, NearLoud = 0.6f, FarLoud = 0.45f, NearShare = 0.4f;
	FVector2D NearDelay = FVector2D(0.25, 0.9), FarDelay = FVector2D(1.6, 4.0);
	TWeakObjectPtr<UDirectionalLightComponent> Sun;
	TWeakObjectPtr<USkyLightComponent> SkyLight;
	TWeakObjectPtr<UExponentialHeightFogComponent> Fog;
	float SunWas = 0.f, SkyWas = 0.f, FogWas = 0.f;
	FLinearColor SunColourWas = FLinearColor::White;
	FVector4 SaturationWas = FVector4(1, 1, 1, 1), GainWas = FVector4(1, 1, 1, 1);

	EWarTime Chosen = EWarTime::Cycle;
	double Shift = 0.0;          // seconds the spells of Shamans moved the clock of day and night
	EWarSky ChosenSky = EWarSky::Turns;
	EWarRain Falls = EWarRain::None;
	double RollAt = 0.0;         // seconds of the match
	double StruckAt = -100.0, StrikeAt = 0.0; // seconds of the world
	int32 Struck = 0;
	float DaySeconds = 360.f, NightSeconds = 360.f, RollSeconds = 100.f, BeginChance = 0.25f, EndChance = 0.5f, StormChance = 0.4f;

	FWarSkyLook NightLook, LightLook, StormLook, Shown;
	FLinearColor Dusk = FLinearColor::White, BoltColour = FLinearColor::White;
	float TurnSeconds = 20.f, PickedSeconds = 2.5f, FirstBolt = 2.5f, LeastBolt = 5.f, MostBolt = 14.f, BoltIntensity = 9.f, BoltGain = 0.45f;
	/** Shares on the way to what they shall be. */
	float Dark = 0.f, LightShare = 0.f, StormShare = 0.f;
	float TryShare = 0.f;        // of light rain that is only heard
	double TryUntil = -1.0;
	/** How far the drops have fallen, in cm: they fall on when the rain changes its speed. */
	FVector Fallen = FVector::ZeroVector;
	bool bPicked = false;        // the player changed it: it comes fast
	bool bLooked = false;        // the lights were searched for
	bool bTouched = false;       // they are not as the map has them
	bool bFirst = true;
};
