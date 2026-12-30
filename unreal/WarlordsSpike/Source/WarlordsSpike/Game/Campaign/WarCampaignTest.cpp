#include "Game/Campaign/WarCampaign.h"

#include "Dom/JsonObject.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	struct FCampaignWorld : FWarTestWorld
	{
		UWarCampaign& Campaign;
		FString Map, Options;

		explicit FCampaignWorld(bool bFresh) : Campaign(*World->GetSubsystem<UWarCampaign>())
		{
			Campaign.File = FPaths::ProjectIntermediateDir() / TEXT("CampaignOfTheTest.json");
			Campaign.Dice.Initialize(7);
			if (bFresh)
			{
				IFileManager::Get().Delete(*Campaign.File);
			}
		}

		bool Open() { return Campaign.Open([this](const FString& InMap, const FString& InOptions) { Map = InMap; Options = InOptions; }); }
		int32 Land(const TCHAR* Id) const { return Campaign.Table().Find(Id); }
	};
}

WAR_TEST(FWarEtheriaMapTest, "Campaign.Map")
bool FWarEtheriaMapTest::RunTest(const FString&)
{
	FWarEtheria Lands;
	if (!TestTrue(TEXT("the files of the campaign can be read"), Lands.Read(FWarCatalog::ContentFolder() / TEXT("world"))))
	{
		return false;
	}
	TestEqual(TEXT("provinces"), Lands.Provinces().Num(), 117);
	TestEqual(TEXT("races with a capital"), Lands.Realms().Num(), 12);
	int32 Lost = 0;
	for (int32 Index = 0; Index < Lands.Provinces().Num(); ++Index)
	{
		const FWarProvince& Each = Lands.Provinces()[Index];
		Lost += Lands.Under(Each.At) != Index;
		TestTrue(Each.Name + TEXT(" has neighbours that know it"), !Each.Near.IsEmpty() && !Each.Near.ContainsByPredicate([&](int32 Other) { return !Lands.Provinces()[Other].Near.Contains(Index); }));
		TestFalse(Each.Name + TEXT(" can glitter"), Each.Spots.IsEmpty());
	}
	TestEqual(TEXT("each is found where its banner stands"), Lost, 0);
	TestEqual(TEXT("the corner of the map is sea"), Lands.Under(FVector2D(1.0, 1.0)), int32(INDEX_NONE));
	for (const FWarRealm& Realm : Lands.Realms())
	{
		TestTrue(Realm.Race + TEXT(" begins with its capital alone, and has a colour"), Realm.Lands == TArray<int32>{Realm.Capital} && Lands.Colour(Realm.Race).A > 0.f);
		TestTrue(TEXT("and has a banner and a castle"), FPaths::FileExists(FWarCatalog::ContentFolder() / TEXT("world/etheria/war/banner-") + War::Slug(Realm.Race) + TEXT(".png"))
			&& FPaths::FileExists(FWarCatalog::ContentFolder() / TEXT("world/etheria/war/castle-") + War::Slug(Realm.Race) + TEXT(".png")));
	}
	return true;
}

WAR_TEST(FWarEtheriaRulesTest, "Campaign.Rules")
bool FWarEtheriaRulesTest::RunTest(const FString&)
{
	FWarEtheria Lands;
	Lands.Read(FWarCatalog::ContentFolder() / TEXT("world"));
	const FString Dwarves(TEXT("Dwarves"));
	const TArray<int32> First = Lands.Targets(Dwarves);
	TestTrue(TEXT("at first what touches the capital"), First.Num() == Lands.Provinces()[Lands.Realm(Dwarves)->Capital].Near.Num());
	const int32 Far = Lands.Realm(TEXT("Undead"))->Capital;
	TestFalse(TEXT("what is far cannot be taken"), Lands.Take(Dwarves, Far).IsSet());
	const TOptional<FWarTaken> Taken = Lands.Take(Dwarves, First[0]);
	TestTrue(TEXT("a neighbour can, from nobody"), Taken && Taken->From.IsEmpty() && Lands.Holder(First[0])->Race == Dwarves);
	TestTrue(TEXT("and the border moves"), !Lands.Targets(Dwarves).Contains(First[0]) && Lands.Targets(Dwarves).Num() >= First.Num());

	const TSharedRef<FJsonObject> Saved = Lands.Write();
	FRandomStream Dice(3);
	for (int32 Turn = 0; Turn < 200; ++Turn)
	{
		Lands.OthersMove(Dwarves, Dice);
	}
	TSet<int32> Held;
	int32 All = 0;
	for (const FWarRealm& Realm : Lands.Realms())
	{
		Held.Append(Realm.Lands);
		All += Realm.Lands.Num();
		TestTrue(Realm.Race + TEXT(" keeps its capital"), Realm.Lands.Contains(Realm.Capital));
	}
	TestTrue(TEXT("each province has one holder, and nearly all have one"), Held.Num() == All && All > 100);
	TestEqual(TEXT("the lands of who has just fought are spared"), Lands.Realm(Dwarves)->Lands.Num(), 2);

	TestTrue(TEXT("what was saved comes back"), Lands.Restore(*Saved) && Lands.Holder(First[0])->Race == Dwarves && Lands.Realm(TEXT("Undead"))->Lands.Num() == 1);
	Saved->SetArrayField(TEXT("Undead"), Saved->GetArrayField(Dwarves));
	TestFalse(TEXT("not with a province held twice"), Lands.Restore(*Saved));
	TestEqual(TEXT("and then nothing changes"), Lands.Realm(TEXT("Undead"))->Lands[0], Far);
	Lands.Home();
	TestEqual(TEXT("home again"), Lands.Realm(Dwarves)->Lands.Num(), 1);
	return true;
}

WAR_TEST(FWarEtheriaEyeTest, "Campaign.Eye")
bool FWarEtheriaEyeTest::RunTest(const FString&)
{
	FWarMapEye Eye;
	Eye.Size = FVector2D(1536.0, 1152.0);
	Eye.Room = FVector2D(1440.0, 1080.0);
	Eye.Whole();
	TestTrue(TEXT("the whole map fills the room"), Eye.ToRoom(FVector2D::ZeroVector).IsNearlyZero(0.01) && Eye.ToRoom(Eye.Size).Equals(Eye.Room, 0.01));
	const FVector2D Place(300.0, 900.0), Under = Eye.ToMap(Place);
	Eye.Zoom(3.0, Place);
	TestTrue(TEXT("what is under the mouse stays there"), Eye.ToRoom(Under).Equals(Place, 0.01) && FMath::IsNearlyEqual(Eye.Near, 3.0));
	Eye.Move(FVector2D(-100000.0, -100000.0));
	TestTrue(TEXT("it does not leave the map"), Eye.ToRoom(FVector2D::ZeroVector).IsNearlyZero(0.01));
	Eye.Reveal(FVector2D(1400.0, 1000.0));
	const FVector2D At = Eye.ToRoom(FVector2D(1400.0, 1000.0));
	TestTrue(TEXT("a far province comes into view"), At.GetMin() > 0.0 && At.X < Eye.Room.X && At.Y < Eye.Room.Y);
	Eye.Zoom(1000.0);
	TestEqual(TEXT("not nearer than this"), Eye.Near, FWarMapEye::Most);
	Eye.Zoom(0.0001);
	TestTrue(TEXT("nor farther than the whole"), Eye.Near == 1.0 && Eye.Middle.Equals(Eye.Size * 0.5, 0.01));
	Eye.Room = FVector2D(2960.0, 1080.0);
	Eye.Whole();
	TestTrue(TEXT("on a wide screen the map is in the middle"), FMath::IsNearlyEqual(Eye.ToRoom(Eye.Size * 0.5).X, 1480.0, 0.01));
	return true;
}

WAR_TEST(FWarCampaignBattleTest, "Campaign.Battle")
bool FWarCampaignBattleTest::RunTest(const FString&)
{
	FString Id;
	int32 Before = 0;
	for (const bool bWins : {true, false})
	{
		{
			FCampaignWorld Test(bWins);
			UWarCampaign& Now = Test.Campaign;
			TestTrue(TEXT("it opens"), Test.Open() && Now.IsOpen());
			TestTrue(TEXT("the Dwarves, the Humans and the Orcs can be played"), Now.Playable().Num() == 3 && Now.Race() == TEXT("Dwarves"));
			TestFalse(TEXT("nothing to attack before one is chosen"), Now.WhyNot().IsEmpty());
			Now.Attack();
			TestTrue(TEXT("so nothing begins"), Now.IsOpen() && Test.Options.IsEmpty());
			Now.Choose(Now.Table().Realm(Now.Race())->Capital);
			TestEqual(TEXT("not one's own"), Now.WhyNot(), TEXT("It is yours"));
			Now.NextTarget();
			Id = Now.Table().Provinces()[Now.Chosen()].Id;
			Before = Now.Table().Realm(Now.Race())->Lands.Num();
			Now.Attack();
			TestTrue(TEXT("a battle for it, with the player's race"), Test.Map == TEXT("L_Match") && Test.Options.Contains(TEXT("?Province=") + Id) && Test.Options.Contains(TEXT("?Race=dwarves")) && Test.Options.EndsWith(TEXT("?Hero=none")));
			TestTrue(TEXT("a match, no test, without the menu"), !UWarStartMenu::IsTest(TEXT("?") + Test.Options) && !UWarStartMenu::Wanted(TEXT("?") + Test.Options, false));
			TestFalse(TEXT("the map closes"), Now.IsOpen());
		}
		{
			FCampaignWorld Test(false);
			UWarCampaign& Now = Test.Campaign;
			TestTrue(TEXT("the match knows what it is for"), Now.Fight(Id, TEXT("dwarves")) && Now.IsFighting() && Now.About().StartsWith(TEXT("The battle for ")));
			UWarVictory& Victory = *Test.World->GetSubsystem<UWarVictory>();
			Test.Unit(TEXT("dwarf-infantry"), bWins ? 1 : 2, 0.f, 0.f);
			Victory.Watch();
			Test.Run(1.f);
			TestEqual(TEXT("how it ended"), Now.About().EndsWith(TEXT(" is yours")), bWins);
		}
		FCampaignWorld Test(false);
		Test.Open();
		const FWarEtheria& Lands = Test.Campaign.Table();
		TestEqual(TEXT("a victory takes it, a defeat does not"), Lands.Realm(TEXT("Dwarves"))->Lands.Num(), Before + bWins);
		int32 Held = 0;
		for (const FWarRealm& Realm : Lands.Realms()) { Held += Realm.Lands.Num(); }
		TestTrue(TEXT("the others moved too, and it is told"), Held > 12 + bWins && !Test.Campaign.News().IsEmpty() && !Test.Campaign.Fresh().IsEmpty());
		TestEqual(TEXT("a defeat is told"), Test.Campaign.News().Contains(TEXT("lost the battle")), !bWins);
	}

	FCampaignWorld Test(false);
	Test.Open();
	Test.Campaign.StartAnew();
	TestTrue(TEXT("once only asks"), Test.Campaign.AsksAnew() && Test.Campaign.Table().Realm(TEXT("Dwarves"))->Lands.Num() == 2);
	Test.Campaign.StartAnew();
	TestTrue(TEXT("twice begins anew"), !Test.Campaign.AsksAnew() && Test.Campaign.Table().Realm(TEXT("Dwarves"))->Lands.Num() == 1);

	FFileHelper::SaveStringToFile(TEXT("{ broken"), *Test.Campaign.File);
	AddExpectedError(TEXT("cannot be read or does not fit the map"), EAutomationExpectedErrorFlags::Contains, 1);
	TestTrue(TEXT("a broken file is put aside"), Test.Open() && FPaths::FileExists(Test.Campaign.File + TEXT(".broken")) && !FPaths::FileExists(Test.Campaign.File));
	IFileManager::Get().Delete(*(Test.Campaign.File + TEXT(".broken")));
	return true;
}

#endif
