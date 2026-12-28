#pragma once

#include "CoreMinimal.h"

/**
 * The kinds of sound the player sets apart (T584). A new kind of sound needs a
 * line here and one in the table of WarVolume.cpp: the panel and what is kept
 * follow. Who plays it multiplies its own loudness by War::Loudness.
 */
enum class EWarVolume : uint8 { All, Music, Voices, Attacks, Rain, Thunder, Count };

namespace War
{
	WARLORDSSPIKE_API const TCHAR* Name(EWarVolume Kind);

	/** Where its slider stands, 0 to 100; 100 is as loud as it can be without distortion. */
	WARLORDSSPIKE_API int32 Volume(EWarVolume Kind);
	/** Where it stands before the player touches it: there the game sounds as its files say. */
	WARLORDSSPIKE_API int32 UsualVolume(EWarVolume Kind);
	/** Kept for the next match; a check leaves alone what the player chose. */
	WARLORDSSPIKE_API void SetVolume(EWarVolume Kind, int32 Percent);
	WARLORDSSPIKE_API void ResetVolumes();

	/** What the sounds of a kind are multiplied by: its slider and the one for all; 1 as the game comes. */
	WARLORDSSPIKE_API float Loudness(EWarVolume Kind);
}
