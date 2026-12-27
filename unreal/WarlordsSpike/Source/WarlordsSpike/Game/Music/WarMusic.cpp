#include "Game/Music/WarMusic.h"

#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/Voice/WarVoices.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarPlayerController.h"
#include "Game/WarSide.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"
#include "Sound/SoundBase.h"

namespace
{
	const FName File(TEXT("match-music"));
	const FName Menu(TEXT("menu")), Running(TEXT("match")), Victory(TEXT("victory")), Defeat(TEXT("defeat"));
	constexpr float StepBackSeconds = 0.4f; // from full to nothing, when a voice begins or ends

	TAutoConsoleVariable<float> Volume(TEXT("warlords.MusicVolume"), 1.f, TEXT("Loudness of the music, on top of content/mechanics/match-music.json; 0: none"));

	double Number(const TCHAR* Id)
	{
		return FWarCatalog::Get().Number(File, Id);
	}

	FAutoConsoleCommandWithWorldAndArgs NextNow(TEXT("warlords.NextMusic"), TEXT("Another piece of music, now (T556)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			if (UWarMusic* Music = World ? World->GetSubsystem<UWarMusic>() : nullptr) { Music->Next(); }
		}));
}

void UWarMusic::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Dice.GenerateNewSeed();
	Match = Collection.InitializeDependency<UWarMatch>();
	UWarVictory* Rule = Collection.InitializeDependency<UWarVictory>();
	if (!Rule)
	{
		return;
	}
	Rule->OnLost.AddWeakLambda(this, [this](AWarSide& Side)
	{
		if (Player.IsValid() && Side.Number == Player->Side)
		{
			Outcome = Defeat;
		}
	});
	Rule->OnWon.AddWeakLambda(this, [this](AWarSide* Side)
	{
		if (Outcome.IsNone())
		{
			Outcome = Player.IsValid() && Side && Side->Number == Player->Side ? Victory : Defeat;
		}
	});
}

bool UWarMusic::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

TStatId UWarMusic::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWarMusic, STATGROUP_Tickables);
}

void UWarMusic::Listen(AWarPlayerController& New)
{
	Player = &New;
	int32 Kept = 0;
	if (!FApp::IsUnattended() && GConfig->GetInt(TEXT("Warlords"), TEXT("Music"), Kept, GGameUserSettingsIni)) // as the player left it (AWarScreen)
	{
		Chosen = EWarMusic(FMath::Clamp(Kept, 0, int32(EWarMusic::Count) - 1));
	}
}

FName UWarMusic::Moment() const
{
	if (!Outcome.IsNone())
	{
		return Outcome;
	}
	return Match->IsRunning() && !GetWorld()->GetSubsystem<UWarStartMenu>()->IsAsking() && !GetWorld()->GetSubsystem<UWarLevelChoice>()->IsAsking() ? Running : Menu;
}

FName UWarMusic::Playing() const
{
	return bPlaying ? Last : FName();
}

float UWarMusic::Find(FName Piece, USoundBase*& Sound) const
{
	Sound = nullptr;
	if (const float* Seconds = Taught.Find(Piece))
	{
		return *Seconds;
	}
	if (!GetWorld()->GetAudioDeviceRaw())
	{
		return 0.f;
	}
	const FString Path = FString::Printf(TEXT("/Game/Warlords/Music/%s/%s.%s"), Chosen == EWarMusic::Wbc2 ? TEXT("wbc2") : TEXT("ours"), *Piece.ToString(), *Piece.ToString());
	Sound = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	static bool bTold = false;
	UE_CLOG(!Sound && !bTold, LogWar, Warning, TEXT("no %s: run scripts/ue/import_music.py. The game has no music"), *Path);
	bTold |= !Sound;
	return Sound ? Sound->GetDuration() : 0.f;
}

FName UWarMusic::Draw()
{
	const FWarTable* Tracks = FWarCatalog::Get().Table(File, TEXT("tracks"));
	if (Left.IsEmpty() && Tracks)
	{
		for (const TArray<FString>& Row : Tracks->Rows)
		{
			if (Row.Num() > 1 && FName(*Row[0]) == Now)
			{
				Left.Add(FName(*Row[1]));
			}
		}
	}
	if (Left.IsEmpty())
	{
		return FName();
	}
	int32 Index = Dice.RandRange(0, Left.Num() - 1);
	if (Left[Index] == Last && Left.Num() > 1)
	{
		Index = (Index + 1) % Left.Num();
	}
	const FName Piece = Left[Index];
	Left.RemoveAt(Index);
	return Piece;
}

void UWarMusic::Play(FName Piece)
{
	const double Time = GetWorld()->GetRealTimeSeconds();
	USoundBase* Sound = nullptr;
	const float Seconds = Piece.IsNone() ? 0.f : Find(Piece, Sound);
	if (Seconds <= 0.f)
	{
		From = Time + 5.0; // not there: another try, but not in every frame
		return;
	}
	Last = Piece;
	bPlaying = true;
	Ends = Time + Seconds;
	if (Sound)
	{
		Component = UGameplayStatics::CreateSound2D(this, Sound, FMath::Max(Loud, 0.001f), 1.f, 0.f, nullptr, false, false);
		if (Component)
		{
			Component->Play();
		}
	}
	UE_LOG(LogWar, Display, TEXT("Music: %s/%s, %s"), Chosen == EWarMusic::Wbc2 ? TEXT("wbc2") : TEXT("ours"), *Piece.ToString(), *Now.ToString());
}

void UWarMusic::Stop()
{
	const float Fade = Number(TEXT("fade"));
	if (Component)
	{
		Component->FadeOut(Fade, 0.f);
		Component = nullptr;
	}
	From = GetWorld()->GetRealTimeSeconds() + (bPlaying ? Fade : 0.f);
	bPlaying = false;
}

void UWarMusic::Choose(EWarMusic Wanted)
{
	if (Wanted == Chosen)
	{
		return;
	}
	const FName Same = Playing();
	Stop();
	Chosen = Wanted;
	if (!Same.IsNone() && Wanted != EWarMusic::None)
	{
		Play(Same);
	}
}

void UWarMusic::Next()
{
	if (Player.IsValid() && Chosen != EWarMusic::None)
	{
		Stop();
		Play(Draw());
	}
}

void UWarMusic::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (!Player.IsValid() || !Match)
	{
		return;
	}
	const double Time = GetWorld()->GetRealTimeSeconds();
	if (const FName Wanted = Moment(); Wanted != Now)
	{
		Stop();
		Now = Wanted;
		Left.Reset();
	}
	const float Full = Number(TEXT("volume")) / 100.0 * FMath::Max(Volume.GetValueOnGameThread(), 0.f);
	const float Goal = GetWorld()->GetSubsystem<UWarVoices>()->IsSpeaking() ? Full * Number(TEXT("under-voice")) / 100.0 : Full;
	const float Real = FMath::Max(FApp::GetDeltaTime(), DeltaTime); // a paused match has no time of its own
	Loud = bPlaying ? FMath::FInterpConstantTo(Loud, Goal, Real, FMath::Max(Full, Loud) / StepBackSeconds) : Goal;
	if (Component)
	{
		Component->SetVolumeMultiplier(FMath::Max(Loud, 0.001f)); // at 0 the engine would drop it
	}
	if (bPlaying && Time >= Ends)
	{
		bPlaying = false;
		Component = nullptr;
		From = Time + Number(TEXT("pause"));
	}
	if (!bPlaying && Chosen != EWarMusic::None && Time >= From)
	{
		Play(Draw());
	}
}
