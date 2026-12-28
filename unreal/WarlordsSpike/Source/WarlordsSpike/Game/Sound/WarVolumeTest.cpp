#include "Game/Sound/WarVolume.h"

#include "Game/Hud/WarHudTest.h"
#include "Game/Music/WarMusic.h"
#include "Game/Voice/WarVoices.h"
#include "Game/WarPlayerController.h"
#include "Game/Weather/WarWeather.h"
#include "Misc/ScopeExit.h"

#if WITH_DEV_AUTOMATION_TESTS

WAR_TEST(FWarVolumeTest, "Sound.Volume")
bool FWarVolumeTest::RunTest(const FString&)
{
	ON_SCOPE_EXIT { War::ResetVolumes(); };
	War::ResetVolumes();
	for (int32 Index = 0; Index < int32(EWarVolume::Count); ++Index)
	{
		TestEqual(FString::Printf(TEXT("%s is as the files say"), War::Name(EWarVolume(Index))), War::Loudness(EWarVolume(Index)), 1.f);
	}
	War::SetVolume(EWarVolume::Music, 25);
	TestTrue(TEXT("half as loud, and only the music"), FMath::IsNearlyEqual(War::Loudness(EWarVolume::Music), 0.5f) && War::Loudness(EWarVolume::Rain) == 1.f);
	War::SetVolume(EWarVolume::All, 50);
	TestTrue(TEXT("the one for all lowers each"), FMath::IsNearlyEqual(War::Loudness(EWarVolume::Music), 0.25f) && FMath::IsNearlyEqual(War::Loudness(EWarVolume::Voices), 0.5f));
	War::SetVolume(EWarVolume::Music, 400);
	War::SetVolume(EWarVolume::Rain, -5);
	TestTrue(TEXT("from 0 to 100"), War::Volume(EWarVolume::Music) == 100 && War::Volume(EWarVolume::Rain) == 0 && War::Loudness(EWarVolume::Rain) == 0.f);
	War::ResetVolumes();
	TestTrue(TEXT("and back"), War::Loudness(EWarVolume::Music) == 1.f && War::Volume(EWarVolume::Rain) == War::UsualVolume(EWarVolume::Rain));
	return true;
}

WAR_TEST(FWarVolumeHeardTest, "Sound.Heard")
bool FWarVolumeHeardTest::RunTest(const FString&)
{
	ON_SCOPE_EXIT { War::ResetVolumes(); };
	War::ResetVolumes();
	FWarHudWorld Test;
	AWarPlayerController* Player = Test.World->SpawnActor<AWarPlayerController>();
	UWarMusic& Music = *Test.World->GetSubsystem<UWarMusic>();
	UWarVoices& Voices = *Test.World->GetSubsystem<UWarVoices>();
	UWarWeather& Weather = *Test.World->GetSubsystem<UWarWeather>();
	for (const TCHAR* Piece : {TEXT("menu"), TEXT("ambient-1"), TEXT("ambient-2"), TEXT("ambient-3"), TEXT("ambient-4")})
	{
		Music.Teach(Piece, 600.f);
	}
	Voices.Teach(TEXT("dwarf-infantry"), TEXT("select-1"), 4.f);
	Voices.Listen(*Player);
	Music.Listen(*Player);
	Weather.SetSky(EWarSky::Storm);
	Test.Run(6.f);
	const float Song = Music.Loudness(), Voice = Voices.Loudness(), Rain = Weather.Loudness(EWarRain::Storm), Clap = Weather.ThunderLoudness(true);
	TestTrue(TEXT("all are heard"), Song > 0.f && Voice > 0.f && Rain > 0.f && Clap > 0.f);
	const auto Are = [&](float M, float V, float R, float T)
	{
		Test.Run(1.f);
		return FMath::IsNearlyEqual(Music.Loudness(), Song * M, 0.001f) && FMath::IsNearlyEqual(Voices.Loudness(), Voice * V, 0.001f)
			&& FMath::IsNearlyEqual(Weather.Loudness(EWarRain::Storm), Rain * R, 0.001f) && FMath::IsNearlyEqual(Weather.ThunderLoudness(true), Clap * T, 0.001f);
	};
	War::SetVolume(EWarVolume::Music, 25);
	TestTrue(TEXT("the music in play follows"), Are(0.5f, 1.f, 1.f, 1.f));
	War::SetVolume(EWarVolume::Rain, 100);
	TestTrue(TEXT("rain, without its thunder"), Are(0.5f, 1.f, 2.f, 1.f));
	War::SetVolume(EWarVolume::Thunder, 35);
	TestTrue(TEXT("thunder"), Are(0.5f, 1.f, 2.f, 0.5f));
	War::SetVolume(EWarVolume::All, 50);
	TestTrue(TEXT("all of it"), Are(0.25f, 0.5f, 1.f, 0.25f));

	War::ResetVolumes();
	War::SetVolume(EWarVolume::Voices, 0);
	Voices.Say(*Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f), EWarVoice::Select);
	Test.Run(1.f);
	TestTrue(TEXT("the music does not step back for a voice nobody hears"), Voices.IsSpeaking() && FMath::IsNearlyEqual(Music.Loudness(), Song, 0.001f));
	return true;
}

WAR_TEST(FWarVolumeSampleTest, "Sound.Sample")
bool FWarVolumeSampleTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarWeather& Weather = *Test.World->GetSubsystem<UWarWeather>();
	Test.Run(1.f);
	Weather.TryRain();
	Test.Run(1.f);
	TestTrue(TEXT("rain to hear on a fine day, and only to hear"), Weather.Loudness(EWarRain::Light) > 0.f && Weather.Rain() == EWarRain::None && Weather.Look().Wet == 0.f);
	Test.Run(6.f);
	TestEqual(TEXT("it ends by itself"), Weather.Loudness(EWarRain::Light), 0.f);
	Weather.TryThunder();
	TestTrue(TEXT("a thunder without a flash"), Weather.Strikes() == 0 && Weather.Thunders() == 0);
	return true;
}

#endif
