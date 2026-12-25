#include "Dom/JsonObject.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Record/WarRecorder.h"
#include "Game/Tests/WarTestWorld.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	using FRow = TSharedPtr<FJsonObject>;

	TArray<FRow> Rows(const FJsonObject& From, const TCHAR* Field)
	{
		TArray<FRow> Found;
		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
		if (From.TryGetArrayField(Field, List))
		{
			for (const TSharedPtr<FJsonValue>& Each : *List)
			{
				Found.Add(Each->AsObject());
			}
		}
		return Found;
	}

	FRow Find(const FJsonObject& From, const TCHAR* Field, const TCHAR* Kind, const TCHAR* Part = TEXT(""))
	{
		for (const FRow& Row : Rows(From, Field))
		{
			if (Row->GetStringField(TEXT("kind")) == Kind && Row->GetStringField(TEXT("text")).Contains(Part))
			{
				return Row;
			}
		}
		return nullptr;
	}

	double Tally(const FJsonObject& From, int32 Side, const TCHAR* Group, const TCHAR* Type, const TCHAR* Field)
	{
		for (const FRow& Row : Rows(From, TEXT("sides")))
		{
			const FRow* Kinds = nullptr;
			const FRow* One = nullptr;
			if (Row->GetIntegerField(TEXT("side")) == Side && Row->TryGetObjectField(Group, Kinds) && (*Kinds)->TryGetObjectField(Type, One))
			{
				return (*One)->GetNumberField(Field);
			}
		}
		return -1.0;
	}
}

WAR_TEST(FWarRecorderMatchTest, "Record.Match")
bool FWarRecorderMatchTest::RunTest(const FString&)
{
	const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("RecordTest"));
	IFileManager::Get().DeleteDirectory(*Folder, false, true);
	FWarTestWorld Test;
	UWarRecorder* Recorder = Test.World->GetSubsystem<UWarRecorder>();
	UWarUnit* Mine = Test.Unit(TEXT("dwarf-infantry"), 1, -3000.f, 0.f);
	UWarUnit* Theirs = Test.Unit(TEXT("dwarf-runner"), 2, 3000.f, 0.f);
	Test.Unit(TEXT("dwarven-smith"), 2, 3500.f, 0.f);
	Test.Run(1.f);
	TestEqual(TEXT("nothing is written before Open"), Rows(*Recorder->Record(), TEXT("samples")).Num(), 0);

	Recorder->Open(Folder);
	Test.Match->Side(1)->Stock = {900, 10, 20, 30};
	Test.Match->Side(1)->Receive(EWarResource::Gold, 300); // 100 fit
	Test.Run(16.f);
	const float TheirHits = Theirs->MaxHits; // the dead are gone from memory before the end of the test
	Theirs->Hurt(5.f, Mine);
	Theirs->Hurt(10000.f, Mine);
	FWarCommand Raze;
	Raze.Verb = TEXT("no-such-thing");
	Test.Match->Command(1, Raze);
	Test.Match->Command(1, Raze);
	FWarOrder Go;
	Go.Place = FVector(-2500.f, 0.f, 0.f);
	Test.Match->Order(1, TArray<UWarUnit*>{Mine}, Go, false);
	Test.World->GetSubsystem<UWarBuildings>()->SpawnBuilding(TEXT("armory"), 1, FVector(-4000.f, 2000.f, 0.f), 0, true);
	Test.Run(16.f);

	TSharedRef<FJsonObject> Now = Recorder->Record();
	const TArray<FRow> Samples = Rows(*Now, TEXT("samples"));
	TestTrue(TEXT("each side is looked at again and again"), Samples.Num() >= 3);
	if (Samples.Num() >= 3)
	{
		const FRow First = Rows(*Samples[1], TEXT("sides"))[0];
		TestEqual(TEXT("with its stock"), int32(First->GetArrayField(TEXT("stock"))[0]->AsNumber()), 1000);
		TestEqual(TEXT("what it earned"), int32(First->GetArrayField(TEXT("earned"))[0]->AsNumber()), 100);
		TestEqual(TEXT("what found no room"), int32(First->GetArrayField(TEXT("wasted"))[0]->AsNumber()), 200);
		TestEqual(TEXT("and its soldiers"), First->GetIntegerField(TEXT("soldiers")), 1);
		TestEqual(TEXT("of the other side too; builders are no soldiers"), Rows(*Samples.Last(), TEXT("sides"))[1]->GetIntegerField(TEXT("soldiers")), 0);
		TestEqual(TEXT("but counted"), Rows(*Samples.Last(), TEXT("sides"))[1]->GetIntegerField(TEXT("builders")), 1);
	}
	Test.Match->Side(2)->Level = TEXT("lord");
	TestEqual(TEXT("the level of a computer is told"), Rows(*Recorder->Record(), TEXT("sides"))[1]->GetStringField(TEXT("level")), FString(TEXT("lord")));
	TestEqual(TEXT("units on the map at the start count as made"), Tally(*Now, 2, TEXT("units"), TEXT("dwarf-runner"), TEXT("made")), 1.0);
	TestEqual(TEXT("losses are counted"), Tally(*Now, 2, TEXT("units"), TEXT("dwarf-runner"), TEXT("lost")), 1.0);
	TestEqual(TEXT("for who killed too"), Tally(*Now, 1, TEXT("units"), TEXT("dwarf-infantry"), TEXT("killed")), 1.0);
	TestTrue(TEXT("a blow counts for no more than the hits there were"), Tally(*Now, 1, TEXT("units"), TEXT("dwarf-infantry"), TEXT("dealt")) <= TheirHits + 0.1);
	TestTrue(TEXT("a finished building is an event"), Find(*Now, TEXT("events"), TEXT("built"), TEXT("armory")).IsValid());
	TestTrue(TEXT("and what a player orders"), Find(*Now, TEXT("events"), TEXT("order"), TEXT("Move")).IsValid());
	const FRow Refused = Find(*Now, TEXT("problems"), TEXT("refused"), TEXT("no-such-thing"));
	TestTrue(TEXT("a refused command is trouble"), Refused.IsValid());
	TestEqual(TEXT("twice the same is one, counted"), Refused ? Refused->GetIntegerField(TEXT("times")) : 0, 2);
	TestEqual(TEXT("the match goes on"), Now->GetStringField(TEXT("state")), FString(TEXT("running")));

	Test.World->GetSubsystem<UWarVictory>()->Watch();
	FWarCommand Resign;
	Resign.Verb = TEXT("resign");
	Test.Match->Command(2, Resign);
	Test.Run(1.f);
	FString Text;
	TestTrue(TEXT("the file is there at the end"), FFileHelper::LoadFileToString(Text, *Recorder->File()));
	TSharedPtr<FJsonObject> Read;
	if (TestTrue(TEXT("and can be read"), FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Read) && Read))
	{
		TestEqual(TEXT("it says how it ended"), Read->GetStringField(TEXT("state")), FString(TEXT("won")));
		TestEqual(TEXT("who won"), Read->GetIntegerField(TEXT("winner")), 1);
		TestEqual(TEXT("and who played"), Read->GetStringField(TEXT("kind")), FString(TEXT("player")));
	}
	IFileManager::Get().DeleteDirectory(*Folder, false, true);
	return true;
}

WAR_TEST(FWarRecorderTradeTest, "Record.Trade")
bool FWarRecorderTradeTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarRecorder* Recorder = Test.World->GetSubsystem<UWarRecorder>();
	UWarBuilding* Post = Test.World->GetSubsystem<UWarBuildings>()->SpawnBuilding(TEXT("trading-post"), 1, FVector::ZeroVector, 0, true);
	Test.Match->Side(1)->Stock = {0, 0, 300, 90};
	Recorder->Open(FString());
	for (const TCHAR* From : {TEXT("crystal"), TEXT("crystal"), TEXT("stone")})
	{
		FWarCommand Trade;
		Trade.Verb = TEXT("trade");
		Trade.Subject = Post;
		Trade.What = From;
		Trade.For = TEXT("gold");
		Trade.Number = 100;
		Test.Match->Command(1, Trade);
	}
	const TSharedRef<FJsonObject> Now = Recorder->Record();
	TestTrue(TEXT("a trade is an event"), Find(*Now, TEXT("events"), TEXT("traded"), TEXT("100 crystal for 50 gold")).IsValid());
	TestTrue(TEXT("with what was really given"), Find(*Now, TEXT("events"), TEXT("traded"), TEXT("90 stone for 45 gold")).IsValid());
	const FRow* Sum = nullptr;
	if (TestTrue(TEXT("and its side has the sum"), Rows(*Now, TEXT("sides"))[0]->TryGetObjectField(TEXT("traded"), Sum)))
	{
		TestEqual(TEXT("three times"), (*Sum)->GetIntegerField(TEXT("times")), 3);
		TestEqual(TEXT("200 crystal given"), int32((*Sum)->GetArrayField(TEXT("gave"))[2]->AsNumber()), 200);
		TestEqual(TEXT("145 gold got"), int32((*Sum)->GetArrayField(TEXT("got"))[0]->AsNumber()), 145);
	}
	TestTrue(TEXT("which nobody earned"), Test.Match->Side(1)->Earned == FWarCost());
	return true;
}

WAR_TEST(FWarRecorderStuckTest, "Record.Stuck")
bool FWarRecorderStuckTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarRecorder* Recorder = Test.World->GetSubsystem<UWarRecorder>();
	UWarUnit* Held = Test.Unit(TEXT("dwarf-runner"), 1, 0.f, 0.f);
	UWarUnit* Free = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 1000.f);
	Test.Unit(TEXT("dwarf-crossbow"), 1, 0.f, 2000.f); // stands without an order: that is no trouble
	Test.Run(0.5f);
	Recorder->Open(FString());
	Held->SetPace(TEXT("test"), 0.0001f);
	UWarUnit* Lame = Test.Unit(TEXT("dwarven-smith"), 1, 0.f, 3000.f);
	Test.Match->Teach(EWarOrder::Work, [](UWarUnit&, FWarOrder&, float) { return EWarStep::Going; }); // it never gets there
	FWarOrder Dig;
	Dig.Kind = EWarOrder::Work;
	Dig.Place = FVector(15000.f, 0.f, 0.f);
	Lame->Give(Dig);
	FWarOrder Go;
	Go.Place = FVector(15000.f, 0.f, 0.f);
	Held->Give(Go);
	Free->Give(Go);
	Test.Run(32.f);
	const TSharedRef<FJsonObject> Now = Recorder->Record();
	const FRow Stuck = Find(*Now, TEXT("problems"), TEXT("stuck"), TEXT("dwarven-smith"));
	TestTrue(TEXT("one that should walk and does not get on is trouble"), Stuck.IsValid());
	TestEqual(TEXT("told once for one order"), Stuck ? Stuck->GetIntegerField(TEXT("times")) : 0, 1);
	TestEqual(TEXT("with its place"), Stuck ? Stuck->GetArrayField(TEXT("places")).Num() : 0, 1);
	TestTrue(TEXT("one whose way ends far too early gave up"), Find(*Now, TEXT("problems"), TEXT("gave up"), TEXT("dwarf-runner")).IsValid());
	TestFalse(TEXT("not one on its way"), Find(*Now, TEXT("problems"), TEXT("gave up"), TEXT("dwarf-infantry")).IsValid());
	TestFalse(TEXT("not one that walks"), Find(*Now, TEXT("problems"), TEXT("stuck"), TEXT("dwarf-infantry")).IsValid());
	TestFalse(TEXT("nor one that has nothing to do"), Find(*Now, TEXT("problems"), TEXT("stuck"), TEXT("dwarf-crossbow")).IsValid());
	return true;
}

WAR_TEST(FWarRecorderHearTest, "Record.Hear")
bool FWarRecorderHearTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarRecorder* Recorder = Test.World->GetSubsystem<UWarRecorder>();
	Recorder->Open(FString());
	Recorder->Hear(TEXT("Computer 2 attacks with 10 soldiers at 300 s"), ELogVerbosity::Display, TEXT("LogWar"));
	Recorder->Hear(TEXT("Computer 1 at 60 s: gold 3"), ELogVerbosity::Display, TEXT("LogWar"));
	Recorder->Hear(TEXT("No way for unit 12"), ELogVerbosity::Warning, TEXT("LogWar"));
	Recorder->Hear(TEXT("No way for unit 15"), ELogVerbosity::Warning, TEXT("LogWar"));
	Recorder->Hear(TEXT("A texture is late"), ELogVerbosity::Warning, TEXT("LogTexture"));
	Recorder->Hear(TEXT("Broken"), ELogVerbosity::Error, TEXT("LogTexture"));
	Recorder->Mark(1, FVector(100.f, 200.f, 0.f));
	const TSharedRef<FJsonObject> Now = Recorder->Record();
	const FRow Said = Find(*Now, TEXT("events"), TEXT("computer"), TEXT("attacks with 10"));
	TestEqual(TEXT("what the computer decides is an event of its side"), Said ? Said->GetIntegerField(TEXT("side")) : 0, 2);
	TestFalse(TEXT("its report of each minute is not: the samples have it"), Find(*Now, TEXT("events"), TEXT("computer"), TEXT("gold")).IsValid());
	const FRow Way = Find(*Now, TEXT("problems"), TEXT("warning"), TEXT("No way"));
	TestEqual(TEXT("warnings that differ in numbers are one"), Way ? Way->GetIntegerField(TEXT("times")) : 0, 2);
	TestFalse(TEXT("warnings of the engine are left out"), Find(*Now, TEXT("problems"), TEXT("warning"), TEXT("texture")).IsValid());
	TestTrue(TEXT("its errors are not"), Find(*Now, TEXT("problems"), TEXT("error"), TEXT("Broken")).IsValid());
	TestTrue(TEXT("a mark of the player is an event"), Find(*Now, TEXT("events"), TEXT("mark")).IsValid());

	TestEqual(TEXT("a check writes nothing"), UWarRecorder::FolderFor(TEXT("L_Match -game -unattended"), true), FString());
	TestEqual(TEXT("unless told to"), UWarRecorder::FolderFor(TEXT("L_Match -unattended -WarRecord=/some/where"), true), FString(TEXT("/some/where")));
	TestTrue(TEXT("a match by hand goes beside the checkouts"), UWarRecorder::FolderFor(TEXT("L_Match -game"), false).EndsWith(TEXT("/warlords-media/matches")));
	return true;
}

#endif
