#include "Game/Voice/WarVoices.h"

#include "Game/Hud/WarHudTest.h"
#include "Game/WarPlayerController.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** A player who hears; the voices are made up, so that no import is needed. */
	struct FVoiceWorld : FWarHudWorld
	{
		AWarPlayerController* Player;
		UWarVoices* Voices;
		TArray<FString> Said;

		FVoiceWorld()
		{
			Player = World->SpawnActor<AWarPlayerController>();
			Voices = World->GetSubsystem<UWarVoices>();
			for (const TCHAR* Voice : {TEXT("dwarf-lord"), TEXT("dwarf-infantry"), TEXT("dwarven-smith")})
			{
				for (const TCHAR* Line : {TEXT("select-1"), TEXT("select-2"), TEXT("select-3"), TEXT("order-1"), TEXT("order-2"), TEXT("ready"), TEXT("deathblow"), TEXT("conversion")})
				{
					Voices->Teach(Voice, Line, 1.f);
				}
			}
			Voices->Listen(*Player);
			Voices->OnSaid.AddLambda([this](FName Voice, FName Line) { Said.Add(Voice.ToString() + TEXT(" ") + Line.ToString()); });
		}

		/** What was said since the last time, without the number of the line. */
		FString Heard()
		{
			TArray<FString> All = MoveTemp(Said);
			Said.Reset();
			for (FString& Each : All)
			{
				while (!Each.IsEmpty() && (FChar::IsDigit(Each[Each.Len() - 1]) || Each[Each.Len() - 1] == TEXT('-')))
				{
					Each.LeftChopInline(1);
				}
			}
			return FString::Join(All, TEXT(", "));
		}

		void March()
		{
			FWarOrder Move;
			Move.Place = FVector(500.f, 500.f, 0.f);
			Player->Order(Move, false);
		}
	};
}

WAR_TEST(FWarVoiceAnswerTest, "Voice.Answer")
bool FWarVoiceAnswerTest::RunTest(const FString&)
{
	FVoiceWorld Test;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarUnit* A = Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 0.f);
	UWarUnit* B = Test.Unit(TEXT("dwarf-infantry"), 1, 600.f, 0.f);
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 900.f, 0.f);
	UWarUnit* Enemy = Test.Unit(TEXT("dwarf-infantry"), 2, 9000.f, 0.f);
	UWarUnit* Mute = Test.Unit(TEXT("goose"), 1, 1200.f, 0.f);
	Test.Run(5.f);
	Test.Heard();

	Test.Player->Select({Smith, A, B});
	TestEqual(TEXT("the most common type answers"), Test.Heard(), TEXT("dwarf-infantry select"));
	Test.Player->Select({Smith});
	TestEqual(TEXT("a selection does not cut a line"), Test.Heard(), FString());
	Test.March();
	TestEqual(TEXT("an order cuts it"), Test.Heard(), TEXT("dwarven-smith order"));
	Test.March();
	TestEqual(TEXT("but not another order"), Test.Heard(), FString());

	Test.Run(2.f);
	Test.Player->Select({A, B, Hero});
	TestEqual(TEXT("the hero answers for his men, with the voice of the lord"), Test.Heard(), TEXT("dwarf-lord select"));

	Test.Run(2.f);
	Test.Player->Select({Enemy});
	Test.Player->Select({Test.Building(TEXT("armory"), 1, -2000.f, 0.f)});
	Test.Player->Select({});
	Test.Player->Select({Mute});
	TestEqual(TEXT("enemies, buildings, nobody and the mute say nothing"), Test.Heard(), FString());
	Test.Player->Select({Mute, Smith});
	TestEqual(TEXT("one with a voice speaks for the mute"), Test.Heard(), TEXT("dwarven-smith select"));

	Test.Run(2.f);
	FWarCommand Place;
	Place.Verb = TEXT("place");
	Place.What = TEXT("armory");
	Place.Units = {Smith};
	Place.Place = FVector(-4000.f, 0.f, 0.f);
	Test.Player->Command(Place);
	TestEqual(TEXT("a builder answers when he is told to build"), Test.Heard(), TEXT("dwarven-smith order"));

	// One who falls leaves the selection; the rest were not selected anew.
	Test.Run(2.f);
	Test.Player->Select({A, B});
	Test.Run(2.f);
	Test.Heard();
	A->Hurt(100000.f, nullptr);
	Test.Player->PlayerTick(0.05f);
	TestEqual(TEXT("a loss is not a selection"), Test.Heard(), FString());
	return true;
}

WAR_TEST(FWarVoiceDrawTest, "Voice.Draw")
bool FWarVoiceDrawTest::RunTest(const FString&)
{
	FVoiceWorld Test;
	UWarUnit* A = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	Test.Run(5.f);
	Test.Said.Reset();
	const int32 Before = Test.Match->Dice.GetCurrentSeed();
	for (int32 Time = 0; Time < 300; ++Time)
	{
		Test.Player->Select({A});
		Test.Run(1.5f);
	}
	TestEqual(TEXT("a line each time"), Test.Said.Num(), 300);
	TestEqual(TEXT("the dice of the match are not touched"), Test.Match->Dice.GetCurrentSeed(), Before);
	int32 Twice = 0;
	TMap<FString, int32> Times;
	for (int32 Index = 0; Index < Test.Said.Num(); ++Index)
	{
		++Times.FindOrAdd(Test.Said[Index]);
		Twice += Index && Test.Said[Index] == Test.Said[Index - 1];
	}
	TestEqual(TEXT("never twice in a row"), Twice, 0);
	TestTrue(TEXT("all three are heard, the third seldom"), Times.Num() == 3 && Times[TEXT("dwarf-infantry select-3")] < 70 && Times[TEXT("dwarf-infantry select-1")] > 100);
	return true;
}

WAR_TEST(FWarVoiceNewsTest, "Voice.News")
bool FWarVoiceNewsTest::RunTest(const FString&)
{
	FVoiceWorld Test;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	TestEqual(TEXT("a new unit reports"), Test.Heard(), TEXT("dwarf-lord ready"));
	Test.Run(2.f);
	Test.Unit(TEXT("dwarf-infantry"), 2, 9000.f, 0.f);
	TestEqual(TEXT("not that of the enemy"), Test.Heard(), FString());

	Test.Match->End();
	Test.Unit(TEXT("dwarven-smith"), 1, 9000.f, 900.f);
	TestEqual(TEXT("nor those there before the match begins"), Test.Heard(), FString());
	Test.Match->Begin();

	Test.Run(10.f);
	Test.Unit(TEXT("dwarven-smith"), 2, 9000.f, 1800.f)->Hurt(100000.f, Hero);
	TestEqual(TEXT("a last blow"), Test.Heard(), TEXT("dwarf-lord deathblow"));
	Test.Run(3.f);
	Test.Unit(TEXT("dwarven-smith"), 2, 9000.f, 1800.f)->Hurt(100000.f, Hero);
	TestEqual(TEXT("not one after the other"), Test.Heard(), FString());

	Test.Run(10.f);
	UWarMine* Mine = Test.Mine(EWarResource::Gold, 1, 2, 300.f, 0.f);
	FWarOrder Convert;
	Convert.Kind = EWarOrder::Convert;
	Convert.Target = Mine;
	Hero->Give(Convert);
	Mine->SetSide(1);
	TestEqual(TEXT("what the hero converts"), Test.Heard(), TEXT("dwarf-lord conversion"));
	return true;
}

#endif
