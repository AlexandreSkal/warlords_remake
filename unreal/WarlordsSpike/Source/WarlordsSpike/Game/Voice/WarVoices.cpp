#include "Game/Voice/WarVoices.h"

#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarPlayerController.h"
#include "Game/WarUnit.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

namespace
{
	const FName File(TEXT("unit-voice"));
	const TCHAR* const Folder = TEXT("/Game/Warlords/Voices");
	const TCHAR* const Kinds[] = {TEXT("deathblow"), TEXT("ready"), TEXT("conversion"), TEXT("select"), TEXT("order")}; // by EWarVoice
	constexpr int32 MostLines = 4;
	constexpr float CutSeconds = 0.05f; // a hard stop would click

	TAutoConsoleVariable<float> Volume(TEXT("warlords.VoiceVolume"), 1.f, TEXT("Loudness of the unit voices, on top of content/mechanics/unit-voice.json; 0: none"));

	/** An answer to the player cuts what is less urgent; all else waits. */
	bool Cuts(EWarVoice New, EWarVoice Old)
	{
		return New >= EWarVoice::Select && New > Old;
	}
}

void UWarVoices::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Dice.GenerateNewSeed();
	Match = Collection.InitializeDependency<UWarMatch>();
	if (!Match)
	{
		return;
	}
	Match->OnAdded.AddWeakLambda(this, [this](UWarBody& Body)
	{
		// Those a match starts with do not report.
		const UWarUnit* Unit = Match->IsRunning() && IsOwn(Body) ? Cast<UWarUnit>(&Body) : nullptr;
		if (Unit)
		{
			Say(*Unit, EWarVoice::Ready);
		}
	});
	Match->OnDeath.AddWeakLambda(this, [this](UWarBody& Killed, UWarBody* By)
	{
		const UWarUnit* Killer = By && By->IsAlive() && IsOwn(*By) && Killed.IsEnemyOf(*By) && Killed.IsA<UWarUnit>() ? Cast<UWarUnit>(By) : nullptr;
		if (Killer)
		{
			Say(*Killer, EWarVoice::Deathblow);
		}
	});
	Match->OnSideChanged.AddWeakLambda(this, [this](UWarBody& Body, int32)
	{
		const UWarUnit* Hero = IsOwn(Body) ? Match->Hero(Body.GetSide()) : nullptr;
		if (Hero && Hero->Doing(EWarOrder::Convert) && Hero->Now()->Target == &Body)
		{
			Say(*Hero, EWarVoice::Conversion);
		}
	});
}

bool UWarVoices::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

bool UWarVoices::IsOwn(const UWarBody& Body) const
{
	return Player.IsValid() && Body.GetSide() == Player->Side;
}

void UWarVoices::Listen(AWarPlayerController& New)
{
	Player = &New;
	const auto Answer = [this](const TArray<UWarUnit*>& Units, EWarVoice Kind)
	{
		if (const UWarUnit* Unit = Speaker(Units))
		{
			Say(*Unit, Kind);
		}
	};
	New.OnPicked.AddWeakLambda(this, [this, Answer] { Answer(Player->SelectedUnits(), EWarVoice::Select); });
	New.OnOrdered.AddWeakLambda(this, [this, Answer](const FWarOrder&) { Answer(Player->SelectedUnits(), EWarVoice::Order); });
	New.OnAsked.AddWeakLambda(this, [Answer](const FWarCommand& Asked)
	{
		// The other commands are for buildings, or done at once.
		if (Asked.Verb == TEXT("place"))
		{
			TArray<UWarUnit*> Builders;
			for (UWarBody* Each : Asked.Units)
			{
				if (UWarUnit* Unit = Cast<UWarUnit>(Each))
				{
					Builders.Add(Unit);
				}
			}
			Answer(Builders, EWarVoice::Order);
		}
	});
}

const UWarUnit* UWarVoices::Speaker(TConstArrayView<UWarUnit*> Units)
{
	static const FName Hero(TEXT("hero"));
	TMap<FName, int32> Count;
	const UWarUnit* Best = nullptr;
	for (const UWarUnit* Unit : Units)
	{
		if (VoiceOf(Unit->Type).Lines[int32(EWarVoice::Select)].IsEmpty())
		{
			continue;
		}
		if (Unit->Has(Hero))
		{
			return Unit;
		}
		const int32 Alike = ++Count.FindOrAdd(Unit->Type);
		if (!Best || Alike > Count[Best->Type])
		{
			Best = Unit;
		}
	}
	return Best;
}

bool UWarVoices::Say(const UWarUnit& Unit, EWarVoice Kind)
{
	const FWarCatalog& Catalog = FWarCatalog::Get();
	const double Time = GetWorld()->GetRealTimeSeconds();
	const bool bPlaying = Time < Ends;
	const double Rest = Catalog.Number(File, Kind == EWarVoice::Deathblow ? TEXT("deathblow-rest") : TEXT("pause"));
	if (bPlaying ? !Cuts(Kind, Now) : Time < Ends + Rest && !Cuts(Kind, Now))
	{
		return false;
	}
	FVoice& Voice = VoiceOf(Unit.Type);
	const TArray<FLine>& Lines = Voice.Lines[int32(Kind)];
	if (Lines.IsEmpty())
	{
		return false;
	}
	int32& Last = Voice.Last[int32(Kind)];
	Last = Draw(Lines.Num(), Last);
	const FLine& Line = Lines[Last];
	if (UAudioComponent* Old = Playing.Get())
	{
		Old->FadeOut(CutSeconds, 0.f);
	}
	Playing = nullptr;
	const float Loud = Catalog.Number(File, TEXT("volume")) / 100.0 * Volume.GetValueOnGameThread();
	if (Line.Sound && Loud > 0.f)
	{
		Playing = UGameplayStatics::SpawnSound2D(this, Line.Sound, Loud);
	}
	Now = Kind;
	Ends = Time + Line.Seconds;
	UE_LOG(LogWar, Verbose, TEXT("Voice of %s: %s"), *Unit.Type.ToString(), *Line.Name.ToString());
	OnSaid.Broadcast(VoiceName(Unit.Type), Line.Name);
	return true;
}

int32 UWarVoices::Draw(int32 Lines, int32 Last)
{
	const FWarTable* Table = FWarCatalog::Get().Table(File, TEXT("weights"));
	double Weights[MostLines] = {};
	double All = 0.0;
	for (int32 Index = 0; Index < Lines; ++Index)
	{
		Weights[Index] = Index == Last && Lines > 1 ? 0.0 : Table ? Table->At(double(Lines), Index + 1) : 1.0;
		All += Weights[Index];
	}
	double Left = Dice.FRand() * All;
	int32 Drawn = 0;
	for (int32 Index = 0; Index < Lines; ++Index)
	{
		if (Weights[Index] > 0.0)
		{
			Drawn = Index;
			if (Left < Weights[Index])
			{
				break;
			}
			Left -= Weights[Index];
		}
	}
	return Drawn;
}

FName UWarVoices::VoiceName(FName Type)
{
	if (const FWarTable* Borrowed = FWarCatalog::Get().Table(File, TEXT("borrowed")))
	{
		for (const TArray<FString>& Row : Borrowed->Rows)
		{
			if (Row.Num() > 1 && Type == FName(*Row[0]))
			{
				return FName(*Row[1]);
			}
		}
	}
	return Type;
}

UWarVoices::FVoice& UWarVoices::VoiceOf(FName Type)
{
	const FName Name = VoiceName(Type);
	if (FVoice* Known = Voices.Find(Name))
	{
		return *Known;
	}
	FVoice& Made = Voices.Add(Name);
	for (int32 Kind = 0; Kind < UE_ARRAY_COUNT(Kinds); ++Kind)
	{
		const bool bNumbered = Kind >= int32(EWarVoice::Select);
		for (int32 Number = 1; Number <= (bNumbered ? MostLines : 1); ++Number)
		{
			const FString Line = bNumbered ? FString::Printf(TEXT("%s-%d"), Kinds[Kind], Number) : Kinds[Kind];
			const FString Path = FString::Printf(TEXT("%s/%s/%s.%s"), Folder, *Name.ToString(), *Line, *Line);
			if (USoundBase* Sound = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet))
			{
				Kept.Add(Sound);
				Made.Lines[Kind].Add({FName(*Line), Sound->GetDuration(), Sound});
			}
		}
	}
	return Made;
}

void UWarVoices::Teach(FName Voice, FName Line, float Seconds)
{
	const FString Name = Line.ToString();
	for (int32 Kind = 0; Kind < UE_ARRAY_COUNT(Kinds); ++Kind)
	{
		if (Name.StartsWith(Kinds[Kind]))
		{
			TArray<FLine>& Lines = Voices.FindOrAdd(Voice).Lines[Kind];
			check(Lines.Num() < MostLines);
			Lines.Add({Line, Seconds, nullptr});
		}
	}
}
