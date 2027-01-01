#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "InputCoreTypes.h"

class AWarSide;
class UWarBody;
class UWarBuilding;
class UWarHeroes;
class UWarMatch;
class UWarUnit;

/** A button or a card: what it is, its key, and why it cannot be used now. */
struct FWarButton
{
	FName Id;
	FString Name;
	FKey Key;
	bool bCtrl = false;
	/** Picture of content/ui/art; none for cards, which show FWarScreenArt::Face or the initials. */
	FName Icon;
	FString Text;
	FString Requires;
	FWarCost Price;
	/** Empty when it can be used. */
	FString Why;
	/** How many wait in the queue. */
	int32 Count = 0;
	/** Made over and over. */
	bool bRepeats = false;
	/** The present choice. */
	bool bOn = false;
	/** Said in place of a price of nothing. */
	FString OtherPrice = TEXT("Free");
	/** Whose picture a card shows, when it is not that of its Id: a building, or race/upgrade (T553). */
	FName Look;

	FName Face() const { return Look.IsNone() ? Id : Look; }
	FString KeyText() const;
	FString PriceText(const TCHAR* Between = TEXT(" + ")) const;
};

/** Units of one type in a selected group. */
struct FWarTile
{
	FName Type;
	FString Name;
	int32 Count = 0;
	float Hits = 0.f;    // of all of them
	float MaxHits = 0.f;
};

/** Something in the queue of a building. */
struct FWarSlot
{
	FName What;
	FString Name;
	float Part = 0.f;
	/** As in a card. */
	FName Look;

	FName Face() const { return Look.IsNone() ? What : Look; }
};

/** What the selection panel says. */
struct FWarPanel
{
	enum class EKind : uint8 { None, Unit, Group, Building, Mine };

	EKind Kind = EKind::None;
	FName Type;
	FString Title;
	/** The owner's place toward the player: own, enemy or nobody's. */
	bool bOwn = false;
	bool bEnemy = false;
	bool bHero = false;
	float Hits = 0.f;
	float MaxHits = 0.f;
	TArray<TPair<FString, FString>> Lines;
	/** What it is doing. */
	FString Doing;
	/** 0 to 1 while something goes on; below 0 otherwise. */
	float Part = -1.f;
	TArray<FWarTile> Tiles;
	TArray<FWarSlot> Queue;
	/** Who is inside an own tower; Part is his hits. */
	TArray<FWarSlot> Crew;
	bool bCanDestroy = false;
	/** Whether its attitude can be set, and which it is when all selected have the same. */
	bool bHasStance = false;
	TOptional<EWarStance> Stance;

	/** Under the title: owner, level and attitude, of those it has. */
	FString Subtitle() const;
	/** The lines that Subtitle and the bar of its hits do not say. */
	TArray<TPair<FString, FString>> Rows() const;
};

/** The hero of the player, for his plate and his sheet. */
struct FWarHeroPanel
{
	/** Empty when he never had one. */
	FString Name;
	FName Type;
	bool bFallen = false;
	int32 Level = 1;
	/** "Runemaster, level 7". */
	FString Title;
	FString Doing;
	float Hits = 0.f;
	float MaxHits = 0.f;
	/** MaxMana is 0 for who has none. */
	float Mana = 0.f;
	float MaxMana = 0.f;
	/** From his level to the next, 0 to 1; "205 / 250 experience". */
	float Part = 0.f;
	FString Experience;
	/** Ability points he has not spent. */
	int32 Points = 0;
	TArray<TPair<FString, FString>> Lines;
	TArray<TPair<FString, FString>> Attributes;
	TArray<TPair<FString, FString>> Skills;
	TArray<FString> Abilities;
};

/** A saved group, for its picture at the left. */
struct FWarGroupTile
{
	/** What there is most of. */
	FName Type;
	int32 Count = 0;
	float Part = 0.f; // of its hits
	/** It is what is selected now. */
	bool bChosen = false;
};

/** An order as it is shown on the ground. */
struct FWarStop
{
	EWarOrder Kind = EWarOrder::Move;
	/** Where its mark goes: the place, or the target. */
	FVector Place = FVector::ZeroVector;
	/** Where the unit stands to do it, and goes on from. */
	FVector Stand = FVector::ZeroVector;
};

/** The orders of a unit, one after the other; units that go together share one. */
struct FWarRoute
{
	const UWarUnit* Unit = nullptr;
	int32 Units = 1;
	TArray<FWarStop> Stops;
};

/** What the player has chosen in the trade dialog. */
struct FWarTrading
{
	EWarResource From = EWarResource::Gold;
	EWarResource For = EWarResource::Metal;
	int32 Amount = 100;
};

/** What the screen shows, worked out from the match without any widget. */
namespace WarHud
{
	constexpr int32 GridButtons = 12;
	constexpr int32 MostCards = 16; // on one page

	using FBodies = TConstArrayView<UWarBody*>;

	/** The own living units among them. */
	TArray<UWarUnit*> Units(int32 Side, FBodies Selection);
	/** The own building that is selected; null when units are. */
	UWarBuilding* Building(int32 Side, FBodies Selection);

	FWarPanel Panel(const UWarMatch& Match, int32 Side, FBodies Selection);
	FWarHeroPanel Hero(const UWarMatch& Match, const UWarUnit& Hero);
	/** The buttons for the selection, at most GridButtons. */
	TArray<FWarButton> Grid(const UWarMatch& Match, int32 Side, FBodies Selection);
	/** Cards of what a builder can build: the working buildings, or walls and towers. */
	TArray<FWarButton> Buildings(const UWarMatch& Match, int32 Side, bool bWalls);
	/** Cards of all formations; none for fewer than two units. */
	TArray<FWarButton> Formations(int32 Side, FBodies Selection);
	/** Cards of all attitudes. */
	TArray<FWarButton> Stances(FBodies Selection);
	/** Cards of what the casters among them know, by the one with the most mana. Of more than 16 a page, and a card for the next one. */
	TArray<FWarButton> Spells(const UWarMatch& Match, FBodies Selection, int32 Page = 0);
	inline FName MoreSpells() { static const FName Id(TEXT("more-spells")); return Id; }
	/** The one with the most mana who knows the spell; null without one. */
	UWarUnit* Caster(const UWarMatch& Match, FBodies Selection, FName Spell);
	/** Those whose attitude the player sets: his units, else his building. */
	TArray<UWarBody*> WithStance(int32 Side, FBodies Selection);
	/** Cards of the next level, the units and the researches of a building. */
	TArray<FWarButton> Products(const UWarMatch& Match, const UWarBuilding& Building);

	/**
	 * Cards of the trade dialog: from-<resource>, for-<resource>, amount-<number>, and last "trade",
	 * whose Text is what would come out.
	 */
	TArray<FWarButton> Trade(const UWarMatch& Match, const UWarBuilding& Building, const FWarTrading& Choice);
	/**
	 * Cards of the items of the hero of a side (T731): place-<number of FWarHeroItems>, then chest-<number> of the chest
	 * beside him; or, while a spell offers some, offer-<number> and "refuse". None without a hero.
	 */
	TArray<FWarButton> Items(const UWarMatch& Match, int32 Side);
	/** What the side has most of for what it has least of. */
	FWarTrading UsualTrade(const AWarSide& Side);

	/** A letter for each name: the start of its last word, of another word, else any of its letters; none twice, and none of Not. */
	TArray<TCHAR> Letters(const TArray<FString>& Names, const FString& Not = FString());
	/** Without the name of its race, for small places. */
	FString ShortName(const FString& Name);
	/** Why a card cannot be picked, in the few letters it has room for: "Needs Citadel 2". */
	FString ShortWhy(const FString& Why);
	/** How a page lays out so many cards. */
	int32 CardColumns(int32 Cards);
	float CardHeight(int32 Cards);
	float CardWide(int32 Cards);
	/** Room of a page inside its plate, between two cards, and at both sides of the words of a card. */
	inline constexpr float PageWide = 534.f;
	inline constexpr float CardGap = 5.f;
	inline constexpr float CardEdge = 17.f;
	/** The words about the card under the mouse always have this room, their name and four lines, however many they are: a
	 *  page that grew and shrank with them jumped from card to card (T574). And the edge at both sides of them. */
	inline constexpr float AboutHigh = 114.f;
	inline constexpr float AboutEdge = 14.f;
	/** Prices stand on a card in this order: in one row, or two and two when one is too long for a page of so many cards.
	 *  The row of one of them, none for what it does not cost; and how wide a row is, about. */
	inline constexpr EWarResource PriceOrder[] = {EWarResource::Gold, EWarResource::Metal, EWarResource::Stone, EWarResource::Crystal};
	int32 PriceRow(const FWarCost& Price, EWarResource Kind, int32 Cards);
	float PriceWide(const FWarCost& Price, int32 Row, int32 Cards);
	FString Initials(const FString& Name);
	/** The picture of an upgrade is of its race (content/ui/pictures/<race>): a research, or the next level of a building. */
	FName LookOfUpgrade(FName Race, FName Research);
	FName LookOfLevel(FName Race, FName Building, int32 Level);
	/** "100 gold + 50 stone"; "Free" for nothing. */
	FString PriceText(const FWarCost& Price, const TCHAR* Between = TEXT(" + "));
	FString Clock(double Seconds);
	/** The name of a unit, building, mine or research. */
	FString NameOf(FName What);
	FString NameOf(const UWarBody& Body);

	/** Where units are going, by all their orders; none for the idle. */
	TArray<FWarRoute> Routes(const UWarMatch& Match, TConstArrayView<UWarUnit*> Units);

	/** Who is inside a building, or up on the wall it is part of. */
	TArray<UWarUnit*> Crew(const UWarMatch& Match, const UWarBuilding& Building);
	/** The solid cells of a building after Turns of 45 degrees, from its middle, in cm. */
	TArray<FVector2D> Cells(FName Type, int32 Turns);

	/** The next of the side's bodies that Fits after the one given; null when none does. */
	UWarBody* Next(const UWarMatch& Match, int32 Side, const UWarBody* After, TFunctionRef<bool(const UWarBody&)> Fits);
	bool IsIdleBuilder(const UWarBody& Body);
	bool IsProducer(const UWarBody& Body);
	bool IsHero(const UWarBody& Body);

	enum class EEnd : uint8 { None, Victory, Defeat };
	EEnd End(const UWarMatch& Match, int32 Side);
	/** The levels of the computer to choose from, with what they mean. */
	TArray<FWarButton> Levels();
	/** Who plays against Side: "The computer (Knight)", "The enemy". */
	FString Rival(const UWarMatch& Match, int32 Side);

	/** What the end of a match tells about the hero of the player. */
	struct FGrowth
	{
		/** Empty when no hero earned anything. */
		TArray<FString> Lines;
		/** What he may choose now: professions, classes or attributes; at most GrowthButtons. */
		TArray<FWarButton> Buttons;
		/** And beside attributes, by EWarSkill: one more of a skill. Their ids begin with "skill-", as an ability may have the same name. */
		TArray<FWarButton> Skills;
		/** What his race and class offer; their ids begin with "ability-". bOn: he has it. */
		TArray<FWarButton> Abilities;
		/** On the page of his magic: what he may learn. Buttons turn the pages there, and Skills are his spheres. */
		TArray<FWarButton> Spells;
		/** The button of his retinue, and on its page who belongs to it and who may join (FWarRetinuePage). */
		TArray<FWarButton> Pages, Members, Recruits;

		const FWarButton* On(const FKey& Key) const;
	};
	constexpr int32 GrowthButtons = 7, AbilityButtons = 7, SpellButtons = 6;
	/** What their ids begin with. */
	const FString SkillId = TEXT("skill-"), AbilityId = TEXT("ability-"), LessonId = TEXT("lesson-");
	/** The ids of the buttons between the pages. */
	const FName MagicId(TEXT("magic")), MoreMagicId(TEXT("magic-more"));
	/** MagicPage: a page of his spells, from 0 on; -1 for attributes, skills and abilities. */
	FGrowth Growth(const UWarHeroes& Heroes, int32 MagicPage = -1);
}

/** The square of the map, seen from above with -X up: positions 0 to 1 from its top left. */
struct FWarMapView
{
	float Half = 12000.f; // cm from its middle to an edge

	FVector2D ToMap(const FVector& World) const;
	FVector ToWorld(const FVector2D& Map) const;
};

class UWarSight;

/** A dot of the map: a body the side sees, or a building as it last saw it. */
struct FWarMapDot
{
	FVector2D At = FVector2D::ZeroVector; // 0 to 1 across the map
	float Wide = 4.f;
	FLinearColor Colour = FLinearColor::White;
	bool bUnit = false;
};

namespace WarHud
{
	/** The dots of the map of a side: buildings and mines first, units over them. */
	WARLORDSSPIKE_API TArray<FWarMapDot> MapDots(const UWarMatch& Match, const UWarSight& Sight, int32 Side, const FWarMapView& View);
}

/** Selections saved under the digits 1 to 9. A unit belongs to one group. */
class FWarGroups
{
public:
	static constexpr int32 Slots = 9;

	void Save(int32 Slot, WarHud::FBodies Bodies, bool bAdd = false);
	/** Its living bodies. */
	TArray<UWarBody*> Living(int32 Slot) const;
	/** Count 0 for a slot without anyone. */
	FWarGroupTile Tile(int32 Slot, WarHud::FBodies Selection) const;

private:
	TArray<TWeakObjectPtr<UWarBody>> Members[Slots + 1];
};

/** The news of the match, each with its place. */
class FWarMessages
{
public:
	struct FEntry
	{
		FString Text;
		FVector Place = FVector::ZeroVector;
		bool bAlarm = false;
	};
	static constexpr int32 Kept = 30;

	void Post(const FEntry& Entry);
	/** The newest first, then older ones, then the newest again; null when there is none. */
	const FEntry* Cycle();
	/** The one Cycle went to, else the newest. */
	const FEntry* Shown() const;
	/** Its number from the oldest, 1 to Num. */
	int32 Number() const { return Cursor == INDEX_NONE ? Entries.Num() : Cursor + 1; }
	int32 Num() const { return Entries.Num(); }

private:
	TArray<FEntry> Entries; // oldest first
	int32 Cursor = INDEX_NONE;
};

/** Notices what happens to a side by comparing what it sees with what it saw. */
class FWarWatch
{
public:
	/** The news since the last look; the first look has none. */
	TArray<FWarMessages::FEntry> Look(const UWarMatch& Match, int32 Side);

private:
	struct FSeen
	{
		float Hits = 0.f;
		int32 Side = 0;
		int32 Level = 0;
		bool bFinished = true;
		FVector Place = FVector::ZeroVector;
		FString Name;
		bool bTell = false; // its end is news
	};
	TMap<TWeakObjectPtr<UWarBody>, FSeen> Seen;
	TSet<FName> Known;
	TSet<int32> Lost;
	bool bLooked = false;
	double LookedAt = 0.0;
	double AlarmAt = -1000.0;
	FVector AlarmPlace = FVector::ZeroVector;
};
