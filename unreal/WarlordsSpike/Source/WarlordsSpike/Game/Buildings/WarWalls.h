#pragma once

#include "AI/Navigation/NavQueryFilter.h"
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarWalls.generated.h"

class ANavigationData;
class AWarSide;
class UWarBody;
class UWarBuilding;
class UWarMatch;
class UWarUnit;
struct FWarCommand;

/** How a piece of a wall looks: a square block, or a section of a straight line. */
enum class EWarWallShape : uint8 { Post, AlongX, AlongY };

/**
 * Walls (T578): pieces of 2x2 cells on one grid of their own. A piece between
 * two others of its wall in a straight line is a section; an end, a corner, a
 * crossing and what stands beside a gate is a square block. A piece placed
 * aslant stands for itself. Rules: tasks/T570-walls-and-gate.md.
 */
UCLASS()
class WARLORDSSPIKE_API UWarWalls : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** cm from one piece to the next. */
	static float Step();
	/** Whether At is a place of the grid, for a piece of a wall. */
	static bool IsOnGrid(const FVector& At);

	EWarWallShape ShapeOf(const UWarBuilding& Piece) const;
	/** The piece and all that hang together with it, of its kind and side; gates too. */
	TArray<UWarBuilding*> Joined(const UWarBuilding& Piece) const;
	/** The finished sections among these, in straight runs without a gap, each from its beginning. */
	TArray<TArray<UWarBuilding*>> Runs(TConstArrayView<UWarBuilding*> Among) const;
	/** The nearest building of its side that is no wall: the way to the base. Without one, ahead of the piece. */
	FVector Home(const UWarBuilding& Piece) const;
	/** The pieces beside this one look again at what they are. */
	void Refresh(const UWarBuilding& Changed) const;

	/** Where the pieces of a line stand: along the longer way first and then the other; bOther turns that round. */
	static TArray<FVector> Line(const FVector& From, const FVector& To, bool bOther);
	/** Why a piece of a line has no place here; empty when it has, or when one of the side's own stands there already. The price does not count. */
	FString WhyNotPiece(int32 Side, FName Type, const FVector& At) const;
	/** Whether a piece of the side's own wall of this kind stands there. */
	bool Stands(int32 Side, FName Type, const FVector& At) const;

	// Gates
	/** Whether units of its side pass: finished, and not locked. */
	static bool IsOpen(const UWarBuilding& Gate);
	/** The way a gate is turned there: along the side's own straight wall under it, else as Turns says. */
	int32 GateTurns(int32 Side, FName Type, const FVector& At, int32 Turns) const;
	/** The pieces of the side's own straight wall whose place a gate would take. */
	TArray<UWarBuilding*> Replaced(int32 Side, FName Type, const FVector& At, int32 Turns) const;
	/** Takes them away; nothing is paid back. */
	void MakeRoom(int32 Side, FName Type, const FVector& At, int32 Turns) const;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	FString Build(AWarSide& Side, const FWarCommand& Command) const;

	/** By their places on the grid; a gate has two. */
	const TMap<FIntPoint, TWeakObjectPtr<UWarBuilding>>& Pieces() const;
	/** The one of its wall so many places from it, or null. */
	UWarBuilding* Beside(const UWarBuilding& Piece, const FIntPoint& Place, const FIntPoint& Way) const;

	/** What the ways of a side leave out: the gates of the others. Null while there are no gates. */
	FSharedConstNavQueryFilter WaysOf(const ANavigationData& Mesh, int32 Side) const;

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	mutable TMap<int32, FSharedConstNavQueryFilter> Ways;
	mutable TWeakObjectPtr<const ANavigationData> WaysOn;
	mutable bool bGates = false;
	mutable TMap<FIntPoint, TWeakObjectPtr<UWarBuilding>> Known;
	mutable bool bKnown = false;
};
