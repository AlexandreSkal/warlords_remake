// The panel of the sounds (T584): SWarScreen::SoundPanel.
#include "Game/Hud/SWarScreen.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Hud/WarScreenArt.h"
#include "Brushes/SlateColorBrush.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"

namespace
{
	constexpr int32 Step = 5;

	using FArt = FWarScreenArt;

	/** That of the engine has a handle too small to grasp. */
	const FSliderStyle& Look()
	{
		static const FSliderStyle Made = []
		{
			const FSlateRoundedBoxBrush Handle(FLinearColor::White, 9.f, FVector2f(18.f, 18.f));
			const FSlateColorBrush Bar(FLinearColor::White);
			return FSliderStyle(FCoreStyle::Get().GetWidgetStyle<FSliderStyle>(TEXT("Slider")))
				.SetNormalBarImage(Bar).SetHoveredBarImage(Bar).SetBarThickness(4.f).SetNormalThumbImage(Handle).SetHoveredThumbImage(Handle);
		}();
		return Made;
	}
}

TSharedRef<SWidget> SWarScreen::SoundPanel()
{
	const auto Button = [this](FWords Text, TFunction<void()> Do, FShown Lit = nullptr) { return SNew(SBox).HeightOverride(40.f)[PlainButton(MoveTemp(Text), 18.f, MoveTemp(Do), MoveTemp(Lit))]; };
	const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
	for (int32 Index = 0; Index < int32(EWarVolume::Count); ++Index)
	{
		const EWarVolume Kind = EWarVolume(Index);
		const auto Colour = [this, Kind] { return Screen->SoundRow() == Kind ? FArt::Gold : FArt::Pale; }; // the arrow keys move this one
		const auto Change = [this, Kind](int32 By)
		{
			Screen->SetVolume(Kind, War::Volume(Kind) + By);
			Screen->HearVolume(Kind);
		};
		Rows->AddSlot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot()[Words([this, Kind] { return FString(Screen->SoundRow() == Kind ? TEXT("> ") : TEXT("")) + War::Name(Kind); }, 18.f, Colour)]
			+ SHorizontalBox::Slot().AutoWidth()[Words([Kind] { return War::Volume(Kind) ? FString::FromInt(War::Volume(Kind)) : FString(TEXT("off")); }, 18.f, Colour)]
		];
		Rows->AddSlot().AutoHeight().Padding(0.f, 2.f, 0.f, 12.f)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(44.f)[Button([] { return FString(TEXT("-")); }, [Change] { Change(-Step); })]]
			+ SHorizontalBox::Slot().VAlign(VAlign_Center).Padding(10.f, 0.f)
			[
				SNew(SBox).HeightOverride(30.f)
				[
					SNew(SSlider)
					.Style(&Look())
					.IsFocusable(false) // the keyboard stays with the game
					.SliderBarColor(FArt::Dim.CopyWithNewOpacity(0.45f))
					.SliderHandleColor(FArt::Gold)
					.Value_Lambda([Kind] { return War::Volume(Kind) / 100.f; })
					.OnValueChanged_Lambda([this, Kind](float Value) { Screen->SetVolume(Kind, FMath::RoundToInt32(Value * 100.f / Step) * Step); })
					.OnMouseCaptureEnd_Lambda([this, Kind] { Screen->HearVolume(Kind); })
				]
			]
			+ SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(44.f)[Button([] { return FString(TEXT("+")); }, [Change] { Change(Step); })]]
		];
	}
	const TSharedRef<SHorizontalBox> Sounds = SNew(SHorizontalBox), Tunes = SNew(SHorizontalBox);
	for (const TPair<EWarWeatherSound, const TCHAR*>& Each : {TPair<EWarWeatherSound, const TCHAR*>(EWarWeatherSound::Ours, TEXT("Ours")), {EWarWeatherSound::Wbc2, TEXT("WBC2")}, {EWarWeatherSound::None, TEXT("Off")}})
	{
		Sounds->AddSlot().Padding(2.f, 0.f)[Button([Each] { return FString(Each.Value); }, [this, Each] { Screen->SetWeatherSound(Each.Key); }, [this, Each] { return Screen->Weather().Sound() == Each.Key; })];
	}
	for (const TPair<bool, const TCHAR*>& Each : {TPair<bool, const TCHAR*>(true, TEXT("On")), {false, TEXT("Off")}})
	{
		Tunes->AddSlot().Padding(2.f, 0.f)[Button([Each] { return FString(Each.Value); }, [this, Each] { Screen->SetMusic(Each.Key); }, [this, Each] { return Screen->Music().IsOn() == Each.Key; })];
	}
	const auto Tune = [this]
	{
		const FName Piece = Screen->Music().Playing();
		return Piece.IsNone() ? FString(TEXT("Next piece (F2)")) : FString::Printf(TEXT("Next piece (F2), now %s"), *Piece.ToString());
	};
	return ShownWhen([this] { return Screen->IsSoundOpen(); },
		SNew(SBox).WidthOverride(400.f)
		[
			Framed(TEXT("menu"), 24.f,
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 0.f, 0.f, 10.f)[Words(TEXT("Sound"), 30.f, FArt::Gold)]
				+ SVerticalBox::Slot().AutoHeight()[Rows]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 14.f)[Button([] { return FString(TEXT("As the game comes (0)")); }, [this] { Screen->ResetVolumes(); })]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Music (F3)"), 17.f, FArt::Dim)]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Tunes]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 14.f)[Button(Tune, [this] { Screen->Music().Next(); })]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Rain and thunder (F4)"), 17.f, FArt::Dim)]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 14.f)[Sounds]
				+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Close (F9)")); }, [this] { Screen->OpenSound(false); })])
		]);
}
