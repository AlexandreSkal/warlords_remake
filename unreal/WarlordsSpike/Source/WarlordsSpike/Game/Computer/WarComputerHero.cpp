#include "Game/Computer/WarComputerHero.h"

#include "Game/WarCatalog.h"

namespace
{
	const FName HeroFile(TEXT("computer-hero"));

	double HeroNumber(const TCHAR* What) { return FWarCatalog::Get().Number(HeroFile, What); }

	const FWarTable& HeroTable(FName File, const TCHAR* Id)
	{
		static const FWarTable None;
		const FWarTable* Found = FWarCatalog::Get().Table(File, Id);
		return Found ? *Found : None;
	}

	/** 0 or 1 at level 0 and after each Every levels. */
	int32 Gained(int32 Level, const TCHAR* Every, FRandomStream& Dice)
	{
		int32 Points = 0;
		for (int32 At = 0; At <= Level; At += FMath::Max(int32(HeroNumber(Every)), 1))
		{
			Points += Dice.RandRange(0, 1);
		}
		return Points;
	}

	/** A row of the classes of the race, by their parts of chance. */
	const TArray<FString>* Draw(FName Race, FRandomStream& Dice)
	{
		constexpr int32 OfRace = 1, Parts = 2;
		TArray<const TArray<FString>*> Tickets;
		for (const TArray<FString>& Row : HeroTable(HeroFile, TEXT("classes")).Rows)
		{
			for (int32 Part = FName(*Row[OfRace]) == Race ? FCString::Atoi(*Row[Parts]) : 0; Part > 0; --Part)
			{
				Tickets.Add(&Row);
			}
		}
		return Tickets.IsEmpty() ? nullptr : Tickets[Dice.RandRange(0, Tickets.Num() - 1)];
	}
}

int32 WarComputerHero::Level(int32 Players, float Share, FRandomStream& Dice)
{
	const int32 Least = HeroNumber(TEXT("least-level"));
	const int32 Spread = HeroNumber(TEXT("spread"));
	const int32 Last = HeroTable(TEXT("hero-levels"), TEXT("levels")).Rows.Num();
	const int32 Sign = Dice.RandRange(0, 1) ? -1 : 1;
	const int32 Near = FMath::Max(Players, Least) + Sign * Dice.RandRange(0, Spread);
	return FMath::Clamp(FMath::FloorToInt32(Near * Share), Least, FMath::Max(Last, Least));
}

FWarHero WarComputerHero::Make(const FWarUnitType& Base, FName Race, int32 Level, FRandomStream& Dice)
{
	constexpr int32 FirstAttribute = 3;
	FWarHero Hero;
	const TArray<FString>* Row = Draw(Race, Dice);
	if (!Row)
	{
		UE_LOG(LogWar, Error, TEXT("content/mechanics/computer-hero.json has no class for %s; the hero of the computer stays at level 1"), *Race.ToString());
		return Hero;
	}
	Hero.Level = Level;
	Hero.Experience = HeroTable(TEXT("hero-levels"), TEXT("levels")).At(double(Level));
	Hero.Class = FName(*(*Row)[0]);
	const TArray<FString>* Calling = HeroTable(TEXT("hero-levels"), TEXT("classes")).Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Hero.Class; });
	Hero.Profession = Calling ? FName(*(*Calling)[1]) : NAME_None;

	// The table says what he starts from, whatever his race and class add.
	const FWarUnitType Plain = Hero.Grown(Base);
	for (int32 Index = 0; Index < War::Attributes; ++Index)
	{
		Hero.Bought[Index] = FCString::Atoi(*(*Row)[FirstAttribute + Index]) + Gained(Level, TEXT("levels-an-attribute"), Dice) - Plain.Attributes[Index];
	}
	const int32 Bonus = HeroTable(HeroFile, TEXT("bonus")).At(double(Level));
	for (int32 Skill = 0; Skill < War::Skills; ++Skill)
	{
		Hero.Extra[Skill] = Gained(Level, TEXT("levels-a-skill"), Dice);
		for (const TArray<FString>& Added : HeroTable(HeroFile, TEXT("skills")).Rows)
		{
			const FName Who(*Added[0]);
			if (Added[1] == War::Name(EWarSkill(Skill)) && (Who == TEXT("all") || Who == Hero.Profession || Who == Hero.Class))
			{
				const int32 By = FCString::Atoi(*Added[2]);
				Hero.Extra[Skill] += (By > 0 ? Bonus / By : 0) + FCString::Atoi(*Added[3]);
			}
		}
	}
	WarMagic::Teach(Hero, Race, Dice);
	return Hero;
}
