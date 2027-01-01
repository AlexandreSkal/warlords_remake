#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarSight.generated.h"

class AActor;
class UMaterialInstanceDynamic;
class UPostProcessComponent;
class USceneComponent;
class UTexture2D;
class UWarBody;
class UWarMatch;

/** What a match hides: nothing; what is not seen now; or also the land nobody has been to. */
enum class EWarFog : uint8 { None, Known, Hidden };

/** A building or a mine as a side last saw it. */
struct FWarMemory
{
	FName Type;
	FVector Place = FVector::ZeroVector;
	int32 Side = 0;
	int32 Level = 0;
	float Hits = 0.f;
	float MaxHits = 0.f;
	float Built = 1.f;
	bool bMine = false;
	/** The side sees it now, so this is how it stands. */
	bool bNow = false;
	/** It is no more, and the side does not know. */
	bool bGone = false;
	/** The cells it stands on. */
	TArray<int32> Cells;
	/** What stands in for a building that is no more. */
	TWeakObjectPtr<AActor> Ghost;
};

/**
 * Who sees what: for each side the cells it sees now and those it knows (T248,
 * 10, 30 and 31), worked out five times a second. It hides nothing before
 * Begin, so a world without a match goes on. It also keeps from the player at
 * this screen, on the model, the ground and the map, what his side does not see.
 */
UCLASS()
class WARLORDSSPIKE_API UWarSight : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Half: from the middle of the map to its edge, in cm. */
	void Begin(EWarFog Kind, float Half);
	/** The side of the player at this screen; 0 for one who sees all. */
	void LookAs(int32 Side);
	/** The match is over: everything shows. */
	void Reveal();
	void ToggleFog();
	bool IsOn() const { return Kind != EWarFog::None; }

	/** How far a body sees from its edge, in cm; bResearch: with what its side has learned. */
	static float Of(const UWarBody& Body, bool bResearch = true);
	/** Now, or up to a fifth of a second ago. */
	bool Sees(int32 Side, const FVector& Place) const;
	/** Its own a side always sees. */
	bool Sees(int32 Side, const UWarBody& Body) const;
	/** Whether it has ever seen the place. */
	bool Knows(int32 Side, const FVector& Place) const;
	/** A building or a mine it has seen; null for others. */
	const FWarMemory* Remembers(int32 Side, const UWarBody& Body) const;
	TArray<const FWarMemory*> Memories(int32 Side) const;
	/** Whether a player of that side may point at it: he sees it, or knows that it stands there. */
	bool Shows(int32 Side, const UWarBody& Body) const { return Sees(Side, Body) || Remembers(Side, Body); }

	/** Whether the player at this screen does not see the place; for what is only drawn. */
	static bool Hides(const UWorld* World, const FVector& Place);
	/** Whether a building or mine must go on looking as the player at this screen last saw it. */
	static bool Freezes(const UWarBody& Body);
	/** The land for the map of the screen, laid out as FWarMapView: its opacity is how dark it is. Null without graphics. */
	UTexture2D* Picture() const { return Land; }
	/** Where a place is on that picture. */
	FIntPoint PixelAt(const FVector& Place) const { return PixelOf(CellAt(Place)); }
	/** Buildings and mines are so many times as large as before. */
	void Resize(float Times);
	/** Works it out at once. */
	void Work();

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	/** Cells beside each other in one row. */
	struct FRun { int16 Row, From, To; };
	struct FEyes
	{
		TArray<uint64> Seen, Known; // a bit for each cell, Words for each row
		TMap<TObjectKey<UWarBody>, FWarMemory> Memory;
	};
	/** An actor of the match and what is hidden of it. */
	struct FView
	{
		TWeakObjectPtr<AActor> Actor;
		TWeakObjectPtr<UWarBody> Body;
		TArray<TWeakObjectPtr<USceneComponent>> Parts;
		bool bHidden = false;
		bool bAlive = true;
		bool bSaw = false;
	};

	void Measure();
	int32 CellAt(const FVector& Place) const;
	/** The map has -Y at its right, as the view from above. */
	FIntPoint PixelOf(int32 Cell) const { return FIntPoint(Across - 1 - Cell % Across, Cell / Across); }
	bool Has(const TArray<uint64>& Bits, int32 Cell) const { return (Bits[Cell / Across * Words + Cell % Across / 64] >> (Cell % Across % 64)) & 1; }
	/** The cells seen from a cell with the eye on ground of that height, kept for the next who stands there. */
	const TArray<FRun>& From(int32 Cell, float Radius, float Ground, bool bFlies);
	/** Whether a cliff stands between, and the cell is on top of it. */
	bool IsOverCliff(FIntPoint Eye, float Ground, FIntPoint To) const;
	void Watch(FEyes& Eyes, const UWarBody& Body);
	void Remember(FEyes& Eyes, const UWarBody& Body);
	/** The cells a building or mine stands on. */
	TArray<int32> Under(const UWarBody& Body) const;
	/** It is no more; those who do not see it go on believing in it. */
	void Leave(UWarBody& Body);
	/** A player's order to attack a unit that is out of sight goes on to where it was. */
	void LoseTargets();
	void ShowView(FView& View);
	void ShowAll();
	void Darken(float DeltaTime);

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TObjectPtr<AActor> Host;
	UPROPERTY(Transient) TObjectPtr<UPostProcessComponent> Veil;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Look;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Land;
	EWarFog PreviousFog = EWarFog::Hidden;
	EWarFog Kind = EWarFog::None;
	int32 Viewer = 0;
	float Half = 0.f;
	int32 Across = 0;            // cells on a side
	int32 Words = 0;
	TArray<float> Heights;       // of the ground, at the corners and middles of cells: every metre
	TMap<int32, FEyes> Sides;
	TMap<uint64, TArray<FRun>> Discs;
	TMap<TObjectKey<AActor>, FView> Views;
	TArray<float> Goal, Shown;   // seen and known for each cell, 0 to 1, with a soft edge
	bool bNews = false;          // the grids changed since the picture was made
	bool bFading = false;
	int32 Steps = 0;
	float Waited = 0.f;
};
