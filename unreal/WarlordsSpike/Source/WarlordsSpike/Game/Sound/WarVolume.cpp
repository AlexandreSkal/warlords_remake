#include "Game/Sound/WarVolume.h"

#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"

namespace
{
	struct FKind
	{
		const TCHAR* Setting; // in the settings of the player: never rename it
		const TCHAR* Name;
		int32 Usual;
	};
	// The usual place leaves as much room above as the recordings bear: music, attacks and rain twice, thunder 1.4 times; voices none.
	constexpr FKind Kinds[] = {
		{TEXT("VolumeAll"), TEXT("Everything"), 100},
		{TEXT("VolumeMusic"), TEXT("Music"), 50},
		{TEXT("VolumeVoices"), TEXT("Voices of the units"), 100},
		{TEXT("VolumeAttacks"), TEXT("Attacks"), 50},
		{TEXT("VolumeRain"), TEXT("Rain"), 50},
		{TEXT("VolumeThunder"), TEXT("Thunder"), 70},
	};
	static_assert(UE_ARRAY_COUNT(Kinds) == int32(EWarVolume::Count));

	int32& Percent(EWarVolume Kind)
	{
		static TArray<int32> Now = []
		{
			TArray<int32> Made;
			for (const FKind& Each : Kinds)
			{
				int32 Kept = Each.Usual;
				if (!FApp::IsUnattended())
				{
					GConfig->GetInt(TEXT("Warlords"), Each.Setting, Kept, GGameUserSettingsIni);
				}
				Made.Add(FMath::Clamp(Kept, 0, 100));
			}
			return Made;
		}();
		return Now[int32(Kind)];
	}
}

const TCHAR* War::Name(EWarVolume Kind)
{
	return Kinds[int32(Kind)].Name;
}

int32 War::Volume(EWarVolume Kind)
{
	return Percent(Kind);
}

int32 War::UsualVolume(EWarVolume Kind)
{
	return Kinds[int32(Kind)].Usual;
}

void War::SetVolume(EWarVolume Kind, int32 Wanted)
{
	Wanted = FMath::Clamp(Wanted, 0, 100);
	if (Wanted == Percent(Kind))
	{
		return; // a slider that is held says the same in every frame
	}
	Percent(Kind) = Wanted;
	if (!FApp::IsUnattended())
	{
		GConfig->SetInt(TEXT("Warlords"), Kinds[int32(Kind)].Setting, Wanted, GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}
}

void War::ResetVolumes()
{
	for (int32 Index = 0; Index < int32(EWarVolume::Count); ++Index)
	{
		SetVolume(EWarVolume(Index), Kinds[Index].Usual);
	}
}

float War::Loudness(EWarVolume Kind)
{
	const auto Share = [](EWarVolume Each) { return float(Percent(Each)) / Kinds[int32(Each)].Usual; };
	return Kind == EWarVolume::All ? Share(Kind) : Share(Kind) * Share(EWarVolume::All);
}
