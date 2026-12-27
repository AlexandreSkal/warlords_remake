#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarMusic.generated.h"

class AWarPlayerController;
class UAudioComponent;
class USoundBase;
class UWarMatch;

/** Whose music is heard (T556): made for Warlords, that of WBC2 to compare, or none. */
enum class EWarMusic : uint8 { Ours, Wbc2, None, Count };

/**
 * The music of the player (T556): one piece in the start menu, four in turn
 * during a match, one at its end. It only listens, with dice of its own, and
 * goes on while the match is paused. Values: content/mechanics/match-music.json.
 * The sounds are brought in by unreal/scripts/ue/import_music.py.
 */
UCLASS()
class WARLORDSSPIKE_API UWarMusic : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** From now on this player hears music, whose as he left it the last time. */
	void Listen(AWarPlayerController& Player);

	EWarMusic Whose() const { return Chosen; }
	/** The same piece goes on from its beginning in the other version, to compare them. */
	void Choose(EWarMusic Wanted);
	/** Another piece, now. */
	void Next();

	/** menu, match, victory or defeat. */
	FName Moment() const;
	/** The piece that plays; none in a pause. */
	FName Playing() const;
	/** Loudness now, 0 to 1. */
	float Loudness() const { return Loud; }

	/** A piece that was not imported, for a test. */
	void Teach(FName Piece, float Seconds) { Taught.Add(Piece, Seconds); }

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	/** Seconds of a piece, and its sound if there is one; 0 when it was not imported. */
	float Find(FName Piece, USoundBase*& Sound) const;
	/** The next one: all of a moment are heard before one comes again. */
	FName Draw();
	void Play(FName Piece);
	void Stop();

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Component;
	TWeakObjectPtr<AWarPlayerController> Player;
	TMap<FName, float> Taught;
	TArray<FName> Left;
	FRandomStream Dice;
	EWarMusic Chosen = EWarMusic::Ours;
	/** How it ended for the player; none before. */
	FName Outcome;
	FName Now;
	FName Last;
	bool bPlaying = false;
	float Loud = 0.f;
	double Ends = 0.0;
	/** When the next piece may begin. */
	double From = 0.0;
};
