#pragma once

#include "CoreMinimal.h"
#include "Game/Campaign/WarEtheria.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarCampaign.generated.h"

/** What the map of the campaign shows or not. */
enum class EWarMapView : uint8 { Names, Capitals, Banners, Stars, Colours, Land, Count };

namespace War
{
	/** "Names of the regions". */
	WARLORDSSPIKE_API const TCHAR* Words(EWarMapView What);
	/** "Dark Dwarves" as its files and options name it: "dark-dwarves". */
	WARLORDSSPIKE_API FString Slug(const FString& Race);
}

/**
 * The campaign of Etheria (T659). Before a match it is the map over the start menu: what is held and chosen there. In a
 * match opened with ?Province=<id> it waits for the end: a victory takes the province, then the other races move, also
 * after a defeat. Both keep it in the same file. AWarScreen turns keys and buttons into calls, SWarCampaignMap draws.
 */
UCLASS()
class WARLORDSSPIKE_API UWarCampaign : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	using FGo = TFunction<void(const FString& Map, const FString& Options)>;

	/** Shows the map until Close or Attack; Then opens the battle. False when its files cannot be read. */
	bool Open(FGo Then);
	void Close() { bOpen = false; }
	bool IsOpen() const { return bOpen; }

	const FWarEtheria& Table() const { return Lands; }
	/** The race of the player, as "Dwarves". */
	const FString& Race() const { return Own; }
	/** Those with an army of their own in the game. */
	TArray<FString> Playable() const;
	void NextRace();
	const TArray<int32>& Targets() const { return Border; }

	int32 Chosen() const { return Picked; }
	void Choose(int32 Province);
	/** Goes through what can be attacked. */
	void NextTarget();
	/** Why the chosen one cannot be attacked, or an empty text. */
	FString WhyNot() const;
	void Attack();

	/** The race whose lands alone are coloured; empty: none. */
	const FString& Pointed() const { return Point; }
	void PointAt(const FString& Race);
	void NextPointed();
	bool Shows(EWarMapView What) const { return (Views >> int32(What)) & 1; }
	void Switch(EWarMapView What);

	/** The first call only asks; the second begins anew. */
	void StartAnew();
	bool AsksAnew() const { return bAnew; }

	/** The map of tiles rendered beforehand (T716) in place of the first one, when its tiles are on this machine. */
	bool HasAtlas() const;
	bool ShowsAtlas() const { return bAtlas; }
	void SwitchMap();
	/** Back to the capital of the player. */
	void LookHome();

	/** Lands as they may be held late in a campaign, only to look at: nothing of it is saved and no battle begins (T716). */
	void SwitchExample();
	bool ShowsExample() const { return Real.IsValid(); }

	/** What happened after the last battle. */
	const FString& News() const { return Told; }
	/** What changed hands then, for the banners that are planted. */
	const TArray<int32>& Fresh() const { return Planted; }
	double OpenedAt() const { return Since; }
	/** Goes up when what is held or coloured changes. */
	int32 Version() const { return Changes; }

	/** This match is a battle for a province. */
	bool Fight(const FString& Province, const FString& RaceSlug);
	bool IsFighting() const { return Battle != INDEX_NONE; }
	/** "The battle for Theira", and what came of it once it is over. */
	FString About() const;

	FWarMapEye Eye;
	FRandomStream Dice;
	/** Where the campaign is kept. */
	FString File;
	/** Where the tiles are; they are not in git. */
	FString AtlasFolder;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	bool Read();
	/** Reads the provinces for one of the two maps; nothing changes when that fails. */
	bool ReadMap(bool bTiles);
	/** The view with which a map opens. */
	void Look();
	void Write() const;
	void Changed();
	void Decided(bool bWon);

	FWarEtheria Lands;
	/** What the player really holds, while the example is shown. */
	TSharedPtr<FJsonObject> Real;
	FString Own, Point, Told;
	TArray<int32> Border, Planted;
	FGo Go;
	double Since = 0.0;
	int32 Picked = INDEX_NONE;
	int32 Battle = INDEX_NONE;
	int32 Changes = 0;
	uint8 Views = 0;
	bool bOpen = false;
	bool bAtlas = false;
	bool bAnew = false;
	bool bDecided = false;
	bool bVictory = false;
};
