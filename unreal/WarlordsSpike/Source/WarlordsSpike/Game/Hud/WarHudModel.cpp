#include "Game/Hud/WarHudModel.h"

#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Buildings/WarWallShooters.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Economy/WarMine.h"
#include "Game/Economy/WarTrade.h"
#include "Game/Hero/WarAbility.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Magic/WarMagic.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "Game/Weather/WarWeather.h"

namespace
{
	constexpr double AlarmAgain = 10.0;    // seconds until the same fight is news again
	constexpr float AlarmNear = 2500.f;    // cm; farther away it is another fight

	constexpr float RouteGap = 450.f;      // cm, see WarHud::Routes

	/** As the stocks at the top of the screen. */
	constexpr EWarResource TradeOrder[] = {EWarResource::Gold, EWarResource::Metal, EWarResource::Stone, EWarResource::Crystal};

	const FName HudBuilderTag(TEXT("builder"));
	const FName HudHeroTag(TEXT("hero"));

	const UWarBuildings& Works(const UWarMatch& Match) { return *Match.GetWorld()->GetSubsystem<UWarBuildings>(); }
	const UWarCombat& Combat(const UWarMatch& Match) { return *Match.GetWorld()->GetSubsystem<UWarCombat>(); }
	const UWarTrade& Trades(const UWarMatch& Match) { return *Match.GetWorld()->GetSubsystem<UWarTrade>(); }
	const UWarEconomy& Economy(const UWarMatch& Match) { return *Match.GetWorld()->GetSubsystem<UWarEconomy>(); }

	FString RequiresText(FName Race, int32 Base, const TArray<FName>& Needs)
	{
		TArray<FString> Parts;
		if (Base > 0)
		{
			Parts.Add(FString::Printf(TEXT("%s level %d"), *UWarBuildings::BaseOf(Race), Base));
		}
		for (const FName Need : Needs)
		{
			Parts.Add(WarHud::NameOf(Need));
		}
		return FString::Join(Parts, TEXT(", "));
	}

	/** What each formation is good for, in the order of EWarFormation. */
	const TCHAR* const FormationTexts[] = {
		TEXT("Fighters in front, shooters behind them, riders at the sides"),
		TEXT("Two rows: more of them strike at once"),
		TEXT("One row of fighters, as wide as it gets, the others behind"),
		TEXT("Narrow and deep, for the march and for gates"),
		TEXT("One behind the other"),
		TEXT("The strongest at the point, to break through"),
		TEXT("Wide apart: stones and spells hit fewer of them"),
		TEXT("Fighters all round, shooters and casters inside"),
		TEXT("Fighters in two groups at the sides, shooters between them"),
	};

	/** What each attitude does, in the order of EWarStance. */
	const TCHAR* const StanceTexts[] = {
		TEXT("Attacks enemies near, follows them, and walks back"),
		TEXT("Attacks enemies near, follows them, and stays where the fight ends"),
		TEXT("Attacks enemies near, but does not go far from its post"),
		TEXT("Attacks only what it can reach, and never walks"),
		TEXT("Runs from enemies, and walks back when it is quiet"),
		TEXT("Wanders over the map looking for enemies"),
		TEXT("Wanders over the map and never fights"),
		TEXT("Like Standard, and casts by itself when it is of use"),
	};

	FString StanceName(EWarStance Stance)
	{
		return FName::NameToDisplayString(StaticEnum<EWarStance>()->GetNameStringByValue(int64(Stance)), false);
	}

	/** What a spell does, in words: {0} its points, {1} its radius in metres, {2} its stones, {3} its minutes. */
	FString SpellText(FName Spell, const TArray<FString>& Row)
	{
		static const TMap<FName, FString> Texts = {
			{TEXT("doomstones"), TEXT("Lifts {2} stones and hurls them at the nearest enemy within {1} m. Each does {0} damage to the first it meets")},
			{TEXT("stonecall"), TEXT("Calls a creature to fight at his side. It takes room in the army")},
			{TEXT("heal-group"), TEXT("Heals {0} hits of each friend within {1} m")},
			{TEXT("cure"), TEXT("Frees friends within {1} m from terror, awe, chaos, poison and disease, and guards them from fear for a while")},
			{TEXT("ring-of-fire"), TEXT("Fire rolls outwards {1} m and does {0} damage to each enemy it passes")},
			{TEXT("resist-fire"), TEXT("Friends within {1} m take no damage from fire for {3} minutes")},
			{TEXT("hand-of-ice"), TEXT("Throws a shard of ice at each enemy within {1} m. Each does {0} damage to the first it meets")},
			{TEXT("drain-mana"), TEXT("Takes {0} mana from each enemy within {1} m who has any")},
			{TEXT("lightning"), TEXT("Lightning strikes every enemy unit within {1} m. It does {0} damage to each")},
			{TEXT("berserker"), TEXT("Friends within {1} m go wild for {3} minutes: {0} Combat more and faster, but they hunt by themselves and lose a hit each second")},
			{TEXT("light-darkness"), TEXT("Turns day into night, or night into day")}};
		return FString::Format(*Texts.FindRef(Spell), {Row[3], FString::Printf(TEXT("%.0f"), FCString::Atof(*Row[4]) * War::Cell / 100.f), Row[5], FString::Printf(TEXT("%.0f"), FCString::Atof(*Row[6]) / 60.f)});
	}

	/** The rows of the spells of units: Unit, Spell, Mana, Points, Radius, Stones, Seconds. */
	void EachSpell(FName Unit, TFunctionRef<void(const TArray<FString>&)> Do)
	{
		if (const FWarTable* Table = FWarCatalog::Get().Table(TEXT("spellcaster"), TEXT("unit-spells")))
		{
			for (const TArray<FString>& Row : Table->Rows)
			{
				if (FName(*Row[0]) == Unit)
				{
					Do(Row);
				}
			}
		}
	}

	/** What a spell of a hero does; {3} are seconds here. */
	FString SpellText(const FWarHero& Hero, const FWarSpell& Spell, int32 Degree, float Reach)
	{
		return FString::Format(*Spell.Says, {WarMagic::Points(Hero, Spell, Degree), FString::Printf(TEXT("%.0f"), Reach / 100.f), FString(), FString::Printf(TEXT("%.0f"), Spell.Seconds[Degree])});
	}

	/** The same as he casts it now. */
	FString SpellText(const UWarMatch& Match, const UWarUnit& Hero, const FWarSpell& Spell)
	{
		const UWarMagic& Magic = *Match.GetWorld()->GetSubsystem<UWarMagic>();
		const int32 Degree = Magic.Degree(Hero, Spell);
		return SpellText(Hero.Learned(), Spell, Degree, Combat(Match).SpellReach(Hero, Spell, Degree))
			+ FString::Printf(TEXT(". Works %d times in 100"), Magic.Chance(Hero, Spell));
	}

	bool IsCaster(const UWarBody& Body)
	{
		const UWarUnit* Hero = Cast<UWarUnit>(&Body);
		bool bKnows = Hero && !Body.GetWorld()->GetSubsystem<UWarMagic>()->Known(*Hero).IsEmpty();
		EachSpell(Body.Type, [&](const TArray<FString>&) { bKnows = true; });
		return bKnows;
	}

	FString Whole(double Value)
	{
		return FString::FromInt(FMath::CeilToInt32(Value));
	}

	FString HitsText(const UWarBody& Body)
	{
		return Whole(Body.Hits) + TEXT(" / ") + Whole(Body.MaxHits);
	}

	void GiveKeys(TArray<FWarButton>& Cards, const FString& Not = FString())
	{
		TArray<FString> Names;
		for (const FWarButton& Card : Cards)
		{
			Names.Add(Card.Name);
		}
		const TArray<TCHAR> Keys = WarHud::Letters(Names, Not);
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
		case EWarOrder::Climb: Text = TEXT("Going up on") + Target; break;
		case EWarOrder::Cast: Text = TEXT("Casting"); break;
		}
		const int32 More = Unit.Queue().Num() - 1;
		return More > 0 ? FString::Printf(TEXT("%s, then %d more"), *Text, More) : Text;
	}

	/** As DoingText, with the fights and fears that come without an order. */
	FString NowText(const UWarMatch& Match, const UWarUnit& Unit)
	{
		const FName Dread = Combat(Match).Dread(Unit);
		const UWarBody* Victim = Unit.Now() ? nullptr : Combat(Match).Victim(Unit);
		return !Dread.IsNone() ? TEXT("In ") + Dread.ToString() : Combat(Match).Alight(Unit) ? FString(TEXT("Burning")) : Combat(Match).Berserk(Unit) ? FString(TEXT("Berserk")) : Combat(Match).Drunk(Unit) ? FString(TEXT("Drunk")) : Victim ? TEXT("Fighting ") + WarHud::NameOf(*Victim) : DoingText(Unit);
	}

	/**
	 * "50 +5" or "15 -3", as the panel of WBC2 (0x4d58a0): first what it has of its own, then all that is not:
	 * research, hero, spells, illness and sky in one number.
	 */
	FString Beside(int32 Own, int32 Now)
	{
		return Now == Own ? FString::FromInt(Own) : FString::Printf(TEXT("%d %+d"), Own, Now - Own);
	}

	/** The values of its sheet and its levels; the others are those of UWarCombat::Fighter. */
	FWarFighter OwnValues(const UWarUnit& Unit)
	{
		FWarFighter Own = WarRules::OnPaper(Unit.UnitType());
		Own.Combat += Unit.MoreCombat;
		Own.Speed += Own.Speed > 0.f ? Unit.MoreSpeed : 0;
		return Own;
	}

	FString DamageText(const FWarFighter& Own, const FWarFighter& Now)
	{
		return Beside(Own.Damage, Now.Damage) + TEXT(" ") + War::Name(Now.DamageType);
	}

	/** "P2 S2 C2 F2 M4 +1": one bonus for all, or each with its own when they differ. */
	FString ArmorText(const FWarFighter& Own, const FWarFighter& Now)
	{
		static constexpr TPair<EWarDamage, TCHAR> Kinds[] = {{EWarDamage::Piercing, 'P'}, {EWarDamage::Slashing, 'S'}, {EWarDamage::Crushing, 'C'}, {EWarDamage::Fire, 'F'}, {EWarDamage::Magic, 'M'}};
		const auto More = [&](int32 Kind) { return Now.Armor[Kind] - Own.Armor[Kind]; };
		bool bSame = true;
		for (int32 Kind = 1; Kind < War::DamageTypes; ++Kind)
		{
			bSame &= More(Kind) == More(0);
		}
		TArray<FString> Parts;
		for (const TPair<EWarDamage, TCHAR>& Each : Kinds)
		{
			const int32 Kind = int32(Each.Key);
			Parts.Add(FString::Printf(TEXT("%c%d"), Each.Value, Own.Armor[Kind]) + (!bSame && More(Kind) ? FString::Printf(TEXT("%+d"), More(Kind)) : FString()));
		}
		if (bSame && More(0))
		{
			Parts.Add(FString::Printf(TEXT("%+d"), More(0)));
		}
		return FString::Join(Parts, TEXT(" "));
	}

	/** In cells. */
	FString ViewText(const UWarBody& Body)
	{
		const auto Cells = [&](bool bResearch) { return FMath::RoundToInt32(UWarSight::Of(Body, bResearch) / War::Cell); };
		return Beside(Cells(false), Cells(true));
	}

	void DescribeUnit(const UWarMatch& Match, const UWarUnit& Unit, FWarPanel& Panel)
	{
		const FWarUnitType& Type = Unit.UnitType();
		Panel.Kind = FWarPanel::EKind::Unit;
		Panel.bHero = Unit.Has(HudHeroTag);
		const FWarFighter Own = OwnValues(Unit), Now = Combat(Match).Fighter(Unit);
		Panel.Lines = {
			{TEXT("Combat"), Beside(Own.Combat, Now.Combat)},
			{TEXT("Hits"), HitsText(Unit)},
			{TEXT("Speed"), Beside(FMath::RoundToInt32(Own.Speed), FMath::RoundToInt32(Now.Speed))},
			{TEXT("Damage"), DamageText(Own, Now)},
		};
		if (Type.Range)
		{
			Panel.Lines.Add({TEXT("Range"), Beside(Own.Range, Now.Range)});
		}
		Panel.Lines.Add({TEXT("Armor"), ArmorText(Own, Now)});
		Panel.Lines.Add({TEXT("View"), ViewText(Unit)});
		if (const FName Ill = Combat(Match).Illness(Unit); !Ill.IsNone())
		{
			const int32 Less = Combat(Match).Weakened(Unit);
			Panel.Lines.Add({TEXT("Health"), Ill == TEXT("poison") ? FString(TEXT("Poisoned")) : FString::Printf(TEXT("Diseased (-%d)"), Less)});
		}
		if (Panel.bHero)
		{
			const FWarHero& Hero = Unit.Learned();
			Panel.Lines.Add({TEXT("Level"), Hero.Next() ? FString::Printf(TEXT("%d (%d / %d)"), Hero.Level, Hero.Experience, Hero.Next()) : FString::FromInt(Hero.Level)});
		}
		else if (UWarExperience::Learns(Unit))
		{
			const int32 Next = UWarExperience::Next(Unit);
			Panel.Lines.Add({TEXT("Level"), Next ? FString::Printf(TEXT("%d (%d / %d)"), Unit.Level, Unit.Experience, Next) : FString::FromInt(Unit.Level)});
		}
		if (Panel.bOwn)
		{
			Panel.Lines.Add({TEXT("Attitude"), StanceName(Unit.Stance)});
			if (const float Most = Combat(Match).MostMana(Unit); Most > 0.f)
			{
				Panel.Lines.Add({TEXT("Mana"), FString::Printf(TEXT("%d / %.0f"), FMath::FloorToInt32(Combat(Match).Mana(Unit)), Most)});
			}
			Panel.Doing = NowText(Match, Unit);
			Panel.Part = Unit.Converting;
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
		const int32 Levels = Building.Plan().Levels.Num();
		if (Levels > 1)
		{
			Panel.Lines.Add({TEXT("Level"), FString::Printf(TEXT("%d of %d"), Building.Level, Levels)});
		}
		if (!Building.IsFinished())
		{
			Panel.Part = Building.Built;
			Panel.Doing = FString::Printf(TEXT("%s, %d%%"), Building.Builder || !Panel.bOwn ? TEXT("Being built") : TEXT("Waits for a builder"), FMath::RoundToInt32(Building.Built * 100.f));
		}
		if (!Panel.bOwn)
		{
			return;
		}
		Panel.bCanDestroy = true;
		const FWarSheet* Sheet = Building.Sheet();
		if (Building.IsFinished() && Sheet && Sheet->Damage > 0)
		{
			// Its own values, and beside them what those inside add.
			const FWarFighter Now = Combat(Match).Fighter(Building), Own = WarRules::OnPaper(*Sheet, true);
			const auto Add = [&](const TCHAR* Name, int32 Mine, int32 All, const TCHAR* Kind)
			{
				Panel.Lines.Add({Name, Beside(Mine, All) + Kind});
			};
			Add(TEXT("Combat"), Own.Combat, Now.Combat, TEXT(""));
			Add(TEXT("Speed"), FMath::RoundToInt32(Own.Speed), FMath::RoundToInt32(Now.Speed), TEXT(""));
			Add(TEXT("Damage"), Own.Damage, Now.Damage, *(TEXT(" ") + FString(War::Name(Now.DamageType))));
			Add(TEXT("Range"), Own.Range, Now.Range, TEXT(""));
			Panel.Lines.Add({TEXT("Armor"), ArmorText(Own, Now)});
			Panel.Lines.Add({TEXT("View"), ViewText(Building)});
		}
		const bool bWall = Building.Plan().Walkway > 0.f;
		const int32 Places = bWall ? Match.GetWorld()->GetSubsystem<UWarWallShooters>()->Places(Building).Num() : Building.Plan().Garrison;
		if (Places && Building.IsFinished())
		{
			const TArray<UWarUnit*> Crew = WarHud::Crew(Match, Building);
			Panel.Lines.Add({bWall ? TEXT("On the wall") : TEXT("Inside"), FString::Printf(TEXT("%d of %d"), Crew.Num(), Places)});
			for (const UWarUnit* Unit : Crew)
			{
				Panel.Crew.Add(IsValid(Unit) ? FWarSlot{Unit->Type, WarHud::NameOf(*Unit), Unit->Hits / Unit->MaxHits} : FWarSlot());
			}
		}
		const AWarSide* Owner = Match.Side(Building.GetSide());
		const FName Race = Owner ? Owner->Race : FName();
		for (const FWarWork& Work : Building.Queue)
		{
			const bool bLevel = Work.What == Building.Type;
			Panel.Queue.Add({Work.What, bLevel ? FString::Printf(TEXT("Level %d"), Building.Level + 1) : WarHud::NameOf(Work.What), Work.Seconds > 0.f ? Work.Done / Work.Seconds : 0.f,
				bLevel ? WarHud::LookOfLevel(Race, Building.Type, Building.Level + 1) : Building.Plan().Research(Work.What) ? WarHud::LookOfUpgrade(Race, Work.What) : FName()});
		}
		if (!Building.Repeats.IsEmpty())
		{
			Panel.Lines.Add({TEXT("Repeats"), FString::JoinBy(Building.Repeats, TEXT(", "), [](FName Each) { return WarHud::NameOf(Each); })});
		}
		if (Building.IsFinished() && !Building.Queue.IsEmpty())
		{
			const FWarWork& Work = Building.Queue[0];
			Panel.Part = Panel.Queue[0].Part;
			Panel.Doing = Panel.Queue[0].Name + TEXT(", ") + WarHud::Clock(FMath::CeilToDouble(Work.Seconds - Work.Done));
		}
		else if (Building.IsConverting())
		{
			Panel.Part = Building.Converting;
			Panel.Doing = TEXT("Converting");
		}
		else if (Building.RepairLeft > 0.f)
		{
			Panel.Doing = TEXT("In repair");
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
			{TEXT("Workers"), FString::Printf(TEXT("%d of %d"), Mine.Workers, Economy(Match).Places())},
			{Panel.bOwn ? TEXT("Pays") : TEXT("Would pay"), FString::Printf(TEXT("%.2f a second"), Economy(Match).IncomePerSecond(Mine))},
		};
		if (Mine.Ruined > 0.f)
		{
			Panel.Doing = TEXT("In ruins, back in ") + WarHud::Clock(FMath::CeilToDouble(Mine.Ruined));
		}
		Panel.bCanDestroy = Panel.bOwn && Mine.Ruined <= 0.f;
	}
}

FString FWarPanel::Subtitle() const
{
	TArray<FString> Parts;
	for (const TPair<FString, FString>& Each : Lines)
	{
		if (Each.Key == TEXT("Owner") || Each.Key == TEXT("Attitude"))
		{
			Parts.Add(Each.Value);
		}
		else if (Each.Key == TEXT("Level"))
		{
			Parts.Add(TEXT("Level ") + Each.Value);
		}
	}
	return FString::Join(Parts, TEXT(", "));
}

TArray<TPair<FString, FString>> FWarPanel::Rows() const
{
	return Lines.FilterByPredicate([](const TPair<FString, FString>& Each) { return Each.Key != TEXT("Owner") && Each.Key != TEXT("Attitude") && Each.Key != TEXT("Level") && Each.Key != TEXT("Hits"); });
}

FString FWarButton::KeyText() const
{
	return (bCtrl ? TEXT("^") : TEXT("")) + Key.ToString();
}

FString FWarButton::PriceText(const TCHAR* Between) const
{
	return Price == FWarCost() ? OtherPrice : WarHud::PriceText(Price, Between);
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
	const UWarSight* Sight = Match.GetWorld()->GetSubsystem<UWarSight>();
	if (const FWarMemory* Seen = Sight && !Sight->Sees(Side, *Body) ? Sight->Remembers(Side, *Body) : nullptr)
	{
		// In the fog of war: what he saw last, and nothing of now.
		Panel.Kind = Seen->bMine ? FWarPanel::EKind::Mine : FWarPanel::EKind::Building;
		Panel.bEnemy = Seen->Side != War::Neutral && Seen->Side != Side;
		Panel.Hits = Seen->Hits;
		Panel.MaxHits = Seen->MaxHits;
		Panel.Lines = {{TEXT("Hits"), Whole(Seen->Hits) + TEXT(" / ") + Whole(Seen->MaxHits)}, {TEXT("Level"), FString::FromInt(Seen->Level)}};
		Panel.Doing = TEXT("As it was last seen");
		return Panel;
	}
	Panel.bOwn = Body->GetSide() == Side;
	Panel.bEnemy = !Panel.bOwn && Body->GetSide() != War::Neutral;
	Panel.Hits = Body->Hits;
	Panel.MaxHits = Body->MaxHits;
	for (const UWarBody* Each : WithStance(Side, Selection))
	{
		Panel.Stance = !Panel.bHasStance || Panel.Stance == Each->Stance ? TOptional<EWarStance>(Each->Stance) : TOptional<EWarStance>();
		Panel.bHasStance = true;
	}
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
	const auto AddConvert = [&](const UWarBody& By, const TCHAR* More) -> FWarButton&
	{
		const UWarEconomy& Rules = Economy(Match);
		FWarButton& Made = Add(TEXT("convert"), TEXT("Convert"), EKeys::C, TEXT("convert"), TEXT(""));
		Made.bCtrl = true;
		Made.Text = FString::Printf(TEXT("Take the mines and buildings within %d m, in %s%s"), FMath::RoundToInt32(Rules.Reach(By) / 100.f), *Clock(Rules.ConvertSeconds(By)), More);
		Made.Why = Rules.InReach(By).IsEmpty() ? TEXT("There is nothing here to convert") : TEXT("");
		return Made;
	};
	const auto AddDestroy = [&] { Add(TEXT("destroy"), TEXT("Destroy"), EKeys::D, TEXT("destroy"), TEXT("Tear it down. It does not come back")).bCtrl = true; };
	const TArray<UWarUnit*> Own = Units(Side, Selection);
	if (!Own.IsEmpty())
	{
		const auto Any = [&](FName Tag) { return Own.ContainsByPredicate([&](const UWarUnit* Unit) { return Unit->Has(Tag); }); };
		Add(TEXT("attack"), TEXT("Attack"), EKeys::A, TEXT("attack"), TEXT("Click an enemy, or the ground to advance and fight on the way"));
		Add(TEXT("guard"), TEXT("Guard"), EKeys::G, TEXT("guard"), TEXT("Click an own unit or building to protect it"));
		Add(TEXT("patrol"), TEXT("Patrol"), EKeys::P, TEXT("patrol"), TEXT("Click where to walk to and back"));
		Add(TEXT("hold"), TEXT("Hold"), EKeys::Z, TEXT("lock"), TEXT("Stand here and fight only what comes in reach"));
		Add(TEXT("stop"), TEXT("Stop"), EKeys::X, TEXT("cancel"), TEXT("Forget every order"));
		if (Any(HudBuilderTag))
		{
			Add(TEXT("build"), TEXT("Build"), EKeys::B, TEXT("build"), TEXT("Choose a building"));
			Add(TEXT("walls"), TEXT("Walls and towers"), EKeys::W, TEXT("walls"), TEXT("Choose a wall, a tower or a mortar"));
			const AWarSide* Owner = Match.Side(Side);
			const bool bNever = Owner && !UWarBuildings::NeverRepairs(Owner->Race).IsEmpty();
			Add(TEXT("repair"), bNever ? TEXT("Go on building") : TEXT("Repair"), EKeys::E, TEXT("repair"), bNever ? TEXT("Click an unfinished site") : TEXT("Click a damaged building or an unfinished site"));
		}
		const TArray<UWarUnit*> Converters = Own.FilterByPredicate([&](const UWarUnit* Unit) { return Economy(Match).CanConvert(*Unit); });
		if (!Converters.IsEmpty())
		{
			// The button tells of one who has something to take, whoever is first in the group.
			UWarUnit* const* Near = Converters.FindByPredicate([&](const UWarUnit* Unit) { return !Economy(Match).InReach(*Unit).IsEmpty(); });
			AddConvert(Near ? **Near : *Converters[0], TEXT(""));
		}
		if (Own.ContainsByPredicate([](const UWarUnit* Unit) { return IsCaster(*Unit); }))
		{
			Add(TEXT("spells"), TEXT("Spells"), EKeys::S, TEXT("crystal"), TEXT("Choose a spell"));
		}
		if (const FName What(TEXT("dwarven-brew")); (Match.Side(Side)->Known.Contains(What) || Match.Side(Side)->Has(EWarCheat::Unlocked)) && Own.ContainsByPredicate([](const UWarUnit* Unit) { return UWarCombat::Drinks(*Unit); }))
		{
			const auto Of = [&](const TCHAR* Name) { return FMath::RoundToInt32(FWarCatalog::Get().Number(What, Name)); };
			FWarButton& Brew = Add(TEXT("brew"), TEXT("Dwarven Brew"), EKeys::L, TEXT("produce"), TEXT(""));
			Brew.Text = FString::Printf(TEXT("The Dwarves drink: Combat and Speed +%d and no fear for %d seconds. %d gold each"), Of(TEXT("combat")), Of(TEXT("seconds")), Of(TEXT("gold")));
			TArray<TObjectPtr<UWarBody>> Who;
			Who.Append(Own);
			Brew.Price = Works(Match).BrewPrice(Side, Who);
			Brew.Why = Works(Match).WhyNotBrew(Side, Who);
		}
	}
	else if (const UWarBuilding* Own1 = Building(Side, Selection); Own1 && !Own1->IsFinished())
	{
		if (Own1->Builder)
		{
			Add(TEXT("leave"), TEXT("Send the builder out"), EKeys::X, TEXT("cancel"), TEXT("The site waits for another"));
		}
		AddDestroy();
	}
	else if (Own1)
	{
		const FWarBuildingPlan& Plan = Own1->Plan();
		if (IsProducer(*Own1))
		{
			Add(TEXT("produce"), TEXT("Produce"), EKeys::K, TEXT("produce"), TEXT("Units and researches"));
		}
		for (const FName What : UWarBuildings::CallsOf(Own1->Type))
		{
			const FWarOffer* Known = Plan.Research(What);
			const TArray<FString>* Power = UWarBuildings::PowerRow(What);
			FWarButton& Call = Add(*What.ToString(), Known ? *Known->Name : *What.ToString(), Power ? FKey(*(*Power)[2]) : EKeys::S, TEXT("produce"), TEXT(""));
			Call.Text = Power ? (*Power)[6] : FString::Printf(TEXT("%d units come at once, as many as the army has room for"), Works(Match).CallCount(*Own1, What));
			Call.Price = Works(Match).CallPrice(*Own1, What);
			Call.Why = Works(Match).WhyNotCall(*Own1, What);
		}
		if (UWarTrade::IsPost(Own1->Type))
		{
			FWarButton& Trade = Add(TEXT("trade"), TEXT("Trade"), EKeys::T, TEXT("trade"), TEXT("Change one resource into another"));
			Trade.Why = Trades(Match).WhyNot(*Own1);
		}
		if (!Plan.Trains.IsEmpty())
		{
			Add(TEXT("rally"), TEXT("Rally point"), EKeys::X, TEXT("guard"), TEXT("Click where new units go; a right click does the same"));
		}
		if (Plan.Garrison)
		{
			Add(TEXT("unload"), TEXT("Unload"), EKeys::O, TEXT("unload"), TEXT("All inside come out; a click on one lets out that one")).Why = Own1->Crew.IsEmpty() ? TEXT("Nobody is inside. Send units in with a right click on it") : TEXT("");
		}
		if (Plan.bGate)
		{
			Add(TEXT("lock"), Own1->bLocked ? TEXT("Open") : TEXT("Lock"), EKeys::L, TEXT("lock"), Own1->bLocked ? TEXT("Your units pass again") : TEXT("Nobody passes, not even your own"));
		}
		if (Plan.Walkway > 0.f && !Works(Match).GetWorld()->GetSubsystem<UWarWallShooters>()->Places(*Own1).IsEmpty())
		{
			Add(TEXT("unload"), TEXT("Come down"), EKeys::O, TEXT("unload"), TEXT("All on this wall come down; a click on one brings down that one")).Why = Crew(Match, *Own1).IsEmpty() ? TEXT("Nobody is up. Send units that shoot with a right click on it") : TEXT("");
		}
		if (Own1->Hits < Own1->MaxHits && UWarBuildings::NeverRepairs(Match.Side(Side)->Race).IsEmpty())
		{
			for (const bool bFast : {false, true})
			{
				FWarButton& Repair = Add(bFast ? TEXT("repair-fast") : TEXT("repair-building"), bFast ? TEXT("Repair fast") : TEXT("Repair"), EKeys::E, TEXT("repair"), bFast ? TEXT("Dearer, and done sooner") : TEXT("Its hits come back in time"));
				Repair.bCtrl = bFast;
				Repair.Price = Works(Match).RepairPrice(*Own1, bFast);
				Repair.Why = Works(Match).WhyNotRepair(*Own1, bFast);
			}
		}
		if (Own1->IsConverting())
		{
			Add(TEXT("stop-converting"), TEXT("Stop converting"), EKeys::C, TEXT("cancel"), TEXT("What it had done is lost")).bCtrl = true;
		}
		else if (Economy(Match).CanConvert(*Own1))
		{
			FWarButton& Convert = AddConvert(*Own1, TEXT(". It makes nothing meanwhile"));
			Convert.Why = Own1->Queue.IsEmpty() ? Convert.Why : TEXT("It is busy");
		}
		AddDestroy();
	}
	else if (const UWarMine* Mine = Selection.IsEmpty() ? nullptr : Cast<UWarMine>(Selection[0]); Mine && Mine->GetSide() == Side && Mine->Ruined <= 0.f)
	{
		AddDestroy();
	}
	// It goes before Aggressive and Defensive, which are on the page of attitudes as well.
	if (Units(Side, Selection).Num() > 1 && Buttons.Num() + 2 <= GridButtons)
	{
		Add(TEXT("formation"), TEXT("Formation"), EKeys::F, TEXT("formation"), TEXT("Choose how they stand and march"));
	}
	if (const TArray<UWarBody*> Willing = WithStance(Side, Selection); !Willing.IsEmpty())
	{
		// Aggressive and Defensive keep their keys when there is no room for their buttons.
		const auto All = [&](EWarStance Stance) { return !Willing.ContainsByPredicate([&](const UWarBody* Each) { return Each->Stance != Stance; }); };
		if (Buttons.Num() + 3 <= GridButtons)
		{
			Add(TEXT("aggressive"), TEXT("Aggressive"), EKeys::V, TEXT("aggressive"), StanceTexts[int32(EWarStance::Aggressive)]).bOn = All(EWarStance::Aggressive);
			Add(TEXT("defensive"), TEXT("Defensive"), EKeys::D, TEXT("defensive"), StanceTexts[int32(EWarStance::Defensive)]).bOn = All(EWarStance::Defensive);
		}
		if (Buttons.Num() < GridButtons)
		{
			Add(TEXT("attitudes"), TEXT("Attitude"), EKeys::J, TEXT("attitudes"), TEXT("Choose what to do without an order"));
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
		const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Type.Id);
		const bool bWorks = !Plan.Trains.IsEmpty() || !Plan.Researches.IsEmpty() || Plan.Levels.Num() > 1;
		if (!Owner || Type.Race != Owner->Race || bWorks == bWalls)
		{
			continue;
		}
		FWarButton& Card = Cards.AddDefaulted_GetRef();
		Card.Id = Type.Id;
		Card.Name = Type.Name;
		Card.Price = Works(Match).Price(Side, Type.Cost);
		TArray<FString> Makes;
		for (const FWarOffer& Offer : Plan.Trains)
		{
			Makes.Add(Offer.Name);
		}
		const int32 Researches = Plan.Researches.FilterByPredicate([&](const FWarOffer& Offer) { return !UWarTrade::IsNeedless(Type.Id, Owner->Race, Offer.Id); }).Num();
		if (Researches)
		{
			Makes.Add(FString::Printf(TEXT("%d researches"), Researches));
		}
		Card.Text = FString::Printf(TEXT("%d hits, %s to build"), Type.Hits, *Clock(Type.BuildSeconds)) + (Makes.IsEmpty() ? FString() : TEXT(". Makes: ") + FString::Join(Makes, TEXT(", ")));
		Card.Requires = RequiresText(Type.Race, Type.BaseLevel, Type.Requires);
		Card.Why = Works(Match).WhyNotBuild(Side, Type.Id);
	}
	GiveKeys(Cards);
	return Cards;
}

TArray<FWarButton> WarHud::Products(const UWarMatch& Match, const UWarBuilding& Building)
{
	TArray<FWarButton> Cards;
	const AWarSide* Owner = Match.Side(Building.GetSide());
	const auto Add = [&](const FWarOffer& Offer) -> FWarButton&
	{
		FWarButton& Card = Cards.AddDefaulted_GetRef();
		Card.Id = Offer.Id;
		Card.Name = Offer.Name;
		Card.Price = Works(Match).Price(Building.GetSide(), Offer.Cost, Offer.Id);
		Card.Requires = RequiresText(Building.Sheet() ? Building.Sheet()->Race : FName(), Offer.BaseLevel, Offer.Requires);
		if (Offer.Level > 1)
		{
			Card.Requires += FString::Printf(TEXT("%slevel %d here"), Card.Requires.IsEmpty() ? TEXT("") : TEXT(", "), Offer.Level);
		}
		Card.Count = Building.Queue.FilterByPredicate([&](const FWarWork& Work) { return Work.What == Offer.Id; }).Num();
		Card.bRepeats = Building.Repeats.Contains(Offer.Id);
		return Card;
	};
	for (const FWarOffer& Offer : Building.Plan().Trains)
	{
		FWarButton& Card = Add(Offer);
		if (const FWarUnitType* Unit = FWarCatalog::Get().Unit(Offer.Id))
		{
			const FWarFighter New = Combat(Match).Newcomer(*Unit, Building.GetSide());
			Card.Text = FString::Printf(TEXT("Combat %s, hits %d, speed %s, damage %s%s. Takes %s, army %g"), *Beside(Unit->Combat, New.Combat), Unit->Hits, *Beside(Unit->Speed, FMath::RoundToInt32(New.Speed)), *Beside(Unit->Damage, New.Damage),
				*(Unit->Range ? TEXT(", range ") + Beside(Unit->Range, New.Range) : FString()), *Clock(Works(Match).Takes(Building.GetSide(), Offer)), UWarBuildings::ArmyPoints(Offer.Id));
		}
		Card.Why = Works(Match).WhyNotTrain(Building, Offer.Id);
	}
	for (const FWarOffer& Offer : Building.Plan().Researches)
	{
		// A step of a row of researches shows when the one before it is known.
		const bool bLater = Offer.Requires.ContainsByPredicate([&](FName Need) { return !FWarCatalog::Get().Building(Need) && (!Owner || !Owner->Known.Contains(Need)); });
		if (bLater || (Owner && Owner->Known.Contains(Offer.Id)) || (Owner && UWarTrade::IsNeedless(Building.Type, Owner->Race, Offer.Id)))
		{
			continue;
		}
		FWarButton& Card = Add(Offer);
		Card.Look = LookOfUpgrade(Owner ? Owner->Race : FName(), Offer.Id);
		Card.Text = Offer.Effect + TEXT(" Takes ") + Clock(Works(Match).Takes(Building.GetSide(), Offer));
		Card.Why = Works(Match).WhyNotResearch(Building, Offer.Id);
	}
	GiveKeys(Cards, TEXT("U"));
	if (Building.Level < Building.Plan().Levels.Num())
	{
		FWarButton Level;
		Level.Id = TEXT("upgrade");
		Level.Look = LookOfLevel(Owner ? Owner->Race : FName(), Building.Type, Building.Level + 1);
		Level.Name = FString::Printf(TEXT("Level %d"), Building.Level + 1);
		Level.Key = EKeys::U;
		Level.Price = Works(Match).Price(Building.GetSide(), Building.Plan().At(Building.Level + 1).Cost);
		Level.Text = FString::Printf(TEXT("Raises the %s. Takes %s"), *NameOf(Building), *Clock(Building.Plan().At(Building.Level + 1).Seconds));
		Level.Why = Works(Match).WhyNotUpgrade(Building);
		Level.Count = Building.Queue.FilterByPredicate([&](const FWarWork& Work) { return Work.What == Building.Type; }).Num();
		Cards.Insert(Level, 0);
	}
	return Cards;
}

FWarTrading WarHud::UsualTrade(const AWarSide& Side)
{
	FWarTrading Choice;
	for (const EWarResource Kind : TradeOrder)
	{
		Choice.From = Side.Stock[Kind] > Side.Stock[Choice.From] ? Kind : Choice.From;
	}
	Choice.For = Choice.From == EWarResource::Gold ? EWarResource::Metal : EWarResource::Gold;
	for (const EWarResource Kind : TradeOrder)
	{
		Choice.For = Kind != Choice.From && Side.Stock[Kind] < Side.Stock[Choice.For] ? Kind : Choice.For;
	}
	return Choice;
}

TArray<FWarButton> WarHud::Trade(const UWarMatch& Match, const UWarBuilding& Building, const FWarTrading& Choice)
{
	// A row of the keyboard for each question.
	static const FKey FromKeys[] = {EKeys::Q, EKeys::W, EKeys::E, EKeys::R};
	static const FKey ForKeys[] = {EKeys::A, EKeys::S, EKeys::D, EKeys::F};
	static const FKey AmountKeys[] = {EKeys::Z, EKeys::X, EKeys::C, EKeys::V, EKeys::B, EKeys::N};
	TArray<FWarButton> Cards;
	const AWarSide* Side = Match.Side(Building.GetSide());
	if (!Side || !UWarTrade::IsPost(Building.Type))
	{
		return Cards;
	}
	const auto Add = [&](const FString& Id, const FString& Name, const FKey& Key, bool bOn) -> FWarButton&
	{
		FWarButton& Card = Cards.AddDefaulted_GetRef();
		Card.Id = FName(*Id);
		Card.Name = Name;
		Card.Key = Key;
		Card.bOn = bOn;
		return Card;
	};
	for (const bool bFrom : {true, false})
	{
		for (int32 Index = 0; Index < War::Resources; ++Index)
		{
			const EWarResource Kind = TradeOrder[Index];
			const FString Name = War::Name(Kind);
			Add((bFrom ? TEXT("from-") : TEXT("for-")) + Name, FName::NameToDisplayString(Name, false), bFrom ? FromKeys[Index] : ForKeys[Index], Kind == (bFrom ? Choice.From : Choice.For)).Icon = War::Name(Kind);
		}
	}
	const FWarTable* Amounts = FWarCatalog::Get().Table(TEXT("trade"), TEXT("amounts"));
	for (int32 Index = 0; Amounts && Index < FMath::Min<int32>(Amounts->Rows.Num(), UE_ARRAY_COUNT(AmountKeys)); ++Index)
	{
		const FString& Amount = Amounts->Rows[Index][0];
		Add(TEXT("amount-") + Amount, Amount, AmountKeys[Index], FCString::Atoi(*Amount) == Choice.Amount);
	}
	FWarButton& Do = Add(TEXT("trade"), TEXT("Trade"), EKeys::T, false);
	Do.Why = Trades(Match).WhyNot(Building);
	if (Do.Why.IsEmpty())
	{
		const FWarDeal Deal = Trades(Match).Deal(*Side, Choice.From, Choice.For, Choice.Amount);
		Do.Why = Deal.Why;
		Do.Text = !Deal.Why.IsEmpty() ? FString() : Deal.Text()
			+ (Deal.Gives >= Choice.Amount ? TEXT("") : Side->Stock[Choice.For] + Deal.Gets >= Side->StockLimit ? TEXT(". There is no room for more") : TEXT(". You have no more"));
	}
	return Cards;
}

TArray<UWarBody*> WarHud::WithStance(int32 Side, FBodies Selection)
{
	TArray<UWarBody*> Found(Units(Side, Selection));
	if (UWarBuilding* Own = Building(Side, Selection); Own && Own->IsFinished())
	{
		Found.Add(Own);
	}
	return Found;
}

TArray<FWarButton> WarHud::Formations(int32 Side, FBodies Selection)
{
	TArray<FWarButton> Cards;
	const TArray<UWarUnit*> Group = Units(Side, Selection);
	const UEnum& Names = *StaticEnum<EWarFormation>();
	for (int32 Index = 0; Group.Num() > 1 && Index < UE_ARRAY_COUNT(FormationTexts); ++Index)
	{
		FWarButton& Card = Cards.AddDefaulted_GetRef();
		Card.Id = FName(Names.GetNameStringByValue(Index));
		Card.Name = EWarFormation(Index) == EWarFormation::DefensiveCircle ? FString(TEXT("Circle")) : FName::NameToDisplayString(Card.Id.ToString(), false); // two lines would lie on the picture
		Card.Text = FormationTexts[Index];
		Card.Look = FName(TEXT("form-") + Card.Id.ToString());
		Card.OtherPrice.Reset();
		Card.bOn = !Group.ContainsByPredicate([&](const UWarUnit* Each) { return Each->Formation != EWarFormation(Index); });
	}
	GiveKeys(Cards, TEXT("F")); // which closes the page again
	return Cards;
}

TArray<FWarButton> WarHud::Stances(FBodies Selection)
{
	TArray<FWarButton> Cards;
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(StanceTexts); ++Index)
	{
		const EWarStance Stance = EWarStance(Index);
		FWarButton& Card = Cards.AddDefaulted_GetRef();
		Card.Id = FName(StaticEnum<EWarStance>()->GetNameStringByValue(Index));
		Card.Name = StanceName(Stance);
		Card.Text = StanceTexts[Index];
		Card.OtherPrice.Reset();
		Card.bOn = !Selection.IsEmpty() && !Selection.ContainsByPredicate([&](const UWarBody* Each) { return Each->Stance != Stance; });
	}
	GiveKeys(Cards);
	return Cards;
}

UWarUnit* WarHud::Caster(const UWarMatch& Match, FBodies Selection, FName Spell)
{
	UWarUnit* Best = nullptr;
	for (UWarBody* Body : Selection)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		const FWarSpell* OfHero = Unit ? WarMagic::Find(Spell) : nullptr;
		bool bKnows = OfHero && Match.GetWorld()->GetSubsystem<UWarMagic>()->Knows(*Unit, *OfHero);
		EachSpell(Body->Type, [&](const TArray<FString>& Row) { bKnows |= FName(*Row[1]) == Spell; });
		if (Unit && bKnows && (!Best || Combat(Match).Mana(*Unit) > Combat(Match).Mana(*Best)))
		{
			Best = Unit;
		}
	}
	return Best;
}

TArray<FWarButton> WarHud::Spells(const UWarMatch& Match, FBodies Selection, int32 Page)
{
	const auto SkyIsFixed = [&] { return Match.GetWorld()->GetSubsystem<UWarWeather>()->Time() != EWarTime::Cycle; };
	TArray<FWarButton> Cards;
	for (const UWarBody* Body : Selection)
	{
		if (const UWarUnit* Hero = Cast<UWarUnit>(Body); Hero && UWarMagic::IsHero(*Hero))
		{
			for (const FWarSpell* Spell : Match.GetWorld()->GetSubsystem<UWarMagic>()->Known(*Hero))
			{
				if (Caster(Match, Selection, Spell->Id) != Hero)
				{
					continue; // a mage with more mana has the card
				}
				FWarButton& Card = Cards.AddDefaulted_GetRef();
				Card.Id = Spell->Id;
				Card.Name = Spell->Name;
				Card.OtherPrice = FString::Printf(TEXT("%d mana"), Spell->Mana);
				Card.Text = SpellText(Match, *Hero, *Spell);
				const int32 Lacks = FMath::CeilToInt32(Spell->Mana - Combat(Match).Mana(*Hero));
				Card.Why = Lacks > 0 ? FString::Printf(TEXT("Needs %d mana more"), Lacks) : Spell->More == TEXT("turn") && SkyIsFixed() ? FString(TEXT("The settings hold the time of day")) : Combat(Match).WhyNotCast(*Hero, *Spell);
			}
			continue;
		}
		EachSpell(Body->Type, [&](const TArray<FString>& Row)
		{
			const FName Spell(*Row[1]);
			const UWarUnit* First = Caster(Match, Selection, Spell);
			if ((First && UWarMagic::IsHero(*First)) || Cards.ContainsByPredicate([&](const FWarButton& Each) { return Each.Id == Spell; }))
			{
				return;
			}
			FWarButton& Card = Cards.AddDefaulted_GetRef();
			Card.Id = Spell;
			Card.Name = FName::NameToDisplayString(Row[1], false);
			Card.OtherPrice = Row[2] + TEXT(" mana");
			Card.Text = SpellText(Spell, Row);
			const UWarUnit* By = Caster(Match, Selection, Spell);
			const int32 Lacks = FMath::CeilToInt32(FCString::Atof(*Row[2]) - (By ? Combat(Match).Mana(*By) : 0.f));
			Card.Why = Lacks > 0 ? FString::Printf(TEXT("Needs %d mana more"), Lacks) : FString();
			if (Spell == TEXT("light-darkness") && SkyIsFixed())
			{
				Card.Why = TEXT("The settings hold the time of day");
			}
		});
	}
	if (constexpr int32 Most = 16; Cards.Num() > Most)
	{
		const int32 Each = Most - 1, Pages = FMath::DivideAndRoundUp(Cards.Num(), Each), This = Page % Pages, Left = FMath::Min(Each, Cards.Num() - This * Each);
		Cards = TArray<FWarButton>(Cards.GetData() + This * Each, Left);
		FWarButton& More = Cards.AddDefaulted_GetRef();
		More.Id = MoreSpells();
		More.Name = TEXT("More spells");
		More.Text = FString::Printf(TEXT("Page %d of %d"), This + 1, Pages);
	}
	GiveKeys(Cards);
	return Cards;
}

int32 WarHud::CardColumns(int32 Cards)
{
	return Cards <= 3 || Cards == 5 || Cards == 6 ? 3 : 4;
}

float WarHud::CardHeight(int32 Cards)
{
	const int32 Rows = FMath::DivideAndRoundUp(Cards, CardColumns(Cards));
	return Rows <= 1 ? 170.f : Rows == 2 ? 128.f : Rows == 3 ? 110.f : 92.f;
}

float WarHud::CardWide(int32 Cards)
{
	const int32 Columns = CardColumns(Cards);
	return FMath::FloorToFloat((PageWide - (Columns - 1) * CardGap) / Columns);
}

namespace
{
	/** An icon, its gap, the digits, and the gap to the next one: SWarScreen::Price. */
	float AmountWide(int32 Amount)
	{
		return Amount > 0 ? 15.f + 3.f + 8.f * FString::FromInt(Amount).Len() + 7.f : 0.f;
	}
}

int32 WarHud::PriceRow(const FWarCost& Price, EWarResource Kind, int32 Cards)
{
	float Wide = -7.f; // none after the last
	int32 Before = 0;
	bool bPassed = false;
	for (const EWarResource Each : PriceOrder)
	{
		bPassed |= Each == Kind;
		Before += !bPassed && Price[Each] > 0 ? 1 : 0;
		Wide += AmountWide(Price[Each]);
	}
	return Price[Kind] <= 0 ? INDEX_NONE : Wide > CardWide(Cards) - CardEdge ? Before / 2 : 0;
}

float WarHud::PriceWide(const FWarCost& Price, int32 Row, int32 Cards)
{
	float Wide = 0.f;
	for (const EWarResource Each : PriceOrder)
	{
		Wide += PriceRow(Price, Each, Cards) == Row ? AmountWide(Price[Each]) : 0.f;
	}
	return FMath::Max(0.f, Wide - 7.f);
}

FString WarHud::ShortName(const FString& Name)
{
	for (const TCHAR* Race : {TEXT("Dwarf "), TEXT("Dwarven ")})
	{
		if (Name.StartsWith(Race))
		{
			return Name.RightChop(FCString::Strlen(Race));
		}
	}
	return Name.Replace(TEXT(" (Dwarf)"), TEXT(""));
}

FString WarHud::ShortWhy(const FString& Why)
{
	const FString Level = TEXT("Needs a level ");
	FString Number, What;
	if (Why.StartsWith(Level) && Why.RightChop(Level.Len()).Split(TEXT(" "), &Number, &What))
	{
		return TEXT("Needs ") + What + TEXT(" ") + Number;
	}
	return Why.Replace(TEXT("Needs a "), TEXT("Needs "));
}


TArray<TCHAR> WarHud::Letters(const TArray<FString>& Names, const FString& Not)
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
			if (Letter >= 'A' && Letter <= 'Z' && !Taken.Contains(Letter) && !Not.Contains(FString::Chr(Letter)))
			{
				Taken.Add(Letter);
				break;
			}
		}
	}
	return Taken;
}

FName WarHud::LookOfUpgrade(FName Race, FName Research)
{
	return FName(Race.ToString() / Research.ToString());
}

FName WarHud::LookOfLevel(FName Race, FName Building, int32 Level)
{
	return LookOfUpgrade(Race, FName(FString::Printf(TEXT("%s-level-%d"), *Building.ToString(), Level)));
}

FString WarHud::Initials(const FString& Name)
{
	TArray<FString> Words;
	Name.Replace(TEXT(" (Dwarf)"), TEXT("")).ParseIntoArrayWS(Words);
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
		if (const FWarOffer* Offer = FWarBuildingPlan::Of(Each.Key).Research(What))
		{
			return Offer->Name;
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
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	const FString Type = Body.Sheet() ? Body.Sheet()->Name : Body.Type.ToString();
	return !Unit || Unit->OwnName.IsEmpty() || Unit->OwnName == Type ? Type : Unit->OwnName + TEXT(", ") + Type;
}

TArray<FWarRoute> WarHud::Routes(const UWarMatch& Match, TConstArrayView<UWarUnit*> Units)
{
	TArray<FWarRoute> Found;
	// Those of a group stand and go this far apart, and still have one way.
	const float Together = FMath::Max(RouteGap * FMath::Sqrt(float(Units.Num())), RouteGap);
	for (const UWarUnit* Unit : Units)
	{
		if (!Unit || !Unit->Now())
		{
			continue;
		}
		FWarRoute Made;
		Made.Unit = Unit;
		FVector From = Unit->Place();
		for (const FWarOrder& Order : Unit->Queue())
		{
			FWarStop& Stop = Made.Stops.AddDefaulted_GetRef();
			Stop.Kind = Order.Kind;
			Stop.Place = Stop.Stand = From;
			const UWarBody* Target = Order.Target;
			if (IsValid(Target))
			{
				Stop.Place = Target->Place();
				const FVector Edge = Target->EdgeFrom(From);
				const float Within = Order.Kind == EWarOrder::Convert ? Economy(Match).Reach(*Unit) : Unit->Radius();
				const float Way = Target->DistanceTo(From) - Within;
				Stop.Stand = Way > 0.f ? From + (Edge - From).GetSafeNormal2D() * Way : From;
			}
			else if (Order.Kind != EWarOrder::Hold && Order.Kind != EWarOrder::Cast && Order.Kind != EWarOrder::Convert)
			{
				Stop.Place = Stop.Stand = Order.Place;
			}
			From = Stop.Stand;
		}
		FWarRoute* Same = Found.FindByPredicate([&](const FWarRoute& Each)
		{
			if (Each.Stops.Num() != Made.Stops.Num() || FVector::Dist2D(Each.Unit->Place(), Unit->Place()) > Together)
			{
				return false;
			}
			for (int32 Index = 0; Index < Made.Stops.Num(); ++Index)
			{
				if (Each.Stops[Index].Kind != Made.Stops[Index].Kind || FVector::Dist2D(Each.Stops[Index].Place, Made.Stops[Index].Place) > Together)
				{
					return false;
				}
			}
			return true;
		});
		Same ? (void)++Same->Units : (void)Found.Add(MoveTemp(Made));
	}
	return Found;
}

TArray<UWarUnit*> WarHud::Crew(const UWarMatch& Match, const UWarBuilding& Building)
{
	TArray<UWarUnit*> Found(Building.Crew);
	for (const FWarWallPlace& Each : Match.GetWorld()->GetSubsystem<UWarWallShooters>()->Places(Building))
	{
		if (Each.Unit) { Found.Add(Each.Unit); }
	}
	return Found;
}

TArray<FVector2D> WarHud::Cells(FName Type, int32 Turns)
{
	TArray<FVector2D> Found = FWarBuildingPlan::Of(Type).Cells;
	for (FVector2D& At : Found)
	{
		At = War::Turned(At, Turns);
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
	return Building && Building->IsFinished() && (!Building->Plan().Trains.IsEmpty() || !Building->Plan().Researches.IsEmpty());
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

namespace
{
	const FKey LevelKeys[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine};
	const TCHAR* AttributeNames[War::Attributes] = {TEXT("Strength"), TEXT("Dexterity"), TEXT("Intelligence"), TEXT("Charisma")};
	const FKey GrowthKeys[WarHud::GrowthButtons] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven};
	const FKey SkillKeys[War::Skills] = {EKeys::Q, EKeys::W, EKeys::E, EKeys::R, EKeys::T, EKeys::Y, EKeys::U, EKeys::I, EKeys::O, EKeys::P};
	const FKey AbilityKeys[WarHud::AbilityButtons] = {EKeys::A, EKeys::S, EKeys::D, EKeys::F, EKeys::G, EKeys::H, EKeys::J};
	const TConstArrayView<FKey> LessonKeys = MakeArrayView(AbilityKeys, WarHud::SpellButtons);
	static_assert(War::Spheres <= War::Skills && WarHud::SpellButtons <= WarHud::AbilityButtons, "the page of magic has the keys of the other one");

	FString Capital(FName Id)
	{
		FString Text = Id.ToString();
		Text[0] = FChar::ToUpper(Text[0]);
		return Text;
	}

	/** What a choice changes, such as "+1 Strength". */
	FString Difference(const FWarUnitType& Was, const FWarUnitType& Is)
	{
		TArray<FString> Parts;
		for (int32 Index = 0; Index < War::Attributes; ++Index)
		{
			if (const int32 More = Is.Attributes[Index] - Was.Attributes[Index])
			{
				Parts.Add(FString::Printf(TEXT("%+d %s"), More, AttributeNames[Index]));
			}
		}
		if (FMemory::Memcmp(Was.Armor, Is.Armor, sizeof(Is.Armor)) != 0)
		{
			Parts.Add(TEXT("armor ") + FString::JoinBy(TConstArrayView<int32>(Is.Armor), TEXT("/"), [](int32 Each) { return FString::FromInt(Each); }));
		}
		return FString::Join(Parts, TEXT(", "));
	}
}

FWarHeroPanel WarHud::Hero(const UWarMatch& Match, const UWarUnit& Hero)
{
	const FWarHero& Learned = Hero.Learned();
	const FWarUnitType& Sheet = Hero.UnitType();
	FWarHeroPanel Made;
	Made.Name = NameOf(Hero);
	Made.Type = Hero.Type;
	Made.Level = Learned.Level;
	const FName Calling = !Learned.Class.IsNone() ? Learned.Class : Learned.Profession;
	Made.Title = Calling.IsNone() ? FString::Printf(TEXT("Level %d"), Learned.Level) : FString::Printf(TEXT("%s, level %d"), *Capital(Calling), Learned.Level);
	Made.Doing = NowText(Match, Hero);
	Made.Hits = Hero.Hits;
	Made.MaxHits = Hero.MaxHits;
	Made.MaxMana = Combat(Match).MostMana(Hero);
	Made.Mana = Made.MaxMana > 0.f ? Combat(Match).Mana(Hero) : 0.f;
	const int32 Next = Learned.Next();
	FWarHero Before;
	Before.Level = Learned.Level - 1;
	const int32 From = Before.Level > 0 ? Before.Next() : 0;
	Made.Part = Next > From ? FMath::Clamp(float(Learned.Experience - From) / (Next - From), 0.f, 1.f) : 1.f;
	Made.Experience = Next ? FString::Printf(TEXT("%d / %d experience"), Learned.Experience, Next) : FString::Printf(TEXT("%d experience, the last level"), Learned.Experience);
	Made.Points = Learned.Points;
	const FWarFighter Own = OwnValues(Hero), Now = Combat(Match).Fighter(Hero);
	Made.Lines = {
		{TEXT("Combat"), Beside(Own.Combat, Now.Combat)},
		{TEXT("Damage"), DamageText(Own, Now)},
		{TEXT("Speed"), Beside(FMath::RoundToInt32(Own.Speed), FMath::RoundToInt32(Now.Speed))},
		{TEXT("Command"), Beside(Sheet.Skill(EWarSkill::Command), Sheet.Skill(EWarSkill::Command) + Learned.Items.Bonus(EWarSkill::Command))},
	};
	for (int32 Index = 0; Index < War::Attributes; ++Index)
	{
		Made.Attributes.Add({AttributeNames[Index], FString::FromInt(Sheet.Attributes[Index])});
	}
	for (int32 Index = 0; Index < War::Skills; ++Index)
	{
		const int32 Skill = Sheet.Skills[Index];
		Made.Skills.Add({Capital(War::Name(EWarSkill(Index))), Beside(Skill, EWarSkill(Index) == EWarSkill::Morale ? Combat(Match).MoraleOf(Hero) : Skill + Learned.Items.Bonus(EWarSkill(Index)))});
	}
	for (const FName Each : Learned.Abilities)
	{
		const FWarAbility* Known = FWarAbility::Find(Each);
		Made.Abilities.Add(Known ? Known->Name : Each.ToString());
	}
	return Made;
}

TArray<FWarButton> WarHud::Levels()
{
	TArray<FWarButton> Made;
	const FWarTable* Prices = FWarCatalog::Get().Table(TEXT("merchant"), TEXT("cost"));
	const double Scale = FWarCatalog::Get().Number(TEXT("army-limit"), TEXT("scale"));
	for (const FWarComputerLevel& Each : FWarComputerLevel::All())
	{
		if (Made.Num() == UE_ARRAY_COUNT(LevelKeys))
		{
			break;
		}
		FWarButton& Button = Made.AddDefaulted_GetRef();
		Button.Key = LevelKeys[Made.Num() - 1];
		Button.Id = Each.Id;
		Button.Name = Each.Name();
		const int32 Hero = FMath::RoundToInt32(Each.Hero * 100.f);
		Button.Text = FString::Printf(TEXT("prices %d%%, army +%d, its hero at %s"), Prices ? int32(Prices->At(double(Each.Merchant))) : 100, int32(Each.Army * Scale),
			*(Hero < 100 ? FString::Printf(TEXT("%d%% of your level"), Hero) : FString(TEXT("your level"))));
	}
	return Made;
}

FString WarHud::Rival(const UWarMatch& Match, int32 Side)
{
	TArray<const AWarSide*> Others;
	for (const AWarSide* Each : Match.Sides())
	{
		if (Each->Number != Side)
		{
			Others.Add(Each);
		}
	}
	const FString Name = Others.Num() == 1 ? FWarComputerLevel::Of(Others[0]).Name() : FString();
	return Name.IsEmpty() ? FString(TEXT("The enemy")) : FString::Printf(TEXT("The computer (%s)"), *Name);
}

const FWarButton* WarHud::FGrowth::On(const FKey& Key) const
{
	for (const TArray<FWarButton>* Each : {&Buttons, &Skills, &Abilities, &Spells, &Pages, &Members, &Recruits})
	{
		if (const FWarButton* Found = Each->FindByPredicate([&](const FWarButton& One) { return One.Key == Key; }))
		{
			return Found;
		}
	}
	return nullptr;
}

WarHud::FGrowth WarHud::Growth(const UWarHeroes& Heroes, int32 MagicPage)
{
	FGrowth Made;
	const FWarReward* Reward = Heroes.Reward();
	const FWarHero* Hero = Heroes.Own();
	if (!Reward || !Hero)
	{
		return Made;
	}
	Made.Lines.Add(FString::Printf(TEXT("Your hero earned %d experience%s"), Reward->Experience, Reward->bFell ? TEXT(", less because he fell") : TEXT("")));
	const FString Calling = !Hero->Class.IsNone() ? Capital(Hero->Class) + TEXT(", ") : !Hero->Profession.IsNone() ? Capital(Hero->Profession) + TEXT(", ") : FString();
	Made.Lines.Add(Calling + (Calling.IsEmpty() ? TEXT("Level ") : TEXT("level ")) + FString::FromInt(Hero->Level)
		+ (Hero->Next() ? FString::Printf(TEXT(" (%d / %d)"), Hero->Experience, Hero->Next()) : FString())
		+ (Hero->Level > Reward->LevelBefore ? FString::Printf(TEXT(", up from %d"), Reward->LevelBefore) : FString()));

	const FWarUnitType Now = Hero->Grown(Heroes.Base());
	const TArray<FName> Choices = Hero->Choices(Heroes.Race());
	const auto Put = [](TArray<FWarButton>& Into, TConstArrayView<FKey> Keys, FName Id, const FString& Name, const FString& Text, const FString& Why)
	{
		if (Into.Num() < Keys.Num())
		{
			FWarButton& Button = Into.AddDefaulted_GetRef();
			Button.Key = Keys[Into.Num() - 1];
			Button.Id = Id;
			Button.Name = Name;
			Button.Text = Text;
			Button.Why = Why;
		}
	};
	const auto PutPriced = [&](TArray<FWarButton>& Into, TConstArrayView<FKey> Keys, FName Id, const FString& Name, int32 Price)
	{
		Put(Into, Keys, Id, Name, Price ? FString::Printf(TEXT("+1 for %d point%s"), Price, Price == 1 ? TEXT("") : TEXT("s")) : TEXT("at its most"),
			!Price ? TEXT("At its most") : Price > Hero->Points ? TEXT("Not enough ability points") : TEXT(""));
	};
	for (const FName Choice : Choices)
	{
		FWarHero After = *Hero;
		After.Choose(Heroes.Race(), Choice);
		Put(Made.Buttons, GrowthKeys, Choice, Capital(Choice), Difference(Now, After.Grown(Heroes.Base())), FString());
	}
	if (!Choices.IsEmpty())
	{
		Made.Lines.Add(Hero->Profession.IsNone() ? TEXT("Choose his profession") : TEXT("Choose his class"));
	}
	else if (Hero->Points > 0 && !Hero->Class.IsNone())
	{
		Made.Lines.Add(FString::Printf(TEXT("Ability points: %d"), Hero->Points));
		const TArray<FWarLesson> Lessons = WarMagic::Lessons(*Hero);
		if (MagicPage >= 0 && !Lessons.IsEmpty())
		{
			const auto SphereOf = [](FName Id) { int32 Found = 1; while (Found <= War::Spheres && WarMagic::SphereName(Found) != Id) { ++Found; } return Found; };
			TArray<const FWarLesson*> Spells;
			for (const FWarLesson& Each : Lessons)
			{
				const int32 Sphere = SphereOf(Each.Id);
				if (Sphere > War::Spheres) { Spells.Add(&Each); continue; }
				PutPriced(Made.Skills, SkillKeys, FName(LessonId + Each.Id.ToString()), FString::Printf(TEXT("%s %d"), *Capital(Each.Id), WarMagic::Skill(*Hero, Sphere)), Each.Price);
			}
			const int32 Pages = FMath::Max(FMath::DivideAndRoundUp(Spells.Num(), SpellButtons), 1), Page = MagicPage % Pages;
			Put(Made.Buttons, GrowthKeys, MagicId, TEXT("Attributes"), TEXT("skills and abilities"), FString());
			if (Pages > 1)
			{
				Put(Made.Buttons, GrowthKeys, MoreMagicId, TEXT("More spells"), FString::Printf(TEXT("page %d of %d"), Page + 1, Pages), FString());
			}
			for (int32 Index = Page * SpellButtons; Index < FMath::Min((Page + 1) * SpellButtons, Spells.Num()); ++Index)
			{
				const FWarSpell& Spell = *WarMagic::Find(Spells[Index]->Id);
				const int32 Price = Spells[Index]->Price, Degree = WarMagic::Degree(*Hero, Spell.Sphere);
				Put(Made.Spells, LessonKeys, FName(LessonId + Spell.Id.ToString()), Spell.Name, FString::Printf(TEXT("%s, %d mana, for %d point%s\n%s"), *Capital(WarMagic::SphereName(Spell.Sphere)), Spell.Mana, Price, Price == 1 ? TEXT("") : TEXT("s"),
					*SpellText(*Hero, Spell, Degree, UWarCombat::SpellReach(Now.Skill(EWarSkill::Command), Spell, Degree))), Spells[Index]->Why);
			}
			return Made;
		}
		for (int32 Index = 0; Index < War::Attributes; ++Index)
		{
			PutPriced(Made.Buttons, GrowthKeys, War::Name(EWarAttribute(Index)), FString::Printf(TEXT("%s %d"), AttributeNames[Index], Now.Attributes[Index]), Hero->Price(Heroes.Base(), EWarAttribute(Index)));
		}
		if (!Lessons.IsEmpty())
		{
			Put(Made.Buttons, GrowthKeys, MagicId, TEXT("Magic"), TEXT("spells and spheres"), FString());
		}
		for (int32 Index = 0; Index < War::Skills; ++Index)
		{
			const FString Name = War::Name(EWarSkill(Index));
			PutPriced(Made.Skills, SkillKeys, FName(SkillId + Name), FString::Printf(TEXT("%s %d"), *Capital(FName(*Name)), Now.Skills[Index]), Hero->Price(Heroes.Base(), EWarSkill(Index)));
			if (const FString Waits = FWarHero::Waits(EWarSkill(Index)); !Waits.IsEmpty())
			{
				Made.Skills.Last().Why = TEXT("Waits for ") + Waits;
			}
		}
		for (const FWarAbility* Each : Hero->Offered(Heroes.Race()))
		{
			Put(Made.Abilities, AbilityKeys, FName(AbilityId + Each->Id.ToString()), Each->Name, FString::Printf(TEXT("%d points: %s"), Each->Price, *Each->Text), Hero->WhyNot(Heroes.Race(), Each->Id));
			Made.Abilities.Last().bOn = Hero->Abilities.Contains(Each->Id);
		}
	}
	return Made;
}

FVector2D FWarMapView::ToMap(const FVector& World) const
{
	return FVector2D(Half - World.Y, World.X + Half) / (2.0 * Half);
}

FVector FWarMapView::ToWorld(const FVector2D& Map) const
{
	return FVector(Map.Y * 2.0 * Half - Half, Half - Map.X * 2.0 * Half, 0.0);
}

TArray<FWarMapDot> WarHud::MapDots(const UWarMatch& Match, const UWarSight& Sight, int32 Side, const FWarMapView& View)
{
	TArray<FWarMapDot> Buildings, Units;
	const auto Dot = [&](const FVector& Place, int32 Of, float Wide, bool bUnit)
	{
		const AWarSide* Owner = Match.Side(Of);
		(bUnit ? Units : Buildings).Add({View.ToMap(Place), Wide, Owner ? Owner->Colour * 1.6f : FLinearColor(0.9f, 0.75f, 0.35f), bUnit});
	};
	for (const UWarBody* Body : Match.Bodies())
	{
		if (!IsValid(Body) || !Body->IsAlive() || !Body->IsOnMap() || !Sight.Sees(Side, *Body))
		{
			continue;
		}
		const bool bUnit = Body->IsA<UWarUnit>();
		Dot(Body->Place(), Body->GetSide(), bUnit ? (IsHero(*Body) ? 6.f : 4.f) : Body->IsA<UWarMine>() ? 7.f : 9.f, bUnit);
	}
	for (const FWarMemory* Each : Sight.Memories(Side))
	{
		if (!Each->bNow && Each->Hits > 0.f)
		{
			Dot(Each->Place, Each->Side, Each->bMine ? 7.f : 9.f, false); // as he last saw it
		}
	}
	Buildings.Append(Units);
	return Buildings;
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

FWarGroupTile FWarGroups::Tile(int32 Slot, WarHud::FBodies Selection) const
{
	FWarGroupTile Made;
	const TArray<UWarBody*> Bodies = Living(Slot);
	TMap<FName, int32> Kinds;
	float Hits = 0.f, MaxHits = 0.f;
	Made.Count = Bodies.Num();
	Made.bChosen = !Bodies.IsEmpty() && Bodies.Num() == Selection.Num();
	for (UWarBody* Body : Bodies)
	{
		int32& Kind = Kinds.FindOrAdd(Body->Type);
		++Kind;
		Made.Type = Made.Type.IsNone() || Kind > Kinds.FindRef(Made.Type) ? Body->Type : Made.Type;
		Hits += Body->Hits;
		MaxHits += Body->MaxHits;
		Made.bChosen = Made.bChosen && Selection.Contains(Body);
	}
	Made.Part = MaxHits > 0.f ? Hits / MaxHits : 0.f;
	return Made;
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
			// A site nobody works in wears away by itself.
			const bool bEmpty = Building && !Now.bFinished && !Building->Builder;
			const double Wear = bEmpty ? FWarCatalog::Get().Number(TEXT("construction"), TEXT("empty-loss")) * (Match.Seconds() - LookedAt) + 0.5 : 0.0;
			if (Was->Hits - Now.Hits > Wear && (Match.Seconds() - AlarmAt >= AlarmAgain || FVector::Dist2D(AlarmPlace, Now.Place) > AlarmNear))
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
	LookedAt = Match.Seconds();
	bLooked = true;
	return News;
}
