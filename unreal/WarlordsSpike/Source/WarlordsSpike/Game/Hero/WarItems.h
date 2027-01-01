#pragma once

#include "CoreMinimal.h"
#include "Game/Hero/WarItem.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarItems.generated.h"

class AWarSide;
class UWarBody;
class UWarMatch;
class UWarUnit;
struct FWarCommand;
struct FWarHero;

/** What a chest looks like: plain shapes until it has a model. Nothing touches it, and a click goes to the ground under it. */
UCLASS()
class WARLORDSSPIKE_API AWarChest : public AActor
{
	GENERATED_BODY()

public:
	AWarChest();
	/** Once seen by the player at this screen it stays in sight. */
	virtual void Tick(float DeltaTime) override;

protected:
	virtual void BeginPlay() override;
};

/** A chest on the ground. */
struct FWarChest
{
	int32 Id = 0;
	FVector At = FVector::ZeroVector;
	TArray<FWarItem> Items;
	TWeakObjectPtr<AWarChest> Look;
};

/** What a spell has made for a hero to choose from, and the mana he gets back when he wants none of it. */
struct FWarOfferedItems
{
	TArray<FWarItem> Items;
	int32 Mana = 0;
};

DECLARE_MULTICAST_DELEGATE_OneParam(FWarOnItems, int32 /*Side*/);

/**
 * The items of the heroes in one match (T731): chests on the ground, what a hero takes, wears and drops, what falls with
 * him, and the choice a spell gives. Rules without the world: WarItem.h; values: content/mechanics/hero-items.json.
 *
 * Command "item" of a side, for its hero: What is take (Number: place in the chest beside him), wear, take-off or drop
 * (Number: place of FWarHeroItems), choose (Number: of the offer) or refuse.
 */
UCLASS()
class WARLORDSSPIKE_API UWarItems : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** The treasures of a map so many cells across, on ground where one can walk. */
	void Scatter(float Across);
	/** Puts items on the ground: into a chest there with room, the rest into new ones beside it. */
	void Lay(const FVector& At, TArray<FWarItem> Items);
	const TArray<FWarChest>& Chests() const { return All; }
	/** The chest the hero of a side can reach into now; null without one. */
	const FWarChest* Beside(int32 Side) const;
	/** What WBC2 puts into the backpack of the hero of a computer. */
	void Equip(FWarHero& Computer) const;
	/** Lets the hero of a side choose one of the items a spell has made, each with bonuses of Total. */
	void Offer(int32 Side, int32 Total, int32 Mana);
	const FWarOfferedItems* Offered(int32 Side) const { return Offers.Find(Side); }

	/** The hero of a side has come to a chest, or may choose from an offer. */
	FWarOnItems OnShow;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	FString Do(AWarSide& Side, const FWarCommand& Command);
	void Fell(UWarBody& Body, UWarBody* By);
	void Look();
	UWarUnit* Hero(int32 Side) const;
	void Clear();
	/** Artifacts the heroes of the match have. */
	TSet<FName> Held() const;

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	TArray<FWarChest> All;
	TMap<int32, FWarOfferedItems> Offers;
	TMap<int32, int32> StandsAt; // the chest beside the hero of each side
	double LookAt = 0.0;
	int32 LastId = 0;
};
