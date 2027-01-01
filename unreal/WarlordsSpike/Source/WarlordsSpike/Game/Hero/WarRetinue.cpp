#include "Game/Hero/WarRetinue.h"

#include "Engine/World.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Start/WarSetup.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarStandIn.h"
#include "Game/WarUnit.h"

namespace
{
	const FName File(TEXT("retinue"));

	int32 Value(const TCHAR* Parameter) { return FMath::RoundToInt32(FWarCatalog::Get().Number(File, Parameter)); }

	const TArray<TArray<FString>>& Rows(const TCHAR* Id)
	{
		static const TArray<TArray<FString>> None;
		const FWarTable* Table = FWarCatalog::Get().Table(File, Id);
		return Table ? Table->Rows : None;
	}

	/** WBC2 counts from the second level on. */
	int32 Medals(const FWarVeteran& Who) { return Who.Level - 1; }

	/** The first of those with the least of something. */
	int32 Least(const TArray<FWarVeteran>& Of, TFunctionRef<int32(const FWarVeteran&)> Worth)
	{
		int32 Found = 0;
		for (int32 Index = 1; Index < Of.Num(); ++Index)
		{
			Found = Worth(Of[Index]) < Worth(Of[Found]) ? Index : Found;
		}
		return Found;
	}

	/** Words of one part of the names of a set. */
	TArray<FString> Words(const FString& Set, const FString& Part)
	{
		TArray<FString> Found;
		for (const TArray<FString>& Row : Rows(TEXT("name-parts")))
		{
			if (Row[0] == Set && Row[1] == Part)
			{
				TArray<FString> More;
				Row[3].ParseIntoArray(More, TEXT("|"));
				Found.Append(More);
			}
		}
		return Found;
	}

	/** What it learned, without what hero and research give. */
	void Measure(FWarVeteran& Who, const UWarUnit& Unit)
	{
		Who.Type = Unit.Type;
		Who.Level = Unit.Level;
		Who.Experience = Unit.Experience;
		Who.Combat = Unit.UnitType().Combat + Unit.MoreCombat;
	}
}

int32 WarRetinue::Places(int32 Command)
{
	const FWarTable* Table = FWarCatalog::Get().Table(TEXT("morale-aura"), TEXT("command"));
	return Table ? Table->At(double(Command), 2) : 0.0;
}

int32 WarRetinue::Price(const FWarVeteran& Who)
{
	const FWarTable* Table = FWarCatalog::Get().Table(File, TEXT("price"));
	return WarSetup::Price(Who.Type) + (Table ? int32(Table->At(double(Who.Level))) : 0);
}

int32 WarRetinue::Spent(const FWarRetinue& Retinue, TConstArrayView<int32> Members)
{
	int32 All = 0;
	for (const int32 Each : TSet<int32>(Members))
	{
		All += Retinue.Members.IsValidIndex(Each) ? Price(Retinue.Members[Each]) : 0;
	}
	return All;
}

TArray<int32> WarRetinue::Called(const FWarRetinue& Retinue, const FString& Text, int32 Points)
{
	TArray<FString> Parts;
	Text.ParseIntoArray(Parts, TEXT("."));
	TArray<int32> Found;
	for (const FString& Part : Parts)
	{
		const int32 Member = Retinue.Members.IndexOfByPredicate([Id = FCString::Atoi(*Part)](const FWarVeteran& Each) { return Id > 0 && Each.Id == Id; });
		if (Retinue.Members.IsValidIndex(Member) && !Found.Contains(Member) && Spent(Retinue, Found) + Price(Retinue.Members[Member]) <= Points)
		{
			Found.Add(Member);
		}
	}
	return Found;
}

FString WarRetinue::WhyNot(const UWarUnit& Unit)
{
	if (Unit.Has(TEXT("hero")))
	{
		return TEXT("a hero");
	}
	for (const TArray<FString>& Row : Rows(TEXT("never")))
	{
		if (FName(*Row[0]) == Unit.Type)
		{
			return Row[1];
		}
	}
	if (Unit.Level < Value(TEXT("least-level")))
	{
		return TEXT("too little experience");
	}
	return Unit.UnitType().Combat + Unit.MoreCombat < Value(TEXT("least-combat")) ? TEXT("too weak") : TEXT("");
}

void WarRetinue::Enlist(TArray<FWarVeteran>& Recruits, const FWarVeteran& Who)
{
	if (Recruits.Num() < Value(TEXT("recruits")))
	{
		Recruits.Add(Who);
		return;
	}
	// The medals of the new one count less, as in WBC2.
	const auto Worth = [](const FWarVeteran& Each) { return 5 * Medals(Each) + Each.Combat; };
	const int32 Weakest = Least(Recruits, Worth);
	if (3 * Medals(Who) + Who.Combat > Worth(Recruits[Weakest]))
	{
		Recruits[Weakest] = Who;
	}
}

void WarRetinue::Bury(FWarRetinue& Retinue, FWarVeteran Who, FName KilledBy)
{
	++Who.Battles;
	Who.KilledBy = KilledBy;
	Who.Ago = 0;
	TArray<FWarVeteran>& Graves = Retinue.Graves;
	if (Graves.Num() < Value(TEXT("graves")))
	{
		Graves.Add(Who);
	}
	else
	{
		Graves[Least(Graves, [](const FWarVeteran& Each) { return -Each.Ago; })] = Who;
	}
	const int32 Strongest = Least(Graves, [](const FWarVeteran& Each) { return -((Each.Combat + 2 * Medals(Each)) * 5 + Each.Experience); });
	Graves.Swap(0, Strongest);
}

FString WarRetinue::NameFor(FName Type, FRandomStream& Dice)
{
	FString Set;
	for (const TArray<FString>& Row : Rows(TEXT("names")))
	{
		TArray<FString> Types;
		Row[1].ParseIntoArray(Types, TEXT(" "));
		if (Types.Contains(Type.ToString()))
		{
			Set = Row[0];
			break;
		}
	}
	const int32 Roll = Dice.RandRange(0, 99);
	const TArray<FString>* Rule = nullptr;
	for (const TArray<FString>& Row : Rows(TEXT("name-parts")))
	{
		if (Row[0] == Set && Row[1] == TEXT("rule") && (!Rule || (Roll >= FCString::Atoi(*(*Rule)[2]) && Roll < FCString::Atoi(*Row[2]))))
		{
			Rule = &Row;
		}
	}
	FString Made;
	TArray<FString> Parts;
	if (Rule)
	{
		(*Rule)[3].ParseIntoArray(Parts, TEXT(" "));
	}
	for (const FString& Part : Parts)
	{
		if (const TArray<FString> Choice = Words(Set, Part); !Choice.IsEmpty())
		{
			Made += Choice[Dice.RandRange(0, Choice.Num() - 1)];
		}
	}
	const FWarUnitType* Sheet = FWarCatalog::Get().Unit(Type);
	return Made.IsEmpty() && Sheet ? Sheet->Name : Made;
}

FName WarRetinue::Stranger(FName Race, FRandomStream& Dice)
{
	const TArray<FString>* Row = Rows(TEXT("strangers")).FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Race; });
	TArray<FName> Known;
	for (int32 Index = 1; Row && Index < Row->Num(); ++Index)
	{
		if (const FName Type(*(*Row)[Index]); FWarCatalog::Get().Unit(Type) && WarStandIn::HasModel(Type))
		{
			Known.Add(Type);
		}
	}
	return Known.IsEmpty() ? NAME_None : Known[Dice.RandRange(0, Known.Num() - 1)];
}

bool UWarVeterans::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarVeterans::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	Heroes = Collection.InitializeDependency<UWarHeroes>();
	UWarVictory* Victory = Collection.InitializeDependency<UWarVictory>();
	if (!Match || !Heroes || !Victory)
	{
		return;
	}
	Match->OnDeath.AddWeakLambda(this, [this](UWarBody& Killed, UWarBody* By)
	{
		const UWarUnit* Unit = Cast<UWarUnit>(&Killed);
		if (Unit && Unit->Veteran != INDEX_NONE && Unit->GetSide() == Heroes->Side())
		{
			Fallen.Emplace(Unit->Veteran, By ? By->Type : NAME_None);
		}
	});
	Victory->OnLosing.AddWeakLambda(this, [this](AWarSide& Side) { Gather(Side); });
	Victory->OnWon.AddWeakLambda(this, [this](AWarSide* Side) { if (Side) { Gather(*Side); } });
}

const FWarRetinue& UWarVeterans::Own() const
{
	static const FWarRetinue None;
	return Heroes && Heroes->Own() ? Heroes->Own()->Retinue : None;
}

int32 UWarVeterans::Places() const
{
	return Heroes && Heroes->Own() ? WarRetinue::Places(Heroes->Own()->Grown(Heroes->Base()).Skill(EWarSkill::Command)) : 0;
}

void UWarVeterans::Gather(const AWarSide& Side)
{
	if (bGathered || !Heroes->Own() || Side.Number != Heroes->Side() || Side.bComputer)
	{
		return;
	}
	bGathered = true;
	FRandomStream Chance(FMath::Rand()); // not the dice of the match, which may go on without him
	FWarRetinue After = Own();
	bool bGeneral = false;
	for (const UWarBody* Body : Match->Bodies())
	{
		const UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (!IsValid(Unit) || !Unit->IsAlive() || Unit->GetSide() != Side.Number)
		{
			continue;
		}
		if (After.Members.IsValidIndex(Unit->Veteran))
		{
			Measure(After.Members[Unit->Veteran], *Unit);
		}
		else if (WarRetinue::WhyNot(*Unit).IsEmpty())
		{
			FWarVeteran New;
			Measure(New, *Unit);
			WarRetinue::Enlist(Offered, New);
			bGeneral |= Unit->Has(TEXT("general"));
		}
	}
	if (const FName Type = !bGeneral && Match->Seconds() >= Value(TEXT("stranger-seconds")) ? WarRetinue::Stranger(Side.Race, Chance) : NAME_None; !Type.IsNone())
	{
		FWarVeteran Stranger;
		Stranger.Type = Type;
		Stranger.Experience = 1;
		Stranger.Combat = FWarCatalog::Get().Unit(Type)->Combat;
		if (Offered.Num() < Value(TEXT("recruits")))
		{
			Offered.Add(Stranger);
		}
		else
		{
			Offered[Least(Offered, [](const FWarVeteran& Each) { return Each.Combat; })] = Stranger;
		}
	}
	for (FWarVeteran& Each : Offered)
	{
		Each.Name = WarRetinue::NameFor(Each.Type, Chance);
	}

	TSet<int32> Gone;
	for (const TPair<int32, FName>& Each : Fallen)
	{
		if (After.Members.IsValidIndex(Each.Key) && !Gone.Contains(Each.Key))
		{
			Gone.Add(Each.Key);
			WarRetinue::Bury(After, After.Members[Each.Key], Each.Value);
		}
	}
	for (int32 Index = After.Members.Num() - 1; Index >= 0; --Index)
	{
		++After.Members[Index].Battles;
		if (Gone.Contains(Index))
		{
			After.Members.RemoveAt(Index);
		}
	}
	for (FWarVeteran& Each : After.Graves)
	{
		++Each.Ago;
	}
	Heroes->Change([&](FWarHero& Hero) { Hero.Retinue = After; });
	UE_LOG(LogWar, Display, TEXT("The retinue of side %d: %d are left, %d fell, %d may join"), Side.Number, After.Members.Num(), Gone.Num(), Offered.Num());
}

void UWarVeterans::Join(FWarVeteran Who, int32 Place)
{
	Heroes->Change([&](FWarHero& Hero)
	{
		Who.Id = Who.Id ? Who.Id : ++Hero.Retinue.LastId;
		Hero.Retinue.Members.Insert(Who, Place);
	});
}

bool UWarVeterans::Take(int32 Recruit)
{
	if (!Offered.IsValidIndex(Recruit) || Own().Members.Num() >= Places())
	{
		return false;
	}
	Join(Offered[Recruit], Own().Members.Num());
	Offered.RemoveAt(Recruit);
	return true;
}

bool UWarVeterans::Swap(int32 Recruit, int32 Member)
{
	if (!Offered.IsValidIndex(Recruit) || !Own().Members.IsValidIndex(Member))
	{
		return false;
	}
	const FWarVeteran Leaves = Own().Members[Member];
	Heroes->Change([&](FWarHero& Hero) { Hero.Retinue.Members.RemoveAt(Member); });
	Join(Offered[Recruit], Member);
	Offered[Recruit] = Leaves;
	return true;
}

bool UWarVeterans::IsFull() const { return Offered.Num() >= Value(TEXT("recruits")); }

bool UWarVeterans::Dismiss(int32 Member)
{
	if (!bGathered || !Own().Members.IsValidIndex(Member) || IsFull())
	{
		return false;
	}
	Offered.Add(Own().Members[Member]);
	Heroes->Change([&](FWarHero& Hero) { Hero.Retinue.Members.RemoveAt(Member); });
	return true;
}
