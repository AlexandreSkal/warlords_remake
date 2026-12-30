#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarStones.generated.h"

class UInstancedStaticMeshComponent;
class UWarBody;
class UWarCombat;
class UWarEffects;
class UWarMissiles;
struct FWarShot;

/**
 * The stones of the RuneLord to look at (T640). While he winds up, a rock tears out of the ground before him and
 * rises; his shot is that rock, and it breaks on what it strikes. Doomstones lifts several round him, which fly one after
 * the other (T656), Stonecall draws them together where the Elemental comes. Plain stone, nothing glows. It only listens to the match and changes nothing.
 * Every piece is one instance of one mesh: written when it is born, moved by M_FxStone.
 */
UCLASS()
class WARLORDSSPIKE_API UWarStones : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	static bool IsStone(FName MissileKind);
	/** Whether who falls by the hand of By falls apart into stones, as the rule `petrify` pays for it (T676). */
	static bool TurnsToStone(const UWarBody* By, const UWarBody& Fallen);
	/** Small chips that fly off where stone is struck. */
	void Chip(const FVector& At, const FVector& Way, float Size) { Break(At, Way, Size); }
	/** Clods of earth thrown up from there; they lie about for a while. */
	void Clods(const FVector& Ground);
	/** Rocks and splinters that are to be seen now. */
	int32 Seen() const;
	/** Rocks that hang before somebody who winds up. */
	int32 Raised() const { return Held.Num(); }

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	/** The mesh is loaded before the first of them, or that one would hold the game. */
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	/** One rock from its birth until it is gone, as the numbers of M_FxStone. */
	struct FPiece
	{
		FVector At = FVector::ZeroVector, Way = FVector::ZeroVector; // cm, cm/s
		double Born = 0.0, Stops = 0.0, Gone = 0.0;
		float Falls = 0.f, Size = 50.f, Turns = 0.f;                 // cm/s2, cm, radians a second
		float Seed = 0.f;
		bool bSinks = false;                                         // into the ground at its end
		FVector Place(double Time) const;
	};
	/** A rock over the ground, until it is thrown or dropped. */
	struct FHeld { TWeakObjectPtr<const UWarBody> By; int32 Index = 0; double Born = 0.0, Due = 0.0; bool bSpell = false; };
	struct FThrown { int32 Index = 0; double Born = 0.0; };
	/** What happens to the ground later. */
	struct FDue { double At = 0.0; FVector Place; float Size = 1.f; bool bBreaks = false; };

	int32 Add(const FPiece& New);
	void Write(int32 Index);
	double Now() const;
	FVector Ground(const FVector& At) const;
	/** The ground opens there. */
	void Tear(const FVector& At, float Size);
	/** Splinters fly from there, most of them along Way. */
	void Break(const FVector& At, const FVector& Way, float Size);
	/** A rock comes out of the ground at Foot after Wait seconds, High cm up within Rises, and hangs there until Due. */
	void Raise(const UWarBody& By, const FVector& Foot, float High, float Wait, float Rises, double Due, float Size, bool bSpell);

	void WindUp(const UWarBody& By, const UWarBody& Target, float Seconds);
	void Lift(const UWarBody& By, FName Kind, const FVector& Place, const FVector& Goal, float Rises, float Flies);
	void Cast(const UWarBody& By, FName Spell, const FVector& At, float Radius);
	/** The figure is gone; stones as tall as it was stand for a moment, then fall into a heap no wider than it was. */
	void Petrify(UWarBody& Body, UWarBody* By);
	void Started(const FWarShot& Shot);
	void Ended(const FWarShot& Shot, const FVector& At);

	UPROPERTY(Transient) TObjectPtr<UWarCombat> Combat;
	UPROPERTY(Transient) TObjectPtr<UWarMissiles> Missiles;
	UPROPERTY(Transient) TObjectPtr<UWarEffects> Effects;
	UPROPERTY(Transient) TObjectPtr<AActor> Host;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Rocks;
	TArray<FPiece> Pieces; // one for each instance
	TArray<FHeld> Held;
	TMap<uint32, FThrown> Flying; // by the shot
	TArray<FDue> Later;
	int32 Next = 0;
};
