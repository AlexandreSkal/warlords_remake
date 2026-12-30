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

/** Ground of a building as other buildings see it: a box that may stand aslant. */
struct WARLORDSSPIKE_API FWarPlot
{
	FVector2D Middle = FVector2D::ZeroVector;
	FVector2D Half = FVector2D::ZeroVector;
	int32 Turns = 0;

	/** Boxes that only touch do not. */
	bool Overlaps(const FWarPlot& Other) const;
	/** Lowers Free, the cm from its middle that are free before (X), behind (Y), at its right (Z) and at its left (W), to where Other begins, on the side where it is. */
	void Limit(const FWarPlot& Other, FVector4f& Free) const;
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
	/** Cells the finished model reaches past its box before and behind it (T569). */
	double OverFront = 0.0;
	double OverBack = 0.0;
	/** Likewise at each of its two sides (T690). */
	double OverSides = 0.0;
	/** Its level is that of the side's base: a Citadel. */
	bool bBase = false;
	/** What a Citadel adds to the army limit when the side has a higher one. */
	int32 ArmyOther = 0;
	bool bHeroBuilds = true;
	/** Units that fit inside: only in a tower. */
	int32 Garrison = 0;
	/** What wall it is a piece of: stone or wood; None for other buildings. Pieces of one kind join (UWarWalls). */
	FName Wall;
	/** A gate in that wall. */
	bool bGate = false;
	/** cm over the ground at which shooters stand on it; 0: nobody does. */
	float Walkway = 0.f;

	/** Of a building of the catalog; an empty one for an unknown type. */
	static const FWarBuildingPlan& Of(FName Type);
	/** Its whole box, also the cells its shape leaves open, and what the model reaches past it. */
	FWarPlot Plot(const FVector& Place, int32 Turns) const;
	const FWarBuildingLevel& At(int32 Level) const { return Levels[FMath::Clamp(Level, 1, Levels.Num()) - 1]; }
	const FWarOffer* Training(FName Unit) const { return Trains.FindByPredicate([&](const FWarOffer& Each) { return Each.Id == Unit; }); }
	const FWarOffer* Research(FName Id) const { return Researches.FindByPredicate([&](const FWarOffer& Each) { return Each.Id == Id; }); }
};
