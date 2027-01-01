#include "Game/Combat/WarRules.h"

#include "Dom/JsonObject.h"
#include "Game/WarCatalog.h"

namespace
{
	/** The tables of content/mechanics, read once into plain arrays. */
	struct FTables
	{
		int32 Melee[41][4] = {}; // by Combat difference -20 to 20: death, critical, good, marginal
		int32 Shot[26] = {}, BuildingShot[26] = {};
		int32 Armor[10] = {};
		float Seconds[31] = {}, BuildingSeconds[17] = {};
		TArray<FWarMissileKind> Kinds;
		float Above, Below, RangeCells, Level;
		float Resist, BuildingShare;
		float MeleeReach, Contact;

		static const FTables& Get()
		{
			static const FTables Tables;
			return Tables;
		}

		const FWarMissileKind* Kind(FName Id) const
		{
			return Kinds.FindByPredicate([&](const FWarMissileKind& Each) { return Each.Id == Id; });
		}

		FTables()
		{
			const FWarCatalog& Values = FWarCatalog::Get();
			for (int32 Row = 0; Row <= 40; ++Row)
			{
				for (int32 Column = 0; Column < 4; ++Column)
				{
					Melee[Row][Column] = Read(TEXT("melee-hit-table"), TEXT("hit-chance"), Row - 20, Column + 1);
				}
			}
			for (int32 Row = 0; Row <= 25; ++Row) 
			{
				Shot[Row] = Read(TEXT("missile-hit-table"), TEXT("hit-chance"), Row);
				BuildingShot[Row] = Read(TEXT("missile-hit-table"), TEXT("building-hit-chance"), Row);
			}
			for (int32 Row = 0; Row <= 9; ++Row) { Armor[Row] = Read(TEXT("armor"), TEXT("damage-taken"), Row); }
			for (int32 Row = 0; Row <= 30; ++Row) { Seconds[Row] = Read(TEXT("attack-rate"), TEXT("blow-seconds"), Row); }
			for (int32 Row = 0; Row <= 16; ++Row) { BuildingSeconds[Row] = Read(TEXT("attack-rate"), TEXT("building-seconds"), Row); }
			if (const FWarTable* Table = Values.Table(TEXT("missile-flight"), TEXT("kinds")))
			{
				for (const TArray<FString>& Row : Table->Rows)
				{
					const auto Cell = [&](int32 Column) { return FCString::Atof(*Row[Column]); };
					Kinds.Add({FName(*Row[0]), Cell(1) * War::Cell, Cell(2), Cell(3) > 0.f, Cell(4) > 0.f, Cell(5) > 0.f, Cell(6) > 0.f, Cell(7) > 0.f, int32(Cell(8))});
				}
			}
			Above = Values.Number(TEXT("high-ground"), TEXT("multiplier"));
			Below = Values.Number(TEXT("high-ground"), TEXT("multiplier-below"));
			RangeCells = Values.Number(TEXT("high-ground"), TEXT("range-cells"));
			Level = Values.Number(TEXT("high-ground"), TEXT("level-cm"));
			Resist = Values.Number(TEXT("missile-resistance"), TEXT("share"));
			BuildingShare = Values.Number(TEXT("missile-flight"), TEXT("building-share"));
			MeleeReach = Values.Number(TEXT("attack-rate"), TEXT("melee-reach"));
			Contact = Values.Number(TEXT("attack-rate"), TEXT("contact"));
		}

		static double Read(const TCHAR* Mechanic, const TCHAR* Table, double Key, int32 Column = 1)
		{
			const FWarTable* Found = FWarCatalog::Get().Table(Mechanic, Table);
			if (!Found)
			{
				UE_LOG(LogWar, Error, TEXT("content/mechanics/%s.json has no table %s"), Mechanic, Table);
			}
			return Found ? Found->At(Key, Column) : 0.0;
		}
	};

	/** The word beside Key; empty when it is not there. */
	FString Word(const TCHAR* Mechanic, const TCHAR* Table, const FString& Key)
	{
		if (const FWarTable* Found = FWarCatalog::Get().Table(Mechanic, Table))
		{
			for (const TArray<FString>& Row : Found->Rows)
			{
				if (Row[0] == Key) { return Row[1]; }
			}
		}
		return FString();
	}

	/** Null when no missile is named for it: its clip would not burst. */
	TSharedPtr<const FWarDeathBurst> DeathBurst(const FString& Unit)
	{
		const FWarCatalog& Values = FWarCatalog::Get();
		const FName Mechanic(TEXT("death-explosion"));
		const FWarTable* Bursts = Values.Table(Mechanic, TEXT("bursts"));
		const FWarTable* Places = Values.Table(Mechanic, TEXT("places"));
		const FWarMissileKind* Kind = FTables::Get().Kind(FName(*Word(TEXT("death-explosion"), TEXT("bursts"), Unit)));
		if (!Bursts || !Places || !Kind)
		{
			return nullptr;
		}
		const TSharedRef<FWarDeathBurst> Made = MakeShared<FWarDeathBurst>();
		Made->Missile = Kind;
		Made->Seconds = Bursts->At(Unit, 2);
		Made->Damage = FMath::RoundToInt32(Values.Number(Mechanic, TEXT("damage")));
		Made->Radius = Values.Number(Mechanic, TEXT("radius")) * War::Cell;
		for (const TArray<FString>& Row : Places->Rows)
		{
			Made->Places.Emplace(FCString::Atof(*Row[0]) * War::Cell, FCString::Atof(*Row[1]) * War::Cell);
		}
		return Made;
	}

	FWarArms Read(const FWarSheet& Sheet)
	{
		const FTables& Tables = FTables::Get();
		const FString Id = Sheet.Id.ToString();
		const FWarUnitType* Unit = FWarCatalog::Get().Unit(Sheet.Id);
		FWarArms Arms;
		Arms.Contact = Tables.Contact;
		Arms.bFlies = Unit && Unit->Tags.Contains(TEXT("flier"));
		Arms.bDwarfOnFoot = Unit && Unit->Race == TEXT("dwarves") && !Arms.bFlies && !Unit->Tags.Contains(TEXT("siege"));
		if (Sheet.Range > 0)
		{
			const FString Named = Word(TEXT("missile-flight"), TEXT("shooters"), Id);
			const TCHAR* Usual = Sheet.DamageType == EWarDamage::Fire ? TEXT("fire") : Sheet.DamageType == EWarDamage::Magic ? TEXT("magic") : TEXT("arrow");
			Arms.Missile = Tables.Kind(Named.IsEmpty() ? FName(Usual) : FName(*Named));
			Arms.bLeastRange = !Word(TEXT("missile-flight"), TEXT("least-range-units"), Id).IsEmpty();
			if (const FWarTable* Leaves = FWarCatalog::Get().Table(TEXT("missile-flight"), TEXT("leaves")))
			{
				Arms.Leaves = FVector2f(Leaves->At(Id, 1), Leaves->At(Id, 2)) * 100.f;
				Arms.LeavesAside = Leaves->At(Id, 3) * 100.f;
			}
		}
		static const FName Titan(TEXT("titan"));
		Arms.bShoots = Unit && ((Sheet.Range > 0 && !Unit->Tags.Contains(Titan)) || !Word(TEXT("research"), TEXT("also-missile-units"), Id).IsEmpty());
		Arms.bAir = Arms.bFlies || (Arms.Missile && !Arms.Missile->bBursts);
		Arms.Delay = FCString::Atof(*Word(TEXT("attack-rate"), TEXT("reload-delay"), Id));
		if (const FWarTable* Contact = FWarCatalog::Get().Table(TEXT("attack-rate"), TEXT("contact")))
		{
			if (const double Frames = Contact->At(Id, 2); Frames > 1.0)
			{
				Arms.Contact = (Contact->At(Id, 1) - 1.0) / (Frames - 1.0);
			}
		}
		const TArray<TSharedPtr<FJsonValue>>* Rules = nullptr;
		if (!Sheet.Raw || !Sheet.Raw->TryGetArrayField(TEXT("rules"), Rules))
		{
			return Arms;
		}
		for (const TSharedPtr<FJsonValue>& Value : *Rules)
		{
			const TSharedPtr<FJsonObject> Rule = Value->AsObject();
			const FString Mechanic = Rule->GetStringField(TEXT("mechanic"));
			const TSharedPtr<FJsonObject>* Given = nullptr;
			const TSharedPtr<FJsonObject> Params = Rule->TryGetObjectField(TEXT("params"), Given) ? *Given : MakeShared<FJsonObject>();
			/** The parameter as the sheet has it, or else as the mechanic has it. */
			const auto Param = [&](const TCHAR* Name)
			{
				double Found = 0.0;
				return Params->TryGetNumberField(Name, Found) ? Found : FWarCatalog::Get().Number(FName(*Mechanic), Name);
			};
			if (Mechanic == TEXT("damage-multiplier"))
			{
				FString Against;
				double Times = FWarCatalog::Get().Number(TEXT("damage-multiplier"), TEXT("multiplier"));
				Params->TryGetNumberField(TEXT("multiplier"), Times);
				if (Params->TryGetStringField(TEXT("vs-tag"), Against) || Params->TryGetStringField(TEXT("vs-race"), Against))
				{
					Arms.Bonuses.Emplace(FName(*Against), float(Times));
				}
			}
			else if (Mechanic == TEXT("allowed-targets"))
			{
				Params->TryGetBoolField(TEXT("ground"), Arms.bGround);
				Params->TryGetBoolField(TEXT("air"), Arms.bAir);
				Params->TryGetBoolField(TEXT("buildings"), Arms.bBuildings);
			}
			else if (Mechanic == TEXT("fear-effect"))
			{
				FString Effect = TEXT("terror");
				Params->TryGetStringField(TEXT("effect"), Effect);
				Arms.Dread = FName(*Effect);
				Arms.DreadPower = Param(TEXT("power"));
				Arms.DreadRadius = Param(TEXT("radius")) * War::Cell;
			}
			else if (Mechanic == TEXT("mana-on-kill"))
			{
				double Mana = FWarCatalog::Get().Number(TEXT("mana-on-kill"), TEXT("mana"));
				Params->TryGetNumberField(TEXT("mana"), Mana);
				Arms.KillMana = Mana;
			}
			else if (Mechanic == TEXT("poison")) { Arms.Poison = Param(TEXT("power")); }
			else if (Mechanic == TEXT("disease")) { Arms.Disease = Param(TEXT("power")); }
			else if (Mechanic == TEXT("petrify")) { Arms.Stone = Param(TEXT("stone")); }
			else if (Mechanic == TEXT("morale-aura"))
			{
				FString Target, Stat;
				const bool bHero = Params->TryGetStringField(TEXT("target"), Target) && Target == TEXT("hero") && Params->TryGetStringField(TEXT("stat"), Stat) && Stat == TEXT("morale");
				Arms.HeroMorale = bHero ? Param(TEXT("bonus")) : 0.0;
			}
			else if (Mechanic == TEXT("regeneration")) { Arms.RestTimes = Param(TEXT("times")); }
			else if (Mechanic == TEXT("missile-survivor"))
			{
				FString Lives = TEXT("goblin");
				Params->TryGetStringField(TEXT("unit"), Lives);
				Arms.Rider = FName(*Lives);
				Arms.RiderOneIn = Param(TEXT("one-in"));
			}
			else if (Mechanic == TEXT("death-explosion"))
			{
				Arms.Death = DeathBurst(Id);
			}
			Arms.bIgnoresArmor |= Mechanic == TEXT("ignore-armor");
			Arms.bResistsMissiles |= Mechanic == TEXT("missile-resistance");
			Arms.bSplashes |= Mechanic == TEXT("splash-damage");
		}
		return Arms;
	}

	/** The damage before the armor: the type's bonus against this target, and fear. */
	int32 Raised(const FWarFighter& By, const FWarFighter& Against)
	{
		float Times = By.DamageShare;
		const FWarUnitType* Unit = Against.Sheet && !Against.bBuilding ? static_cast<const FWarUnitType*>(Against.Sheet) : nullptr;
		for (const TPair<FName, float>& Bonus : By.Arms->Bonuses)
		{
			if (Unit ? Unit->Tags.Contains(Bonus.Key) || Unit->Race == Bonus.Key : Bonus.Key == TEXT("building"))
			{
				Times *= Bonus.Value;
				break;
			}
		}
		Times *= Unit && Against.Arms && Against.Arms->bShoots ? 1.f + By.MoreAgainstShooters : 1.f;
		Times *= Unit && By.Range <= 0 ? 1.f + By.MoreAgainstUnits + (By.MoreAgainstUndead > 0.f && WarRules::RaceOf(*Unit) == TEXT("undead") ? By.MoreAgainstUndead : 0.f) : 1.f;
		return FMath::FloorToInt32(By.Damage * Times + UE_KINDA_SMALL_NUMBER);
	}

}

FName WarRules::RaceOf(const FWarUnitType& Type)
{
	static const TMap<FName, FName> Others = []
	{
		TMap<FName, FName> Made;
		if (const FWarTable* Table = FWarCatalog::Get().Table(TEXT("fear-effect"), TEXT("unit-race")))
		{
			for (const TArray<FString>& Row : Table->Rows) { Made.Add(FName(*Row[0]), Row[1] == TEXT("none") ? FName() : FName(*Row[1])); }
		}
		return Made;
	}();
	const FName* Other = Others.Find(Type.Id);
	return Other ? *Other : Type.Race;
}

const FWarArms& FWarArms::Of(const FWarSheet& Sheet)
{
	if (Sheet.Arms && Sheet.ArmsOf == Sheet.Id)
	{
		return *Sheet.Arms;
	}
	static TMap<FName, TUniquePtr<FWarArms>> Known;
	TUniquePtr<FWarArms>& Arms = Known.FindOrAdd(Sheet.Id);
	if (!Arms)
	{
		Arms = MakeUnique<FWarArms>(Read(Sheet));
	}
	Sheet.Arms = Arms.Get();
	Sheet.ArmsOf = Sheet.Id;
	return *Arms;
}

FWarFighter WarRules::OnPaper(const FWarSheet& Sheet, bool bBuilding)
{
	FWarFighter Made;
	Made.Arms = &FWarArms::Of(Sheet);
	Made.Sheet = &Sheet;
	Made.Combat = Sheet.Combat;
	Made.Damage = Sheet.Damage;
	Made.Range = Sheet.Range;
	Made.DamageType = Sheet.DamageType;
	Made.Missile = Made.Arms->Missile;
	Made.Disease = Made.Arms->Disease;
	Made.bResistsMissiles = Made.Arms->bResistsMissiles;
	Made.bBuilding = bBuilding;
	FMemory::Memcpy(Made.Armor, Sheet.Armor);
	const TSharedPtr<FJsonObject>* Stats = nullptr;
	if (!bBuilding)
	{
		Made.Speed = static_cast<const FWarUnitType&>(Sheet).Speed;
	}
	else if (Sheet.Raw && Sheet.Raw->TryGetObjectField(TEXT("stats"), Stats))
	{
		(*Stats)->TryGetNumberField(TEXT("speed"), Made.Speed);
	}
	return Made;
}

const FWarMissileKind* WarRules::Missile(FName Kind)
{
	return FTables::Get().Kind(Kind);
}

int32 WarRules::Through(int32 Damage, int32 Armor)
{
	const int32 Percent = FTables::Get().Armor[FMath::Clamp(Armor, 0, 9)];
	return Percent > 0 ? FMath::Max(Damage * Percent / 100, 1) : 0;
}

int32 WarRules::MeleeCombat(int32 Combat, bool bShooter)
{
	Combat = bShooter ? Combat / 4 : Combat;
	return Combat > 40 ? 35 + (Combat - 40) / 4 : Combat > 30 ? 30 + (Combat - 30) / 2 : Combat;
}

EWarBlow WarRules::Blow(const FWarFighter& By, const FWarFighter& Against, int32 Roll)
{
	if (By.Arms->bIgnoresArmor)
	{
		return EWarBlow::Good;
	}
	const int32 Better = MeleeCombat(By.Combat, By.Range > 0) - MeleeCombat(Against.Combat, Against.Range > 0 && !Against.bBuilding);
	const int32* Odds = FTables::Get().Melee[FMath::Clamp(Better, -20, 20) + 20];
	return Roll <= Odds[0] ? EWarBlow::Death : Roll <= Odds[1] ? EWarBlow::Critical : Roll <= Odds[2] ? EWarBlow::Good : Roll <= Odds[3] ? EWarBlow::Marginal : EWarBlow::Miss;
}

int32 WarRules::BlowDamage(const FWarFighter& By, const FWarFighter& Against, EWarBlow How)
{
	const int32 Damage = How == EWarBlow::Miss ? 1 : Raised(By, Against) * int32(How) / 2;
	return By.Arms->bIgnoresArmor ? Damage : Through(Damage, Against.Armor[int32(By.DamageType)]);
}

int32 WarRules::ShotChance(const FWarFighter& By, const FWarFighter& Against, bool bNextTo)
{
	const int32 Combat = Against.bBuilding ? By.Combat : (bNextTo ? By.Combat / 2 : By.Combat) - FMath::FloorToInt32(Against.Speed) / 6;
	const FTables& Tables = FTables::Get();
	return FMath::Clamp((By.bBuilding ? Tables.BuildingShot : Tables.Shot)[FMath::Clamp(Combat, 0, 25)] - FMath::RoundToInt32(By.HitLoss), 1, 99);
}

int32 WarRules::ShotDamage(const FWarFighter& By, const FWarFighter& Against)
{
	const FTables& Tables = FTables::Get();
	const FWarMissileKind& Kind = *By.Missile;
	int32 Damage = Raised(By, Against);
	if (Kind.bHeightDamage)
	{
		const int32 High = Above(By, Against);
		Damage = FMath::FloorToInt32(Damage * (High > 0 ? Tables.Above : High < 0 ? Tables.Below : 1.f) + UE_KINDA_SMALL_NUMBER);
	}
	if (By.Arms->bIgnoresArmor)
	{
		return Damage;
	}
	if (By.bFlaming)
	{
		const int32 Piercing = FMath::Clamp(Against.Armor[int32(EWarDamage::Piercing)], 0, 9), Fire = Against.Armor[int32(EWarDamage::Fire)];
		static const int32 More = FWarCatalog::Get().Number(TEXT("flaming-arrows"), TEXT("damage"));
		Damage = Piercing >= 9 && Fire >= 9 ? 0 : FMath::Max(Damage * Tables.Armor[Piercing] / 100 - (Fire + 1) / 2 + More, 1);
	}
	else
	{
		Damage = Through(Damage, Against.Armor[int32(By.DamageType)]);
	}
	const bool bWeapon = !By.bFlaming && By.DamageType != EWarDamage::Fire && By.DamageType != EWarDamage::Magic;
	const float Share = Against.bBuilding ? (Kind.bWeakOnBuildings ? Tables.BuildingShare : 1.f) : (bWeapon && Against.bResistsMissiles ? Tables.Resist : 1.f);
	return Damage > 0 ? FMath::Max(FMath::FloorToInt32(Damage * Share), 1) : 0;
}

int32 WarRules::Above(const FWarFighter& By, const FWarFighter& Against)
{
	// Buildings that shoot and fliers do so from one level higher.
	const int32 Levels = FMath::TruncToInt32((By.Height - Against.Height) / FTables::Get().Level) + (By.bBuilding || (By.Arms && By.Arms->bFlies));
	return FMath::Sign(Levels);
}

float WarRules::Reach(const FWarFighter& By, const FWarFighter& Against)
{
	if (By.Range <= 0)
	{
		return FTables::Get().MeleeReach;
	}
	// The higher place of a tower is in its range already.
	const int32 High = By.Missile->bHeightRange && !By.bBuilding && !By.Arms->bFlies ? Above(By, Against) : 0;
	// A building looks from its middle and not from its edge, so it has not the cell more of a unit (0x5226c0 in WBC2).
	return FMath::Max(By.Range + !By.bBuilding + High * FTables::Get().RangeCells, 1.f) * War::ShotCell();
}

float WarRules::LeastReach(const FWarFighter& By)
{
	const FWarTable* Table = By.Arms->bLeastRange && !By.bStrikesAir ? FWarCatalog::Get().Table(TEXT("missile-flight"), TEXT("least-range")) : nullptr;
	return Table ? Table->At(By.Range) * War::ShotCell() : 0.f;
}

bool WarRules::CanStrike(const FWarFighter& By, const FWarFighter& Against)
{
	if (By.Damage <= 0 || !By.Arms || By.bCannotShoot || (By.bBuilding && By.Range <= 0))
	{
		return false;
	}
	if (Against.bUp && By.Range <= 0 && !By.Arms->bFlies)
	{
		return false;
	}
	return Against.bBuilding ? By.Arms->bBuildings : Against.Arms && Against.Arms->bFlies ? By.Arms->bAir || By.bStrikesAir : By.Arms->bGround;
}

float WarRules::ClipSeconds(float Speed, bool bBuilding)
{
	const int32 Points = FMath::FloorToInt32(Speed + 0.01f);
	return bBuilding ? FTables::Get().BuildingSeconds[FMath::Clamp(Points, 0, 16)] : FTables::Get().Seconds[FMath::Clamp(Points, 0, 30)];
}

float WarRules::BlowSeconds(const FWarFighter& By)
{
	return ClipSeconds(By.Speed, By.bBuilding) + (By.Arms ? By.Arms->Delay : 0.f);
}

float WarRules::DamagePerSecond(const FWarFighter& By, const FWarFighter& Against)
{
	if (!CanStrike(By, Against))
	{
		return 0.f;
	}
	float Each = 0.f;
	if (By.Range > 0)
	{
		Each = ShotChance(By, Against, false) * 0.01f * ShotDamage(By, Against);
	}
	else
	{
		for (int32 Roll = 1; Roll <= 100; ++Roll)
		{
			Each += BlowDamage(By, Against, Blow(By, Against, Roll)) * 0.01f;
		}
	}
	return Each / BlowSeconds(By);
}
