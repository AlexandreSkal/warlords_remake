#include "Game/Hud/WarRetinuePage.h"

#include "Game/Hero/WarRetinue.h"
#include "Game/WarCatalog.h"

const FKey WarHud::MemberKeys[RetinueButtons] = {EKeys::Q, EKeys::W, EKeys::E, EKeys::R, EKeys::T, EKeys::Y, EKeys::U, EKeys::I};

namespace
{
	const FKey RecruitKeys[WarHud::RetinueButtons] = {EKeys::A, EKeys::S, EKeys::D, EKeys::F, EKeys::G, EKeys::H, EKeys::J, EKeys::K};
	const FName PageId(TEXT("retinue"));
	const FString MemberId(TEXT("member-")), RecruitId(TEXT("recruit-"));

	void List(TArray<FWarButton>& Into, const TArray<FWarVeteran>& Who, TConstArrayView<FKey> Keys, const FString& Id)
	{
		for (int32 Index = 0; Index < FMath::Min(Who.Num(), Keys.Num()); ++Index)
		{
			FWarButton& Button = Into.AddDefaulted_GetRef();
			Button.Key = Keys[Index];
			Button.Id = FName(Id + FString::FromInt(Index));
			Button.Name = WarHud::NameOf(Who[Index]);
			Button.Text = WarHud::About(Who[Index]);
		}
	}

	/** Whom the match took from him, or else the best he ever lost. */
	FString Dead(const TArray<FWarVeteran>& Graves)
	{
		TArray<FString> Now;
		for (const FWarVeteran& Each : Graves)
		{
			if (Each.Ago == 1)
			{
				Now.Add(Each.Name);
			}
		}
		if (!Now.IsEmpty())
		{
			return TEXT("Fallen in this match: ") + FString::Join(Now, TEXT(", "));
		}
		return Graves.IsEmpty() ? FString() : FString::Printf(TEXT("%d in the graveyard, the best of them %s"), Graves.Num(), *WarHud::NameOf(Graves[0]));
	}
}

FString WarHud::NameOf(const FWarVeteran& Who)
{
	const FWarUnitType* Sheet = FWarCatalog::Get().Unit(Who.Type);
	const FString Type = Sheet ? Sheet->Name : Who.Type.ToString();
	return Who.Name.IsEmpty() || Who.Name == Type ? Type : Who.Name + TEXT(", ") + Type;
}

FString WarHud::About(const FWarVeteran& Who)
{
	const int32 Price = WarRetinue::Price(Who);
	return FString::Printf(TEXT("level %d, Combat %d, %d point%s"), Who.Level, Who.Combat, Price, Price == 1 ? TEXT("") : TEXT("s"));
}

void FWarRetinuePage::Show(WarHud::FGrowth& Shown, const UWarVeterans& Now) const
{
	if (Shown.Lines.IsEmpty())
	{
		return;
	}
	const FWarRetinue& Own = Now.Own();
	FWarButton& Button = Shown.Pages.AddDefaulted_GetRef();
	Button.Key = EKeys::Eight;
	Button.Id = PageId;
	Button.Name = bOpen ? TEXT("Your hero") : TEXT("Retinue");
	Button.Text = bOpen ? TEXT("back to him") : Now.Recruits().IsEmpty() ? FString::Printf(TEXT("%d of %d places"), Own.Members.Num(), Now.Places()) : FString::Printf(TEXT("%d may join"), Now.Recruits().Num());
	if (!bOpen)
	{
		return;
	}
	Shown.Buttons.Reset();
	Shown.Skills.Reset();
	Shown.Abilities.Reset();
	Shown.Spells.Reset();
	List(Shown.Members, Own.Members, WarHud::MemberKeys, MemberId);
	List(Shown.Recruits, Now.Recruits(), RecruitKeys, RecruitId);
	if (Now.IsFull() && !Shown.Recruits.IsValidIndex(Picked))
	{
		for (FWarButton& Each : Shown.Members) { Each.Why = TEXT("no room among those who wait"); }
	}
	if (Shown.Recruits.IsValidIndex(Picked))
	{
		Shown.Recruits[Picked].bOn = true;
		Shown.Recruits[Picked].Why = TEXT("whose place does he take?");
	}
	Shown.Lines = {FString::Printf(TEXT("Retinue: %d of %d places"), Own.Members.Num(), Now.Places()),
		Shown.Recruits.IsValidIndex(Picked) ? TEXT("Choose the member who leaves for him") : TEXT("Choose who joins, or a member to send away. The rest leave with the next match."),
		Dead(Own.Graves)};
}

void FWarRetinuePage::Press(FName What, UWarVeterans& Now)
{
	const FString Id = What.ToString();
	const int32 Before = Picked;
	if (What == PageId)
	{
		bOpen = !bOpen;
		Picked = INDEX_NONE;
	}
	else if (bOpen && Id.StartsWith(RecruitId))
	{
		const int32 Recruit = FCString::Atoi(*Id.RightChop(RecruitId.Len()));
		Picked = Now.Take(Recruit) || Before == Recruit || !Now.Recruits().IsValidIndex(Recruit) ? INDEX_NONE : Recruit;
	}
	else if (bOpen && Id.StartsWith(MemberId))
	{
		const int32 Member = FCString::Atoi(*Id.RightChop(MemberId.Len()));
		Before == INDEX_NONE ? Now.Dismiss(Member) : Now.Swap(Before, Member);
		Picked = INDEX_NONE;
	}
}
