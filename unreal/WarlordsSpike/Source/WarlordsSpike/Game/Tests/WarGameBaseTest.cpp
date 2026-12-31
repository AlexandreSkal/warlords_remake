#include "Dom/JsonObject.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarCatalog.h"
#include "Game/WarGameMode.h"
#include "Game/WarPlayerController.h"
#include "Game/WarStandIn.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RTSUnitClips.h"
#include "RTSUnitRenderer.h"

#if WITH_DEV_AUTOMATION_TESTS

WAR_TEST(FWarSeedTest, "Base.Seed")
bool FWarSeedTest::RunTest(const FString&)
{
	TestEqual(TEXT("the seed asked for"), UWarMatch::SeedFrom(TEXT("-game -WarSeed=42 -log")), 42);
	TestTrue(TEXT("one by chance otherwise, never below 0"), UWarMatch::SeedFrom(TEXT("-game")) >= 0);
	return true;
}

WAR_TEST(FWarCatalogTest, "Base.Catalog")
bool FWarCatalogTest::RunTest(const FString&)
{
	const FWarCatalog& Catalog = FWarCatalog::Get();
	for (const FString& Error : Catalog.Errors)
	{
		AddError(Error);
	}
	const FWarUnitType* Infantry = Catalog.Unit(TEXT("dwarf-infantry"));
	if (TestNotNull(TEXT("the Dwarf Infantry"), Infantry))
	{
		TestEqual(TEXT("hits"), Infantry->Hits, 80);
		TestEqual(TEXT("metal"), Infantry->Cost.Metal, 50);
		TestEqual(TEXT("race"), Infantry->Race, FName(TEXT("dwarves")));
		TestTrue(TEXT("tag"), Infantry->Tags.Contains(TEXT("infantry")));
	}
	const FWarBuildingType* Citadel = Catalog.Building(TEXT("citadel"));
	if (TestNotNull(TEXT("the Citadel"), Citadel))
	{
		TestTrue(TEXT("500 hits, 100 gold and 100 stone, 60 s, 8 x 8 cells"), Citadel->Hits == 500 && Citadel->Cost == FWarCost{100, 0, 0, 100}
			&& Citadel->BuildSeconds == 60.f && Citadel->Footprint == FIntPoint(8, 8));
	}
	TestEqual(TEXT("a mechanic's number"), Catalog.Number(TEXT("high-ground"), TEXT("multiplier")), 1.2);
	const FWarTable* Convert = Catalog.Table(TEXT("conversion"), TEXT("time-to-convert"));
	if (TestNotNull(TEXT("a mechanic's table"), Convert))
	{
		TestEqual(TEXT("skill 10 converts in 33 s"), Convert->At(10), 33.0);
		TestEqual(TEXT("below the table: its first row"), Convert->At(0), 80.0);
	}

	const FString Folder = FPaths::ProjectIntermediateDir() / TEXT("WarCatalogTest");
	FFileHelper::SaveStringToFile(TEXT("{ broken"), *(Folder / TEXT("balance/units/ogre.json")));
	FFileHelper::SaveStringToFile(TEXT("{\"format\":\"other\",\"version\":1}"), *(Folder / TEXT("mechanics/odd.json")));
	FWarCatalog Broken;
	Broken.Load(Folder);
	const FString All = FString::Join(Broken.Errors, TEXT("\n"));
	TestTrue(TEXT("names the broken file"), All.Contains(TEXT("ogre.json: is not valid JSON")));
	TestTrue(TEXT("names the wrong format"), All.Contains(TEXT("odd.json: expected format warlords-mechanic")));
	TestTrue(TEXT("names the empty folder"), All.Contains(TEXT("balance/buildings has no files")));
	IFileManager::Get().DeleteDirectory(*Folder, false, true);
	return true;
}

WAR_TEST(FWarHeroTest, "Base.Hero")
bool FWarHeroTest::RunTest(const FString&)
{
	const FWarCatalog& Catalog = FWarCatalog::Get();
	const FWarUnitType* Dwarf = Catalog.Unit(TEXT("dwarf-hero"));
	const FWarUnitType* Human = Catalog.Unit(TEXT("human-hero"));
	if (!TestNotNull(TEXT("the Dwarf hero"), Dwarf) || !TestNotNull(TEXT("the Human hero"), Human))
	{
		return false;
	}
	// Combat, Health, Speed, Resistance, Magery, Command, Morale, Conversion, Training, Merchant.
	const int32 OfDwarf[] = {12, 10, 8, 9, 10, 10, 9, 11, 11, 10};
	for (int32 Index = 0; Index < War::Skills; ++Index)
	{
		TestEqual(FString::Printf(TEXT("%s of the Dwarf"), War::Name(EWarSkill(Index))), Dwarf->Skill(EWarSkill(Index)), OfDwarf[Index]);
		TestEqual(FString::Printf(TEXT("%s of the Human"), War::Name(EWarSkill(Index))), Human->Skill(EWarSkill(Index)), 10);
	}
	TestTrue(TEXT("the Dwarf in battle: 300 hits, Combat 12, damage 23, Speed 8"), Dwarf->Hits == 300 && Dwarf->Combat == 12 && Dwarf->Damage == 23 && Dwarf->Speed == 8);
	const TSharedPtr<FJsonObject> Sheet = Dwarf->Raw->GetObjectField(TEXT("stats"));
	TestTrue(TEXT("his sheet says the same"), Sheet->GetIntegerField(TEXT("hits")) == Dwarf->Hits && Sheet->GetIntegerField(TEXT("combat")) == Dwarf->Combat
		&& Sheet->GetIntegerField(TEXT("damage")) == Dwarf->Damage && Sheet->GetIntegerField(TEXT("speed")) == Dwarf->Speed);
	TestTrue(TEXT("the Human: 300, 10, 20, 10"), Human->Hits == 300 && Human->Combat == 10 && Human->Damage == 20 && Human->Speed == 10);

	FWarUnitType Strong = *Dwarf;
	Strong.Attributes[int32(EWarAttribute::Str)] = 10;
	Catalog.WorkOutHero(Strong);
	TestTrue(TEXT("Strength 10: Combat 20, Health 14, Conversion 15, Training 15"), Strong.Skill(EWarSkill::Combat) == 20 && Strong.Skill(EWarSkill::Health) == 14
		&& Strong.Skill(EWarSkill::Conversion) == 15 && Strong.Skill(EWarSkill::Training) == 15 && Strong.Skill(EWarSkill::Command) == 10);
	TestTrue(TEXT("380 hits and 35 damage"), Strong.Hits == 380 && Strong.Damage == 35);
	Strong.Attributes[int32(EWarAttribute::Str)] = 36;
	Catalog.WorkOutHero(Strong);
	TestEqual(TEXT("Health 40: 20 a point up to 30, then 10"), Strong.Hits, 800);
	Strong.Attributes[int32(EWarAttribute::Str)] = 90;
	Catalog.WorkOutHero(Strong);
	TestEqual(TEXT("no skill passes 99"), Strong.Skill(EWarSkill::Combat), 99);
	return true;
}

WAR_TEST(FWarSideTest, "Base.Side")
bool FWarSideTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	AWarSide& Side = *Test.Match->Side(1);
	Side.Stock = {300, 40, 0, 0};
	TestFalse(TEXT("cannot pay with metal it lacks"), Side.Pay({100, 50, 0, 0}));
	TestEqual(TEXT("and then pays nothing"), Side.Stock.Gold, 300);
	TestTrue(TEXT("pays"), Side.Pay({100, 40, 0, 0}));
	TestTrue(TEXT("both are gone"), Side.Stock == FWarCost{200, 0, 0, 0});
	TestEqual(TEXT("income stops at the limit"), Side.Receive(EWarResource::Gold, 5000), 800);
	Side.Refund({50, 0, 0, 0});
	TestEqual(TEXT("a refund does not"), Side.Stock.Gold, 1050);
	TestEqual(TEXT("above the limit nothing comes in or is lost"), Side.Receive(EWarResource::Gold, 10), 0);
	TestEqual(TEXT("still there"), Side.Stock.Gold, 1050);
	return true;
}

WAR_TEST(FWarOrdersTest, "Base.Orders")
bool FWarOrdersTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarUnit* Unit = Test.Unit(TEXT("dark-rider"), 1, 0.f, 0.f); // no model yet, so a plain figure, which starts at once
	Test.Run(0.5f);
	FWarOrder Move;
	Move.Place = FVector(700.f, 0.f, 0.f);
	Test.Match->Order(2, {Unit}, Move, false);
	TestNull(TEXT("the enemy does not command it"), Unit->Now());

	Test.Match->Order(1, {Unit}, Move, false);
	Move.Place = FVector(700.f, 700.f, 0.f);
	Test.Match->Order(1, {Unit}, Move, true);
	TestEqual(TEXT("one order waits"), Unit->Queue().Num(), 2);
	const float First = Test.Until([&] { return Unit->Queue().Num() < 2; }, 5.f);
	TestTrue(FString::Printf(TEXT("speed 14 covers 7 m in 1 s and a little: %.2f s"), First), First > 0.9f && First < 1.6f);
	TestTrue(TEXT("then goes on"), Test.Until([&] { return !Unit->Now(); }, 5.f) > 0.f);
	TestTrue(TEXT("and is there"), FVector::Dist2D(Unit->Place(), Move.Place) < 60.f);

	Move.Place = FVector(5000.f, 700.f, 0.f);
	Test.Match->Order(1, {Unit}, Move, false);
	Test.Run(0.5f);
	Unit->Stop();
	const FVector Stopped = Unit->Place();
	Test.Run(0.5f);
	TestTrue(TEXT("stops when told"), FVector::Dist2D(Stopped, Unit->Place()) < 5.f);

	const float Whole = Unit->Speed();
	Unit->SetPace(TEXT("mud"), 0.5f);
	TestEqual(TEXT("half as fast"), Unit->Speed(), Whole * 0.5f);
	Unit->SetPace(TEXT("mud"), 1.f);
	TestEqual(TEXT("as before"), Unit->Speed(), Whole);
	Unit->AddSpeed(TEXT("song"), 2.f);
	Unit->AddSpeed(TEXT("research"), 1.f);
	TestTrue(TEXT("points of Speed add up before they become a pace"), Unit->SpeedPoints() == Unit->UnitType().Speed + 3.f && Unit->Speed() == WarPace(Unit->UnitType().Speed + 3.f));
	Unit->AddSpeed(TEXT("song"), -100.f);
	TestEqual(TEXT("never below 0"), Unit->SpeedPoints(), 0.f);
	return true;
}

WAR_TEST(FWarPaceTest, "Base.Pace")
bool FWarPaceTest::RunTest(const FString&)
{
	// WBC2 takes 600, 430 and 290 ms for a cell; ours has 2 m (T248, 34).
	TestEqual(TEXT("Speed 4"), WarPace(4.f), 200.f / 0.6f, 0.01f);
	TestEqual(TEXT("Speed 10"), WarPace(10.f), 200.f / 0.43f, 0.01f);
	TestEqual(TEXT("Speed 20"), WarPace(20.f), 200.f / 0.29f, 0.01f);
	TestEqual(TEXT("half way between 4 and 5"), WarPace(4.5f), 200.f / 0.575f, 0.01f);
	TestEqual(TEXT("no faster than 30"), WarPace(50.f), WarPace(30.f));
	for (int32 Points = 1; Points <= 30; ++Points)
	{
		TestTrue(TEXT("each point helps"), WarPace(Points) > WarPace(Points - 1));
	}
	return true;
}

WAR_TEST(FWarDeathTest, "Base.Death")
bool FWarDeathTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarUnit* Victim = Test.Unit(TEXT("griffon"), 1, 0.f, 0.f);
	UWarUnit* Killer = Test.Unit(TEXT("griffon"), 2, 300.f, 0.f);
	int32 Deaths = 0;
	UWarBody* Blamed = nullptr;
	Test.Match->OnDeath.AddLambda([&](UWarBody& Body, UWarBody* By) { Deaths += &Body == Victim; Blamed = By; });
	Victim->Hurt(100.f, Killer);
	Victim->Heal(500.f);
	TestEqual(TEXT("heals up to its hits"), Victim->Hits, 140.f);
	Victim->Hurt(100.f, Killer);
	TestTrue(TEXT("40 left"), Victim->Hits == 40.f && Deaths == 0);
	Victim->Hurt(100.f, Killer);
	Victim->Hurt(100.f, Killer);
	Victim->Heal(10.f);
	TestTrue(TEXT("dies once and stays dead"), Deaths == 1 && !Victim->IsAlive() && Blamed == Killer);
	Test.Match->Order(1, {Victim}, FWarOrder(), false);
	TestNull(TEXT("the dead take no orders"), Victim->Now());
	Test.Run(7.f);
	TestEqual(TEXT("then it is gone"), Test.Match->Bodies().Num(), 1);
	return true;
}

WAR_TEST(FWarFormationTest, "Base.Formation")
bool FWarFormationTest::RunTest(const FString&)
{
	using namespace WarFormation;
	const FWarCatalog& Catalog = FWarCatalog::Get();
	const auto Rank = [&](const TCHAR* Id) { const FWarUnitType* Type = Catalog.Unit(Id); return Type ? RankOf(*Type) : ERank::Air; };
	TestTrue(TEXT("by hand in front, shooters behind, smiths and casters last, riders on the wings, fliers apart"),
		Rank(TEXT("dwarf-infantry")) == ERank::Front && Rank(TEXT("dwarf-lord")) == ERank::Front && Rank(TEXT("dwarf-crossbow")) == ERank::Shooter
		&& Rank(TEXT("dwarven-smith")) == ERank::Rear && Rank(TEXT("runelord")) == ERank::Rear && Rank(TEXT("ballista")) == ERank::Rear
		&& Rank(TEXT("knight")) == ERank::Wing && Rank(TEXT("griffon")) == ERank::Air);

	// Machines need more room than men: 5 Infantry and 4 Ballistas.
	{
		TArray<FMember> Mixed;
		for (int32 Index = 0; Index < 9; ++Index)
		{
			Mixed.Add({FVector(0.f, Index * 50.f, 0.f), Index < 5 ? ERank::Front : ERank::Rear, 5, Index < 5 ? 42.f : 95.f});
		}
		const TArray<FVector> Stand = Block(Mixed, FVector::ForwardVector, FVector::ZeroVector, 130.f);
		double Free = MAX_dbl;
		for (int32 A = 0; A < Stand.Num(); ++A)
		{
			for (int32 B = A + 1; B < Stand.Num(); ++B) { Free = FMath::Min(Free, FVector::Dist2D(Stand[A], Stand[B]) - Mixed[A].Radius - Mixed[B].Radius); }
		}
		TestTrue(FString::Printf(TEXT("no two bodies meet: %.0f cm between them"), Free), Free >= 10.0);
		TestTrue(TEXT("a row of men alone stays as close as ever"), FMath::IsNearlyEqual(FVector::Dist2D(Stand[0], Stand[1]), 130.0, 1.0));
	}

	// A crowd standing anyhow, sent 20 m along X: 4 Infantry, the Lord, 3 Crossbows, a Smith, 2 Knights, 2 Griffons.
	const auto At = [](int32 Index) { return FVector((Index * 37) % 400, (Index * 91) % 500 - 250.f, 0.f); };
	TArray<FMember> Crowd;
	const auto Add = [&](ERank Kind, int32 Combat) { Crowd.Add({At(Crowd.Num()), Kind, Combat}); return Crowd.Num() - 1; };
	const int32 Bow1 = Add(ERank::Shooter, 3), Foot1 = Add(ERank::Front, 5), Smith = Add(ERank::Rear, 3), Rider1 = Add(ERank::Wing, 11), Foot2 = Add(ERank::Front, 5);
	const int32 Bow2 = Add(ERank::Shooter, 3), Lord = Add(ERank::Front, 16), Bird1 = Add(ERank::Air, 10), Foot3 = Add(ERank::Front, 5), Rider2 = Add(ERank::Wing, 11);
	const int32 Bow3 = Add(ERank::Shooter, 3), Foot4 = Add(ERank::Front, 5), Bird2 = Add(ERank::Air, 10);
	const FVector Centre(2000.f, 0.f, 0.f);
	const TArray<FVector> Places = Block(Crowd, FVector::ForwardVector, Centre, 130.f);
	if (!TestEqual(TEXT("a place each"), Places.Num(), Crowd.Num()))
	{
		return false;
	}
	const auto Front = [&](int32 Index) { return Places[Index].X; };
	double FootBack = MAX_dbl, BowFront = -MAX_dbl, BowBack = MAX_dbl;
	for (const int32 Foot : {Foot1, Foot2, Foot3, Foot4, Lord}) { FootBack = FMath::Min(FootBack, Front(Foot)); }
	for (const int32 Bow : {Bow1, Bow2, Bow3}) { BowFront = FMath::Max(BowFront, Front(Bow)); BowBack = FMath::Min(BowBack, Front(Bow)); }
	TestTrue(TEXT("every shooter stands behind every fighter by hand"), BowFront < FootBack - 100.0);
	TestTrue(TEXT("the smith is not ahead of a shooter"), Front(Smith) <= BowBack + 1.0);
	TestTrue(TEXT("the strongest is in the first row"), Front(Lord) >= Front(Foot1) - 1.0 && Front(Lord) >= Front(Foot4) - 1.0);

	double Left = MAX_dbl, Right = -MAX_dbl;
	for (const int32 Each : {Bow1, Bow2, Bow3, Foot1, Foot2, Foot3, Foot4, Lord, Smith}) { Left = FMath::Min(Left, Places[Each].Y); Right = FMath::Max(Right, Places[Each].Y); }
	const int32 LeftRider = Crowd[Rider1].At.Y < Crowd[Rider2].At.Y ? Rider1 : Rider2, RightRider = LeftRider == Rider1 ? Rider2 : Rider1;
	TestTrue(TEXT("a rider on each wing, the one on the left to the left"), Places[LeftRider].Y < Left - 100.0 && Places[RightRider].Y > Right + 100.0);
	TestTrue(TEXT("the wings stand level with the first row"), FMath::IsNearlyEqual(Front(Rider1), Front(Lord), 1.0) && FMath::IsNearlyEqual(Front(Rider2), Front(Lord), 1.0));

	double Nearest = MAX_dbl;
	bool bCross = false;
	for (int32 A = 0; A < Places.Num(); ++A)
	{
		for (int32 B = A + 1; B < Places.Num(); ++B)
		{
			const bool bBothFly = Crowd[A].Rank == ERank::Air && Crowd[B].Rank == ERank::Air;
			if (bBothFly || (Crowd[A].Rank != ERank::Air && Crowd[B].Rank != ERank::Air))
			{
				Nearest = FMath::Min(Nearest, FVector::Dist2D(Places[A], Places[B]));
			}
			// In one row, the order from left to right is kept.
			bCross |= FMath::IsNearlyEqual(Places[A].X, Places[B].X, 1.0) && Crowd[A].Rank == Crowd[B].Rank && Crowd[A].Combat == Crowd[B].Combat
				&& (Crowd[A].At.Y < Crowd[B].At.Y) != (Places[A].Y < Places[B].Y);
		}
	}
	TestTrue(TEXT("with room between all on the ground, and between all in the air"), Nearest >= 129.0);
	TestFalse(TEXT("no two of a row cross"), bCross);
	TestTrue(TEXT("fliers have a block of their own over the middle"), FMath::IsNearlyEqual((Places[Bird1].X + Places[Bird2].X) / 2.0, Centre.X, 1.0)
		&& FMath::IsNearlyEqual((Places[Bird1].Y + Places[Bird2].Y) / 2.0, Centre.Y, 1.0));

	const TArray<FVector> Turned = Block(Crowd, FVector(0.f, -1.f, 0.f), Centre, 130.f);
	TestTrue(TEXT("facing another way, the shooters are still behind"), Turned[Bow1].Y > Turned[Lord].Y + 100.0);

	const FVector Kept(0.f, 1.f, 0.f);
	TestTrue(TEXT("a long move turns the shape, to one of 8 directions"), Facing(FVector::ZeroVector, FVector(2000.f, 300.f, 0.f), Kept, 1000.f).Equals(FVector::ForwardVector, 0.001)
		&& Facing(FVector::ZeroVector, FVector(1500.f, -1400.f, 0.f), Kept, 1000.f).Equals(FVector(1.f, -1.f, 0.f).GetSafeNormal(), 0.001));
	TestTrue(TEXT("a short one leaves it as it faced"), Facing(FVector::ZeroVector, FVector(400.f, 0.f, 0.f), Kept, 1000.f).Equals(Kept, 0.001));
	return true;
}

WAR_TEST(FWarFormationsTest, "Base.Formations")
bool FWarFormationsTest::RunTest(const FString&)
{
	// Twelve who fight by hand, the first the strongest, six who shoot and two who do neither, facing +X.
	using namespace WarFormation;
	constexpr float Gap = 130.f;
	TArray<FMember> Army;
	for (int32 Index = 0; Index < 20; ++Index)
	{
		Army.Add({FVector(0.f, Index * 10.f, 0.f), Index < 12 ? ERank::Front : Index < 18 ? ERank::Shooter : ERank::Rear, Index == 0 ? 20 : 5, 40.f});
	}
	const auto Places = [&](EWarFormation Formation) { return Shape(Formation, Army, FVector::ForwardVector, FVector::ZeroVector, Gap); };
	const auto Box = [](const TArray<FVector>& At) { return FBox(At).GetSize(); };
	const UEnum& Names = *StaticEnum<EWarFormation>();
	for (int32 Index = 0; Index <= int32(EWarFormation::TwoFlanks); ++Index)
	{
		const TArray<FVector> At = Places(EWarFormation(Index));
		double Nearest = MAX_dbl;
		for (int32 A = 0; A < At.Num(); ++A)
		{
			for (int32 B = A + 1; B < At.Num(); ++B) { Nearest = FMath::Min(Nearest, FVector::Dist2D(At[A], At[B])); }
		}
		TestTrue(FString::Printf(TEXT("%s: a place with room for each, %.0f cm"), *Names.GetNameStringByIndex(Index), Nearest), At.Num() == 20 && Nearest > 125.0);
		TestTrue(FString::Printf(TEXT("%s: around the place"), *Names.GetNameStringByIndex(Index)), FBox(At).GetCenter().Size2D() < 150.0);
	}
	const TArray<FVector> Block = Places(EWarFormation::Block), Line = Places(EWarFormation::Line), Wide = Places(EWarFormation::WideLine), Column = Places(EWarFormation::Column),
		File = Places(EWarFormation::SingleFile), Wedge = Places(EWarFormation::Wedge), Loose = Places(EWarFormation::Skirmish), Ring = Places(EWarFormation::DefensiveCircle), Flanks = Places(EWarFormation::TwoFlanks);
	TestTrue(TEXT("a line is wider than the block, the wide line wider still"), Box(Line).Y > 1.3 * Box(Block).Y && Box(Wide).Y > 1.15 * Box(Line).Y);
	TestTrue(TEXT("the wide line has all fighters in its first row"), FMath::IsNearlyEqual(Wide[0].X, Wide[11].X, 1.0) && Wide[0].X > Wide[12].X + 100.0);
	TestTrue(TEXT("a column is deeper than wide"), Box(Column).X > 1.5 * Box(Column).Y);
	TestTrue(TEXT("a file is one behind the other, shooters behind fighters"), Box(File).Y < 1.0 && File[11].X > File[12].X && File[17].X > File[18].X);
	int32 First = 0, Level = 0;
	for (int32 Index = 1; Index < Wedge.Num(); ++Index)
	{
		First = Wedge[Index].X > Wedge[First].X ? Index : First;
	}
	for (const FVector& Each : Wedge) { Level += Each.X > Wedge[First].X - 50.0; }
	TestTrue(TEXT("the strongest alone is the point of the wedge"), First == 0 && Level == 1 && FMath::Abs(Wedge[0].Y) < 1.0);
	TestTrue(TEXT("skirmishers stand wide apart"), Box(Loose).Y > 1.6 * Box(Block).Y);
	double Inner = MAX_dbl, Outer = 0.0;
	for (int32 Index = 0; Index < Ring.Num(); ++Index)
	{
		const double Off = Ring[Index].Size2D();
		Index < 12 ? Inner = FMath::Min(Inner, Off) : Outer = FMath::Max(Outer, Off);
	}
	TestTrue(FString::Printf(TEXT("the circle keeps the others inside its fighters: %.0f and %.0f cm"), Outer, Inner), Outer + 100.0 < Inner);
	int32 OnLeft = 0;
	double Closest = MAX_dbl, Middle = 0.0;
	for (int32 Index = 0; Index < Flanks.Num(); ++Index)
	{
		OnLeft += Index < 12 && Flanks[Index].Y < 0.0;
		Index < 12 ? Closest = FMath::Min(Closest, FMath::Abs(Flanks[Index].Y)) : Middle = FMath::Max(Middle, FMath::Abs(Flanks[Index].Y));
	}
	TestTrue(FString::Printf(TEXT("two flanks of six with the shooters between them: %d, %.0f and %.0f cm"), OnLeft, Middle, Closest), OnLeft == 6 && Middle + 100.0 < Closest);
	return true;
}

WAR_TEST(FWarMusterTest, "Base.FormUp")
bool FWarMusterTest::RunTest(const FString&)
{
	// Twelve as they came out of their buildings are told to form a line, and then to attack a place 40 m away.
	FWarTestWorld Test;
	TArray<UWarUnit*> Group;
	for (int32 Index = 0; Index < 12; ++Index)
	{
		Group.Add(Test.Unit(Index % 3 ? TEXT("dwarf-infantry") : TEXT("dwarf-runner"), 1, (Index % 4) * 150.f, (Index / 4) * 150.f));
	}
	Test.Run(0.2f);
	const auto Box = [&]
	{
		FBox All(ForceInit);
		for (const UWarUnit* Each : Group) { All += Each->Place(); }
		return All;
	};
	FWarCommand Form;
	Form.Verb = TEXT("formation");
	Form.What = TEXT("WideLine");
	Form.Units.Append(Group);
	TestTrue(TEXT("a side may choose a formation"), Test.Match->Command(1, Form).IsEmpty());
	TestTrue(TEXT("each knows it"), Group[0]->Formation == EWarFormation::WideLine && Group[11]->Formation == EWarFormation::WideLine);
	Test.Run(8.f);
	const FVector Stood = Box().GetSize();
	TestTrue(FString::Printf(TEXT("they form where they stand: %.0f deep, %.0f wide"), Stood.X, Stood.Y), FMath::Max(Stood.X, Stood.Y) > 1300.0 && FMath::Min(Stood.X, Stood.Y) < 150.0);
	Form.What = TEXT("Phalanx");
	TestFalse(TEXT("there is no such one"), Test.Match->Command(1, Form).IsEmpty());

	FWarOrder Go;
	Go.Kind = EWarOrder::AttackMove;
	Go.Place = FVector(5000.f, 200.f, 0.f);
	for (UWarUnit* Each : Group) { Each->Formation = EWarFormation::Line; }
	Test.Match->Order(1, Group, Go, false);
	TestTrue(TEXT("on the way"), Test.Until([&] { return Box().GetCenter().X > 2800.0; }, 30.f) > 0.f);
	const FVector March = Box().GetSize();
	TestTrue(FString::Printf(TEXT("they march in their line, not only at its end: %.0f deep, %.0f wide"), March.X, March.Y), March.X < 400.0 && March.Y > 450.0);
	TestTrue(TEXT("and all arrive"), Test.Until([&] { return !Group.ContainsByPredicate([](const UWarUnit* Each) { return Each->Now() != nullptr; }); }, 30.f) > 0.f && Box().GetCenter().X > 4800.0);

	// An enemy in sight is no time to form up.
	UWarUnit* Foe = Test.Unit(TEXT("orc"), 2, 6500.f, 200.f);
	Go.Place = FVector(9000.f, 200.f, 0.f);
	Test.Match->Order(1, Group, Go, false);
	TestTrue(TEXT("they go for him at once"), Group[0]->Now() && !Group[0]->Now()->Muster && Foe->IsAlive());

	// Two squads on their way to two places keep them; so does one who is far ahead.
	FWarTestWorld Other;
	TArray<UWarUnit*> Two;
	for (int32 Index = 0; Index < 8; ++Index) { Two.Add(Other.Unit(TEXT("dwarf-infantry"), 1, Index * 150.f, 0.f)); }
	const TConstArrayView<UWarUnit*> West(Two.GetData(), 4), East(Two.GetData() + 4, 4);
	FWarOrder Walk;
	Walk.Place = FVector(-6000.f, 0.f, 0.f);
	Other.Match->Order(1, West, Walk, false);
	Walk.Place = FVector(6000.f, 0.f, 0.f);
	Other.Match->Order(1, East, Walk, false);
	Other.Run(0.2f);
	Form.What = TEXT("Wedge");
	Form.Units.Reset();
	Form.Units.Append(Two);
	TestTrue(TEXT("both squads take the formation"), Other.Match->Command(1, Form).IsEmpty() && Two[0]->Formation == EWarFormation::Wedge && Two[7]->Formation == EWarFormation::Wedge);
	TestTrue(TEXT("and still go where each was sent"), Two[0]->Now() && Two[7]->Now() && Two[0]->Now()->Place.X < -5000.0 && Two[7]->Now()->Place.X > 5000.0);

	FWarTestWorld Far;
	TArray<UWarUnit*> Strung;
	for (int32 Index = 0; Index < 8; ++Index) { Strung.Add(Far.Unit(TEXT("dwarf-infantry"), 1, Index == 7 ? 3000.f : Index * 150.f, 0.f)); }
	Go.Place = FVector(8000.f, 0.f, 0.f);
	Far.Match->Order(1, Strung, Go, false);
	TestTrue(TEXT("nobody turns back to form up"), Strung[7]->Now() && !Strung[7]->Now()->Muster);
	return true;
}

WAR_TEST(FWarGroupTest, "Base.Group")
bool FWarGroupTest::RunTest(const FString&)
{
	const TArray<FVector> Places = WarFormation::Spread(8, FVector::ZeroVector, FVector(1000.f, 0.f, 0.f), 130.f);
	TestEqual(TEXT("a place each"), Places.Num(), 8);
	FVector Middle = FVector::ZeroVector;
	double Nearest = MAX_dbl;
	for (int32 A = 0; A < Places.Num(); ++A)
	{
		Middle += Places[A] / Places.Num();
		for (int32 B = A + 1; B < Places.Num(); ++B)
		{
			Nearest = FMath::Min(Nearest, FVector::Dist2D(Places[A], Places[B]));
		}
	}
	TestTrue(TEXT("around the click"), Middle.Equals(FVector(1000.f, 0.f, 0.f), 1.f));
	TestTrue(TEXT("with room"), Nearest >= 129.f);

	FWarTestWorld Test;
	UWarUnit* A = Test.Unit(TEXT("griffon"), 1, 0.f, -200.f);
	UWarUnit* B = Test.Unit(TEXT("griffon"), 1, 0.f, 200.f);
	FString Said;
	Test.Match->TeachCommand(TEXT("shout"), [&](AWarSide& Side, const FWarCommand& Command) { Said = Command.What.ToString(); return Side.Number == 1 ? FString() : FString(TEXT("Not you")); });
	FWarCommand Shout;
	Shout.Verb = TEXT("shout");
	Shout.What = TEXT("hello");
	TestTrue(TEXT("a command is done"), Test.Match->Command(1, Shout).IsEmpty() && Said == TEXT("hello"));
	TestEqual(TEXT("or says why not"), Test.Match->Command(2, Shout), FString(TEXT("Not you")));
	Test.Match->Click(1, {A, B}, nullptr, FVector(1500.f, 0.f, 0.f), false);
	TestTrue(TEXT("a click on the ground moves both"), A->Doing(EWarOrder::Move) && B->Doing(EWarOrder::Move));
	Test.Run(4.f);
	TestTrue(TEXT("they stand apart"), FVector::Dist2D(A->Place(), B->Place()) > 100.f);
	return true;
}

WAR_TEST(FWarStartTest, "Base.Start")
bool FWarStartTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	AWarGameMode::Found(*Test.Match, 1, FVector(-3000.f, 0.f, 0.f), false);
	AWarGameMode::Found(*Test.Match, 2, FVector(3000.f, 0.f, 0.f), true);
	const auto Count = [&](FName Type, int32 Side)
	{
		return Test.Match->Bodies().FilterByPredicate([&](const UWarBody* Body) { return Body->Type == Type && Body->GetSide() == Side; }).Num();
	};
	for (const int32 Side : {1, 2})
	{
		TestEqual(TEXT("a hero"), Count(TEXT("dwarf-hero"), Side), 1);
		TestEqual(TEXT("a builder"), Count(TEXT("dwarven-smith"), Side), 1);
		TestTrue(TEXT("300 of each"), Test.Match->Side(Side)->Stock == FWarCost{300, 300, 300, 300});
	}
	TestTrue(TEXT("the second is the computer"), Test.Match->Side(2)->bComputer && !Test.Match->Side(1)->bComputer);

	TestFalse(TEXT("two sides, two cloths"), Test.Match->Side(1)->Cloth.Equals(Test.Match->Side(2)->Cloth, 0.02f));
	TestTrue(TEXT("the second wears red"), Test.Match->Side(2)->Cloth.R > 2.f * Test.Match->Side(2)->Cloth.B);
	int32 Dressed = 0;
	for (const UWarBody* Body : Test.Match->Bodies())
	{
		const UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (const URTSUnitClips* Clips = Unit ? Unit->Clips() : nullptr)
		{
			++Dressed;
			TestTrue(TEXT("a unit wears the cloth of its side"), Clips->GetCloth().Equals(Test.Match->Side(Unit->GetSide())->Cloth));
		}
	}
	TestEqual(TEXT("heroes and builders have cloth to dye"), Dressed, 4);

	AWarPlayerController* Player = Test.World->SpawnActor<AWarPlayerController>();
	TArray<UWarBody*> All(Test.Match->Bodies());
	Player->Select(All);
	TestEqual(TEXT("commands only its own"), Player->SelectedUnits().Num(), 2);
	int32 News = 0;
	Player->OnSelection.AddLambda([&] { ++News; });
	Player->SelectedUnits()[0]->Hurt(10000.f, nullptr);
	TestEqual(TEXT("the dead obey nobody"), Player->SelectedUnits().Num(), 1);

	bool bEnded = false;
	Player->SetMode({[](UWarBody*, const FVector&, bool) { return true; }, nullptr, [&] { bEnded = true; }});
	TestTrue(TEXT("a mode is on"), Player->HasMode());
	Player->SetMode({});
	TestTrue(TEXT("another one ends it"), bEnded && !Player->HasMode());

	AWarCameraPawn* Eye = Test.World->SpawnActor<AWarCameraPawn>();
	Eye->GoTo(FVector(99999.f, 0.f, 0.f));
	TestEqual(TEXT("the camera stays on the map"), float(Eye->GetActorLocation().X), Eye->Bounds);
	const float Width = Eye->Width();
	Eye->Zoom(1.f);
	TestTrue(TEXT("the wheel brings it closer"), Eye->Width() < Width);
	Eye->Zoom(-100.f);
	TestTrue(TEXT("but not out of the world"), Eye->Width() <= 9000.f);
	return true;
}

/** The arena and the console commands make their sides without the game mode. */
WAR_TEST(FWarColoursTest, "Base.Colours")
bool FWarColoursTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const AWarSide* Blue = Test.Match->Side(1);
	const AWarSide* Red = Test.Match->Side(2);
	TestTrue(TEXT("the first side is blue"), Blue->Colour.B > 2.f * Blue->Colour.R && Blue->Cloth.B > Blue->Cloth.R);
	TestTrue(TEXT("the second is red"), Red->Colour.R > 2.f * Red->Colour.B && Red->Cloth.R > 2.f * Red->Cloth.B);
	for (const TCHAR* Type : {TEXT("dwarf-infantry"), TEXT("dwarf-crossbow"), TEXT("dwarf-runner"), TEXT("dwarf-lord"), TEXT("dwarven-smith"), TEXT("runelord"), TEXT("dwarf-hero")})
	{
		const UWarUnit* Unit = Test.Unit(Type, 2, 0.f, 0.f);
		const URTSUnitClips* Clips = Unit ? Unit->Clips() : nullptr;
		TestTrue(FString::Printf(TEXT("%s of the second side wears red"), Type), Clips && Clips->GetCloth().Equals(Red->Cloth) && Clips->GetCloth().R > 2.f * Clips->GetCloth().B);
	}
	UClass* Hero = WarStandIn::UnitClass(TEXT("dwarf-hero"));
	TestEqual(TEXT("the Dwarf Hero has a body of his own"), Hero ? Hero->GetName() : FString(), FString(TEXT("BP_DwarfHeroUnit_C")));
	return true;
}

/** The bodies a player can choose for his hero (content/art/<race>/style.json) are looks only. */
WAR_TEST(FWarHeroBodyTest, "Base.HeroBody")
bool FWarHeroBodyTest::RunTest(const FString&)
{
	TestEqual(TEXT("a body by its name"), WarStandIn::HeroBody(TEXT("dwarves"), TEXT("axe-woman")), FName(TEXT("dwarf-hero-axe-woman")));
	AddExpectedError(TEXT("no body 'giant'"), EAutomationExpectedErrorFlags::Contains, 2);
	TestEqual(TEXT("an unknown one"), WarStandIn::HeroBody(TEXT("dwarves"), TEXT("giant")), FName());

	FWarTestWorld Test;
	const FName Type(TEXT("dwarf-hero"));
	FWarHero Learned;
	const UWarUnit* Plain = Test.Match->SpawnUnit(Type, 1, FVector::ZeroVector, 0.f, &Learned);
	const URTSUnitRenderer* Renderer = Test.World->GetSubsystem<URTSUnitRenderer>();
	const TPair<FName, FString> Bodies[] = {{TEXT("axe-woman"), TEXT("BP_AxeWomanUnit_C")}, {TEXT("rune-elder"), TEXT("BP_RuneElderUnit_C")}};
	float Along = 0.f;
	for (const TPair<FName, FString>& Body : Bodies)
	{
		Learned.Body = Body.Key;
		const UWarUnit* Other = Test.Match->SpawnUnit(Type, 2, FVector(Along += 3000.f, 0.f, 0.f), 0.f, &Learned);
		TestEqual(TEXT("or the chosen one"), Other->GetOwner()->GetClass()->GetName(), Body.Value);
		TestTrue(TEXT("and is the same unit"), Other->Type == Type && Other->UnitType().Combat == Plain->UnitType().Combat && Other->UnitType().Speed == Plain->UnitType().Speed);
		const ACharacter* Actor = Cast<ACharacter>(Other->GetOwner());
		int32 Pieces = 0;
		Actor->ForEachComponent<USkeletalMeshComponent>(false, [&](const USkeletalMeshComponent* Piece)
		{
			++Pieces;
			TestTrue(TEXT("a piece on the skeleton of the body"), Piece->GetSkeletalMeshAsset() && Piece->GetSkeletalMeshAsset()->GetSkeleton() == Actor->GetMesh()->GetSkeletalMeshAsset()->GetSkeleton());
			TestEqual(TEXT("drawn with the army"), Renderer->Num(Piece->GetSkeletalMeshAsset()), 1);
		});
		TestEqual(TEXT("the weapon is a piece of its own"), Pieces, 2);
		TestTrue(TEXT("with all the clips of a hero"), Other->Clips() && Other->Clips()->Convert && Other->Clips()->Attack && Other->Clips()->Death);
	}
	UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
	Heroes.Open(1, Type, FString());
	Heroes.Wear(TEXT("axe-woman"));
	Heroes.Forget();
	TestEqual(TEXT("the body of the player's hero, also when he starts anew"), Heroes.Own()->Body, FName(TEXT("axe-woman")));

	Learned.Body = TEXT("giant");
	TestEqual(TEXT("without such a body he has his own"), Test.Match->SpawnUnit(Type, 1, FVector(-3000.f, 0.f, 0.f), 0.f, &Learned)->GetOwner()->GetClass()->GetName(), FString(TEXT("BP_DwarfHeroUnit_C")));
	return true;
}

#endif
