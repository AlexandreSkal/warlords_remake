#include "Game/Campaign/WarCampaign.h"

#include "Dom/JsonObject.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Hud/WarAtlas.h"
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
	TestEqual(TEXT("not nearer than this"), Eye.Near, Eye.Most);
	Eye.Zoom(0.0001);
	TestTrue(TEXT("nor farther than the whole"), Eye.Near == 1.0 && Eye.Middle.Equals(Eye.Size * 0.5, 0.01));
	Eye.Look(FVector2D(700.0, 500.0), 4.0);
	TestTrue(TEXT("it can look straight at a place"), Eye.Near == 4.0 && Eye.ToRoom(FVector2D(700.0, 500.0)).Equals(Eye.Room * 0.5, 0.01));
	FWarMapEye Goal = Eye;
	Goal.Zoom(2.0, Place);
	const FVector2D Held = Eye.ToMap(Place);
	const FWarMapEye Way = Eye.Toward(Goal, 0.4);
	TestTrue(TEXT("on the way to another view what is under the mouse stays there too"), Way.Near > 4.0 && Way.Near < 8.0 && Way.ToRoom(Held).Equals(Place, 0.01));
	TestTrue(TEXT("and it arrives"), Eye.Toward(Goal, 1.0).Middle.Equals(Goal.Middle, 0.001) && FMath::IsNearlyEqual(Eye.Toward(Goal, 1.0).Near, Goal.Near, 0.001));
	Eye.Room = FVector2D(2960.0, 1080.0);
	Eye.Whole();
	TestTrue(TEXT("on a wide screen the map is in the middle"), FMath::IsNearlyEqual(Eye.ToRoom(Eye.Size * 0.5).X, 1480.0, 0.01));
	return true;
}

WAR_TEST(FWarAtlasTest, "Campaign.Atlas")
bool FWarAtlasTest::RunTest(const FString&)
{
	FWarEtheria First, Lands;
	const FString World = FWarCatalog::ContentFolder() / TEXT("world");
	if (!TestTrue(TEXT("both maps can be read"), First.Read(World) && Lands.Read(World, TEXT("etheria/atlas"))))
	{
		return false;
	}
	TestTrue(TEXT("the same provinces and neighbours"), Lands.Provinces().Num() == First.Provinces().Num() && Lands.Provinces()[5].Id == First.Provinces()[5].Id && Lands.Provinces()[5].Near == First.Provinces()[5].Near);
	int32 Lost = 0;
	for (int32 Index = 0; Index < Lands.Provinces().Num(); ++Index)
	{
		const FWarProvince& Each = Lands.Provinces()[Index];
		Lost += Lands.Under(Each.At) != Index;
		TestEqual(Each.Name + TEXT(": only a capital has a figure"), Each.Figure, Each.bCapital ? TEXT("castle") : TEXT(""));
	}
	TestEqual(TEXT("each is found where its figure stands"), Lost, 0);
	TestTrue(TEXT("villages stand on this map only"), First.Villages().IsEmpty() && Lands.Villages().Num() > 0);
	for (const FWarVillage& Each : Lands.Villages())
	{
		const int32 Under = Lands.Under(Each.At);
		TestTrue(Each.Figure + TEXT(" stands in a land of its people, clear of the castles"), Lands.Provinces().IsValidIndex(Under) && Each.Figure.StartsWith(TEXT("village-") + Lands.Provinces()[Under].Race.ToLower())
			&& !Lands.Provinces().ContainsByPredicate([&](const FWarProvince& Land) { return Land.bCapital && FVector2D::Distance(Land.At, Each.At) < 25.0; }));
		TestTrue(Each.Figure + TEXT(" has a picture"), FPaths::FileExists(World / TEXT("etheria/atlas/figures") / Each.Figure + TEXT(".png")));
	}

	const FString Folder = FPaths::ProjectIntermediateDir() / TEXT("AtlasOfTheTest");
	IFileManager::Get().DeleteDirectory(*Folder, false, true);
	FWarAtlas Tiles;
	TestFalse(TEXT("no tiles, no map"), Tiles.Read(Folder));
	// Two levels of 512 pixels: 2 and 1 pixels for a point. Of the finer one only a tile is there.
	FFileHelper::SaveStringToFile(TEXT("{\"format\":\"warlords-atlas\",\"version\":1,\"tile\":512,\"levels\":[2,1]}"), *(Folder / TEXT("atlas.json")));
	for (const TCHAR* File : {TEXT("level-0/1_1.jpg"), TEXT("level-1/0_0.jpg"), TEXT("level-1/1_0.jpg")})
	{
		FFileHelper::SaveStringToFile(TEXT("x"), *(Folder / File));
	}
	TestTrue(TEXT("now it can be read"), Tiles.Read(Folder));
	TestTrue(TEXT("the level for a scale"), Tiles.LevelFor(0.3) == 1 && Tiles.LevelFor(1.0) == 1 && Tiles.LevelFor(1.9) == 0 && Tiles.LevelFor(9.0) == 0);
	TestTrue(TEXT("where a tile lies"), Tiles.Box(FIntVector(1, 1, 0)).Min.Equals(FVector2D(256.0, 256.0)) && Tiles.Box(FIntVector(1, 0, 1)).Max.Equals(FVector2D(1024.0, 512.0)));
	const TArray<FIntVector> Seen = Tiles.Seen(FBox2D(FVector2D(10.0, 10.0), FVector2D(500.0, 500.0)), 0);
	TestTrue(TEXT("the finest that is there, and one coarser for the rest"), Seen.Num() == 2 && Seen.Contains(FIntVector(1, 1, 0)) && Seen.Contains(FIntVector(0, 0, 1)));
	TestTrue(TEXT("nothing outside"), Tiles.Seen(FBox2D(FVector2D(-500.0, -500.0), FVector2D(-10.0, -10.0)), 0).IsEmpty());
	const TArray<FIntVector> Early = Tiles.Shown(Seen, [](const FIntVector& Tile) { return Tile.Z == 1; });
	TestTrue(TEXT("until a tile is there a coarser one stands in"), Early.Num() == 1 && Early[0] == FIntVector(0, 0, 1));
	const TArray<FIntVector> Late = Tiles.Shown(Seen, [](const FIntVector&) { return true; });
	TestTrue(TEXT("the finer lies over the coarser"), Late.Num() == 2 && Late[0].Z == 1 && Late[1].Z == 0);

	FCampaignWorld Test(true);
	UWarCampaign& Now = Test.Campaign;
	Now.AtlasFolder = Folder / TEXT("nowhere");
	Test.Open();
	TestFalse(TEXT("without tiles there is no other map"), Now.HasAtlas());
	Now.SwitchMap();
	TestFalse(TEXT("and nothing changes"), Now.ShowsAtlas());
	Now.AtlasFolder = Folder;
	Now.NextTarget();
	const FString Id = Now.Table().Provinces()[Now.Chosen()].Id;
	Now.SwitchMap();
	TestTrue(TEXT("the other map"), Now.ShowsAtlas() && Now.Eye.Size.Equals(Now.Table().Size()) && Now.Table().Size().X == 2000.0);
	TestTrue(TEXT("with the same choice"), Now.Table().Provinces()[Now.Chosen()].Id == Id && Now.WhyNot().IsEmpty());
	const FVector2D Home = Now.Table().Provinces()[Now.Table().Realm(Now.Race())->Capital].At;
	const auto SeesHome = [&] { return FBox2D(FVector2D::ZeroVector, Now.Eye.Room).IsInside(Now.Eye.ToRoom(Home)); };
	TestTrue(TEXT("it opens near the capital, not whole"), Now.Eye.Near > 5.0 && SeesHome());
	Now.Eye.Move(Now.Eye.Room * 3.0);
	TestFalse(TEXT("one can go far away"), SeesHome());
	Now.LookHome();
	TestTrue(TEXT("and back"), SeesHome());
	const auto Held = [](const UWarCampaign& Of) { int32 All = 0; for (const FWarRealm& Realm : Of.Table().Realms()) { All += Realm.Lands.Num(); } return All; };
	const int32 Before = Held(Now);
	Now.SwitchExample();
	TestTrue(TEXT("an example with many lands taken, also of the player"), Now.ShowsExample() && Held(Now) > 50 && Now.Table().Realm(Now.Race())->Lands.Num() > 3);
	Now.Switch(EWarMapView::Names);
	{
		FCampaignWorld Other(false);
		Other.Campaign.AtlasFolder = Folder;
		Other.Open();
		TestTrue(TEXT("it is never saved"), Held(Other.Campaign) == Before && !Other.Campaign.ShowsExample());
	}
	Now.Choose(Now.Targets()[0]);
	Now.Attack();
	TestTrue(TEXT("nor is there a battle in it"), Now.IsOpen() && Test.Options.IsEmpty() && !Now.WhyNot().IsEmpty());
	Now.SwitchMap();
	Now.SwitchMap();
	TestTrue(TEXT("the other map shows it too"), Held(Now) > 50);
	Now.SwitchExample();
	TestTrue(TEXT("and then the campaign is as it was"), !Now.ShowsExample() && Held(Now) == Before);
	Now.SwitchExample();
	Now.StartAnew();
	Now.StartAnew();
	TestTrue(TEXT("a new campaign ends it"), !Now.ShowsExample() && Held(Now) == Before);
	FCampaignWorld Again(false);
	Again.Campaign.AtlasFolder = Folder;
	Again.Open();
	TestTrue(TEXT("the next time it is this map again"), Again.Campaign.ShowsAtlas() && Again.Campaign.Eye.Near > 5.0);
	Again.Campaign.SwitchMap();
	TestTrue(TEXT("and the first one is still there"), !Again.Campaign.ShowsAtlas() && Again.Campaign.Table().Size().X == 1536.0 && Again.Campaign.Eye.Near == 1.0);
	Again.Campaign.SwitchMap();
	FCampaignWorld Moved(false);
	Moved.Campaign.AtlasFolder = Folder / TEXT("nowhere");
	TestTrue(TEXT("when its tiles are gone the first map opens"), Moved.Open() && !Moved.Campaign.ShowsAtlas());
	IFileManager::Get().Delete(*Now.File);
	IFileManager::Get().DeleteDirectory(*Folder, false, true);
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
