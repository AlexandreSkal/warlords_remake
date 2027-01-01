#include "Game/WarTypes.h"

#include "Game/WarCatalog.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"

DEFINE_LOG_CATEGORY(LogWar);

namespace
{
	/** Of the file, in cm. */
	float WholeCell()
	{
		static const float Side = FMath::Max(float(FWarCatalog::Get().Number(TEXT("building-scale"), TEXT("cell-cm"))), 10.f);
		return Side;
	}

	/** What the player chose last (AWarScreen keeps it, in cm, so that it stays when the file changes); checks and tests always begin at 100. */
	int32& Percent()
	{
		static int32 Now = []
		{
			int32 Kept = 0;
			if (FApp::IsUnattended() || !GConfig->GetInt(TEXT("Warlords"), TEXT("BuildCell"), Kept, GGameUserSettingsIni))
			{
				return 100;
			}
			return FMath::Clamp(FMath::RoundToInt32(Kept * 100.f / WholeCell()), War::LeastBuildPercent, War::MostBuildPercent);
		}();
		return Now;
	}
}

float War::ShotCell()
{
	static const float Side = FMath::Max(float(FWarCatalog::Get().Number(TEXT("missile-flight"), TEXT("range-cell-cm"))), 10.f);
	return Side;
}

int32 War::BuildPercent()
{
	return Percent();
}

void War::SetBuildPercent(int32 Wanted)
{
	Percent() = FMath::Clamp(Wanted, LeastBuildPercent, MostBuildPercent);
}

float War::BuildCell()
{
	return WholeCell() * Percent() / 100.f;
}

float War::ModelScale()
{
	return BuildCell() / Cell;
}

const TCHAR* War::Name(EWarResource Kind)
{
	static const TCHAR* Names[] = {TEXT("gold"), TEXT("metal"), TEXT("crystal"), TEXT("stone")};
	return Names[int32(Kind)];
}

const TCHAR* War::Name(EWarDamage Kind)
{
	static const TCHAR* Names[] = {TEXT("piercing"), TEXT("crushing"), TEXT("slashing"), TEXT("fire"), TEXT("magic")};
	return Names[int32(Kind)];
}

const TCHAR* War::Name(EWarAttribute Kind)
{
	static const TCHAR* Names[] = {TEXT("str"), TEXT("dex"), TEXT("int"), TEXT("cha")};
	return Names[int32(Kind)];
}

const TCHAR* War::Name(EWarSkill Kind)
{
	static const TCHAR* Names[] = {TEXT("combat"), TEXT("health"), TEXT("speed"), TEXT("resistance"), TEXT("magery"),
		TEXT("command"), TEXT("morale"), TEXT("conversion"), TEXT("training"), TEXT("merchant")};
	return Names[int32(Kind)];
}

int32& FWarCost::operator[](EWarResource Kind)
{
	switch (Kind)
	{
	case EWarResource::Gold: return Gold;
	case EWarResource::Metal: return Metal;
	case EWarResource::Crystal: return Crystal;
	default: return Stone;
	}
}
