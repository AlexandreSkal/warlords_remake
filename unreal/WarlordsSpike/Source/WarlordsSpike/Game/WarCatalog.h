#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"

class FJsonObject;

/** What units and buildings have in common on their sheet. */
struct FWarSheet
{
	FName Id;
	FString Name;
	FName Race;
	int32 Hits = 1;
	int32 Combat = 0;
	int32 Damage = 0;
	int32 Range = 0;
	EWarDamage DamageType = EWarDamage::Crushing;
	int32 Armor[War::DamageTypes] = {};
	FWarCost Cost;
	float BuildSeconds = 0.f;
	/** The whole sheet, for what only one system needs. */
	TSharedPtr<FJsonObject> Raw;
	/** FWarArms::Of keeps its answer here: it is asked for every blow. */
	mutable const struct FWarArms* Arms = nullptr;
	mutable FName ArmsOf; // the Id it was kept for: a copy with another Id asks again
};

struct FWarUnitType : FWarSheet
{
	TSet<FName> Tags;
	int32 Speed = 0;
	int32 ArmyPoints = 1;
	/** Its price before a match (content/mechanics/setup-points.json); 0: not for sale. */
	int32 SetupPoints = 0;
	FName View;
	/** Of a hero only, by EWarAttribute and EWarSkill; the skills are worked out. */
	int32 Attributes[War::Attributes] = {};
	int32 Skills[War::Skills] = {};
	int32 Skill(EWarSkill Kind) const { return Skills[int32(Kind)]; }
};

struct FWarBuildingType : FWarSheet
{
	int32 BaseLevel = 0;
	TArray<FName> Requires;
	FIntPoint Footprint = FIntPoint(1, 1); // cells of War::Cell; Raw has the shape
};

/** One table of a mechanic or attribute file: rows of numbers under named columns; words count as 0. */
struct FWarTable
{
	TArray<FString> Columns;
	TArray<TArray<FString>> Rows;

	/** Column of the last row whose first cell is not above Key; the first row when all are. */
	WARLORDSSPIKE_API double At(double Key, int32 Column = 1) const;
	/** Column of the row whose first cell is Key. */
	WARLORDSSPIKE_API double At(const FString& Key, int32 Column = 1) const;
};

/** How fast one with so many points of Speed walks on level ground, in cm/s (content/mechanics/move-speed.json). */
WARLORDSSPIKE_API float WarPace(float Points);

/**
 * The values of the game, read from content/ (edited in the Hub). Nothing is
 * filled in for a file that is missing or broken: Errors names it.
 */
class WARLORDSSPIKE_API FWarCatalog
{
public:
	/** The values of the project, read once. */
	static const FWarCatalog& Get();
	static FString ContentFolder();

	void Load(const FString& Folder);

	const FWarUnitType* Unit(FName Id) const { return Units.Find(Id); }
	const FWarBuildingType* Building(FName Id) const { return Buildings.Find(Id); }
	/** The value of a parameter of content/mechanics/<Mechanic>.json; an unknown one is logged and is 0. */
	double Number(FName Mechanic, const FString& Parameter) const;
	const FWarTable* Table(FName Mechanic, const FString& Id) const;
	/** Sets the skills of a hero from his attributes, and with them his hits, Combat, damage and Speed. Extra: points on top of each skill. */
	void WorkOutHero(FWarUnitType& Hero, TConstArrayView<int32> Extra = {}) const;

	TMap<FName, FWarUnitType> Units;
	TMap<FName, FWarBuildingType> Buildings;
	TArray<FString> Errors;

private:
	TSharedPtr<FJsonObject> Read(const FString& File, const TCHAR* Format);
	void ReadUnit(const FString& File);
	void ReadBuildings(const FString& File);
	void ReadMechanic(const FString& File, const TCHAR* Format);
	void ReadSheet(const FJsonObject& From, FWarSheet& To, const FString& File);

	TMap<FName, TMap<FString, double>> Numbers;
	TMap<FName, TMap<FString, FWarTable>> Tables;
};
