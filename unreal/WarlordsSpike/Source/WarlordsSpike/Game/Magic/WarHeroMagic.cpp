#include "Game/Magic/WarHeroMagic.h"

#include "Game/Hero/WarHero.h"
#include "Game/WarCatalog.h"

static_assert(War::Spheres == 10, "FWarHeroMagic has one place for each");

namespace
{
	const FName MagicFile(TEXT("hero-magic"));
	const FName SphereIds[] = {TEXT("common"), TEXT("healing"), TEXT("necromancy"), TEXT("pyromancy"), TEXT("nature"), TEXT("alchemy"), TEXT("summoning"), TEXT("illusion"),
		TEXT("rune"), TEXT("ice"), TEXT("chaos")};

	const FWarTable& MagicTable(const TCHAR* Id)
	{
		static const FWarTable None;
		const FWarTable* Found = FWarCatalog::Get().Table(MagicFile, Id);
		return Found ? *Found : None;
	}

	TArray<FWarSpell> ReadSpells()
	{
		TArray<FWarSpell> Made;
		const auto RowOf = [](const TCHAR* Table, const FString& Id) { return MagicTable(Table).Rows.FindByPredicate([&](const TArray<FString>& Each) { return Each[0] == Id; }); };
		for (const TArray<FString>& Row : MagicTable(TEXT("spells")).Rows)
		{
			FWarSpell& Each = Made.AddDefaulted_GetRef();
			Each.Id = *Row[0];
			Each.Name = Row[1];
			Each.Sphere = MakeArrayView(SphereIds).Find(FName(*Row[2]));
			Each.Place = FCString::Atoi(*Row[3]);
			Each.Mana = FCString::Atoi(*Row[4]);
			Each.Modifier = FCString::Atoi(*Row[5]);
			Each.Waits = Row[6];
			const TArray<FString>* Effect = RowOf(TEXT("effects"), Row[0]);
			const TArray<FString>* Words = RowOf(TEXT("words"), Row[0]);
			if (!Effect || !Words)
			{
				UE_CLOG(Each.Works(), LogWar, Error, TEXT("content/mechanics/hero-magic.json does not say what %s does"), *Row[0]);
				Each.Waits = Each.Works() ? TEXT("it has no effect") : Each.Waits;
				continue;
			}
			Each.Does = *(*Effect)[1];
			Each.Whom = *(*Effect)[2];
			for (int32 Index = 0; Index < 3; ++Index)
			{
				Each.Points[Index] = FCString::Atoi(*(*Effect)[3 + Index]);
				Each.Seconds[Index] = FCString::Atof(*(*Effect)[6 + Index]);
				Each.Radius[Index] = (*Effect)[9 + Index];
			}
			Each.More = *(*Effect)[12];
			Each.Look = *(*Effect)[13];
			Each.Computer = *(*Effect)[14];
			Each.Says = ((*Words)[1] + TEXT(" ") + (*Words)[2] + TEXT(" ") + (*Words)[3]).TrimEnd(); // a cell holds only a short text
			for (const TArray<FString>& Change : MagicTable(TEXT("charms")).Rows)
			{
				if (FName(*Change[0]) == Each.Id)
				{
					Each.Changes.Add({FName(*Change[1]), {FCString::Atoi(*Change[2]), FCString::Atoi(*Change[3]), FCString::Atoi(*Change[4])}});
				}
			}
		}
		return Made;
	}

	/** The row of a class for a sphere: Class, Sphere, Skill, Mastery, Highest degree of the computer. */
	const TArray<FString>* ClassRow(FName Class, int32 Sphere)
	{
		return Class.IsNone() ? nullptr : MagicTable(TEXT("class-casting")).Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Class && FName(*Each[1]) == SphereIds[Sphere]; });
	}

	bool IsSphere(int32 Sphere) { return Sphere >= 1 && Sphere <= War::Spheres; }

	/** The spell at a place when he still has to learn it; one that waits for its rules is no obstacle to those after it. */
	const FWarSpell* NotYet(const FWarHero& Hero, int32 Sphere, int32 Place)
	{
		const FWarSpell* Spell = WarMagic::Spells().FindByPredicate([&](const FWarSpell& Each) { return Each.Sphere == Sphere && Each.Place == Place; });
		return Spell && Spell->Works() && !WarMagic::Knows(Hero, *Spell) ? Spell : nullptr;
	}
}

int32 FWarSpell::Level() const { return Sphere == 0 ? 1 : int32(MagicTable(TEXT("places")).At(double(Place), 1)); }

const TArray<FWarSpell>& WarMagic::Spells()
{
	static const TArray<FWarSpell> All = ReadSpells();
	return All;
}

const FWarSpell* WarMagic::Find(FName Id)
{
	return Spells().FindByPredicate([&](const FWarSpell& Each) { return Each.Id == Id; });
}

FName WarMagic::SphereName(int32 Sphere) { return Sphere == 0 || IsSphere(Sphere) ? SphereIds[Sphere] : FName(); }

double WarMagic::Number(const TCHAR* Parameter) { return FWarCatalog::Get().Number(MagicFile, Parameter); }

int32 WarMagic::Skill(const FWarHero& Hero, int32 Sphere)
{
	if (Sphere == 0)
	{
		// The best of his spheres (0x434e10).
		int32 Best = 0;
		for (int32 Each = 1; Each <= War::Spheres; ++Each)
		{
			Best = FMath::Max(Best, Skill(Hero, Each));
		}
		const bool bCaster = Hero.Level < 4 && (Hero.Profession == TEXT("priest") || Hero.Profession == TEXT("wizard"));
		return Best > 0 || bCaster ? FMath::Max(Best, int32(Number(TEXT("common-skill")))) : 0;
	}
	if (!IsSphere(Sphere))
	{
		return 0;
	}
	const TArray<FString>* Row = ClassRow(Hero.Class, Sphere);
	return (Row ? FCString::Atoi(*(*Row)[2]) : 0) + Hero.Magic.Extra[Sphere - 1] + Hero.Magic.Bought[Sphere - 1]
		+ int32(Hero.Gift(TEXT("casting"), SphereIds[Sphere]) + Hero.Gift(TEXT("casting"), TEXT("all")));
}

int32 WarMagic::Degree(const FWarHero& Hero, int32 Sphere, bool bComputer)
{
	const TArray<FString>* Row = IsSphere(Sphere) ? ClassRow(Hero.Class, Sphere) : nullptr;
	if (!Row || (*Row)[3] != TEXT("1"))
	{
		return 0;
	}
	if (!bComputer)
	{
		return FMath::Clamp(int32(Hero.Gift(TEXT("mastery"), SphereIds[Sphere])), 0, 2);
	}
	const int32 Made = Hero.Level >= Number(TEXT("computer-grand-mastery")) ? 2 : Hero.Level >= Number(TEXT("computer-mastery")) ? 1 : 0;
	return FMath::Min(Made, FCString::Atoi(*(*Row)[4]));
}

int32 WarMagic::Points(const FWarHero& Hero, const FWarSpell& Spell, int32 Degree) { return Spell.Points[Degree] + int32(Hero.Gift(TEXT("healing"), Spell.Id)); }

bool WarMagic::Knows(const FWarHero& Hero, const FWarSpell& Spell)
{
	return Spell.Works() && ((Spell.Place == 1 || Spell.Sphere == 0 ? Skill(Hero, Spell.Sphere) > 0 : false) || Hero.Magic.Spells.Contains(Spell.Id));
}

int32 WarMagic::Chance(int32 Index)
{
	return MagicTable(TEXT("chance")).At(double(Index));
}

WarMagic::FMana WarMagic::Mana(int32 Magery)
{
	const FWarTable* Table = FWarCatalog::Get().Table(TEXT("spellcaster"), TEXT("magery"));
	return Table ? FMana{int32(Table->At(double(Magery), 1)), float(Table->At(double(Magery), 2)), int32(Table->At(double(Magery), 3))} : FMana();
}

TArray<FWarLesson> WarMagic::Lessons(const FWarHero& Hero)
{
	TArray<FWarLesson> Made;
	const auto Add = [&](FName Id, const FString& Name, int32 Price, FString Why)
	{
		if (Why.IsEmpty() && Price > Hero.Points)
		{
			Why = FString::Printf(TEXT("Needs %d ability points more"), Price - Hero.Points);
		}
		Made.Add({Id, Name, Price, Why});
	};
	for (int32 Sphere = 1; Sphere <= War::Spheres; ++Sphere)
	{
		if (Skill(Hero, Sphere) <= 0)
		{
			continue;
		}
		Add(SphereIds[Sphere], FName::NameToDisplayString(SphereIds[Sphere].ToString(), false) + TEXT(" skill"), Number(TEXT("sphere-price")) + Hero.Magic.Bought[Sphere - 1], FString());
		for (const FWarSpell& Spell : Spells())
		{
			if (Spell.Sphere != Sphere || !Spell.Works() || Knows(Hero, Spell))
			{
				continue;
			}
			const FWarTable& Places = MagicTable(TEXT("places"));
			TArray<FString> Before;
			for (const int32 Column : {3, 4})
			{
				if (const FWarSpell* Missing = NotYet(Hero, Sphere, Places.At(double(Spell.Place), Column))) { Before.Add(Missing->Name); }
			}
			Add(Spell.Id, Spell.Name, Places.At(double(Spell.Place), 2), Before.IsEmpty() ? FString() : TEXT("After ") + FString::Join(Before, TEXT(" and ")));
		}
	}
	return Made;
}

bool WarMagic::Learn(FWarHero& Hero, FName What)
{
	const TArray<FWarLesson> Offered = Lessons(Hero);
	const FWarLesson* Lesson = Offered.FindByPredicate([&](const FWarLesson& Each) { return Each.Id == What; });
	if (!Lesson || !Lesson->Why.IsEmpty())
	{
		return false;
	}
	Hero.Points -= Lesson->Price;
	if (const int32 Sphere = MakeArrayView(SphereIds).Find(What); Sphere > 0)
	{
		++Hero.Magic.Bought[Sphere - 1];
	}
	else
	{
		Hero.Magic.Spells.Add(What);
	}
	return true;
}

void WarMagic::Teach(FWarHero& Hero, FName Race, FRandomStream& Dice)
{
	const auto Sphere = [&](int32 Which, int32 More)
	{
		// The first is his; each after it with a die of one side more, until one fails (0x424e80).
		for (int32 Place = 2; Place <= 10; ++Place)
		{
			const FWarSpell* Spell = Spells().FindByPredicate([&](const FWarSpell& Each) { return Each.Sphere == Which && Each.Place == Place; });
			if (Dice.RandRange(1, Place + More) + 2 >= Hero.Level && !(Spell && Hero.Magic.Spells.Contains(Spell->Id)))
			{
				return;
			}
			if (Spell && Spell->Works())
			{
				Hero.Magic.Spells.AddUnique(Spell->Id);
			}
		}
	};
	const FName Of = Hero.Class;
	for (int32 Each = 1; Each <= War::Spheres; ++Each)
	{
		if (ClassRow(Of, Each))
		{
			Sphere(Each, Of == TEXT("archmage") ? 2 : Of == TEXT("paladin") && SphereIds[Each] == TEXT("healing") ? 1 : 0);
		}
	}
	const TArray<FString>* Row = MagicTable(TEXT("race-sphere")).Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Race; });
	if (const int32 His = Row ? MakeArrayView(SphereIds).Find(FName(*(*Row)[1])) : INDEX_NONE; His > 0 && Hero.Level >= Number(TEXT("computer-race-level")))
	{
		Hero.Magic.Extra[His - 1] += Number(TEXT("computer-race-skill"));
		Sphere(His, 0);
	}
}
