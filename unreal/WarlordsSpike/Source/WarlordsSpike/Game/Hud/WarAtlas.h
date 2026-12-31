#pragma once

#include "Async/Future.h"
#include "CoreMinimal.h"
#include "Styling/SlateBrush.h"
#include "UObject/StrongObjectPtr.h"

class UTexture2D;
struct FImage;

/**
 * A map as large as one wants, in tiles rendered beforehand (T716, art/models/world/etheria/atlas): several levels, each half as fine as
 * the one before it, of which only what is on the screen is in memory. The finest levels may have holes: a coarser tile is shown
 * there. A tile is (column, row, level); its place is in the points of the map (FWarEtheria::Size).
 */
class WARLORDSSPIKE_API FWarAtlas
{
public:
	/** Reads atlas.json and which tiles there are; false when it cannot. */
	bool Read(const FString& InFolder);

	/** The coarsest level that is still sharp at so many pixels of the screen for a point. */
	int32 LevelFor(double Pixels) const;
	int32 Coarsest() const { return FMath::Max(Levels.Num() - 1, 0); }
	FBox2D Box(const FIntVector& Tile) const;
	/** What covers a part of the map at a level, with the coarser ones where it has holes. */
	TArray<FIntVector> Seen(const FBox2D& Part, int32 Level) const;
	/** What to draw now, the coarser first: for a tile that is not there yet the nearest coarser one that is. */
	TArray<FIntVector> Shown(const TArray<FIntVector>& Wanted, TFunctionRef<bool(const FIntVector&)> Ready) const;

	/** Every frame: asks for these tiles in the background, in this order, takes in those that came and lets go of the oldest. */
	void Load(const TArray<FIntVector>& Wanted);
	/** Null until it came. */
	const FSlateBrush* Brush(const FIntVector& Tile) const;
	bool IsLoading() const { return !Coming.IsEmpty(); }

private:
	struct FTile
	{
		TStrongObjectPtr<UTexture2D> Texture;
		TSharedPtr<FSlateBrush> Brush;
		uint64 Used = 0;
	};

	FString File(const FIntVector& Tile) const;

	FString Folder;
	int32 Side = 512;
	/** Pixels for a point, by level. */
	TArray<double> Levels;
	TSet<FIntVector> There;
	TMap<FIntVector, FTile> Kept;
	TMap<FIntVector, TFuture<TArray<FImage>>> Coming;
	uint64 Frame = 0;
};
