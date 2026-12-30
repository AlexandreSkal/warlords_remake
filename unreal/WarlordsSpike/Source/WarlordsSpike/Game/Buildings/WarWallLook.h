#pragma once

#include "CoreMinimal.h"
#include "Game/Buildings/WarWalls.h"

class UStaticMesh;
struct FWarBuildingPlan;

/** What a piece of a wall must know of its neighbours to be seen (T592). Ways are bits: 0 along X, then every 45 degrees toward Y. */
struct FWarWallLook
{
	EWarWallShape Shape = EWarWallShape::Post;
	bool bOnGrid = false; // its ways are those of the world
	bool bShut = false;   // a gate nobody passes
	uint8 Beside = 0;     // a piece of its wall stands there, a gate too
	uint8 Gates = 0;
	uint8 Sections = 0;   // finished ones, straight or aslant, that begin here

	bool operator==(const FWarWallLook& Other) const = default;
	bool Has(uint8 Ways, int32 Way) const { return (Ways >> (Way & 7)) & 1; }
};

/** The models of the walls, made by scripts/ue/import_walls.py: which pieces one part of a wall is put together from. */
namespace WarWallLook
{
	struct FPart
	{
		UStaticMesh* Mesh = nullptr;
		FVector At = FVector::ZeroVector; // cm of the match
		float Yaw = 0.f;
	};
	/** /Game/Warlords/Walls/SM_<Stone|Wood|Bone><Piece>, or null: a wall has only the pieces it needs. */
	WARLORDSSPIKE_API UStaticMesh* Mesh(const FWarBuildingPlan& Plan, const TCHAR* Piece);
	/** Its parts, along the axes of the world when it stands on the grid of the walls; none without the models. */
	WARLORDSSPIKE_API TArray<FPart> PartsOf(const FWarBuildingPlan& Plan, const FWarWallLook& Look, bool bFinished);
	/** What is left of it when it falls. */
	WARLORDSSPIKE_API UStaticMesh* Rubble(const FWarBuildingPlan& Plan);
}
