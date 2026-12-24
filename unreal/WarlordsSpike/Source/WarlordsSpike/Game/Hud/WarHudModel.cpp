#include "Game/Hud/WarHudModel.h"

#include "Dom/JsonObject.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Economy/WarMine.h"
#include "Game/Hud/WarHudRules.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"

namespace
{
	constexpr double AlarmAgain = 10.0;    // seconds until the same fight is news again
	constexpr float AlarmNear = 2500.f;    // cm; farther away it is another fight

	const FName HudBuilderTag(TEXT("builder"));
	const FName HudHeroTag(TEXT("hero"));

	/** The rows of a list on a building's sheet. */
	TArray<const FJsonObject*> Rows(const FWarBuildingType& Type, const TCHAR* List)
	{
		TArray<const FJsonObject*> Found;
		const TArray<TSharedPtr<FJsonValue>>* Values = nullptr;
		if (Type.Raw && Type.Raw->TryGetArrayField(List, Values))
		{
			for (const TSharedPtr<FJsonValue>& Each : *Values)
			{
				Found.Add(Each->AsObject().Get());
			}
		}
		return Found;
	}

	FWarCost PriceOf(const FJsonObject& From)
	{
		FWarCost Price;
		const TSharedPtr<FJsonObject>* Cost = nullptr;
		if (From.TryGetObjectField(TEXT("cost"), Cost))
		{
			for (int32 Index = 0; Index < War::Resources; ++Index)
			{
				(*Cost)->TryGetNumberField(War::Name(EWarResource(Index)), Price[EWarResource(Index)]);
			}
		}
		return Price;
	}

	FString RequiresText(int32 Base, const TArray<FString>& Needs)
	{
		TArray<FString> Parts;
		if (Base > 0)
		{
			Parts.Add(FString::Printf(TEXT("Citadel level %d"), Base));
		}
		for (const FString& Need : Needs)
		{
			Parts.Add(WarHud::NameOf(FName(*Need)));
		}
		return FString::Join(Parts, TEXT(", "));
	}

	FString RequiresText(const FJsonObject& From)
	{
		int32 Base = 0;
		TArray<FString> Needs;
		From.TryGetNumberField(TEXT("baseLevel"), Base);
		From.TryGetStringArrayField(TEXT("requires"), Needs);
		return RequiresText(Base, Needs);
	}

	FString Whole(double Value)
	{
		return FString::FromInt(FMath::CeilToInt32(Value));
	}

	FString HitsText(const UWarBody& Body)
	{
		return Whole(Body.Hits) + TEXT(" / ") + Whole(Body.MaxHits);
	}

	void GiveKeys(TArray<FWarButton>& Cards)
	{
		TArray<FString> Names;
		for (const FWarButton& Card : Cards)
		{
			Names.Add(Card.Name);
		}
		const TArray<TCHAR> Keys = WarHud::Letters(Names);
		for (int32 Index = 0; Index < Cards.Num(); ++Index)
		{
			Cards[Index].Key = FKey(FName(1, &Keys[Index]));
		}
	}

	FString DoingText(const UWarUnit& Unit)
	{
		const FWarOrder* Now = Unit.Now();
		if (!Now)
		{
			return TEXT("Idle");
		}
		const FString Target = IsValid(Now->Target) ? TEXT(" ") + WarHud::NameOf(*Now->Target) : FString();
		FString Text;
		switch (Now->Kind)
		{
		case EWarOrder::Move: Text = TEXT("Moving"); break;
		case EWarOrder::Attack: Text = TEXT("Attacking") + Target; break;
		case EWarOrder::AttackMove: Text = TEXT("Advancing"); break;
		case EWarOrder::Hold: Text = TEXT("Holding its ground"); break;
		case EWarOrder::Patrol: Text = TEXT("On patrol"); break;
		case EWarOrder::Guard: Text = TEXT("Guarding") + Target; break;
		case EWarOrder::Convert: Text = TEXT("Converting") + Target; break;
		case EWarOrder::Work: Text = TEXT("Going to work"); break;
		case EWarOrder::Build: Text = TEXT("Building") + Target; break;
		case EWarOrder::Repair: Text = TEXT("Repairing") + Target; break;
		case EWarOrder::Garrison: Text = TEXT("Going into") + Target; break;
		case EWarOrder::Cast: Text = TEXT("Casting"); break;
		}
		const int32 More = Unit.Queue().Num() - 1;
		return More > 0 ? FString::Printf(TEXT("%s, then %d more"), *Text, More) : Text;
	}

	void DescribeUnit(const UWarMatch& Match, const UWarUnit& Unit, FWarPanel& Panel)
	{
		const FWarUnitType& Type = Unit.UnitType();
		Panel.Kind = FWarPanel::EKind::Unit;
		Panel.bHero = Unit.Has(HudHeroTag);
		Panel.Lines = {
			{TEXT("Combat"), FString::FromInt(Type.Combat)},
			{TEXT("Hits"), HitsText(Unit)},
			{TEXT("Speed"), FString::FromInt(FMath::RoundToInt32(Unit.Speed() / War::SpeedPoint))},
			{TEXT("Damage"), FString::Printf(TEXT("%d %s"), Type.Damage, War::Name(Type.DamageType))},
			{TEXT("Range"), Type.Range ? FString::FromInt(Type.Range) : TEXT("-")},
		};
		if (Panel.bOwn)
		{
			Panel.Doing = DoingText(Unit);
			Panel.Part = WarHudRules::Converting(Match, Unit);
		}
	}

	void DescribeGroup(const TArray<UWarUnit*>& Units, FWarPanel& Panel)
	{
		Panel.Kind = FWarPanel::EKind::Group;
		Panel.Type = NAME_None;
		Panel.Title = FString::Printf(TEXT("%d units"), Units.Num());
		Panel.Hits = Panel.MaxHits = 0.f;
		for (const UWarUnit* Unit : Units)
		{
			FWarTile* Tile = Panel.Tiles.FindByPredicate([&](const FWarTile& Each) { return Each.Type == Unit->Type; });
			if (!Tile)
			{
				Tile = &Panel.Tiles.AddDefaulted_GetRef();
				Tile->Type = Unit->Type;
				Tile->Name = WarHud::NameOf(*Unit);
			}
			++Tile->Count;
			Tile->Hits += Unit->Hits;
			Tile->MaxHits += Unit->MaxHits;
			Panel.Hits += Unit->Hits;
			Panel.MaxHits += Unit->MaxHits;
		}
		Panel.Tiles.StableSort([](const FWarTile& A, const FWarTile& B) { return A.Count > B.Count; });
	}

	void DescribeBuilding(const UWarMatch& Match, const UWarBuilding& Building, FWarPanel& Panel)
	{
		Panel.Kind = FWarPanel::EKind::Building;
		Panel.Lines.Add({TEXT("Hits"), HitsText(Building)});
		const int32 Levels = Rows(Building.BuildingType(), TEXT("levels")).Num();
		if (Levels > 1)
		{
			Panel.Lines.Add({TEXT("Level"), FString::Printf(TEXT("%d of %d"), Building.Level, Levels)});
		}
		if (!Building.IsFinished())
		{
			Panel.Part = Building.Built;
			Panel.Doing = FString::Printf(TEXT("Being built, %d%%"), FMath::RoundToInt32(Building.Built * 100.f));
		}
		if (!Panel.bOwn)
		{
			return;
		}
		Panel.bCanDestroy = true;
		for (const FWarWork& Work : Building.Queue)
		{
			const bool bLevel = Work.What == Building.Type;
			Panel.Queue.Add({Work.What, bLevel ? FString::Printf(TEXT("Level %d"), Building.Level + 1) : WarHud::NameOf(Work.What), Work.Seconds > 0.f ? Work.Done / Work.Seconds : 0.f});
		}
		const float Converting = WarHudRules::Converting(Match, Building);
		if (Building.IsFinished() && !Building.Queue.IsEmpty())
		{
			const FWarWork& Work = Building.Queue[0];
			Panel.Part = Panel.Queue[0].Part;
			Panel.Doing = Panel.Queue[0].Name + TEXT(", ") + WarHud::Clock(FMath::CeilToDouble(Work.Seconds - Work.Done));
		}
		else if (Converting >= 0.f)
		{
			Panel.Part = Converting;
			Panel.Doing = TEXT("Converting");
		}
	}

	void DescribeMine(const UWarMatch& Match, const UWarMine& Mine, FWarPanel& Panel)
	{
		Panel.Kind = FWarPanel::EKind::Mine;
		Panel.Lines = {
			{TEXT("Owner"), Panel.bOwn ? TEXT("You") : Panel.bEnemy ? TEXT("The enemy") : TEXT("Nobody")},
			{TEXT("Level"), FString::FromInt(Mine.Level)},
			{TEXT("Hits"), HitsText(Mine)},
			{TEXT("Left"), Mine.Stock > 0 ? FString::Printf(TEXT("%d %s"), Mine.Stock, War::Name(Mine.Kind)) : TEXT("Run dry")},
			{TEXT("Workers"), FString::Printf(TEXT("%d of %d"), Mine.Workers, WarHudRules::MinePlaces(Match))},
		};
		if (Mine.Ruined > 0.f)
		{
			Panel.Doing = TEXT("In ruins, back in ") + WarHud::Clock(FMath::CeilToDouble(Mine.Ruined));
		}
		Panel.bCanDestroy = Panel.bOwn && Mine.Ruined <= 0.f;
	}
}

FString FWarButton::KeyText() const
{
	return (bCtrl ? TEXT("^") : TEXT("")) + Key.ToString();
}

TArray<UWarUnit*> WarHud::Units(int32 Side, FBodies Selection)
{
	TArray<UWarUnit*> Found;
	for (UWarBody* Body : Selection)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (Unit && Unit->IsAlive() && Unit->GetSide() == Side)
		{
			Found.Add(Unit);
		}
	}
	return Found;
}

UWarBuilding* WarHud::Building(int32 Side, FBodies Selection)
{
	if (!Units(Side, Selection).IsEmpty())
	{
		return nullptr;
	}
	for (UWarBody* Body : Selection)
	{
		UWarBuilding* Found = Cast<UWarBuilding>(Body);
		if (Found && Found->IsAlive() && Found->GetSide() == Side)
		{
			return Found;
		}
	}
	return nullptr;
}

FWarPanel WarHud::Panel(const UWarMatch& Match, int32 Side, FBodies Selection)
{
	FWarPanel Panel;
	const TArray<UWarUnit*> Own = Units(Side, Selection);
	const UWarBody* Body = !Own.IsEmpty() ? Own[0] : Selection.IsEmpty() ? nullptr : Selection[0];
	if (!IsValid(Body))
	{
		return Panel;
	}
	Panel.Type = Body->Type;
	Panel.Title = NameOf(*Body);
	Panel.bOwn = Body->GetSide() == Side;
	Panel.bEnemy = !Panel.bOwn && Body->GetSide() != War::Neutral;
	Panel.Hits = Body->Hits;
	Panel.MaxHits = Body->MaxHits;
	if (Own.Num() > 1)
	{
		DescribeGroup(Own, Panel);
	}
	else if (const UWarUnit* Unit = Cast<UWarUnit>(Body))
	{
		DescribeUnit(Match, *Unit, Panel);
	}
	else if (const UWarBuilding* AsBuilding = Cast<UWarBuilding>(Body))
	{
		DescribeBuilding(Match, *AsBuilding, Panel);
	}
	else if (const UWarMine* Mine = Cast<UWarMine>(Body))
	{
		DescribeMine(Match, *Mine, Panel);
	}
	return Panel;
}

TArray<FWarButton> WarHud::Grid(const UWarMatch& Match, int32 Side, FBodies Selection)
{
	TArray<FWarButton> Buttons;
	const auto Add = [&](const TCHAR* Id, const TCHAR* Name, FKey Key, const TCHAR* Icon, const TCHAR* Text) -> FWarButton&
	{
		FWarButton& Made = Buttons.AddDefaulted_GetRef();
		Made.Id = Id;
		Made.Name = Name;
		Made.Key = Key;
		Made.Icon = Icon;
		Made.Text = Text;
		return Made;
	};
	const TArray<UWarUnit*> Own = Units(Side, Selection);
	if (!Own.IsEmpty())
	{
		const auto Any = [&](FName Tag) { return Own.ContainsByPredicate([&](const UWarUnit* Unit) { return Unit->Has(Tag); }); };
		Add(TEXT("attack"), TEXT("Attack"), EKeys::A, TEXT("attack"), TEXT("Click an enemy, or the ground to advance and fight on the way"));
		Add(TEXT("guard"), TEXT("Guard"), EKeys::G, TEXT("guard"), TEXT("Click an own unit or building to protect it"));
		Add(TEXT("patrol"), TEXT("Patrol"), EKeys::P, TEXT("patrol"), TEXT("Click where to walk to and back"));
		Add(TEXT("hold"), TEXT("Hold"), EKeys::D, TEXT("lock"), TEXT("Stand here and fight only what comes in reach"));
		Add(TEXT("stop"), TEXT("Stop"), EKeys::X, TEXT("cancel"), TEXT("Forget every order"));
		if (Any(HudBuilderTag))
		{
			Add(TEXT("build"), TEXT("Build"), EKeys::B, TEXT("build"), TEXT("Choose a building"));
			Add(TEXT("walls"), TEXT("Walls and towers"), EKeys::W, TEXT("walls"), TEXT("Choose a wall, a tower or a mortar"));
			Add(TEXT("repair"), TEXT("Repair"), EKeys::E, TEXT("repair"), TEXT("Click a damaged building or an unfinished site"));
		}
		if (Own.ContainsByPredicate([&](const UWarUnit* Unit) { return WarHudRules::CanConvert(Match, *Unit); }))
		{
			Add(TEXT("convert"), TEXT("Convert"), EKeys::C, TEXT("convert"), TEXT("Take every mine and building around")).bCtrl = true;
		}
	}
	else if (const UWarBuilding* Own1 = Building(Side, Selection); Own1 && Own1->IsFinished())
	{
		if (IsProducer(*Own1))
		{
			Add(TEXT("produce"), TEXT("Produce"), EKeys::K, TEXT("produce"), TEXT("Units and researches"));
		}
		const TArray<const FJsonObject*> Levels = Rows(Own1->BuildingType(), TEXT("levels"));
		if (Levels.IsValidIndex(Own1->Level))
		{
			FWarButton& Upgrade = Add(TEXT("upgrade"), TEXT("Upgrade"), EKeys::U, TEXT("upgrade"), TEXT(""));
			Upgrade.Name = FString::Printf(TEXT("Upgrade to level %d"), Own1->Level + 1);
			Upgrade.Price = PriceOf(*Levels[Own1->Level]);
			Upgrade.Why = WarHudRules::WhyNotUpgrade(Match, *Own1);
		}
		if (!Rows(Own1->BuildingType(), TEXT("trains")).IsEmpty())
		{
			Add(TEXT("rally"), TEXT("Rally point"), EKeys::X, TEXT("guard"), TEXT("Click where new units go; a right click does the same"));
		}
		if (WarHudRules::Converting(Match, *Own1) >= 0.f)
		{
			Add(TEXT("stop-converting"), TEXT("Stop converting"), EKeys::C, TEXT("cancel"), TEXT("What it had done is lost")).bCtrl = true;
		}
		else if (WarHudRules::CanConvert(Match, *Own1))
		{
			Add(TEXT("convert"), TEXT("Convert"), EKeys::C, TEXT("convert"), TEXT("Take every mine and building around; it makes nothing meanwhile")).bCtrl = true;
		}
	}
	return Buttons;
}

TArray<FWarButton> WarHud::Buildings(const UWarMatch& Match, int32 Side, bool bWalls)
{
	TArray<FWarButton> Cards;
	const AWarSide* Owner = Match.Side(Side);
	for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
	{
		const FWarBuildingType& Type = Each.Value;
		const bool bWorks = !Rows(Type, TEXT("trains")).IsEmpty() || !Rows(Type, TEXT("researches")).IsEmpty() || !Rows(Type, TEXT("levels")).IsEmpty();
		if (!Owner || Type.Race != Owner->Race || bWorks == bWalls)
		{
			continue;
		}
		FWarButton& Card = Cards.AddDefaulted_GetRef();
		Card.Id = Type.Id;
		Card.Name = Type.Name;
		Card.Price = Type.Cost;
		TArray<FString> Makes;
		for (const FJsonObject* Row : Rows(Type, TEXT("trains")))
		{
			Makes.Add(NameOf(FName(*Row->GetStringField(TEXT("unit")))));
		}
		const int32 Researches = Rows(Type, TEXT("researches")).Num();
		if (Researches)
		{
			Makes.Add(FString::Printf(TEXT("%d researches"), Researches));
		}
		Card.Text = FString::Printf(TEXT("%d hits, %s to build"), Type.Hits, *Clock(Type.BuildSeconds)) + (Makes.IsEmpty() ? FString() : TEXT(". Makes: ") + FString::Join(Makes, TEXT(", ")));
		TArray<FString> Needs;
		for (const FName Need : Type.Requires)
		{
			Needs.Add(Need.ToString());
		}
		Card.Requires = RequiresText(Type.BaseLevel, Needs);
		Card.Why = WarHudRules::WhyNotBuild(Match, Side, Type.Id);
	}
	GiveKeys(Cards);
	return Cards;
}

TArray<FWarButton> WarHud::Products(const UWarMatch& Match, const UWarBuilding& Building)
{
	TArray<FWarButton> Cards;
	const AWarSide* Owner = Match.Side(Building.GetSide());
	const auto Add = [&](FName Id, const FJsonObject& Row) -> FWarButton&
	{
		FWarButton& Card = Cards.AddDefaulted_GetRef();
		Card.Id = Id;
		Card.Name = NameOf(Id);
		Card.Requires = RequiresText(Row);
		Card.Count = Building.Queue.FilterByPredicate([&](const FWarWork& Work) { return Work.What == Id; }).Num();
		return Card;
	};
	for (const FJsonObject* Row : Rows(Building.BuildingType(), TEXT("trains")))
	{
		const FName Id(*Row->GetStringField(TEXT("unit")));
		FWarButton& Card = Add(Id, *Row);
		if (const FWarUnitType* Unit = FWarCatalog::Get().Unit(Id))
		{
			Card.Price = Unit->Cost;
			Card.Text = FString::Printf(TEXT("Combat %d, hits %d, speed %d, damage %d%s. Takes %s, army %d"), Unit->Combat, Unit->Hits, Unit->Speed, Unit->Damage,
				*(Unit->Range ? FString::Printf(TEXT(", range %d"), Unit->Range) : FString()), *Clock(Unit->BuildSeconds), Unit->ArmyPoints);
		}
		int32 Level = 0;
		if (Row->TryGetNumberField(TEXT("level"), Level) && Level > 1)
		{
			Card.Requires += FString::Printf(TEXT("%slevel %d here"), Card.Requires.IsEmpty() ? TEXT("") : TEXT(", "), Level);
		}
		Card.Why = WarHudRules::WhyNotTrain(Match, Building, Id);
	}
	const TArray<const FJsonObject*> Researches = Rows(Building.BuildingType(), TEXT("researches"));
	for (const FJsonObject* Row : Researches)
	{
		const FName Id(*Row->GetStringField(TEXT("id")));
		TArray<FString> Needs;
		Row->TryGetStringArrayField(TEXT("requires"), Needs);
		// A step of a row of researches shows when the one before it is known.
		const bool bLater = Needs.ContainsByPredicate([&](const FString& Need)
		{
			return !FWarCatalog::Get().Building(FName(*Need)) && (!Owner || !Owner->Known.Contains(FName(*Need)));
		});
		if (bLater || (Owner && Owner->Known.Contains(Id)))
		{
			continue;
		}
		FWarButton& Card = Add(Id, *Row);
		Card.Price = PriceOf(*Row);
		Row->TryGetStringField(TEXT("effect"), Card.Text);
		double Seconds = 0.0;
		if (Row->TryGetNumberField(TEXT("seconds"), Seconds))
		{
			Card.Text += TEXT(" Takes ") + Clock(Seconds);
		}
		Card.Why = WarHudRules::WhyNotResearch(Match, Building, Id);
	}
	GiveKeys(Cards);
	return Cards;
}

TArray<TCHAR> WarHud::Letters(const TArray<FString>& Names)
{
	TArray<TCHAR> Taken;
	for (const FString& Name : Names)
	{
		const FString Upper = Name.ToUpper();
		TArray<FString> Words;
		Upper.ParseIntoArrayWS(Words);
		FString Wanted;
		for (int32 Index = Words.Num() - 1; Index >= 0; --Index)
		{
			if (Words[Index].Len() > 2)
			{
				Wanted += Words[Index].Left(1);
			}
		}
		Wanted += Upper + TEXT("ABCDEFGHIJKLMNOPQRSTUVWXYZ");
		for (const TCHAR Letter : Wanted)
		{
			if (Letter >= 'A' && Letter <= 'Z' && !Taken.Contains(Letter))
			{
				Taken.Add(Letter);
				break;
			}
		}
	}
	return Taken;
}

FString WarHud::Initials(const FString& Name)
{
	TArray<FString> Words;
	Name.ParseIntoArrayWS(Words);
	if (Words.Num() < 2)
	{
		return Name.Left(2);
	}
	FString Result;
	for (const FString& Word : Words)
	{
		const int32 At = Word.StartsWith(TEXT("(")) ? 1 : 0;
		Result += Word.Mid(At, At ? 3 : 1).Replace(TEXT(")"), TEXT("")).ToUpper(); // "(II)" keeps its number
	}
	return Result.Left(4);
}

FString WarHud::PriceText(const FWarCost& Price, const TCHAR* Between)
{
	TArray<FString> Parts;
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		if (const int32 Amount = Price[EWarResource(Index)])
		{
			Parts.Add(FString::Printf(TEXT("%d %s"), Amount, War::Name(EWarResource(Index))));
		}
	}
	return Parts.IsEmpty() ? TEXT("Free") : FString::Join(Parts, Between);
}

FString WarHud::Clock(double Seconds)
{
	const int32 All = FMath::Max(0, FMath::FloorToInt32(Seconds + UE_KINDA_SMALL_NUMBER));
	return All >= 3600 ? FString::Printf(TEXT("%d:%02d:%02d"), All / 3600, All / 60 % 60, All % 60) : FString::Printf(TEXT("%d:%02d"), All / 60, All % 60);
}

FString WarHud::NameOf(FName What)
{
	const FWarCatalog& Catalog = FWarCatalog::Get();
	if (const FWarUnitType* Unit = Catalog.Unit(What))
	{
		return Unit->Name;
	}
	if (const FWarBuildingType* Building = Catalog.Building(What))
	{
		return Building->Name;
	}
	for (const TPair<FName, FWarBuildingType>& Each : Catalog.Buildings)
	{
		for (const FJsonObject* Row : Rows(Each.Value, TEXT("researches")))
		{
			if (FName(*Row->GetStringField(TEXT("id"))) == What)
			{
				return Row->GetStringField(TEXT("name"));
			}
		}
	}
	return What.ToString();
}

FString WarHud::NameOf(const UWarBody& Body)
{
	if (const UWarMine* Mine = Cast<UWarMine>(&Body))
	{
		static const TCHAR* Names[] = {TEXT("Gold Mine"), TEXT("Ore Mine"), TEXT("Crystal Mine"), TEXT("Quarry")};
		return Names[int32(Mine->Kind)];
	}
	return Body.Sheet() ? Body.Sheet()->Name : Body.Type.ToString();
}

TArray<FVector2D> WarHud::Cells(const FWarBuildingType& Type, int32 Turns)
{
	const TSharedPtr<FJsonObject>* Footprint = nullptr;
	TArray<FString> Shape;
	if (Type.Raw && Type.Raw->TryGetObjectField(TEXT("footprint"), Footprint))
	{
		(*Footprint)->TryGetStringArrayField(TEXT("shape"), Shape);
	}
	TArray<FVector2D> Found;
	for (int32 Y = 0; Y < Type.Footprint.Y; ++Y) // rows from the back to the front, which looks to +X
	{
		for (int32 X = 0; X < Type.Footprint.X; ++X)
		{
			if (Shape.IsValidIndex(Y) && Shape[Y].IsValidIndex(X) && Shape[Y][X] == '.')
			{
				continue;
			}
			FVector2D At((Y + 0.5 - Type.Footprint.Y * 0.5) * War::Cell, (X + 0.5 - Type.Footprint.X * 0.5) * War::Cell);
			for (int32 Turn = 0; Turn < (Turns & 3); ++Turn)
			{
				At = FVector2D(-At.Y, At.X); // as a yaw of 90 degrees
			}
			Found.Add(At);
		}
	}
	return Found;
}

UWarBody* WarHud::Next(const UWarMatch& Match, int32 Side, const UWarBody* After, TFunctionRef<bool(const UWarBody&)> Fits)
{
	UWarBody* First = nullptr;
	bool bPassed = false;
	for (UWarBody* Body : Match.Bodies())
	{
		if (IsValid(Body) && Body->IsAlive() && Body->GetSide() == Side && Fits(*Body))
		{
			if (bPassed)
			{
				return Body;
			}
			First = First ? First : Body;
		}
		bPassed |= Body == After;
	}
	return First;
}

bool WarHud::IsIdleBuilder(const UWarBody& Body)
{
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	return Unit && Unit->Has(HudBuilderTag) && !Unit->Now();
}

bool WarHud::IsProducer(const UWarBody& Body)
{
	const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	return Building && Building->IsFinished() && (!Rows(Building->BuildingType(), TEXT("trains")).IsEmpty() || !Rows(Building->BuildingType(), TEXT("researches")).IsEmpty());
}

bool WarHud::IsHero(const UWarBody& Body)
{
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	return Unit && Unit->Has(HudHeroTag);
}

WarHud::EEnd WarHud::End(const UWarMatch& Match, int32 Side)
{
	const AWarSide* Mine = Match.Side(Side);
	if (!Mine || Mine->bLost)
	{
		return Mine ? EEnd::Defeat : EEnd::None;
	}
	const bool bRival = Match.Sides().ContainsByPredicate([&](const AWarSide* Each) { return Each != Mine && !Each->bLost; });
	return bRival || Match.Sides().Num() < 2 ? EEnd::None : EEnd::Victory;
}

FVector2D FWarMapView::ToMap(const FVector& World) const
{
	return FVector2D(Half - World.Y, World.X + Half) / (2.0 * Half);
}

FVector FWarMapView::ToWorld(const FVector2D& Map) const
{
	return FVector(Map.Y * 2.0 * Half - Half, Half - Map.X * 2.0 * Half, 0.0);
}

void FWarGroups::Save(int32 Slot, WarHud::FBodies Bodies, bool bAdd)
{
	if (Slot < 1 || Slot > Slots || Bodies.IsEmpty())
	{
		return;
	}
	if (!bAdd)
	{
		Members[Slot].Reset();
	}
	for (UWarBody* Body : Bodies)
	{
		for (TArray<TWeakObjectPtr<UWarBody>>& Group : Members)
		{
			Group.Remove(Body);
		}
		Members[Slot].Add(Body);
	}
}

TArray<UWarBody*> FWarGroups::Living(int32 Slot) const
{
	TArray<UWarBody*> Found;
	if (Slot >= 1 && Slot <= Slots)
	{
		for (const TWeakObjectPtr<UWarBody>& Each : Members[Slot])
		{
			if (Each.IsValid() && Each->IsAlive())
			{
				Found.Add(Each.Get());
			}
		}
	}
	return Found;
}

void FWarMessages::Post(const FEntry& Entry)
{
	Entries.Add(Entry);
	if (Entries.Num() > Kept)
	{
		Entries.RemoveAt(0);
	}
	Cursor = INDEX_NONE;
}

const FWarMessages::FEntry* FWarMessages::Cycle()
{
	if (Entries.IsEmpty())
	{
		return nullptr;
	}
	Cursor = Cursor > 0 ? Cursor - 1 : Entries.Num() - 1;
	return &Entries[Cursor];
}

const FWarMessages::FEntry* FWarMessages::Shown() const
{
	return Entries.IsEmpty() ? nullptr : &Entries[Cursor == INDEX_NONE ? Entries.Num() - 1 : Cursor];
}

TArray<FWarMessages::FEntry> FWarWatch::Look(const UWarMatch& Match, int32 Side)
{
	TArray<FWarMessages::FEntry> News;
	const auto Tell = [&](const FString& Text, const FVector& Place, bool bAlarm = false)
	{
		if (bLooked)
		{
			News.Add({Text, Place, bAlarm});
		}
	};
	for (UWarBody* Body : Match.Bodies())
	{
		if (!IsValid(Body) || !Body->IsAlive())
		{
			continue; // told below
		}
		const UWarBuilding* Building = Cast<UWarBuilding>(Body);
		FSeen Now;
		Now.Hits = Body->Hits;
		Now.Side = Body->GetSide();
		Now.Level = Building ? Building->Level : 0;
		Now.bFinished = !Building || Building->IsFinished();
		Now.Place = Body->Place();
		const bool bOwn = Now.Side == Side;
		FSeen* Was = Seen.Find(Body);
		Now.Name = Was ? Was->Name : WarHud::NameOf(*Body);
		Now.bTell = bOwn && (Building || WarHud::IsHero(*Body));
		if (!Was)
		{
			if (bOwn && Body->IsA<UWarUnit>())
			{
				Tell(Now.Name + TEXT(" ready"), Now.Place);
			}
			Seen.Add(Body, MoveTemp(Now));
			continue;
		}
		if (Was->Side != Now.Side)
		{
			if (bOwn)
			{
				Tell(Now.Name + TEXT(" is yours"), Now.Place);
			}
			else if (Was->Side == Side)
			{
				Tell(Now.Name + TEXT(" lost"), Now.Place, true);
			}
		}
		else if (bOwn)
		{
			if (!Was->bFinished && Now.bFinished)
			{
				Tell(Now.Name + TEXT(" finished"), Now.Place);
			}
			if (Now.Level > Was->Level && Was->Level > 0)
			{
				Tell(FString::Printf(TEXT("%s is now level %d"), *Now.Name, Now.Level), Now.Place);
			}
			if (Now.Hits < Was->Hits && (Match.Seconds() - AlarmAt >= AlarmAgain || FVector::Dist2D(AlarmPlace, Now.Place) > AlarmNear))
			{
				AlarmAt = Match.Seconds();
				AlarmPlace = Now.Place;
				Tell(Now.Name + TEXT(" is under attack"), Now.Place, true);
			}
		}
		*Was = MoveTemp(Now);
	}
	for (auto It = Seen.CreateIterator(); It; ++It)
	{
		if (!It.Key().IsValid() || !It.Key()->IsAlive())
		{
			if (It.Value().bTell)
			{
				Tell(It.Value().Name + (It.Value().Level ? TEXT(" destroyed") : TEXT(" has fallen")), It.Value().Place, true);
			}
			It.RemoveCurrent();
		}
	}
	if (const AWarSide* Mine = Match.Side(Side))
	{
		for (const FName Research : Mine->Known)
		{
			bool bAlready = false;
			Known.Add(Research, &bAlready);
			if (!bAlready)
			{
				Tell(WarHud::NameOf(Research) + TEXT(" learned"), FVector::ZeroVector);
			}
		}
	}
	for (const AWarSide* Each : Match.Sides())
	{
		bool bAlready = !Each->bLost;
		if (Each->bLost)
		{
			Lost.Add(Each->Number, &bAlready);
		}
		if (!bAlready)
		{
			Tell(Each->Number == Side ? FString(TEXT("You have been defeated!")) : FString::Printf(TEXT("Side %d has been defeated!"), Each->Number), FVector::ZeroVector);
		}
	}
	bLooked = true;
	return News;
}
