#include "Game/WarTypes.h"

#include "Game/WarCatalog.h"

DEFINE_LOG_CATEGORY(LogWar);

float War::BuildCell()
{
	static const float Side = FMath::Max(float(FWarCatalog::Get().Number(TEXT("building-scale"), TEXT("cell-cm"))), 10.f);
	return Side;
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
