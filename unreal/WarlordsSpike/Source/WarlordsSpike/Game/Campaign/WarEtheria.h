#pragma once

#include "CoreMinimal.h"

class FJsonObject;

/** A province of content/world/etheria.json, with its shape in the points of borders.json. */
struct FWarProvince
{
	FString Id;
	/** In regions.png and borders.json. */
	int32 Number = 0;
	FString Name;
	FString Text;
	/** Who lives there and defends it while nobody holds it. */
	FString Race;
	bool bCapital = false;
	int32 Crowns = 0;
	/** The map of its battle; empty: that of the campaign. */
	FString Battlefield;
	/** Those it touches, by land or by sea. */
	TArray<int32> Near;
	FVector2D At = FVector2D::ZeroVector;
	/** What stands there on the map of tiles (T716), as "castle" or "mine"; empty on the first map. */
	FString Figure;
	TArray<TArray<FVector2f>> Shape;
	FBox2D Box = FBox2D(ForceInit);
	/** Where it glitters when it can be attacked. */
	TArray<FVector2D> Spots;
};

/** A line between two provinces, or along a coast. */
struct FWarBorder
{
	enum class EKind { Province, Realm, Coast };
	EKind Kind = EKind::Province;
	TArray<FVector2f> Line;
	FBox2D Box = FBox2D(ForceInit);
};

/** Houses that only fill a land (T716): nothing to choose or to conquer. */
struct FWarVillage
{
	FVector2D At = FVector2D::ZeroVector;
	FString Figure;
};

struct FWarRealm
{
	FString Race;
	int32 Capital = INDEX_NONE;
	TArray<int32> Lands;
};

/** A province that changed hands. */
struct FWarTaken
{
	FString Race;
	int32 Province = INDEX_NONE;
	/** Who held it; empty: nobody. */
	FString From;
};

/**
 * The rules of the campaign map (T644, T659) without any screen, those of hub/public/components/war-table.js: each race
 * begins with its capital, the rest belongs to nobody, and all that touches the lands of a race can be attacked.
 * Provinces are named by their place in Provinces().
 */
class WARLORDSSPIKE_API FWarEtheria
{
public:
	/** Folder: content/world. Map: where in it the shapes of one of its pictures are, "etheria/atlas" for that of tiles. False when something cannot be read, which the log tells. */
	bool Read(const FString& Folder, const FString& Map = TEXT("etheria"));

	const TArray<FWarProvince>& Provinces() const { return All; }
	const TArray<FWarBorder>& Borders() const { return Rims; }
	const TArray<FWarRealm>& Realms() const { return Races; }
	/** From north to south; empty on the first map. */
	const TArray<FWarVillage>& Villages() const { return Hamlets; }
	/** The points of the map from edge to edge. */
	FVector2D Size() const { return Wide; }
	FLinearColor Colour(const FString& Race) const { return Colours.FindRef(Race); }
	const FString& First() const { return FirstRace; }
	const FString& Battlefield(int32 Province) const;

	int32 Find(const FString& Id) const;
	/** The province at a point of the map, or INDEX_NONE. */
	int32 Under(const FVector2D& Point) const;
	const FWarRealm* Realm(const FString& Race) const;
	const FWarRealm* Holder(int32 Province) const;
	int32 Crowns(const FWarRealm& Realm) const;
	/** What this race can attack, in the order of the provinces. */
	TArray<int32> Targets(const FString& Race) const;

	/** Gives a province at the border of a race to it; nothing when it is not there. */
	TOptional<FWarTaken> Take(const FString& Race, int32 Province);
	/** The turn of all the others after a battle of Race. They spare capitals and the lands of Race (T644). */
	TArray<FWarTaken> OthersMove(const FString& Race, FRandomStream& Dice);
	/** Each race with its capital only. */
	void Home();

	TSharedRef<FJsonObject> Write() const;
	/** Takes up what Write made; false, and nothing changes, when it does not fit the map. */
	bool Restore(const FJsonObject& Saved);

private:
	TArray<FWarProvince> All;
	TArray<FWarBorder> Rims;
	TArray<FWarRealm> Races;
	TArray<FWarVillage> Hamlets;
	TMap<FString, FLinearColor> Colours;
	FVector2D Wide = FVector2D::UnitVector;
	FString FirstRace, Field;
	float Shared = 0.f, Every = 0.f, Largest = 0.f;
};

/** What of the map is seen: Room is the place on the screen, in its units; the map fills it once at Near 1. */
struct WARLORDSSPIKE_API FWarMapEye
{
	FVector2D Size = FVector2D(4.0, 3.0);
	FVector2D Room = FVector2D(4.0, 3.0);
	FVector2D Middle = FVector2D(2.0, 1.5);
	double Near = 1.0;
	double Most = 8.0;

	/** Units of the screen for a point of the map. */
	double Scale() const { return FMath::Min(Room.X / Size.X, Room.Y / Size.Y) * Near; }
	FVector2D ToRoom(const FVector2D& Point) const { return (Point - Middle) * Scale() + Room * 0.5; }
	FVector2D ToMap(const FVector2D& Place) const { return (Place - Room * 0.5) / Scale() + Middle; }
	/** What is at this place of the room stays there. */
	void Zoom(double Times, const FVector2D& Place);
	void Zoom(double Times) { Zoom(Times, Room * 0.5); }
	/** By units of the screen. */
	void Move(const FVector2D& By);
	/** Brings a point into view when it is not. */
	void Reveal(const FVector2D& Point);
	/** Straight at a point. */
	void Look(const FVector2D& Point, double InNear);
	/** A view on the way from this to another, 0 to 1; what both show at the same place of the room stays there. */
	FWarMapEye Toward(const FWarMapEye& Goal, double Part) const;
	void Whole();

private:
	void Hold();
};
