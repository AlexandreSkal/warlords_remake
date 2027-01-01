#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "GameFramework/Info.h"
#include "WarSide.generated.h"

/** One of the armies: its stock and what it has learned. The computer has one too. */
UCLASS()
class WARLORDSSPIKE_API AWarSide : public AInfo
{
	GENERATED_BODY()

public:
	AWarSide();
	/** Joins the match, on the clients too. */
	virtual void BeginPlay() override;

	/** From 1. War::Neutral is nobody's. */
	UPROPERTY(Replicated) int32 Number = 0;
	FVector StartPoint = FVector::ZeroVector;
	UPROPERTY(Replicated) FName Race = TEXT("dwarves");
	UPROPERTY(Replicated) FLinearColor Colour = FLinearColor(0.05f, 0.15f, 0.8f);
	/** What its units wear: the same hue, washed, so that an army fits the ground it stands on. */
	UPROPERTY(Replicated) FLinearColor Cloth = FLinearColor(0.027f, 0.058f, 0.115f);
	UPROPERTY(Replicated) bool bComputer = false;
	/** How strong a computer is (content/mechanics/computer-levels.json); none: it plays by the rules of a player. */
	UPROPERTY(Replicated) FName Level;
	UPROPERTY(Replicated) bool bLost = false;
	/** Points for units before the match (Start/WarSetup); for its record. Server only. */
	int32 SetupPoints = 0;

	UPROPERTY(Replicated) FWarCost Stock;
	/** Since the match began: what it received, and what found no room. Server only, for the record of the match. */
	FWarCost Earned, Wasted;
	/** The most it can store of each resource. */
	UPROPERTY(Replicated) int32 StockLimit = 1000;
	/** Researches finished, by id. */
	UPROPERTY(Replicated) TArray<FName> Known;
	/** Grows when researches are replaced, which a real match never does: their number alone may stay the same. */
	int32 Relearned = 0;
	/** Another number whenever Known is another; for who keeps what the researches add up to. */
	int32 KnownStamp() const { return Known.Num() + Relearned * 1000; }

	/** Points of the army on the map and in the queues, and the most it may have. */
	UPROPERTY(Replicated) int32 ArmyUsed = 0;
	UPROPERTY(Replicated) int32 ArmyLimit = 0;

	/** Set in a test only: the rules of it that are off, one bit for each EWarCheat. */
	UPROPERTY(Replicated) uint8 Cheats = 0;
	/** Whether this is a test, where the player may switch them (command `cheat`). */
	UPROPERTY(Replicated) bool bTest = false;
	bool Has(EWarCheat Cheat) const { return (Cheats >> int32(Cheat)) & 1; }

	/** Takes the colour and the cloth of its Number; UWarMatch::AddSide does it, so no match forgets it. */
	void Dress();
	bool Affords(const FWarCost& Price) const;
	/** Takes the price from the stock, or nothing and returns false. */
	bool Pay(const FWarCost& Price);
	/** Adds up to the limit; returns what fitted. What was above the limit already stays. */
	int32 Receive(EWarResource Kind, int32 Amount);
	/** Gives back a price; a refund is never lost to the limit. */
	void Refund(const FWarCost& Price);
};
