#include "Game/Music/WarMusic.h"

#include "Game/Computer/WarVictory.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/Voice/WarVoices.h"
#include "Game/WarPlayerController.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** A player who hears; the pieces are made up, so that no import is needed. */
	struct FMusicWorld : FWarHudWorld
	{
		AWarPlayerController* Player;
		UWarMusic& Music;

		FMusicWorld() : Music(*World->GetSubsystem<UWarMusic>())
		{
			Player = World->SpawnActor<AWarPlayerController>();
			for (const TCHAR* Piece : {TEXT("ambient-1"), TEXT("ambient-2"), TEXT("ambient-3"), TEXT("ambient-4")})
			{
				Music.Teach(Piece, 20.f);
			}
			Music.Teach(TEXT("intro"), 10.f);
		}

		/** The next piece that begins, after what plays now. */
		FName Following()
		{
			Until([&] { return Music.Playing().IsNone(); }, 30.f);
			return Until([&] { return !Music.Playing().IsNone(); }, 10.f) < 0.f ? FName() : Music.Playing();
		}
	};
}

WAR_TEST(FWarMusicTurnsTest, "Music.Turns")
bool FWarMusicTurnsTest::RunTest(const FString&)
{
	FMusicWorld Test;
	const int32 Before = Test.Match->Dice.GetCurrentSeed();
	Test.Run(3.f);
	TestTrue(TEXT("nobody hears, nothing plays"), Test.Music.Playing().IsNone());
	Test.Music.Listen(*Test.Player);
	Test.Run(0.2f);
	TArray<FName> Heard = {Test.Music.Playing()};
	for (int32 Index = 1; Index < 12; ++Index)
	{
		Heard.Add(Test.Following());
	}
	for (int32 Index = 0; Index < 12; Index += 4)
	{
		TestEqual(TEXT("all four before one comes again"), TSet<FName>(MakeArrayView(Heard).Slice(Index, 4)).Num(), 4);
	}
	for (int32 Index = 1; Index < 12; ++Index)
	{
		TestNotEqual(TEXT("never the same twice in a row"), Heard[Index], Heard[Index - 1]);
	}
	TestFalse(TEXT("the piece of the menu is not among them"), Heard.Contains(FName(TEXT("intro"))) || Heard.Contains(FName()));
	TestEqual(TEXT("the dice of the match are not touched"), Test.Match->Dice.GetCurrentSeed(), Before);
	return true;
}

WAR_TEST(FWarMusicMomentTest, "Music.Moment")
bool FWarMusicMomentTest::RunTest(const FString&)
{
	const FName Intro(TEXT("intro"));
	for (const int32 Loser : {2, 1})
	{
		FMusicWorld Test;
		Test.Match->End();
		UWarStartMenu& Menu = *Test.World->GetSubsystem<UWarStartMenu>();
		Menu.Ask(TEXT("L_Match"), false, [](const FString&, const FString&) {});
		Test.Music.Listen(*Test.Player);
		Test.Run(0.2f);
		TestTrue(TEXT("the start menu has its own"), Test.Music.Moment() == TEXT("menu") && Test.Music.Playing() == Intro);
		TestEqual(TEXT("which comes again"), Test.Following(), Intro);
		Menu.Begin();
		Test.Match->Begin();
		Test.Run(0.2f);
		TestTrue(TEXT("it fades out when the match begins"), Test.Music.Moment() == TEXT("match") && Test.Music.Playing().IsNone());
		Test.Run(3.f);
		TestTrue(TEXT("then the first of the match"), !Test.Music.Playing().IsNone() && Test.Music.Playing() != Intro);
		UWarVictory& Victory = *Test.World->GetSubsystem<UWarVictory>();
		Test.Unit(TEXT("dwarf-infantry"), 3 - Loser, 0.f, 0.f);
		Victory.Watch();
		Victory.Defeat(*Test.Match->Side(Loser));
		Test.Run(4.f);
		TestEqual(TEXT("the end has a moment of its own"), Test.Music.Moment(), FName(Loser == 1 ? TEXT("defeat") : TEXT("victory")));
		TestEqual(TEXT("and its piece"), Test.Music.Playing(), Intro);
	}
	return true;
}

WAR_TEST(FWarMusicChoiceTest, "Music.Choice")
bool FWarMusicChoiceTest::RunTest(const FString&)
{
	FMusicWorld Test;
	UWarVoices& Voices = *Test.World->GetSubsystem<UWarVoices>();
	Voices.Teach(TEXT("dwarf-infantry"), TEXT("select-1"), 2.f);
	Test.Music.Listen(*Test.Player);
	Test.Run(1.f);
	const FName First = Test.Music.Playing();
	Test.Music.Choose(EWarMusic::Wbc2);
	TestEqual(TEXT("the same piece in the other version"), Test.Music.Playing(), First);
	Test.Music.Next();
	const FName Second = Test.Music.Playing();
	TestTrue(TEXT("another one at once"), !Second.IsNone() && Second != First);

	const float Full = Test.Music.Loudness();
	Voices.Say(*Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f), EWarVoice::Select);
	Test.Run(1.f);
	TestTrue(TEXT("lower under a voice"), Full > 0.f && Test.Music.Loudness() > 0.f && Test.Music.Loudness() < Full * 0.8f);
	Test.Run(3.f);
	TestEqual(TEXT("and back"), Test.Music.Loudness(), Full);

	Test.Music.Choose(EWarMusic::None);
	Test.Run(8.f);
	Test.Music.Next();
	TestTrue(TEXT("silent when the player wants it"), Test.Music.Playing().IsNone());
	Test.Music.Choose(EWarMusic::Ours);
	Test.Run(4.f);
	TestFalse(TEXT("and heard again"), Test.Music.Playing().IsNone());
	return true;
}

#endif
