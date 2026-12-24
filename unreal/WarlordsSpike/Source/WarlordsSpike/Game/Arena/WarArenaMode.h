#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "WarArenaMode.generated.h"

class SWidget;

/**
 * The map to test the balance, L_Arena: a list of battles, a button to let them
 * fight, and the range and sight of what is selected drawn on the ground. The
 * rules, the keys and the screen are those of a match; nobody wins it.
 */
UCLASS()
class WARLORDSSPIKE_API AWarArenaMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AWarArenaMode();
	virtual void StartPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float DeltaTime) override;

	/** The player gives orders to the other side. */
	void ChangeSide();

private:
	TSharedRef<SWidget> Panel();
	FString Say(int32 Side) const;

	TSharedPtr<SWidget> Shown;
	TSharedPtr<struct FButtonStyle> Style;
	bool bCircles = true;
};
