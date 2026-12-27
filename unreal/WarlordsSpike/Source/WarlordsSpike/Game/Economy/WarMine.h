#pragma once

#include "CoreMinimal.h"
#include "Game/WarBody.h"
#include "RTSBuilding.h"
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
 * A mine on the map. With a model (T381) it is that: BP_OreMine for the first
 * level and BP_OreMine2 and 3 for the others, or the first one as wide as their
 * plots. Razed, the model lies in ruins and comes back by itself at the end.
 * Without one it is a plain round mound with a lump for each level, in the shape and
 * colour of the resource, and a flag and a foot in the colour of its side. It
 * blocks the way.
 */
UCLASS()
class WARLORDSSPIKE_API AWarMineSite : public ARTSBuilding
{
	GENERATED_BODY()

public:
	AWarMineSite();
	void Dress(const UWarMine& From);
	/** So many times as large as before. */
	void Resize(float Times);
	virtual void Tick(float DeltaTime) override;

	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UWarMine> Mine;
	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UStaticMeshComponent> Mound;
	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UStaticMeshComponent> Pole;
	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UStaticMeshComponent> Flag;
	UPROPERTY(VisibleAnywhere, Category = "Mine") TArray<TObjectPtr<UStaticMeshComponent>> Lumps;
	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UStaticMeshComponent> Foot;

private:
	/** No way over it: without this its flat top would be ground to walk on. */
	UPROPERTY(VisibleAnywhere, Category = "Mine") TObjectPtr<UCapsuleComponent> NoWay;
	/** Puts on the model of its kind and level; false when there is none. */
	bool Model(const UWarMine& From);
	/** The ruin, or how far it has come back. */
	void Rise();

	FString Shown;
	/** Seconds until it stands, as the eye sees them: the rules count in steps. */
	float Left = 0.f;
};
