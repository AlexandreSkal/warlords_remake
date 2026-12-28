#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarClash.generated.h"

class AWarPlayerController;
class UWarBody;
class UWarMatch;
class USoundAttenuation;
class USoundBase;

/**
 * The sounds of a fight (T589): a blow by the weapon and what it falls on, a
 * shot as it leaves, a missile where it strikes. It only listens, so it never
 * changes a match. What is out of the view or in the fog is silent, and a crowd
 * is held together: some at once, never the same one twice in a moment.
 * Which sound is whose: content/effects/attack-sounds.json. They are made by
 * unreal/scripts/make_attack_sounds.py and ue/import_attack_sounds.py.
 */
UCLASS()
class WARLORDSSPIKE_API UWarClash : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** From now on this player hears the fights in his view. */
	void Listen(AWarPlayerController& Player);
	/** One blow in the middle of the view, to hear how loud they are. */
	void Try();

	/** The sound of a blow or shot of By on Target; null hits flesh. None when it has none. */
	FName StrikeOf(const UWarBody& By, const UWarBody* Target) const;
	/** The sound of a missile that strikes a building, a mine or the ground, or else a unit. */
	FName ImpactOf(FName Missile, bool bBuilding) const;
	/** 1 in the view, less towards its edge and beyond, 0 where nothing is heard. */
	float Nearness(const FVector& At) const;

	/** One is heard, this loud; also without a device. */
	DECLARE_MULTICAST_DELEGATE_TwoParams(FOnHeard, FName /*Sound*/, float /*Loudness*/);
	FOnHeard OnHeard;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	/** By what a blow falls on; the same everywhere for most weapons. */
	using FWeapon = TMap<FName, FName>;
	struct FKit { FName Weapon, Made; };

	bool Read();
	void Load();
	FName MadeOf(const UWarBody* Body) const;
	FName Of(FName Weapon, FName Made) const;
	void Play(FName Sound, const FVector& At, float Loud);

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TMap<FName, TObjectPtr<USoundBase>> Sounds;
	/** To the left or right as in the view, without growing faint. */
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Sides;
	TWeakObjectPtr<AWarPlayerController> Player;
	TMap<FName, FWeapon> Weapons;
	TMap<FName, TPair<FName, FName>> Missiles; // on a unit, on a building
	TMap<FName, FKit> Units;
	TMap<FName, FName> Towers;                 // the weapon of a building that shoots
	TSet<FName> Wooden;
	FName Walls;
	float Strike = 0.f, Shot = 0.f, Impact = 0.f, Gap = 0.f, Pitch = 0.f, Near = 0.f, Far = 0.f;
	int32 Most = 0;
	TMap<FName, double> Last;                  // when each was heard
	TArray<double> Ends;                       // of those in the air now
	bool bLoaded = false;
};
