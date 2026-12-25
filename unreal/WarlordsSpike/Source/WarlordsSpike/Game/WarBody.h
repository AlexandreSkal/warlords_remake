#pragma once

#include "Components/ActorComponent.h"
#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "WarBody.generated.h"

class UWarMatch;
struct FRTSUnitPlace;
struct FWarSheet;

/**
 * Makes an actor part of the match: it has a side, hits and a sheet. Units,
 * buildings and mines are kinds of it. Only the server changes it.
 */
UCLASS(ClassGroup = Warlords)
class WARLORDSSPIKE_API UWarBody : public UActorComponent
{
	GENERATED_BODY()

public:
	UWarBody();

	/** Before the component is registered. */
	virtual void Setup(const FWarSheet& Sheet, int32 InSide);

	UPROPERTY(Replicated) FName Type;
	UPROPERTY(Replicated) float Hits = 1.f;
	UPROPERTY(Replicated) float MaxHits = 1.f;
	/** Its attitude; a building hands its own on to what it trains. */
	UPROPERTY(Replicated) EWarStance Stance = EWarStance::Standard;

	int32 GetSide() const { return Side; }
	/** Hands it over; UWarMatch::OnSideChanged tells the others. */
	void SetSide(int32 NewSide);

	/** 0 to 1 while it converts what is around it; below 0 when it does not. UWarEconomy moves it. */
	UPROPERTY(Replicated) float Converting = -1.f;
	bool IsConverting() const { return Converting >= 0.f; }
	/** Whether another side may take it over as it stands now. */
	virtual bool CanBeConverted() const { return false; }

	/** Its sheet in the catalog; null for things without one, such as mines. */
	virtual const FWarSheet* Sheet() const { return nullptr; }
	bool IsAlive() const { return Hits > 0.f; }
	bool IsEnemyOf(const UWarBody& Other) const { return Side != Other.Side && Side != War::Neutral && Other.Side != War::Neutral; }
	/** Where it is now. Not its actor's place: the actor of a unit that walks follows only a few times a second. */
	FVector Place() const;
	/** The way it faces now. */
	FRotator Facing() const;
	/** Distance on the ground from At to the nearest edge of the body, never below 0. */
	virtual float DistanceTo(const FVector& At) const;
	/** The place on the edge of the body nearest to From. */
	virtual FVector EdgeFrom(const FVector& From) const;
	/** False while it is inside a building: nobody sees, finds or hurts it. */
	virtual bool IsOnMap() const { return true; }
	/** Room it takes on the ground from its middle, in cm. */
	virtual float Radius() const;

	/** Takes hits away; By may be null. At 0 it dies, once. */
	void Hurt(float Amount, UWarBody* By);
	void Heal(float Amount);

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

protected:
	/** The end of the body; UWarMatch::OnDeath follows. */
	virtual void Die(UWarBody* By) {}
	UWarMatch* Match() const;
	/** Of a unit that has walked by URTSUnitMovement: where it truly is. */
	TSharedPtr<const FRTSUnitPlace> Walked;

private:
	UPROPERTY(Replicated) int32 Side = War::Neutral;
};
