#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarVoices.generated.h"

class AWarPlayerController;
class UAudioComponent;
class USoundBase;
class UWarBody;
class UWarMatch;
class UWarUnit;

/** What a line is said for, the less urgent first: an answer cuts what is below it. */
enum class EWarVoice : uint8 { Deathblow, Ready, Conversion, Select, Order };

/**
 * The voices of the player's own units (T282). It listens to the controller and
 * the match and never changes them: it has dice of its own, and nothing goes
 * over the network. One voice at a time. Values: content/mechanics/unit-voice.json.
 * The sounds are made by unreal/scripts/ue/import_voices.py.
 */
UCLASS()
class WARLORDSSPIKE_API UWarVoices : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** From now on this player hears its units. */
	void Listen(AWarPlayerController& Player);

	/** Who answers for a group: the hero, else the most common type; null when none has a voice. */
	const UWarUnit* Speaker(TConstArrayView<UWarUnit*> Units);
	/** Says a line if it may speak now. */
	bool Say(const UWarUnit& Unit, EWarVoice Kind);

	/** Whether a line is being said now. */
	bool IsSpeaking() const;
	/** Of the next line. */
	float Loudness() const;

	/** A line that was not imported, for a test. Its name is that of the file, such as select-1. */
	void Teach(FName Voice, FName Line, float Seconds);

	/** A line has begun. */
	DECLARE_MULTICAST_DELEGATE_TwoParams(FOnSaid, FName /*Voice*/, FName /*Line*/);
	FOnSaid OnSaid;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	struct FLine
	{
		FName Name;
		float Seconds = 0.f;
		USoundBase* Sound = nullptr; // held by Kept
	};
	struct FVoice
	{
		TArray<FLine> Lines[int32(EWarVoice::Order) + 1];
		int32 Last[int32(EWarVoice::Order) + 1] = {-1, -1, -1, -1, -1};
	};

	/** Loads its sounds the first time. */
	FVoice& VoiceOf(FName Type);
	int32 Draw(int32 Lines, int32 Last);
	bool IsOwn(const UWarBody& Body) const;

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TArray<TObjectPtr<USoundBase>> Kept;
	TWeakObjectPtr<AWarPlayerController> Player;
	TWeakObjectPtr<UAudioComponent> Playing;
	TMap<FName, FVoice> Voices;
	FRandomStream Dice;
	EWarVoice Now = EWarVoice::Deathblow;
	double Ends = -1000.0;
};
