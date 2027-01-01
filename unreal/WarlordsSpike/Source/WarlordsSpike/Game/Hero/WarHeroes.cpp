#include "Game/Hero/WarHeroes.h"

#include "Engine/World.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Computer/WarVictory.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	const FName RewardFile(TEXT("hero-experience"));
	const FName HeroTag(TEXT("hero"));

	int32 Value(const TCHAR* What) { return FWarCatalog::Get().Number(RewardFile, What); }

	int32 FromTable(FName File, const TCHAR* Id, double Key, int32 Column = 1)
	{
		const FWarTable* Table = FWarCatalog::Get().Table(File, Id);
		return Table ? Table->At(Key, Column) : 0.0;
	}
}

bool UWarHeroes::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

void UWarHeroes::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	UWarVictory* Victory = Collection.InitializeDependency<UWarVictory>();
	if (!Match || !Victory)
	{
		return;
	}
	Match->OnDeath.AddUObject(this, &UWarHeroes::Count);
	Victory->OnLost.AddWeakLambda(this, [this](AWarSide& Side) { End(Side, false); });
	Victory->OnWon.AddWeakLambda(this, [this](AWarSide* Side) { if (Side) { End(*Side, true); } });
}

void UWarHeroes::Open(int32 Side, FName InType, const FString& InSlot)
{
	if (!FWarCatalog::Get().Unit(InType))
	{
		return;
	}
	Number = Side;
	Type = InType;
	Slot = InSlot;
	Hero = FWarHero();
	bRewarded = false;
	if (Slot.IsEmpty() || !UGameplayStatics::DoesSaveGameExist(Slot, 0))
	{
		return;
	}
	const UWarHeroSave* Saved = Cast<UWarHeroSave>(UGameplayStatics::LoadGameFromSlot(Slot, 0));
	if (!Saved)
	{
		// Not to write a new hero over one that may still be saved by hand.
		UE_LOG(LogWar, Error, TEXT("The saved heroes in %s cannot be read; this match starts a new one and saves nothing"), *Slot);
		Slot.Empty();
		return;
	}
	if (const FWarHero* Known = Saved->Heroes.Find(Type))
	{
		Hero = *Known;
	}
}

bool UWarHeroes::Load(const FString& Slot, FName Type, FWarHero& Into)
{
	const UWarHeroSave* Saved = UGameplayStatics::DoesSaveGameExist(Slot, 0) ? Cast<UWarHeroSave>(UGameplayStatics::LoadGameFromSlot(Slot, 0)) : nullptr;
	const FWarHero* Known = Saved ? Saved->Heroes.Find(Type) : nullptr;
	if (Known)
	{
		Into = *Known;
	}
	return Known != nullptr;
}

FString UWarHeroes::SlotOf(const FString& Slot, FName Race)
{
	const FWarTable* Table = FWarCatalog::Get().Table(TEXT("starting-towers"), TEXT("first-units"));
	const auto Of = [&](const TArray<FString>& Row) { return FName(*Row[0]) == Race; };
	const TArray<FString>* Own = Table ? Table->Rows.FindByPredicate(Of) : nullptr;
	const TArray<FString>* First = Own ? Table->Rows.FindByPredicate([&](const TArray<FString>& Row) { return Row[1] == (*Own)[1]; }) : nullptr;
	return Slot.IsEmpty() || First == Own ? Slot : Slot + TEXT("-") + Race.ToString();
}

void UWarHeroes::Change(TFunctionRef<void(FWarHero&)> How)
{
	if (Own())
	{
		How(Hero);
		Save();
	}
}

void UWarHeroes::Save() const
{
	if (Slot.IsEmpty() || Type.IsNone())
	{
		return;
	}
	UWarHeroSave* All = UGameplayStatics::DoesSaveGameExist(Slot, 0) ? Cast<UWarHeroSave>(UGameplayStatics::LoadGameFromSlot(Slot, 0)) : nullptr;
	All = All ? All : NewObject<UWarHeroSave>();
	All->Heroes.Add(Type, Hero);
	UE_CLOG(!UGameplayStatics::SaveGameToSlot(All, Slot, 0), LogWar, Error, TEXT("The hero could not be saved in %s"), *Slot);
}

const FWarUnitType& UWarHeroes::Base() const
{
	static const FWarUnitType Unknown;
	const FWarUnitType* Sheet = FWarCatalog::Get().Unit(Type);
	return Sheet ? *Sheet : Unknown;
}

FName UWarHeroes::Race() const
{
	const AWarSide* Side = Match->Side(Number);
	return Side ? Side->Race : NAME_None;
}

bool UWarHeroes::Choose(FName What)
{
	const bool bDone = Own() && Hero.Choose(Race(), What);
	if (bDone)
	{
		Save();
	}
	return bDone;
}

bool UWarHeroes::Buy(EWarAttribute What)
{
	const bool bDone = Own() && Hero.Buy(Base(), What);
	if (bDone)
	{
		Save();
	}
	return bDone;
}

bool UWarHeroes::Study(FName What)
{
	const bool bDone = Own() && WarMagic::Learn(Hero, What);
	if (bDone)
	{
		Save();
	}
	return bDone;
}

bool UWarHeroes::Buy(EWarSkill What)
{
	const bool bDone = Own() && Hero.Buy(Base(), What);
	if (bDone)
	{
		Save();
	}
	return bDone;
}

bool UWarHeroes::BuyAbility(FName What)
{
	const bool bDone = Own() && Hero.Buy(Race(), What);
	if (bDone)
	{
		Save();
	}
	return bDone;
}

void UWarHeroes::Keep(int32 Side, const FWarHeroItems& Items)
{
	if (Own() && Side == Number)
	{
		Hero.Items = Items;
		if (bRewarded) { Save(); } // the match has saved him already
	}
}

void UWarHeroes::Learn(int32 Experience)
{
	if (Own())
	{
		Hero.Learn(Base(), Experience);
		Save();
	}
}

void UWarHeroes::Forget()
{
	const FName Body = Hero.Body;
	Hero = FWarHero();
	Hero.Body = Body;
	Save();
}

void UWarHeroes::Count(UWarBody& Killed, UWarBody* By)
{
	const UWarUnit* Unit = Cast<UWarUnit>(&Killed);
	if (!Unit)
	{
		return;
	}
	const bool bHero = Unit->Has(HeroTag);
	if (bHero)
	{
		Deeds.FindOrAdd(Unit->GetSide()).bFell = true;
	}
	if (!By || By->GetSide() == Unit->GetSide())
	{
		return;
	}
	FDeeds& His = Deeds.FindOrAdd(By->GetSide());
	const UWarUnit* Killer = Cast<UWarUnit>(By);
	++His.Kills;
	His.HeroKills += Killer && Killer->Has(HeroTag);
	His.Heroes += bHero;
}

int32 UWarHeroes::Worth(const AWarSide& Side, bool bWon) const
{
	const FDeeds Done = Deeds.FindRef(Side.Number);
	int32 Points = Value(bWon ? TEXT("win") : TEXT("loss"));
	Points += FromTable(RewardFile, TEXT("map-size"), Across);
	Points += FMath::Min(Done.HeroKills / FMath::Max(Value(TEXT("kills-a-step")), 1) * Value(TEXT("points-a-step")), Value(TEXT("most-of-hero-kills")));
	Points += FromTable(RewardFile, TEXT("kills"), Done.Kills);
	Points += Done.Heroes * Value(TEXT("enemy-hero"));
	for (const AWarSide* Other : Match->Sides())
	{
		if (Other == &Side)
		{
			continue;
		}
		Points += bWon || Other->bLost ? Value(TEXT("side-beaten")) : 0;
		const int32 ForLevel = FWarComputerLevel::Of(Other).Experience;
		Points += !bWon ? 0 : ForLevel >= 0 ? ForLevel : Value(Other->bComputer ? TEXT("computer-beaten") : TEXT("player-beaten"));
	}
	Points = FMath::Clamp(Points, Value(TEXT("least")), Value(TEXT("most")));
	Points += Points * FromTable(TEXT("training"), TEXT("training"), Hero.Grown(Base()).Skill(EWarSkill::Training)) / 100;
	Points = Done.bFell ? Points * Value(TEXT("fallen")) / 100 : Points;
	return Points * FMath::Max(int32(Hero.Items.Gift(TEXT("experience"))), 1); // the whole Treasure of Sirian, won or lost
}

void UWarHeroes::End(const AWarSide& Side, bool bWon)
{
	if (!Own() || bRewarded || Side.Number != Number || Side.bComputer)
	{
		return;
	}
	bRewarded = true;
	Given.bWon = bWon;
	Given.bFell = Deeds.FindRef(Number).bFell;
	Given.LevelBefore = Hero.Level;
	Given.Experience = Worth(Side, bWon);
	Learn(Given.Experience);
	UE_LOG(LogWar, Display, TEXT("The hero of side %d earns %d experience: %d in all, level %d"), Number, Given.Experience, Hero.Experience, Hero.Level);
}

#if !UE_BUILD_SHIPPING
namespace
{
	FAutoConsoleCommandWithWorldAndArgs TeachHero(TEXT("warlords.HeroExperience"), TEXT("Gives the hero of the player so much experience; he shows it in the next match"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UWarHeroes* Heroes = World ? World->GetSubsystem<UWarHeroes>() : nullptr)
			{
				Heroes->Learn(Args.IsEmpty() ? 0 : FCString::Atoi(*Args[0]));
			}
		}));
	FAutoConsoleCommandWithWorldAndArgs StudyMagic(TEXT("warlords.HeroStudy"), TEXT("The hero of the player buys a spell or a point of a sphere with his ability points; without a name it lists what he may have"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UWarHeroes* Heroes = World ? World->GetSubsystem<UWarHeroes>() : nullptr;
			if (!Heroes || !Heroes->Own())
			{
				return;
			}
			for (const FWarLesson& Each : Args.IsEmpty() ? WarMagic::Lessons(*Heroes->Own()) : TArray<FWarLesson>())
			{
				UE_LOG(LogWar, Display, TEXT("%s: %s, %d points. %s"), *Each.Id.ToString(), *Each.Name, Each.Price, *Each.Why);
			}
			UE_CLOG(!Args.IsEmpty(), LogWar, Display, TEXT("%s"), Heroes->Study(FName(*Args[0])) ? TEXT("Learned") : TEXT("He cannot have it"));
		}));
	FAutoConsoleCommandWithWorld ForgetHero(TEXT("warlords.HeroForget"), TEXT("The hero of the player is new again, from the next match on"),
		FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
		{
			if (UWarHeroes* Heroes = World ? World->GetSubsystem<UWarHeroes>() : nullptr)
			{
				Heroes->Forget();
			}
		}));
}
#endif
