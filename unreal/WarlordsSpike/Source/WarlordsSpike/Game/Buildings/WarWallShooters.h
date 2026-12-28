#pragma once

#include "CoreMinimal.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarWalls.h"
#include "Game/WarMatch.h"
#include "Game/WarUnit.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarWallShooters.generated.h"


/** Where one may stand on a wall. */
struct FWarWallPlace
{
	TArray<UWarBuilding*> Pieces;  // the sections it takes
	FVector At = FVector::ZeroVector; // on the walkway, under his feet
	EWarWallShape Shape = EWarWallShape::AlongX;
	UWarUnit* Unit = nullptr;      // who has it, or is on his way there inside the wall; null: free
};

/**
 * Units that shoot on top of their own stone wall (T578), one for every so many
 * sections in a straight line: content/mechanics/wall-shooters.json. They go in
 * at the nearest square block, walk inside, and come out on top. There they are
 * seen, shoot and are shot at; a weapon in the hand does not reach them.
 */
UCLASS()
class WARLORDSSPIKE_API UWarWallShooters : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Whether a unit like this goes up on walls at all. */
	static bool IsShooter(const UWarUnit& Unit);
	/** Whether it could go up on the wall of this piece, if there is a place. */
	static bool MayClimb(const UWarUnit& Unit, const UWarBuilding& Piece);
	/** All places of the wall this piece is part of. */
	TArray<FWarWallPlace> Places(const UWarBuilding& Piece) const;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	/** One who has a place. */
	struct FPost
	{
		TWeakObjectPtr<UWarUnit> Unit;
		TArray<TWeakObjectPtr<UWarBuilding>> Pieces;
		FVector At = FVector::ZeroVector;
		TWeakObjectPtr<UWarBuilding> Door; // what he went in by
		double UpAt = 0.0;                 // when he comes out on top
		bool bUp = false;
		/** What he comes down beside. */
		UWarBuilding* From() const;
		bool Stands() const;
	};

	EWarStep Climb(UWarUnit& Unit, FWarOrder& Order);
	/** Into the wall at Door, to the free place nearest to Near; false when it is full. */
	bool GoIn(UWarUnit& Unit, UWarBuilding& Door, const FVector& Near);
	void GoUp(FPost& Post);
	/** Back to the ground, on the side of the base. He loses so many hits. */
	void Down(UWarUnit& Unit, float Loses = 0.f);
	/** All whose place or door this piece is. */
	void Fall(const UWarBuilding& Piece, float Loses);
	void Check();
	FPost* Find(const UWarUnit& Unit) { return Posts.FindByPredicate([&](const FPost& Each) { return Each.Unit == &Unit; }); }

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	TArray<FPost> Posts;
};
