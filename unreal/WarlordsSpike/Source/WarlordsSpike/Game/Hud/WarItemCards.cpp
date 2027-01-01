#include "Engine/World.h"
#include "Game/Hero/WarItems.h"
#include "Game/Hud/WarHudModel.h"
#include "Game/WarMatch.h"
#include "Game/WarUnit.h"

namespace
{
	FWarButton CardOf(const TCHAR* Where, int32 Number, const FWarItem& Item, const FString& Place, const FString& How)
	{
		FWarButton Card;
		Card.Id = FName(FString::Printf(TEXT("%s-%d"), Where, Number));
		Card.Name = Item.IsThere() ? Item.Name : Place;
		if (!Item.IsThere())
		{
			Card.Why = TEXT("Empty");
			return Card;
		}
		Card.OtherPrice = Place;
		Card.Look = Item.Artifact.IsNone() ? FName() : FName(TEXT("items/") + Item.Artifact.ToString());
		const FString Set = WarItems::SetText(Item);
		Card.Text = Item.Says() + (Set.IsEmpty() ? FString() : TEXT(". ") + Set) + TEXT(". ") + How;
		return Card;
	}
}

TArray<FWarButton> WarHud::Items(const UWarMatch& Match, int32 Side)
{
	TArray<FWarButton> Cards;
	const UWarUnit* Hero = Match.Hero(Side);
	if (!Hero)
	{
		return Cards;
	}
	const UWarItems& Rules = *Match.GetWorld()->GetSubsystem<UWarItems>();
	if (const FWarOfferedItems* Offer = Rules.Offered(Side))
	{
		for (int32 Index = 0; Index < Offer->Items.Num(); ++Index)
		{
			const FWarItem& Item = Offer->Items[Index];
			Cards.Add(CardOf(TEXT("offer"), Index, Item, WarItems::PlaceName(FWarHeroItems().PlaceFor(Item)), TEXT("Click: this one, and none of the others")));
		}
		FWarButton& None = Cards.AddDefaulted_GetRef();
		None.Id = TEXT("refuse");
		None.Name = TEXT("None of them");
		None.Text = TEXT("The spell takes no mana then");
		None.OtherPrice = FString::Printf(TEXT("%d mana back"), Offer->Mana);
	}
	else
	{
		const FWarHeroItems& His = Hero->Learned().Items;
		for (int32 Place = 0; Place < FWarHeroItems::All; ++Place)
		{
			Cards.Add(CardOf(TEXT("place"), Place, His.At(Place), WarItems::PlaceName(Place),
				Place < FWarHeroItems::Worn ? TEXT("Click: into the backpack. Ctrl+click: drop it") : TEXT("Click: wear it. Ctrl+click: drop it")));
		}
		if (const FWarChest* Chest = Rules.Beside(Side))
		{
			for (int32 Index = 0; Index < Chest->Items.Num(); ++Index)
			{
				Cards.Add(CardOf(TEXT("chest"), Index, Chest->Items[Index], TEXT("In the chest"), TEXT("Click: take it")));
			}
		}
	}
	TArray<FString> Names;
	for (int32 Index = 0; Index < Cards.Num(); ++Index)
	{
		// A place keeps its letter whatever lies in it.
		Names.Add(Cards[Index].Id.ToString().StartsWith(TEXT("place-")) ? WarItems::PlaceName(Index) : Cards[Index].Name);
	}
	const TArray<TCHAR> Keys = Letters(Names, TEXT("OC")); // O closes the page, and Ctrl+C converts
	for (int32 Index = 0; Index < Cards.Num(); ++Index) { Cards[Index].Key = FKey(FName(1, &Keys[Index])); }
	return Cards;
}
