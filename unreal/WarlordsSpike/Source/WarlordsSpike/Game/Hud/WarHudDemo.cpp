#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Framework/Application/SlateApplication.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Campaign/WarCampaign.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Economy/WarMine.h"
#include "Game/Hero/WarItems.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarCatalog.h"
#include "Game/WarGameMode.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "HAL/IConsoleManager.h"
#include "UnrealClient.h"
#include "Widgets/SViewport.h"

#if !UE_BUILD_SHIPPING

// War.Hud drives the screen in a running game with true events of the mouse and
// the keyboard, for unreal/scripts/check_hud.sh.

namespace WarLab { void Sample(UWorld& World, const FString& File); }
namespace WarHudDemo
{
	AWarScreen* Screen(UWorld* World)
	{
		TActorIterator<AWarScreen> Found(World);
		return Found ? *Found : nullptr;
	}

	/** A base, an army, mines and an enemy around At. */
	void Scene(UWorld& World, const FVector& At)
	{
		UWarMatch& Match = *World.GetSubsystem<UWarMatch>();
		const auto Building = [&](FName Type, int32 Side, float X, float Y, float Built)
		{
			UWarBuilding* Made = World.GetSubsystem<UWarBuildings>()->SpawnBuilding(Type, Side, At + FVector(X, Y, 0.f), 0, Built >= 1.f);
			Made->Built = Built;
			Made->Hits = Made->MaxHits * Built;
			return Made;
		};
		AWarGameMode::Found(Match, 1, At, false);
		AWarGameMode::Found(Match, 2, At + FVector(-6000.f, 3000.f, 0.f), true);
		Match.Side(1)->Stock = {1000, 640, 90, 385};
		Building(TEXT("citadel"), 1, -2600.f, -600.f, 1.f);
		UWarBuilding* Armory = Building(TEXT("armory"), 1, -800.f, -2400.f, 1.f);
		Building(TEXT("foundry"), 1, 1200.f, -2400.f, 1.f);
		Building(TEXT("workshop"), 1, 2600.f, -1200.f, 0.4f);
		Building(TEXT("citadel"), 2, -6500.f, 4500.f, 1.f);
		for (const TPair<const TCHAR*, float>& Each : {TPair<const TCHAR*, float>(TEXT("dwarf-infantry"), 30.f), {TEXT("dwarf-runner"), 12.f}, {TEXT("dwarf-infantry"), 6.f}})
		{
			FWarWork Work;
			Work.What = Each.Key;
			Work.Seconds = 30.f;
			Work.Done = Armory->Queue.IsEmpty() ? 12.f : 0.f;
			Armory->Queue.Add(Work);
		}
		Armory->bHasRally = true;
		Armory->Rally = At + FVector(900.f, 200.f, 0.f);
		for (int32 Index = 0; Index < 4; ++Index)
		{
			UWarMine* Mine = World.GetSubsystem<UWarEconomy>()->SpawnMine(EWarResource(Index), 1 + Index % 3, At + FVector(1500.f + Index * 700.f, 2200.f, 0.f));
			if (Index == 0)
			{
				Mine->SetSide(1);
				Mine->Workers = 4;
			}
		}
		const TCHAR* Kinds[] = {TEXT("dwarf-infantry"), TEXT("dwarf-crossbow"), TEXT("dwarf-infantry"), TEXT("dwarf-runner")};
		for (int32 Index = 0; Index < 16; ++Index)
		{
			UWarUnit* Unit = Match.SpawnUnit(Kinds[Index % 4], 1, At + FVector(400.f + Index % 6 * 170.f, 500.f + Index / 6 * 170.f, 0.f), 135.f);
			Unit->Hurt(Index % 3 ? Index * 2.f : 0.f, nullptr);
		}
		for (int32 Index = 0; Index < 5; ++Index)
		{
			Match.SpawnUnit(TEXT("dwarf-infantry"), 2, At + FVector(-5000.f + Index * 170.f, 3500.f, 0.f), -45.f)->Hurt(20.f + Index * 10.f, nullptr);
		}
		Match.SpawnUnit(TEXT("runelord"), 1, At + FVector(2400.f, 700.f, 0.f), 135.f);
		Match.Begin();
	}

	/** The first body of a type; "mine" for any mine. */
	const UWarBody* First(UWorld& World, const FString& Type)
	{
		for (const UWarBody* Body : World.GetSubsystem<UWarMatch>()->Bodies())
		{
			if (Body->Type == *Type || (Body->IsA<UWarMine>() && Type == TEXT("mine")))
			{
				return Body;
			}
		}
		return nullptr;
	}

	/** Puts one of a type and side so many metres from where the first builder of side 1 stood at the first call: the one that is there, or a new one. */
	void Bring(UWorld& World, FName Type, int32 Side, const FVector& Off)
	{
		static TWeakObjectPtr<UWorld> Of;
		static FVector From;
		const TMap<FName, FString> Builders = {{TEXT("humans"), TEXT("peasant")}, {TEXT("orcs"), TEXT("kobold")}};
		const FString* Builder = Builders.Find(World.GetSubsystem<UWarMatch>()->Side(1)->Race);
		const UWarBody* Smith = First(World, Builder ? *Builder : TEXT("dwarven-smith"));
		if (Smith && Of != &World)
		{
			Of = &World;
			From = Smith->Place();
		}
		FVector At = From + Off * 100.f;
		FHitResult Hit;
		World.LineTraceSingleByObjectType(Hit, At + FVector(0.f, 0.f, 20000.f), At - FVector(0.f, 0.f, 20000.f), FCollisionObjectQueryParams(ECC_WorldStatic));
		At.Z = Hit.bBlockingHit ? Hit.ImpactPoint.Z : At.Z;
		UWarMatch& Match = *World.GetSubsystem<UWarMatch>();
		if (FWarCatalog::Get().Building(Type))
		{
			World.GetSubsystem<UWarBuildings>()->SpawnBuilding(Type, Side, At, 0, true);
			return;
		}
		for (UWarBody* Body : Match.Bodies())
		{
			if (Body->Type == Type && Body->GetSide() == Side && Body->IsAlive())
			{
				CastChecked<UWarUnit>(Body)->Stop();
				Body->GetOwner()->SetActorLocation(At + FVector(0.f, 0.f, Body->GetOwner()->GetSimpleCollisionHalfHeight() + 5.f), false, nullptr, ETeleportType::TeleportPhysics);
				return;
			}
		}
		Match.SpawnUnit(Type, Side, At)->Stance = EWarStance::StandGround;
	}

	void Mouse(UWorld& World, const FVector2D& At, bool bPress, bool bRelease, const FKey& Key)
	{
		FSlateApplication& Slate = FSlateApplication::Get();
		static FVector2D Last = FVector2D::ZeroVector;
		const TSharedPtr<SViewport> Viewport = World.GetGameViewport()->GetGameViewportWidget();
		const FVector2D There = FVector2D(Viewport->GetTickSpaceGeometry().GetAbsolutePosition()) + At;
		const TSet<FKey> Down = bPress && !bRelease ? TSet<FKey>{Key} : TSet<FKey>();
		const auto Event = [&](const FKey& Button) { return FPointerEvent(0, FSlateApplication::CursorPointerIndex, There, Last, Down, Button, 0.f, Slate.GetModifierKeys()); };
		Slate.SetCursorPos(There);
		Slate.ProcessMouseMoveEvent(Event(EKeys::Invalid));
		if (bPress) { Slate.ProcessMouseButtonDownEvent(nullptr, Event(Key)); }
		if (bRelease) { Slate.ProcessMouseButtonUpEvent(Event(Key)); }
		Last = There;
	}

	FVector2D Here; // the place "spot" found

	/** Where a body is seen. */
	FVector2D Pixel(UWorld& World, const UWarBody& Body)
	{
		FVector2D At = FVector2D::ZeroVector;
		Screen(&World)->Player()->ProjectWorldLocationToScreen(Body.Place(), At);
		return At;
	}

	FString Say(const AWarScreen& Now)
	{
		FString Buttons;
		for (const FWarButton& Each : Now.Buttons()) { Buttons += Each.KeyText() + TEXT(" "); }
		FString Stock;
		const AWarSide* Mine = Now.GetWorld()->GetSubsystem<UWarMatch>()->Side(1); // none on a map just opened again
		for (int32 Index = 0; Mine && Index < War::Resources; ++Index) { Stock += FString::Printf(TEXT("%s %d "), War::Name(EWarResource(Index)), Mine->Stock[EWarResource(Index)]); }
		const UWarStartMenu& Menu = Now.Start();
		const UWarCampaign& Etheria = Now.Campaign();
		const TArray<FWarProvince>& Lands = Etheria.Table().Provinces();
		const FString Atlas = Etheria.IsFighting() ? Etheria.About() : !Etheria.IsOpen() ? FString() : FString::Printf(TEXT("%s hold %d, chosen %s, near %.1f"), *Etheria.Race(),
			Etheria.Table().Realm(Etheria.Race())->Lands.Num(), Lands.IsValidIndex(Etheria.Chosen()) ? *Lands[Etheria.Chosen()].Id : TEXT("none"), Etheria.Eye.Near);
		return Stock + FString::Printf(TEXT("selected %d '%s' doing '%s' queue %d buttons %s dialog %d placing %s menu %d layouts %d layout '%s' map '%s' sheet %d radius %d ranges %d try %d camera %d size %d campaign '%s' status '%s'"), Now.Player()->Selection().Num(), *Now.Panel().Title, *Now.Panel().Doing,
			Now.Panel().Queue.Num(), *Buttons, int32(Now.Dialog()), *Now.Placing().Type.ToString(), Now.IsMenuOpen(), Menu.IsAsking() ? Menu.Layouts().Num() : 0, *Menu.Now().Name, *(Menu.IsAsking() ? Menu.MapName() : FString()), Now.IsSheetOpen(), Now.IsRadiusOn(), Now.AreRangesOn(), Now.IsTryOpen(), Now.Camera(), War::BuildPercent(), *Atlas, *Now.Status());
	}

	void Run(const TArray<FString>& Args, UWorld* World)
	{
		AWarScreen* Now = World ? Screen(World) : nullptr;
		if (!Now || Args.IsEmpty())
		{
			UE_LOG(LogWar, Error, TEXT("HUD has no screen, or War.Hud no word"));
			return;
		}
		const FString& Word = Args[0];
		const auto Number = [&](int32 Index) { return Args.IsValidIndex(Index) ? FCString::Atod(*Args[Index]) : 0.0; };
		// Places on the screen are given as on one of 1920 x 1080.
		FVector2D Wide;
		World->GetGameViewport()->GetViewportSize(Wide);
		const FVector2D Spot = FVector2D(Number(1), Number(2)) * Wide.Y / 1080.0;
		FSlateApplication& Slate = FSlateApplication::Get();
		const FKey Button = Args.Last() == TEXT("right") ? EKeys::RightMouseButton : EKeys::LeftMouseButton;
		if (Word == TEXT("scene"))
		{
			FHitResult Hit;
			const FVector At(Number(1), Number(2), 0.f);
			World->LineTraceSingleByObjectType(Hit, At + FVector(0.f, 0.f, 20000.f), At - FVector(0.f, 0.f, 20000.f), FCollisionObjectQueryParams(ECC_WorldStatic));
			Scene(*World, Hit.bBlockingHit ? FVector(Hit.ImpactPoint) : At);
			Cast<AWarCameraPawn>(Now->Player()->GetPawn())->GoTo(At);
		}
		else if (Word == TEXT("move")) { Mouse(*World, Spot, false, false, EKeys::Invalid); }
		else if (Word == TEXT("spot")) // where the building in hand can stand; then "click here"
		{
			for (int32 Index = 0; Index < 400; ++Index)
			{
				const FVector2D At = FVector2D(300.0 + Index % 25 * 50.0, 120.0 + Index / 25 * 40.0) * Wide.Y / 1080.0;
				UWarBody* Body = nullptr;
				FVector Ground;
				if (Now->Player()->Under(At, Body, Ground) && World->GetSubsystem<UWarBuildings>()->WhyNotPlace(1, Now->Placing().Type, Ground, Now->Placing().Turns).IsEmpty())
				{
					Mouse(*World, At, false, false, EKeys::Invalid);
					Here = At;
					return;
				}
			}
			UE_LOG(LogWar, Display, TEXT("HUD FAIL no spot for %s in view"), *Now->Placing().Type.ToString());
		}
		else if (Word == TEXT("click") && Args.Last() == TEXT("here")) { Mouse(*World, Here, true, true, EKeys::LeftMouseButton); }
		else if (Word == TEXT("click")) { Mouse(*World, Spot, true, true, Button); }
		else if ((Word == TEXT("tap") || Word == TEXT("hover")) && Args.Num() > 1) // a card, an order or a part of the screen by its id, wherever it is
		{
			FVector2D At;
			if (Now->Seen(FName(*Args[1]), At))
			{
				Mouse(*World, At - FVector2D(World->GetGameViewport()->GetGameViewportWidget()->GetTickSpaceGeometry().GetAbsolutePosition()), Word == TEXT("tap"), Word == TEXT("tap"), Button);
			}
			else
			{
				UE_LOG(LogWar, Display, TEXT("HUD FAIL %s is not on the screen"), *Args[1]);
			}
		}
		else if (Word == TEXT("press")) { Mouse(*World, Spot, true, false, Button); }
		else if (Word == TEXT("release")) { Mouse(*World, Spot, false, true, Button); }
		else if (Word == TEXT("on") && Args.Num() > 1 && First(*World, Args[1])) { Mouse(*World, Pixel(*World, *First(*World, Args[1])), true, true, Button); }
		else if (Word == TEXT("look") && Args.Num() > 1 && First(*World, Args[1])) { Cast<AWarCameraPawn>(Now->Player()->GetPawn())->GoTo(First(*World, Args[1])->Place()); }
		else if (Word == TEXT("bring") && Args.Num() > 4) { Bring(*World, FName(*Args[1]), int32(Number(2)), FVector(Number(3), Number(4), 0.f)); }
		else if (Word == TEXT("expect"))
		{
			const FString Wanted = FString::Join(MakeArrayView(Args).RightChop(1), TEXT(" "));
			const FString Found = Say(*Now);
			UE_LOG(LogWar, Display, TEXT("HUD %s %s%s"), Found.Contains(Wanted) ? TEXT("ok  ") : TEXT("FAIL"), *Wanted, Found.Contains(Wanted) ? TEXT("") : *(TEXT("; it is ") + Found));
		}
		else if ((Word == TEXT("keydown") || Word == TEXT("keyup")) && Args.Num() > 1)
		{
			const FKey Key(*Args[1]);
			const uint32* Code = nullptr;
			const uint32* Letter = nullptr;
			FInputKeyManager::Get().GetCodesFromKey(Key, Code, Letter);
			const FKeyEvent Event(Key, Slate.GetModifierKeys(), 0, false, Letter ? *Letter : 0, Code ? *Code : 0);
			Word == TEXT("keydown") ? Slate.ProcessKeyDownEvent(Event) : Slate.ProcessKeyUpEvent(Event);
		}
		else if (Word == TEXT("type"))
		{
			for (const TCHAR Letter : FString::Join(MakeArrayView(Args).RightChop(1), TEXT(" "))) { Slate.ProcessKeyCharEvent(FCharacterEvent(Letter, Slate.GetModifierKeys(), 0, false)); }
		}
		else if (Word == TEXT("build") && Args.Num() > 3) // a finished building of side 1, "build Type X Y"
		{
			UWarBody* Body = nullptr;
			FVector Ground;
			if (Now->Player()->Under(FVector2D(Number(2), Number(3)) * Wide.Y / 1080.0, Body, Ground)) { World->GetSubsystem<UWarBuildings>()->SpawnBuilding(*Args[1], 1, Ground, 0, true); }
		}
		else if (Word == TEXT("stock")) { World->GetSubsystem<UWarMatch>()->Side(1)->Stock = {int32(Number(1)), int32(Number(2)), int32(Number(3)), int32(Number(4))}; }
		else if (Word == TEXT("work")) // "work Side Share": what the buildings of a side make is at least so far; "work 2 1 upgrade" first asks for their next level
		{
			UWarMatch& Match = *World->GetSubsystem<UWarMatch>();
			for (UWarBody* Body : TArray<TObjectPtr<UWarBody>>(Match.Bodies()))
			{
				UWarBuilding* Building = Cast<UWarBuilding>(Body);
				if (!Building || Building->GetSide() != int32(Number(1))) { continue; }
				if (Args.Last() == TEXT("upgrade"))
				{
					FWarCommand Command;
					Command.Verb = TEXT("upgrade");
					Command.Subject = Building;
					Match.Side(Building->GetSide())->Stock = {9000, 9000, 9000, 9000};
					Match.Command(Building->GetSide(), Command);
				}
				if (!Building->Queue.IsEmpty()) { Building->Queue[0].Done = FMath::Max(Building->Queue[0].Done, Building->Queue[0].Seconds * float(Number(2))); }
			}
		}
		else if (Word == TEXT("army")) // "army 200 dwarf-crossbow"; Infantry when no type is given
		{
			const FName Type(Args.Num() > 2 ? *Args[2] : TEXT("dwarf-infantry"));
			for (int32 Index = 0; Index < int32(Number(1)); ++Index)
			{
				World->GetSubsystem<UWarMatch>()->SpawnUnit(Type, 1 + Index % 2, Now->Player()->GetPawn()->GetActorLocation() + FVector(Index % 20 * 130.f - 1300.f, Index / 20 * 130.f - 1300.f, 0.f))->Hurt(10.f + Index % 60, nullptr);
			}
			World->GetSubsystem<UWarMatch>()->End(); // a fight would cost more in one half of the measure than in the other
		}
		else if (Word == TEXT("lab") && Args.Num() == 2)
		{
			IConsoleManager::Get().ProcessUserConsoleInput(*FString::Printf(TEXT("War.Lab %s"), *Args[1]), *GLog, World);
		}
		else if (Word == TEXT("shot") && Args.Num() > 1)
		{
			if (FParse::Param(FCommandLine::Get(), TEXT("CombatLab"))) { WarLab::Sample(*World, Args[1]); }
			FScreenshotRequest::RequestScreenshot(Args[1], true, false);
		}
		else if (Word == TEXT("hide")) // to measure what the screen costs
		{
			const double From = FPlatformTime::Seconds();
			for (int32 Index = 0; Index < 100; ++Index) { Now->Refresh(); }
			UE_LOG(LogWar, Display, TEXT("HUD %.2f ms to work out what is shown, ten times a second"), (FPlatformTime::Seconds() - From) * 10.0);
			Now->bShowHUD = false;
			World->GetGameViewport()->RemoveAllViewportWidgets();
		}
		else if (Word == TEXT("chest")) // four items beside the hero of side 1
		{
			UWarMatch& Match = *World->GetSubsystem<UWarMatch>();
			if (const UWarUnit* Hero = Match.Hero(1))
			{
				TArray<FWarItem> Items;
				for (int32 Left = 4; Left > 0; --Left) { Items.Add(WarItems::Random(Match.Dice, {})); }
				World->GetSubsystem<UWarItems>()->Lay(Hero->Place() + FVector(150.f, 0.f, 0.f), MoveTemp(Items));
			}
		}
		else if (Word == TEXT("veterans")) // all units of side 1 learn so much
		{
			for (UWarBody* Body : TArray<TObjectPtr<UWarBody>>(World->GetSubsystem<UWarMatch>()->Bodies()))
			{
				if (UWarUnit* Unit = Cast<UWarUnit>(Body); Unit && Unit->GetSide() == 1 && !Unit->Has(TEXT("hero"))) { World->GetSubsystem<UWarExperience>()->Give(*Unit, int32(Number(1))); }
			}
		}
		else if (Word == TEXT("lose")) { World->GetSubsystem<UWarVictory>()->Defeat(*World->GetSubsystem<UWarMatch>()->Side(int32(Number(1)))); }
	}

	FAutoConsoleCommandWithWorldAndArgs Command(TEXT("War.Hud"), TEXT("Drives the screen of the match for a check: scene X Y, move X Y, click X Y [right], tap Id [right], hover Id, on Type [right], look Type, build Type X Y, stock Gold Metal Crystal Stone, work Side Share [upgrade], expect Words, bring Type Side X Y, chest, veterans Experience, keydown Key, keyup Key, shot File"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&Run));
}

#endif
