#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"

class UWarUnit;

/** One level of a building; most have only the first. */
struct FWarBuildingLevel
{
	/** Level of the side's Citadel it asks for; 0 is none. */
	int32 BaseLevel = 0;
	FWarCost Cost;
	float Seconds = 0.f;
	int32 Hits = 1;
	int32 View = 0;
	int32 Army = 0; // points of the army limit, as in WBC2
};

/** A unit or a research on the panel of a building. */
struct FWarOffer
{
	FName Id;
	FString Name;
	FString Effect;
	FWarCost Cost;
	float Seconds = 0.f;
	int32 BaseLevel = 0;
	/** Of the building itself. */
	int32 Level = 0;
	/** Finished buildings of the side, or researches it knows. */
	TArray<FName> Requires;
	/** Most of them a side gets in one match; 0 is no end. */
	int32 Most = 0;
};

/** What the sheet of a building says beyond FWarBuildingType: for its rules, its panel and the computer. */
struct WARLORDSSPIKE_API FWarBuildingPlan
{
	TArray<FWarBuildingLevel> Levels;
	TArray<FWarOffer> Trains;
	TArray<FWarOffer> Researches;
	/** Its solid part around its middle in cm, front to +X, before any turn. */
	TArray<FBox2D> Blocks;
	/** Middles of its solid cells, likewise. */
	TArray<FVector2D> Cells;
	FIntPoint Size = FIntPoint(1, 1); // cells along X and Y
	/** Its level is that of the side's base: a Citadel. */
	bool bBase = false;
	/** What a Citadel adds to the army limit when the side has a higher one. */
	int32 ArmyOther = 0;
	bool bHeroBuilds = true;
	/** Units that fit inside: only in a tower. */
	int32 Garrison = 0;

	/** Of a building of the catalog; an empty one for an unknown type. */
	static const FWarBuildingPlan& Of(FName Type);
	const FWarBuildingLevel& At(int32 Level) const { return Levels[FMath::Clamp(Level, 1, Levels.Num()) - 1]; }
	const FWarOffer* Training(FName Unit) const { return Trains.FindByPredicate([&](const FWarOffer& Each) { return Each.Id == Unit; }); }
	const FWarOffer* Research(FName Id) const { return Researches.FindByPredicate([&](const FWarOffer& Each) { return Each.Id == Id; }); }
};
