#pragma once

#include "CoreMinimal.h"
#include "Game/WarBody.h"
#include "GameFramework/Actor.h"
#include "WarMine.generated.h"

class UCapsuleComponent;
class UStaticMeshComponent;

/** A source of one resource. It has no sheet; its level gives its numbers. UWarEconomy runs it. */
UCLASS(ClassGroup = Warlords)
class WARLORDSSPIKE_API UWarMine : public UWarBody
{
	GENERATED_BODY()

public:
	/** Before it is registered. */
	void SetupMine(EWarResource InKind, int32 InLevel, int32 InSide = War::Neutral);

	UPROPERTY(Replicated) EWarResource Kind = EWarResource::Gold;
	UPROPERTY(Replicated) int32 Level = 1;
	/** Left to dig; at 0 the mine is dry. */
	UPROPERTY(Replicated) int32 Stock = 0;
	/** Places taken by the workers inside. */
	UPROPERTY(Replicated) int32 Workers = 0;
	/** Seconds until a razed mine stands again; 0 when it stands. */
	UPROPERTY(Replicated) float Ruined = 0.f;
	/** The part of a resource it owes its side; a dry mine pays less than one at a time. */
	float Owed = 0.f;

	bool IsDry() const { return Stock <= 0; }
	virtual bool CanBeConverted() const override { return IsAlive(); }
	virtual float Radius() const override;
	/** Lets it look as it is: its owner, dry, or in ruins. */
	void Show();

	virtual void PostNetReceive() override;
};

/**
 * A plain mine: a round mound with a lump for each level, in the shape and
 * colour of the resource, and a flag and a foot in the colour of its side. It
 * blocks the way.
 */
UCLASS()
class WARLORDSSPIKE_API AWarMineSite : public AActor
{
	GENERATED_BODY()

public:
	AWarMineSite();
	void Dress(const UWarMine& From);

	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UWarMine> Mine;
	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UStaticMeshComponent> Mound;
	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UStaticMeshComponent> Pole;
	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UStaticMeshComponent> Flag;
	UPROPERTY(VisibleAnywhere, Category = "Mine") TArray<TObjectPtr<UStaticMeshComponent>> Lumps;
	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UStaticMeshComponent> Foot;

private:
	/** No way over it: without this its flat top would be ground to walk on. */
	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UCapsuleComponent> NoWay;
	FString Shown;
};
