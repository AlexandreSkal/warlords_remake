#include "Game/Arena/WarArenaMode.h"

#include "DrawDebugHelpers.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Game/Arena/WarArena.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarRules.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarMatch.h"
#include "Game/WarPlayerController.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "HAL/IConsoleManager.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	using FArt = FWarScreenArt;

	AWarPlayerController* PlayerIn(const UWorld& World)
	{
		return Cast<AWarPlayerController>(World.GetFirstPlayerController());
	}

	void Circle(const UWorld& World, const FVector& At, float Radius, const FColor& Colour)
	{
		DrawDebugCircle(&World, At, Radius, 96, Colour, false, -1.f, 0, 6.f, FVector::XAxisVector, FVector::YAxisVector, false);
	}
}

AWarArenaMode::AWarArenaMode()
{
	PrimaryActorTick.bCanEverTick = true;
	DefaultPawnClass = AWarCameraPawn::StaticClass();
	PlayerControllerClass = AWarPlayerController::StaticClass();
	HUDClass = AWarScreen::StaticClass();
}

void AWarArenaMode::StartPlay()
{
	Super::StartPlay();
	UWarMatch* Match = GetWorld()->GetSubsystem<UWarMatch>();
	Match->AddSide(1);
	Match->AddSide(2)->Colour = FLinearColor(0.7f, 0.04f, 0.03f);
	GetWorld()->GetSubsystem<UWarArena>()->SetUp(0);
	AWarPlayerController* Player = PlayerIn(*GetWorld());
	if (AWarCameraPawn* Eye = Player ? Cast<AWarCameraPawn>(Player->GetPawn()) : nullptr)
	{
		Eye->GoTo(FVector::ZeroVector);
		Eye->Zoom(-7.f); // the whole field
	}
	if (UGameViewportClient* Viewport = GetWorld()->GetGameViewport())
	{
		Shown = Panel();
		Viewport->AddViewportWidgetContent(Shown.ToSharedRef(), 6);
	}
}

void AWarArenaMode::EndPlay(const EEndPlayReason::Type Reason)
{
	UGameViewportClient* Viewport = GetWorld()->GetGameViewport();
	if (Viewport && Shown)
	{
		Viewport->RemoveViewportWidgetContent(Shown.ToSharedRef());
	}
	Shown.Reset();
	Super::EndPlay(Reason);
}

void AWarArenaMode::ChangeSide()
{
	if (AWarPlayerController* Player = PlayerIn(*GetWorld()))
	{
		Player->Select({});
		Player->Side = 3 - Player->Side;
	}
}

void AWarArenaMode::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const AWarPlayerController* Player = PlayerIn(*GetWorld());
	if (!bCircles || !Player)
	{
		return;
	}
	const UWarCombat& Combat = *GetWorld()->GetSubsystem<UWarCombat>();
	TSet<FName> Drawn; // one of each type: more hide the field
	for (const TWeakObjectPtr<UWarBody>& Each : Player->Selection())
	{
		if (!Each.IsValid() || !Each->IsAlive() || Drawn.Contains(Each->Type))
		{
			continue;
		}
		Drawn.Add(Each->Type);
		const FWarFighter Self = Combat.Fighter(*Each);
		const float Own = Self.bBuilding ? 0.f : Each->Radius();
		FVector At = Each->Place();
		At.Z = UWarCombat::GroundOf(*Each) + 15.f;
		if (Self.Range > 0)
		{
			Circle(*GetWorld(), At, WarRules::Reach(Self, Self) + Own, FColor(255, 90, 30));
			if (const float Least = WarRules::LeastReach(Self); Least > 0.f)
			{
				Circle(*GetWorld(), At, Least + Own, FColor(150, 40, 20));
			}
		}
		Circle(*GetWorld(), At, UWarCombat::SightOf(*Each) + Own, FColor(90, 170, 255));
	}
}

FString AWarArenaMode::Say(int32 Side) const
{
	const FWarStanding Now = GetWorld()->GetSubsystem<UWarArena>()->Standing(Side);
	return FString::Printf(TEXT("%s: %d of %d, %.0f%% of %.0f"), Side == 1 ? TEXT("Blue") : TEXT("Red"), Now.Left, Now.Had, Now.Share() * 100.f, Now.Cost);
}

TSharedRef<SWidget> AWarArenaMode::Panel()
{
	Style = MakeShared<FButtonStyle>(FCoreStyle::Get().GetWidgetStyle<FButtonStyle>(TEXT("Button")));
	const auto Words = [](TFunction<FString()> Text, float Pixels, TFunction<FLinearColor()> Colour)
	{
		return SNew(STextBlock).Visibility(EVisibility::HitTestInvisible).Font(FArt::Font(Pixels)).AutoWrapText(true)
			.ColorAndOpacity_Lambda([Colour] { return FSlateColor(Colour()); })
			.Text_Lambda([Text] { return FText::FromString(Text()); });
	};
	const auto Button = [&](TFunction<FString()> Text, TFunction<void()> Do, TFunction<bool()> Lit)
	{
		return SNew(SButton).ButtonStyle(Style.Get()).IsFocusable(false) // the keyboard stays with the game
			.ButtonColorAndOpacity(FLinearColor(0.12f, 0.08f, 0.05f)).ContentPadding(FMargin(8.f, 4.f))
			.OnClicked_Lambda([Do] { Do(); return FReply::Handled(); })
			[Words(Text, 17.f, [Lit] { return Lit() ? FArt::Gold : FArt::Pale; })];
	};
	const auto Plain = [](const TCHAR* Text) { return [Text] { return FString(Text); }; };
	const auto Never = [] { return false; };
	const auto Pale = [] { return FArt::Pale; };
	const TWeakObjectPtr<UWarArena> Arena = GetWorld()->GetSubsystem<UWarArena>();
	const TWeakObjectPtr<AWarArenaMode> Self = this;

	const TSharedRef<SVerticalBox> List = SNew(SVerticalBox);
	const auto Add = [&](const TSharedRef<SWidget>& Each, float Above = 2.f) { List->AddSlot().AutoHeight().Padding(0.f, Above, 0.f, 0.f)[Each]; };
	Add(Words(Plain(TEXT("Battles")), 22.f, [] { return FArt::Gold; }));
	for (int32 Index = 0; Index < UWarArena::Battles().Num(); ++Index)
	{
		Add(Button([Index] { return UWarArena::Battles()[Index].Name; }, [=] { if (Arena.IsValid()) { Arena->SetUp(Index); } }, [=] { return Arena.IsValid() && Arena->Now() == Index; }));
	}
	Add(Button(Plain(TEXT("FIGHT: both sides")), [=] { if (Arena.IsValid()) { Arena->Fight(); } }, [] { return true; }), 14.f);
	Add(Button(Plain(TEXT("Fight: only the enemy, I lead mine")), [=]
	{
		const AWarPlayerController* Player = Self.IsValid() ? PlayerIn(*Self->GetWorld()) : nullptr;
		if (Arena.IsValid() && Player) { Arena->Fight(3 - Player->Side); }
	}, Never));
	Add(Button(Plain(TEXT("Set it up again")), [=] { if (Arena.IsValid()) { Arena->SetUp(Arena->Now()); } }, Never));
	Add(Button([=]
	{
		const AWarPlayerController* Player = Self.IsValid() ? PlayerIn(*Self->GetWorld()) : nullptr;
		return FString::Printf(TEXT("I lead %s (change)"), Player && Player->Side == 2 ? TEXT("Red") : TEXT("Blue"));
	}, [=] { if (Self.IsValid()) { Self->ChangeSide(); } }, Never));
	Add(Button(Plain(TEXT("Circles: red range, blue sight")), [=] { if (Self.IsValid()) { Self->bCircles = !Self->bCircles; } }, [=] { return Self.IsValid() && Self->bCircles; }));

	for (const int32 Side : {1, 2})
	{
		Add(Words([=] { return Self.IsValid() ? Self->Say(Side) : FString(); }, 18.f, [Side] { return Side == 1 ? FLinearColor(0.35f, 0.6f, 1.f) : FLinearColor(1.f, 0.35f, 0.25f); }), Side == 1 ? 14.f : 2.f);
	}
	Add(Words([=]
	{
		if (!Arena.IsValid() || !Arena->IsFighting()) { return FString(TEXT("Ready")); }
		const FString Time = FString::Printf(TEXT("%.0f s"), Arena->Took());
		return !Arena->IsOver() ? Time : (Arena->Winner() == 0 ? TEXT("Nobody won, ") : Arena->Winner() == 1 ? TEXT("Blue won, ") : TEXT("Red won, ")) + Time;
	}, 20.f, [] { return FArt::Gold; }));
	Add(Words([=]
	{
		return Arena.IsValid() ? FString::Printf(TEXT("So far: Blue %d, Red %d, nobody %d"), Arena->Count(Arena->Now(), 1), Arena->Count(Arena->Now(), 2), Arena->Count(Arena->Now(), 0)) : FString();
	}, 16.f, Pale));

	const auto Stop = [](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); };
	return SNew(SBox).HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(FMargin(0.f, 60.f, 8.f, 0.f)).Visibility(EVisibility::SelfHitTestInvisible)
	[
		SNew(SBox).WidthOverride(330.f)
		[
			SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"))).BorderBackgroundColor(FLinearColor(0.02f, 0.012f, 0.008f, 0.85f)).Padding(10.f)
			.OnMouseButtonDown_Lambda(Stop).OnMouseDoubleClick_Lambda(Stop)
			[List]
		]
	];
}

/** For the checks: warlords.Arena <battle>; fight; or say. */
static FAutoConsoleCommandWithWorldAndArgs ArenaCommand(TEXT("warlords.Arena"), TEXT("Test battles: <id> sets one up, fight begins it, say logs how it stands"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	UWarArena* Arena = World ? World->GetSubsystem<UWarArena>() : nullptr;
	if (!Arena || Args.IsEmpty())
	{
		return;
	}
	if (Args[0] == TEXT("fight")) { Arena->Fight(); }
	else if (Args[0] == TEXT("say"))
	{
		UE_LOG(LogWar, Display, TEXT("ARENA %s fighting %d over %d winner %d, %.1f s, left %d and %d"), Arena->Now() == INDEX_NONE ? TEXT("none") : *UWarArena::Battles()[Arena->Now()].Id.ToString(),
			Arena->IsFighting(), Arena->IsOver(), Arena->Winner(), Arena->Took(), Arena->Standing(1).Left, Arena->Standing(2).Left);
	}
	else { Arena->SetUp(UWarArena::Find(FName(*Args[0]))); }
}));
