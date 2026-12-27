#include "Game/Weather/WarWeather.h"

#include "Components/DirectionalLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"

WAR_TEST(FWarWeatherCycleTest, "Weather.Cycle")
bool FWarWeatherCycleTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarWeather& Weather = *Test.World->GetSubsystem<UWarWeather>();
	TestTrue(TEXT("a match begins by day, in fine weather"), !Weather.IsNight() && Weather.Rain() == EWarRain::None && Weather.Time() == EWarTime::Cycle);
	Test.Run(359.f);
	TestFalse(TEXT("day for six minutes"), Weather.IsNight());
	Test.Run(2.f);
	TestTrue(TEXT("then it is night"), Weather.IsNight());
	Weather.SetTime(EWarTime::Day);
	TestFalse(TEXT("day when the player wants it"), Weather.IsNight());
	Weather.SetTime(EWarTime::Cycle);
	TestTrue(TEXT("and the clock went on"), Weather.IsNight());
	Test.Run(358.f);
	TestTrue(TEXT("night for six minutes"), Weather.IsNight());
	Test.Run(2.f);
	TestFalse(TEXT("then the next day"), Weather.IsNight());
	Weather.SetTime(EWarTime::Night);
	TestTrue(TEXT("night when the player wants it"), Weather.IsNight());
	return true;
}

WAR_TEST(FWarWeatherRaceTest, "Weather.Race")
bool FWarWeatherRaceTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarWeather& Weather = *Test.World->GetSubsystem<UWarWeather>();
	UWarUnit* Dwarf = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	UWarUnit* Human = Test.Unit(TEXT("knight"), 2, 2000.f, 0.f);
	const auto Combat = [&](const UWarUnit* Unit) { return Test.World->GetSubsystem<UWarCombat>()->Fighter(*Unit).Combat; };
	const int32 OfDwarf = Combat(Dwarf), OfHuman = Combat(Human);
	TestTrue(TEXT("both feel nothing on a fine day"), OfDwarf == Dwarf->UnitType().Combat && OfHuman == Human->UnitType().Combat);
	Weather.SetTime(EWarTime::Night);
	TestTrue(TEXT("by night a Human loses 1, a Dwarf nothing"), Combat(Human) == OfHuman - 1 && Combat(Dwarf) == OfDwarf);
	Weather.SetSky(EWarSky::Light);
	TestTrue(TEXT("in the rain a Dwarf loses 1"), Combat(Dwarf) == OfDwarf - 1 && Combat(Human) == OfHuman - 1);
	Weather.SetSky(EWarSky::Storm);
	TestEqual(TEXT("in a storm not more"), Combat(Dwarf), OfDwarf - 1);
	TestTrue(TEXT("an Orc gains 2 by night, the Undead 3 in the rain too"), Weather.CombatOf(TEXT("orcs")) == 2 && Weather.CombatOf(TEXT("undead")) == 3);
	Weather.SetTime(EWarTime::Day);
	Weather.SetSky(EWarSky::Fine);
	TestTrue(TEXT("a High Elf gains 1 by day, a Wood Elf in fine weather"), Weather.CombatOf(TEXT("high-elves")) == 1 && Weather.CombatOf(TEXT("wood-elves")) == 1);
	TestTrue(TEXT("and all is as before"), Combat(Dwarf) == OfDwarf && Combat(Human) == OfHuman);
	return true;
}

WAR_TEST(FWarWeatherRainTest, "Weather.Rain")
bool FWarWeatherRainTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarWeather& Weather = *Test.World->GetSubsystem<UWarWeather>();
	Weather.SetSky(EWarSky::Light);
	Test.Run(1.f);
	int32 Before = Weather.Strikes();
	Test.Run(40.f);
	TestEqual(TEXT("light rain has no lightning"), Weather.Strikes(), Before);
	Weather.SetSky(EWarSky::Storm);
	float Brightest = 0.f;
	Test.Until([&] { Brightest = FMath::Max(Brightest, Weather.Flash()); return false; }, 40.f);
	TestTrue(TEXT("a storm has, again and again"), Weather.Strikes() >= Before + 3 && Brightest > 0.5f);
	Weather.SetSky(EWarSky::Fine);
	Test.Run(1.f);
	Before = Weather.Strikes();
	Test.Run(20.f);
	TestTrue(TEXT("then it is over"), Weather.Strikes() == Before && Weather.Rain() == EWarRain::None && Weather.Flash() == 0.f);
	return true;
}

WAR_TEST(FWarWeatherLookTest, "Weather.Look")
bool FWarWeatherLookTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarWeather& Weather = *Test.World->GetSubsystem<UWarWeather>();
	UDirectionalLightComponent* Sun = CastChecked<UDirectionalLightComponent>(Test.World->SpawnActor<ADirectionalLight>()->GetLightComponent());
	Sun->SetMobility(EComponentMobility::Movable);
	Sun->SetIntensity(6.f);
	Sun->SetLightColor(FLinearColor(1.f, 0.93f, 0.83f));
	const FColor Colour = Sun->LightColor;
	Test.Run(1.f);
	TestTrue(TEXT("by day the light is that of the map"), Sun->Intensity == 6.f && Sun->LightColor == Colour);
	Weather.SetTime(EWarTime::Night);
	Test.Run(1.f);
	TestTrue(TEXT("it gets dark little by little"), Sun->Intensity < 6.f && Sun->Intensity > 3.f);
	Test.Run(4.f);
	const float Moon = Sun->Intensity;
	TestTrue(TEXT("night is dark and blue"), Moon < 3.f && Moon > 0.f && Sun->LightColor.B > Sun->LightColor.R);
	Weather.SetSky(EWarSky::Storm);
	Test.Run(4.f);
	TestTrue(TEXT("a storm at night is darker"), Sun->Intensity < Moon && Weather.Look().Wet > 0.9f);
	Weather.SetTime(EWarTime::Day);
	Weather.SetSky(EWarSky::Fine);
	Test.Run(5.f);
	TestTrue(TEXT("and the day comes back as it was"), FMath::IsNearlyEqual(Sun->Intensity, 6.f, 0.001f) && Sun->LightColor == Colour && Weather.Look().Wet == 0.f);
	return true;
}

WAR_TEST(FWarWeatherSoundTest, "Weather.Sound")
bool FWarWeatherSoundTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarWeather& Weather = *Test.World->GetSubsystem<UWarWeather>();
	Test.Run(1.f);
	TestTrue(TEXT("a fine day is silent"), Weather.Loudness(EWarRain::Light) == 0.f && Weather.Loudness(EWarRain::Storm) == 0.f);
	Weather.SetSky(EWarSky::Light);
	Test.Run(4.f);
	const float Light = Weather.Loudness(EWarRain::Light);
	TestTrue(TEXT("light rain is heard alone"), Light > 0.f && Weather.Loudness(EWarRain::Storm) == 0.f);
	Test.Run(20.f);
	TestEqual(TEXT("and has no thunder"), Weather.Thunders(), 0);
	Weather.SetSky(EWarSky::Storm);
	Test.Run(1.f);
	TestTrue(TEXT("one goes over into the other"), Weather.Loudness(EWarRain::Light) > 0.f && Weather.Loudness(EWarRain::Light) < Light && Weather.Loudness(EWarRain::Storm) > 0.f);
	TestTrue(TEXT("the flash comes first"), Test.Until([&] { return Weather.Strikes() == 1; }, 10.f) >= 0.f && Weather.Thunders() == 0);
	const float After = Test.Until([&] { return Weather.Thunders() == 1; }, 10.f);
	TestTrue(TEXT("then the thunder"), After > 0.2f && After < 4.3f);
	TestTrue(TEXT("the storm is louder than light rain"), Weather.Loudness(EWarRain::Storm) > Light);
	Test.Run(60.f);
	TestTrue(TEXT("each flash has one"), Weather.Strikes() >= 4 && Weather.Strikes() - Weather.Thunders() <= 1);
	Weather.SetSound(EWarWeatherSound::None);
	TestTrue(TEXT("silent when the player wants it"), Weather.Loudness(EWarRain::Storm) == 0.f && Weather.Rain() == EWarRain::Storm);
	return true;
}

WAR_TEST(FWarWeatherTurnsTest, "Weather.Turns")
bool FWarWeatherTurnsTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarWeather& Weather = *Test.World->GetSubsystem<UWarWeather>();
	TestEqual(TEXT("in a match the weather changes by itself"), GetDefault<UWarWeather>()->Sky(), EWarSky::Turns);
	Weather.SetSky(EWarSky::Turns);
	Weather.Dice.Initialize(7);
	TestEqual(TEXT("it begins fine"), Weather.Rain(), EWarRain::None);
	Test.Run(99.f);
	TestEqual(TEXT("and stays so for a while"), Weather.Rain(), EWarRain::None);
	int32 Begins = 0, Ends = 0, Dry = 0, Light = 0, Storm = 0;
	EWarRain Was = EWarRain::None;
	for (int32 Turn = 0; Turn < 60; ++Turn)
	{
		Test.Run(100.f);
		const EWarRain Now = Weather.Rain();
		Begins += Was == EWarRain::None && Now != EWarRain::None;
		Ends += Was != EWarRain::None && Now == EWarRain::None;
		++(Now == EWarRain::None ? Dry : Now == EWarRain::Light ? Light : Storm);
		Was = Now;
	}
	TestTrue(TEXT("rain begins and ends, again and again"), Begins >= 3 && Ends >= 3);
	TestTrue(TEXT("both kinds fall, but it is fine most of the time"), Light > 0 && Storm > 0 && Dry > Light + Storm);
	Weather.SetSky(EWarSky::Light);
	Weather.SetSky(EWarSky::Turns);
	TestEqual(TEXT("by turns goes on from the weather there is"), Weather.Rain(), EWarRain::Light);
	return true;
}
