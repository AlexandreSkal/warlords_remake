#include "Game/Record/WarRecorder.h"

#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Economy/WarMine.h"
#include "Game/Economy/WarTrade.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformMisc.h"
#include "Internationalization/Regex.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/OutputDevice.h"
#include "Misc/Paths.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UnrealClient.h"

namespace
{
	// Seconds of play between two looks. These are of the record, not of the game.
	constexpr double SampleEvery = 15.0;
	constexpr double WatchEvery = 1.0;
	constexpr double StuckEvery = 5.0;
	constexpr double SaveEvery = 60.0;
	constexpr double StuckAfter = 20.0;   // without getting on
	constexpr float StuckWithin = 100.f;  // cm
	constexpr float ShortBy = 500.f;      // cm; a crowd may well stop a little earlier
	constexpr int32 MostEvents = 6000;
	constexpr int32 MostProblems = 200;
	constexpr int32 MostPlaces = 5;
	constexpr int32 MostMarks = 50;

	using FJson = TSharedRef<FJsonObject>;

	TSharedPtr<FJsonValue> Number(double Value) { return MakeShared<FJsonValueNumber>(FMath::RoundToDouble(Value * 100.0) / 100.0); }

	TArray<TSharedPtr<FJsonValue>> List(const FWarCost& Cost)
	{
		return {Number(Cost.Gold), Number(Cost.Metal), Number(Cost.Crystal), Number(Cost.Stone)};
	}

	/** In metres. */
	TArray<TSharedPtr<FJsonValue>> List(const FVector& At) { return {Number(At.X / 100.0), Number(At.Y / 100.0)}; }

	void Set(FJsonObject& To, const TCHAR* Field, double Value) { To.SetField(Field, Number(Value)); }

	FString NameOf(EWarOrder Kind) { return StaticEnum<EWarOrder>()->GetNameStringByValue(int64(Kind)); }

	FString Named(const UWarBody& Body)
	{
		const UWarMine* Mine = Cast<UWarMine>(&Body);
		return Mine ? FString::Printf(TEXT("%s mine"), War::Name(Mine->Kind)) : Body.Type.ToString();
	}

	/** Hears the log on the game thread. */
	class FWarEar : public FOutputDevice
	{
	public:
		explicit FWarEar(UWarRecorder& InTo) : To(InTo) {}
		virtual void Serialize(const TCHAR* Line, ELogVerbosity::Type Verbosity, const FName& Category) override
		{
			To.Hear(Line, ELogVerbosity::Type(Verbosity & ELogVerbosity::VerbosityMask), Category);
		}
	private:
		UWarRecorder& To;
	};
}

bool UWarRecorder::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarRecorder::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	State = TEXT("running");
	Match->On(EWarPhase::World).AddWeakLambda(this, [this](float) { Step(); });
	Match->OnAdded.AddUObject(this, &UWarRecorder::OnAdded);
	Match->OnDeath.AddUObject(this, &UWarRecorder::OnDeath);
	Match->OnHurt.AddWeakLambda(this, [this](UWarBody& Body, float Loss, UWarBody* By)
	{
		if (bOpen)
		{
			Of(Body).Taken += Loss;
			if (By)
			{
				Of(*By).Dealt += Loss;
			}
		}
	});
	Match->OnSideChanged.AddWeakLambda(this, [this](UWarBody& Body, int32 Was)
	{
		if (!bOpen)
		{
			return;
		}
		const FVector At = Body.Place();
		if (Was != War::Neutral)
		{
			Note(Was, TEXT("handed over"), Named(Body), &At);
		}
		if (Body.GetSide() != War::Neutral)
		{
			Note(Body.GetSide(), TEXT("converted"), Named(Body), &At);
		}
	});
	Match->OnGiven.AddWeakLambda(this, [this](int32 Side, const TArray<UWarUnit*>& Units, const FWarOrder& Order)
	{
		if (!bOpen)
		{
			return;
		}
		++Sides.FindOrAdd(Side).Orders;
		if (IsPlayer(Side))
		{
			const FString To = IsValid(Order.Target) ? TEXT(" ") + Named(*Order.Target) : FString();
			Note(Side, TEXT("order"), FString::Printf(TEXT("%s%s: %d %s"), *NameOf(Order.Kind), *To, Units.Num(), *Units[0]->Type.ToString()), &Order.Place);
		}
	});
	Match->OnOrderDone.AddWeakLambda(this, [this](UWarUnit& Unit, const FWarOrder& Order)
	{
		// The engine drops the way of one who is blocked, and with it the order.
		if (bOpen && Order.Kind == EWarOrder::Move && FVector::Dist2D(Unit.Place(), Order.Place) > ShortBy)
		{
			const FVector At = Unit.Place();
			Trouble(Unit.GetSide(), TEXT("gave up"), Unit.Type.ToString() + TEXT(" stops far from where it was sent"), &At);
		}
	});
	Match->OnCommand.AddWeakLambda(this, [this](int32 Side, const FWarCommand& Asked, const FString& WhyNot)
	{
		if (!bOpen)
		{
			return;
		}
		const FString What = Asked.What.IsNone() ? Asked.Verb.ToString() : Asked.Verb.ToString() + TEXT(" ") + Asked.What.ToString();
		++Sides.FindOrAdd(Side).Commands.FindOrAdd(Asked.Verb);
		if (!WhyNot.IsEmpty())
		{
			Trouble(Side, TEXT("refused"), What + TEXT(": ") + WhyNot);
		}
		if (IsPlayer(Side))
		{
			Note(Side, TEXT("command"), WhyNot.IsEmpty() ? What : What + TEXT(" (refused)"));
		}
	});
	Collection.InitializeDependency<UWarTrade>()->OnTraded.AddWeakLambda(this, [this](int32 Side, const FWarDeal& Deal)
	{
		if (bOpen)
		{
			FOneSide& Did = Sides.FindOrAdd(Side);
			++Did.Trades;
			Did.Gave[Deal.From] += Deal.Gives;
			Did.Got[Deal.For] += Deal.Gets;
			Note(Side, TEXT("traded"), Deal.Text());
		}
	});
	UWarVictory* Victory = Collection.InitializeDependency<UWarVictory>();
	Victory->OnLost.AddWeakLambda(this, [this](AWarSide& Side) { if (bOpen) { Note(Side.Number, TEXT("defeated"), FString()); } });
	Victory->OnWon.AddWeakLambda(this, [this](AWarSide* Side) { Close(Side ? TEXT("won") : TEXT("nobody"), Side ? Side->Number : 0); });
}

void UWarRecorder::Deinitialize()
{
	Close(TEXT("quit"), 0);
	Super::Deinitialize();
}

FString UWarRecorder::FolderFor(const TCHAR* CommandLine, bool bUnattended)
{
	FString Folder;
	if (FParse::Value(CommandLine, TEXT("WarRecord="), Folder))
	{
		return Folder;
	}
	// Every checkout lies beside warlords-media (T129), so that all write to one place.
	return bUnattended ? FString() : FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../warlords-media/matches"));
}

void UWarRecorder::Open(const FString& Folder, const FString& Kind)
{
	if (bOpen || State != TEXT("running"))
	{
		return;
	}
	const FDateTime Now = FDateTime::UtcNow();
	Id = FString::Printf(TEXT("%s-%d"), *Now.ToString(TEXT("%Y%m%d-%H%M%S")), Match->Dice.GetInitialSeed());
	Started = Now.ToIso8601();
	KindGiven = Kind;
	Path = Folder.IsEmpty() ? FString() : Folder / Id + TEXT(".json");
	Seconds = Match->Seconds();
	SampleAt = WatchAt = Seconds;
	StuckAt = Seconds + StuckEvery;
	SaveAt = Seconds + SaveEvery;
	FParse::Value(FCommandLine::Get(), TEXT("WarLongest="), Longest);
	bOpen = true;
	for (UWarBody* Body : TArray<TObjectPtr<UWarBody>>(Match->Bodies()))
	{
		OnAdded(*Body);
	}
	for (const AWarSide* Side : Match->Sides())
	{
		Sides.FindOrAdd(Side->Number).Known = Side->Known.Num();
	}
	for (const UWarBody* Body : Match->Bodies())
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(Body);
		if (Building && Building->IsFinished())
		{
			Levels.Add(const_cast<UWarBuilding*>(Building), Building->Level); // there from the start: no event
		}
	}
	Ear = MakeUnique<FWarEar>(*this);
	GLog->AddOutputDevice(Ear.Get());
	FCoreDelegates::OnEndFrame.AddUObject(this, &UWarRecorder::OnFrame);
	Sample();
	Save();
}

bool UWarRecorder::IsPlayer(int32 Number) const
{
	const AWarSide* Side = Match->Side(Number);
	return Side && !Side->bComputer && (KindGiven.IsEmpty() || KindGiven == TEXT("test"));
}

UWarRecorder::FTally& UWarRecorder::Of(const UWarBody& Body)
{
	FOneSide& Side = Sides.FindOrAdd(Body.GetSide());
	return (Body.IsA<UWarUnit>() ? Side.Units : Side.Buildings).FindOrAdd(Body.IsA<UWarMine>() ? FName(TEXT("mine")) : Body.Type);
}

void UWarRecorder::OnAdded(UWarBody& Body)
{
	if (bOpen && !Body.IsA<UWarMine>())
	{
		++Of(Body).Made;
	}
}

void UWarRecorder::OnDeath(UWarBody& Body, UWarBody* By)
{
	if (!bOpen)
	{
		return;
	}
	++Of(Body).Lost;
	if (By)
	{
		++Of(*By).Killed;
	}
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	if (!Unit || Unit->Has(TEXT("hero")))
	{
		const FVector At = Body.Place();
		const FString Who = By ? FString::Printf(TEXT("%s, by %s of side %d"), *Named(Body), *Named(*By), By->GetSide()) : Named(Body);
		Note(Body.GetSide(), Unit ? TEXT("hero fell") : TEXT("fell"), Who, &At);
	}
}

void UWarRecorder::OnFrame()
{
	const double Now = FPlatformTime::Seconds();
	if (FrameAt > 0.0)
	{
		const double Took = Now - FrameAt;
		FrameSum += Took;
		FrameWorst = FMath::Max(FrameWorst, Took);
		++Frames;
	}
	FrameAt = Now;
}

void UWarRecorder::Step()
{
	if (!bOpen)
	{
		return;
	}
	Seconds = Match->Seconds();
	if (Seconds >= WatchAt)
	{
		WatchAt = Seconds + WatchEvery;
		Watch();
	}
	if (Seconds >= StuckAt)
	{
		StuckAt = Seconds + StuckEvery;
		LookForStuck();
	}
	if (Seconds >= SampleAt)
	{
		Sample();
	}
	if (Seconds >= SaveAt)
	{
		SaveAt = Seconds + SaveEvery;
		Save();
	}
	if (Longest > 0.0 && Seconds >= Longest)
	{
		Match->End();
		Close(TEXT("time"), 0);
	}
}

void UWarRecorder::Watch()
{
	for (UWarBody* Body : Match->Bodies())
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(Body);
		if (!IsValid(Building) || !Building->IsAlive() || !Building->IsFinished())
		{
			continue;
		}
		int32& Known = Levels.FindOrAdd(Body);
		if (Known != Building->Level)
		{
			const FVector At = Building->Place();
			Note(Building->GetSide(), Known ? TEXT("upgraded") : TEXT("built"), FString::Printf(TEXT("%s, level %d"), *Building->Type.ToString(), Building->Level), &At);
			Known = Building->Level;
		}
	}
	for (const AWarSide* Side : Match->Sides())
	{
		int32& Known = Sides.FindOrAdd(Side->Number).Known;
		for (; Known < Side->Known.Num(); ++Known)
		{
			Note(Side->Number, TEXT("researched"), Side->Known[Known].ToString());
		}
	}
}

void UWarRecorder::LookForStuck()
{
	for (UWarBody* Body : Match->Bodies())
	{
		const UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (!IsValid(Unit))
		{
			continue;
		}
		// Only orders that are all walking for one who is on the map; a soldier in a fight may well stand.
		const bool bShouldWalk = Unit->IsAlive() && Unit->IsOnMap() && (Unit->Doing(EWarOrder::Move) || Unit->Doing(EWarOrder::Build) || Unit->Doing(EWarOrder::Work));
		if (!bShouldWalk)
		{
			Still.Remove(Body);
			continue;
		}
		const FVector At = Unit->Place();
		FStill* Last = Still.Find(Body);
		if (!Last || FVector::Dist2D(Last->At, At) > StuckWithin)
		{
			Still.Add(Body, {At, Seconds, false});
		}
		else if (!Last->bTold && Seconds - Last->Since >= StuckAfter)
		{
			Last->bTold = true;
			Trouble(Unit->GetSide(), TEXT("stuck"), FString::Printf(TEXT("%s does not get on (%s)"), *Unit->Type.ToString(), *NameOf(Unit->Now()->Kind)), &At);
		}
	}
}

void UWarRecorder::Sample()
{
	SampleAt = Seconds + SampleEvery;
	const FJson Now = MakeShared<FJsonObject>();
	Set(*Now, TEXT("t"), Seconds);
	Set(*Now, TEXT("frame"), Frames ? 1000.0 * FrameSum / Frames : 0.0); // ms
	Set(*Now, TEXT("worst"), 1000.0 * FrameWorst);
	FrameSum = FrameWorst = 0.0;
	Frames = 0;
	TArray<TSharedPtr<FJsonValue>> Rows;
	for (const AWarSide* Side : Match->Sides())
	{
		int32 Soldiers = 0, Idle = 0, Builders = 0, Buildings = 0, Mines = 0, Citadel = 0;
		double Worth = 0.0; // price of its army by the hits left, all resources alike
		for (const UWarBody* Body : Match->Bodies())
		{
			if (!IsValid(Body) || !Body->IsAlive() || Body->GetSide() != Side->Number)
			{
				continue;
			}
			if (const UWarUnit* Unit = Cast<UWarUnit>(Body))
			{
				if (Unit->Has(TEXT("builder")))
				{
					++Builders;
				}
				else if (!Unit->Has(TEXT("hero")))
				{
					++Soldiers;
					Idle += Unit->Now() ? 0 : 1;
					const FWarCost& Cost = Unit->Sheet()->Cost;
					Worth += (Cost.Gold + Cost.Metal + Cost.Crystal + Cost.Stone) * Unit->Hits / FMath::Max(Unit->MaxHits, 1.f);
				}
			}
			else if (const UWarBuilding* Building = Cast<UWarBuilding>(Body))
			{
				Buildings += Building->IsFinished() ? 1 : 0;
				Citadel = Building->Plan().bBase && Building->IsFinished() ? FMath::Max(Citadel, Building->Level) : Citadel;
			}
			else if (Body->IsA<UWarMine>())
			{
				++Mines;
			}
		}
		int32 Lost = 0, Killed = 0;
		for (const TPair<FName, FTally>& Each : Sides.FindOrAdd(Side->Number).Units)
		{
			Lost += Each.Value.Lost;
			Killed += Each.Value.Killed;
		}
		const FJson Row = MakeShared<FJsonObject>();
		Set(*Row, TEXT("side"), Side->Number);
		Row->SetArrayField(TEXT("stock"), List(Side->Stock));
		Row->SetArrayField(TEXT("earned"), List(Side->Earned));
		Row->SetArrayField(TEXT("wasted"), List(Side->Wasted));
		Set(*Row, TEXT("limit"), Side->StockLimit);
		Set(*Row, TEXT("army"), Side->ArmyUsed);
		Set(*Row, TEXT("armyLimit"), Side->ArmyLimit);
		Set(*Row, TEXT("soldiers"), Soldiers);
		Set(*Row, TEXT("idle"), Idle);
		Set(*Row, TEXT("builders"), Builders);
		Set(*Row, TEXT("buildings"), Buildings);
		Set(*Row, TEXT("citadel"), Citadel);
		Set(*Row, TEXT("mines"), Mines);
		Set(*Row, TEXT("worth"), Worth);
		Set(*Row, TEXT("lost"), Lost);
		Set(*Row, TEXT("killed"), Killed);
		Rows.Add(MakeShared<FJsonValueObject>(Row));
	}
	Now->SetArrayField(TEXT("sides"), Rows);
	Samples.Add(MakeShared<FJsonValueObject>(Now));
}

void UWarRecorder::Note(int32 Side, const TCHAR* Kind, const FString& Text, const FVector* At)
{
	if (Events.Num() >= MostEvents)
	{
		++Dropped;
		return;
	}
	const FJson Row = MakeShared<FJsonObject>();
	Set(*Row, TEXT("t"), Match->Seconds());
	Set(*Row, TEXT("side"), Side);
	Row->SetStringField(TEXT("kind"), Kind);
	Row->SetStringField(TEXT("text"), Text);
	if (At)
	{
		Row->SetArrayField(TEXT("at"), List(*At));
	}
	Events.Add(MakeShared<FJsonValueObject>(Row));
}

void UWarRecorder::Trouble(int32 Side, const TCHAR* Kind, const FString& Text, const FVector* At)
{
	// Numbers aside: "unit 12" and "unit 15" are the same trouble.
	FString Key = FString::Printf(TEXT("%d|%s|"), Side, Kind);
	for (const TCHAR Letter : Text)
	{
		if (!FChar::IsDigit(Letter))
		{
			Key.AppendChar(Letter);
		}
	}
	FProblem* Found = Problems.Find(Key);
	if (!Found)
	{
		if (Problems.Num() >= MostProblems)
		{
			++Dropped;
			return;
		}
		Found = &Problems.Add(Key);
		Found->Kind = Kind;
		Found->Text = Text.Left(400);
		Found->Side = Side;
		Found->First = Match->Seconds();
	}
	++Found->Times;
	Found->Last = Match->Seconds();
	if (At && Found->Places.Num() < MostPlaces)
	{
		Found->Places.Add(*At);
	}
}

void UWarRecorder::Hear(const FString& Line, ELogVerbosity::Type Verbosity, const FName& Category)
{
	if (!bOpen)
	{
		return;
	}
	const bool bOurs = Category == TEXT("LogWar");
	if (Verbosity <= ELogVerbosity::Error || (bOurs && Verbosity == ELogVerbosity::Warning))
	{
		Trouble(0, Verbosity == ELogVerbosity::Warning ? TEXT("warning") : TEXT("error"), bOurs ? Line : Category.ToString() + TEXT(": ") + Line);
		return;
	}
	// What a computer tells of its plans (WarComputer.cpp). Its report of each minute is in the samples.
	static const FRegexPattern Pattern(TEXT("^Computer (\\d+) (?!at )(.+)$"));
	FRegexMatcher Said(Pattern, Line);
	if (bOurs && Said.FindNext())
	{
		Note(FCString::Atoi(*Said.GetCaptureGroup(1)), TEXT("computer"), Said.GetCaptureGroup(2));
	}
}

void UWarRecorder::Mark(int32 Side, const FVector& At)
{
	if (!bOpen || Marks >= MostMarks)
	{
		return;
	}
	FString Picture;
	if (++Marks; !Path.IsEmpty())
	{
		Picture = FString::Printf(TEXT("%s-%d.png"), *Id, Marks);
		FScreenshotRequest::RequestScreenshot(FPaths::GetPath(Path) / Picture, true, false);
	}
	Note(Side, TEXT("mark"), Picture, &At);
	Save();
}

TSharedRef<FJsonObject> UWarRecorder::Record() const
{
	const FJson Out = MakeShared<FJsonObject>();
	Out->SetStringField(TEXT("format"), TEXT("warlords-match"));
	Set(*Out, TEXT("version"), 1);
	Out->SetStringField(TEXT("id"), Id);
	Out->SetStringField(TEXT("state"), State);
	Out->SetStringField(TEXT("started"), Started);
	Out->SetStringField(TEXT("map"), GetWorld()->GetMapName());
	Set(*Out, TEXT("seed"), Match->Dice.GetInitialSeed());
	Set(*Out, TEXT("seconds"), Seconds);
	Set(*Out, TEXT("winner"), Winner);
	FString Build, Batch;
	FParse::Value(FCommandLine::Get(), TEXT("WarBuild="), Build);
	FParse::Value(FCommandLine::Get(), TEXT("WarBatch="), Batch);
	Out->SetStringField(TEXT("build"), Build);
	Out->SetStringField(TEXT("batch"), Batch);
	Set(*Out, TEXT("dropped"), Dropped);

	const auto Tallies = [](const TMap<FName, FTally>& From)
	{
		const FJson Kinds = MakeShared<FJsonObject>();
		for (const TPair<FName, FTally>& Each : From)
		{
			const FJson One = MakeShared<FJsonObject>();
			Set(*One, TEXT("made"), Each.Value.Made);
			Set(*One, TEXT("lost"), Each.Value.Lost);
			Set(*One, TEXT("killed"), Each.Value.Killed);
			Set(*One, TEXT("dealt"), Each.Value.Dealt);
			Set(*One, TEXT("taken"), Each.Value.Taken);
			Kinds->SetObjectField(Each.Key.ToString(), One);
		}
		return Kinds;
	};
	bool bByHand = false;
	TArray<TSharedPtr<FJsonValue>> Rows;
	for (const AWarSide* Side : Match->Sides())
	{
		if (!Side)
		{
			continue; // the map is coming down
		}
		const FJson Row = MakeShared<FJsonObject>();
		bByHand |= !Side->bComputer;
		Set(*Row, TEXT("side"), Side->Number);
		Row->SetStringField(TEXT("race"), Side->Race.ToString());
		Row->SetBoolField(TEXT("computer"), Side->bComputer);
		if (!Side->Level.IsNone())
		{
			Row->SetStringField(TEXT("level"), Side->Level.ToString());
		}
		if (Side->SetupPoints)
		{
			Set(*Row, TEXT("setup"), Side->SetupPoints);
		}
		if (const FOneSide* Did = Sides.Find(Side->Number))
		{
			Set(*Row, TEXT("orders"), Did->Orders);
			const FJson Asked = MakeShared<FJsonObject>();
			for (const TPair<FName, int32>& Each : Did->Commands)
			{
				Set(*Asked, *Each.Key.ToString(), Each.Value);
			}
			Row->SetObjectField(TEXT("commands"), Asked);
			if (Did->Trades)
			{
				const FJson Traded = MakeShared<FJsonObject>();
				Set(*Traded, TEXT("times"), Did->Trades);
				Traded->SetArrayField(TEXT("gave"), List(Did->Gave));
				Traded->SetArrayField(TEXT("got"), List(Did->Got));
				Row->SetObjectField(TEXT("traded"), Traded);
			}
			Row->SetObjectField(TEXT("units"), Tallies(Did->Units));
			Row->SetObjectField(TEXT("buildings"), Tallies(Did->Buildings));
		}
		Rows.Add(MakeShared<FJsonValueObject>(Row));
	}
	Out->SetStringField(TEXT("kind"), !KindGiven.IsEmpty() ? *KindGiven : bByHand ? TEXT("player") : TEXT("computer"));
	Out->SetArrayField(TEXT("sides"), Rows);
	Out->SetArrayField(TEXT("samples"), Samples);
	Out->SetArrayField(TEXT("events"), Events);
	TArray<TSharedPtr<FJsonValue>> Troubles;
	for (const TPair<FString, FProblem>& Each : Problems)
	{
		const FJson Row = MakeShared<FJsonObject>();
		Row->SetStringField(TEXT("kind"), Each.Value.Kind);
		Row->SetStringField(TEXT("text"), Each.Value.Text);
		Set(*Row, TEXT("side"), Each.Value.Side);
		Set(*Row, TEXT("times"), Each.Value.Times);
		Set(*Row, TEXT("first"), Each.Value.First);
		Set(*Row, TEXT("last"), Each.Value.Last);
		TArray<TSharedPtr<FJsonValue>> Places;
		for (const FVector& At : Each.Value.Places)
		{
			Places.Add(MakeShared<FJsonValueArray>(List(At)));
		}
		Row->SetArrayField(TEXT("places"), Places);
		Troubles.Add(MakeShared<FJsonValueObject>(Row));
	}
	Out->SetArrayField(TEXT("problems"), Troubles);
	return Out;
}

void UWarRecorder::Save()
{
	if (Path.IsEmpty())
	{
		return;
	}
	FString Text;
	FJsonSerializer::Serialize(Record(), TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Text));
	// Written beside it first: who reads never finds half a file.
	const FString Draft = Path + TEXT(".part");
	if (!FFileHelper::SaveStringToFile(Text, *Draft, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) || !IFileManager::Get().Move(*Path, *Draft))
	{
		UE_LOG(LogWar, Warning, TEXT("The record of this match cannot be written to %s"), *Path);
		Path.Reset();
	}
}

void UWarRecorder::Close(const FString& How, int32 Won)
{
	if (!bOpen)
	{
		return;
	}
	if (How != TEXT("quit")) // then the map is already coming down
	{
		Watch();
		Sample();
	}
	State = How;
	Winner = Won;
	bOpen = false;
	GLog->RemoveOutputDevice(Ear.Get());
	Ear.Reset();
	FCoreDelegates::OnEndFrame.RemoveAll(this);
	Save();
	UE_LOG(LogWar, Display, TEXT("The record of this match: %s"), Path.IsEmpty() ? TEXT("kept nowhere") : *Path);
	if (How != TEXT("quit") && FParse::Param(FCommandLine::Get(), TEXT("WarQuit")))
	{
		FPlatformMisc::RequestExit(false);
	}
}
