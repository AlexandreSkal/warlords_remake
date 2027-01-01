#pragma once

#include "CoreMinimal.h"
#include "Game/Battle/WarBench.h"
#include "Game/Hero/WarRetinue.h"
#include "Game/WarTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarStartMenu.generated.h"

class AWarSide;

/** One way to begin: a match, or a test with some of the rules off. */
struct FWarLayout
{
	FString Name;
	FString Text;
	/** Of the map, as L_Match; empty: the one the menu stands on. */
	FString Map;
	/** A level of the computer, "ask" to choose it before the match, or "none": the other side does nothing. */
	FName Opponent = TEXT("ask");
	/** One bit for each EWarCheat. */
	uint8 Cheats = 0;
	/** So many of every unit of the player's race stand there from the start. */
	int32 Units = 0;
	/** Above 0 there are no bases, but Armies armies of so many units (WarBigBattle). */
	int32 Battle = 0;
	int32 Armies = 2;
	/** Two armies put together on the map by hand (UWarBench). */
	bool bBench = false;
	/** The race of the player; none: the Dwarves. */
	FName Race;
	/** The body of the player's hero, by its id in `heroBodies` (content/art/<race>/style.json); empty: his own. */
	FString Body;
	/** Saved from the menu, not part of the game. */
	bool bOwn = false;

	bool operator==(const FWarLayout&) const = default;
	bool Has(EWarCheat Cheat) const { return (Cheats >> int32(Cheat)) & 1; }
	/** Not the match as it is: the saved hero stays out, and the record is not one of a match. */
	bool IsTest() const { return Cheats || Units || Battle || bBench || Opponent == TEXT("none"); }
	/** Whether the rules of a side and its opponent can be chosen here. */
	bool HasBases() const { return Battle <= 0 && !bBench; }
	/** The options of the map's address, as "Layout=1?Free=1?Hero=none". */
	WARLORDSSPIKE_API FString Options() const;
};

struct FWarMapName
{
	FString Id;
	FString Name;
	/** Open ground without mines: only for a layout that names it. */
	bool bField = false;
};

namespace War
{
	/** "Free": its option in the address of a map, and What of the command `cheat`. */
	WARLORDSSPIKE_API const TCHAR* Name(EWarCheat Cheat);
	/** "Everything is free". */
	WARLORDSSPIKE_API const TCHAR* Words(EWarCheat Cheat);
}

/**
 * The menu the game begins with (T330), and the rules a test has off. It holds
 * what is chosen; AWarScreen turns keys and buttons into calls, SWarScreen draws.
 */
UCLASS()
class WARLORDSSPIKE_API UWarStartMenu : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	using FGo = TFunction<void(const FString& Map, const FString& Options)>;

	/** Whether a map opened with these options begins with the menu: only when they say nothing about what to play. */
	static bool Wanted(const FString& Options, bool bUnattended);
	/** Sets what the options say about a test for the player's side; false when they say nothing. */
	static bool Apply(const FString& Options, AWarSide& Side);
	/** Whether the options are those of a test. */
	static bool IsTest(const FString& Options);

	/** Shows the menu until Begin; then Then opens the map. bRemember offers what was chosen the last time. */
	void Ask(const FString& MapNow, bool bRemember, FGo Then);
	bool IsAsking() const { return bool(Go); }

	const TArray<FWarLayout>& Layouts() const { return All; }
	int32 Chosen() const { return Picked; }
	/** The chosen layout with the changes made here. */
	const FWarLayout& Now() const { return Edited; }
	bool IsChanged() const { return All.IsValidIndex(Picked) && !(Edited == All[Picked]); }
	FString MapName() const;
	FString OpponentName() const;

	void Choose(int32 Which);
	/** The body of a layout is one of the Dwarf Hero: with another race it goes. */
	void ChooseRace(FName Race);
	void Switch(EWarCheat Cheat);
	void SwitchUnits();
	void NextMap();
	void NextOpponent();
	/** Keeps what is chosen now under this name, in place of an own layout that has it. Returns why not, or an empty text. */
	FString Save(const FString& Name);
	/** Drops the chosen layout, if it is an own one. */
	void Forget();

	// Units bought before the match (T729): the same points for both sides, an army for each race.
	int32 SetupPoints() const { return Points; }
	int32 SetupLeft() const;
	/** Of the race chosen now. */
	const FWarArmy& SetupArmy() const;
	/** Fewer points send home what they no longer pay. */
	void ChangeSetup(int32 By);
	/** One more (1) or less (-1). False when it cannot be. */
	bool ChangeTroop(FName Type, int32 By);
	void EmptySetup();
	/** What the saved hero keeps (T732); empty where he does not play, as in a test. */
	const FWarRetinue& Retinue() const;
	bool IsCalled(int32 Member) const { return Called.Contains(Member); }
	/** Brings a member along, or leaves him at home again. False when the points do not pay him. */
	bool Call(int32 Member);
	/** The page where they are chosen, over this menu. */
	void OpenSetup(bool bOpen);
	bool ShowsSetup() const { return bSetup && IsAsking(); }
	FName RaceNow() const { return Edited.Race.IsNone() ? FName(TEXT("dwarves")) : Edited.Race; }

	/** Why it cannot begin, or an empty text. */
	FString WhyNot() const;
	void Begin();
	/** Opens something else than a layout, as a battle of the campaign (T659). */
	void Leave(const FString& Map, const FString& Options);
	/** The map of the campaign over this menu; its battle leaves the menu. */
	void OpenCampaign();

	/** Where in the settings of the player the last layout and the set-up are kept. */
	FString SettingsSection = TEXT("Warlords");
	/** The saved heroes. */
	FString HeroSlot = TEXT("WarlordsHeroes");
	/** Where own layouts are kept. */
	FString OwnFile;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	bool Read(const FString& File, bool bOwn);
	bool WriteOwn() const;
	void ReadSetup();
	void WriteSetup() const;

	TArray<FWarLayout> All;
	TArray<FWarMapName> Maps;
	FWarLayout Edited;
	int32 Picked = 0;
	FString Here;
	FGo Go;
	bool bKeep = false;
	int32 Points = 0;
	TMap<FName, FWarArmy> Armies;
	TMap<FName, FWarRetinue> Retinues; // of the saved hero of each race
	TArray<int32> Called;
	bool bSetup = false;
	/** The file of own layouts is there but cannot be read: it is not written over. */
	bool bOwnBroken = false;
};
