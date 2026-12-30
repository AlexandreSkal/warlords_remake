#pragma once

#include "CoreMinimal.h"
#include "Game/Combat/WarRules.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarMissiles.generated.h"

class UInstancedStaticMeshComponent;
class UWarBody;
class UWarCombat;
class UWarMatch;

/** One missile in the air. */
struct FWarShot
{
	uint32 Id = 0;                     // given by Launch
	FWarFighter By;                    // as he was when it left
	TWeakObjectPtr<UWarBody> Shooter;
	TWeakObjectPtr<UWarBody> Meant;    // may be hit although it is nobody's enemy, such as a neutral mine
	int32 Side = War::Neutral;
	FVector From = FVector::ZeroVector;
	FVector To = FVector::ZeroVector;
	const FWarMissileKind* Kind = nullptr;
	bool bHarmless = false;            // only to be seen
	bool bLanded = false;              // nobody stopped it: it came down at To
	bool bRiderLives = false;          // who was thrown is a unit again (WarMissiles::Land)
	int32 Damage = 0;                  // above 0 it does this before the armor, whatever its shooter does
	int32 BlastDamage = 0;             // above 0 it flies over all and hurts everybody around the place where it lands, friends too
	float BlastRadius = 0.f;           // cm from there to the edge of a body
	float Wait = 0.f;                  // seconds before it leaves
	float Seconds = 0.f;               // of the whole way
	float Flown = 0.f;
	float Seen = 0.f;                  // of Flown, where it is drawn
	TSet<TWeakObjectPtr<UWarBody>> Struck;

	FVector At(float Time) const;
};

DECLARE_MULTICAST_DELEGATE_OneParam(FWarOnShotStart, const FWarShot&);
/** A missile is over, struck or not; where it was then. */
DECLARE_MULTICAST_DELEGATE_TwoParams(FWarOnShotEnd, const FWarShot&, const FVector& /*At*/);

/** A missile struck this body, hurt or not. */
DECLARE_MULTICAST_DELEGATE_TwoParams(FWarOnShotStruck, const FWarShot&, const UWarBody&);

/** The missiles in the air: where they fly, whom they meet, how they look. */
UCLASS()
class WARLORDSSPIKE_API UWarMissiles : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Sends it off; Seconds is worked out here. */
	void Launch(FWarShot Shot);
	/** As soon as it leaves. */
	FWarOnShotStart OnStart;
	const TArray<FWarShot>& InTheAir() const { return Shots; }
	FWarOnShotEnd OnEnd;
	FWarOnShotStruck OnStruck;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	void Step(float Seconds);
	/** Along one piece of its way; true when it ends there. */
	bool Fly(FWarShot& Shot, const FVector& Start, const FVector& End);
	void Land(FWarShot& Shot);
	void Strike(FWarShot& Shot, UWarBody& Body, float Share = 1.f);
	/** Those around At: a stone all of them, in two rings; a breath the nearest few. */
	void Burst(FWarShot& Shot, const FVector& At);
	/** Everybody around the place where it lands, whoever owns them. */
	void Blast(const FWarShot& Shot);
	bool MayHit(const FWarShot& Shot, const UWarBody& Body) const;
	UInstancedStaticMeshComponent* Look(FName Kind);

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TObjectPtr<UWarCombat> Combat;
	UPROPERTY(Transient) TObjectPtr<AActor> Host;
	UPROPERTY(Transient) TMap<FName, TObjectPtr<UInstancedStaticMeshComponent>> Looks;
	TArray<FWarShot> Shots;
	uint32 LastId = 0;
	float StrayLanding = 0.f, Near = 0.f, Far = 0.f, NearShare = 0.f, FarShare = 0.f;
};
