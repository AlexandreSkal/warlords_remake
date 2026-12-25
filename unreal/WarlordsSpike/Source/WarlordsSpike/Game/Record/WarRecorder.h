#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarRecorder.generated.h"

class AWarSide;
class FJsonObject;
class FJsonValue;
class UWarBody;
class UWarMatch;

/**
 * Writes down a match, for the Hub (/production/matches) and for agents: how
 * each side stood over time, what happened, and what smells of a bug. It only
 * listens; no rule asks it anything. One JSON file for each match, written
 * again every minute, so that a crash leaves what came before it.
 */
UCLASS()
class WARLORDSSPIKE_API UWarRecorder : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Begins with what is on the map now. Without a folder nothing is written. Kind is told from who plays unless given. */
	void Open(const FString& Folder, const FString& Kind = FString());
	/** Where records go: -WarRecord=<folder>, or warlords-media/matches beside the checkout. Empty when this run is a check and did not ask for it. */
	static FString FolderFor(const TCHAR* CommandLine, bool bUnattended);
	bool IsOpen() const { return bOpen; }
	/** The player says "look at this": the moment, the place on the ground and a picture. */
	void Mark(int32 Side, const FVector& At);
	/** The record as it stands. */
	TSharedRef<FJsonObject> Record() const;
	/** The file; empty when nothing is written. */
	const FString& File() const { return Path; }

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

	/** A line of the log; the recorder keeps those of the game, and every error. */
	void Hear(const FString& Line, ELogVerbosity::Type Verbosity, const FName& Category);

private:
	struct FTally
	{
		int32 Made = 0, Lost = 0, Killed = 0;
		float Dealt = 0.f, Taken = 0.f;
	};
	struct FOneSide
	{
		TMap<FName, FTally> Units, Buildings;
		TMap<FName, int32> Commands;
		int32 Orders = 0, Known = 0;
		/** Trades: how many, and all that was given and got for it. */
		int32 Trades = 0;
		FWarCost Gave, Got;
	};
	/** The same trouble again and again is one, with a count. */
	struct FProblem
	{
		FString Kind, Text;
		int32 Side = 0, Times = 0;
		double First = 0.0, Last = 0.0;
		TArray<FVector> Places;
	};
	struct FStill
	{
		FVector At = FVector::ZeroVector;
		double Since = 0.0;
		bool bTold = false;
	};

	void Step();
	void Watch();
	void Sample();
	void LookForStuck();
	void Close(const FString& How, int32 Won);
	void Save();
	void Note(int32 Side, const TCHAR* Kind, const FString& What, const FVector* At = nullptr);
	void Trouble(int32 Side, const TCHAR* Kind, const FString& Text, const FVector* At = nullptr);
	void OnAdded(UWarBody& Body);
	void OnDeath(UWarBody& Body, UWarBody* By);
	FTally& Of(const UWarBody& Body);
	bool IsPlayer(int32 Side) const;
	void OnFrame();

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	TUniquePtr<FOutputDevice> Ear;
	TMap<int32, FOneSide> Sides;
	TMap<FString, FProblem> Problems;
	TArray<TSharedPtr<FJsonValue>> Samples, Events;
	TMap<TWeakObjectPtr<UWarBody>, int32> Levels; // of finished buildings
	TMap<TWeakObjectPtr<UWarBody>, FStill> Still;
	FString Id, Path, State, Started, KindGiven;
	double Seconds = 0.0, SampleAt = 0.0, WatchAt = 0.0, StuckAt = 0.0, SaveAt = 0.0, Longest = 0.0;
	double FrameAt = 0.0, FrameSum = 0.0, FrameWorst = 0.0;
	int32 Frames = 0, Winner = 0, Marks = 0, Dropped = 0;
	bool bOpen = false;
};
