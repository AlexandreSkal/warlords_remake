#pragma once

#include "CoreMinimal.h"
#include "Game/Hero/WarHero.h"
#include "Game/WarBody.h"
#include "WarUnit.generated.h"

class ACharacter;
class UAnimSequence;
class URTSUnitClips;
struct FWarUnitType;

enum class EWarWalk : uint8 { Walking, Arrived, Blocked };

/** A soldier, a builder, a hero: a body that takes orders, one after the other. */
UCLASS(ClassGroup = Warlords)
class WARLORDSSPIKE_API UWarUnit : public UWarBody
{
	GENERATED_BODY()

public:
	virtual void Setup(const FWarSheet& Sheet, int32 InSide) override;
	virtual const FWarSheet* Sheet() const override;
	const FWarUnitType& UnitType() const;
	/** What a hero learned in matches before this one; its sheet has it. */
	const FWarHero& Learned() const { return Hero; }
	/** Before Setup, which takes the grown sheet. */
	void SetLearned(const FWarHero& From);
	/** For UWarItems, which also keeps them for the saved hero. */
	FWarHeroItems& Items() { return Hero.Items; }
	bool Has(FName Tag) const;

	/** Replaces what it does now, or waits its turn. */
	void Give(const FWarOrder& Order, bool bQueue = false);
	/** Forgets every order and stands. */
	void Stop();
	/** What it is doing; null when it stands idle. */
	FWarOrder* Now() { return Orders.IsEmpty() ? nullptr : &Orders[0]; }
	const FWarOrder* Now() const { return Orders.IsEmpty() ? nullptr : &Orders[0]; }
	const TArray<FWarOrder>& Queue() const { return Orders; }
	bool Doing(EWarOrder Kind) const { return Now() && Now()->Kind == Kind; }

	/** Called by an order every step: walks until its middle is Within cm of Goal. */
	EWarWalk Walk(const FVector& Goal, float Within = 30.f);
	/** Walks until its edge is Within cm of the edge of Target. */
	EWarWalk WalkTo(const UWarBody& Target, float Within);
	/** From point to point, a way found round others; the first is where it stands. */
	EWarWalk WalkAlong(TConstArrayView<FVector2D> Way, float Within);
	/** Stands still, but keeps its orders. */
	void Halt();
	void Face(const FVector& At);

	/** The shape it takes with others; a group takes that of most of its members. */
	UPROPERTY(Replicated) EWarFormation Formation = EWarFormation::Block;

	/** Points for what it killed, its level from 1, and what the levels gave it; UWarExperience moves them. */
	UPROPERTY(Replicated) int32 Experience = 0;
	UPROPERTY(Replicated) int32 Level = 1;
	UPROPERTY(Replicated) int32 MoreCombat = 0;
	UPROPERTY(Replicated) int32 MoreSpeed = 0;
	UPROPERTY(Replicated) int32 MoreResistance = 0;

	/** A spell brought it: it takes nothing of the army limit. */
	bool bSummoned = false;

	/** It stood there when the match began, bought with set-up points: it takes nothing of the army limit either (WBC2, 0x51d140). */
	bool bStarter = false;
	/** Its place in the retinue of the hero it came with; none for the others. */
	int32 Veteran = INDEX_NONE;
	/** Its own name, of a member of the retinue; empty for the others. */
	UPROPERTY(Replicated) FString OwnName;

	/** Off the map, into a building; it keeps its orders and is safe there. */
	void Enter(UWarBody& Building);
	/** Up on a wall, seen, with its feet at At. It leaves with Leave; ComeDown is called when an order sends it elsewhere. */
	void Climb(UWarBody& Wall, const FVector& At, TFunction<void()> ComeDown);
	/** The piece of a wall it stands on, or null. */
	UWarBody* Upon() const { return On; }
	/** Back on the map, on the ground at At. */
	void Leave(const FVector& At);
	/** The building it is in, or null. */
	UWarBody* Inside() const { return In; }
	virtual bool IsOnMap() const override { return !In; }

	/** Multiplies its speed until taken away with 1; systems use their own Reason. */
	void SetPace(FName Reason, float Factor);
	/** Points of Speed on top of its sheet, by reason; 0 ends one. */
	void AddSpeed(FName Reason, float More);
	/** Its Speed now, 0 to 30: sheet, research, hero, fear. It also sets the rate of its blows. */
	float SpeedPoints() const;
	/** How fast it walks now, in cm/s. */
	float Speed() const;

	/** Plays a clip over standing and walking; null ends it. */
	void Act(UAnimSequence* Clip, bool bLoop = false, float Rate = 1.f);
	URTSUnitClips* Clips() const;
	ACharacter* Character() const;

	virtual void BeginPlay() override;

protected:
	virtual void Die(UWarBody* By) override;

private:
	friend class UWarMatch;
	/** Drops the order in hand; the next one begins in the next step. */
	void Finish();

	const FWarUnitType* Found() const;

	UPROPERTY(Transient) TArray<FWarOrder> Orders;
	UFUNCTION() void OnRep_Hero() { OwnSheet = nullptr; }
	UPROPERTY(ReplicatedUsing = OnRep_Hero) FWarHero Hero;
	mutable const FWarUnitType* OwnSheet = nullptr; // of SheetOf, from the catalog or Grown
	mutable TSharedPtr<FWarUnitType> Grown;         // of a hero who has learned
	mutable FName SheetOf;
	mutable TWeakObjectPtr<URTSUnitClips> ClipsFound;
	UPROPERTY(Replicated) TObjectPtr<UWarBody> In;
	UPROPERTY(Replicated) TObjectPtr<UWarBody> On;
	TFunction<void()> Descend;
	/** Whether its order has just brought it down from a wall. */
	bool ComesDown();
	TMap<FName, float> Paces;
	TMap<FName, float> Points;
	FVector Goal = FVector::ZeroVector;
	double AskedAt = -1.0;
	bool bWalking = false;
};
